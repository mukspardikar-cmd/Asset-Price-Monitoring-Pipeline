
import sys
from datetime import datetime

import pandas as pd

from airflow.decorators import dag, task
from airflow.exceptions import AirflowException

sys.path.insert(0, "/opt/airflow/project")

from extract_fx import fetch_fx_rates
from extract_crypto import fetch_crypto_prices
from transform import (
    flatten_fx,
    flatten_crypto,
    validate,
    flag_anomalies,
)
from load import (
    get_engine,
    create_table,
    insert_rows,
    get_previous_prices,
)
from s3_upload import upload_to_s3


@dag(
    dag_id="asset_price_monitoring",
    start_date=datetime(2026, 12, 11),
    schedule="@daily",
    catchup=False,
    tags=["data-engineering", "asset-monitoring", "aws-s3"],
)
def asset_price_monitoring():

    @task
    def extract_fx():
        data = fetch_fx_rates()

        if data is None:
            raise AirflowException("FX extraction failed")

        return data

    @task
    def extract_crypto():
        data = fetch_crypto_prices()

        if data is None:
            raise AirflowException("Crypto extraction failed")

        return data

    @task
    def archive_raw_data(fx_data, crypto_data):
        fx_uploaded = upload_to_s3(fx_data, "fx")
        crypto_uploaded = upload_to_s3(crypto_data, "crypto")

        if not fx_uploaded or not crypto_uploaded:
            raise AirflowException("S3 upload failed")

        return "Raw data successfully archived in S3"

    @task
    def transform_data(fx_data, crypto_data, archive_status):
        fx_rows = flatten_fx(fx_data)
        crypto_rows = flatten_crypto(crypto_data)

        df = pd.DataFrame(fx_rows + crypto_rows)
        df = validate(df)

        if df.empty:
            raise AirflowException("No valid data after validation")

        return df.to_dict(orient="records")

    @task
    def load_data(rows):
        df = pd.DataFrame(rows)
        engine = get_engine()

        try:
            create_table(engine)

            today = str(df["as_of_date"].max())
            yesterday_df = get_previous_prices(engine, today)

            flagged_df = flag_anomalies(df, yesterday_df)

            final_df = flagged_df[
                [
                    "asset_symbol",
                    "asset_type",
                    "price",
                    "as_of_date",
                    "is_anomaly",
                ]
            ]

            insert_rows(engine, final_df)

            print(f"Successfully processed {len(final_df)} records.")

        finally:
            engine.dispose()

    fx_data = extract_fx()
    crypto_data = extract_crypto()

    archive_status = archive_raw_data(fx_data, crypto_data)

    transformed_data = transform_data(
        fx_data,
        crypto_data,
        archive_status,
    )

    load_data(transformed_data)


asset_price_monitoring()
