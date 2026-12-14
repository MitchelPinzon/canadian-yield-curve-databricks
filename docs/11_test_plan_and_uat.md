
# Quality Assurance, Test Plan and User Acceptance Testing

## 1. Test Plan Overview

| Attribute | Description |
|---|---|
| Project | Canadian Yield Curve Forecasting |
| Document version | 1.0 |
| Test environment | Databricks Free Edition |
| Test scope | Historical data integration, forecasting and results publication |
| Test owner | Mitchel Ivonne Pinzon Riveros |
| Execution approach | Notebook-based validation and controlled integration testing |
| Technical acceptance | Completed for historical data products |
| Formal business UAT | Proposed; not yet executed |

## 2. Test Objectives

- Verify that implemented functionality satisfies business and data requirements.
- Validate data quality across integrated datasets.
- Confirm historical forecasting consistency and reproducibility.
- Verify interface compatibility and schema compliance.
- Validate prediction and metric reconciliation.
- Prevent duplicate processing and inconsistent historical records.
- Maintain traceability between requirements, test cases and execution evidence.

## 3. Test Strategy

| Test Type | Objective |
|---|---|
| Functional Testing | Confirm expected transformations and business rules |
| Data Quality Testing | Validate completeness, uniqueness and data consistency |
| Integration Testing | Verify interactions between source systems, Delta tables and MLflow |
| Regression Testing | Verify that repeated processing preserves existing behavior |
| Negative Testing | Confirm invalid inputs are rejected |
| Reconciliation Testing | Compare source, transformed and persisted information |
| Temporal Integrity Testing | Verify historical feature and target availability |
| User Acceptance Testing | Assess fitness for intended business use |

The historical validation checks were executed during development.

Formal business UAT scenarios are defined separately and have not been executed with external stakeholders.

## 4. Entry Criteria

- Business and technical requirements are defined.
- Required historical source data is available.
- Source interfaces and target schemas are identified.
- The approved Delta snapshot is available.
- Test datasets and expected results are defined.
- Required Databricks and MLflow access is available.

## 5. Executed Test Cases

### Data Integration and Forecasting

| Test ID | Requirement | Test Procedure | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| TC-001 | FR-001, FR-002 | Retrieve and inspect approved historical source datasets | Source information and lineage available | BoC, FRED and Statistics Canada integrated | Pass |
| TC-002 | FR-003, NFR-001 | Validate standardized Silver and Gold datasets | Critical data quality checks pass | Historical datasets validated | Pass |
| TC-003 | FR-004 | Validate integrated financial observation dates | Consistent governed financial calendar | 4,368 integrated observations | Pass |
| TC-004 | FR-005 | Validate CPI reference month and release-date alignment | CPI values respect configured release-date policy | Gold temporal checks passed | Pass |
| TC-005 | FR-006 | Reconcile forecast target dates and values | Targets correspond to 1, 5 and 20 financial days | Multi-horizon alignment validated | Pass |
| TC-006 | FR-007, NFR-002 | Evaluate five models using common chronological origins and source snapshot | Comparable evaluation coverage | 832 origins and 2,496 predictions per model | Pass |
| TC-007 | FR-007 | Compare engineered XGBoost features using full and truncated datasets | Historical features remain consistent | 3,496 historical rows and 50 predictors checked | Pass |
| TC-008 | FR-007 | Validate XGBoost training cutoffs and realized target dates | No training labels beyond applicable cutoff | All monthly fitting boundaries validated | Pass |
| TC-009 | FR-008, NFR-004 | Inspect completed MLflow runs and prediction artifacts | Evaluation lineage and artifacts available | 30 official evaluation runs validated | Pass |
| TC-010 | NFR-006 | Validate monthly model reuse for XGBoost | Complete prediction coverage with fewer fitting operations | 123 fits and 2,496 predictions | Pass |

### Forecasting Results Publication

