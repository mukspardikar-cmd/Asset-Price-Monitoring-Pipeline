
import pandas as pd
from unittest.mock import patch, MagicMock

import pipeline


def test_pipeline_successful_run():

    # Sample FX API response
    fx_data = {
        "date": "2026-12-10",
        "rates": {
            "INR": 84.5,
            "EUR": 0.95
        }
    }

    # Sample Crypto API response
    crypto_data = {
        "bitcoin": {"usd": 97000},
        "ethereum": {"usd": 3600}
    }

    # Mock database engine
    mock_engine = MagicMock()

    # Mock previous prices (first run)
    previous_prices = pd.DataFrame(
        columns=["asset_symbol", "price"]
    )

    with patch("pipeline.fetch_fx_rates", return_value=fx_data), \
         patch("pipeline.fetch_crypto_prices", return_value=crypto_data), \
         patch("pipeline.get_engine", return_value=mock_engine), \
         patch("pipeline.create_table") as mock_create_table, \
         patch("pipeline.get_previous_prices", return_value=previous_prices), \
         patch("pipeline.insert_rows") as mock_insert:

        pipeline.run()

        # Check database table creation
        mock_create_table.assert_called_once_with(mock_engine)

        # Check that data was loaded
        mock_insert.assert_called_once()

        # Check that database engine was disposed
        mock_engine.dispose.assert_called_once()
