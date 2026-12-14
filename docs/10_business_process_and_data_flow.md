
# Business Process and Data Flow

## 1. Purpose

This document describes the current-state academic solution, the modernized target-state architecture, system interfaces, data transformations and operational controls supporting Canadian yield curve forecasting.

## 2. As-Is Process: Original Academic Solution

The original graduate Capstone established a local research-oriented data pipeline, a three-tier data architecture, forecasting experiments and a decision-support framework.

The modernization builds upon this foundation rather than replacing an entirely manual process.

```mermaid
flowchart TD
    A[External Economic Data Sources] --> B[Local Research Data Pipeline]
    B --> C[Bronze Silver Gold Data Preparation]
    C --> D[Feature Engineering and Statistical Analysis]
    D --> E[Forecasting Experiments]
    E --> F[Model Performance Comparison]
    F --> G[Research Findings and Decision Support]
```

### Improvement Opportunities

| Area | Original Research Context | Modernization Opportunity |
|---|---|---|
| Data storage | Research-oriented architecture | Governed Delta tables |
| Execution | Local analytical environment | Databricks-based processing |
| Experiment tracking | Research evaluation workflow | Centralized MLflow tracking |
| Data contracts | Research dataset requirements | Explicit schemas and logical relationships |
| Results consumption | Research outputs and dashboard | Governed analytical data products |
| Reprocessing | Historical analysis workflow | Explicit idempotency controls |
| Traceability | Academic methodology | Requirements, business rules, ADRs and tests |

## 3. To-Be Process: Modernized Data Solution

```mermaid
flowchart TD
    subgraph Sources[External Systems]
        A[Bank of Canada]
        B[FRED]
        C[Statistics Canada]
        D[CPI Release Calendar]
    end

    subgraph Platform[Databricks and Unity Catalog]
        E[Raw File Preservation]
        F[Bronze Raw Observations]
        G[Silver Standardization]
        H{Data Quality Gate}
        I[Gold Integrated Economic Data]
        J[Forecasting Features and Targets]
        K[Five Forecasting Models]
        L[MLflow Experiment Tracking]
        M[Artifact Retrieval and Normalization]
        N{Reconciliation Gate}
        O[Gold Forecast Predictions]
        P[Gold Forecast Metrics]
    end

    subgraph Consumption[Planned Business Consumption]
        Q[SQL Analytical Views]
        R[Business Dashboard]
        S[Financial and Economic Analysts]
    end

    A --> E
    B --> E
    C --> E
    D --> G
    E --> F
    F --> G
    G --> H
    H -->|Pass| I
    H -->|Fail| X[Investigate Data Quality Issue]
    I --> J
    J --> K
    K --> L
    L --> M
    M --> N
    N -->|Pass| O
    N -->|Pass| P
    N -->|Fail| Y[Reject Publication and Investigate]
    O -.-> Q
    P -.-> Q
    I -.-> Q
    Q -.-> R
    R -.-> S
```

Solid lines represent implemented historical processing relationships.

Dotted lines represent planned business-consumption capabilities.

## 4. Process Description

| Step | Process | Input | Output | Control |
|---|---|---|---|---|
| 1 | Source ingestion | Public economic data | Raw files and observations | Source lineage |
| 2 | Standardization | Raw observations | Silver datasets | Schema and value checks |
| 3 | Temporal integration | Daily and monthly series | Integrated economic observations | Calendar and release-date rules |
| 4 | Feature engineering | Integrated observations | Forecasting dataset | Historical eligibility and target alignment |
| 5 | Forecast evaluation | Controlled Delta snapshot | Predictions and metrics | Common evaluation origins |
| 6 | Experiment tracking | Model outputs | MLflow runs and artifacts | Configuration and source version |
| 7 | Results consolidation | Approved MLflow artifacts | Normalized records | Metric and source reconciliation |
| 8 | Publication | Validated Spark DataFrames | Gold result tables | Insert-only MERGE |
| 9 | Business consumption | Governed Gold products | Analytical views and reports | Planned UAT |

## 5. System Interface Specifications

| Interface ID | Source System | Data / Format | Destination | Key Controls |
|---|---|---|---|---|
| IF-001 | Bank of Canada Valet API | JSON economic observations | Raw storage and Bronze | Series identification and observation dates |
| IF-002 | FRED | CSV / ZIP economic series | Raw storage and Bronze | Series and observation identification |
| IF-003 | Statistics Canada | CSV / ZIP monthly CPI data | Raw storage and Bronze | CPI vector and reference month |
| IF-004 | CPI Release Calendar | JSON and reference CSV | Silver release calendar | Release-date alignment and provenance |
| IF-005 | Gold Forecasting Dataset | Delta table | Forecasting framework | Explicit historical source version |
| IF-006 | Forecasting Framework | Metrics, parameters and CSV artifacts | MLflow | Experiment and model identity |
| IF-007 | MLflow | Prediction artifacts and run metadata | Gold result tables | Schema normalization and reconciliation |
| IF-008 | Unity Catalog Gold | Structured Delta data | SQL / dashboard | Planned business-consumption contract |

## 6. High-Level Data Requirements

