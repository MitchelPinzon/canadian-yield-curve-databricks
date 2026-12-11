
# Business Rules and Analytical Standards

## Project

**End-to-End Data Engineering & Analytics Solution for Canadian Yield Curve Forecasting**

## 1. Purpose

This document defines the business rules, financial data
interpretation standards, and analytical validation criteria
implemented throughout the solution.

Its objectives are to:

- Establish consistent financial data definitions.
- Translate analytical requirements into explicit rules.
- Ensure reproducible transformations.
- Support reliable downstream data consumption.
- Maintain traceability between requirements, implementation,
  and validation evidence.

This document evolves as additional data sources and
analytical models are integrated.

## 2. Business Rule Register

| Rule ID | Description | Layer | Status |
|---|---|---|---|
| BR-BOC-001 | Historical USD/CAD harmonization | Silver | Implemented |
| BR-BOC-002 | Daily financial observation grain | Silver | Implemented |
| BR-BOC-003 | Complete yield curve definition | Silver | Implemented |
| BR-BOC-004 | Missing financial observation treatment | Silver | Implemented |
| BR-BOC-005 | Financial indicator standardization | Silver | Implemented |
| BR-BOC-006 | Overnight rate availability | Silver | Implemented |
| BR-BOC-007 | Exchange rate availability and consistency | Silver | Implemented |
| BR-GOLD-001 | Reference financial calendar | Gold | Proposed |
| BR-GOLD-002 | Prevention of temporal information leakage | Gold | Proposed |

---

## 3. Bank of Canada Business Rules

### BR-BOC-001: Historical USD/CAD Harmonization

**Status:** Implemented

**Business Requirement**

Provide a consolidated historical USD/CAD exchange
rate indicator covering the analytical observation period.

**Business Context**

The Bank of Canada provides two exchange rate series
representing different historical calculation methodologies.

| Source series | Standardized attribute |
|---|---|
| IEXE0101 | usdcad_legacy |
| FXUSDCAD | usdcad_current |

Neither individual series independently covers
the complete historical observation period.

**Business Logic**

| Observation date | Preferred series | Fallback series |
|---|---|---|
| Before 2017-05-01 | Legacy | Current |
| On or after 2017-05-01 | Current | Legacy |

The transition date represents the project's selected
harmonization convention.

If the preferred series is unavailable, use the
alternative series only when it contains a valid
observation for the same date.

If neither series is available, retain a null value.

The two series must not be averaged or temporally
imputed during Silver processing.

**Output Attributes**

- usdcad
- usdcad_legacy
- usdcad_current
- usdcad_source

**Acceptance Criteria**

- Original exchange rate values are preserved.
- The harmonized value originates from an available
  source observation on the same date.
- Source attribution corresponds to the selected value.
- A missing harmonized value has no selected source.
- No synthetic exchange rate values are introduced.

**Historical Validation Evidence**

| Metric | Result |
|---|---:|
| Overlapping observations | 82 |
| Pearson correlation | 0.995192 |
| Mean absolute difference | 0.001082 |
| Maximum absolute difference | 0.0078 |
| Harmonized observations available | 4,372 |
| Harmonized observations missing | 180 |
| Selected legacy observations | 2,085 |
| Selected current observations | 2,287 |
| Coverage on complete yield curve dates | 100% |

**Limitation**

The harmonized indicator combines different
historical methodologies.

Statistical similarity does not establish
methodological equivalence.

**Related Architecture Decision:** ADR-008

**Implementation:**

notebooks/03_silver/01_bank_of_canada_silver

---

### BR-BOC-002: Daily Financial Observation Grain

**Status:** Implemented

**Business Requirement**

Provide a consistent date-level representation
of Canadian financial indicators.

**Business Logic**

The active Silver dataset must contain exactly
one record per valid source observation date.

The observation date is the logical key
of the standardized dataset.

A daily observation grain does not imply that
every calendar date must be present.

**Acceptance Criteria**

- Observation dates must be valid.
- Observation dates must not be null.
- Observation dates must be unique.
- Transformations must not introduce unexpected
  record duplication or record loss.

**Historical Validation Evidence**

| Metric | Result |
|---|---:|
| Bronze records | 4,552 |
| Silver records | 4,552 |
| Unique observation dates | 4,552 |
| Duplicate observation dates | 0 |
| Unexpected record loss | 0 |

**Data Quality Severity:** Critical

**Implementation:**

notebooks/03_silver/01_bank_of_canada_silver

---

### BR-BOC-003: Complete Yield Curve Definition

**Status:** Implemented

**Business Requirement**

Identify dates containing sufficient government
bond yield information for complete yield curve analysis.

**Business Logic**

A complete yield curve requires non-null values
for all six selected government bond yield indicators:

- yield_2y
- yield_3y
- yield_5y
- yield_7y
- yield_10y
- yield_long

The has_complete_yield_curve attribute is true
only when all six indicators are available.

Otherwise, it is false.

This definition represents data availability
rather than a requirement for an upward-sloping
or otherwise economically normal yield curve.

**Acceptance Criteria**

- All six indicators available: true.
- At least one indicator missing: false.
- The availability flag must not modify
  the original financial observations.

**Historical Validation Evidence**

| Availability condition | Observations |
|---|---:|
| Complete yield curves | 4,368 |
| Entire yield curve missing | 184 |
| Partially missing yield curves | 0 |
| Total observations | 4,552 |

**Analytical Interpretation**

The simultaneous absence of all six indicators
suggests a systematic source availability pattern.

