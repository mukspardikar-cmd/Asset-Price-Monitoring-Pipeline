# Asset Price Monitoring Pipeline

An automated end-to-end data engineering project that monitors foreign exchange (FX) rates and cryptocurrency prices, validates incoming data, detects price anomalies, and stores structured and raw data using PostgreSQL and AWS S3.

**Live Dashboard:** https://asset-price-monitoring-pipeline-mawywxesuvtnfyd4xf2egz.streamlit.app/

**GitHub Repository:** https://github.com/mukspardikar-cmd/Asset-Price-Monitoring-Pipeline

## Project Overview

This project builds an automated ETL pipeline to collect and monitor financial market data.

It extracts FX rates and cryptocurrency prices from public APIs, transforms and validates the data using Python and Pandas, identifies unusual price movements, and loads the processed records into PostgreSQL.

Raw API responses are archived in AWS S3. GitHub Actions automates daily pipeline execution, while Apache Airflow is used for local workflow orchestration.

## Architecture

```mermaid
flowchart TD
    A[FX API] --> C[Python Extraction]
    B[Crypto API] --> C
    C --> D[Pandas Transformation]
    D --> E[Data Validation]
    E --> F[Anomaly Detection]
    F --> G[PostgreSQL - Neon]
    C --> H[AWS S3 - Raw Data]
    I[GitHub Actions] --> C
    J[Apache Airflow - Local] --> C
    G --> K[Streamlit Dashboard]
    K --> L[Plotly Visualizations]
```

## Tech Stack

- **Programming:** Python
- **Data Processing:** Pandas, Requests
- **Database:** PostgreSQL, Neon
- **Cloud Storage:** AWS S3, Boto3
- **Workflow Orchestration:** Apache Airflow
- **Automation & CI/CD:** GitHub Actions
- **Dashboard:** Streamlit, Plotly
- **Testing:** Pytest
- **Deployment:** Streamlit Community Cloud

## Key Features

- Automated extraction of foreign exchange rates and cryptocurrency prices.
- Data transformation and validation using Pandas.
- Detection of unusual price movements using a 5% threshold.
- PostgreSQL storage with duplicate prevention using a composite primary key.
- Raw API response archival in AWS S3.
- Daily ETL execution through GitHub Actions.
- Local workflow orchestration using Apache Airflow.
- Interactive dashboard with asset metrics, price trends, anomaly monitoring, and data tables.
- Automated test execution through GitHub Actions.

## Assets Monitored

- **Cryptocurrency:** Bitcoin, Ethereum, Solana.
- **Foreign Exchange:** USD-based exchange rates for selected currencies.

## Dashboard

The Streamlit dashboard provides:

- Total assets monitored.
- Total records stored.
- Number of detected anomalies.
- Latest data date.
- Asset price trend visualizations.
- Anomaly monitoring.
- Asset-level data table.

[Open Live Dashboard](https://asset-price-monitoring-pipeline-mawywxesuvtnfyd4xf2egz.streamlit.app/)

## Project Structure

```text
Asset-Price-Monitoring-Pipeline/
│
├── airflow/
├── tests/
├── .github/
│   └── workflows/
│       ├── tests.yml
│       └── daily_pipeline.yml
│
├── app.py
├── extract_fx.py
├── extract_crypto.py
├── transform.py
├── load.py
├── pipeline.py
├── s3_upload.py
├── requirements.txt
└── README.md
```

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/mukspardikar-cmd/Asset-Price-Monitoring-Pipeline.git
cd Asset-Price-Monitoring-Pipeline
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
DB_HOST=your_database_host
DB_PORT=5432
DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_database_password

AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_DEFAULT_REGION=your_aws_region
```

Use your own credentials. Never commit `.env` to GitHub.

### 4. Run the ETL pipeline

```bash
python pipeline.py
```

### 5. Launch the dashboard

```bash
streamlit run app.py
```

## Automation

GitHub Actions runs the daily ETL workflow using repository secrets for database credentials.

The scheduled workflow is configured for 00:30 UTC (06:00 IST). It can also be triggered manually using the GitHub Actions interface.

A separate workflow runs automated tests on code changes.

## Data Quality & Reliability

- Validates incoming records.
- Handles invalid and missing values.
- Flags price movements exceeding the configured 5% threshold.
- Prevents duplicate records using a composite primary key.
- Separates raw data archival from structured database storage.

## Current Execution Status

The daily GitHub Actions ETL workflow has successfully executed.

Latest verified execution:
- 8 rows processed for insertion.
- PostgreSQL table ready.
- 0 anomalies flagged in the verified run.

The dashboard currently displays 8 asset records. Historical trend analysis will become more informative as daily records accumulate.

## Future Improvements

- Expand historical price analysis.
- Add configurable anomaly thresholds.
- Implement advanced anomaly detection.
- Add more financial assets and currencies.
- Improve dashboard filtering and reporting.

---

**Author:** Mukta Pardikar  
**GitHub:** [mukspardikar-cmd](https://github.com/mukspardikar-cmd)