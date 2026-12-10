"""Shared MLflow tracking utilities for forecasting experiments."""

import math
import tempfile

from pathlib import Path

import mlflow

from src.forecasting_config import (
    FORECASTING_SOURCE_TABLE,
    EVALUATION_PROTOCOL
)

from src.forecasting_metrics import (
    evaluate_prediction_frame
)

from src.forecasting_validation import (
    validate_horizon
)


def initialize_experiment(project_root):
    """Configure a Databricks-hosted workspace experiment."""

    mlflow.set_tracking_uri("databricks")

    experiment_path = str(
        Path(project_root).parent
        / "Canadian Yield Curve Forecasting"
    )

    experiment = mlflow.set_experiment(
        experiment_path
    )

    return experiment


def get_source_delta_version(
    spark,
    source_table=FORECASTING_SOURCE_TABLE
):
    """Retrieve the latest Delta table version."""

    history = spark.sql(
        f"DESCRIBE HISTORY {source_table}"
    )

    return int(
        history
        .select("version")
        .orderBy("version", ascending=False)
        .first()["version"]
    )


def log_forecasting_run(
    experiment_id,
    predictions,
    model_name,
    horizon,
    evaluation_period,
    source_version,
    model_params=None,
    feature_columns=None,
    run_type="model_evaluation"
):
    """Track one model, horizon and evaluation period."""

    validate_horizon(horizon)

    if evaluation_period not in {"validation", "test"}:
        raise ValueError("Invalid evaluation period.")

    if run_type not in {
        "model_evaluation",
        "framework_validation"
    }:
        raise ValueError("Invalid run type.")

    if set(predictions["model"]) != {model_name}:
        raise ValueError("Prediction model mismatch.")

    if set(predictions["horizon"]) != {horizon}:
        raise ValueError("Prediction horizon mismatch.")

    # Evaluate standardized forecasting results

    metrics = evaluate_prediction_frame(predictions)

    # Define common experiment parameters

    parameters = {
        "model": model_name,
        "horizon": horizon,
        "evaluation_period": evaluation_period,
        "source_table": FORECASTING_SOURCE_TABLE,
        "source_delta_version": source_version,
        "evaluation_protocol": EVALUATION_PROTOCOL,
        "first_forecast_origin": str(
            predictions["forecast_origin"].min()
        ),
        "last_forecast_origin": str(
            predictions["forecast_origin"].max()
        ),
        "latest_target_date": str(
            predictions["target_date"].max()
        )
    }

    # Include model-specific parameters

    if model_params:

        overlapping = (
            set(parameters) & set(model_params)
        )

        if overlapping:
            raise ValueError(
                f"Reserved parameter names: {overlapping}"
            )

        parameters.update(model_params)

    # Create a tracked evaluation run

    run_name = (
        f"{model_name}_h{horizon}_{evaluation_period}"
    )

    with mlflow.start_run(
        experiment_id=experiment_id,
        run_name=run_name
    ) as run:

        mlflow.set_tags({
            "run_type": run_type,
            "project": "canadian_yield_curve",
            "model": model_name,
            "evaluation_protocol": EVALUATION_PROTOCOL
        })

        mlflow.log_params(parameters)

        # Log only defined finite metrics

        finite_metrics = {
            name: float(value)
            for name, value in metrics.items()
            if math.isfinite(float(value))
        }

        mlflow.log_metrics(finite_metrics)

        # Preserve undefined metric names for transparency

        undefined_metrics = [
            name
            for name in metrics
            if name not in finite_metrics
        ]

        mlflow.log_dict(
            {
                "feature_columns": (
                    list(feature_columns)
                    if feature_columns is not None
                    else []
                ),
                "undefined_metrics": undefined_metrics,
                "mlflow_version": mlflow.__version__
            },
            "configuration/model_configuration.json"
        )

        # Persist prediction-level results as an artifact

        with tempfile.TemporaryDirectory() as directory:

            prediction_path = (
                Path(directory) / "predictions.csv"
            )

            predictions.to_csv(
                prediction_path,
                index=False
            )

            mlflow.log_artifact(
                str(prediction_path),
                artifact_path="predictions"
            )

        run_id = run.info.run_id

    return run_id, metrics