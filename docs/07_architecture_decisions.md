
# Architecture Decision Records (ADRs)

## Project

**End-to-End Data Engineering & Analytics Solution for Canadian Yield Curve Forecasting**

## Purpose

This document records significant architectural and technical
decisions made throughout the project.

Each decision captures its context, alternatives, rationale,
trade-offs, and implementation status.

The objective is to maintain transparency, support maintainability,
and demonstrate evidence-based solution design.

---

## Decision Register

| ID | Decision | Status |
|---|---|---|
| ADR-001 | Separate ingestion from Bronze processing | Implemented |
| ADR-002 | Use Unity Catalog Managed Volumes and Tables | Implemented |
| ADR-003 | Preserve raw responses and ingestion metadata | Implemented |
| ADR-004 | Use explicit data schemas | Implemented |
| ADR-005 | Parameterize Bronze processing | Implemented |
| ADR-006 | Use overwrite for historical full loads | Implemented - Interim |
| ADR-007 | Preserve missing observations in Silver | Implemented |
| ADR-008 | Harmonize historical USD/CAD methodologies | Implemented |
| ADR-009 | Apply severity-based data quality validation | Implemented |
| ADR-010 | Use automated CSV ingestion for the FRED MVP | Implemented - Interim |
| ADR-011 | Support compressed and multi-file source responses | Implemented |
| ADR-012 | Preserve source coverage and defer historical filtering to Silver | Implemented |
| ADR-013 | Use a long-format Bronze model for FRED observations | Implemented |
| ADR-014 | Preserve independent financial observation calendars in FRED Silver | Implemented |
| ADR-015 | Use full-table CSV ingestion for Statistics Canada | Implemented |
| ADR-016 | Use stream-based file extraction and SHA-256 integrity validation | Implemented |
| ADR-017 | Use distributed Spark CSV processing for larger multidimensional datasets | Implemented |
| ADR-018 | Extend CPI historical lookback for inflation feature engineering | Implemented |
| ADR-019 | Enforce complete monthly CPI coverage and defer inflation features to Gold | Implemented |
| ADR-020 | Use hybrid CPI release calendar acquisition instead of WDS releaseTime | Implemented |
| ADR-021 | Manage historical publication metadata as governed reference data | Implemented |
| ADR-022 | Calculate inflation features at native monthly frequency | Implemented |
| ADR-023 | Establish date-level CPI information availability policy | Implemented |
| ADR-024 | Establish Canadian yield curve reference calendar | Implemented |
| ADR-025 | Apply indicator-specific bounded forward fill | Implemented |
| ADR-026 | Estimate DFF availability using a US financial calendar proxy | Implemented |
| ADR-027 | Integrate temporal indicators using availability intervals | Implemented |
| ADR-028 | Preserve reusable financial feature transformations in Gold | Implemented |
| ADR-029 | Construct explicit multi-horizon forecasting targets | Implemented |
| ADR-030 | Separate model input contracts from future targets | Implemented |
| ADR-031 | Enforce target-realization boundaries during model training | Defined; model-level enforcement pending |
| ADR-032 | Separate distributed data engineering from local statistical computation | Implemented |
| ADR-033 | Separate descriptive diagnostics from training-specific statistical decisions | Implemented at diagnostic level |
| ADR-034 | Centralize reusable forecasting utilities | Implemented |
| ADR-035 | Establish common chronological evaluation protocol | Implemented at framework level |
| ADR-036 | Centralize forecasting experiment tracking with MLflow | Implemented at framework level |
| ADR-037 | Use version-controlled Delta snapshots for forecasting evaluations | Implemented |
| ADR-038 | Separate model-specific forecasting logic from shared execution utilities | Implemented for Naive, ARIMA, VAR and VECM |
| ADR-039 | Preserve forecasting coverage and model execution diagnostics | Implemented for ARIMA |
| ADR-040 | Enforce development-only forecasting configuration selection | Implemented for econometric models |
| ADR-041 | Enforce historical-only assumptions for future exogenous inputs | Implemented for VAR |
| ADR-042 | Enforce causal feature engineering and supervised label availability | Implemented for XGBoost |
| ADR-043 | Decouple model training frequency from forecasting frequency | Implemented for XGBoost |
| ADR-044 | Limit forecasting scope to representative analytical models | Implemented |
| ADR-045 | Publish MLflow evaluation results as governed Delta data products | Implemented |
| ADR-046 | Normalize model-specific diagnostics using a shared prediction contract | Implemented |
| ADR-047 | Enforce explicit schemas and logical data relationships | Implemented |
| ADR-048 | Preserve historical evaluation records using insert-only MERGE | Implemented |
| ADR-049 | Validate idempotency through Delta Time Travel and transaction history | Implemented |

---

## ADR-001: Separate Ingestion from Bronze Processing

**Status:** Implemented

### Context

The initial Bank of Canada implementation combined API extraction
and Bronze Delta table creation within a single notebook.

This approach coupled external source availability with
downstream processing.

### Alternatives Considered

- Combine ingestion and Bronze processing.
- Separate extraction and processing through a persistent landing zone.

### Decision

Implement independent ingestion and Bronze notebooks connected
through a governed landing zone.

### Rationale

- Improve separation of responsibilities.
- Support independent reprocessing.
- Preserve original source responses.
- Reduce unnecessary external API requests.
- Enable future pipeline orchestration.

### Trade-offs

- Additional storage requirements.
- Additional pipeline tasks.
- Increased parameter management complexity.

### Validation Evidence

The refactored implementation reconstructed 4,552 historical
observations from persisted source files.

A bidirectional exceptAll() comparison identified zero
differences in the compared financial observation datasets.

---

## ADR-002: Use Unity Catalog Managed Volumes and Tables

**Status:** Implemented

### Context

The solution requires persistent storage for raw source files
and structured financial datasets.

### Alternatives Considered

- Workspace files.
- External cloud object storage.
- Unity Catalog Managed Volumes and Managed Tables.

### Decision

Use Unity Catalog Managed Volumes for source files and
Managed Delta Tables for structured processing layers.

### Rationale

- Centralize data asset organization.
- Establish consistent storage conventions.
- Support governed data access.
- Reduce initial infrastructure configuration.
- Leverage native Databricks capabilities.

### Trade-offs

- Increased dependency on the Databricks ecosystem.
- Platform-specific storage conventions.
- External infrastructure integration is not demonstrated
  by the current implementation.

### Implementation Evidence

Catalog: canadian_yield_curve

Managed Volume: bronze.raw_files

Managed Tables:

- bronze.boc_raw_observations
- silver.boc_daily_observations

---

## ADR-003: Preserve Raw Responses and Ingestion Metadata

**Status:** Implemented

### Context

Financial source responses may change over time due to
source revisions, corrections, or methodological changes.

Reprocessing should not depend exclusively on retrieving
the same data from an external source again.

### Alternatives Considered

- Persist only extracted financial observations.
- Preserve the complete source response and extraction metadata.

### Decision

Store the complete API response and ingestion metadata
as separate files within a unique batch directory.

### Rationale

- Preserve source fidelity.
- Support reproducible processing.
- Improve auditability and traceability.
- Retain extraction parameters and source information.
- Facilitate investigation of downstream data issues.

### Trade-offs

- Additional storage consumption.
- Raw file lifecycle management is required over time.

### Implementation Evidence

Each Bank of Canada extraction produces:

- response.json
- metadata.json

A unique ingestion ID connects the source files
with downstream records.

---

## ADR-004: Use Explicit Data Schemas

**Status:** Implemented

### Context

Semi-structured source responses contain nested financial
observations and values represented as strings.

Automatic schema inference may produce inconsistent
data structures across different extraction batches.

### Alternatives Considered

- Automatic schema inference.
- Explicit schema definition.

### Decision

Define explicit PySpark schemas for Bronze records
and Silver JSON parsing.

### Rationale

- Establish predictable data contracts.
- Improve transformation reliability.
- Support controlled data type conversion.
- Make structural expectations explicit.
- Facilitate downstream analytical modeling.

### Trade-offs

- Additional development effort.
- Schema definitions require maintenance when
  source structures change.

### Implementation Evidence