A complete reconciliation against an official
historical financial calendar has not been performed.

**Data Quality Severity:** Informational / Warning

**Implementation:**

notebooks/03_silver/01_bank_of_canada_silver

---

### BR-BOC-004: Missing Financial Observation Treatment

**Status:** Implemented

**Business Requirement**

Preserve historical financial information without
introducing artificial values or unnecessary record loss.

**Business Logic**

Missing financial indicator values must remain
null within the Silver layer.

The Silver transformation must not:

- Replace missing values with zero.
- Apply unconditional forward filling.
- Apply backward filling.
- Apply interpolation.
- Remove dates solely because a financial
  indicator is unavailable.

Missing observations are documented through
analytical availability flags.

**Rationale**

A missing financial observation may result from
market closures, reporting schedules, or other
source availability limitations.

Automatic imputation could introduce misleading
financial information.

**Acceptance Criteria**

- All valid source observation dates are retained.
- Missing source values remain distinguishable.
- No temporal imputation is applied in Silver.

Same-date exchange rate source harmonization
is permitted under BR-BOC-001.

**Historical Validation Evidence**

All 4,552 historical observations were preserved
in the standardized Silver dataset.

**Related Architecture Decision:** ADR-007

**Implementation:**

notebooks/03_silver/01_bank_of_canada_silver

---

### BR-BOC-005: Financial Indicator Standardization

**Status:** Implemented

**Business Requirement**

Provide consistent financial data types for
downstream statistical and analytical processing.

**Business Logic**

Observation dates must be represented as DATE.

Financial indicators must be represented as DOUBLE.

Interest rates and bond yields retain their
source-reported percentage scale.

Exchange rates retain their original
source-reported measurement scale.

No additional normalization or statistical
scaling is performed at this stage.

**Acceptance Criteria**

- Financial indicators use their expected numeric type.
- Observation dates use the expected date type.
- Original missing values remain distinguishable
  from conversion failures.
- Unexpected numeric conversion failures
  must stop processing.

**Historical Validation Evidence**

Unexpected numeric conversion failures: 0

**Data Quality Severity:** Critical

**Related Architecture Decision:** ADR-004

**Implementation:**

notebooks/03_silver/01_bank_of_canada_silver

---

### BR-BOC-006: Overnight Rate Availability

**Status:** Implemented

**Business Requirement**

Identify historical dates where the Canadian
overnight rate is available for downstream analysis.

**Business Logic**

The has_overnight_rate attribute must be:

- True when overnight_rate is not null.
- False when overnight_rate is null.

Missing overnight rate observations must not
automatically invalidate a source observation date.

**Historical Validation Evidence**

Two dates were identified with missing overnight
rate observations:

- 2022-08-02
- 2026-04-23

**Downstream Considerations**

Missing overnight rate observations require
explicit evaluation during Gold integration.

Any future imputation strategy must respect
temporal information availability.

**Data Quality Severity:** Informational / Warning

**Implementation:**

notebooks/03_silver/01_bank_of_canada_silver

---

### BR-BOC-007: Exchange Rate Availability and Consistency

**Status:** Implemented

**Business Requirement**

Provide a transparent indicator of harmonized
exchange rate availability and source consistency.

**Business Logic**

The has_usdcad attribute must be:

- True when usdcad is not null.
- False when usdcad is null.

The harmonized exchange rate and its source
attribution must remain consistent.

**Acceptance Criteria**

| Condition | Expected result |
|---|---|
| Exchange rate available | Source attribution available |
| Exchange rate missing | Source attribution absent |
| Exchange rate available | has_usdcad = true |
| Exchange rate missing | has_usdcad = false |

**Historical Validation Evidence**

| Metric | Result |
|---|---:|
| Exchange rate available | 4,372 |
| Exchange rate missing | 180 |
| Exchange rate available on complete yield curve dates | 4,368 |

**Data Quality Severity**

- Missing exchange rate: Informational / Warning.
- Inconsistent source attribution: Critical.

**Related Business Rule:** BR-BOC-001

**Implementation:**

notebooks/03_silver/01_bank_of_canada_silver

---


## FRED Business Rules

### BR-FRED-001: Historical Project Scope

**Status:** Implemented

**Rule:**

Only observations within the historical
project boundaries are included in Silver.

- Start date: 2009-01-02.
- End date: 2026-06-30.
- Both boundaries are inclusive.

Original observations outside these boundaries
remain available in Bronze.

**Acceptance Criteria:**

- No out-of-scope records in Silver.
- No unexpected loss of in-scope observations.
- All required financial series preserved.

**Implementation:**

02_fred_silver

**Related ADR:** ADR-012.

---

### BR-FRED-002: Financial Observation Grain

**Status:** Implemented

**Rule:**

Each Silver record represents one financial
series and observation date within the
active historical snapshot.

The logical key is:

series_id + observation_date

**Acceptance Criteria:**

- No duplicate logical keys.
- No missing observation dates.
- Required financial series preserved.

**Implementation:**

02_fred_silver

**Related ADRs:** ADR-013 and ADR-014.

---

### BR-FRED-003: Missing-Value Normalization

**Status:** Implemented

**Rule:**

Recognized missing-value representations
must be standardized to NULL.

Supported representations include:

- NULL.
- Empty strings.
- Strings containing only ordinary spaces.
- Period markers.

Missing financial observations must not be
removed or imputed in Silver.

**Acceptance Criteria:**

