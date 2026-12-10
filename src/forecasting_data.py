"""Load and validate governed forecasting datasets."""

import numpy as np
import pandas as pd

from src.forecasting_config import (

    FORECASTING_SOURCE_TABLE,
    DATE_COLUMN,
    TRADING_DAY_COLUMN,
    TARGET_COLUMN,
    HORIZONS

)

from src.model_features import (

    SHARED_LEVEL_FEATURES,
    SHARED_DIFFERENCE_FEATURES,
    get_model_features,
    validate_feature_contract

)


def load_forecasting_data(
    spark,
    source_table=FORECASTING_SOURCE_TABLE,
    max_records=100_000,
    source_version=None
):

    """Load a bounded, chronological forecasting dataset."""

    historical_columns = [

        DATE_COLUMN,

        TRADING_DAY_COLUMN,

        *SHARED_LEVEL_FEATURES,

        *SHARED_DIFFERENCE_FEATURES

    ]

    target_columns = [

        f"target_{target_type}_h{horizon}"

        for horizon in HORIZONS

        for target_type in [
            "date",
            "level",
            "change"
        ]

    ]

    required_columns = (

        historical_columns

        + target_columns

    )

    # Support reproducible Delta snapshot consumption

    if source_version is None:

        source = spark.table(source_table)

    else:

        source = (
            spark.read
            .format("delta")
            .option("versionAsOf", source_version)
            .table(source_table)
        )

    missing_columns = (

        set(required_columns)

        - set(source.columns)

    )

    if missing_columns:

        raise ValueError(

            f"Missing required columns: "
            f"{sorted(missing_columns)}"

        )

    selected = (

        source

        .select(*required_columns)

        .orderBy(DATE_COLUMN)

    )

    source_count = selected.count()

    if source_count == 0:

        raise ValueError(
            "Forecasting source is empty."
        )

    if source_count > max_records:

        raise ValueError(

            "Forecasting source exceeds the "

            "configured local collection limit."

        )

    data = selected.toPandas()

    # Normalize calendar and target dates

    data[DATE_COLUMN] = pd.to_datetime(

        data[DATE_COLUMN]

    )

    for horizon in HORIZONS:

        column = f"target_date_h{horizon}"

        data[column] = pd.to_datetime(

            data[column]

        )

    # Establish chronological financial index

    data = (

        data

        .set_index(DATE_COLUMN)

        .sort_index()

    )

    # Validate local data integrity

    if len(data) != source_count:

        raise ValueError(
            "Spark-to-Pandas record count mismatch."
        )

    if data.index.hasnans or not data.index.is_unique:

        raise ValueError(
            "Invalid or duplicate financial dates."
        )

    if not data.index.is_monotonic_increasing:

        raise ValueError(
            "Financial dates are not chronological."
        )

    expected_ids = np.arange(

        1,

        len(data) + 1

    )

    if not np.array_equal(

        data[TRADING_DAY_COLUMN].to_numpy(),

        expected_ids

    ):

        raise ValueError(
            "Invalid financial calendar sequence."
        )

    if not np.isfinite(
        data[TARGET_COLUMN].to_numpy(dtype=float)
    ).all():

        raise ValueError(
            "Invalid primary spread observations."
        )

    return data


def get_feature_frame(
    data,
    contract_name
):

    """Select approved historical model inputs only."""

    feature_columns = get_model_features(

        contract_name

    )

    validate_feature_contract(

        feature_columns,

        data.columns

    )

    return data.loc[:, feature_columns].copy()