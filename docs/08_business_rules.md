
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


## 4. Proposed Gold Layer Business Rules

The following rules represent preliminary
analytical requirements.

They are not yet implemented and will be refined
after FRED and Statistics Canada integration.

### BR-GOLD-001: Reference Financial Calendar

**Status:** Proposed

**Business Requirement**

Establish a consistent reference calendar for
Canadian yield curve analysis and forecasting.

**Proposed Business Logic**

Use Bank of Canada observation dates containing
a complete yield curve as the initial reference
calendar for the integrated forecasting dataset.

Additional data sources will be aligned to
this reference calendar.

**Rationale**

The Canadian yield curve is the primary subject
of the forecasting solution.

Using its availability as the reference calendar
prioritizes observations containing the financial
indicators required for the analytical target.

**Preliminary Evidence**

The initial Bank of Canada dataset contains
4,368 dates with complete yield curves.

**Pending Decisions**

- Cross-source calendar alignment.
- United States financial market holidays.
- Monthly macroeconomic publication schedules.
- Missing value treatment thresholds.
- Final forecasting dataset coverage.

**Related Business Rules**

- BR-BOC-003
- BR-BOC-004

---

### BR-GOLD-002: Prevention of Temporal Information Leakage

**Status:** Proposed

**Business Requirement**

Ensure historical forecasting features contain
only information that would have been available
at the corresponding prediction time.

**Proposed Business Logic**

Downstream temporal transformations must avoid
using future observations to construct
historical predictor values.

Macroeconomic indicators should be aligned
according to information availability rather
than reference dates alone, when applicable.

**Proposed Acceptance Criteria**

- No backward filling of forecasting features
  using future observations.
- Rolling features must respect prediction-time
  information availability.
- Monthly macroeconomic indicators must account
  for publication timing.
- Forecasting targets must remain separate
  from predictor information.

**Pending Decisions**

- Maximum forward-fill limits.
- CPI publication-date alignment.
- Historical source revision handling.
- Forecasting feature and target construction.
- Temporal training and evaluation strategy.

Detailed implementation and validation
will be defined during Gold development.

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
| BR-GOLD-001 | Pending | Cross-source calendar alignment |
| BR-GOLD-002 | Pending | Temporal information availability |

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
