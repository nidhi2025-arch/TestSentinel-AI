"""SQLite-ready SQLAlchemy engine and session utilities."""

from collections.abc import Generator
from pathlib import Path

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    """Base for future persistence entities."""


def _engine_options(url: str) -> dict:
    if url.startswith("sqlite"):
        if url.startswith("sqlite:///") and ":memory:" not in url:
            path = url.removeprefix("sqlite:///")
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        return {"connect_args": {"check_same_thread": False}}
    return {}


def make_engine(url: str | None = None):
    database_url = url or get_settings().database_url
    return create_engine(database_url, **_engine_options(database_url), pool_pre_ping=True)


engine = make_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def initialize_database() -> None:
    from app.database import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    # Keep the demo database forward-compatible without requiring Alembic.
    inspector = inspect(engine)
    migrations = {
        "approvals": {"nonce": "VARCHAR(64)", "used_at": "DATETIME"},
    }
    with engine.begin() as connection:
        for table, columns in migrations.items():
            existing = (
                {column["name"] for column in inspector.get_columns(table)}
                if inspector.has_table(table)
                else set()
            )
            for column, definition in columns.items():
                if column not in existing:
                    connection.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {definition}"))


def check_database() -> bool:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return True


def get_db() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def shutdown_database() -> None:
    engine.dispose()