| Test ID | Requirement | Test Procedure | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| TC-011 | FR-009 | Discover and filter MLflow evaluation runs | Exactly 30 eligible combinations | 30 eligible; 3 framework runs excluded | Pass |
| TC-012 | FR-009 | Retrieve and normalize all prediction artifacts | Consistent prediction structure | 12,480 predictions normalized | Pass |
| TC-013 | FR-010 | Recalculate metrics from prediction artifacts | All metrics match within tolerance | 240 of 240 matched; maximum difference 0.0 | Pass |
| TC-014 | FR-010 | Compare prediction origins, target dates and realized values against Gold | Complete source alignment | 12,480 predictions reconciled | Pass |
| TC-015 | NFR-001 | Validate Spark schemas and required fields | No schema or required-field violations | 17 and 24 columns; zero null violations | Pass |
| TC-016 | NFR-001 | Validate logical primary keys | No duplicate keys | Zero duplicates | Pass |
| TC-017 | FR-010 | Validate prediction-to-metrics relationships | No orphan runs or count mismatches | Zero orphans and zero mismatches | Pass |
| TC-018 | FR-009, NFR-007 | Publish validated results through Delta MERGE | All approved results inserted | 12,480 predictions and 30 metric records inserted | Pass |
| TC-019 | FR-011, NFR-003 | Reprocess identical input records | No additional records inserted | Zero inserts in both tables | Pass |
| TC-020 | FR-011, NFR-003 | Reprocess records with a different ingestion timestamp | Original timestamps preserved | Zero changed timestamps | Pass |
| TC-021 | FR-012 | Submit an existing metric key with a modified RMSE | Conflicting record rejected | Expected exception raised | Pass |
| TC-022 | FR-012 | Submit an existing prediction key with a modified predicted value | Conflicting record rejected | Expected exception raised | Pass |
| TC-023 | NFR-003, NFR-004 | Compare baseline and current Delta versions | Original contents remain unchanged | Zero missing or unexpected records | Pass |
| TC-024 | NFR-004 | Inspect Delta transaction history | No unexpected updates or deletions | Zero updates and deletes | Pass |
| TC-025 | FR-010 | Reconcile persisted tables against validated Spark inputs | Complete content reconciliation | Zero missing or unexpected records | Pass |
| TC-026 | FR-010 | Validate persisted cross-table relationships | Complete evaluation coverage | 30 runs; no orphan records or count mismatches | Pass |

## 6. Detailed Test Case Example

### TC-019: Duplicate Processing Prevention

**Business Requirement:** FR-011

**Objective:** Verify that historical forecasting results can be safely reprocessed without creating duplicate records.

**Preconditions:**

- Forecasting results are available in the governed Gold tables.
- The original publication completed successfully.
- Existing logical primary keys are unique.

**Test Data:**

- 12,480 prediction records.
- 30 evaluation metric records.
- Existing MLflow run identifiers.

**Test Steps:**

1. Capture the baseline Delta table versions.
2. Record the original table counts.
3. Reprocess the same validated input records.
4. Execute the insert-only MERGE.
5. Inspect inserted and skipped record counts.
6. Compare table contents against the baseline.
7. Inspect Delta transaction history.

**Expected Result:**

- Zero additional records inserted.
- Existing records remain unchanged.
- No duplicate logical primary keys.
- Original ingestion metadata is preserved.

**Actual Result:**

| Measurement | Result |
|---|---:|
| Prediction records reprocessed | 12,480 |
| Metric records reprocessed | 30 |
| Duplicate inserts | 0 |
| Updated records | 0 |
| Deleted records | 0 |
| Missing original records | 0 |
| Unexpected records | 0 |

**Execution Date:** December 11, 2026

**Status:** Pass

**Evidence:** `notebooks/06_forecasting_results/01_consolidate_forecasting_results`, cells 28-36.

### TC-021: Immutable Metric Payload Protection

**Business Requirement:** FR-012

**Objective:** Verify that an existing historical evaluation record cannot be silently changed through reprocessing.

**Test Steps:**

1. Select an existing evaluation record.
2. Preserve its original run identifier.
3. Modify the RMSE value in a temporary input DataFrame.
4. Submit the conflicting input to the persistence function.
5. Verify that the expected exception is raised.
6. Reconcile persisted records against the baseline.

**Expected Result:** Reject the conflicting record without changing the target table.

**Actual Result:** `Immutable payload conflict detected.`

**Status:** Pass

**Evidence:** Consolidation notebook, cells 31-32.

## 7. Execution Evidence Index