- Bronze table contains seven explicitly defined columns.
- Silver parsing uses an explicit nested JSON schema.
- Financial data types are standardized in Silver.

---

## ADR-005: Parameterize Bronze Processing

**Status:** Implemented

### Context

Independent source extractions are stored in separate
directories identified by unique ingestion IDs.

Hardcoded batch paths would limit notebook reusability.

### Alternatives Considered

- Hardcode the source batch directory.
- Select the latest available batch automatically.
- Receive an explicit ingestion ID as a parameter.

### Decision

Require the ingestion ID as an execution parameter
for Bronze processing.

### Rationale

- Enable deterministic batch selection.
- Support historical reprocessing.
- Avoid ambiguity regarding the selected source batch.
- Facilitate future Lakeflow Jobs integration.

### Trade-offs

- Additional execution configuration.
- Invalid or missing parameters must be handled.
- Automated parameter propagation is not yet implemented.

### Implementation Evidence

The Bronze notebook receives an ingestion_id widget
and validates it against persisted batch metadata.

---

## ADR-006: Use Overwrite for Historical Full Loads

**Status:** Implemented - Interim

### Context

The initial project scope focuses on establishing
a validated historical financial dataset.

Incremental processing introduces additional
requirements for change detection, deduplication,
and historical revision management.

### Alternatives Considered

- Append-based historical loading.
- Incremental MERGE processing.
- Full historical overwrite.

### Decision

Use overwrite mode for the initial Bronze and Silver
historical snapshots.

### Rationale

- Simplify initial pipeline implementation.
- Avoid duplicate observations during development.
- Establish a validated historical baseline.
- Prioritize MVP delivery.

### Trade-offs

- The complete dataset is rewritten on each successful load.
- The active table does not retain multiple ingestion batches.
- Processing efficiency may decrease as data volume increases.
- Long-term historical revision management remains unresolved.

### Implementation Evidence

Both Bronze and Silver Bank of Canada tables
currently use full historical overwrite.

Original source files remain preserved in the landing zone.

### Future Enhancement

Evaluate incremental ingestion and Delta MERGE strategies,
including the treatment of revised financial observations.

---

## ADR-007: Preserve Missing Observations in Silver

**Status:** Implemented

### Context

The Bank of Canada dataset contains missing financial
observations across multiple indicators.

Missing values may reflect source availability,
financial market closures, or other reporting conditions.

Removing or imputing observations prematurely could
reduce dataset reusability.

### Alternatives Considered

- Remove incomplete observations.
- Apply immediate missing value imputation.
- Preserve missing values and provide availability indicators.

### Decision

Preserve all source observation dates in Silver without
applying temporal imputation.

Create explicit financial indicator availability flags.

### Rationale

- Maintain source fidelity.
- Preserve analytical flexibility.
- Avoid introducing artificial financial observations.
- Separate standardized data from use-case-specific modeling.
- Reduce the risk of temporal information leakage.

### Trade-offs

- Silver consumers must account for missing values.
- Additional filtering and alignment are required in Gold.

### Validation Evidence

- Total observations: 4,552
- Complete yield curves: 4,368
- Entire yield curve missing: 184
- Partially missing yield curves: 0

All historical observations were preserved.

---

## ADR-008: Harmonize Historical USD/CAD Methodologies

**Status:** Implemented

### Context

The Bank of Canada provides two historical USD/CAD
exchange rate series based on different methodologies.

Neither series independently covers the complete
historical period required by the solution.

### Alternatives Considered

- Use only the legacy series.
- Use only the current series.
- Average both series during overlapping periods.
- Apply date-based harmonization with same-date fallback.

### Decision

Create a harmonized exchange rate using the legacy
methodology before 2017-05-01 and the current
methodology on or after that date.

Use the alternative series when the preferred source
is unavailable for the same observation date.

Preserve both original series and source attribution.

### Rationale

- Maximize historical coverage.
- Avoid creating synthetic exchange rate values.
- Preserve methodological traceability.
- Provide a consolidated analytical indicator.

### Quantitative Evidence

| Metric | Result |
|---|---:|
| Overlapping observations | 82 |
| Pearson correlation | 0.995192 |
| Mean absolute difference | 0.001082 |
| Maximum absolute difference | 0.0078 |

### Trade-offs

The harmonized indicator combines two different
historical methodologies.

High correlation does not establish methodological
equivalence or guarantee the absence of a structural break.

### Validation Evidence

- Available harmonized observations: 4,372
- Missing harmonized observations: 180
- Coverage across complete yield curve dates: 100%

### Related Business Rule

BR-BOC-001: Exchange Rate Harmonization.

---

## ADR-009: Apply Severity-Based Data Quality Validation

**Status:** Implemented

### Context

Financial datasets may contain both structural errors
and legitimate source availability limitations.

Treating every missing observation as a critical error
could prevent otherwise valid datasets from being processed.

### Alternatives Considered

- Apply uniform validation severity.
- Monitor quality issues without stopping processing.
- Classify validation rules according to their impact.

### Decision

Implement severity-based data quality validation,
including critical, warning, and informational conditions.

### Rationale

- Prevent structurally invalid datasets from progressing.
- Maintain visibility into source availability limitations.
- Support reliable analytical consumption.
- Avoid unnecessary pipeline failures.

### Critical Conditions

- Empty datasets.
- Duplicate observation dates.
- Missing or invalid observation dates.
- Unexpected record count changes.
- Unexpected numeric conversion failures.
- Inconsistent exchange rate source attribution.

### Warning and Informational Conditions

- Missing financial indicator observations.
- Historical source coverage limitations.
- Financial indicator availability patterns.

### Trade-offs

- Requires explicit classification of quality issues.
- Validation thresholds may require future refinement.
- Centralized quality monitoring is not yet implemented.

### Validation Evidence

The initial Bank of Canada Silver dataset passed
the implemented critical quality validations.

---

## ADR-010: Use Automated CSV Ingestion for the FRED MVP

**Status:** Implemented - Interim

### Context

FRED provides historical US macro-financial indicators
required for downstream analytical modeling.

The current MVP prioritizes completing source integration
and validating the end-to-end solution.

### Alternatives Considered

- Authenticated FRED REST API ingestion.
- Automated CSV download through HTTP.

### Decision

Use automated CSV ingestion for the initial
FRED integration.

### Rationale

- Accelerate MVP delivery.
- Reduce initial credential management complexity.
- Maintain automated source extraction.
- Demonstrate ingestion of an alternative source format.
- Preserve focus on end-to-end analytical integration.

### Trade-offs

- Limited access to advanced API functionality.
- Limited access to historical data revision features.
- Authenticated API integration is not demonstrated
  by the initial implementation.

### Implementation Evidence

- Successful automated HTTP extraction without credentials.
- Both required financial series retrieved.
- 31,018 source records received.
- Original compressed response preserved.
- Extracted CSV files persisted and validated.
- Ingestion metadata successfully generated.
- All critical source integrity checks passed.

### Future Enhancement

Evaluate migration to the authenticated FRED REST API
with secure credential management.

Maintain stable downstream data contracts to minimize
the impact on Silver, Gold, and analytical consumers.

---

## ADR Maintenance Guidelines

New architecture decisions should document:

1. Context and problem definition.
2. Alternatives considered.
3. Selected approach.
4. Decision rationale.
5. Trade-offs and limitations.
6. Implementation status.
7. Validation evidence, when available.
8. Related business rules or downstream dependencies.

Historical decisions should be retained when superseded
to preserve the evolution of the solution architecture.


## ADR-011: Support Compressed and Multi-File Source Responses

**Status:** Implemented

### Context

The initial FRED integration expected a directly
accessible CSV response.

The source returned a ZIP archive containing
two CSV files and a README document.

### Alternatives Considered

- Assume a fixed single-file CSV response.
- Request each financial series independently.
- Detect response formats and process multiple CSV files.

### Decision

Implement response format detection supporting
both direct CSV and compressed ZIP responses.

Identify and validate the requested financial
series across all extracted CSV files.

Preserve the original response, extracted files,
and source-provided documentation.

### Rationale

- Support variations in source delivery formats.
- Prevent accidental loss of financial series.
- Preserve source fidelity.
- Simplify downstream Bronze processing.
- Improve ingestion flexibility.

