from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC, date, datetime, time
from decimal import Decimal
from typing import Any, Iterable

import requests

PROVIDER_NAME = "forexrateapi"
LATEST_RATES_URL = "https://api-eu.forexrateapi.com/v1/latest"


@dataclass(frozen=True, slots=True)
class FXQuoteSnapshot:
    provider: str
    base_currency: str
    rates: dict[str, Decimal]
    source_timestamp: datetime | None


def _parse_datetime(value: Any) -> datetime | None:
    if value is None:
        return None

    if isinstance(value, int | float):
        return datetime.fromtimestamp(value, tz=UTC)

    if not isinstance(value, str):
        return None

    normalized = value.strip()
    if not normalized:
        return None

    if normalized.isdigit():
        return datetime.fromtimestamp(int(normalized), tz=UTC)

    try:
        parsed_datetime = datetime.fromisoformat(normalized.replace("Z", "+00:00"))
        if parsed_datetime.tzinfo is None:
            return parsed_datetime.replace(tzinfo=UTC)
        return parsed_datetime
    except ValueError:
        pass

    try:
        parsed_date = date.fromisoformat(normalized)
    except ValueError:
        return None

    return datetime.combine(parsed_date, time.min, tzinfo=UTC)


def _extract_source_timestamp(payload: dict[str, Any]) -> datetime | None:
    for key in ("timestamp", "time_last_update_unix"):
        parsed = _parse_datetime(payload.get(key))
        if parsed is not None:
            return parsed

    for key in ("datetime", "time_last_update_utc", "date"):
        parsed = _parse_datetime(payload.get(key))
        if parsed is not None:
            return parsed

    return None


def _extract_rates(payload: dict[str, Any]) -> dict[str, Decimal]:
    raw_rates = payload.get("rates")
    if not isinstance(raw_rates, dict) or not raw_rates:
        raise ValueError("FX API response did not contain any rates.")

    normalized_rates: dict[str, Decimal] = {}
    for currency, value in raw_rates.items():
        if not isinstance(currency, str):
            continue
        normalized_rates[currency.upper()] = Decimal(str(value))

    if not normalized_rates:
        raise ValueError("FX API response contained no usable rates.")

    return normalized_rates


async def fetch_latest_rates(
    api_key: str,
    base_currency: str,
    quote_currencies: Iterable[str],
) -> FXQuoteSnapshot:
    currencies = ",".join(currency.upper() for currency in quote_currencies)
    response = await asyncio.to_thread(
        requests.get,
        LATEST_RATES_URL,
        params={
            "api_key": api_key,
            "base": base_currency.upper(),
            "currencies": currencies,
        },
        timeout=30,
    )
    response.raise_for_status()

    payload = response.json()
    if not isinstance(payload, dict):
        raise ValueError("FX API response was not a JSON object.")

    base = payload.get("base")
    if not isinstance(base, str) or not base:
        raise ValueError("FX API response did not include a base currency.")

    return FXQuoteSnapshot(
        provider=PROVIDER_NAME,
        base_currency=base.upper(),
        rates=_extract_rates(payload),
        source_timestamp=_extract_source_timestamp(payload),
    )
