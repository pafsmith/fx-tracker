"""create fx poll tables

Revision ID: 0001_create_fx_poll_tables
Revises:
Create Date: 2026-04-09 00:00:00.000000
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "0001_create_fx_poll_tables"
down_revision: str | None = None
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "fx_polls",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("provider", sa.String(length=50), nullable=False),
        sa.Column("base_currency", sa.String(length=3), nullable=False),
        sa.Column("source_timestamp", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "polled_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "char_length(base_currency) = 3",
            name=op.f("ck_fx_polls_base_currency_len"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_fx_polls")),
    )
    op.create_index(
        "ix_fx_polls_base_currency_polled_at",
        "fx_polls",
        ["base_currency", "polled_at"],
        unique=False,
    )

    op.create_table(
        "fx_rates",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("poll_id", sa.Integer(), nullable=False),
        sa.Column("quote_currency", sa.String(length=3), nullable=False),
        sa.Column("rate", sa.Numeric(precision=18, scale=8), nullable=False),
        sa.CheckConstraint(
            "char_length(quote_currency) = 3",
            name=op.f("ck_fx_rates_quote_currency_len"),
        ),
        sa.CheckConstraint("rate > 0", name=op.f("ck_fx_rates_rate_positive")),
        sa.ForeignKeyConstraint(
            ["poll_id"],
            ["fx_polls.id"],
            name=op.f("fk_fx_rates_poll_id_fx_polls"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_fx_rates")),
        sa.UniqueConstraint(
            "poll_id",
            "quote_currency",
            name="uq_fx_rates_poll_id_quote_currency",
        ),
    )
    op.create_index(
        "ix_fx_rates_quote_currency",
        "fx_rates",
        ["quote_currency"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_fx_rates_quote_currency", table_name="fx_rates")
    op.drop_table("fx_rates")
    op.drop_index("ix_fx_polls_base_currency_polled_at", table_name="fx_polls")
    op.drop_table("fx_polls")