| Evidence ID | Location | Validation Area |
|---|---|---|
| EV-001 | notebooks/01_ingestion | Source ingestion |
| EV-002 | notebooks/03_silver | Standardization and source validation |
| EV-003 | notebooks/04_gold | Integration, publication-date alignment and forecasting targets |
| EV-004 | notebooks/05_forecasting/02_forecasting_setup | Shared evaluation framework |
| EV-005 | notebooks/05_forecasting/03_naive_random_walk through 07_xgboost | Model evaluation and experiment tracking |
| EV-006 | notebooks/05_forecasting/07_xgboost, cells 8-13 | Feature causality and supervised training integrity |
| EV-007 | notebooks/06_forecasting_results/01_consolidate_forecasting_results, cells 5-16 | Artifact discovery, normalization and reconciliation |
| EV-008 | notebooks/06_forecasting_results/01_consolidate_forecasting_results, cells 17-27 | Spark contracts and initial Delta publication |
| EV-009 | notebooks/06_forecasting_results/01_consolidate_forecasting_results, cells 28-37 | Idempotency, negative testing and persisted data reconciliation |

## 8. Proposed User Acceptance Testing

The following scenarios are intended for future business validation.

Stakeholder roles represent proposed personas rather than actual external participants.

| UAT ID | User Role | Business Scenario | Acceptance Criteria | Status |
|---|---|---|---|---|
| UAT-001 | Financial Analyst | Compare forecasting models | User can distinguish model, horizon, period and benchmark performance | Not executed |
| UAT-002 | Economic Analyst | Review historical yield spread trends | User can interpret observation dates and yield spread values | Not executed |
| UAT-003 | Risk Analyst | Review forecast reliability | User can identify model limitations and distinguish validation from test outcomes | Not executed |
| UAT-004 | Data / QA Analyst | Investigate an evaluation result | User can trace a published result to its MLflow run and source snapshot | Not executed |
| UAT-005 | Business Owner | Confirm analytical reporting readiness | Required indicators, filters, explanations and acceptance criteria are approved | Not executed |

## 9. UAT Coordination Plan

For a future team-based delivery:

1. Confirm participating business stakeholders.
2. Review the approved requirements and UAT scenarios.
3. Prepare representative test data and user access.
4. Conduct business walkthroughs.
5. Record actual outcomes and user feedback.
6. Log and prioritize identified defects.
7. Coordinate remediation and retesting.
8. Obtain formal stakeholder approval.

No external UAT coordination or client sign-off is claimed for the current portfolio implementation.

## 10. Defect Management Procedure

| Status | Description |
|---|---|
| New | Issue identified and documented |
| Triaged | Impact, severity and priority assessed |
| In Progress | Root cause investigation or remediation underway |
| Ready for Retest | Corrective action implemented |
| Resolved | Retesting confirms expected behavior |
| Deferred | Resolution postponed with documented rationale |

Defect records should contain:

- Unique identifier.
- Affected requirement or component.
- Observed behavior and expected behavior.
- Reproduction steps.
- Business and technical impact.
- Severity and priority.
- Corrective action.
- Retest evidence and status.

## 11. Exit Criteria

Historical technical acceptance requires:

- Complete expected evaluation coverage.
- Successful metric and source reconciliation.
- No duplicate logical primary keys.
- No required-field violations.
- No orphan evaluation records.
- Successful idempotency and negative tests.
- Documented limitations and unresolved risks.

The historical forecasting data products satisfy these implemented technical checks.

Operational release requires additional automation, business-facing validation and formal approval.

## 12. Test Execution Summary

| Measurement | Observed Result |
|---|---:|
| Forecasting models evaluated | 5 |
| Official evaluation runs | 30 |
| Predictions validated | 12,480 |
| Metric values reconciled | 240 |
| Duplicate inserts during retry tests | 0 |
| Conflicting payloads rejected | 2 |
| Orphan evaluation records | 0 |
| Observation count mismatches | 0 |

The test cases in this document retrospectively organize actual development validation evidence.

They should not be interpreted as independently executed automated test scripts or formally signed client acceptance tests.

## 13. Related Documentation

- [Business Requirements](09_business_requirements.md)
- [Business Process and Data Flow](10_business_process_and_data_flow.md)
- [Requirements Traceability, Risks and Defects](12_requirements_traceability.md)
