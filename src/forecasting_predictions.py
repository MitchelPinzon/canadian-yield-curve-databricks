"""Standardized prediction outputs and alignment validation."""

import numpy as np
import pandas as pd

from src.forecasting_config import (
    TARGET_COLUMN,
    TOLERANCE
)

from src.forecasting_validation import validate_horizon


def build_prediction_frame(
    data,
    model,
    horizon,
    origins,
    predictions,
    prediction_type="level"
):
    """Construct standardized historical forecasting results."""

    validate_horizon(horizon)

    if prediction_type not in {"level", "change"}:

        raise ValueError(
            f"Unsupported prediction type: {prediction_type}"
        )

    origins = pd.DatetimeIndex(origins)

    if not origins.is_unique or not origins.is_monotonic_increasing:

        raise ValueError(
            "Forecast origins must be unique and chronological."
        )

    if isinstance(predictions, pd.Series):

        if not predictions.index.equals(origins):

            raise ValueError(
                "Prediction index does not match forecast origins."
            )

    predictions = np.asarray(
        predictions,
        dtype=float
    )

    if predictions.ndim != 1 or len(predictions) != len(origins):

        raise ValueError(
            "Prediction and origin dimensions do not match."
        )

    if len(origins) == 0 or not np.isfinite(predictions).all():

        raise ValueError(
            "Empty or invalid predictions."
        )

    reference = data.loc[origins]

    origin_levels = reference[TARGET_COLUMN].to_numpy(
        dtype=float
    )

    actual_levels = reference[
        f"target_level_h{horizon}"
    ].to_numpy(dtype=float)

    target_dates = reference[
        f"target_date_h{horizon}"
    ]

    if target_dates.isna().any():

        raise ValueError(
            "Unrealized evaluation targets."
        )

    if not np.isfinite(actual_levels).all():

        raise ValueError(
            "Invalid realized target values."
        )

    if prediction_type == "change":

        predicted_levels = origin_levels + predictions

    else:

        predicted_levels = predictions

    return pd.DataFrame({

        "model": model,

        "horizon": horizon,

        "forecast_origin": origins,

        "target_date": target_dates.to_numpy(),

        "origin_level": origin_levels,

        "actual_level": actual_levels,

        "predicted_level": predicted_levels,

        "actual_change": actual_levels - origin_levels,

        "predicted_change": predicted_levels - origin_levels,

        "forecast_error": predicted_levels - actual_levels

    })


def validate_prediction_alignment(
    reference_predictions,
    candidate_predictions
):
    """Require identical forecast origins and realized outcomes."""

    keys = [
        "forecast_origin",
        "target_date",
        "horizon"
    ]

    reference = reference_predictions.sort_values(
        keys
    ).reset_index(drop=True)

    candidate = candidate_predictions.sort_values(
        keys
    ).reset_index(drop=True)

    if reference.empty or candidate.empty:

        raise ValueError(
            "Prediction comparison cannot be empty."
        )

    if (
        reference.duplicated(keys).any()
        or candidate.duplicated(keys).any()
    ):

        raise ValueError(
            "Duplicate prediction keys."
        )

    if not reference[keys].equals(candidate[keys]):

        raise ValueError(
            "Forecast origin or target alignment mismatch."
        )

    for column in [
        "origin_level",
        "actual_level",
        "actual_change"
    ]:

        if not np.allclose(

            reference[column].to_numpy(dtype=float),

            candidate[column].to_numpy(dtype=float),

            atol=TOLERANCE,

            rtol=0

        ):

            raise ValueError(
                f"Realized value mismatch: {column}"
            )

    return True