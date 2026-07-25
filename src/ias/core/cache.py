"""LLM 响应缓存 —— 缓存 LLM 响应以避免重复请求。

核心能力：
1. 内存缓存（LRU 策略）
2. 基于 Prompt Hash 的缓存键
3. TTL（生存时间）支持
4. 缓存统计和监控
"""

from __future__ import annotations

import hashlib
import json
import logging
import time
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class CacheEntry:
    """缓存条目。"""

    key: str
    value: Any
    created_at: float
    ttl: float | None = None  # 秒，None 表示永不过期
    hit_count: int = 0

    def is_expired(self) -> bool:
        """检查是否过期。

        Returns:
            是否已过期
        """
        if self.ttl is None:
            return False
        return time.time() - self.created_at > self.ttl

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "key": self.key,
            "created_at": self.created_at,
            "ttl": self.ttl,
            "hit_count": self.hit_count,
            "is_expired": self.is_expired(),
        }


class LLMCache:
    """LLM 响应缓存。

    基于 prompt hash 的简单缓存，避免重复请求 LLM。

    使用方式：
        cache = LLMCache(max_size=1000, ttl=3600)
        cache.set(prompt, response)
        cached = cache.get(prompt)
    """

    def __init__(
        self,
        max_size: int = 1000,
        ttl: float | None = 3600,  # 1 小时
        enabled: bool = True,
    ):
        """初始化缓存。

        Args:
            max_size: 最大缓存条目数
            ttl: 默认 TTL（秒），None 表示永不过期
            enabled: 是否启用缓存
        """
        self.max_size = max_size
        self.default_ttl = ttl
        self.enabled = enabled
        self._cache: dict[str, CacheEntry] = {}
        self._hits = 0
        self._misses = 0
        logger.info(f"LLMCache 初始化 (max_size={max_size}, ttl={ttl}, enabled={enabled})")

    def _generate_key(self, prompt: str, **kwargs: Any) -> str:
        """生成缓存键。

        Args:
            prompt: Prompt 文本
            **kwargs: 其他参数（如 temperature, max_tokens）

        Returns:
            缓存键（SHA256 hash）
        """
        # 组合 prompt 和参数
        cache_input = {
            "prompt": prompt,
            "params": kwargs,
        }
        input_str = json.dumps(cache_input, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(input_str.encode("utf-8")).hexdigest()

    def get(self, prompt: str, **kwargs: Any) -> Any | None:
        """获取缓存的响应。

        Args:
            prompt: Prompt 文本
            **kwargs: 其他参数

        Returns:
            缓存的响应，如果没有或已过期则返回 None
        """
        if not self.enabled:
            return None

        key = self._generate_key(prompt, **kwargs)
        entry = self._cache.get(key)

        if entry is None:
            self._misses += 1
            logger.debug(f"缓存未命中: {key[:16]}...")
            return None

        # 检查是否过期
        if entry.is_expired():
            self._misses += 1
            logger.debug(f"缓存已过期: {key[:16]}...")
            del self._cache[key]
            return None

        # 缓存命中
        entry.hit_count += 1
        self._hits += 1
        logger.debug(f"缓存命中: {key[:16]}... (命中 {entry.hit_count} 次)")
        return entry.value

    def set(self, prompt: str, value: Any, ttl: float | None = None, **kwargs: Any) -> None:
        """设置缓存。

        Args:
            prompt: Prompt 文本
            value: 要缓存的响应
            ttl: TTL（秒），None 使用默认值
            **kwargs: 其他参数
        """
        if not self.enabled:
            return

        key = self._generate_key(prompt, **kwargs)

        # 检查缓存大小并清理
        if len(self._cache) >= self.max_size and key not in self._cache:
            self._evict_oldest()

        entry = CacheEntry(
            key=key,
            value=value,
            created_at=time.time(),
            ttl=ttl if ttl is not None else self.default_ttl,
        )

        self._cache[key] = entry
        logger.debug(f"缓存已设置: {key[:16]}...")

    def _evict_oldest(self) -> None:
        """清理最旧的缓存条目。"""
        if not self._cache:
            return

        # 找到最旧的条目
        oldest_key = min(self._cache.keys(), key=lambda k: self._cache[k].created_at)
        del self._cache[oldest_key]
        logger.debug(f"清理最旧缓存: {oldest_key[:16]}...")

    def clear(self) -> None:
        """清空缓存。"""
        self._cache.clear()
        self._hits = 0
        self._misses = 0
        logger.info("缓存已清空")

    def get_stats(self) -> dict[str, Any]:
        """获取缓存统计。

        Returns:
            统计信息
        """
        total_requests = self._hits + self._misses
        hit_rate = self._hits / total_requests if total_requests > 0 else 0.0

        return {
            "enabled": self.enabled,
            "size": len(self._cache),
            "max_size": self.max_size,
            "hits": self._hits,
            "misses": self._misses,
            "total_requests": total_requests,
            "hit_rate": hit_rate,
            "usage_percent": (len(self._cache) / self.max_size * 100) if self.max_size > 0 else 0,
        }

    def get_info(self) -> dict[str, Any]:
        """获取缓存详细信息。

        Returns:
            详细信息（包括缓存的条目）
        """
        stats = self.get_stats()
        stats["entries"] = [entry.to_dict() for entry in self._cache.values()]
        return stats

    def remove(self, prompt: str, **kwargs: Any) -> bool:
        """移除指定的缓存条目。

        Args:
            prompt: Prompt 文本
            **kwargs: 其他参数

        Returns:
            是否成功移除
        """
        key = self._generate_key(prompt, **kwargs)
        if key in self._cache:
            del self._cache[key]
            logger.debug(f"缓存已移除: {key[:16]}...")
            return True
        return False

    def cleanup_expired(self) -> int:
        """清理过期的缓存条目。

        Returns:
            清理的条目数
        """
        expired_keys = [
            key for key, entry in self._cache.items() if entry.is_expired()
        ]

        for key in expired_keys:
            del self._cache[key]

        if expired_keys:
            logger.info(f"清理了 {len(expired_keys)} 个过期缓存条目")

        return len(expired_keys)


# 全局缓存实例
_global_cache: LLMCache | None = None


def get_cache() -> LLMCache:
    """获取全局缓存实例（单例）。

    Returns:
        LLMCache 实例
    """
    global _global_cache
    if _global_cache is None:
        _global_cache = LLMCache()
    return _global_cache


def configure_cache(max_size: int = 1000, ttl: float | None = 3600, enabled: bool = True) -> None:
    """配置全局缓存。

    Args:
        max_size: 最大缓存条目数
        ttl: 默认 TTL（秒）
        enabled: 是否启用
    """
    global _global_cache
    _global_cache = LLMCache(max_size=max_size, ttl=ttl, enabled=enabled)
    logger.info(f"全局缓存已配置: max_size={max_size}, ttl={ttl}, enabled={enabled}")
