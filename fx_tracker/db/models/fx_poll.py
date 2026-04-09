from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from fx_tracker.db.base import Base


class FXPoll(Base):
    __tablename__ = "fx_polls"
    __table_args__ = (
        CheckConstraint(
            "char_length(base_currency) = 3",
            name="base_currency_len",
        ),
        Index("ix_fx_polls_base_currency_polled_at", "base_currency", "polled_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    provider: Mapped[str] = mapped_column(String(50), nullable=False)
    base_currency: Mapped[str] = mapped_column(String(3), nullable=False)
    source_timestamp: Mapped[datetime | None] = mapped_column(nullable=True)
    polled_at: Mapped[datetime] = mapped_column(server_default=func.now(), nullable=False)

    rates: Mapped[list[FXRate]] = relationship(
        back_populates="poll",
        cascade="all, delete-orphan",
    )


class FXRate(Base):
    __tablename__ = "fx_rates"
    __table_args__ = (
        CheckConstraint(
            "char_length(quote_currency) = 3",
            name="quote_currency_len",
        ),
        CheckConstraint("rate > 0", name="rate_positive"),
        UniqueConstraint("poll_id", "quote_currency", name="uq_fx_rates_poll_id_quote_currency"),
        Index("ix_fx_rates_quote_currency", "quote_currency"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    poll_id: Mapped[int] = mapped_column(
        ForeignKey("fx_polls.id", ondelete="CASCADE"),
        nullable=False,
    )
    quote_currency: Mapped[str] = mapped_column(String(3), nullable=False)
    rate: Mapped[Decimal] = mapped_column(Numeric(18, 8), nullable=False)

    poll: Mapped[FXPoll] = relationship(back_populates="rates")
