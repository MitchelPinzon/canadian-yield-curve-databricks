
# Business Requirements Document (BRD)

## 1. Project Overview

| Attribute | Description |
|---|---|
| Project | Canadian Yield Curve Forecasting |
| Solution | End-to-End Data Engineering & Analytics Platform |
| Document version | 1.0 |
| Author | Mitchel Ivonne Pinzon Riveros |
| Project type | Independent portfolio modernization |
| Domain | Financial Services and Macroeconomic Analytics |
| Status | Historical data platform implemented; operational extensions in progress |

## 2. Business Context

The Canadian 10-year minus 2-year government bond yield spread is an important indicator of monetary policy expectations, economic conditions and fixed-income market dynamics.

Financial institutions, investment analysts and economic researchers can use this indicator to support market monitoring, risk assessment and analytical decision-making.

However, the underlying information originates from multiple institutions, follows different publication schedules and requires consistent temporal alignment.

The original graduate Capstone investigated whether sophisticated forecasting models could outperform a simple Random Walk benchmark.

This independent modernization extends the original academic work into a governed Databricks solution, emphasizing data integration, requirements traceability, reproducibility, quality assurance and operational reliability.

## 3. Business Problem

The solution addresses the following challenges:

- Fragmented economic data across multiple external sources.
- Inconsistent observation frequencies and publication schedules.
- Potential use of unavailable future information in historical analysis.
- Limited operational traceability between source data and analytical outputs.
- Difficulty reproducing and comparing forecasting experiments.
- Risk of duplicate or inconsistent results during repeated processing.
- Need for structured analytical outputs suitable for downstream consumption.


### 3.1. Primary Business Use Case

The proposed solution supports financial and economic
analysts who require reliable macro-financial data
and transparent forecasting information for market
monitoring, interest rate risk assessment and
analytical decision-making.

The primary use case is to assess potential changes
in the Canadian 10Y–2Y yield spread over 1, 5 and
20 financial-day horizons and determine whether
alternative forecasting methodologies provide
meaningful predictive value relative to a simple
Random Walk benchmark.

The expected outcome is a governed and reproducible
analytical platform that delivers integrated economic
observations, comparable forecasting results,
performance metrics and traceable data products.

The platform supports informed decision-making
without automating financial or investment decisions.

## 4. Business Objectives

| ID | Business Objective |
|---|---|
| BO-001 | Establish a reliable and governed source of macro-financial data. |
| BO-002 | Improve consistency and reproducibility of forecasting analysis. |
| BO-003 | Enable transparent comparison of forecasting methodologies. |
| BO-004 | Reduce unnecessary processing and repeated model training. |
| BO-005 | Deliver validated analytical data products for business consumption. |
| BO-006 | Maintain traceability from source data through analytical results. |

## 5. Stakeholder Analysis

The following stakeholder personas represent intended users and delivery responsibilities. They are proposed for this portfolio case study and do not represent formally engaged external clients.

| Stakeholder | Business Need | Expected Deliverable |
|---|---|---|
| Financial Analyst | Compare yield spread movements and forecasting performance | Historical predictions and evaluation metrics |
| Investment / Risk Analyst | Understand forecast reliability and benchmark performance | Model comparison and risk indicators |
| Economic / Policy Analyst | Monitor monetary and macroeconomic conditions | Integrated economic observations |
| Data Engineering Team | Maintain reliable data integration and processing | Governed pipelines and data contracts |
| Analytics Team | Access consistent, reusable analytical datasets | Gold-layer data products |
| QA Analyst | Validate functionality and data integrity | Test cases and execution evidence |
| Business / Product Owner | Confirm solution scope and business acceptance | Requirements and proposed UAT criteria |

## 6. Project Scope

### In Scope

- Integration of Bank of Canada, FRED and Statistics Canada data.
- CPI publication-date alignment.
- Bronze, Silver and Gold architecture.
- Data standardization and quality validation.
- Financial calendar alignment and feature engineering.
- Forecasting horizons of 1, 5 and 20 financial days.
- Five representative forecasting methodologies.
- MLflow experiment tracking.
- Governed historical prediction and metric tables.
- Idempotent Delta persistence.
- Requirements documentation and quality assurance.

