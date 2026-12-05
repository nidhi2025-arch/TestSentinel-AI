from app.core.config import Settings


def test_safe_defaults():
    settings = Settings(_env_file=None)
    assert settings.app_env == "local"
    assert settings.llm_provider == "mock"
    assert settings.enable_test_execution is False
    assert settings.enable_external_tracing is False


def test_environment_validation():
    settings = Settings(_env_file=None, API_PORT="8123", LLM_PROVIDER="ollama")
    assert settings.api_port == 8123
    assert settings.llm_provider == "ollama"


def test_invalid_port_rejected():
    import pytest
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        Settings(_env_file=None, API_PORT=70000)


def test_production_requires_non_default_secrets():
    import pytest
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        Settings(_env_file=None, APP_ENV="production")
