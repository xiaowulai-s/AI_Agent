"""Provider 注册表：按名注册与查找。"""

from __future__ import annotations

import logging

from ias.core.exceptions import ProviderError
from ias.providers.base import LLMProvider

logger = logging.getLogger(__name__)


class ProviderRegistry:
    def __init__(self) -> None:
        self._providers: dict[str, LLMProvider] = {}

    def register(self, provider: LLMProvider) -> None:
        logger.info("Registered provider: %s", provider.name)
        self._providers[provider.name] = provider

    def get(self, name: str) -> LLMProvider:
        if name not in self._providers:
            raise ProviderError(f"Provider not registered: {name}")
        return self._providers[name]

    def has(self, name: str) -> bool:
        return name in self._providers

    def list(self) -> list[str]:
        return list(self._providers.keys())