### Planned Extensions

- Incremental economic data ingestion.
- Historical revision handling and Change Data Feed.
- Automated pipeline orchestration.
- CI/CD and deployment workflows.
- SQL reporting and business-facing dashboards.

### Out of Scope

- Automated investment or trading decisions.
- Real-time model serving.
- Exhaustive model optimization.
- LSTM implementation in the current modernization.
- Production deployment for an external financial institution.
- Formal external stakeholder acceptance.

## 7. Functional Requirements

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-001 | The system shall retrieve economic observations from approved external sources. | Must | Implemented |
| FR-002 | The system shall preserve raw source data and ingestion lineage. | Must | Implemented |
| FR-003 | The system shall standardize schemas, dates and numerical data types. | Must | Implemented |
| FR-004 | The system shall align economic observations with the governed financial calendar. | Must | Implemented |
| FR-005 | The system shall align CPI observations with their applicable release dates. | Must | Implemented |
| FR-006 | The system shall calculate yield spreads, historical features and multi-horizon targets. | Must | Implemented |
| FR-007 | The system shall evaluate representative forecasting models using common chronological evaluation origins. | Must | Implemented |
| FR-008 | The system shall record forecasting configurations, metrics and source versions. | Must | Implemented |
| FR-009 | The system shall consolidate eligible forecasting results into governed analytical tables. | Must | Implemented |
| FR-010 | The system shall reconcile published predictions and metrics against their original sources. | Must | Implemented |
| FR-011 | The system shall prevent duplicate historical results during repeated processing. | Must | Implemented |
| FR-012 | The system shall reject conflicting payloads associated with existing historical evaluation keys. | Must | Implemented |
| FR-013 | The system shall support incremental ingestion and source revision handling. | Should | Planned |
| FR-014 | The system shall support scheduled and dependency-aware execution. | Should | Planned |
| FR-015 | The system shall provide business-facing analytical views and dashboards. | Should | Planned |

## 8. Non-Functional Requirements

| ID | Category | Requirement | Status |
|---|---|---|---|
| NFR-001 | Data Quality | Published records must satisfy defined schema, key and completeness controls. | Validated |
| NFR-002 | Reproducibility | Historical evaluations must reference a controlled Delta source version. | Validated |
| NFR-003 | Reliability | Repeated publication must not introduce duplicate records or modify existing results. | Validated for sequential execution |
| NFR-004 | Auditability | Published forecasting records must retain experiment identifiers and source lineage. | Validated |
| NFR-005 | Maintainability | Shared processing logic must be organized into reusable modules. | Implemented |
| NFR-006 | Computational Efficiency | The solution should avoid unnecessary training and repeated processing. | Implemented |
| NFR-007 | Governance | Structured data products must be available through governed Unity Catalog tables. | Implemented |
| NFR-008 | Security and Privacy | The portfolio must use public economic data and exclude confidential client information. | Implemented by scope |
| NFR-009 | Operational Monitoring | Scheduled workloads should expose execution status, failures and recovery information. | Planned |

## 9. User Stories and Acceptance Criteria

### US-001: Access Integrated Economic Data

As an economic analyst, I want standardized economic observations from multiple sources so that I can perform consistent macro-financial analysis.

Acceptance criteria:

- Approved source datasets are integrated.
- Financial observation dates are consistent.
- Publication-date alignment rules are applied.
- Critical data quality violations prevent publication.

### US-002: Compare Forecasting Performance

As a financial analyst, I want comparable forecasting results so that I can assess whether alternative models improve upon a simple benchmark.

Acceptance criteria:

- Models use common evaluation origins and target values.
- Forecast horizons include 1, 5 and 20 financial days.
- RMSE, MAE and directional accuracy are available.
- Results retain model and evaluation period identifiers.

### US-003: Reproduce Historical Evaluations

As an analytics engineer, I want traceable evaluation configurations so that I can investigate and reproduce historical analytical results.