- Original observation dates preserved.
- Recognized missing values represented as NULL.
- No artificial financial values introduced.

**Implementation:**

02_fred_silver

**Related ADRs:** ADR-007 and ADR-009.

---

### BR-FRED-004: Financial Value Standardization

**Status:** Implemented

**Rule:**

Financial observation dates must use DATE.

Available financial indicator values must
use DOUBLE.

Unexpected numeric conversion failures
and non-finite numeric values must prevent
dataset persistence.

**Acceptance Criteria:**

- Zero invalid date conversions.
- Zero unexpected numeric conversion failures.
- Zero non-finite numeric values.

**Implementation:**

02_fred_silver

**Related ADRs:** ADR-004 and ADR-009.

---

### BR-FRED-005: Financial Indicator Identification

**Status:** Implemented

**Rule:**

Original financial series identifiers must be
preserved and mapped to standardized indicator
names and measurement units.

| Series ID | Indicator name | Unit |
|---|---|---|
| DGS10 | us_yield_10y | percent |
| DFF | us_federal_funds_rate | percent |

Financial values remain expressed in percent
and are not converted to decimal proportions.

**Acceptance Criteria:**

- All required series mapped.
- No missing indicator names.
- No invalid measurement units.

**Implementation:**

02_fred_silver

---

### BR-FRED-006: Independent Observation Calendars

**Status:** Implemented

**Rule:**

Each financial series must retain its original
in-scope observation calendar.

Weekend observations must not be removed
solely to align financial indicators.

Expected calendar coverage must be assessed
without automatically rejecting source-specific
calendar differences.

**Acceptance Criteria:**

- Original in-scope observation dates preserved.
- No artificial observation dates introduced.
- Calendar discrepancies reported.
- No cross-source calendar alignment in Silver.

**Implementation:**

02_fred_silver

**Related ADR:** ADR-014.

---

### BR-FRED-007: Financial Availability Flag

**Status:** Implemented

**Rule:**

The has_value attribute must indicate whether
the standardized indicator_value is available.

- TRUE when indicator_value is not NULL.
- FALSE when indicator_value is NULL.

**Acceptance Criteria:**

- Zero inconsistent availability flags.
- No missing availability flags.

**Implementation:**

02_fred_silver

**Related ADR:** ADR-009.

---


## Statistics Canada Business Rules

### BR-STATCAN-001: National CPI Series Selection

**Status:** Implemented

**Rule:**

The analytical solution must consume the
national All-items CPI statistical series.

| Attribute | Required value |
|---|---|
| Statistical vector | v41690973 |
| Geography | Canada |
| DGUID | 2016A000011124 |
| Product group | All-items |
| Index reference base | 2002=100 |
| Scalar factor | units |
| Coordinate | 2.2 |

Statistical attributes must be validated
after vector selection.

**Acceptance Criteria:**

- Target vector exists.
- No invalid statistical series attributes.
- Original statistical identity preserved.

**Implementation:**

03_statcan_silver

**Related ADRs:** ADR-015 and ADR-019.

---

### BR-STATCAN-002: Historical CPI Lookback

**Status:** Implemented

**Rule:**

The Silver CPI dataset must preserve monthly
observations from January 2007 through June 2026,
inclusive.

Pre-forecasting observations are retained
for inflation feature initialization.

**Acceptance Criteria:**

- Expected monthly observations: 234.
- No observations outside the defined scope.
- No unexpected loss of in-scope observations.

**Implementation:**

03_statcan_silver

**Related ADR:** ADR-018.

---

### BR-STATCAN-003: Monthly Statistical Observation Grain

**Status:** Implemented

**Rule:**

Each Silver observation represents one
statistical vector and monthly reference period.

The logical key is:

vector_id + reference_month

The reference_month attribute must use DATE,
represented by the first day of the month.

The reference month does not represent the
statistical publication date.

**Acceptance Criteria:**

- No duplicate logical keys.
- No invalid monthly date conversions.
- No missing reference months.
- All reference dates use the first day of the month.

**Implementation:**

03_statcan_silver

**Related ADR:** ADR-019.

---

### BR-STATCAN-004: CPI Numeric Integrity

**Status:** Implemented

**Rule:**

CPI index values must be represented as DOUBLE.

All required observations must contain
finite and strictly positive numeric values.

Missing CPI values and unexpected conversion
failures must prevent Silver persistence.

The original index reference base must be preserved.

**Acceptance Criteria:**

- Zero missing CPI values.
- Zero unexpected numeric conversion failures.
- Zero non-finite CPI values.
- Zero non-positive CPI values.
- Index reference base remains 2002=100.

**Implementation:**

03_statcan_silver

**Related ADRs:** ADR-009 and ADR-019.

---

### BR-STATCAN-005: Monthly Calendar Completeness

**Status:** Implemented

**Rule:**

The historical CPI dataset must contain
every expected monthly reference period
within the defined project scope.

Absent required months must be treated
as critical validation failures.

No artificial monthly observations are
introduced in Silver.

**Acceptance Criteria:**

- Expected and actual monthly counts reconcile.
- Zero absent required reference months.
- Zero unexpected reference months.
- Complete monthly calendar coverage.

**Implementation:**

03_statcan_silver

**Related ADR:** ADR-019.

---

### BR-STATCAN-006: Statistical Quality Attribute Preservation

**Status:** Implemented

**Rule:**

Original statistical status and symbol
attributes must remain available in Silver.

Source termination markers must be assessed
during statistical series validation.

