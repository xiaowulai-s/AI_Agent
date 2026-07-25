"""错误重试机制测试。"""

from __future__ import annotations

import asyncio
import time

import pytest

from ias.executor.retry import (
    ErrorCategory,
    RetryConfig,
    RetryResult,
    RetryStrategy,
    calculate_delay,
    classify_error,
    retry_with_config,
    with_retry,
)


class TestErrorClassification:
    """测试错误分类。"""

    def test_classify_connection_error(self):
        """测试连接错误分类。"""
        error = ConnectionError("Connection failed")
        assert classify_error(error) == ErrorCategory.RETRYABLE

    def test_classify_timeout_error(self):
        """测试超时错误分类。"""
        error = TimeoutError("Request timed out")
        assert classify_error(error) == ErrorCategory.RETRYABLE

    def test_classify_rate_limit(self):
        """测试速率限制错误分类。"""
        error = Exception("Rate limit exceeded")
        assert classify_error(error) == ErrorCategory.RETRYABLE

    def test_classify_user_error(self):
        """测试用户错误分类。"""
        error = ValueError("Invalid input format")
        assert classify_error(error) == ErrorCategory.USER_ERROR

    def test_classify_syntax_error(self):
        """测试语法错误分类。"""
        error = SyntaxError("Invalid syntax")
        assert classify_error(error) == ErrorCategory.NON_RETRYABLE


class TestRetryConfig:
    """测试 RetryConfig。"""

    def test_default_config(self):
        """测试默认配置。"""
        config = RetryConfig()

        assert config.max_attempts == 3
        assert config.strategy == RetryStrategy.EXPONENTIAL
        assert config.base_delay == 1.0
        assert config.max_delay == 60.0
        assert config.backoff_multiplier == 2.0
        assert config.jitter is True

    def test_custom_config(self):
        """测试自定义配置。"""
        config = RetryConfig(
            max_attempts=5,
            strategy=RetryStrategy.LINEAR,
            base_delay=0.5,
            max_delay=30.0,
            jitter=False,
        )

        assert config.max_attempts == 5
        assert config.strategy == RetryStrategy.LINEAR
        assert config.base_delay == 0.5


class TestCalculateDelay:
    """测试延迟计算。"""

    def test_fixed_delay(self):
        """测试固定延迟。"""
        config = RetryConfig(strategy=RetryStrategy.FIXED, base_delay=2.0, jitter=False)

        delay1 = calculate_delay(1, config)
        delay2 = calculate_delay(2, config)

        assert delay1 == 2.0
        assert delay2 == 2.0

    def test_exponential_delay(self):
        """测试指数退避延迟。"""
        config = RetryConfig(
            strategy=RetryStrategy.EXPONENTIAL,
            base_delay=1.0,
            backoff_multiplier=2.0,
            jitter=False,
        )

        delay1 = calculate_delay(1, config)
        delay2 = calculate_delay(2, config)
        delay3 = calculate_delay(3, config)

        assert delay1 == 1.0
        assert delay2 == 2.0
        assert delay3 == 4.0

    def test_max_delay_cap(self):
        """测试最大延迟限制。"""
        config = RetryConfig(
            strategy=RetryStrategy.EXPONENTIAL,
            base_delay=1.0,
            max_delay=5.0,
            jitter=False,
        )

        delay = calculate_delay(10, config)  # 应该非常大，但被限制

        assert delay <= 5.0

    def test_jitter(self):
        """测试抖动。"""
        config = RetryConfig(strategy=RetryStrategy.FIXED, base_delay=1.0, jitter=True)

        delays = [calculate_delay(1, config) for _ in range(10)]

        # 应该有变化
        assert len(set(delays)) > 1
        # 应该都在合理范围内
        assert all(0.5 <= d <= 1.0 for d in delays)


class TestWithRetry:
    """测试 with_retry 装饰器。"""

    @pytest.mark.asyncio
    async def test_success_first_try(self):
        """测试第一次就成功。"""
        call_count = 0

        async def success_func():
            nonlocal call_count
            call_count += 1
            return "success"

        result = await with_retry(success_func, max_attempts=3)

        assert result == "success"
        assert call_count == 1

    @pytest.mark.asyncio
    async def test_retry_then_success(self):
        """测试重试后成功。"""
        call_count = 0

        async def flaky_func():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise ConnectionError("Network error")
            return "success"

        result = await with_retry(flaky_func, max_attempts=3, backoff_base=0.1)

        assert result == "success"
        assert call_count == 3

    @pytest.mark.asyncio
    async def test_max_attempts_exceeded(self):
        """测试超过最大尝试次数。"""
        call_count = 0

        async def failing_func():
            nonlocal call_count
            call_count += 1
            raise ConnectionError("Always fails")

        with pytest.raises(ConnectionError):
            await with_retry(failing_func, max_attempts=2, backoff_base=0.1)

        assert call_count == 2

    @pytest.mark.asyncio
    async def test_non_retryable_error(self):
        """测试不可重试错误。"""
        call_count = 0

        async def error_func():
            nonlocal call_count
            call_count += 1
            raise ValueError("Invalid input")

        with pytest.raises(ValueError):
            await with_retry(error_func, max_attempts=3, backoff_base=0.1)

        # 应该立即失败，不重试
        assert call_count == 1


class TestRetryWithConfig:
    """测试 retry_with_config 函数。"""

    @pytest.mark.asyncio
    async def test_success(self):
        """测试成功执行。"""
        config = RetryConfig(max_attempts=3)

        async def success_func():
            return "success"

        result = await retry_with_config(success_func, config)

        assert result.success is True
        assert result.result == "success"
        assert result.attempts == 1

    @pytest.mark.asyncio
    async def test_retry_success(self):
        """测试重试后成功。"""
        config = RetryConfig(max_attempts=3, base_delay=0.1)

        call_count = 0

        async def flaky_func():
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise ConnectionError("Network error")
            return "success"

        result = await retry_with_config(flaky_func, config)

        assert result.success is True
        assert result.attempts == 2
        assert len(result.attempt_history) == 1

    @pytest.mark.asyncio
    async def test_failure_after_max_attempts(self):
        """测试达到最大尝试次数后失败。"""
        config = RetryConfig(max_attempts=2, base_delay=0.1)

        async def failing_func():
            raise ConnectionError("Always fails")

        result = await retry_with_config(failing_func, config)

        assert result.success is False
        assert result.attempts == 2
        assert len(result.attempt_history) == 1

    @pytest.mark.asyncio
    async def test_non_retryable_error_no_retry(self):
        """测试不可重试错误不重试。"""
        config = RetryConfig(max_attempts=3, base_delay=0.1)

        async def error_func():
            raise ValueError("Invalid input")

        result = await retry_with_config(error_func, config)

        assert result.success is False
        assert result.attempts == 1
        assert len(result.attempt_history) == 0

    def test_retry_result_to_dict(self):
        """测试重试结果转字典。"""
        result = RetryResult(
            success=True,
            result="test",
            attempts=2,
            total_time=1.5,
        )

        data = result.to_dict()

        assert data["success"] is True
        assert data["attempts"] == 2
        assert data["total_time"] == 1.5
