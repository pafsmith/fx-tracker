import asyncio
import logging

from fx_tracker.clients import fetch_latest_rates
from fx_tracker.config import get_settings
from fx_tracker.db import get_engine, get_session_maker
from fx_tracker.services import persist_snapshot

POLL_INTERVAL_SECONDS = 60
POLL_TARGETS = (("GBP", ("EUR", "USD", "CAD")),)


async def poll_once(
    api_key: str, base_currency: str, quote_currencies: tuple[str, ...]
) -> None:
    try:
        snapshot = await fetch_latest_rates(api_key, base_currency, quote_currencies)
        poll = await persist_snapshot(get_session_maker(), snapshot)
        logging.info(
            "Stored poll %s for %s -> %s",
            poll.id,
            snapshot.base_currency,
            ", ".join(sorted(snapshot.rates)),
        )
    except Exception:
        logging.exception(
            "Poll failed for %s -> %s",
            base_currency,
            ", ".join(sorted(quote_currencies)),
        )


async def main():
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )
    settings = get_settings()
    if not settings.fx_api_key:
        raise ValueError("FX_API_KEY is required.")

    try:
        while True:
            await asyncio.gather(
                *(
                    poll_once(settings.fx_api_key, base_currency, quote_currencies)
                    for base_currency, quote_currencies in POLL_TARGETS
                )
            )
            await asyncio.sleep(POLL_INTERVAL_SECONDS)
    finally:
        await get_engine().dispose()


if __name__ == "__main__":
    asyncio.run(main())
