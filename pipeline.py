
import pandas as pd
import logging
from pathlib import Path

from extract_fx import fetch_fx_rates
from extract_crypto import fetch_crypto_prices
from transform import flatten_fx, flatten_crypto, validate, flag_anomalies
from load import get_engine, create_table, insert_rows, get_previous_prices


# 1. Create logs folder if it doesn't exist
Path("logs").mkdir(exist_ok=True)


# 2. Configure logging
logging.basicConfig(
    filename="logs/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def run():

    logging.info("Pipeline started")

    # 3. Extract data from APIs
    fx_data = fetch_fx_rates()

    if fx_data is not None:
        logging.info("FX data extracted successfully")
    else:
        logging.warning("FX API returned no data")

    crypto_data = fetch_crypto_prices()

    if crypto_data is not None:
        logging.info("Crypto data extracted successfully")
    else:
        logging.warning("Crypto API returned no data")


    # 4. Flatten API data
    rows = []

    if fx_data is not None:
        rows += flatten_fx(fx_data)

    if crypto_data is not None:
        rows += flatten_crypto(crypto_data)

    logging.info("Total records extracted: %d", len(rows))

    if not rows:
        logging.error("No data received from any API. Pipeline stopped.")
        print("No data from any source. Stopping.")
        return


    # 5. Validate data
    df = validate(pd.DataFrame(rows))

    logging.info("Records remaining after validation: %d", len(df))

    if df.empty:
        logging.warning("No valid records after validation. Pipeline stopped.")
        return


    # 6. Database connection
    engine = None

    try:
        engine = get_engine()

        create_table(engine)

        # 7. Fetch previous prices
        today = str(df["as_of_date"].max())

        previous = get_previous_prices(engine, today)

        # 8. Detect anomalies
        flagged = flag_anomalies(df, previous)

        anomaly_count = int(flagged["is_anomaly"].sum())

        logging.info("Total anomalies detected: %d", anomaly_count)


        # 9. Load data into PostgreSQL
        to_load = flagged[
            ["asset_symbol", "asset_type", "price", "as_of_date", "is_anomaly"]
        ]

        insert_rows(engine, to_load)

        logging.info(
            "Data loading completed. Records attempted: %d",
            len(to_load)
        )

        print(f"Done. {anomaly_count} anomalies flagged.")

        logging.info("Pipeline completed successfully")

    except Exception:
        logging.exception("Pipeline failed due to an unexpected error")
        raise

    finally:
        if engine is not None:
            engine.dispose()
            logging.info("Database engine disposed")


if __name__ == "__main__":
    run()
