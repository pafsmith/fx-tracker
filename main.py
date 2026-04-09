import requests
from dotenv import load_dotenv
import os

load_dotenv()


def get_fx_rates(api_key, base, currency):
    url = f"https://api-eu.forexrateapi.com/v1/latest?api_key={api_key}&base={base}&currencies={currency}"

    response = requests.get(url)

    data = response.json()
    print(data)


def main():
    ACCESS_TOKEN = os.environ["FX_API_KEY"]
    get_fx_rates(ACCESS_TOKEN, "USD", "EUR")


if __name__ == "__main__":
    main()
