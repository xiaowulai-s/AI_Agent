"""LLM 缓存测试。"""

from __future__ import annotations

import time

import pytest

from ias.core.cache import CacheEntry, LLMCache, configure_cache, get_cache


class TestCacheEntry:
    """测试 CacheEntry。"""

    def test_entry_creation(self):
        """测试缓存条目创建。"""
        entry = CacheEntry(
            key="test_key",
            value="test_value",
            created_at=time.time(),
            ttl=3600,
        )

        assert entry.key == "test_key"
        assert entry.value == "test_value"
        assert entry.ttl == 3600
        assert not entry.is_expired()

    def test_entry_expiration(self):
        """测试缓存条目过期。"""
        entry = CacheEntry(
            key="test_key",
            value="test_value",
            created_at=time.time() - 7200,  # 2小时前
            ttl=3600,  # 1小时TTL
        )

        assert entry.is_expired()

    def test_entry_no_expiration(self):
        """测试永不过期的缓存条目。"""
        entry = CacheEntry(
            key="test_key",
            value="test_value",
            created_at=time.time() - 10000,  # 很久以前
            ttl=None,  # 永不过期
        )

        assert not entry.is_expired()

    def test_entry_to_dict(self):
        """测试条目转字典。"""
        entry = CacheEntry(
            key="test_key",
            value="test_value",
            created_at=time.time(),
            ttl=3600,
            hit_count=5,
        )

        data = entry.to_dict()

        assert data["key"] == "test_key"
        assert data["hit_count"] == 5
        assert "is_expired" in data


class TestLLMCache:
    """测试 LLMCache。"""

    def test_cache_creation(self):
        """测试缓存创建。"""
        cache = LLMCache(max_size=100, ttl=3600, enabled=True)

        assert cache.max_size == 100
        assert cache.default_ttl == 3600
        assert cache.enabled is True
        assert len(cache._cache) == 0

    def test_cache_set_and_get(self):
        """测试缓存设置和获取。"""
        cache = LLMCache(max_size=100, ttl=3600)
        cache.set("prompt1", "response1", temperature=0.7)

        result = cache.get("prompt1", temperature=0.7)
        assert result == "response1"

    def test_cache_miss(self):
        """测试缓存未命中。"""
        cache = LLMCache()
        cache.set("prompt1", "response1")

        result = cache.get("prompt2")  # 不存在的prompt
        assert result is None

    def test_cache_expiration(self):
        """测试缓存过期。"""
        cache = LLMCache(max_size=100, ttl=0.1)  # 0.1秒TTL
        cache.set("prompt1", "response1")

        # 立即获取应该命中
        result = cache.get("prompt1")
        assert result == "response1"

        # 等待过期
        time.sleep(0.2)

        # 现在应该未命中
        result = cache.get("prompt1")
        assert result is None

    def test_cache_different_params(self):
        """测试不同参数的缓存。"""
        cache = LLMCache()
        cache.set("prompt", "response1", temperature=0.7)
        cache.set("prompt", "response2", temperature=1.0)

        result1 = cache.get("prompt", temperature=0.7)
        result2 = cache.get("prompt", temperature=1.0)

        assert result1 == "response1"
        assert result2 == "response2"

    def test_cache_max_size(self):
        """测试缓存最大容量。"""
        cache = LLMCache(max_size=3)

        cache.set("prompt1", "response1")
        cache.set("prompt2", "response2")
        cache.set("prompt3", "response3")

        assert len(cache._cache) == 3

        # 添加第四个应该触发清理
        cache.set("prompt4", "response4")

        assert len(cache._cache) <= 3

    def test_cache_clear(self):
        """测试清空缓存。"""
        cache = LLMCache()
        cache.set("prompt1", "response1")
        cache.set("prompt2", "response2")

        assert len(cache._cache) == 2

        cache.clear()

        assert len(cache._cache) == 0
        assert cache._hits == 0
        assert cache._misses == 0

    def test_cache_stats(self):
        """测试缓存统计。"""
        cache = LLMCache()
        cache.set("prompt1", "response1")
        cache.get("prompt1")  # 命中
        cache.get("prompt2")  # 未命中

        stats = cache.get_stats()

        assert stats["size"] == 1
        assert stats["hits"] == 1
        assert stats["misses"] == 1
        assert stats["total_requests"] == 2
        assert stats["hit_rate"] == 0.5

    def test_cache_disabled(self):
        """测试禁用的缓存。"""
        cache = LLMCache(enabled=False)

        cache.set("prompt1", "response1")
        result = cache.get("prompt1")

        assert result is None

    def test_cache_remove(self):
        """测试移除缓存条目。"""
        cache = LLMCache()
        cache.set("prompt1", "response1")

        assert cache.get("prompt1") == "response1"

        cache.remove("prompt1")

        assert cache.get("prompt1") is None

    def test_cache_cleanup_expired(self):
        """测试清理过期条目。"""
        cache = LLMCache(max_size=100, ttl=0.1)
        cache.set("prompt1", "response1")
        cache.set("prompt2", "response2")

        time.sleep(0.2)

        removed = cache.cleanup_expired()

        assert removed == 2
        assert len(cache._cache) == 0

    def test_global_cache_singleton(self):
        """测试全局缓存单例。"""
        cache1 = get_cache()
        cache2 = get_cache()

        assert cache1 is cache2

    def test_configure_cache(self):
        """测试配置全局缓存。"""
        configure_cache(max_size=500, ttl=1800, enabled=True)

        cache = get_cache()
        assert cache.max_size == 500
        assert cache.default_ttl == 1800
        assert cache.enabled is True

        # 恢复默认配置
        configure_cache()

    def test_cache_hit_count(self):
        """测试缓存命中计数。"""
        cache = LLMCache()
        cache.set("prompt", "response")

        cache.get("prompt")
        cache.get("prompt")
        cache.get("prompt")

        stats = cache.get_stats()
        assert stats["hits"] == 3
        assert stats["hit_rate"] == 1.0
