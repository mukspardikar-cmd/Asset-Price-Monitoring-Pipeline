
import requests
import logging


def fetch_fx_rates():
    """Fetch the latest FX rates (base USD) from Frankfurter API."""

    url = "https://api.frankfurter.dev/v1/latest?base=USD&symbols=INR,EUR,GBP,JPY,AUD"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()

        logging.info("FX API request successful")

        return data

    except requests.exceptions.RequestException:
        logging.exception("FX API request failed")
        return None

    except ValueError:
        logging.exception("Invalid JSON received from FX API")
        return None


if __name__ == "__main__":
    data = fetch_fx_rates()

    if data is not None:
        for currency, rate in data["rates"].items():
            print(currency, rate)
    else:
        print("No data received")