### Trade-offs

- Additional extraction and validation logic.
- Additional storage for extracted source files.
- Increased file-level metadata requirements.

### Validation Evidence

- Two CSV files successfully extracted.
- Both requested financial series identified.
- Five files successfully persisted.
- Original response and extracted CSV files
  validated through byte-level comparisons.

Direct CSV support is implemented but has not
been independently validated against a live
direct CSV response.

### Related Architecture Decisions

ADR-003 and ADR-010.

---

## ADR-012: Preserve Source Coverage and Defer Historical Filtering to Silver

**Status:** Implemented

### Context

FRED returned observations outside the requested
historical boundaries for the DFF financial series.

The DGS10 series respected the requested boundaries.

### Alternatives Considered

- Modify the source request until both series
  respect the requested boundaries.
- Filter observations during ingestion.
- Preserve all source observations and apply
  project-specific filtering in Silver.

### Decision

Preserve the complete source response in the
Landing Zone and Bronze layer.

Apply the requested historical date boundaries
during Silver processing.

Record requested and actual source coverage
in the ingestion metadata.

### Rationale

- Maintain source fidelity and auditability.
- Support reproducible downstream processing.
- Avoid unnecessary dependence on source behavior.
- Separate source acquisition from analytical scope.
- Preserve historical data for potential future use.

### Quantitative Evidence

| Metric | Result |
|---|---:|
| Total source records | 31,018 |
| Records within requested range | 10,952 |
| Records outside requested range | 20,066 |
| DFF records outside requested range | 75.85% |

### Trade-offs

- Additional storage consumption.
- Additional Bronze processing volume.
- Silver must explicitly enforce project boundaries.

### Implementation Status

- Landing Zone preservation: Implemented.
- Source coverage metadata: Implemented.
- Bronze historical preservation: Implemented.
- Silver historical filtering: Implemented.

### Bronze Validation Evidence

- Total expected records: 31,018.
- Total persisted records: 31,018.
- Unexpected record loss: 0.
- Duplicate logical keys: 0.
- Original historical coverage preserved.
- Persisted dataset equivalence validated.

### Silver Validation Evidence

| Metric | Result |
|---|---:|
| Original Bronze records | 31,018 |
| Excluded out-of-scope records | 20,066 |
| Expected in-scope records | 10,952 |
| Persisted Silver records | 10,952 |
| Unexpected record loss | 0 |
| Out-of-scope Silver records | 0 |

Historical boundaries were successfully enforced
without modifying the original Landing Zone
or Bronze datasets.

All required financial series were preserved.

The persisted Silver dataset was validated
against the constructed standardized dataset.

### Related Architecture Decisions

ADR-003 and ADR-007.

---


## ADR-013: Use a Long-Format Bronze Model for FRED Observations

**Status:** Implemented

### Context

FRED delivers financial indicators with different
historical coverage and observation calendars.

The selected indicators are distributed across
multiple source CSV files.

A common Bronze data model is required without
introducing premature calendar alignment or
financial transformations.

### Alternatives Considered

- Create separate Bronze tables for each series.
- Create a wide-format table with one row per date.
- Create a long-format table with one row per
  financial series, date, and ingestion batch.

### Decision

Implement a long-format Bronze data model
with the following logical key:

ingestion_id + series_id + observation_date

Preserve original observation dates, raw financial
values, ingestion metadata, and source filenames.

### Rationale

- Preserve independent source observation calendars.
- Avoid premature temporal integration.
- Maintain a consistent table structure.
- Support additional financial series without
  introducing new indicator columns.
- Improve source-level traceability.
- Reduce downstream dependency on source file formats.

### Trade-offs

- Financial series identifiers are repeated
  across multiple records.
- Wide-format analytical consumption may require
  pivoting or additional transformations.
- The logical key requires multiple attributes.
- Additional validation is required to ensure
  uniqueness at the series and date level.

### Implementation Evidence

| Metric | Result |
|---|---:|
| Persisted Bronze records | 31,018 |
| Financial series | 2 |
| Table columns | 9 |
| Duplicate logical keys | 0 |
| Unexpected record loss | 0 |
| Differences after Delta persistence | 0 |

### Future Extensibility

An authenticated FRED REST API integration
could produce the same Bronze data contract
using a JSON-based source parser.

Downstream compatibility would depend on
consistent series identifiers, observation dates,
raw values, and ingestion metadata.

Regression testing would be required before
replacing or introducing alternative ingestion
methods.

### Related Architecture Decisions

ADR-003, ADR-004, ADR-006, ADR-010,
ADR-011 and ADR-012.

---


## ADR-014: Preserve Independent Financial Observation Calendars in FRED Silver

**Status:** Implemented

### Context

FRED financial indicators follow different
observation calendars and availability patterns.

DGS10 contains weekday observations, including
records with missing financial values.

DFF contains observations on both weekdays
and weekends.

Premature calendar alignment could remove
valid source observations or introduce
analytical assumptions into the Silver layer.

### Alternatives Considered

- Convert both indicators to a common weekday calendar.
- Construct a wide-format Silver dataset.
- Preserve independent calendars using long format
  and defer analytical alignment to Gold.

### Decision

Retain the long-format financial data model
in Silver.

Preserve all in-scope observation dates,
including weekends and records containing
missing financial values.

Introduce standardized indicator names,
measurement units, and availability flags.

Defer cross-source alignment and temporal
imputation to Gold.

### Rationale

- Preserve source-specific observation semantics.
- Avoid premature analytical assumptions.
- Maintain reusable standardized financial data.
- Distinguish absent observations from missing values.
- Support multiple downstream analytical calendars.
- Reduce unnecessary coupling between source pipelines.

### Implementation Evidence

| Metric | DGS10 | DFF |
|---|---:|---:|
| Total in-scope observations | 4,563 | 6,389 |
| Weekend observations | 0 | 1,826 |
| Missing financial values | 188 | 0 |
| Absent expected dates | 0 | 0 |

### Cross-Source Analytical Evidence

The preliminary Canadian reference calendar
contains 4,368 complete Canadian yield curve dates.

DGS10 is available on 4,289 of those dates.

Complete-case filtering would exclude 79
Canadian reference dates.

DFF is available on all 4,368 reference dates.

### Trade-offs

- Direct analytical consumption may require pivoting.
- Cross-source integration requires additional logic.
- Downstream consumers must distinguish missing
  values from absent observations.
- Publication timing requires separate evaluation.

### Future Considerations

Gold will define the analytical reference calendar,
evaluate bounded historical imputation, and address
potential look-ahead bias.

Exploratory cross-source comparisons should be
separated from independent source transformations
during pipeline orchestration.

### Related Architecture Decisions

ADR-007, ADR-009, ADR-012 and ADR-013.

---


## ADR-015: Use Full-Table CSV Ingestion for Statistics Canada

**Status:** Implemented

### Context

Statistics Canada provides multidimensional
statistical datasets through multiple
programmatic access mechanisms.

The analytical solution requires monthly
Canadian All-items CPI observations from
Table 18-10-0004-01.

### Alternatives Considered

- Retrieve selected observations through the
  Statistics Canada Web Data Service.
- Download the complete statistical table
  using the official CSV endpoint.
- Retrieve statistical data using SDMX.

### Decision

Use the official automated full-table CSV
download for the initial implementation.

Preserve the complete compressed response,
data CSV, official metadata CSV, and
generated ingestion metadata.

Defer analytical filtering to downstream layers.

### Rationale

- Preserve complete source coverage.
- Maintain access to official statistical metadata.
- Support reproducible downstream processing.
- Avoid premature geographic and product filtering.
- Support historical lookback requirements.
- Enable distributed processing of multidimensional data.

### Trade-offs

- Larger downloads compared with selective extraction.
- Additional storage requirements.
- Additional downstream processing.
- Source updates require full-table retrieval
  under the current implementation.

### Implementation Evidence

| Metric | Result |
|---|---:|
| Original ZIP size | 15,365,135 bytes |
| Uncompressed data CSV size | 161,576,607 bytes |
| Source data columns | 15 |
| Statistical dimensions | 2 |
| Persisted files | 4 |