| Data Domain | Required Information | Granularity | Business Rule |
|---|---|---|---|
| Canadian Government Yields | Yield values by maturity | Financial observation date | Required yields must support spread calculations |
| Canadian Policy Rate | Overnight interest rate | Observation date | Historical alignment required |
| United States Rates | Treasury yield and federal funds rate | Observation date | Cross-market and availability alignment |
| Foreign Exchange | USD/CAD exchange rate | Observation date | Governed historical series selection |
| Inflation | CPI index and year-over-year change | Reference month | Publication-date availability required |
| Forecast Features | Historical levels and differences | Financial observation date | Future values excluded from predictors |
| Forecast Predictions | Actual and predicted levels and changes | Run and forecast origin | Common prediction contract |
| Evaluation Metrics | Forecast error and benchmark measures | Evaluation run | Reconciled against prediction artifacts |

## 7. Target Data Mapping

### Forecast Predictions

Target table: `canadian_yield_curve.gold.forecast_predictions`

| Source Attribute | Target Attribute | Data Type |
|---|---|---|
| MLflow run identifier | run_id | STRING |
| Model identity | model | STRING |
| Evaluation period | evaluation_period | STRING |
| Forecast horizon | horizon | INT |
| Forecast reference date | forecast_origin | DATE |
| Realized target date | target_date | DATE |
| Observed spread | actual_level | DOUBLE |
| Forecast spread | predicted_level | DOUBLE |
| Forecast error | forecast_error | DOUBLE |
| Model-specific diagnostics | diagnostics_json | STRING |
| Source Delta version | source_delta_version | BIGINT |
| Publication timestamp | ingested_at | TIMESTAMP |

The complete table contains 17 columns.

Logical primary key: `run_id + forecast_origin`.

### Forecast Metrics

Target table: `canadian_yield_curve.gold.forecast_metrics`

| Source Attribute | Target Attribute | Data Type |
|---|---|---|
| MLflow run identifier | run_id | STRING |
| Experiment identifier | experiment_id | STRING |
| Model identity | model | STRING |
| Evaluation period | evaluation_period | STRING |
| Forecast horizon | horizon | INT |
| Evaluation sample size | observations | BIGINT |
| Root mean squared error | rmse | DOUBLE |
| Mean absolute error | mae | DOUBLE |
| Directional accuracy | directional_accuracy_pct | DOUBLE |
| Benchmark error | naive_rmse | DOUBLE |
| Relative model performance | rmse_skill_score | DOUBLE |
| Model configuration | model_parameters_json | STRING |

The complete table contains 24 columns.

Logical primary key: `run_id`.

The complete physical schemas are defined in `src/forecasting_schemas.py`.

## 8. Data Relationships

```mermaid
erDiagram
    FORECAST_METRICS ||--|{ FORECAST_PREDICTIONS : contains

    FORECAST_METRICS {
        string run_id PK
        string experiment_id
        string model
        string evaluation_period
        int horizon
        long observations
        double rmse
        double mae
    }

    FORECAST_PREDICTIONS {
        string run_id PK, FK
        date forecast_origin PK
        date target_date
        double actual_level
        double predicted_level
        double forecast_error
        string diagnostics_json
    }
```

The relationship is logically enforced through pipeline validation rather than database-enforced primary and foreign keys.

## 9. Exception Handling and Reprocessing

```mermaid
flowchart TD
    A[Incoming Validated Results] --> B{Existing Logical Key?}
    B -->|No| C[Insert New Record]
    B -->|Yes| D{Identical Business Payload?}
    D -->|Yes| E[Skip Existing Record]
    D -->|No| F[Reject Conflicting Input]
    C --> G[Validate Persisted Data]
    E --> G
    F --> H[Investigate Inconsistency]
    G --> I[Reconcile Counts and Relationships]
```

The publication process preserves historical results and original ingestion timestamps.

Retries with identical payloads do not create duplicate records.

Conflicting historical payloads are rejected before the MERGE operation.

## 10. Operational Responsibilities

The following responsibility model is proposed for a future team-based implementation.

| Activity | Responsible Role | Review / Approval Role |
|---|---|---|
| Business requirements | Business Analyst | Business Owner |
| Interface specifications | Business Analyst / Data Engineer | Solution Architect |
| Pipeline implementation | Data Engineer | Technical Lead |
| Analytical methodology | Analytics Specialist | Analytics Lead |
| Test design and execution | QA / Business Analyst | Delivery Lead |
| Business acceptance | Business Users | Business Owner |
| Production deployment | Engineering / Platform Team | Technical Lead |

These roles are illustrative. The independent portfolio modernization does not claim actual external client or vendor coordination.

## 11. Implementation Boundary

Implemented:

- Historical ingestion and data integration.
- Governed Bronze, Silver and Gold tables.
- Five forecasting models and MLflow tracking.
- Results consolidation and reconciliation.
- Idempotent historical publication.

Planned:

- Incremental source ingestion.
- Automated operational scheduling.
- Deployment automation.
- SQL reporting and dashboard consumption.
- Formal user acceptance and release approval.

## 12. Related Documentation

- [Business Requirements](09_business_requirements.md)
- [Test Plan and UAT](11_test_plan_and_uat.md)
- [Requirements Traceability](12_requirements_traceability.md)
- [Architecture Decisions](07_architecture_decisions.md)
- [Business Rules](08_business_rules.md)
