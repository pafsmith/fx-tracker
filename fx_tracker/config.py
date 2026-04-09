from dataclasses import dataclass
from functools import lru_cache
import os
from urllib.parse import SplitResult, parse_qsl, urlencode, urlsplit, urlunsplit

from dotenv import load_dotenv

load_dotenv()

_SUPPORTED_POSTGRES_SCHEMES = {
    "postgres",
    "postgresql",
    "postgresql+asyncpg",
    "postgresql+psycopg",
    "postgresql+psycopg2",
}

_ASYNC_URL_REMOVED_QUERY_PARAMS = {"channel_binding", "sslmode"}

def _normalize_database_url(database_url: str) -> str:
    normalized = database_url.strip()
    if not normalized:
        raise ValueError("DATABASE_URL must not be empty.")

    if " " in normalized:
        raise ValueError("DATABASE_URL must not contain spaces.")

    parsed = urlsplit(normalized)
    if parsed.scheme not in _SUPPORTED_POSTGRES_SCHEMES:
        raise ValueError("DATABASE_URL must use a PostgreSQL URL.")

    if parsed.scheme == "postgres":
        parsed = parsed._replace(scheme="postgresql")

    return urlunsplit(parsed)


def _replace_scheme(database_url: str, scheme: str) -> str:
    parsed = urlsplit(database_url)
    rewritten = SplitResult(
        scheme=scheme,
        netloc=parsed.netloc,
        path=parsed.path,
        query=parsed.query,
        fragment=parsed.fragment,
    )
    return urlunsplit(rewritten)


def _get_query_params(database_url: str) -> list[tuple[str, str]]:
    return parse_qsl(urlsplit(database_url).query, keep_blank_values=True)


def _without_query_params(database_url: str, excluded_keys: set[str]) -> str:
    parsed = urlsplit(database_url)
    filtered_query = urlencode(
        [(key, value) for key, value in parse_qsl(parsed.query, keep_blank_values=True) if key not in excluded_keys]
    )
    return urlunsplit(parsed._replace(query=filtered_query))


@dataclass(frozen=True, slots=True)
class Settings:
    database_url: str
    fx_api_key: str | None = None

    @property
    def async_database_url(self) -> str:
        return _replace_scheme(
            _without_query_params(self.database_url, _ASYNC_URL_REMOVED_QUERY_PARAMS),
            "postgresql+asyncpg",
        )

    @property
    def async_connect_args(self) -> dict[str, str]:
        connect_args: dict[str, str] = {}
        for key, value in _get_query_params(self.database_url):
            if key == "sslmode":
                connect_args["ssl"] = value
        return connect_args

    @property
    def alembic_database_url(self) -> str:
        return _replace_scheme(self.database_url, "postgresql")


@lru_cache
def get_settings() -> Settings:
    database_url = os.getenv("DATABASE_URL")
    if database_url is None:
        raise ValueError("DATABASE_URL is required.")

    return Settings(
        database_url=_normalize_database_url(database_url),
        fx_api_key=os.getenv("FX_API_KEY"),
    )
