"""Reusable immutable insert-only Delta persistence utilities."""

from functools import reduce

from uuid import uuid4

from pyspark.sql import functions as F


def validate_unique_keys(dataframe, primary_key):
    """Reject null or duplicated logical keys."""

    if not primary_key:

        raise ValueError("Primary key must not be empty.")

    null_condition = reduce(
        lambda left, right: left | right,
        [
            F.col(column).isNull()
            for column in primary_key
        ]
    )

    if dataframe.filter(null_condition).limit(1).count():

        raise ValueError("NULL logical primary key detected.")

    duplicates = (
        dataframe
        .groupBy(*primary_key)
        .count()
        .filter(F.col("count") > 1)
        .limit(1)
        .count()
    )

    if duplicates:

        raise ValueError("Duplicate logical primary key detected.")


def validate_immutable_payload(
    source,
    target,
    primary_key,
    ignored_columns=("ingested_at",)
):
    """Reject changed payloads associated with existing keys."""

    if source.dtypes != target.dtypes:

        raise ValueError("Source and target schema mismatch.")

    payload_columns = [
        column
        for column in source.columns
        if (
            column not in primary_key
            and column not in ignored_columns
        )
    ]

    if not payload_columns:

        return 0

    source_alias = source.alias("s")

    target_alias = target.alias("t")

    join_condition = reduce(
        lambda left, right: left & right,
        [
            F.col(f"s.{column}").eqNullSafe(
                F.col(f"t.{column}")
            )
            for column in primary_key
        ]
    )

    mismatch_condition = reduce(
        lambda left, right: left | right,
        [
            ~F.col(f"s.{column}").eqNullSafe(
                F.col(f"t.{column}")
            )
            for column in payload_columns
        ]
    )

    conflicts = (
        source_alias
        .join(
            target_alias,
            join_condition,
            "inner"
        )
        .filter(mismatch_condition)
        .limit(1)
        .count()
    )

    if conflicts:

        raise ValueError(
            "Immutable payload conflict detected."
        )

    return conflicts


def merge_insert_only(
    spark,
    source,
    target_table,
    primary_key,
    ignored_columns=("ingested_at",)
):
    """Insert unseen keys while preserving existing records."""

    target = spark.table(target_table)

    validate_unique_keys(source, primary_key)

    validate_unique_keys(target, primary_key)

    validate_immutable_payload(
        source=source,
        target=target,
        primary_key=primary_key,
        ignored_columns=ignored_columns
    )

    source_count = source.count()

    target_count_before = target.count()

    expected_inserts = (
        source
        .select(*primary_key)
        .join(
            target.select(*primary_key),
            on=list(primary_key),
            how="left_anti"
        )
        .count()
    )

    temporary_view = (
        f"merge_source_{uuid4().hex}"
    )

    source.createOrReplaceTempView(
        temporary_view
    )

    merge_condition = " AND ".join(
        f"t.`{column}` = s.`{column}`"
        for column in primary_key
    )

    try:

        merge_result = spark.sql(f"""
            MERGE INTO {target_table} AS t

            USING {temporary_view} AS s

            ON {merge_condition}

            WHEN NOT MATCHED THEN
                INSERT *
        """).collect()

    finally:

        spark.catalog.dropTempView(
            temporary_view
        )

    target_after = spark.table(target_table)

    target_count_after = target_after.count()

    inserted_rows = (
        target_count_after
        - target_count_before
    )

    if inserted_rows != expected_inserts:

        raise RuntimeError(
            "Unexpected inserted row count."
        )

    validate_unique_keys(
        target_after,
        primary_key
    )

    validate_immutable_payload(
        source=source,
        target=target_after,
        primary_key=primary_key,
        ignored_columns=ignored_columns
    )

    missing_keys = (
        source
        .select(*primary_key)
        .join(
            target_after.select(*primary_key),
            on=list(primary_key),
            how="left_anti"
        )
        .count()
    )

    if missing_keys:

        raise RuntimeError(
            "Source keys missing after MERGE."
        )

    return {

        "target_table": target_table,

        "source_rows": source_count,

        "target_rows_before": target_count_before,

        "expected_inserts": expected_inserts,

        "inserted_rows": inserted_rows,

        "skipped_existing_rows": (
            source_count - expected_inserts
        ),

        "target_rows_after": target_count_after

    }