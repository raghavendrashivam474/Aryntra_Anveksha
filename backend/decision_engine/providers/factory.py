"""
backend/decision_engine/providers/factory.py

Provider factory.

Reads application settings and returns the correct provider instance.
No code changes required when switching providers — only configuration.
"""

from __future__ import annotations

import importlib
import logging
from typing import Optional

from backend.decision_engine.providers.base import (
    AIProviderError,
    BaseAIProvider,
    ProviderConfig,
)

logger = logging.getLogger(__name__)

_PROVIDER_REGISTRY: dict[str, str] = {
    "ollama": "backend.decision_engine.providers.ollama.OllamaProvider",
    "openai": "backend.decision_engine.providers.openai.OpenAIProvider",
    "mock":   "backend.decision_engine.providers.mock.MockAIProvider",
}


def create_provider(provider_name: Optional[str] = None) -> BaseAIProvider:
    """
    Instantiate and return the configured AI provider.

    Resolution order:
        1. provider_name argument
        2. AI_PROVIDER setting
        3. Default: mock (safe default — never requires external service)

    Raises:
        AIProviderError: If the provider name is unknown or instantiation fails.
    """
    name = _resolve_name(provider_name)
    config = _build_config(name)

    logger.info("Creating AI provider: %s (model=%s)", name, config.model)
    return _instantiate(name, config)


def _resolve_name(override: Optional[str]) -> str:
    """Resolve the provider name from argument or settings."""
    if override:
        return override.lower()

    try:
        from backend.core.config import settings
        name = getattr(settings, "AI_PROVIDER", "mock")
        return str(name).lower()
    except Exception as exc:
        logger.warning(
            "Could not read AI_PROVIDER from settings (%s); defaulting to mock.",
            exc,
        )
        return "mock"


def _build_config(name: str) -> ProviderConfig:
    """Build a ProviderConfig from application settings."""
    extra: dict = {}
    model = "mock-model"

    try:
        from backend.core.config import settings

        if name == "ollama":
            model = getattr(settings, "OLLAMA_MODEL", "llama3.2")
            extra["url"] = getattr(
                settings, "OLLAMA_URL", "http://localhost:11434"
            )
        elif name == "openai":
            model = getattr(settings, "OPENAI_MODEL", "gpt-4o-mini")
            api_key = getattr(settings, "OPENAI_API_KEY", None)
            if api_key:
                extra["api_key"] = api_key
        else:
            model = getattr(settings, "AI_MODEL", "mock-model")

        temperature = float(getattr(settings, "AI_TEMPERATURE", 0.3))
        max_tokens  = int(getattr(settings, "AI_MAX_TOKENS", 1024))
        timeout     = int(getattr(settings, "AI_TIMEOUT", 60))

    except Exception as exc:
        logger.warning(
            "Could not read AI settings (%s); using defaults.", exc
        )
        temperature = 0.3
        max_tokens  = 1024
        timeout     = 60

    return ProviderConfig(
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        timeout=timeout,
        extra=extra,
    )


def _instantiate(name: str, config: ProviderConfig) -> BaseAIProvider:
    """Import and instantiate the provider class by dotted path."""
    if name not in _PROVIDER_REGISTRY:
        raise AIProviderError(
            f"Unknown AI provider: {name!r}. "
            f"Available: {sorted(_PROVIDER_REGISTRY)}"
        )

    dotted = _PROVIDER_REGISTRY[name]
    module_path, class_name = dotted.rsplit(".", 1)

    try:
        module = importlib.import_module(module_path)
        cls = getattr(module, class_name)
        return cls(config)
    except ImportError as exc:
        raise AIProviderError(
            f"Cannot import provider {name!r} from {module_path!r}: {exc}"
        ) from exc
    except Exception as exc:
        raise AIProviderError(
            f"Cannot instantiate provider {name!r}: {exc}"
        ) from exc
