# Asset Price Monitoring Pipeline

An automated end-to-end data pipeline that collects foreign exchange rates and cryptocurrency prices, validates and transforms the data, detects price anomalies, and stores structured and raw data using PostgreSQL and AWS S3.

## Dashboard

[View Live Streamlit Dashboard](https://asset-price-monitoring-pipeline-mawywxesuvtnfyd4xf2egz.streamlit.app/)

## Tech Stack

- **Language:** Python
- **Data Processing:** Pandas
- **APIs:** Frankfurter API, CoinGecko API
- **Database:** PostgreSQL (Neon)
- **Cloud Storage:** AWS S3
- **Orchestration:** Apache Airflow
- **Dashboard:** Streamlit, Plotly
- **Testing:** Pytest
- **CI/CD:** GitHub Actions

## Pipeline Architecture

1. Extract FX rates and cryptocurrency prices from APIs.
2. Archive raw API responses in AWS S3.
3. Transform and validate the extracted data using Pandas.
4. Detect price anomalies based on daily price movements.
5. Load validated records into PostgreSQL.
6. Prevent duplicate records using a composite primary key.
7. Run automated tests using GitHub Actions.
8. Execute the daily ETL workflow through GitHub Actions.

## Key Features

- Automated FX and cryptocurrency data extraction.
- Data cleaning and validation.
- Anomaly detection for price movements greater than 5%.
- Duplicate prevention in PostgreSQL.
- Raw JSON data archival in AWS S3.
- Airflow DAG for local workflow orchestration.
- Interactive Streamlit dashboard with separate FX and crypto visualizations.
- Automated testing and scheduled pipeline execution.

## Project Structure

```text
Asset-Price-Monitoring-Pipeline/
├── airflow/
├── tests/
├── app.py
├── extract_crypto.py
├── extract_fx.py
├── transform.py
├── load.py
├── pipeline.py
├── s3_upload.py
├── requirements.txt
└── README.md
```

## Run Locally

```bash
git clone https://github.com/mukspardikar-cmd/Asset-Price-Monitoring-Pipeline.git
cd Asset-Price-Monitoring-Pipeline

pip install -r requirements.txt
python pipeline.py
streamlit run app.py
```

Configure the required database and AWS credentials using environment variables in a local `.env` file. Never commit secrets to GitHub.

## Testing

```bash
pytest -v
```

## Author

**Mukta Pardikar**

GitHub: https://github.com/mukspardikar-cmd

LinkedIn: https://www.linkedin.com/in/mukta-pardikar/
