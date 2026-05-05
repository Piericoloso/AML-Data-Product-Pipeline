# AML-Data-Product-Pipeline
This project demonstrates a simplified data pipeline that ingests, transforms, and structures transaction data into a reusable data product for risk analysis.
## Pipeline Overview
Raw CSV → Cleaning (Python/Pandas) → Aggregation (SQL/Pandas) → Customer Risk Summary
## Key Features
- Data cleaning and normalization (timestamps, missing values)
- Customer-level aggregation (transaction volume, average amount, velocity)
- Time-based features (last 7-day activity)
- Simple risk logic to flag high-risk customers
- Modular structure separating ingestion, transformation, and logic layers

## Output
- `data/processed/processed_transactions.csv` – cleaned and enriched transaction data  
- `data/processed/customer_risk_summary.csv` – aggregated customer-level risk dataset  

## Purpose
Demonstrates how raw transactional data can be transformed into a reusable **data product** for compliance and risk analysis, with focus on clarity, structure, and auditability.