All source structure and persisted integrity
validations passed.

### Future Enhancement

Selective API-based retrieval may be evaluated
if future requirements justify reducing
source download and processing volumes.

### Related Architecture Decisions

ADR-003, ADR-004, ADR-011 and ADR-012.

---

## ADR-016: Use Stream-Based File Extraction and SHA-256 Integrity Validation

**Status:** Implemented

### Context

The Statistics Canada source data CSV is
significantly larger than the previously
integrated financial datasets.

Materializing the complete uncompressed
file in Python memory would introduce
unnecessary memory consumption.

### Alternatives Considered

- Load complete extracted files into memory.
- Compare complete source and persisted byte arrays.
- Extract files through binary streams and
  validate integrity using chunk-based checksums.

### Decision

Use stream-based ZIP extraction and
SHA-256 checksum validation.

Process binary file contents using
1 MiB chunks during hashing and copying.

Store source checksums in ingestion metadata
and compare them against persisted files.

### Rationale

- Reduce memory requirements during extraction.
- Validate persisted file integrity.
- Support larger source files.
- Enable subsequent integrity verification.
- Maintain reusable validation functions.

### Trade-offs

- Additional checksum calculation time.
- Additional file reads during validation.
- Additional ingestion metadata attributes.

### Implementation Evidence

- Original ZIP checksum validation passed.
- Data CSV checksum validation passed.
- Official metadata CSV checksum validation passed.
- Persisted file size validation passed.
- Generated ingestion metadata validation passed.

### Current Limitation

The compressed HTTP response is still
downloaded into memory.

The implementation avoids materializing
the complete uncompressed data CSV in memory,
but does not implement end-to-end HTTP streaming.

### Future Enhancement

Evaluate streaming HTTP downloads and
incremental checksum calculation for
significantly larger source responses.

### Related Architecture Decisions

ADR-003, ADR-009 and ADR-011.

---


## ADR-017: Use Distributed Spark CSV Processing for Larger Multidimensional Datasets

**Status:** Implemented

### Context

The Statistics Canada source dataset contains
over one million statistical observations
and is significantly larger than the previously
integrated financial datasets.

Previous Bronze implementations constructed
Python record collections before creating
Spark DataFrames.

Applying the same approach to larger datasets
would introduce unnecessary driver-side
memory consumption.

### Alternatives Considered

- Parse the complete source CSV into
  Python record collections.
- Filter the target CPI series before
  constructing the Bronze dataset.
- Read the complete source CSV directly
  using the distributed Spark CSV reader.

### Decision

Use the native Spark CSV reader with an
explicit STRING-based source schema.

Preserve the complete multidimensional
statistical dataset in Bronze.

Standardize technical column names and
enrich observations with source lineage
using Spark DataFrame transformations.

Validate source structure and record counts
through an independent sequential CSV inspection.

### Rationale

- Avoid complete Python record materialization.
- Enable distributed source data processing.
- Preserve multidimensional statistical coverage.
- Maintain compatibility with Spark transformations.
- Support additional future analytical use cases.
- Maintain consistent Bronze preservation principles.

### Implementation Evidence

| Metric | Result |
|---|---:|
| Source CSV size | 161,576,607 bytes |
| Source records | 1,156,923 |
| Persisted Bronze records | 1,156,923 |
| Bronze columns | 20 |
| Unique statistical vectors | 2,139 |
| Malformed CSV records | 0 |
| Duplicate logical keys | 0 |
| Unexpected record loss | 0 |
| Persisted dataset differences | 0 |
| Reported Delta data size | 1,890,454 bytes |

### Trade-offs

- Distributed processing introduces Spark
  execution and scheduling overhead.
- Independent CSV reconciliation requires
  an additional sequential file read.
- Full dataset equivalence validation
  introduces additional computational cost.
- Complete source preservation requires
  more processing than selective extraction.

### Future Considerations

For significantly larger datasets or frequent
incremental loads, evaluate more efficient
record reconciliation and integrity
validation strategies.

Physical partitioning and clustering should
be based on measured query patterns and
performance requirements.

No additional manual storage optimization
is required for the current implementation.

Processing scalability and execution
performance have not been benchmarked.

### Related Architecture Decisions

ADR-003, ADR-004, ADR-006, ADR-009,
ADR-015 and ADR-016.

---


## ADR-018: Extend CPI Historical Lookback for Inflation Feature Engineering

**Status:** Implemented

### Context

The forecasting project begins on January 2, 2009.

Monthly CPI observations require additional
historical coverage to calculate inflation
features using prior reference periods.

The initial ingestion configuration proposed
January 2008 as the CPI lookback boundary.

However, inflation observations available at
the beginning of the forecasting period may
refer to months before January 2009.

### Alternatives Considered

- Retain CPI observations only within
  the forecasting reference period.
- Preserve CPI observations from January 2008.
- Extend CPI historical coverage to January 2007.

### Decision

Retain monthly CPI observations from
January 2007 through June 2026 in Silver.

The extended lookback provides 24 reference
months before the forecasting period.

The original full-table ingestion and Bronze
datasets remain unchanged.

The revised Silver configuration supersedes
the preliminary ingestion lookback proposal.

### Rationale

- Support annual inflation calculations.
- Support monthly inflation calculations.
- Provide flexibility for historical release-date alignment.
- Reduce unnecessary feature initialization limitations.
- Preserve sufficient pre-forecasting economic context.

### Implementation Evidence

| Metric | Result |
|---|---:|
| Historical lookback months | 24 |
| Forecasting reference months | 210 |
| Total Silver reference months | 234 |
| Absent reference months | 0 |
| Missing CPI values | 0 |

### Trade-offs

- Additional historical observations are retained.
- Downstream datasets must distinguish lookback
  periods from the forecasting period.
- Publication timing must still be evaluated separately.

### Related Architecture Decisions

ADR-012 and ADR-015.

---

## ADR-019: Enforce Complete Monthly CPI Coverage and Defer Inflation Features to Gold

**Status:** Implemented

### Context

The national All-items CPI series provides
monthly economic observations that will be
integrated with daily financial indicators.

Missing monthly observations or invalid CPI
index values could compromise inflation
feature calculations.

Statistical reference months do not represent
historical publication dates.

### Alternatives Considered

- Allow incomplete monthly CPI coverage.
- Impute missing CPI observations in Silver.
- Require complete valid monthly CPI coverage
  and defer analytical transformations to Gold.

### Decision

Require a complete monthly observation
sequence within the fixed historical scope.

Reject missing, non-finite, non-positive,
or invalid numeric CPI index values.

Preserve standardized CPI index levels in Silver.

Defer inflation feature calculations,
publication-date alignment, and monthly-to-daily
integration to Gold.

### Rationale

- Maintain consistent statistical observation semantics.
- Prevent incorrect monthly lag calculations.
- Avoid artificial CPI index values.
- Preserve reusable standardized economic data.
- Separate statistical standardization from
  analytical feature engineering.
- Support point-in-time-aware downstream integration.

### Implementation Evidence

| Metric | Result |
|---|---:|
| Expected monthly observations | 234 |
| Persisted monthly observations | 234 |
| Monthly calendar coverage | 100% |
| CPI value availability | 100% |
| Non-positive CPI values | 0 |
| Duplicate logical keys | 0 |
| Critical validation checks passed | 14/14 |

### Trade-offs

- Missing required months prevent persistence
  under the fixed historical scope.
- Gold requires additional temporal integration logic.
- Publication-date information must be obtained
  or addressed through an explicitly documented methodology.

### Future Considerations

Recurring ingestion workflows must account
for unpublished reference months when defining
their effective historical boundaries.

Historical publication timing and data revisions
must be considered during forecasting development.

### Related Architecture Decisions

ADR-007, ADR-009, ADR-014 and ADR-018.

---

## ADR-020: Use Hybrid CPI Release Calendar Acquisition Instead of WDS releaseTime

**Status:** Implemented

### Context

CPI publication dates are required for
historically appropriate inflation feature
alignment.

The WDS API returned CPI values matching
all 234 Silver observations.

However, multiple historical reference
periods shared release timestamps associated
with much later source activity.