Acceptance criteria:

- Source Delta versions are recorded.
- Model configurations are retained in MLflow.
- Prediction artifacts can be retrieved without retraining.
- Recorded metrics can be independently recalculated.

### US-004: Consume Reliable Analytical Outputs

As a business analyst, I want structured forecasting tables so that analytical results can be accessed without extracting individual model artifacts.

Acceptance criteria:

- Prediction and metric data products are available in Unity Catalog.
- All expected evaluation combinations are represented.
- Prediction records reference valid evaluation summaries.
- Observation counts reconcile across both tables.

### US-005: Prevent Duplicate Processing

As a data engineer, I want repeated ingestion to preserve existing records so that failed or repeated processing does not compromise historical data.

Acceptance criteria:

- Reprocessing identical inputs inserts zero duplicate records.
- Original ingestion timestamps remain unchanged.
- Conflicting payloads are rejected.
- Historical table content remains unchanged after retries.

### US-006: Monitor Business Indicators

As a financial analyst, I want a business-facing reporting interface so that I can explore yield spread trends and forecasting performance.

Acceptance criteria:

- Users can filter results by model, horizon and evaluation period.
- Actual and predicted values are distinguishable.
- Benchmark comparisons and limitations are displayed.
- Retrospective test results are distinguished from validation-based model selection.

Status: Planned; business-facing UAT has not yet been executed.

## 10. Measurable Success Criteria

| Success Criterion | Target | Observed Result |
|---|---:|---:|
| Historical evaluation combinations | 30 | 30 |
| Published historical predictions | 12,480 | 12,480 |
| Reconciled metric values | 240 | 240 |
| Maximum metric reconciliation difference | <= 1e-10 | 0.0 |
| Duplicate logical keys | 0 | 0 |
| Required-field null violations | 0 | 0 |
| Orphan evaluation records | 0 | 0 |
| Observation count mismatches | 0 | 0 |
| Duplicate inserts during retry tests | 0 | 0 |
| Modified original ingestion timestamps | 0 | 0 |
| Conflicting payloads rejected | 2 of 2 | 2 of 2 |

These results represent executed technical acceptance checks for the historical data platform.

They do not constitute external stakeholder sign-off or measured financial returns.

## 11. Business Value

The implemented solution provides:

- Consistent access to integrated macro-financial information.
- Reduced dependency on manually retrieving individual experiment artifacts.
- Reproducible historical forecasting comparisons.
- Improved auditability and data quality controls.
- Protection against duplicate historical result publication.
- A reusable foundation for future analytical and operational extensions.

The forecasting results also demonstrate that increased model complexity does not necessarily deliver better predictive performance.

## 12. Assumptions and Constraints

- The solution uses publicly available economic data.
- Historical source revisions may affect point-in-time reproducibility.
- The Databricks Free Edition environment imposes computational constraints.
- Historical forecasting publication assumes a single sequential writer.
- Delta transactions are independent across target tables.
- Business stakeholder personas and UAT scenarios are proposed.
- Incremental source processing and business-facing deployment remain planned.

## 13. Requirements Approval

Technical acceptance evidence is documented in the project notebooks and QA documentation.

Formal client approval, external stakeholder validation and production release authorization have not been performed.

## 14. Related Documentation

- [Business Process and Data Flow](10_business_process_and_data_flow.md)
- [Test Plan and UAT](11_test_plan_and_uat.md)
- [Requirements Traceability, Risks and Defects](12_requirements_traceability.md)
- [Architecture Decisions](07_architecture_decisions.md)
- [Business Rules](08_business_rules.md)

## 15. Project Attribution

This independent portfolio project builds upon the group Capstone completed in the Master of Data Analytics program at the University of Niagara Falls Canada in Summer 2026.

Original academic research contributors:

- Nelson Holguin Alvarez
- Mitchel Ivonne Pinzon Riveros
- Lerneir Ruiz Cifuentes
- Giti Abhilasa

The Databricks modernization and associated business analysis documentation represent an independent portfolio extension by Mitchel Ivonne Pinzon Riveros.
