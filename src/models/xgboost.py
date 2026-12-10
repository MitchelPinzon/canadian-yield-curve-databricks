"""XGBoost forecasting adapted from the Group 5 Capstone."""

import warnings

import numpy as np
import pandas as pd

from xgboost import XGBRegressor

from src.forecasting_config import (
    TARGET_COLUMN,
    HORIZONS,
    INITIAL_TRAINING_SIZE,
    RANDOM_SEED
)

from src.model_features import get_model_features

from src.forecasting_predictions import (
    build_prediction_frame
)


MODEL_NAME = "xgboost"

FEATURE_CONTRACT = "multivariate_differences"

BASE_FEATURES = get_model_features(
    FEATURE_CONTRACT
)

DIFFERENCE_COLUMN = f"d_{TARGET_COLUMN}"

LAGS = (1, 2, 3, 4, 5, 10, 20)

ROLLING_WINDOWS = (5, 20)

REFIT_POLICY = "monthly"

# Fixed configuration for the resource-conscious adaptation.
# No validation or test-driven hyperparameter search.

MODEL_PARAMS = {
    "objective": "reg:squarederror",
    "max_depth": 2,
    "learning_rate": 0.01,
    "n_estimators": 300,
    "subsample": 1.0,
    "colsample_bytree": 1.0,
    "min_child_weight": 1.0,
    "reg_lambda": 0.5,
    "reg_alpha": 0.0,
    "random_state": RANDOM_SEED,
    "tree_method": "hist",
    "n_jobs": 2,
    "verbosity": 0
}


def engineer_xgboost_features(data):
    """Construct strictly causal tabular predictors."""

    if (
        not data.index.is_unique
        or not data.index.is_monotonic_increasing
    ):
        raise ValueError("Invalid source index.")

    # Preserve the original financial calendar

    if not np.all(
        np.diff(data["trading_day_id"].to_numpy()) == 1
    ):
        raise ValueError("Non-contiguous financial calendar.")

    features = {}

    # Lagged financial differences

    for column in BASE_FEATURES:

        for lag in LAGS:

            features[f"{column}_lag{lag}"] = (
                data[column].shift(lag)
            )

    # Strictly historical rolling statistics

    target = data[DIFFERENCE_COLUMN].shift(1)

    overnight = data["d_overnight_rate"].shift(1)

    us_yield = data["d_us_yield_10y"].shift(1)

    for window in ROLLING_WINDOWS:

        features[f"vol_target_{window}d"] = (
            target.rolling(window).std()
        )

        features[f"mom_target_{window}d"] = (
            target.rolling(window).sum()
        )

        features[f"vol_overnight_{window}d"] = (
            overnight.rolling(window).std()
        )

        features[f"vol_ust_{window}d"] = (
            us_yield.rolling(window).std()
        )

    feature_frame = pd.DataFrame(
        features,
        index=data.index
    )

    if feature_frame.shape[1] != 50:
        raise ValueError("Unexpected feature count.")

    return feature_frame


def get_xgboost_training_window(
    data,
    features,
    cutoff,
    horizon
):
    """Return only supervised labels realized by the cutoff."""

    if horizon not in HORIZONS:
        raise ValueError("Invalid forecasting horizon.")

    cutoff = pd.Timestamp(cutoff)

    target_column = f"target_change_h{horizon}"

    target_date_column = f"target_date_h{horizon}"

    complete_features = pd.Series(
        np.isfinite(features.to_numpy()).all(axis=1),
        index=features.index
    )

    eligible = (
        (data.index <= cutoff)
        & data[target_date_column].notna()
        & (data[target_date_column] <= cutoff)
        & np.isfinite(data[target_column])
        & complete_features
    )

    X_train = features.loc[eligible].copy()

    y_train = data.loc[
        eligible,
        target_column
    ].copy()

    target_dates = data.loc[
        eligible,
        target_date_column
    ].copy()

    if len(X_train) < INITIAL_TRAINING_SIZE:
        raise ValueError("Insufficient training observations.")

    if not X_train.index.equals(y_train.index):
        raise ValueError("Training index mismatch.")

    if target_dates.max() > cutoff:
        raise ValueError("Future training label detected.")

    return X_train, y_train, target_dates


def forecast_xgboost(
    data,
    features,
    origins,
    horizons=HORIZONS
):
    """Generate direct forecasts using monthly model refits."""

    origins = pd.DatetimeIndex(origins)

    if (
        origins.empty
        or not origins.is_unique
        or not origins.is_monotonic_increasing
    ):
        raise ValueError("Invalid forecast origins.")

    if not horizons or not set(horizons).issubset(HORIZONS):
        raise ValueError("Invalid forecasting horizons.")

    if not features.index.equals(data.index):
        raise ValueError("Source and feature index mismatch.")

    prediction_parts = {
        horizon: []
        for horizon in horizons
    }

    fit_diagnostics = []

    # Group forecast origins by calendar month

    monthly_blocks = origins.to_period("M").unique()

    for month in monthly_blocks:

        block_origins = origins[
            origins.to_period("M") == month
        ]

        # Refit using information available on the
        # first evaluated forecast origin of the month

        training_cutoff = block_origins.min()

        X_predict = features.loc[block_origins].copy()

        if not np.isfinite(X_predict.to_numpy()).all():
            raise ValueError(
                f"Incomplete inference features for {month}."
            )

        for horizon in horizons:

            X_train, y_train, target_dates = (
                get_xgboost_training_window(
                    data=data,
                    features=features,
                    cutoff=training_cutoff,
                    horizon=horizon
                )
            )

            # Train a separate model for each horizon

            with warnings.catch_warnings(record=True) as captured:

                warnings.simplefilter("always")

                model = XGBRegressor(**MODEL_PARAMS)

                model.fit(
                    X_train,
                    y_train
                )

                predicted_changes = model.predict(
                    X_predict
                )

            if not np.isfinite(predicted_changes).all():
                raise ValueError(
                    f"Invalid XGBoost forecasts for {month}."
                )

            predictions = pd.Series(
                predicted_changes,
                index=block_origins
            )

            frame = build_prediction_frame(
                data=data,
                model=MODEL_NAME,
                horizon=horizon,
                origins=block_origins,
                predictions=predictions,
                prediction_type="change"
            )

            model_fit_id = f"{month}_h{horizon}"

            diagnostics = {
                "model_fit_id": model_fit_id,
                "training_month": str(month),
                "training_cutoff": training_cutoff,
                "training_records": len(X_train),
                "latest_training_origin": X_train.index.max(),
                "latest_training_target": target_dates.max(),
                "warning_count": len(captured),
                "warnings": " | ".join(
                    str(item.message)
                    for item in captured
                )
            }

            for key, value in diagnostics.items():

                frame[key] = value

            prediction_parts[horizon].append(frame)

            fit_diagnostics.append({
                "horizon": horizon,
                "predictions_generated": len(block_origins),
                **diagnostics
            })

        print(
            f"Processed {month} | "
            f"{len(block_origins)} origins | "
            f"{len(horizons)} model fits."
        )

    prediction_frames = {

        horizon: pd.concat(
            frames,
            ignore_index=True
        )

        for horizon, frames in prediction_parts.items()
    }

    diagnostics_frame = pd.DataFrame(
        fit_diagnostics
    )

    return prediction_frames, diagnostics_frame