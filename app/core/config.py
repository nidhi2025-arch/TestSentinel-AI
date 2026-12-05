"""Validated application settings."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "TestSentinel AI"
    app_version: str = "0.1.0"
    app_env: Literal["local", "test", "staging", "production"] = "local"
    debug: bool = False
    api_host: str = "127.0.0.1"
    api_port: int = Field(default=8000, ge=1, le=65535)
    database_url: str = "sqlite:///./data/testsentinel.db"
    log_level: str = "INFO"
    llm_provider: Literal["mock", "openai", "anthropic", "ollama"] = "mock"
    openai_api_key: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None
    ollama_base_url: str = "http://localhost:11434"
    llm_model: str = "deterministic-mock"
    max_input_tokens: int = Field(default=8000, ge=1)
    max_output_tokens: int = Field(default=2000, ge=1)
    enable_test_execution: bool = False
    enable_external_tracing: bool = False
    api_base_url: str = "http://127.0.0.1:8000"
    seeded_defects_enabled: bool = False
    approval_secret: SecretStr = SecretStr("local-demo-change-me")
    mcp_shared_secret: SecretStr = SecretStr("local-mcp-change-me")

    @model_validator(mode="after")
    def validate_production_secrets(self):
        if self.app_env == "production":
            if self.approval_secret.get_secret_value() == "local-demo-change-me":
                raise ValueError("APPROVAL_SECRET must be changed in production")
            if self.mcp_shared_secret.get_secret_value() == "local-mcp-change-me":
                raise ValueError("MCP_SHARED_SECRET must be changed in production")
            if self.debug:
                raise ValueError("DEBUG must be false in production")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
