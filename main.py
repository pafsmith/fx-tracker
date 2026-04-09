import requests
import asyncio
from dotenv import load_dotenv
import os

load_dotenv()


async def get_fx_rates(api_key, base, currency):
    url = f"https://api-eu.forexrateapi.com/v1/latest?api_key={api_key}&base={base}&currencies={currency}"
    response = await asyncio.to_thread(requests.get, url)
    data = response.json()
    print(data)


async def main():
    access_token = os.environ["FX_API_KEY"]
    while True:
        await asyncio.gather(
            get_fx_rates(access_token, "USD", "EUR"),
            get_fx_rates(access_token, "EUR", "USD"),
        )
        await asyncio.sleep(60)


if __name__ == "__main__":
    asyncio.run(main())