Direct automated historical HTML calendar
retrieval returned HTTP 403 responses.

### Alternatives Considered

- Direct use of WDS releaseTime.
- Fixed monthly publication lag.
- Automated historical HTML and PDF extraction.
- Hybrid JSON schedule and historical reference data.

### Decision

Use the official Statistics Canada JSON
release schedule combined with a versioned
historical backfill CSV.

Adapt the original Capstone methodology
and preserve record-level source provenance
and verification status.

### Implementation Evidence

| Metric | Result |
|---|---:|
| JSON schedule observations | 173 |
| Historical backfill observations | 61 |
| Total historical release dates | 234 |
| Missing reference months | 0 |
| Duplicate reference months | 0 |
| Minimum publication lag | 15 days |
| Maximum publication lag | 29 days |

### Trade-offs

Historical backfill data requires explicit
provenance and maintenance.

Calendar completeness does not establish
independent verification of every release date.

### Related Architecture Decisions

ADR-018 and ADR-019.

---

## ADR-021: Manage Historical Publication Metadata as Governed Reference Data

**Status:** Implemented

### Context

Historical publication dates represent
reference metadata required by the Gold
analytical integration layer.

The dataset is small and has limited
transformation complexity.

### Decision

Use a dedicated lightweight reference
data pipeline combining ingestion,
standardization, validation, and Silver
persistence within one notebook.

Preserve the original JSON response,
historical CSV snapshot, ingestion metadata,
and source integrity checksums.

Persist the standardized calendar as:

canadian_yield_curve.silver.statcan_cpi_release_calendar

Keep exploratory source investigations
separate from operational notebooks.

### Rationale

- Avoid unnecessary pipeline fragmentation.
- Preserve source lineage and reproducibility.
- Remove rejected source dependencies from Gold.
- Support automated calendar reconciliation.
- Maintain historical reference data under version control.

### Implementation Evidence

| Metric | Result |
|---|---:|
| Persisted calendar records | 234 |
| Reference table columns | 10 |
| Source checksum validations passed | 2/2 |
| CPI-calendar matched records | 234 |
| Persisted dataset differences | 0 |

### Trade-offs

The lightweight reference pipeline does
not use separate Bronze and Silver notebooks.

Historical full overwrite remains the
current persistence strategy.

### Related Architecture Decisions

ADR-003, ADR-006, ADR-016 and ADR-020.

---

## ADR-022: Calculate Inflation Features at Native Monthly Frequency

**Status:** Implemented

### Context

CPI observations are monthly, while financial
market observations are daily.

Calculating inflation after daily forward filling
would distort the interpretation of monthly and
annual historical changes.

### Decision

Preserve the original Capstone methodology by
calculating inflation at its native monthly
frequency before daily financial integration.

Use PySpark Window functions to construct
one-month and twelve-month historical CPI lags.

Retain YoY inflation as the primary forecasting
indicator and MoM inflation as a complementary
analytical feature.

### Implementation Evidence

| Metric | Result |
|---|---:|
| Monthly observations | 234 |
| Available MoM features | 233 |
| Available YoY features | 222 |
| Expected MoM initialization NULLs | 1 |
| Expected YoY initialization NULLs | 12 |
| Unexpected missing features | 0 |
| Formula validation errors | 0 |

### Trade-offs

Historical initialization requires sufficient
monthly lookback observations.

Expected initialization NULLs are preserved
rather than artificially imputed.

### Related Architecture Decisions

ADR-018, ADR-019 and ADR-020.

---

## ADR-023: Establish Date-Level CPI Information Availability Policy

**Status:** Implemented

### Context

The CPI reference month does not represent
the date when the indicator became publicly
available.

Forecasting features must distinguish statistical
reference periods from information availability.

### Decision

Maintain release_date and available_from_date
as separate analytical attributes.

The initial availability policy assumes
end-of-day forecasting.

Under this policy, available_from_date equals
the reported historical release_date.

Preserve publication verification status and
independent source lineage for CPI observations
and calendar metadata.

Retain valid monthly observations published
after the forecasting cutoff.

Downstream daily integration must prevent
their premature use.

### Implementation Evidence

| Metric | Result |
|---|---|
| First forecasting date | 2009-01-02 |
| Initial eligible CPI reference month | November 2008 |
| Initial eligible CPI YoY | 1.9660% |
| Final forecasting date | 2026-06-30 |
| Final eligible CPI reference month | May 2026 |
| Final eligible CPI YoY | 3.2258% |
| Post-cutoff monthly releases | 1 |
| Invalid availability dates | 0 |

### Trade-offs

The policy does not reconstruct intraday
publication timestamps or historical CPI vintages.

Historical publication verification limitations
are retained in the analytical dataset.

Full daily temporal alignment must be validated
in the downstream integration component.

### Related Architecture Decisions

ADR-018, ADR-020, ADR-021 and ADR-022.

---

## ADR-024: Establish Canadian Yield Curve Reference Calendar

**Status:** Implemented

### Context

Canadian and US financial indicators follow
different observation calendars.

A common analytical calendar is required
for downstream yield curve forecasting.

### Decision

Use Bank of Canada dates containing complete
observed Canadian yield curves as the
financial reference calendar.

Preserve all eligible Canadian reference dates
through left joins with external indicators.

Do not impute Canadian bond yields.

### Implementation Evidence

- Original BoC observations: 4,552.
- Eligible reference dates: 4,368.
- Excluded incomplete yield curves: 184.
- Reference calendar preservation: 100%.
- Canadian financial preservation differences: 0.

### Trade-offs

Dates without complete Canadian yield curves
remain available in Silver but are excluded
from this analytical product.

### Related ADRs

ADR-007 and ADR-014.

---

## ADR-025: Apply Indicator-Specific Bounded Forward Fill

**Status:** Implemented

### Context

Cross-market calendar differences and isolated
missing observations produce gaps in daily
financial indicators.

### Decision

Apply forward fill only to the BoC overnight
rate and US Treasury 10Y yield.

Limit imputation to two Canadian reference-calendar
steps from the last observed value.

Preserve observed values, imputation flags,
effective source dates, and fill distances.

### Implementation Evidence

- Overnight rate imputations: 2.
- US Treasury 10Y imputations: 79.
- Maximum applied fill distance: 1.
- Remaining NULLs in both indicators: 0.
- Forward-fill integrity validations: 6/6 passed.

### Trade-offs

Reference-calendar distance is different
from elapsed calendar-day distance.

The selected source is the latest observed
value within the Canadian reference calendar,
not necessarily the complete source calendar.

### Related ADRs

ADR-007, ADR-014 and ADR-024.

---

## ADR-026: Estimate DFF Availability Using a US Financial Calendar Proxy

**Status:** Implemented

### Context

DFF observation dates do not necessarily
represent public information availability.

Using same-date DFF values may introduce
temporal inconsistencies in forecasting.

### Decision

Estimate DFF availability using the next date
with a valid DGS10 observation.

Preserve both the original same-date DFF value
and the availability-adjusted analytical value.

Preserve the effective source date and
estimated availability date.

Retain expected initialization NULLs.

### Implementation Evidence

- US proxy calendar observations: 4,375.
- Eligible daily DFF observations: 4,367.
- Expected initialization NULLs: 1.
- Different from same-date values: 1,001.
- Invalid temporal assignments: 0.

### Trade-offs

The DGS10 calendar is not an official
historical DFF publication calendar.

Historical release times and data vintages
are not independently reconstructed.

The policy is an explicit MVP approximation.

### Related ADRs

ADR-014 and ADR-024.

---

## ADR-027: Integrate Temporal Indicators Using Availability Intervals

**Status:** Implemented

### Context

Monthly CPI and availability-adjusted DFF
require temporal rather than equality-based
financial integration.

### Decision

Construct non-overlapping availability
intervals using PySpark Window functions.

Use inclusive lower boundaries and
exclusive upper boundaries.

Preserve every Canadian reference date
through temporal left joins.

Validate latest eligible assignments
using an independent maximum-date calculation.

### Implementation Evidence

