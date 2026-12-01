# canadian-yield-curve-databricks
End-to-end Databricks lakehouse project for Canadian yield curve analytics and forecasting using PySpark, Delta Lake, Lakeflow, and ML.
# Canadian Yield Curve Forecasting on Databricks

An end-to-end data engineering and forecasting project that rebuilds an award-selected Master's capstone on the Databricks Data Intelligence Platform.

## Project Overview

This project re-engineers a graduate capstone focused on forecasting the Canadian 10-year minus 2-year Government bond yield spread.

The original capstone was developed in my Master of Data Analytics program at the University of Niagara Falls and was selected among the top projects of Summer 2026.

This repository contains my independent reconstruction of the solution using Databricks, with a stronger focus on modern data engineering practices, reproducibility, orchestration, and scalable analytics.

## Business Problem

The Canadian 10Y–2Y yield spread is a widely monitored fixed-income indicator.

Forecasting short-term changes in the spread is challenging because the underlying data comes from multiple institutions, with different frequencies, publication schedules, and market calendars.

The project asks:

> Which modelling approach can most reliably forecast near-term changes in the Canadian 10Y–2Y yield spread at 1-, 5-, and 20-day horizons?

## Data Sources

The project integrates public macro-financial data from:

- Bank of Canada
  - Government of Canada bond yields
  - Overnight policy rate
  - USD/CAD exchange rate

- Federal Reserve Economic Data (FRED)
  - U.S. 10-Year Treasury yield
  - Federal Funds Effective Rate

- Statistics Canada
  - Consumer Price Index

## Target Architecture

```text
Bank of Canada
FRED
Statistics Canada
        |
        v
     Ingestion
        |
        v
   Bronze Layer
   Raw Delta Tables
        |
        v
   Silver Layer
Cleaned and Harmonized Data
        |
        v
     Gold Layer
Analytics and Feature Tables
        |
        v
Forecasting Models
Naive | ARIMA | VAR | VECM | XGBoost | LSTM
        |
        v
Model Evaluation
        |
        v
Analytics / Streamlit Application
```

## Technology Stack

- Databricks
- Apache Spark
- PySpark
- Spark SQL
- Delta Lake
- Lakeflow Jobs
- Unity Catalog
- Python
- MLflow
- Streamlit
- Git / GitHub

## Data Engineering Scope

The Databricks implementation will include:

- API-based ingestion from public financial data sources
- Bronze, Silver, and Gold Delta layers
- schema standardization
- temporal alignment across Canadian and U.S. market calendars
- publication-date alignment for CPI
- missing-data handling
- feature engineering
- data-quality validation
- workflow orchestration
- model tracking and evaluation
- reproducible project structure

## Forecasting Scope

The analytical layer will reproduce and extend the original forecasting framework using:

- Naive Random Walk benchmark
- ARIMA
- VAR
- VECM
- XGBoost
- LSTM

Forecast horizons:

- 1 trading day
- 5 trading days
- 20 trading days

## Project Status

🚧 Work in progress

Current focus:

- [x] Repository structure
- [ ] Databricks project setup
- [ ] Data ingestion
- [ ] Bronze Delta layer
- [ ] Silver transformations
- [ ] Gold feature layer
- [ ] Lakeflow orchestration
- [ ] Forecasting models
- [ ] MLflow experiment tracking
- [ ] Streamlit integration
- [ ] Final documentation

## Background

The original project used a reproducible Bronze–Silver–Gold analytical pipeline and evaluated five forecasting approaches against a Naive Random Walk benchmark.

The Databricks version is being rebuilt independently from the ground up to demonstrate hands-on experience with modern data engineering workflows.

## Author

Mitchel Pinzon  
Analytics Engineer | Data Engineer  
Ontario, Canada
