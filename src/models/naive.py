"""Naive Random Walk forecasting benchmark."""

from src.forecasting_config import TARGET_COLUMN

from src.forecasting_data import get_feature_frame

from src.forecasting_predictions import build_prediction_frame


MODEL_NAME = "naive_random_walk"

FEATURE_CONTRACT = "univariate_levels"


def forecast_naive(
    data,
    origins,
    horizon
):
    """Generate Random Walk forecasts for specified origins."""

    # Retrieve approved historical model inputs

    features = get_feature_frame(
        data,
        FEATURE_CONTRACT
    )

    # Predict the last observed spread level

    predicted_levels = features.loc[
        origins,
        TARGET_COLUMN
    ].copy()

    # Standardize forecasting outputs

    return build_prediction_frame(
        data=data,
        model=MODEL_NAME,
        horizon=horizon,
        origins=origins,
        predictions=predicted_levels,
        prediction_type="level"
    )