- Integrated daily records: 4,368.
- Available daily CPI YoY values: 4,368.
- Invalid CPI temporal assignments: 0.
- Invalid DFF temporal assignments: 0.
- Latest eligible CPI mismatches: 0.
- Latest eligible DFF mismatches: 0.

### Physical Execution Assessment

The initial adaptive plan uses Photon
broadcast hash and nested loop joins.

Temporal operations require chronological
sorting and global Window processing.

No measured runtime improvement is claimed.

### Trade-offs

Broadcast nested loop joins may become
expensive as source datasets grow.

Global windows and repeated source processing
require reassessment at larger scales.

### Related ADRs

ADR-023, ADR-024 and ADR-026.

---

## ADR-028: Preserve Reusable Financial Feature Transformations in Gold

**Status:** Implemented

### Context

The original Capstone uses financial levels
and first differences across multiple
forecasting methodologies.

Different models require different historical
lags, rolling features, and sequence lengths.

### Decision

Implement common financial level and
first-difference transformations in Gold.

Preserve the original six-variable
shared feature specification.

Keep algorithm-specific transformations
within downstream forecasting modules.

Preserve historical initialization NULLs.

### Implementation Evidence

- Financial observations: 4,368.
- First-differenced features: 11.
- Complete shared level observations: 4,367.
- Complete shared differenced observations: 4,366.
- First-difference formula errors: 0.

### Trade-offs

Model-specific training datasets require
additional downstream transformations.

Differencing does not independently
establish statistical stationarity.

### Related ADRs

ADR-024, ADR-025 and ADR-026.

---

## ADR-029: Construct Explicit Multi-Horizon Forecasting Targets

**Status:** Implemented

### Context

The original forecasting methodology evaluates
multiple financial prediction horizons.

Target construction must preserve the
chronological reference calendar.

### Decision

Construct future target dates, future spread
levels, and cumulative spread changes for
1-, 5-, and 20-day financial horizons.

Use consecutive Canadian reference-calendar
positions rather than elapsed calendar days.

Preserve observations without realized
future targets for inference purposes.

### Implementation Evidence

| Horizon | Available targets |
|---|---:|
| 1 | 4,367 |
| 5 | 4,363 |
| 20 | 4,348 |

- Invalid target assignments: 0.
- Cumulative change validation errors: 0.

### Trade-offs

Future labels remain NULL near the
historical dataset boundary.

Model-specific eligibility must be evaluated
separately for each forecasting horizon.

### Related ADRs

ADR-024 and ADR-028.

---

## ADR-030: Separate Model Input Contracts from Future Targets

**Status:** Implemented at Gold contract level

### Context

Forecasting datasets contain historical
predictors and future realized outcomes.

Automatic numerical column selection
may accidentally introduce future information.

### Decision

Define explicit base model feature contracts
for univariate and multivariate forecasting.

Separate historical features from
future target attributes and
target-dependent eligibility indicators.

Downstream forecasting modules must
consume explicit approved feature lists.

### Implementation Evidence

- Approved base feature contracts: 4.
- Shared multivariate features: 6.
- Future target attributes: 9.
- Forbidden columns in approved contracts: 0.

### Trade-offs

New model features require explicit
contract updates.

Model-level enforcement remains
a downstream responsibility.

### Related ADRs

ADR-028 and ADR-029.

---

## ADR-031: Enforce Target-Realization Boundaries During Model Training

**Status:** Defined; model-level enforcement pending

### Context

A forecast origin may precede a training
cutoff while its corresponding future
target occurs after that cutoff.

Origin-only filtering is insufficient
for historically valid supervised training.

### Decision

Require realized target dates to be
less than or equal to the applicable
training cutoff.

Evaluate model-specific lookback
requirements independently.

Fit preprocessing transformations
using eligible training information only.

### Implementation Evidence

A 20-day horizon training cutoff simulation
was performed for 2020-12-31.

- Origin-only training records: 2,997.
- Target-aware eligible records: 2,977.
- Premature training labels identified: 20.
- Latest eligible training target: 2020-12-31.

### Trade-offs

Longer forecasting horizons reduce the
number of eligible supervised examples
near training boundaries.

Chronological validation is required
for model tuning and evaluation.

### Related ADRs

ADR-023, ADR-026, ADR-029 and ADR-030.

---

## ADR-032: Separate Distributed Data Engineering from Local Statistical Computation

**Status:** Implemented

### Context

The financial data platform processes source
datasets of different sizes and frequencies.

The original forecasting methodology relies
on specialized Python statistical and machine
learning libraries.

The final analytical dataset is significantly
smaller than the raw source datasets.

### Decision

Use PySpark and Delta Lake for governed
data engineering and analytical preparation.

Select approved historical features before
transferring bounded analytical datasets
to Pandas.

Reuse specialized Python statistical and
forecasting libraries for local computation.

### Implementation Evidence

- Selected analytical observations: 4,368.
- Selected Spark columns: 27.
- Pandas memory consumption: 0.7665 MiB.
- Spark-to-Pandas record count differences: 0.
- Statistical diagnostics implemented using
  Statsmodels 0.15.0.

### Trade-offs

Local computation is appropriate for the
current bounded analytical dataset.

Larger datasets require reassessment of
driver memory, computational complexity,
and distributed execution strategies.

### Related ADRs

ADR-028, ADR-030 and ADR-031.

---

## ADR-033: Separate Descriptive Diagnostics from Training-Specific Statistical Decisions

**Status:** Implemented at diagnostic level

### Context

Statistical properties may differ between
complete historical datasets and information
available during historical training periods.

Full-sample diagnostics can introduce
look-ahead bias if used directly for
historical model specification.

### Decision

Maintain separate full-history and
initial-training diagnostic samples.

Use full-history results for descriptive
interpretation only.

Base model-specific statistical decisions
on eligible historical training information.

Preserve chronological financial observations
while using positional indexing for
statistical estimation.

### Implementation Evidence

| Metric | Full history | Initial training |
|---|---:|---:|
| Observations | 4,366 | 500 |
| Potential I(1) variables | 6 | 4 |
| AIC-selected VECM k_ar_diff | 6 | 0 |
| Johansen trace rank | 3 | 1 |
| Johansen maxeig rank | 3 | 1 |

### Trade-offs

Statistical specifications may vary
across historical training windows.

Repeated statistical estimation may
increase forecasting computational costs.

The initial training sample exhibits
mixed stationarity evidence for two
of the shared financial variables.

Model-level enforcement remains pending.

### Related ADRs

ADR-024, ADR-028, ADR-030, ADR-031
and ADR-032.

---

## ADR-034: Centralize Reusable Forecasting Utilities

**Status:** Implemented

### Context

The original forecasting models share data
loading, feature selection, temporal validation,
prediction alignment, and evaluation requirements.

Duplicating these responsibilities across
notebooks increases maintenance risk.

### Decision

Implement reusable Python modules within src/.

Use notebooks for configuration, execution,
validation, and presentation.

Preserve explicit historical feature contracts
and standardized prediction outputs.

### Implementation Evidence

- Governed forecasting observations: 4,368.
- Approved base feature contracts: 4.
- Future feature rejection test passed.
- Prediction alignment rejection test passed.
- Synthetic metric validations passed.

### Trade-offs

Shared utilities require consistent interfaces
and dependency management.

Model-specific transformations remain
within individual forecasting implementations.

### Related ADRs

ADR-028, ADR-030, ADR-031 and ADR-032.

---

## ADR-035: Establish Common Chronological Evaluation Protocol

**Status:** Implemented at framework level

### Context

Forecasting model comparisons require
consistent temporal boundaries and
realized reference observations.

### Decision

Use the expanding_window_v1 evaluation protocol.

- Historical development: through 2022.
- Validation period: 2023.
- Test period: 2024 through June 2026.
- Forecasting horizons: 1, 5 and 20.
- Minimum training size: 500 observations.

Require common forecast origins and
horizon-specific target realization.

Use validation results for model configuration
and reserve test results for final evaluation.

### Implementation Evidence

- Validation forecast origins: 228.
- Candidate test forecast origins: 604.
- Premature training labels excluded: 20.
- Prediction alignment validation passed.

### Trade-offs

The evaluation protocol differs from
the original Capstone split.

Historical full-sample descriptive analysis
has already been performed.

