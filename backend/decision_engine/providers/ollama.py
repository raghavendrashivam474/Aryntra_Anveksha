"""
backend/decision_engine/providers/ollama.py

Ollama provider implementation.

Communicates with a locally-running Ollama server via its REST API.
Default endpoint: http://localhost:11434
"""

from __future__ import annotations

import json
import logging

import requests

from backend.decision_engine.providers.base import (
    AIProviderResponseError,
    AIProviderTimeoutError,
    AIProviderUnavailableError,
    BaseAIProvider,
    ProviderConfig,
    ProviderResponse,
)

logger = logging.getLogger(__name__)

_DEFAULT_URL = "http://localhost:11434"
_GENERATE_PATH = "/api/generate"


class OllamaProvider(BaseAIProvider):
    """
    AI provider backed by a local Ollama instance.

    Configuration keys (passed via ProviderConfig.extra):
        url  — Ollama server base URL (default: http://localhost:11434)
    """

    def __init__(self, config: ProviderConfig) -> None:
        super().__init__(config)
        self._base_url: str = config.extra.get("url", _DEFAULT_URL).rstrip("/")
        self._session = requests.Session()

    @property
    def provider_name(self) -> str:
        return "ollama"

    def _execute_prompt(self, prompt: str) -> ProviderResponse:
        url = f"{self._base_url}{_GENERATE_PATH}"
        payload = {
            "model": self.config.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": self.config.temperature,
                "num_predict": self.config.max_tokens,
            },
        }

        try:
            http_response = self._session.post(
                url,
                json=payload,
                timeout=self.config.timeout,
            )
        except requests.exceptions.ConnectionError as exc:
            raise AIProviderUnavailableError(
                f"Cannot reach Ollama at {self._base_url}: {exc}"
            ) from exc
        except requests.exceptions.Timeout as exc:
            raise AIProviderTimeoutError(
                f"Ollama timed out after {self.config.timeout}s"
            ) from exc

        if not http_response.ok:
            raise AIProviderResponseError(
                f"Ollama returned HTTP {http_response.status_code}: "
                f"{http_response.text[:200]}"
            )

        try:
            data = http_response.json()
        except json.JSONDecodeError as exc:
            raise AIProviderResponseError(
                f"Ollama response is not valid JSON: {exc}"
            ) from exc

        raw_text = data.get("response", "")
        if not raw_text:
            raise AIProviderResponseError(
                "Ollama returned an empty response body"
            )

        return ProviderResponse(
            raw_text=raw_text,
            model=data.get("model", self.config.model),
            provider=self.provider_name,
            prompt_tokens=data.get("prompt_eval_count"),
            completion_tokens=data.get("eval_count"),
        )

    def health_check(self) -> bool:
        try:
            response = self._session.get(
                f"{self._base_url}/api/tags",
                timeout=5,
            )
            return response.ok
        except requests.exceptions.RequestException:
            return False
