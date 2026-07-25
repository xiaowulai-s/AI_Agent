"""Provider 注册表：按名注册与查找。"""

from __future__ import annotations

import logging

from ias.core.exceptions import ProviderError
from ias.providers.base import LLMProvider

logger = logging.getLogger(__name__)

# 全局单例
_global_registry: ProviderRegistry | None = None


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


def get_registry() -> ProviderRegistry:
    """获取全局 Provider 注册表单例。

    Returns:
        ProviderRegistry 实例
    """
    global _global_registry
    if _global_registry is None:
        _global_registry = ProviderRegistry()
    return _global_registry


def configure_registry(registry: ProviderRegistry | None = None) -> None:
    """配置全局 Provider 注册表。

    Args:
        registry: ProviderRegistry 实例，None 表示创建新的
    """
    global _global_registry
    if registry is None:
        _global_registry = ProviderRegistry()
    else:
        _global_registry = registry
