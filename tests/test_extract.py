
import requests
from unittest.mock import patch

from extract_crypto import fetch_crypto_prices
from extract_fx import fetch_fx_rates


# ---------------- CRYPTO API TESTS ----------------

# Test 1: Crypto API connection failure
def test_crypto_api_failure():
    with patch("extract_crypto.requests.get") as mock_get:
        mock_get.side_effect = requests.exceptions.ConnectionError(
            "API connection failed"
        )

        result = fetch_crypto_prices()

        assert result is None


# Test 2: Crypto API success
def test_crypto_api_success():
    sample_data = {
        "bitcoin": {"usd": 97000},
        "ethereum": {"usd": 3600},
        "solana": {"usd": 150}
    }

    with patch("extract_crypto.requests.get") as mock_get:
        mock_response = mock_get.return_value
        mock_response.json.return_value = sample_data

        result = fetch_crypto_prices()

        assert result == sample_data
        mock_response.raise_for_status.assert_called_once()


# Test 3: Crypto invalid JSON
def test_crypto_invalid_json():
    with patch("extract_crypto.requests.get") as mock_get:
        mock_response = mock_get.return_value
        mock_response.json.side_effect = ValueError("Invalid JSON")

        result = fetch_crypto_prices()

        assert result is None


# ---------------- FX API TESTS ----------------

# Test 4: FX API connection failure
def test_fx_api_failure():
    with patch("extract_fx.requests.get") as mock_get:
        mock_get.side_effect = requests.exceptions.ConnectionError(
            "API connection failed"
        )

        result = fetch_fx_rates()

        assert result is None


# Test 5: FX API success
def test_fx_api_success():
    sample_data = {
        "base": "USD",
        "date": "2026-12-10",
        "rates": {
            "INR": 84.5,
            "EUR": 0.95
        }
    }

    with patch("extract_fx.requests.get") as mock_get:
        mock_response = mock_get.return_value
        mock_response.json.return_value = sample_data

        result = fetch_fx_rates()

        assert result == sample_data
        mock_response.raise_for_status.assert_called_once()


# Test 6: FX invalid JSON
def test_fx_invalid_json():
    with patch("extract_fx.requests.get") as mock_get:
        mock_response = mock_get.return_value
        mock_response.json.side_effect = ValueError("Invalid JSON")

        result = fetch_fx_rates()

        assert result is None
