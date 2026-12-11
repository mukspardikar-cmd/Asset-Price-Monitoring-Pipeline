
import requests
import logging


def fetch_crypto_prices():
    """Fetch bitcoin, ethereum and solana prices in USD from CoinGecko."""

    url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum,solana&vs_currencies=usd"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict):
            raise ValueError("Invalid crypto API response format")

        logging.info("Crypto API request successful")

        return data

    except requests.exceptions.RequestException:
        logging.exception("Crypto API request failed")
        return None

    except ValueError:
        logging.exception("Invalid JSON or response received from Crypto API")
        return None


if __name__ == "__main__":
    data = fetch_crypto_prices()

    if data is not None:
        for coin, info in data.items():
            print(coin, info["usd"])
    else:
        print("No data received")