Statistical attributes must not be assigned
unsupported interpretations.

**Acceptance Criteria:**

- Original status and symbol attributes preserved.
- Termination markers assessed.
- Unexpected statistical conditions reported
  according to the defined validation strategy.

**Implementation:**

03_statcan_silver

**Related ADR:** ADR-007.

---

### BR-STATCAN-007: CPI Availability and Analytical Boundaries

**Status:** Implemented

**Rule:**

The has_value attribute must indicate whether
a standardized CPI index value is available.

Inflation feature calculations, publication-date
alignment, temporal imputation, and daily
calendar integration must not be performed
in Statistics Canada Silver.

**Acceptance Criteria:**

- Zero inconsistent availability flags.
- Standardized monthly observation grain preserved.
- No inflation-derived features in Silver.
- No artificial publication dates introduced.

**Implementation:**

03_statcan_silver

**Related ADR:** ADR-019.

---

## CPI Release Calendar Business Rules

### BR-CALENDAR-001: Historical Publication Coverage

**Status:** Implemented

**Rule:**

Every required CPI reference month must
have exactly one corresponding release date.

**Acceptance Criteria:**

- Complete coverage of the required monthly scope.
- Zero duplicate reference months.
- Zero missing release dates.
- Zero unexpected reference months.

**Implementation:**

04_statcan_release_calendar_ingestion

**Related ADRs:** ADR-020 and ADR-021.

---

### BR-CALENDAR-002: Publication Date Consistency

**Status:** Implemented

**Rule:**

CPI release dates must occur after the end
of their corresponding reference month.

Historical release dates must follow
chronological order for the current series.

Unusual publication lags must be investigated.

**Acceptance Criteria:**

- Positive publication lags.
- Chronological release sequence.
- Unusual publication lags reported.

**Implementation:**

04_statcan_release_calendar_ingestion

**Related ADR:** ADR-020.

---

### BR-CALENDAR-003: Publication Source Provenance

**Status:** Implemented

**Rule:**

Each publication calendar record must retain
its acquisition method, source provenance,
and verification status.

Inherited dates must not be presented as
independently verified publications.

Unconfirmed scheduled events must not be
included in the historical reference dataset.

**Acceptance Criteria:**

- Complete source method attributes.
- Available source provenance.
- Available verification status.
- Zero scheduled_unconfirmed records.

**Implementation:**

04_statcan_release_calendar_ingestion

**Related ADRs:** ADR-020 and ADR-021.

---

### BR-CALENDAR-004: CPI Calendar Reconciliation

**Status:** Implemented

**Rule:**

The publication calendar must reconcile
one-to-one with the standardized monthly
CPI dataset.

**Acceptance Criteria:**

- Every CPI reference month has a calendar record.
- Every calendar month has a CPI observation.
- Joined record counts match both source datasets.

**Implementation:**

04_statcan_release_calendar_ingestion

**Related ADR:** ADR-021.

---

## 4. Proposed Gold Layer Business Rules

The following rules represent preliminary
analytical requirements.

They are not yet implemented and will be refined
after FRED and Statistics Canada integration.

## Gold CPI Temporal Feature Business Rules

### BR-CPI-GOLD-001: Native Frequency Inflation Calculation

**Status:** Implemented

**Rule:**

Monthly and annual CPI inflation must be
calculated using consecutive monthly
CPI index observations before daily integration.

**Acceptance Criteria:**

- Monthly CPI reference calendar is complete.
- MoM uses the CPI index from one month earlier.
- YoY uses the CPI index from twelve months earlier.
- Zero formula validation errors.

**Implementation:**

01_cpi_temporal_features

**Related ADR:** ADR-022.

---

### BR-CPI-GOLD-002: Historical Feature Initialization

**Status:** Implemented

**Rule:**

Inflation features must remain NULL until
sufficient historical CPI observations
are available.

Backward filling and artificial initialization
are not permitted.

**Acceptance Criteria:**

- One expected initial MoM NULL.
- Twelve expected initial YoY NULLs.
- Zero unexpected feature NULLs.
- Zero premature feature values.

**Implementation:**

01_cpi_temporal_features

**Related ADRs:** ADR-018 and ADR-022.

---

### BR-CPI-GOLD-003: CPI Information Availability

**Status:** Implemented at monthly feature level

**Rule:**

CPI information availability must be derived
from the historical publication date.

Under the end-of-day forecasting policy,
available_from_date equals release_date.

**Acceptance Criteria:**

- Complete release date coverage.
- Complete availability date coverage.
- Zero invalid availability dates.
- Availability policy explicitly recorded.

**Implementation:**

01_cpi_temporal_features

**Related ADR:** ADR-023.

---

### BR-CPI-GOLD-004: Forecasting Cutoff Eligibility

**Status:** Implemented

**Rule:**

Monthly CPI observations may be retained
after the forecasting availability cutoff.

However, they must not be consumed by daily
forecasting records preceding available_from_date.

**Acceptance Criteria:**

- Valid initial forecasting CPI availability.
- Correct final eligible monthly observation.
- Identification of post-cutoff releases.
- Downstream daily temporal enforcement.

**Implementation:**

01_cpi_temporal_features

02_integrated_financial_dataset

**Related ADR:** ADR-023.

---

### BR-CPI-GOLD-005: Forecasting Feature Compatibility

**Status:** Implemented

**Rule:**

YoY inflation remains the primary CPI
indicator for the original forecasting
model specification.

MoM inflation is retained as a complementary
analytical feature.

