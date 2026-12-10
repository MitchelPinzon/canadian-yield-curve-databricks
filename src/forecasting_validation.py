"""Chronological validation and forecasting eligibility utilities."""

import numpy as np
import pandas as pd

from src.forecasting_config import (
    HORIZONS,
    INITIAL_TRAINING_SIZE,
    TARGET_COLUMN,
    TRADING_DAY_COLUMN
)

from src.forecasting_data import get_feature_frame


def validate_horizon(horizon):
    """Validate an approved forecasting horizon."""

    if horizon not in HORIZONS:
        raise ValueError(
            f"Unsupported forecasting horizon: {horizon}"
        )


def get_complete_feature_mask(features):
    """Identify rows containing finite historical features."""

    return pd.Series(
        np.isfinite(
            features.to_numpy(dtype=float)
        ).all(axis=1),
        index=features.index
    )


def get_historical_training_window(
    data,
    cutoff,
    contract_name,
    min_records=INITIAL_TRAINING_SIZE
):
    """Return chronological features available by the cutoff."""

    cutoff = pd.Timestamp(cutoff)

    historical_data = data.loc[
        data.index <= cutoff
    ]

    features = get_feature_frame(
        historical_data,
        contract_name
    )

    complete_mask = get_complete_feature_mask(features)

    training = features.loc[complete_mask].copy()

    if len(training) < min_records:
        raise ValueError(
            "Insufficient historical training observations."
        )

    trading_ids = historical_data.loc[
        training.index,
        TRADING_DAY_COLUMN
    ]

    if not trading_ids.diff().dropna().eq(1).all():
        raise ValueError(
            "Historical training window contains internal gaps."
        )

    return training


def get_supervised_training_window(
    data,
    cutoff,
    horizon,
    contract_name,
    target_type="change",
    min_records=INITIAL_TRAINING_SIZE
):
    """Return historical predictors and realized training labels."""

    validate_horizon(horizon)

    if target_type not in {"level", "change"}:
        raise ValueError(
            f"Unsupported target type: {target_type}"
        )

    cutoff = pd.Timestamp(cutoff)

    target_column = f"target_{target_type}_h{horizon}"

    target_date_column = f"target_date_h{horizon}"

    # Select origins and targets available by the cutoff

    eligible = data.loc[
        (data.index <= cutoff)
        & data[target_date_column].notna()
        & (data[target_date_column] <= cutoff)
    ].copy()

    features = get_feature_frame(
        eligible,
        contract_name
    )

    complete_mask = get_complete_feature_mask(features)

    finite_target_mask = np.isfinite(
        eligible[target_column].to_numpy(dtype=float)
    )

    valid_mask = complete_mask & finite_target_mask

    X = features.loc[valid_mask].copy()

    y = eligible.loc[
        X.index,
        target_column
    ].copy()

    target_dates = eligible.loc[
        X.index,
        target_date_column
    ].copy()

    if len(X) < min_records:
        raise ValueError(
            "Insufficient supervised training observations."
        )

    if not X.index.equals(y.index):
        raise ValueError(
            "Training feature and target alignment failed."
        )

    if not (target_dates <= cutoff).all():
        raise ValueError(
            "Future training labels detected."
        )

    return X, y, target_dates


def get_common_forecast_origins(
    data,
    evaluation_start,
    evaluation_end,
    horizons=HORIZONS
):
    """Identify common labeled origins across forecasting horizons."""

    for horizon in horizons:
        validate_horizon(horizon)

    start = pd.Timestamp(evaluation_start)
    end = pd.Timestamp(evaluation_end)

    if start > end:
        raise ValueError("Invalid evaluation date range.")

    if not horizons:
        raise ValueError("No forecasting horizons supplied.")

    features = get_feature_frame(
        data,
        "multivariate_differences"
    )

    eligible = get_complete_feature_mask(features)

    eligible &= (
        (data.index >= start)
        & (data.index <= end)
    )

    for horizon in horizons:

        eligible &= (
            data[f"target_date_h{horizon}"].notna()
            & np.isfinite(
                data[f"target_level_h{horizon}"]
            )
        )

    origins = data.index[eligible]

    if len(origins) == 0:
        raise ValueError(
            "No common forecast origins available."
        )

    return origins

def get_period_forecast_origins(
    data,
    period_start,
    period_end,
    horizons=HORIZONS
):
    """Return common origins with targets realized within the period."""

    origins = get_common_forecast_origins(
        data=data,
        evaluation_start=period_start,
        evaluation_end=period_end,
        horizons=horizons
    )

    end = pd.Timestamp(period_end)

    eligible = pd.Series(
        True,
        index=origins
    )

    for horizon in horizons:
        target_dates = data.loc[
            origins,
            f"target_date_h{horizon}"
        ]

        eligible &= target_dates <= end

    final_origins = origins[eligible.to_numpy()]

    if len(final_origins) == 0:
        raise ValueError(
            "No forecast origins satisfy period boundaries."
        )

    return final_origins