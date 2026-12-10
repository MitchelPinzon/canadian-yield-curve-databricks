"""Shared feature contracts adapted from the Group 5 Capstone."""

# Original Round 3 Capstone feature specification

ROUND3_FEATURES = [

    "yield_spread_10y_2y",
    "overnight_rate",
    "us_treasury_10y",
    "fed_funds_rate",
    "cpi_yoy",
    "usdcad"

]

# Map original feature names to Databricks Gold

ORIGINAL_TO_GOLD_FEATURES = {

    "yield_spread_10y_2y": "yield_spread_10y_2y",

    "overnight_rate": "overnight_rate",

    "us_treasury_10y": "us_yield_10y",

    "fed_funds_rate": "us_federal_funds_rate",

    "cpi_yoy": "cpi_yoy",

    "usdcad": "usdcad"

}

# Define governed shared level features

SHARED_LEVEL_FEATURES = [

    ORIGINAL_TO_GOLD_FEATURES[column]

    for column in ROUND3_FEATURES

]

# Define governed shared differenced features

SHARED_DIFFERENCE_FEATURES = [

    f"d_{column}"

    for column in SHARED_LEVEL_FEATURES

]

# Define approved base model input contracts

MODEL_FEATURE_CONTRACTS = {

    "univariate_levels": [
        "yield_spread_10y_2y"
    ],

    "univariate_differences": [
        "d_yield_spread_10y_2y"
    ],

    "multivariate_levels":
        SHARED_LEVEL_FEATURES.copy(),

    "multivariate_differences":
        SHARED_DIFFERENCE_FEATURES.copy()

}


def get_model_features(contract_name):

    """Return a copy of an approved model feature contract."""

    if contract_name not in MODEL_FEATURE_CONTRACTS:

        raise ValueError(

            f"Unknown feature contract: {contract_name}"

        )

    return MODEL_FEATURE_CONTRACTS[
        contract_name
    ].copy()


def validate_feature_contract(
    feature_columns,
    available_columns
):

    """Validate an approved historical feature specification."""

    approved_columns = set(

        SHARED_LEVEL_FEATURES

        + SHARED_DIFFERENCE_FEATURES

    )

    missing_columns = (

        set(feature_columns)

        - set(available_columns)

    )

    unapproved_columns = (

        set(feature_columns)

        - approved_columns

    )

    if missing_columns or unapproved_columns:

        raise ValueError(

            "Invalid model feature contract. "

            f"Missing: {sorted(missing_columns)}. "

            f"Unapproved: {sorted(unapproved_columns)}."

        )

    if not feature_columns:

        raise ValueError(
            "Model feature contract is empty."
        )

    if len(feature_columns) != len(set(feature_columns)):

        raise ValueError(
            "Duplicate model features."
        )

    return True