**Acceptance Criteria:**

- Both inflation features are available in Gold.
- Original YoY methodology is preserved.
- MoM is not automatically introduced
  into the original model specification.

**Implementation:**

01_cpi_temporal_features

**Related ADR:** ADR-022.

---

### BR-GOLD-001: Canadian Financial Reference Calendar

**Status:** Implemented

**Rule:**

The integrated daily financial dataset must
use observed dates containing complete
Canadian yield curves.

External indicators must not change
the reference calendar grain.

Canadian bond yields must not be imputed.

**Acceptance Criteria:**

- Unique financial reference dates.
- Complete Canadian yield curves.
- Reference calendar preservation.
- Zero modifications to observed Canadian yields.

**Implementation:**

02_integrated_financial_dataset

**Related ADR:** ADR-024.

---

### BR-GOLD-002: Temporal Information Eligibility

**Status:** Implemented under documented availability policies

**Rule:**

Daily forecasting indicators must not use
observations preceding their assigned
information availability dates.

Temporal integration must select the latest
eligible observation.

**Acceptance Criteria:**

- Zero future CPI availability assignments.
- Zero future estimated DFF availability assignments.
- Zero latest eligible date mismatches.
- Historical source dates remain traceable.

**Limitations:**

Historical data vintages and exact publication
timestamps are not fully reconstructed.

DFF availability uses a documented proxy policy.

Model-level temporal validation remains
a downstream responsibility.

**Implementation:**

01_cpi_temporal_features

02_integrated_financial_dataset

**Related ADRs:** ADR-023, ADR-026 and ADR-027.

### BR-GOLD-003: Bounded Financial Indicator Imputation

**Status:** Implemented

**Rule:**

Missing BoC overnight rates and US Treasury
10Y yields may be forward-filled using
historical observed values.

The maximum fill distance is two Canadian
reference-calendar steps.

**Acceptance Criteria:**

- Original observed values remain unchanged.
- Imputation uses historical observations only.
- Imputation distance remains within the limit.
- Imputed values match their effective source.

**Implementation:**

02_integrated_financial_dataset

**Related ADR:** ADR-025.

---

### BR-GOLD-004: Federal Funds Rate Availability

**Status:** Implemented under proxy policy

**Rule:**

DFF analytical values must use the latest
eligible observation according to the
documented US proxy availability calendar.

Original same-date observations must be retained.

Expected initialization gaps must not
be backward-filled.

**Acceptance Criteria:**

- Effective source date precedes availability date.
- Availability date does not exceed financial date.
- Latest eligible observation is selected.
- Original source value remains traceable.

**Implementation:**

02_integrated_financial_dataset

**Related ADRs:** ADR-026 and ADR-027.

---

### BR-GOLD-005: Yield Spread Consistency

**Status:** Implemented

**Rule:**

Canadian yield spreads must be calculated
from observed Canadian sovereign yields.

The 10Y-2Y spread must equal the sum of
the 10Y-5Y and 5Y-2Y spreads.

A negative 10Y-2Y spread identifies
an inverted yield curve.

**Acceptance Criteria:**

- Complete yield spread availability.
- Valid spread arithmetic.
- Consistent inversion classification.
- No artificial modification of source yields.

**Implementation:**

02_integrated_financial_dataset

**Related ADR:** ADR-024.

---

### BR-GOLD-006: Integrated Dataset Lineage

**Status:** Implemented

**Rule:**

Integrated analytical indicators must
retain source lineage information.

Imputed or availability-adjusted FRED
indicators must reference the observations
actually used in their calculations.

**Acceptance Criteria:**

- Complete applicable ingestion identifiers.
- Effective source observation dates retained.
- Selected FRED values match source values.
- CPI and calendar lineage remain traceable.

**Implementation:**

02_integrated_financial_dataset

**Related ADRs:** ADR-025, ADR-026 and ADR-027.

---

### BR-GOLD-007: Model Feature Availability

**Status:** Implemented at base feature and target eligibility level

**Rule:**

The integrated financial dataset must
preserve reference dates independently
of model-specific eligibility.

Shared feature completeness must be
explicitly identified.

Model-specific historical initialization
and target eligibility must be evaluated
downstream.

**Acceptance Criteria:**

- Complete reference calendar preservation.
- Explicit shared feature completeness flag.
- Expected initialization gaps retained.
- No premature removal of financial observations.

**Implementation:**

02_integrated_financial_dataset

03_forecasting_features_and_targets

**Related ADRs:** ADR-024 and ADR-026.

---

### BR-GOLD-008: Historical First-Difference Calculation

**Status:** Implemented

**Rule:**

First differences must use consecutive
historical financial reference observations.

Expected initialization NULLs must not
be replaced with artificial values.

**Acceptance Criteria:**

- Continuous financial reference sequence.
- Correct first-difference calculations.
- Zero unexpected initialization NULLs.
- Original financial levels remain unchanged.

**Implementation:**

03_forecasting_features_and_targets

**Related ADR:** ADR-028.

---

### BR-GOLD-009: Multi-Horizon Forecasting Target Alignment

**Status:** Implemented

**Rule:**

Forecasting targets must correspond
exactly to the selected number of future
financial reference-calendar steps.

Cumulative future changes must equal
future spread levels minus origin levels.

**Acceptance Criteria:**

- Valid target date alignment.
- Valid future spread levels.
- Correct cumulative future changes.
- Expected future boundary NULLs preserved.

**Implementation:**

03_forecasting_features_and_targets

