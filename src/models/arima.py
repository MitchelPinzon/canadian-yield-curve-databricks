"""ARIMA forecasting adapted from the Group 5 Capstone."""

import warnings

import numpy as np
import pandas as pd

from statsmodels.tsa.arima.model import ARIMA

from src.forecasting_config import (
    TARGET_COLUMN,
    HORIZONS,
    INITIAL_TRAINING_SIZE
)

from src.forecasting_validation import (
    get_historical_training_window
)

from src.forecasting_predictions import (
    build_prediction_frame
)


MODEL_NAME = "arima"

FEATURE_CONTRACT = "univariate_differences"

DIFFERENCE_COLUMN = f"d_{TARGET_COLUMN}"

# Restricted order search for the Databricks adaptation

CANDIDATE_ORDERS = (
    (0, 0, 0),
    (1, 0, 0),
    (0, 0, 1),
    (1, 0, 1)
)


def fit_arima(values, order):
    """Fit ARIMA and retain optimization diagnostics."""

    values = np.asarray(values, dtype=float)

    if not np.isfinite(values).all():
        raise ValueError("Invalid ARIMA training values.")

    model = ARIMA(
        values,
        order=order,
        trend="c"
    )

    warning_messages = []

    for attempt, maxiter in enumerate(
        (50, 200),
        start=1
    ):

        with warnings.catch_warnings(record=True) as captured:

            warnings.simplefilter("always")

            fitted = model.fit(
                method="statespace",
                method_kwargs={"maxiter": maxiter}
            )

        warning_messages.extend(
            str(item.message)
            for item in captured
        )

        converged = bool(
            fitted.mle_retvals.get("converged", False)
        )

        if converged:
            break

    diagnostics = {
        "converged": converged,
        "fit_attempts": attempt,
        "warning_count": len(warning_messages),
        "warnings": " | ".join(warning_messages)
    }

    return fitted, diagnostics


def select_arima_order(
    data,
    cutoff,
    candidate_orders=CANDIDATE_ORDERS
):
    """Select a converged ARIMA order using development data."""

    training = get_historical_training_window(
        data=data,
        cutoff=cutoff,
        contract_name=FEATURE_CONTRACT
    )

    values = training[DIFFERENCE_COLUMN].to_numpy()

    results = []

    for order in candidate_orders:

        fitted, diagnostics = fit_arima(
            values,
            order
        )

        results.append({
            "p": order[0],
            "d": order[1],
            "q": order[2],
            "aic": float(fitted.aic),
            "bic": float(fitted.bic),
            **diagnostics
        })

    search_results = pd.DataFrame(results)

    eligible = search_results.loc[
        search_results["converged"]
        & np.isfinite(search_results["bic"])
    ]

    if eligible.empty:
        raise RuntimeError(
            "No converged ARIMA candidate available."
        )

    best = eligible.sort_values(
        ["bic", "p", "q"]
    ).iloc[0]

    selected_order = (
        int(best["p"]),
        int(best["d"]),
        int(best["q"])
    )

    return selected_order, search_results


def forecast_arima(
    data,
    origins,
    order,
    horizons=HORIZONS
):
    """Execute expanding-window ARIMA forecasts."""

    origins = pd.DatetimeIndex(origins)

    if (
        origins.empty
        or not origins.is_unique
        or not origins.is_monotonic_increasing
    ):
        raise ValueError("Invalid forecast origins.")

    if not horizons or not set(horizons).issubset(HORIZONS):
        raise ValueError("Invalid forecasting horizons.")

    predictions_by_horizon = {
        horizon: []
        for horizon in horizons
    }

    fit_diagnostics = []

    for position, origin in enumerate(origins, start=1):

        # Use historical observations through the forecast origin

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

        # Fit the model once for all forecasting horizons

        fitted, diagnostics = fit_arima(
            training[DIFFERENCE_COLUMN].to_numpy(),
            order
        )

        forecast_differences = np.asarray(
            fitted.forecast(steps=max(horizons)),
            dtype=float
        )

        if not np.isfinite(forecast_differences).all():
            raise ValueError(
                f"Invalid ARIMA forecast at {origin}."
            )

        cumulative_changes = np.cumsum(
            forecast_differences
        )

        for horizon in horizons:

            predictions_by_horizon[horizon].append(
                cumulative_changes[horizon - 1]
            )

        fit_diagnostics.append({
            "forecast_origin": origin,
            "training_records": len(training),
            "training_end": training.index.max(),
            **diagnostics
        })

        if position % 100 == 0 or position == len(origins):
            print(
                f"Processed {position}/{len(origins)} origins."
            )

    prediction_frames = {}

    diagnostics_frame = pd.DataFrame(
        fit_diagnostics
    )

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