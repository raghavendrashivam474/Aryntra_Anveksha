"""
backend/decision_engine/providers/base.py

Abstract base class for all AI providers (BT-104).

Parallel to the existing AIProviderBase in ai_provider.py.
That class serves the Decision Engine rule system.
This class serves the AI screening augmentation layer.

All providers expose identical interfaces.
Provider-specific logic is isolated behind this abstraction.
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class ProviderConfig:
    """
    Configuration for an AI provider instance.

    Populated from application settings via the factory.
    No provider-specific code appears outside its own module.
    """

    model: str
    temperature: float = 0.3
    max_tokens: int = 1024
    timeout: int = 60
    extra: dict = field(default_factory=dict)


@dataclass
class ProviderResponse:
    """
    Normalised response returned by every provider.

    Regardless of which LLM is called, the rest of the application
    receives this uniform structure.
    """

    raw_text: str
    model: str
    provider: str
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    success: bool = True
    error_message: Optional[str] = None

    @property
    def total_tokens(self) -> Optional[int]:
        if self.prompt_tokens is not None and self.completion_tokens is not None:
            return self.prompt_tokens + self.completion_tokens
        return None


class AIProviderError(Exception):
    """Raised when a provider cannot complete a request."""


class AIProviderUnavailableError(AIProviderError):
    """Raised when the provider endpoint cannot be reached."""


class AIProviderTimeoutError(AIProviderError):
    """Raised when the provider does not respond within the timeout."""


class AIProviderResponseError(AIProviderError):
    """Raised when the provider returns an unusable response."""


class BaseAIProvider(ABC):
    """
    Abstract base for all AI screening providers.

    Subclasses implement _execute_prompt.
    The public interface complete() adds logging and
    error normalisation on top of the concrete implementation.
    """

    def __init__(self, config: ProviderConfig) -> None:
        self.config = config
        self._logger = logging.getLogger(
            f"{__name__}.{self.__class__.__name__}"
        )

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def complete(self, prompt: str) -> ProviderResponse:
        """
        Execute a prompt and return a normalised response.

        Never raises — returns ProviderResponse with success=False
        and error_message set if anything goes wrong.
        """
        self._logger.debug(
            "Sending prompt to %s (model=%s)",
            self.provider_name,
            self.config.model,
        )

        try:
            response = self._execute_prompt(prompt)
            self._logger.debug(
                "Received response from %s (%d chars)",
                self.provider_name,
                len(response.raw_text),
            )
            return response

        except AIProviderError:
            raise

        except Exception as exc:
            self._logger.error(
                "Unexpected error from %s: %s",
                self.provider_name,
                exc,
                exc_info=True,
            )
            raise AIProviderError(str(exc)) from exc

    def health_check(self) -> bool:
        """
        Return True if the provider is reachable.

        Default implementation attempts a minimal prompt.
        Providers may override with a cheaper check.
        """
        try:
            response = self.complete("ping")
            return response.success
        except AIProviderError:
            return False

    # ------------------------------------------------------------------
    # Abstract interface
    # ------------------------------------------------------------------

    @abstractmethod
    def _execute_prompt(self, prompt: str) -> ProviderResponse:
        """
        Provider-specific prompt execution.

        Must return a ProviderResponse.
        May raise AIProviderError subclasses.
        """

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Human-readable provider identifier."""

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"model={self.config.model!r}, "
            f"temperature={self.config.temperature})"
        )