**Related ADR:** ADR-029.

---

### BR-GOLD-010: Explicit Model Feature Contracts

**Status:** Implemented at Gold and reusable framework levels;
individual model enforcement pending

**Rule:**

Forecasting models must use explicitly
approved historical feature columns.

Future target attributes and
target-dependent eligibility flags
must not be used as predictors.

**Acceptance Criteria:**

- Approved model feature contracts exist.
- Required historical columns are available.
- No forbidden future attributes appear
  in approved feature contracts.

**Implementation:**

03_forecasting_features_and_targets

src/model_features.py

src/forecasting_data.py

Downstream forecasting modules (pending)

**Related ADR:** ADR-030.

---

### BR-GOLD-011: Training Target Realization

**Status:** Implemented and validated at reusable framework level;
individual model enforcement pending

**Rule:**

A supervised training example is eligible
only when its target has been realized
by the applicable training cutoff.

**Acceptance Criteria:**

- Training origins do not exceed the cutoff.
- Training target dates do not exceed the cutoff.
- Model-specific historical lookbacks are satisfied.
- Preprocessing uses eligible training data only.

**Implementation:**

03_forecasting_features_and_targets

src/forecasting_validation.py

Downstream forecasting modules (pending)

**Related ADR:** ADR-031.

---

### BR-GOLD-012: Forecasting Inference Boundary

**Status:** Implemented at base feature level

**Rule:**

Financial observations must not be
discarded solely because their future
forecasting targets are unknown.

Observations with complete historical
features remain available for downstream
inference input construction.

**Acceptance Criteria:**

- Latest financial observation preserved.
- Unknown future targets remain NULL.
- Historical feature availability is explicit.
- No artificial future target values.

**Implementation:**

03_forecasting_features_and_targets

**Related ADRs:** ADR-029 and ADR-030.

---

## Forecasting Business Rules

### BR-FORECAST-001: Comparable Forecasting Evaluation

**Status:** Implemented and validated for all
five in-scope forecasting models.
**Rule:**

Forecasting model comparisons must use
identical forecast origins, target dates,
horizons, and realized reference values.

Validation targets must respect the
applicable validation period boundary.

**Acceptance Criteria:**

- Unique forecasting keys.
- Matching forecast origins.
- Matching target dates and horizons.
- Matching realized reference values.
- No validation targets crossing into
  the test period.

**Implementation:**

src/forecasting_validation.py

src/forecasting_predictions.py

**Related ADR:** ADR-035.

---

### BR-FORECAST-002: Standardized Forecasting Metrics

**Status:** Implemented and validated for Naive and ARIMA;
remaining model implementations pending

**Rule:**

Forecasting models must use consistent
evaluation metric definitions.

Level-based and change-based predictions
must be converted to a common level-based
evaluation contract.

Invalid predictions must not be
silently excluded.

**Acceptance Criteria:**

- Valid finite prediction values.
- Consistent forecasting metric definitions.
- Random Walk benchmark evaluated on
  identical observations.
- Explicit floating-point direction handling.

**Implementation:**

src/forecasting_metrics.py

src/forecasting_predictions.py

**Related ADRs:** ADR-034 and ADR-035.

---

### BR-FORECAST-003: Forecasting Experiment Traceability

**Status:** Implemented and validated for Naive and ARIMA;
remaining model implementations pending

**Rule:**

Official forecasting evaluation runs must
retain model configurations, evaluation
metrics, prediction artifacts, and
source version metadata.

Infrastructure validation runs must
remain distinguishable from official
model evaluation runs.

**Acceptance Criteria:**

- Identifiable model and horizon.
- Identifiable evaluation period.
- Recorded source Delta version.
- Persisted evaluation metrics.
- Persisted prediction artifacts.
- Explicit run classification.

**Implementation:**

src/experiment_tracking.py

**Related ADR:** ADR-036.

---

### BR-FORECAST-004: Consistent Forecasting Source Snapshots

**Status:** Implemented and validated for Naive,
ARIMA, VAR and VECM; remaining machine learning
model implementations pending.

**Rule:**

Forecasting models included in the same
evaluation protocol must consume a
consistent version of the governed
forecasting source dataset.

**Acceptance Criteria:**

- Explicit source Delta version selection.
- Consistent source snapshot across models.
- Recorded Delta version in experiment metadata.
- Matching evaluation reference observations.

**Implementation:**

src/forecasting_data.py

src/experiment_tracking.py

notebooks/05_forecasting/03_naive_random_walk

notebooks/05_forecasting/04_arima

**Related ADR:** ADR-037.

---

### BR-FORECAST-005: Historical Model Configuration Selection

**Status:** Implemented for econometric and
supervised forecasting models.

**Rule:**

Forecasting model configurations must be
determined before evaluating future outcomes.

Configurations may be selected using
development-period observations or predefined
before evaluation.

Test-period outcomes must not be used to
adjust model configurations.

**Acceptance Criteria:**

- Explicit development cutoff.
- Documented configuration selection criterion.
- No test-driven configuration adjustments.
- Fixed configuration throughout evaluation.
- Configuration metadata recorded in MLflow.

**Implementation:**

src/models/arima.py

src/models/var.py

src/models/vecm.py

**Related ADR:** ADR-040.

---

### BR-FORECAST-006: Historical Availability of Exogenous Inputs

**Status:** Implemented for VAR

**Rule:**

Future exogenous inputs required by forecasting
models must be estimated using information
available at or before the forecast origin.

