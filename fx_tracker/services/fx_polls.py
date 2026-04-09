from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from fx_tracker.clients.forex_rate_api import FXQuoteSnapshot
from fx_tracker.db.models import FXPoll, FXRate


async def _store_snapshot(session: AsyncSession, snapshot: FXQuoteSnapshot) -> FXPoll:
    poll = FXPoll(
        provider=snapshot.provider,
        base_currency=snapshot.base_currency,
        source_timestamp=snapshot.source_timestamp,
        rates=[
            FXRate(
                quote_currency=quote_currency,
                rate=rate,
            )
            for quote_currency, rate in sorted(snapshot.rates.items())
        ],
    )
    session.add(poll)
    await session.commit()
    await session.refresh(poll)
    return poll


async def persist_snapshot(
    session_maker: async_sessionmaker[AsyncSession],
    snapshot: FXQuoteSnapshot,
) -> FXPoll:
    async with session_maker() as session:
        return await _store_snapshot(session, snapshot)