Model-specific lookbacks and training
enforcement require downstream validation.

### Related ADRs

ADR-029, ADR-030, ADR-031 and ADR-033.

---

## ADR-036: Centralize Forecasting Experiment Tracking with MLflow

**Status:** Implemented at framework level

### Context

Forecasting experiments require consistent
parameter, metric, and artifact management.

### Decision

Use Databricks-hosted MLflow tracking.

Maintain a shared workspace experiment
outside the Git source project.

Centralize tracking through reusable
Python utilities.

Distinguish framework validation runs
from official model evaluation runs.

### Implementation Evidence

- MLflow version: 3.12.0.
- Workspace experiment successfully created.
- Parameters and metrics persisted.
- Configuration and prediction artifacts supported.
- Source Delta version metadata recorded.

### Trade-offs

Experiment tracking depends on workspace
availability and artifact storage.

Recording source versions must be complemented
by version-controlled data consumption.

Model Registry and deployment are outside
the current framework scope.

### Related ADRs

ADR-032, ADR-034 and ADR-035.

---

## ADR-037: Use Version-Controlled Delta Snapshots for Forecasting Evaluations

**Status:** Implemented for all five in-scope forecasting models

### Context

Recording the current Delta table version
does not guarantee that forecasting models
consume the same data snapshot.

Source tables may change as incremental
processing and historical corrections
are introduced.

### Decision

Extend the reusable forecasting data loader
to support explicit Delta version selection.

Use Delta Time Travel to ensure that comparable
forecasting evaluations consume the same
historical source snapshot.

Record the consumed Delta version in MLflow.

### Implementation Evidence

- All five in-scope forecasting models consumed
  Delta version 0 of the governed Gold forecasting
  dataset.
- Consistent source snapshot maintained across
  Naive, ARIMA, VAR, VECM and XGBoost.
- Each model generated 2,496 predictions.
- 12,480 combined historical predictions.
- Thirty official MLflow evaluation runs with
  recorded source Delta version.
- Identical evaluation origins and realized
  target values validated across all models.
- Complete prediction coverage maintained
  across three forecasting horizons and
  two evaluation periods.
  
### Trade-offs

Historical snapshot availability depends
on Delta retention policies.

Long-term reproducibility may require
additional snapshot preservation.

### Related ADRs

ADR-035 and ADR-036.

---

## ADR-038: Separate Model-Specific Forecasting Logic from Shared Execution Utilities

**Status:** Implemented for all five in-scope forecasting models

### Context

Forecasting models require different estimation
procedures but share common data consumption,
validation and evaluation responsibilities.

### Decision

Maintain model-specific implementations
within src/models/.

Reuse shared forecasting utilities for:

- Governed data loading.
- Feature contracts.
- Historical training windows.
- Prediction standardization.
- Evaluation metrics.
- MLflow experiment tracking.

Reuse fitted recursive forecasting models
across multiple forecasting horizons when
methodologically appropriate.

### Implementation Evidence

- Five reusable forecasting implementations.
- Shared data loading, validation, prediction,
  evaluation and experiment tracking utilities.
- 2,496 econometric forecast-origin fits across
  ARIMA, VAR and VECM.
- 123 supervised XGBoost model fits.
- 12,480 standardized historical predictions.
- Thirty official MLflow evaluation runs.

### Trade-offs

Model-specific requirements and dependencies
remain the responsibility of each implementation.

Shared interfaces must accommodate different
forecasting methodologies without introducing
unnecessary complexity.

### Related ADRs

ADR-032, ADR-034 and ADR-036.

---

## ADR-039: Preserve Forecasting Coverage and Model Execution Diagnostics

**Status:** Implemented for ARIMA

### Context

Statistical model fitting may produce
convergence warnings or numerical failures.

Silently removing affected forecasts can
compromise model comparability.

### Decision

Record convergence status, fitting attempts,
warning messages and historical training
boundaries.

Apply controlled fitting retries.

Retain finite non-converged forecasts
with explicit diagnostic metadata and
documented limitations.

Reject invalid numerical predictions.

Do not silently exclude forecasting origins.

### Implementation Evidence

- ARIMA forecast origins: 832.
- Converged fits: 807.
- Non-converged fits: 25.
- Total fitting attempts: 857.
- Complete expected prediction coverage.
- Diagnostic metadata persisted with predictions.
- Sensitivity analysis completed for all 75
  predictions associated with non-converged fits.
- Maximum numerical difference against the
  analytical drift estimate: 0.00010586
  percentage points.

### Trade-offs

Finite non-converged forecasts are not
necessarily reliable estimates.

Model-specific quality acceptance policies
may require stricter convergence thresholds
in production deployments.

### Related ADRs

ADR-034, ADR-035 and ADR-038.

---

## ADR-040: Enforce Development-Only Forecasting Configuration Selection

**Status:** Implemented for econometric models

### Context

Statistical diagnostics and model configuration
selection serve different purposes.

Selecting model configurations using the
complete historical dataset may introduce
future information into historical evaluations.

### Decision

Separate descriptive statistical diagnostics
from forecasting configuration selection.

Determine model orders, lag lengths and
cointegration ranks using observations
available within the development period.

Preserve the selected configuration throughout
validation and test evaluations.

Allow model parameters to be re-estimated
using expanding historical training windows
without changing the selected configuration.

### Implementation Evidence

Development cutoff: 2022-12-31.

- ARIMA order: (0,0,0), selected using BIC.
- VAR lag order: 12, selected using AIC.
- VECM differenced lags: 11, selected using AIC.
- VECM cointegration rank: 2, selected using
  the Johansen trace criterion.
- Configuration parameters recorded in MLflow.
- Historical training boundaries validated.

### Trade-offs

Fixed configurations may not capture structural
changes throughout the evaluation period.

The restricted search scope prioritizes
reproducibility and engineering integration
over exhaustive model optimization.

### Related ADRs

ADR-033, ADR-035 and ADR-038.

---

## ADR-041: Enforce Historical-Only Assumptions for Future Exogenous Inputs

**Status:** Implemented for VAR

### Context

Multivariate forecasting models may require
future exogenous inputs to generate predictions.

Using realized future values would introduce
information that is unavailable at the
forecast origin.

### Decision

Generate required future exogenous inputs
using information available at or before
each forecast origin.

For the recursive VAR implementation,
approximate future CPI differences using
the historical mean of eligible observations.

Record the exogenous forecasting policy
and estimated values in model diagnostics.

Validate the historical-only assumption
against the governed source dataset.

### Implementation Evidence

- Five endogenous financial variables.
- One exogenous CPI difference variable.
- Historical-mean exogenous forecast policy.
- 832 historical VAR model fits.
- Historical exogenous assumptions validated.
- Complete prediction coverage achieved.
- Six VAR evaluation runs registered in MLflow.

### Trade-offs

Historical means provide a reproducible
assumption but do not represent a dedicated
economic forecasting model.

Alternative exogenous forecasting strategies
may improve predictive performance but
increase implementation complexity.

### Related ADRs

ADR-035, ADR-037, ADR-038 and ADR-040.

---

## ADR-042: Enforce Causal Feature Engineering and Supervised Label Availability

**Status:** Implemented for XGBoost

### Context

Supervised forecasting requires historical
predictors and realized training labels.

An observation may precede the training cutoff
while its corresponding future target remains
unavailable.

Feature transformations may also introduce
future information if temporal dependencies
are not explicitly controlled.

### Decision

Construct lagged and rolling features using
strictly historical observations.

Preserve the governed financial calendar
before applying feature eligibility filters.

Restrict supervised training observations
to labels realized at or before the
training cutoff.

Validate historical feature consistency
against a truncated source dataset.

### Implementation Evidence

- Six base financial variables.
- Forty-two lag features.
- Eight rolling features.
- Fifty engineered predictors.
- 4,346 complete feature rows.
- 3,496 historical rows included in the
  feature causality test.
- Horizon-specific label availability validated.
- Complete evaluation feature coverage.

### Trade-offs

Strictly historical transformations introduce
initial lookback requirements.

Longer forecast horizons reduce the number
of immediately eligible training labels.

Historical source revision limitations remain
outside the scope of this transformation-level
causality validation.