Realized future observations must not be
provided as forecasting inputs.

**Acceptance Criteria:**

- Explicit exogenous forecasting policy.
- Historical training boundaries enforced.
- Future exogenous estimates derived from
  eligible historical observations.
- Exogenous assumptions validated.
- Forecasting policy recorded in MLflow.

**Implementation:**

src/models/var.py

notebooks/05_forecasting/05_var

**Related ADR:** ADR-041.

---

### BR-FORECAST-007: Causal Supervised Feature Engineering

**Status:** Implemented for XGBoost

**Rule:**

Engineered forecasting predictors must not
depend on observations occurring after the
forecast origin.

Temporal transformations must preserve
the governed financial calendar.

**Acceptance Criteria:**

- Historical-only lag and rolling features.
- Preserved financial observation sequence.
- No future target columns used as predictors.
- Historical feature consistency validated.
- Complete evaluation feature coverage.

**Implementation:**

src/models/xgboost.py

notebooks/05_forecasting/07_xgboost

**Related ADR:** ADR-042.

---

### BR-FORECAST-008: Supervised Training Label Availability

**Status:** Implemented for XGBoost

**Rule:**

Supervised training observations are eligible
only when their corresponding targets are
realized at or before the training cutoff.

Model training cutoffs must not exceed
their associated forecast origins.

**Acceptance Criteria:**

- Horizon-specific training eligibility.
- Historical training labels only.
- Explicit training cutoff metadata.
- Historical label availability validated.
- No future-dependent training observations.

**Implementation:**

src/models/xgboost.py

notebooks/05_forecasting/07_xgboost

**Related ADRs:** ADR-042 and ADR-043.

---

## Forecasting Results Business Rules

### BR-RESULTS-001: Eligible Evaluation Run Selection

**Status:** Implemented and validated

**Rule:**

Only completed model evaluation runs matching
the approved evaluation protocol, source table,
source Delta version, model, horizon and
evaluation period are eligible for publication.

Framework validation runs must be excluded.

Missing or duplicate evaluation combinations
must block publication.

**Acceptance Criteria:**

- Complete expected evaluation coverage.
- No duplicate evaluation combinations.
- Consistent governed source snapshot.
- Framework validation runs excluded.

**Implementation:**

notebooks/06_forecasting_results/01_consolidate_forecasting_results

**Related ADR:** ADR-045.

---

### BR-RESULTS-002: Prediction and Metric Reconciliation

**Status:** Implemented and validated

**Rule:**

Forecasting prediction artifacts must be
reconciled against recorded evaluation metrics
and the governed source snapshot before
publication.

Prediction arithmetic must remain consistent.

Model-specific diagnostics must be preserved.

**Acceptance Criteria:**

- Valid prediction arithmetic.
- Complete metric reconciliation.
- Consistent forecast origins and target dates.
- Consistent historical and realized values.
- Valid diagnostic JSON representation.

**Implementation:**

src/forecasting_results.py

notebooks/06_forecasting_results/01_consolidate_forecasting_results

**Related ADRs:** ADR-045 and ADR-046.

---

### BR-RESULTS-003: Governed Forecasting Data Contracts

**Status:** Implemented and validated

**Rule:**

Published forecasting results must comply
with explicitly defined data types,
required fields and logical primary keys.

Prediction records must reference an existing
evaluation metrics record.

Recorded observation counts must match
the corresponding prediction counts.

**Acceptance Criteria:**

- Explicit Spark schema compliance.
- Zero required-field null violations.
- Zero duplicate logical keys.
- Zero orphan evaluation run identifiers.
- Zero observation count mismatches.

**Implementation:**

src/forecasting_schemas.py

notebooks/06_forecasting_results/01_consolidate_forecasting_results

**Related ADR:** ADR-047.

---

### BR-RESULTS-004: Immutable Historical Evaluation Records

**Status:** Implemented and validated

**Rule:**

Published historical evaluation records
must not be silently overwritten.

New logical keys must be inserted.

Existing keys with identical payloads
must be skipped.

Existing keys with conflicting payloads
must be rejected.

Original ingestion timestamps must
remain unchanged during retries.

**Acceptance Criteria:**

- Insert-only Delta MERGE.
- Existing record preservation.
- Conflicting payload rejection.
- Original ingestion timestamp preservation.

**Implementation:**

src/delta_persistence.py

notebooks/06_forecasting_results/01_consolidate_forecasting_results

**Related ADR:** ADR-048.

---

### BR-RESULTS-005: Idempotent Forecasting Results Persistence

**Status:** Implemented and validated for sequential execution

**Rule:**

Repeated processing of previously published
forecasting results must not introduce
duplicate records or modify existing values.

Persistence must be validated through
content-level reconciliation and Delta
transaction history.

**Acceptance Criteria:**

- Zero new records for identical input retries.
- Zero new records for timestamp-only retries.
- Complete historical content preservation.
- Zero unexpected updates or deletions.
- Complete persisted relationship validation.

**Implementation:**

src/delta_persistence.py

notebooks/06_forecasting_results/01_consolidate_forecasting_results

**Related ADRs:** ADR-048 and ADR-049.

---

## 5. Business Rule Traceability Matrix

