import pandas as pd
from datetime import date


def flatten_fx(data):
    """Convert the nested FX API response into a list of flat rows."""
    rows = []
    # data["rates"] looks like {"INR": 84.5, "EUR": 0.95}
    for currency, rate in data["rates"].items():
        row = {
            "asset_symbol": currency,
            "asset_type": "fx",
            "price": rate,
            "as_of_date": data["date"],
        }
        rows.append(row)
    return rows


def flatten_crypto(data):
    """Convert the nested crypto API response into a list of flat rows."""
    rows = []
    # data looks like {"bitcoin": {"usd": 97000}, "ethereum": {"usd": 3600}}
    for coin, info in data.items():
        row = {
            "asset_symbol": coin,
            "asset_type": "crypto",
            "price": info["usd"],
            "as_of_date": str(date.today()),
        }
        rows.append(row)
    return rows


def validate(df):
    """Remove bad rows (negative or null prices) and warn about them."""
    negative = df[df["price"] < 0]
    if len(negative) > 0:
        print("WARNING: negative prices found, dropping them:")
        print(negative)

    nulls = df[df["price"].isnull()]
    if len(nulls) > 0:
        print("WARNING: null prices found, dropping them:")
        print(nulls)

    clean = df[df["price"].notnull() & (df["price"] >= 0)]
    return clean


def flag_anomalies(today_df, yesterday_df, threshold=5):
    """Mark rows whose price moved more than `threshold` percent vs the previous price.

    Anomalous rows are KEPT (is_anomaly=True), not dropped, because a big move
    might be a real market event.
    """
    # If there is no previous data at all (first run), nothing can be flagged
    if yesterday_df.empty:
        result = today_df.copy()
        result["is_anomaly"] = False
        return result

    merged = today_df.merge(
        yesterday_df[["asset_symbol", "price"]],
        on="asset_symbol",
        how="left",
        suffixes=("", "_yesterday"),
    )
    merged["pct_change"] = (merged["price"] - merged["price_yesterday"]) / merged["price_yesterday"] * 100
    merged["is_anomaly"] = merged["pct_change"].abs() > threshold
    return merged


# Runs only when you run: python transform.py
if __name__ == "__main__":
    sample = {"date": "2026-12-10", "rates": {"INR": 84.5, "EUR": 0.95}}
    sample_crypto = {"bitcoin": {"usd": 97000}, "ethereum": {"usd": 3600}}

    rows = flatten_fx(sample) + flatten_crypto(sample_crypto)
    df = validate(pd.DataFrame(rows))
    print(df)

    print("--- negative price ---")
    bad_rows = [
        {"asset_symbol": "INR", "asset_type": "fx", "price": 84.5, "as_of_date": "2026-12-10"},
        {"asset_symbol": "EUR", "asset_type": "fx", "price": -0.95, "as_of_date": "2026-12-10"},
    ]
    print(validate(pd.DataFrame(bad_rows)))

    print("--- null price ---")
    null_rows = [
        {"asset_symbol": "INR", "asset_type": "fx", "price": 84.5, "as_of_date": "2026-12-10"},
        {"asset_symbol": "GBP", "asset_type": "fx", "price": None, "as_of_date": "2026-12-10"},
    ]
    print(validate(pd.DataFrame(null_rows)))

    print("--- anomaly check ---")
    today_df = pd.DataFrame([
        {"asset_symbol": "bitcoin", "asset_type": "crypto", "price": 107000, "as_of_date": "2026-12-10"},
        {"asset_symbol": "ethereum", "asset_type": "crypto", "price": 3650, "as_of_date": "2026-12-10"},
    ])
    yesterday_df = pd.DataFrame([
        {"asset_symbol": "bitcoin", "price": 100000},
        {"asset_symbol": "ethereum", "price": 3600},
    ])
    print(flag_anomalies(today_df, yesterday_df))