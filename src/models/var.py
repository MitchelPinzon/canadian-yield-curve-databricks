"""Recursive VAR forecasting adapted from the Group 5 Capstone."""

import warnings

import numpy as np
import pandas as pd

from statsmodels.tsa.api import VAR

from src.forecasting_config import (
    TARGET_COLUMN,
    HORIZONS,
    INITIAL_TRAINING_SIZE
)

from src.model_features import get_model_features

from src.forecasting_validation import (
    get_historical_training_window
)

from src.forecasting_predictions import (
    build_prediction_frame
)


MODEL_NAME = "var"

FEATURE_CONTRACT = "multivariate_differences"

DIFFERENCE_COLUMN = f"d_{TARGET_COLUMN}"

EXOG_COLUMNS = ["d_cpi_yoy"]

ENDOG_COLUMNS = [
    column
    for column in get_model_features(FEATURE_CONTRACT)
    if column not in EXOG_COLUMNS
]

MAX_LAG_SEARCH = 15


def split_endog_exog(training):
    """Separate endogenous and exogenous historical inputs."""

    endog = training[ENDOG_COLUMNS].reset_index(drop=True)

    exog = training[EXOG_COLUMNS].reset_index(drop=True)

    return endog, exog


def select_var_lag(
    data,
    cutoff,
    maxlags=MAX_LAG_SEARCH
):
    """Select the VAR lag order using development-only data."""

    training = get_historical_training_window(
        data=data,
        cutoff=cutoff,
        contract_name=FEATURE_CONTRACT
    )

    endog, exog = split_endog_exog(training)

    model = VAR(
        endog,
        exog=exog
    )

    lag_results = model.select_order(
        maxlags=maxlags,
        trend="c"
    )

    selected_lag = int(lag_results.aic)

    criteria = pd.DataFrame(lag_results.ics)

    criteria.index.name = "lag"

    return selected_lag, criteria.reset_index()


def forecast_var(
    data,
    origins,
    lag,
    horizons=HORIZONS
):
    """Execute expanding-window recursive VAR forecasts."""

    origins = pd.DatetimeIndex(origins)

    if (
        origins.empty
        or not origins.is_unique
        or not origins.is_monotonic_increasing
    ):
        raise ValueError("Invalid forecast origins.")

    if not horizons or not set(horizons).issubset(HORIZONS):
        raise ValueError("Invalid forecasting horizons.")

    if not isinstance(lag, (int, np.integer)) or lag < 0:
        raise ValueError("Invalid VAR lag order.")

    predictions_by_horizon = {
        horizon: []
        for horizon in horizons
    }

    fit_diagnostics = []

    target_idx = ENDOG_COLUMNS.index(DIFFERENCE_COLUMN)

    max_horizon = max(horizons)

    for position, origin in enumerate(origins, start=1):

        # Retrieve historical data available at the origin

        training = get_historical_training_window(
            data=data,
            cutoff=origin,
            contract_name=FEATURE_CONTRACT,
            min_records=INITIAL_TRAINING_SIZE
        )

        if training.index.max() != origin:
            raise ValueError(
                f"Training boundary mismatch at {origin}."
            )

        endog, exog = split_endog_exog(training)

        # Estimate future CPI changes using historical data only

        exog_future = np.tile(
            exog.mean().to_numpy(),
            (max_horizon, 1)
        )

        # Fit one model for all forecasting horizons

        with warnings.catch_warnings(record=True) as captured:

            warnings.simplefilter("always")

            fitted = VAR(
                endog,
                exog=exog
            ).fit(
                maxlags=lag,
                trend="c"
            )

            # Explicitly support a zero-lag specification

            if fitted.k_ar == 0:

                forecast_values = (

                    fitted.intercept[None, :]

                    + exog_future
                    @ fitted.coefs_exog[:, fitted.k_trend:].T

                )

                stable = True

            else:

                forecast_values = fitted.forecast(
                    y=endog.to_numpy()[-fitted.k_ar:],
                    steps=max_horizon,
                    exog_future=exog_future
                )

                stable = bool(fitted.is_stable())

        forecast_values = np.asarray(
            forecast_values,
            dtype=float
        )

        if not np.isfinite(forecast_values).all():
            raise ValueError(
                f"Invalid VAR forecast at {origin}."
            )

        # Reconstruct cumulative spread changes

        cumulative_changes = np.cumsum(
            forecast_values[:, target_idx]
        )

        for horizon in horizons:

            predictions_by_horizon[horizon].append(
                cumulative_changes[horizon - 1]
            )

        fit_diagnostics.append({

            "forecast_origin": origin,

            "training_records": len(training),

            "training_end": training.index.max(),

            "lag_order": int(fitted.k_ar),

            "stable": stable,

            "exog_future_mean": float(
                exog_future[0, 0]
            ),

            "warning_count": len(captured),

            "warnings": " | ".join(
                str(item.message)
                for item in captured
            )

        })

        if position % 100 == 0 or position == len(origins):

            print(
                f"Processed {position}/{len(origins)} origins."
            )

    diagnostics_frame = pd.DataFrame(
        fit_diagnostics
    )

    prediction_frames = {}

    for horizon in horizons:

        predictions = pd.Series(
            predictions_by_horizon[horizon],
            index=origins
        )

        frame = build_prediction_frame(
            data=data,
            model=MODEL_NAME,
            horizon=horizon,
            origins=origins,
            predictions=predictions,
            prediction_type="change"
        )

        frame = frame.merge(
            diagnostics_frame,
            on="forecast_origin",
            how="left",
            validate="one_to_one"
        )

        prediction_frames[horizon] = frame

    return prediction_frames, diagnostics_frame