| Rule ID | Related ADR | Primary validation |
|---|---|---|
| BR-BOC-001 | ADR-008 | Harmonization coverage and source selection |
| BR-BOC-002 | ADR-009 | Date validity, uniqueness, and record preservation |
| BR-BOC-003 | ADR-007, ADR-009 | Complete yield curve availability |
| BR-BOC-004 | ADR-007 | Missing observation preservation |
| BR-BOC-005 | ADR-004, ADR-009 | Data type and conversion validity |
| BR-BOC-006 | ADR-007, ADR-009 | Overnight rate availability |
| BR-BOC-007 | ADR-008, ADR-009 | Exchange rate availability and consistency |
| BR-FRED-001 | 02_fred_silver | Historical scope and record reconciliation | Implemented |
| BR-FRED-002 | 02_fred_silver | Logical key uniqueness | Implemented |
| BR-FRED-003 | 02_fred_silver | Missing-value normalization | Implemented |
| BR-FRED-004 | 02_fred_silver | Date and numeric conversion validation | Implemented |
| BR-FRED-005 | 02_fred_silver | Indicator and unit mapping validation | Implemented |
| BR-FRED-006 | 02_fred_silver | Observation calendar assessment | Implemented |
| BR-FRED-007 | 02_fred_silver | Availability flag consistency | Implemented |
| BR-STATCAN-001 | 03_statcan_silver | Target vector and statistical attribute validation | Implemented |
| BR-STATCAN-002 | 03_statcan_silver | Historical lookback and scope reconciliation | Implemented |
| BR-STATCAN-003 | 03_statcan_silver | Monthly date standardization and logical key validation | Implemented |
| BR-STATCAN-004 | 03_statcan_silver | CPI numeric integrity validation | Implemented |
| BR-STATCAN-005 | 03_statcan_silver | Monthly calendar completeness validation | Implemented |
| BR-STATCAN-006 | 03_statcan_silver | Statistical status and symbol assessment | Implemented |
| BR-STATCAN-007 | 03_statcan_silver | Availability flag consistency and processing boundaries | Implemented |
| BR-CALENDAR-001 | ADR-020, ADR-021 | Historical publication coverage and uniqueness |
| BR-CALENDAR-002 | ADR-020 | Publication date consistency and lag assessment |
| BR-CALENDAR-003 | ADR-020, ADR-021 | Source provenance and verification status |
| BR-CALENDAR-004 | ADR-021 | CPI and release calendar reconciliation |
| BR-GOLD-001 | ADR-024 | Canadian reference calendar preservation |
| BR-GOLD-002 | ADR-023, ADR-026, ADR-027 | Temporal information eligibility |
| BR-GOLD-003 | ADR-025 | Bounded indicator-specific imputation |
| BR-GOLD-004 | ADR-026, ADR-027 | Estimated DFF availability |
| BR-GOLD-005 | ADR-024 | Yield spread consistency |
| BR-GOLD-006 | ADR-025, ADR-026, ADR-027 | Effective source observation lineage |
| BR-GOLD-007 | ADR-024, ADR-026 | Shared feature availability |
| BR-GOLD-008 | ADR-028 | Historical first-difference accuracy |
| BR-GOLD-009 | ADR-029 | Multi-horizon target alignment |
| BR-GOLD-010 | ADR-030 | Explicit model input contracts |
| BR-GOLD-011 | ADR-031 | Training target-realization boundaries |
| BR-GOLD-012 | ADR-029, ADR-030 | Inference boundary preservation |
| BR-CPI-GOLD-001 | ADR-022 | Native frequency inflation calculation and formula accuracy |
| BR-CPI-GOLD-002 | ADR-018, ADR-022 | Historical feature initialization |
| BR-CPI-GOLD-003 | ADR-023 | Publication-date information availability |
| BR-CPI-GOLD-004 | ADR-023 | Forecasting cutoff eligibility |
| BR-CPI-GOLD-005 | ADR-022 | Original forecasting feature compatibility |
| BR-FORECAST-001 | ADR-035 | Comparable forecasting evaluation |
| BR-FORECAST-002 | ADR-034, ADR-035 | Standardized forecasting metrics |
| BR-FORECAST-003 | ADR-036 | Forecasting experiment traceability |
| BR-FORECAST-004 | ADR-037 | Consistent forecasting source snapshots |
| BR-FORECAST-005 | ADR-040 | Historical model configuration selection |
| BR-FORECAST-006 | ADR-041 | Historical availability of exogenous inputs |
| BR-FORECAST-007 | ADR-042 | Causal supervised feature engineering |
| BR-FORECAST-008 | ADR-042, ADR-043 | Supervised training label availability |
| BR-RESULTS-001 | ADR-045 | Eligible MLflow evaluation run selection |
| BR-RESULTS-002 | ADR-045, ADR-046 | Prediction and metric reconciliation |
| BR-RESULTS-003 | ADR-047 | Governed forecasting data contracts |
| BR-RESULTS-004 | ADR-048 | Immutable historical evaluation records |
| BR-RESULTS-005 | ADR-048, ADR-049 | Idempotent forecasting results persistence |

---

## 6. Business Rule Maintenance Guidelines

Each new business rule should define:

1. A unique rule identifier.
2. Business requirement and context.
3. Expected transformation behavior.
4. Relevant input and output attributes.
5. Acceptance criteria.
6. Validation severity, where applicable.
7. Implementation status.
8. Validation evidence.
9. Known limitations and downstream dependencies.
10. Related architecture decisions.

Business rule changes should be version-controlled
and evaluated for their impact on downstream
analytical datasets and consumers.

Historical validation results describe the initial
historical extraction covering 2009-01-02 through
2026-06-30.

These results represent a validated baseline
rather than fixed expectations for all future
pipeline executions.
