"""
backend/decision_engine/providers/openai.py

OpenAI provider implementation.

Uses the official openai Python SDK.
The openai package is optional — the application functions without
it when Ollama or Mock is the active provider.
"""

from __future__ import annotations

import logging

from backend.decision_engine.providers.base import (
    AIProviderError,
    AIProviderResponseError,
    AIProviderTimeoutError,
    AIProviderUnavailableError,
    BaseAIProvider,
    ProviderConfig,
    ProviderResponse,
)

logger = logging.getLogger(__name__)


class OpenAIProvider(BaseAIProvider):
    """
    AI provider backed by OpenAI Chat Completions API.

    Configuration keys (passed via ProviderConfig.extra):
        api_key  — OpenAI API key (overrides environment variable)
        base_url — Custom base URL for compatible endpoints
    """

    def __init__(self, config: ProviderConfig) -> None:
        super().__init__(config)
        self._client = self._build_client(config)

    @property
    def provider_name(self) -> str:
        return "openai"

    def _execute_prompt(self, prompt: str) -> ProviderResponse:
        try:
            import openai
        except ImportError as exc:
            raise AIProviderError(
                "openai package is not installed. Run: pip install openai"
            ) from exc

        try:
            completion = self._client.chat.completions.create(
                model=self.config.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a clinical decision support assistant. "
                            "Respond only in valid JSON as instructed."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
            )
        except Exception as exc:
            self._translate_openai_error(exc)

        choice = completion.choices[0] if completion.choices else None
        if choice is None:
            raise AIProviderResponseError("OpenAI returned no choices")

        raw_text = choice.message.content or ""
        if not raw_text.strip():
            raise AIProviderResponseError("OpenAI returned empty content")

        usage = completion.usage
        return ProviderResponse(
            raw_text=raw_text,
            model=completion.model,
            provider=self.provider_name,
            prompt_tokens=usage.prompt_tokens if usage else None,
            completion_tokens=usage.completion_tokens if usage else None,
        )

    @staticmethod
    def _build_client(config: ProviderConfig):
        try:
            import openai
        except ImportError as exc:
            raise AIProviderError(
                "openai package is not installed. Run: pip install openai"
            ) from exc

        kwargs: dict = {}
        api_key = config.extra.get("api_key")
        if api_key:
            kwargs["api_key"] = api_key
        base_url = config.extra.get("base_url")
        if base_url:
            kwargs["base_url"] = base_url

        return openai.OpenAI(**kwargs)

    @staticmethod
    def _translate_openai_error(exc: Exception) -> None:
        try:
            import openai
            if isinstance(exc, openai.APIConnectionError):
                raise AIProviderUnavailableError(str(exc)) from exc
            if isinstance(exc, openai.APITimeoutError):
                raise AIProviderTimeoutError(str(exc)) from exc
            if isinstance(exc, openai.APIStatusError):
                raise AIProviderResponseError(
                    f"OpenAI API error {exc.status_code}: {exc.message}"
                ) from exc
        except ImportError:
            pass
        raise AIProviderError(str(exc)) from exc
