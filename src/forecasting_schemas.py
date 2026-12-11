"""Explicit Spark schemas for governed forecasting data products."""

from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    IntegerType,
    LongType,
    DoubleType,
    DateType,
    TimestampType
)


FORECAST_PREDICTIONS_SCHEMA = StructType([

    StructField("run_id", StringType(), False),

    StructField("model", StringType(), False),

    StructField("evaluation_period", StringType(), False),

    StructField("evaluation_protocol", StringType(), False),

    StructField("source_table", StringType(), False),

    StructField("source_delta_version", LongType(), False),

    StructField("horizon", IntegerType(), False),

    StructField("forecast_origin", DateType(), False),

    StructField("target_date", DateType(), False),

    StructField("origin_level", DoubleType(), False),

    StructField("actual_level", DoubleType(), False),

    StructField("predicted_level", DoubleType(), False),

    StructField("actual_change", DoubleType(), False),

    StructField("predicted_change", DoubleType(), False),

    StructField("forecast_error", DoubleType(), False),

    StructField("diagnostics_json", StringType(), False),

    StructField("ingested_at", TimestampType(), False)

])


FORECAST_METRICS_SCHEMA = StructType([

    StructField("run_id", StringType(), False),

    StructField("experiment_id", StringType(), False),

    StructField("run_name", StringType(), False),

    StructField("model", StringType(), False),

    StructField("evaluation_period", StringType(), False),

    StructField("evaluation_protocol", StringType(), False),

    StructField("source_table", StringType(), False),

    StructField("source_delta_version", LongType(), False),

    StructField("horizon", IntegerType(), False),

    StructField("observations", LongType(), False),

    StructField("rmse", DoubleType(), False),

    StructField("mae", DoubleType(), False),

    StructField("mean_error", DoubleType(), False),

    StructField("directional_accuracy_pct", DoubleType(), False),

    StructField("naive_rmse", DoubleType(), False),

    StructField("relative_rmse", DoubleType(), True),

    StructField("rmse_skill_score", DoubleType(), True),

    StructField("first_forecast_origin", DateType(), False),

    StructField("last_forecast_origin", DateType(), False),

    StructField("latest_target_date", DateType(), False),

    StructField("run_start_at", TimestampType(), False),

    StructField("run_end_at", TimestampType(), False),

    StructField("model_parameters_json", StringType(), False),

    StructField("ingested_at", TimestampType(), False)

])


PREDICTION_PRIMARY_KEY = (
    "run_id",
    "forecast_origin"
)


METRICS_PRIMARY_KEY = (
    "run_id",
)