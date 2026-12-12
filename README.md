![Pipeline Tests](https://github.com/mukspardikar-cmd/Asset-Price-Monitoring-Pipeline/actions/workflows/tests.yml/badge.svg)
# Asset Price Monitoring Pipeline

 **Live Dashboard:** https://asset-price-monitoring-pipeline-mawywxesuvtnfyd4xf2egz.streamlit.app/

A complete data engineering project for automated foreign exchange and cryptocurrency price monitoring using Python, Apache Airflow, PostgreSQL, AWS S3 and Streamlit.
# Asset Price Monitoring Pipeline

An end-to-end data engineering project that collects foreign exchange (FX) rates and cryptocurrency prices, validates and transforms the data, detects unusual price movements, and stores the results in PostgreSQL and AWS S3.

## Project Overview

This pipeline monitors:
- Foreign exchange rates using the Frankfurter API.
- Cryptocurrency prices using the CoinGecko API.

It uses Apache Airflow to orchestrate the workflow and AWS S3 to archive raw API responses.

## Architecture

```mermaid
flowchart TD
    A[Frankfurter FX API] --> C[Apache Airflow]
    B[CoinGecko Crypto API] --> C
    C --> D[Extract FX and Crypto]
    D --> E[Archive Raw JSON in AWS S3]
    E --> F[Transform and Validate with Pandas]
    F --> G[Detect Price Anomalies]
    G --> H[Load Data into PostgreSQL]
```

## Technology Stack

- **Programming:** Python
- **Data Processing:** Pandas
- **Orchestration:** Apache Airflow
- **Database:** PostgreSQL
- **Database Connectivity:** SQLAlchemy
- **Cloud Storage:** AWS S3
- **AWS SDK:** Boto3
- **APIs:** Frankfurter, CoinGecko
- **Testing:** Pytest
- **Containerization:** Docker

## Key Features

- Extracts FX and cryptocurrency prices from REST APIs.
- Runs FX and crypto extraction as independent Airflow tasks.
- Archives raw API responses in AWS S3 as JSON files.
- Transforms nested API responses into structured datasets.
- Validates data and filters invalid or negative prices.
- Detects price movements exceeding a configurable 5% threshold.
- Stores processed data in PostgreSQL.
- Uses database conflict handling to avoid duplicate records.
- Includes automated tests using Pytest.

## Pipeline Workflow

1. Extract FX rates and cryptocurrency prices.
2. Archive raw API responses in AWS S3.
3. Flatten and validate the extracted data using Pandas.
4. Compare current prices with previous available prices.
5. Flag unusual price movements.
6. Load processed records into PostgreSQL.

## Project Structure

```text
Asset-Price-Monitoring-Pipeline/
│
├── airflow/
│   ├── dags/
│   │   └── asset_price_monitoring_dag.py
│   ├── Dockerfile
│   ├── docker-compose.yaml
│   └── requirements.txt
│
├── tests/
│   ├── test_extract.py
│   ├── test_load.py
│   ├── test_pipeline.py
│   └── test_transform.py
│
├── extract_fx.py
├── extract_crypto.py
├── transform.py
├── load.py
├── pipeline.py
├── s3_upload.py
├── requirements.txt
└── .gitignore
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/mukspardikar-cmd/Asset-Price-Monitoring-Pipeline.git
cd Asset-Price-Monitoring-Pipeline
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_PORT=5433
DB_NAME=asset_rates
DB_USER=your_username
DB_PASSWORD=your_password
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_DEFAULT_REGION=ap-south-1
```

Use your own PostgreSQL and AWS credentials. Never commit `.env` files or credentials to GitHub.

### 5. Run the pipeline

```bash
python pipeline.py
```

### 6. Run tests

```bash
pytest -v
```

## Apache Airflow

The project includes a Docker-based Apache Airflow setup.

To start Airflow, navigate to the `airflow` directory and configure the required environment files before starting the services.

```bash
docker compose up -d
```

Open the Airflow UI at:

`http://localhost:8080`

The DAG is named `asset_price_monitoring`.

## Future Improvements

- Implement GitHub Actions for automated testing and CI.
- Add monitoring and alert notifications.
- Improve anomaly detection with historical price analysis.
- Deploy the pipeline to a cloud-based execution environment.

## Author

**Mukta Pardikar**

GitHub: [mukspardikar-cmd](https://github.com/mukspardikar-cmd)
