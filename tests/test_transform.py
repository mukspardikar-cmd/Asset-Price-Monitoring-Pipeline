
import pandas as pd

from transform import (
    flatten_fx,
    flatten_crypto,
    validate,
    flag_anomalies
)


# Test 1: FX data flattening
def test_flatten_fx():
    data = {
        "date": "2026-12-10",
        "rates": {"INR": 84.5, "EUR": 0.95}
    }

    result = flatten_fx(data)

    assert len(result) == 2
    assert result[0]["asset_symbol"] == "INR"
    assert result[0]["asset_type"] == "fx"
    assert result[0]["price"] == 84.5
    assert result[0]["as_of_date"] == "2026-12-10"


# Test 2: Crypto data flattening
def test_flatten_crypto():
    data = {
        "bitcoin": {"usd": 97000},
        "ethereum": {"usd": 3600}
    }

    result = flatten_crypto(data)

    assert len(result) == 2
    assert result[0]["asset_symbol"] == "bitcoin"
    assert result[0]["asset_type"] == "crypto"
    assert result[0]["price"] == 97000
    assert result[0]["as_of_date"] == str(pd.Timestamp.today().date())


# Test 3: Valid prices should remain
def test_validate_valid_prices():
    df = pd.DataFrame({
        "asset_symbol": ["INR", "EUR"],
        "price": [84.5, 0.95]
    })

    result = validate(df)

    assert len(result) == 2


# Test 4: Negative prices should be removed
def test_validate_negative_prices():
    df = pd.DataFrame({
        "asset_symbol": ["INR", "EUR"],
        "price": [84.5, -0.95]
    })

    result = validate(df)

    assert len(result) == 1
    assert result.iloc[0]["asset_symbol"] == "INR"


# Test 5: Null prices should be removed
def test_validate_null_prices():
    df = pd.DataFrame({
        "asset_symbol": ["INR", "GBP"],
        "price": [84.5, None]
    })

    result = validate(df)

    assert len(result) == 1
    assert result.iloc[0]["asset_symbol"] == "INR"


# Test 6: Large price change should be flagged
def test_flag_anomalies_large_change():
    today_df = pd.DataFrame({
        "asset_symbol": ["bitcoin"],
        "asset_type": ["crypto"],
        "price": [110000]
    })

    yesterday_df = pd.DataFrame({
        "asset_symbol": ["bitcoin"],
        "price": [100000]
    })

    result = flag_anomalies(today_df, yesterday_df)

    assert result.iloc[0]["is_anomaly"] == True


# Test 7: Small price change should not be flagged
def test_flag_anomalies_small_change():
    today_df = pd.DataFrame({
        "asset_symbol": ["bitcoin"],
        "asset_type": ["crypto"],
        "price": [102000]
    })

    yesterday_df = pd.DataFrame({
        "asset_symbol": ["bitcoin"],
        "price": [100000]
    })

    result = flag_anomalies(today_df, yesterday_df)

    assert result.iloc[0]["is_anomaly"] == False


# Test 8: No previous data should not flag anomalies
def test_flag_anomalies_no_previous_data():
    today_df = pd.DataFrame({
        "asset_symbol": ["bitcoin"],
        "asset_type": ["crypto"],
        "price": [110000]
    })

    yesterday_df = pd.DataFrame(columns=["asset_symbol", "price"])

    result = flag_anomalies(today_df, yesterday_df)

    assert result.iloc[0]["is_anomaly"] == False
