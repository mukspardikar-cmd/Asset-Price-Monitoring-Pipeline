
import os
import logging
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# Create logs folder if it doesn't exist
Path("logs").mkdir(exist_ok=True)


# Configure logging
logging.basicConfig(
    filename="logs/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# Read values from .env file
load_dotenv()


def get_engine():
    """Build and test the database connection using .env values."""

    engine = None

    try:
        user = os.getenv("DB_USER")
        password = os.getenv("DB_PASSWORD")
        host = os.getenv("DB_HOST")
        port = os.getenv("DB_PORT")
        name = os.getenv("DB_NAME")

        # Check required database configuration
        if not all([user, password, host, port, name]):
            raise ValueError(
                "Missing database configuration in .env file"
            )

        # Safely construct database URL
        url = URL.create(
            drivername="postgresql+psycopg2",
            username=user,
            password=password,
            host=host,
            port=int(port),
            database=name
        )
        engine = create_engine(
            url,
            connect_args={"sslmode": "require"}
        )

        # Test database connection
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))

        logging.info("Database connection successful")

        return engine

    except Exception:
        logging.exception("Database connection failed")

        if engine is not None:
            engine.dispose()

        raise


def create_table(engine):
    """Create asset_prices table if it does not exist."""

    sql = """
    CREATE TABLE IF NOT EXISTS asset_prices (
        asset_symbol VARCHAR(50) NOT NULL,
        asset_type VARCHAR(10) NOT NULL,
        price NUMERIC NOT NULL,
        as_of_date DATE NOT NULL,
        fetched_at TIMESTAMP DEFAULT NOW(),
        is_anomaly BOOLEAN DEFAULT FALSE,
        PRIMARY KEY (asset_symbol, as_of_date)
    );
    """

    try:
        with engine.begin() as conn:
            conn.execute(text(sql))

        logging.info("Table asset_prices is ready")
        print("Table asset_prices is ready.")

    except Exception:
        logging.exception("Failed to create asset_prices table")
        raise


def insert_rows(engine, df):
    """Insert records without creating duplicates."""

    sql = """
    INSERT INTO asset_prices
    (asset_symbol, asset_type, price, as_of_date, is_anomaly)
    VALUES
    (:asset_symbol, :asset_type, :price, :as_of_date, :is_anomaly)
    ON CONFLICT (asset_symbol, as_of_date) DO NOTHING;
    """

    try:
        records = df.to_dict(orient="records")

        if not records:
            logging.info("No records available for insertion")
            print("No records to insert.")
            return

        with engine.begin() as conn:
            conn.execute(text(sql), records)

        logging.info(
            "Data insertion attempted for %d records",
            len(records)
        )

        print(f"Tried to insert {len(records)} rows.")

    except Exception:
        logging.exception("Failed to insert records into database")
        raise


def get_previous_prices(engine, today):
    """Get the most recent stored price of each asset before today."""

    sql = """
    SELECT DISTINCT ON (asset_symbol) asset_symbol, price
    FROM asset_prices
    WHERE as_of_date < :today
    ORDER BY asset_symbol, as_of_date DESC;
    """

    try:
        with engine.connect() as conn:
            result = conn.execute(text(sql), {"today": today})
            rows = result.fetchall()

        df = pd.DataFrame(
            rows,
            columns=["asset_symbol", "price"]
        )

        df["price"] = df["price"].astype(float)

        logging.info(
            "Previous prices fetched successfully: %d records",
            len(df)
        )

        return df

    except Exception:
        logging.exception("Failed to fetch previous prices")
        raise


# This block runs only when you execute: python load.py
if __name__ == "__main__":

    engine = get_engine()

    try:
        create_table(engine)

        test_df = pd.DataFrame([
            {
                "asset_symbol": "INR",
                "asset_type": "fx",
                "price": 84.5,
                "as_of_date": "2026-12-10",
                "is_anomaly": False
            },
            {
                "asset_symbol": "bitcoin",
                "asset_type": "crypto",
                "price": 97000,
                "as_of_date": "2026-12-10",
                "is_anomaly": False
            },
        ])

        insert_rows(engine, test_df)

    finally:
        engine.dispose()
