"""VECM forecasting adapted from the Group 5 Capstone."""

import warnings

import numpy as np
import pandas as pd

from statsmodels.tsa.vector_ar.vecm import (
    VECM,
    select_order,
    select_coint_rank
)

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


MODEL_NAME = "vecm"

FEATURE_CONTRACT = "multivariate_levels"

ENDOG_COLUMNS = get_model_features(
    FEATURE_CONTRACT
)

MAX_LAG_SEARCH = 15

DETERMINISTIC = "ci"

JOHANSEN_DET_ORDER = 0

SIGNIFICANCE_LEVEL = 0.05


def select_vecm_configuration(
    data,
    cutoff,
    maxlags=MAX_LAG_SEARCH
):
    """Select VECM lags and rank using development-only data."""

    training = get_historical_training_window(
        data=data,
        cutoff=cutoff,
        contract_name=FEATURE_CONTRACT
    )

    levels = training[ENDOG_COLUMNS].reset_index(
        drop=True
    )

    # Select lagged differences using AIC

    lag_results = select_order(
        data=levels,
        maxlags=maxlags,
        deterministic=DETERMINISTIC
    )

    selected_lag = int(lag_results.aic)

    lag_criteria = pd.DataFrame(
        lag_results.ics
    )

    lag_criteria.index.name = "k_ar_diff"

    # Estimate cointegration rank

    rank_profiles = []

    rank_statistics = []

    selected_rank = None

    for method in ("trace", "maxeig"):

        rank_result = select_coint_rank(
            endog=levels.to_numpy(),
            det_order=JOHANSEN_DET_ORDER,
            k_ar_diff=selected_lag,
            method=method,
            signif=SIGNIFICANCE_LEVEL
        )

        rank_profiles.append({
            "method": method,
            "rank": int(rank_result.rank),
            "k_ar_diff": selected_lag,
            "significance_level": SIGNIFICANCE_LEVEL
        })

        for rank, (statistic, critical_value) in enumerate(
            zip(
                rank_result.test_stats,
                rank_result.crit_vals
            )
        ):

            rank_statistics.append({
                "method": method,
                "null_rank": rank,
                "test_statistic": float(statistic),
                "critical_value": float(critical_value),
                "reject_null": bool(
                    statistic >= critical_value
                )
            })

        # Preserve the original primary trace criterion

        if method == "trace":

            selected_rank = int(rank_result.rank)

    return (
        selected_lag,
        selected_rank,
        lag_criteria.reset_index(),
        pd.DataFrame(rank_profiles),
        pd.DataFrame(rank_statistics)
    )


def forecast_vecm(
    data,
    origins,
    lag,
    rank,
    horizons=HORIZONS
):
    """Execute expanding-window VECM level forecasts."""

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
        raise ValueError("Invalid VECM lag order.")

    if (
        not isinstance(rank, (int, np.integer))
        or not 0 < rank < len(ENDOG_COLUMNS)
    ):
        raise ValueError(
            "VECM requires a positive, reduced cointegration rank."
        )

    predictions_by_horizon = {
        horizon: []
        for horizon in horizons
    }

    fit_diagnostics = []

    target_idx = ENDOG_COLUMNS.index(
        TARGET_COLUMN
    )

    max_horizon = max(horizons)

    for position, origin in enumerate(origins, start=1):

        # Retrieve available historical levels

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

        levels = training[ENDOG_COLUMNS].reset_index(
            drop=True
        )

        # Fit once for all forecasting horizons

        with warnings.catch_warnings(record=True) as captured:

            warnings.simplefilter("always")

            fitted = VECM(
                levels,
                k_ar_diff=lag,
                coint_rank=rank,
                deterministic=DETERMINISTIC
            ).fit()

            forecast_values = np.asarray(
                fitted.predict(
                    steps=max_horizon
                ),
                dtype=float
            )

        expected_shape = (
            max_horizon,
            len(ENDOG_COLUMNS)
        )

        if forecast_values.shape != expected_shape:

            raise ValueError(
                f"Unexpected VECM forecast dimensions at {origin}."
            )

        if not np.isfinite(forecast_values).all():

            raise ValueError(
                f"Invalid VECM forecast at {origin}."
            )

        # VECM forecasts levels directly

        for horizon in horizons:

            predictions_by_horizon[horizon].append(
                forecast_values[horizon - 1, target_idx]
            )

        fit_diagnostics.append({

            "forecast_origin": origin,

            "training_records": len(training),

            "training_end": training.index.max(),

            "k_ar_diff": int(fitted.k_ar - 1),

            "cointegration_rank": int(fitted.coint_rank),

            "log_likelihood": float(fitted.llf),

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
            prediction_type="level"
        )

        frame = frame.merge(
            diagnostics_frame,
            on="forecast_origin",
            how="left",
            validate="one_to_one"
        )

        prediction_frames[horizon] = frame

    return prediction_frames, diagnostics_frame