### Related ADRs

ADR-028, ADR-034, ADR-035 and ADR-040.

---

## ADR-043: Decouple Model Training Frequency from Forecasting Frequency

**Status:** Implemented for XGBoost

### Context

Training independent supervised models at
every forecast origin can introduce unnecessary
computational overhead.

The portfolio operates within a resource-limited
Databricks Free Edition environment.

### Decision

Train independent XGBoost models for each
forecasting horizon.

Refit models on the first evaluated forecast
origin of each calendar month.

Reuse the trained models for subsequent
forecast origins within that monthly block.

Enforce historical feature and label availability
at every training cutoff.

Record model fitting identifiers and training
metadata with generated predictions.

### Implementation Evidence

- Forty-one monthly evaluation blocks.
- Three independently trained horizon models
  per monthly block.
- 123 successful model fits.
- 2,496 generated predictions.
- 100% expected prediction coverage.
- 95.07% fewer fitting operations compared
  with daily horizon-specific refitting.

### Trade-offs

Monthly refitting may reduce responsiveness
to changing economic conditions.

Forecasting comparisons include different
model training frequencies.

The reduction in fitting operations does not
establish an equivalent reduction in runtime
or identical predictive performance.

### Related ADRs

ADR-032, ADR-038 and ADR-042.

---

## ADR-044: Limit Forecasting Scope to Representative Analytical Models

**Status:** Implemented

### Context

The original academic Capstone evaluated
six forecasting methodologies.

The independent portfolio modernization
prioritizes data engineering, analytics
engineering, reproducibility and operational
integration.

Reproducing all original experiments would
increase implementation complexity without
proportional engineering value.

### Decision

Include five representative forecasting models:

- Naive Random Walk.
- ARIMA.
- VAR.
- VECM.
- XGBoost.

Defer LSTM to a potential future extension.

Exclude exhaustive hyperparameter searches,
additional statistical significance tests,
SHAP analysis and real-time model serving
from the current implementation scope.

Prioritize governed forecasting data products,
incremental processing, automated testing,
orchestration and deployment workflows.

### Implementation Evidence

- Five reusable forecasting implementations.
- Three forecasting horizons.
- Two chronological evaluation periods.
- 12,480 standardized historical predictions.
- Thirty official MLflow evaluation runs.
- Common governed Delta source snapshot.

### Trade-offs

The modernization does not reproduce every
experiment from the original academic research.

Forecasting performance is evaluated within
the selected configurations and operational
constraints.

The architecture may be extended with additional
models without changing its core evaluation
contracts.

### Related ADRs

ADR-034, ADR-038 and ADR-043.

---

## ADR-045: Publish MLflow Evaluation Results as Governed Delta Data Products

**Status:** Implemented

### Context

Forecasting predictions and evaluation metrics
are initially stored in MLflow.

Direct consumption of individual experiment
artifacts introduces unnecessary complexity
for downstream analytical applications.

### Decision

Retrieve historical evaluation results through
metadata-driven MLflow experiment discovery.

Select completed model evaluation runs matching
the approved source snapshot and evaluation
protocol.

Exclude framework validation runs.

Reject missing or duplicate evaluation
combinations before publication.

Publish two governed Gold data products:

- gold.forecast_predictions
- gold.forecast_metrics

### Implementation Evidence

- 33 discovered MLflow runs.
- 30 eligible model evaluation runs.
- Three excluded framework validation runs.
- Zero duplicate evaluation combinations.
- 12,480 consolidated predictions.
- 30 evaluation metric records.
- 240 reconciled metric values.

### Trade-offs

The initial publication scope requires exactly
one eligible run per evaluation combination.

Future evaluation batches will require an
explicit approval or run selection mechanism.

### Related ADRs

ADR-035, ADR-036, ADR-037 and ADR-044.

---

## ADR-046: Normalize Model-Specific Diagnostics Using a Shared Prediction Contract

**Status:** Implemented

### Context

Forecasting models produce common prediction
attributes and different execution diagnostics.

A separate physical schema for every model
would increase downstream integration complexity.

### Decision

Normalize common prediction fields into
a shared structured schema.

Preserve model-specific diagnostic fields
as deterministic JSON.

Retain original MLflow run lineage.

Validate prediction arithmetic and reconcile
recorded metrics before publication.

### Implementation Evidence

- Five distinct artifact structures normalized.
- Ten common prediction artifact fields.
- Model-specific diagnostics preserved.
- 240 metric values reconciled successfully.
- Maximum metric reconciliation difference: 0.0.
- 12,480 predictions aligned with Gold source data.

### Trade-offs

Frequently accessed diagnostic fields may
require dedicated SQL views or structured columns.

CSV artifacts do not preserve all original
Python type information.

### Related ADRs

ADR-034, ADR-039 and ADR-045.

---

## ADR-047: Enforce Explicit Schemas and Logical Data Relationships

**Status:** Implemented

### Context

Schema inference may introduce inconsistent
data types across ingestion executions.

Forecasting predictions and evaluation summaries
require stable data contracts and verifiable
relationships.

### Decision

Define explicit Spark schemas for both
forecasting data products.

Create managed Delta tables using explicit DDL.

Define the logical prediction primary key as:

- run_id
- forecast_origin

Define the logical metrics primary key as:

- run_id

Validate required fields, key uniqueness,
referential integrity and observation counts.

### Implementation Evidence

- Forecast predictions: 17 columns.
- Forecast metrics: 24 columns.
- Zero required-field null violations.
- Zero duplicate logical keys.
- Zero orphan prediction runs.
- Zero orphan metric runs.
- Zero observation count mismatches.

### Trade-offs

Logical key and relationship enforcement
requires explicit pipeline validation.

The current implementation does not rely
on database-enforced primary or foreign keys.

### Related ADRs

ADR-045 and ADR-046.

---

## ADR-048: Preserve Historical Evaluation Records Using Insert-Only MERGE

**Status:** Implemented

### Context

Historical experiment results must be
preserved across repeated ingestion executions.

Unconditional append operations may introduce
duplicates, while overwrite operations may
remove previously published evaluations.

### Decision

Implement reusable insert-only Delta MERGE
utilities using logical primary keys.

Insert unseen keys.

Skip existing keys with identical business
payloads.

Reject existing keys with conflicting payloads.

Preserve the original ingestion timestamp.

Validate both publication targets before
starting persistence.

Publish evaluation metrics before dependent
prediction records.

### Implementation Evidence

- 12,480 prediction records inserted.
- 30 evaluation metric records inserted.
- Zero duplicate records after retries.
- Zero changed original ingestion timestamps.
- Conflicting metric and prediction payloads
  successfully rejected.

### Trade-offs

Persistence assumes a single sequential writer.

Preflight validation and MERGE are separate
operations.

Each target table has an independent
Delta transaction.

Idempotent retries support partial publication
recovery but do not guarantee cross-table
transactional atomicity.

### Related ADRs

ADR-045 and ADR-047.

---

## ADR-049: Validate Idempotency Through Delta Time Travel and Transaction History

**Status:** Implemented

### Context

Stable record counts alone do not establish
that repeated processing preserved existing
data values.

Operational validation requires content-level
reconciliation and transaction-level evidence.

### Decision

Capture baseline Delta versions before
executing idempotency tests.

Test identical input reprocessing and
reprocessing with a different ingestion
timestamp.

Test rejection of modified existing payloads.

Compare complete baseline and current
table contents in both directions.

Inspect Delta transaction history to verify
inserted, updated and deleted row counts.

### Implementation Evidence

- Baseline Delta version: 1 for both tables.
- Final Delta version: 3 for both tables.
- Three recorded MERGE operations per table.
- Zero inserted records during both retries.
- Zero updated records.
- Zero deleted records.
- Zero missing original records.
- Zero unexpected current records.
- Complete source-to-Delta reconciliation.
- Complete persisted referential integrity.

### Trade-offs

Time Travel validation depends on the
availability of retained Delta history.

A new Delta version does not necessarily
indicate a change in table contents.

The current validation demonstrates sequential
idempotency rather than concurrent-write safety.

### Related ADRs

ADR-037, ADR-047 and ADR-048.

---
