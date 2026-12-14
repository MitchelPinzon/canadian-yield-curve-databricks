
# Canadian Yield Curve Forecasting

### End-to-End Data Engineering, Business Analysis & Analytics Solution

![Databricks](https://img.shields.io/badge/Databricks-FF3621?style=flat&logo=databricks&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Apache Spark](https://img.shields.io/badge/Apache%20Spark-E25A1C?style=flat&logo=apachespark&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-336791?style=flat)
![Delta Lake](https://img.shields.io/badge/Delta%20Lake-003366?style=flat)
![MLflow](https://img.shields.io/badge/MLflow-0194E2?style=flat&logo=mlflow&logoColor=white)

## Executive Summary

An independent modernization of a graduate financial analytics Capstone, demonstrating how a complex business problem can be translated into a governed, reproducible and validated data solution.

The project combines business analysis, requirements engineering, system integration, data engineering, quality assurance and forecasting to support analytical decision-making around the Canadian government bond yield curve.

It emphasizes the complete journey from understanding business needs to designing technical solutions, validating implementation outcomes and publishing reliable analytical data products.

## Business Context

The difference between Canadian 10-year and 2-year government bond yields is an important macro-financial indicator.

Financial analysts, investment professionals and economic researchers can use it to monitor interest rate expectations, economic conditions and market dynamics.

However, relevant economic information is distributed across multiple institutions and arrives at different frequencies and publication schedules.

The solution addresses the need for consistent data integration, historically aligned information, transparent forecasting comparisons and reliable analytical outputs.


## Business Use Case

### Core Research Question

Can more sophisticated forecasting models
outperform a simple Naive Random Walk benchmark
when predicting changes in the Canadian 10Y–2Y
government bond yield spread over 1, 5 and 20
financial-day horizons?

### Business Rationale

More sophisticated forecasting models introduce
additional computational, implementation and
maintenance costs.

The objective is to determine whether their
predictive improvements justify this additional
complexity and provide meaningful value for
financial decision-support.

### Decision-Support for Financial and Economic Analysis

Financial institutions and investment professionals
require reliable information to monitor changes in
interest rate expectations, assess macroeconomic
conditions and understand fixed-income market dynamics.

This project addresses the following business question:

**How can financial analysts reliably monitor and
anticipate changes in the Canadian 10-year minus
2-year government bond yield spread, while determining
whether advanced forecasting methodologies provide
meaningful value over a simple benchmark?**

The proposed solution integrates economic information
from multiple external institutions into a governed
analytical platform that supports historical market
analysis, forecasting evaluation and transparent
benchmark comparison.

### Illustrative Business Scenario

A financial analyst preparing a monthly market
outlook needs to:

1. Review historical yield curve movements.
2. Understand relevant inflation, interest rate
   and exchange rate conditions.
3. Assess potential spread movements over
   1, 5 and 20 financial-day horizons.
4. Compare forecasting methodologies against
   a transparent benchmark.
5. Evaluate historical forecast reliability.
6. Trace analytical results to their underlying
   data sources and evaluation configurations.

### Expected Business Deliverables

- Integrated macro-financial datasets.
- Historical yield spread analysis.
- Multi-horizon forecasting results.
- Model performance and benchmark comparisons.
- Governed prediction and evaluation data products.
- Data quality and reconciliation evidence.
- Requirements, business rules and traceability.
- Business-facing analytical dashboards (planned).

### Expected Business Benefits

- More consistent access to macro-financial information.
- Improved analytical reproducibility and auditability.
- Evidence-based evaluation of forecasting complexity.
- Reduced unnecessary processing and reconciliation effort.
- Reliable analytical inputs for market monitoring,
  risk assessment and scenario analysis.

### Business Decision Boundary

The solution is designed as a decision-support
platform rather than an automated investment
or trading system.

Forecasting outputs should complement professional
financial analysis and should not be interpreted
as guaranteed future market outcomes.

The current implementation validates historical
data products and forecasting evaluations.

Operational forecasting, business-facing dashboards
and external stakeholder acceptance remain planned.

The business scenario and stakeholder roles are
illustrative and do not represent an actual
financial institution engagement.

## Business Objectives

- Integrate fragmented economic information into a governed data platform.
- Improve consistency and reproducibility of analytical evaluations.
- Compare forecasting methodologies against a transparent benchmark.
- Maintain data lineage and operational traceability.
- Prevent duplicate or inconsistent historical result publication.
- Enable downstream analytical consumption.

## Business Analysis and Solution Delivery

The project includes a structured business analysis documentation layer connecting business objectives to functional requirements, system design, implementation and quality assurance.

| Deliverable | Description |
|---|---|
| [Business Requirements Document](docs/09_business_requirements.md) | Business objectives, stakeholder personas, functional and non-functional requirements, user stories and acceptance criteria |
| [Business Process and Data Flow](docs/10_business_process_and_data_flow.md) | As-Is and To-Be processes, system interfaces, data mapping and exception handling |
| [Test Plan and UAT](docs/11_test_plan_and_uat.md) | Executed technical tests, positive and negative scenarios, regression checks and proposed UAT |
| [Requirements Traceability](docs/12_requirements_traceability.md) | Requirement-to-implementation mapping, test evidence, risks and defect management |
| [Architecture Decisions](docs/07_architecture_decisions.md) | Technical design decisions, rationale, implementation evidence and trade-offs |
| [Business Rules](docs/08_business_rules.md) | Data transformation, validation and analytical processing rules |

Technical acceptance evidence reflects actual implementation results.

Formal external stakeholder UAT and client sign-off have not been performed.

## Solution Architecture

```mermaid
flowchart TD
    A[Bank of Canada] --> E[Source Ingestion]
    B[FRED] --> E
    C[Statistics Canada] --> E
    D[CPI Release Calendar] --> G

    E --> F[Bronze Raw Data]
    F --> G[Silver Standardized Data]
    G --> H[Quality and Temporal Alignment]
    H --> I[Gold Economic Data Products]
    I --> J[Forecasting Features and Targets]
    J --> K[Forecasting Framework]
    K --> L[MLflow Experiment Tracking]
    L --> M[Artifact Normalization and Reconciliation]
    M --> N[Gold Forecast Predictions]
    M --> O[Gold Forecast Metrics]

    N -.-> P[SQL Analytics and Business Dashboard]
    O -.-> P
    I -.-> P
```

The historical data architecture and forecasting publication layers are implemented.

The business-facing consumption layer is planned.

## Data Sources

| Source | Information | Integration Format |
|---|---|---|
| Bank of Canada | Government bond yields, overnight rate and USD/CAD | Valet API / JSON |
| FRED | U.S. Treasury yield and federal funds rate | CSV / ZIP |
| Statistics Canada | Consumer Price Index | CSV / ZIP |
| CPI Release Calendar | Historical publication-date references | JSON / CSV |

## Technical Implementation

### Data Engineering

- Multi-source economic data ingestion.
- Raw source preservation and ingestion lineage.
- Bronze, Silver and Gold Medallion Architecture.
- Unity Catalog managed Delta tables.
- Explicit Spark schemas and data contracts.
- Financial calendar integration.
- Publication-date alignment and historical feature eligibility.
- Delta Time Travel and controlled source snapshots.
- Insert-only MERGE and immutable record protection.

### Analytics Engineering

- Integrated business-ready economic datasets.
- Yield spread and macroeconomic feature transformations.
- Multi-horizon forecasting targets.
- Standardized prediction and evaluation contracts.
- Metric reconciliation and referential integrity.
- Governed analytical data products.

### Forecasting Integration

Five representative forecasting methodologies are implemented:

- Naive Random Walk
- ARIMA
- VAR
- VECM
- XGBoost

Models are evaluated at 1, 5 and 20 financial-day horizons using common evaluation origins and realized target values.

MLflow records evaluation metrics, model configurations, source versions and prediction artifacts.

## Quality Assurance and Testing

The solution includes executed validation checks for:

- Schema compatibility and required fields.
- Logical primary key uniqueness.
- Historical feature and target availability.
- Forecast origin and target date alignment.
- Artifact-to-metric reconciliation.
- Source-to-target reconciliation.
- Cross-table referential integrity.
- Duplicate prevention during retries.
- Original ingestion timestamp preservation.
- Conflicting historical payload rejection.

### Selected Test Results

| Validation | Observed Result |
|---|---:|
| Prediction records reconciled | 12,480 |
| Evaluation metrics reconciled | 240 / 240 |
| Maximum metric reconciliation difference | 0.0 |
| Required-field null violations | 0 |
| Duplicate logical keys | 0 |
| Orphan evaluation records | 0 |
| Observation count mismatches | 0 |
| Conflicting payload rejection tests | 2 / 2 passed |

## Engineering Case Study: Reliable Historical Publication

Historical prediction and metric results are retrieved directly from MLflow without retraining the forecasting models.

Five distinct artifact structures are normalized into two governed Gold data products.

The publication process implements an insert-only Delta MERGE strategy:

| Incoming Record | System Behavior |
|---|---|
| New logical key | Insert |
| Existing key with identical payload | Skip |
| Existing key with conflicting payload | Reject |

The initial publication inserted 12,480 predictions and 30 evaluation records.

Two subsequent retry scenarios reprocessed a combined 25,020 records without introducing duplicates or modifying existing content.

Delta Time Travel and transaction history were used to validate complete record preservation.

The demonstrated idempotency applies to sequential execution. Cross-table transactional atomicity and concurrent-writer safety are not guaranteed.

## Engineering Case Study: Computational Efficiency

XGBoost uses 50 causal lag and rolling predictors with horizon-specific supervised training controls.

Monthly refitting decouples training frequency from forecasting frequency.

| Measure | Result |
|---|---:|
| Daily refitting alternative | 2,496 model fits |
| Implemented monthly refitting | 123 model fits |
| Fitting operations avoided | 2,373 |
| Reduction in fitting operations | 95.07% |
| Historical prediction coverage | 100% |

This represents a reduction in the number of fitting operations, not a measured equivalent reduction in runtime.

## Analytical Outcomes

Observed twenty-day test performance:

| Model | RMSE | MAE | RMSE Improvement vs. Benchmark |
|---|---:|---:|---:|
| VECM | 0.099975 | 0.077076 | +7.16% |
| Naive Random Walk | 0.107688 | 0.083245 | Reference |
| VAR | 0.109197 | 0.083419 | -1.40% |
| XGBoost | 0.110425 | 0.084811 | -2.54% |
| ARIMA | 0.111664 | 0.086388 | -3.69% |

Errors are expressed in percentage points.

VECM achieved the strongest observed twenty-day test performance in the modernization.

However, the Random Walk remains the preferred model under validation-only selection using the primary-horizon RMSE.

These findings illustrate that increased model complexity does not necessarily deliver improved predictive accuracy.

The modernization uses a different evaluation design from the original academic research. Results should not be interpreted as directly comparable to the original research metrics or as evidence of statistically significant superiority.

## Governed Data Products

| Data Product | Purpose | Records |
|---|---|---:|
| gold.cpi_monthly_features | Monthly inflation and release-date features | 234 |
| gold.integrated_daily_observations | Integrated macro-financial observations | 4,368 |
| gold.forecasting_dataset | Historical features and multi-horizon targets | 4,368 |
| gold.forecast_predictions | Standardized historical forecasting results | 12,480 |
| gold.forecast_metrics | Evaluation metrics and MLflow lineage | 30 |

## Repository Structure

```text
canadian-yield-curve-databricks/
├── config/
├── docs/
├── notebooks/
│   ├── 00_exploration/
│   ├── 01_ingestion/
│   ├── 02_bronze/
│   ├── 03_silver/
│   ├── 04_gold/
│   ├── 05_forecasting/
│   └── 06_forecasting_results/
├── src/
│   ├── models/
│   ├── forecasting_config.py
│   ├── forecasting_data.py
│   ├── forecasting_validation.py
│   ├── forecasting_predictions.py
│   ├── forecasting_metrics.py
│   ├── experiment_tracking.py
│   ├── forecasting_results.py
│   ├── forecasting_schemas.py
│   └── delta_persistence.py
└── README.md
```

## Project Highlights

| Metric | Result |
|---|---:|
| Integrated economic source institutions | 3 |
| Managed Delta tables | 12 |
| Historical financial observations | 4,368 |
| Forecasting models | 5 |
| Historical predictions published | 12,480 |
| Official MLflow evaluation runs | 30 |
| Metric values reconciled | 240 / 240 |
| Duplicate inserts during retry tests | 0 |
| Orphan evaluation records | 0 |
| Documented architecture decisions | 49 |


## Project Status

### Completed

- Historical source ingestion.
- Medallion Architecture.
- Data quality and temporal integration.
- Forecasting feature engineering.
- Five-model forecasting integration.
- MLflow evaluation tracking.
- Historical forecasting data products.
- Idempotent Delta persistence.
- Business requirements and process documentation.
- QA evidence and requirements traceability.

### In Development / Planned

- Incremental source ingestion and historical revision handling.
- Change Data Feed.
- Automated test suite.
- Lakeflow Jobs and pipeline monitoring.
- CI/CD and deployment automation.
- SQL analytical views.
- Streamlit business dashboard.
- Formal business-facing user acceptance.

## Responsible AI-Assisted Development

AI-assisted tools supported documentation drafting, technical design, code development, troubleshooting and test scenario generation.

Outputs were reviewed and refined against project requirements and actual execution evidence.

The project uses publicly available economic information and excludes confidential employer or client datasets.

## Background and Attribution

This project originated from the group Capstone:

**Forecasting the Canadian 10-Year Minus 2-Year Government Bond Yield Spread: A Comparative Evaluation of Econometric and Machine-Learning Models Against a Naive Random Walk Benchmark**

Master of Data Analytics  
University of Niagara Falls Canada  
Summer 2026

The original Capstone established the research problem, analytical methodology and forecasting evaluation framework.

This repository represents my independent modernization of that work into a Databricks-based data engineering and analytics solution, including governed data products, operational controls and structured business analysis documentation.

The original project used a reproducible Bronze–Silver–Gold analytical pipeline and evaluated five forecasting approaches against a Naive Random Walk benchmark.

The Databricks version is being rebuilt independently from the ground up to demonstrate hands-on experience with modern data engineering workflows.

## Author

Mitchel Pinzon  

Business Systems Analysis | Data Engineering | Analytics Engineering | Data & Analytics Consulting | Solution Delivery

Ontario, Canada

[LinkedIn](https://www.linkedin.com/in/mitchel-ivonne-pinzón-riveros-55b357198/)

[GitHub](https://github.com/MitchelPinzon)