
import pandas as pd
from unittest.mock import MagicMock, patch

from load import (
    insert_rows,
    get_previous_prices,
    create_table,
    get_engine
)



# -------------------------------
# Tests for insert_rows()
# -------------------------------

def test_insert_rows_empty_dataframe():

    mock_engine = MagicMock()

    df = pd.DataFrame(
        columns=[
            "asset_symbol",
            "asset_type",
            "price",
            "as_of_date",
            "is_anomaly"
        ]
    )

    insert_rows(mock_engine, df)

    mock_engine.begin.assert_not_called()


def test_insert_rows_success():

    mock_engine = MagicMock()

    df = pd.DataFrame([
        {
            "asset_symbol": "INR",
            "asset_type": "fx",
            "price": 84.5,
            "as_of_date": "2026-12-11",
            "is_anomaly": False
        }
    ])

    insert_rows(mock_engine, df)

    mock_engine.begin.assert_called_once()


def test_insert_rows_database_error():

    mock_engine = MagicMock()
    mock_engine.begin.side_effect = Exception("Database error")

    df = pd.DataFrame([
        {
            "asset_symbol": "INR",
            "asset_type": "fx",
            "price": 84.5,
            "as_of_date": "2026-12-11",
            "is_anomaly": False
        }
    ])

    try:
        insert_rows(mock_engine, df)
        assert False, "Expected database error"
    except Exception as error:
        assert str(error) == "Database error"


# -------------------------------
# Tests for get_previous_prices()
# -------------------------------

def test_get_previous_prices_success():

    mock_engine = MagicMock()
    mock_connection = MagicMock()

    mock_engine.connect.return_value.__enter__.return_value = mock_connection

    mock_connection.execute.return_value.fetchall.return_value = [
        ("INR", 84.5),
        ("bitcoin", 97000)
    ]

    result = get_previous_prices(mock_engine, "2026-12-11")

    assert len(result) == 2
    assert list(result.columns) == ["asset_symbol", "price"]
    assert result.iloc[0]["asset_symbol"] == "INR"
    assert result.iloc[0]["price"] == 84.5


def test_get_previous_prices_database_error():

    mock_engine = MagicMock()
    mock_engine.connect.side_effect = Exception(
        "Database connection failed"
    )

    try:
        get_previous_prices(mock_engine, "2026-12-11")
        assert False, "Expected database error"
    except Exception as error:
        assert str(error) == "Database connection failed"

from load import create_table


# -------------------------------
# Tests for create_table()
# -------------------------------

def test_create_table_success():

    mock_engine = MagicMock()
    mock_connection = MagicMock()

    mock_engine.begin.return_value.__enter__.return_value = mock_connection

    create_table(mock_engine)

    mock_connection.execute.assert_called_once()


def test_create_table_database_error():

    mock_engine = MagicMock()
    mock_engine.begin.side_effect = Exception("Table creation failed")

    try:
        create_table(mock_engine)
        assert False, "Expected database error"
    except Exception as error:
        assert str(error) == "Table creation failed"

# -------------------------------
# Tests for get_engine()
# -------------------------------

def test_get_engine_success():

    mock_engine = MagicMock()
    mock_connection = MagicMock()

    mock_engine.connect.return_value.__enter__.return_value = mock_connection

    with patch("load.create_engine", return_value=mock_engine) as mock_create_engine, \
         patch("load.os.getenv") as mock_getenv:

        mock_getenv.side_effect = {
            "DB_USER": "test_user",
            "DB_PASSWORD": "test_password",
            "DB_HOST": "localhost",
            "DB_PORT": "5432",
            "DB_NAME": "test_db"
        }.get

        engine = get_engine()

        assert engine == mock_engine
        mock_create_engine.assert_called_once()
        mock_engine.connect.assert_called_once()

        engine.dispose()


def test_get_engine_missing_configuration():

    with patch("load.os.getenv", return_value=None):

        try:
            get_engine()
            assert False, "Expected configuration error"

        except ValueError as error:
            assert str(error) == "Missing database configuration in .env file"


