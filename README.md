# Forex Tracker

Forex rate polling project with a Postgres-backed persistence layer powered by SQLAlchemy and Alembic.

## Setup

1. Install dependencies:

```bash
uv sync
```

2. Create a local `.env` file from `.env.example` and set:

```bash
FX_API_KEY=your_api_key_here
DATABASE_URL=postgresql://user:password@host:5432/database_name?sslmode=require
```

`DATABASE_URL` is standard Postgres and is not tied to Neon, so the same setup works with any Postgres provider.

The application uses `asyncpg` at runtime and Alembic uses a sync Postgres driver for migrations behind the same `DATABASE_URL`.

## Database

Apply migrations:

```bash
uv run alembic upgrade head
```

Create a new migration after model changes:

```bash
uv run alembic revision --autogenerate -m "describe change"
```

## Schema

- `fx_polls` stores each polling event
- `fx_rates` stores the quotes returned for a poll

This keeps the polling history normalized and ready for future ingestion logic.
