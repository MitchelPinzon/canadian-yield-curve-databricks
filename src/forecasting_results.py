"""Normalize and reconcile historical forecasting results."""

import json

import numpy as np
import pandas as pd

from src.forecasting_config import TOLERANCE

from src.forecasting_metrics import (
    evaluate_prediction_frame
)


PREDICTION_COLUMNS = [
    "model",
    "horizon",
    "forecast_origin",
    "target_date",
    "origin_level",
    "actual_level",
    "predicted_level",
    "actual_change",
    "predicted_change",
    "forecast_error"
]


NUMERIC_PREDICTION_COLUMNS = [
    "origin_level",
    "actual_level",
    "predicted_level",
    "actual_change",
    "predicted_change",
    "forecast_error"
]


METRIC_COLUMNS = [
    "observations",
    "rmse",
    "mae",
    "mean_error",
    "directional_accuracy_pct",
    "naive_rmse",
    "relative_rmse",
    "rmse_skill_score"
]


def normalize_json_value(value):
    """Convert scalar diagnostic values into valid JSON values."""

    if pd.isna(value):
        return None

    if isinstance(value, pd.Timestamp):
        return value.isoformat()

    if isinstance(value, np.generic):
        value = value.item()

    if isinstance(value, float) and not np.isfinite(value):
        raise ValueError("Non-finite diagnostic value.")

    return value


def serialize_diagnostics(row, diagnostic_columns):
    """Preserve model-specific diagnostics as deterministic JSON."""

    diagnostics = {
        column: normalize_json_value(row[column])
        for column in diagnostic_columns
    }

    return json.dumps(
        diagnostics,
        sort_keys=True,
        allow_nan=False
    )


def normalize_prediction_artifact(
    predictions,
    run,
    expected_observations
):
    """Normalize a prediction artifact and attach run lineage."""

    predictions = predictions.copy()

    params = run.data.params

    missing_columns = (
        set(PREDICTION_COLUMNS)
        - set(predictions.columns)
    )

    if missing_columns:
        raise ValueError(
            f"Missing prediction columns: {missing_columns}"
        )

    if not predictions.columns.is_unique:
        raise ValueError("Duplicate artifact columns.")

    if len(predictions) != expected_observations:
        raise ValueError("Unexpected prediction count.")

    # Validate artifact identity against MLflow metadata

    if not predictions["model"].eq(params["model"]).all():
        raise ValueError("Artifact model mismatch.")

    horizon_values = pd.to_numeric(
        predictions["horizon"],
        errors="raise"
    )

    if not horizon_values.eq(int(params["horizon"])).all():
        raise ValueError("Artifact horizon mismatch.")

    predictions["horizon"] = horizon_values.astype(int)

    # Normalize financial observation dates

    for column in ["forecast_origin", "target_date"]:

        predictions[column] = pd.to_datetime(
            predictions[column],
            errors="raise",
            utc=True
        ).dt.tz_convert(None)

        if predictions[column].isna().any():
            raise ValueError(f"Missing dates in {column}.")

        if not predictions[column].eq(
            predictions[column].dt.normalize()
        ).all():
            raise ValueError(f"Unexpected time component in {column}.")

    if predictions["forecast_origin"].duplicated().any():
        raise ValueError("Duplicate forecast origins.")

    if not (
        predictions["target_date"]
        > predictions["forecast_origin"]
    ).all():
        raise ValueError("Invalid forecast target dates.")

    # Normalize and validate numeric prediction values

    for column in NUMERIC_PREDICTION_COLUMNS:

        predictions[column] = pd.to_numeric(
            predictions[column],
            errors="raise"
        ).astype(float)

    if not np.isfinite(
        predictions[NUMERIC_PREDICTION_COLUMNS].to_numpy()
    ).all():
        raise ValueError("Invalid numerical predictions.")

    # Validate prediction arithmetic

    arithmetic_checks = {

        "actual_change": (
            predictions["actual_level"]
            - predictions["origin_level"]
        ),

        "predicted_change": (
            predictions["predicted_level"]
            - predictions["origin_level"]
        ),

        "forecast_error": (
            predictions["predicted_level"]
            - predictions["actual_level"]
        )
    }

    for column, expected_values in arithmetic_checks.items():

        if not np.allclose(
            predictions[column],
            expected_values,
            atol=TOLERANCE,
            rtol=0
        ):
            raise ValueError(
                f"Inconsistent prediction arithmetic: {column}"
            )

    # Separate model-specific diagnostic fields

    diagnostic_columns = [
        column
        for column in predictions.columns
        if column not in PREDICTION_COLUMNS
    ]

    diagnostics_json = predictions.apply(
        lambda row: serialize_diagnostics(
            row,
            diagnostic_columns
        ),
        axis=1
    )

    normalized = predictions[PREDICTION_COLUMNS].copy()

    normalized["diagnostics_json"] = diagnostics_json

    # Attach run-level lineage

    normalized["run_id"] = run.info.run_id

    normalized["evaluation_period"] = (
        params["evaluation_period"]
    )

    normalized["evaluation_protocol"] = (
        params["evaluation_protocol"]
    )

    normalized["source_table"] = params["source_table"]

    normalized["source_delta_version"] = int(
        params["source_delta_version"]
    )

    # Reconcile date boundaries against recorded metadata

    date_checks = {

        "first_forecast_origin":
            normalized["forecast_origin"].min(),

        "last_forecast_origin":
            normalized["forecast_origin"].max(),

        "latest_target_date":
            normalized["target_date"].max()
    }

    for parameter, actual_date in date_checks.items():

        if actual_date != pd.Timestamp(params[parameter]):
            raise ValueError(
                f"Run date boundary mismatch: {parameter}"
            )

    return normalized.sort_values(
        "forecast_origin"
    ).reset_index(drop=True)


