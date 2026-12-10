"""Shared configuration for Canadian yield curve forecasting."""

# Governed analytical source

FORECASTING_SOURCE_TABLE = (
    "canadian_yield_curve.gold.forecasting_dataset"
)

# Historical dataset scope

START_DATE = "2009-01-02"

END_DATE = "2026-06-30"

# Financial calendar attributes

DATE_COLUMN = "observation_date"

TRADING_DAY_COLUMN = "trading_day_id"

# Primary forecasting variable

TARGET_COLUMN = "yield_spread_10y_2y"

# Forecasting horizons in Canadian reference-calendar steps

HORIZONS = (1, 5, 20)

PRIMARY_HORIZON = 20

# Original Capstone reference configuration

INITIAL_TRAINING_SIZE = 500

ORIGINAL_LOOKBACK = 20

# Numerical reproducibility

RANDOM_SEED = 42

TOLERANCE = 1e-10

# Chronological evaluation protocol

DEVELOPMENT_END = "2022-12-31"

VALIDATION_START = "2023-01-01"
VALIDATION_END = "2023-12-31"

TEST_START = "2024-01-01"
TEST_END = END_DATE

EVALUATION_PROTOCOL = "expanding_window_v1"