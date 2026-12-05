import pytest


@pytest.fixture
def isolated_database(monkeypatch, tmp_path):
    """Override database settings only in tests that explicitly request isolation."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    from app.core.config import get_settings

    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