def reconcile_run_metrics(predictions, run):
    """Recalculate metrics and reconcile them against MLflow."""

    recalculated = evaluate_prediction_frame(
        predictions
    )

    recorded = run.data.metrics

    results = []

    for metric_name in METRIC_COLUMNS:

        if metric_name not in recorded:
            raise ValueError(
                f"Missing recorded metric: {metric_name}"
            )

        recorded_value = float(recorded[metric_name])

        recalculated_value = float(
            recalculated[metric_name]
        )

        if not np.isfinite(
            [recorded_value, recalculated_value]
        ).all():
            raise ValueError(
                f"Invalid metric: {metric_name}"
            )

        difference = abs(
            recorded_value - recalculated_value
        )

        matches = bool(
            np.isclose(
                recorded_value,
                recalculated_value,
                atol=TOLERANCE,
                rtol=0
            )
        )

        results.append({
            "run_id": run.info.run_id,
            "metric": metric_name,
            "recorded_value": recorded_value,
            "recalculated_value": recalculated_value,
            "absolute_difference": difference,
            "matches": matches
        })

    reconciliation = pd.DataFrame(results)

    if not reconciliation["matches"].all():
        raise ValueError(
            f"Metric reconciliation failed: {run.info.run_id}"
        )

    return reconciliation


def build_run_metrics_record(run):
    """Construct a normalized evaluation metrics record."""

    params = run.data.params

    metrics = run.data.metrics

    if run.info.start_time is None or run.info.end_time is None:
        raise ValueError("Missing completed run timestamps.")

    observations = float(metrics["observations"])

    if observations <= 0 or not observations.is_integer():
        raise ValueError("Invalid observation count.")

    record = {
        "run_id": run.info.run_id,
        "experiment_id": run.info.experiment_id,
        "run_name": run.info.run_name,
        "model": params["model"],
        "evaluation_period": params["evaluation_period"],
        "evaluation_protocol": params["evaluation_protocol"],
        "source_table": params["source_table"],
        "source_delta_version": int(
            params["source_delta_version"]
        ),
        "horizon": int(params["horizon"]),
        "observations": int(observations)
    }

    for column in METRIC_COLUMNS:

        if column != "observations":

            record[column] = float(metrics[column])

    for column in [
        "first_forecast_origin",
        "last_forecast_origin",
        "latest_target_date"
    ]:

        record[column] = pd.Timestamp(
            params[column]
        )

    record["run_start_at"] = pd.to_datetime(
        run.info.start_time,
        unit="ms",
        utc=True
    )

    record["run_end_at"] = pd.to_datetime(
        run.info.end_time,
        unit="ms",
        utc=True
    )

    if record["run_end_at"] < record["run_start_at"]:
        raise ValueError("Invalid run execution timestamps.")

    record["model_parameters_json"] = json.dumps(
        dict(params),
        sort_keys=True,
        allow_nan=False
    )

    return record