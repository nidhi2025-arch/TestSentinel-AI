"""Optional provider adapters imported only when selected."""

from app.core.config import get_settings
from app.providers.base import Completion


class ProviderConfigurationError(RuntimeError):
    pass


class OpenAIProvider:
    def __init__(self):
        settings = get_settings()
        if not settings.openai_api_key:
            raise ProviderConfigurationError("OPENAI_API_KEY is required for the OpenAI provider")
        from openai import OpenAI

        self.client = OpenAI(api_key=settings.openai_api_key.get_secret_value())
        self.model = settings.llm_model

    def complete(self, prompt: str, *, max_tokens: int) -> Completion:
        response = self.client.responses.create(model=self.model, input=prompt, max_output_tokens=max_tokens)
        return Completion(response.output_text, "openai", self.model, None, None)


class AnthropicProvider:
    def __init__(self):
        settings = get_settings()
        if not settings.anthropic_api_key:
            raise ProviderConfigurationError("ANTHROPIC_API_KEY is required for the Anthropic provider")
        from anthropic import Anthropic

        self.client = Anthropic(api_key=settings.anthropic_api_key.get_secret_value())
        self.model = settings.llm_model

    def complete(self, prompt: str, *, max_tokens: int) -> Completion:
        response = self.client.messages.create(
            model=self.model, max_tokens=max_tokens, messages=[{"role": "user", "content": prompt}]
        )
        text = "".join(block.text for block in response.content if getattr(block, "type", None) == "text")
        usage = response.usage
        return Completion(text, "anthropic", self.model, usage.input_tokens, usage.output_tokens)


class OllamaProvider:
    def __init__(self):
        from app.core.config import get_settings

        self.settings = get_settings()
        self.model = self.settings.llm_model

    def complete(self, prompt: str, *, max_tokens: int) -> Completion:
        import httpx

        response = httpx.post(
            f"{self.settings.ollama_base_url.rstrip('/')}/api/generate",
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {"num_predict": max_tokens},
            },
            timeout=90,
        )
        response.raise_for_status()
        payload = response.json()
        return Completion(
            payload["response"],
            "ollama",
            self.model,
            payload.get("prompt_eval_count"),
            payload.get("eval_count"),
        )


def get_provider():
    provider = get_settings().llm_provider
    if provider == "mock":
        from app.providers.mock import MockProvider

        return MockProvider()
    if provider == "openai":
        return OpenAIProvider()
    if provider == "anthropic":
        return AnthropicProvider()
    if provider == "ollama":
        return OllamaProvider()
    raise ProviderConfigurationError(f"Unsupported provider: {provider}")
