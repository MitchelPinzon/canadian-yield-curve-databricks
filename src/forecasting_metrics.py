"""Shared evaluation metrics for yield spread forecasting."""

import numpy as np
import pandas as pd

from src.forecasting_config import TOLERANCE


def get_direction(changes, tolerance=TOLERANCE):
    """Classify positive, negative and effectively zero changes."""

    changes = np.asarray(changes, dtype=float)

    return np.where(
        np.abs(changes) <= tolerance,
        0,
        np.sign(changes)
    )


def calculate_forecasting_metrics(
    actual,
    predicted,
    origin
):
    """Evaluate future spread level predictions."""

    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    origin = np.asarray(origin, dtype=float)

    if not (
        actual.ndim == predicted.ndim == origin.ndim == 1
    ):
        raise ValueError(
            "Forecasting inputs must be one-dimensional."
        )

    if not (
        len(actual) == len(predicted) == len(origin)
    ):
        raise ValueError(
            "Forecasting input lengths do not match."
        )

    if len(actual) == 0:
        raise ValueError(
            "Forecasting evaluation sample is empty."
        )

    if not all(
        np.isfinite(values).all()
        for values in [actual, predicted, origin]
    ):
        raise ValueError(
            "Invalid numeric forecasting inputs."
        )

    # Positive error represents overprediction

    errors = predicted - actual

    rmse = float(
        np.sqrt(np.mean(errors ** 2))
    )

    mae = float(
        np.mean(np.abs(errors))
    )

    mean_error = float(
        np.mean(errors)
    )

    # Compare forecasted and realized changes

    actual_direction = get_direction(
        actual - origin
    )

    predicted_direction = get_direction(
        predicted - origin
    )

    directional_accuracy = float(
        np.mean(
            actual_direction == predicted_direction
        ) * 100
    )

    # Random Walk predicts the current spread level

    naive_rmse = float(
        np.sqrt(
            np.mean((origin - actual) ** 2)
        )
    )

    if naive_rmse > TOLERANCE:

        relative_rmse = rmse / naive_rmse

        rmse_skill_score = 1 - relative_rmse

    else:

        relative_rmse = np.nan

        rmse_skill_score = np.nan

    return {
        "observations": len(actual),
        "rmse": rmse,
        "mae": mae,
        "mean_error": mean_error,
        "directional_accuracy_pct": directional_accuracy,
        "naive_rmse": naive_rmse,
        "relative_rmse": relative_rmse,
        "rmse_skill_score": rmse_skill_score
    }


def evaluate_prediction_frame(predictions):
    """Evaluate one aligned model and horizon prediction frame."""

    required_columns = [
        "forecast_origin",
        "target_date",
        "origin_level",
        "actual_level",
        "predicted_level"
    ]

    missing_columns = (
        set(required_columns)
        - set(predictions.columns)
    )

    if missing_columns:
        raise ValueError(
            f"Missing prediction columns: {sorted(missing_columns)}"
        )

    if predictions.empty:
        raise ValueError("Prediction frame is empty.")

    for column in ["model", "horizon"]:

        if column in predictions.columns:

            if predictions[column].nunique(dropna=False) != 1:
                raise ValueError(
                    f"Evaluate one {column} at a time."
                )

    if predictions["forecast_origin"].duplicated().any():
        raise ValueError(
            "Duplicate forecast origins detected."
        )

    origin_dates = pd.to_datetime(
        predictions["forecast_origin"]
    )

    target_dates = pd.to_datetime(
        predictions["target_date"]
    )

    if origin_dates.isna().any() or target_dates.isna().any():
        raise ValueError(
            "Missing forecasting dates."
        )

    if not (target_dates > origin_dates).all():
        raise ValueError(
            "Invalid forecast target dates."
        )

    return calculate_forecasting_metrics(
        actual=predictions["actual_level"],
        predicted=predictions["predicted_level"],
        origin=predictions["origin_level"]
    )