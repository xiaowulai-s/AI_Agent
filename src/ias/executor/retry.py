"""错误重试机制 —— 指数退避 + 优雅降级。

核心能力：
1. 指数退避重试
2. 可重试/不可重试错误分类
3. 优雅降级策略
4. 重试历史追踪
"""

from __future__ import annotations

import asyncio
import functools
import logging
import random
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")


class RetryStrategy(Enum):
    """重试策略。"""

    FIXED = "fixed"  # 固定延迟
    EXPONENTIAL = "exponential"  # 指数退避
    LINEAR = "linear"  # 线性增长


class ErrorCategory(Enum):
    """错误类别。"""

    RETRYABLE = "retryable"  # 可重试（网络、超时）
    NON_RETRYABLE = "non_retryable"  # 不可重试（语法错误、权限）
    USER_ERROR = "user_error"  # 用户错误（输入格式）


@dataclass
class RetryConfig:
    """重试配置。"""

    max_attempts: int = 3
    strategy: RetryStrategy = RetryStrategy.EXPONENTIAL
    base_delay: float = 1.0  # 基础延迟（秒）
    max_delay: float = 60.0  # 最大延迟（秒）
    backoff_multiplier: float = 2.0  # 退避乘数
    jitter: bool = True  # 是否添加随机抖动

    # 可重试错误类型
    retryable_exceptions: tuple[type[Exception], ...] = field(
        default_factory=lambda: (
            ConnectionError,
            TimeoutError,
            OSError,
        )
    )


@dataclass
class RetryAttempt:
    """重试尝试记录。"""

    attempt: int
    timestamp: float
    delay: float
    error: str | None = None


@dataclass
class RetryResult:
    """重试结果。"""

    success: bool
    result: Any = None
    error: Exception | None = None
    attempts: int = 0
    attempt_history: list[RetryAttempt] = field(default_factory=list)
    total_time: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "success": self.success,
            "attempts": self.attempts,
            "total_time": self.total_time,
            "error": str(self.error) if self.error else None,
            "attempt_history": [
                {
                    "attempt": a.attempt,
                    "timestamp": a.timestamp,
                    "delay": a.delay,
                    "error": a.error,
                }
                for a in self.attempt_history
            ],
        }


def classify_error(error: Exception) -> ErrorCategory:
    """分类错误。

    Args:
        error: 错误对象

    Returns:
        错误类别
    """
    # 首先检查特定异常类型
    if isinstance(error, SyntaxError):
        return ErrorCategory.NON_RETRYABLE

    if isinstance(error, (IndentationError, NameError, ImportError, AttributeError)):
        return ErrorCategory.NON_RETRYABLE

    error_msg = str(error).lower()

    # 可重试错误
    if isinstance(error, (ConnectionError, TimeoutError, OSError)):
        return ErrorCategory.RETRYABLE

    if "timeout" in error_msg or "timed out" in error_msg:
        return ErrorCategory.RETRYABLE

    if "connection" in error_msg or "network" in error_msg:
        return ErrorCategory.RETRYABLE

    if "rate limit" in error_msg or "too many requests" in error_msg:
        return ErrorCategory.RETRYABLE

    # 永久性错误（不应重试）
    if "permanent" in error_msg or "fatal" in error_msg or "critical" in error_msg:
        return ErrorCategory.NON_RETRYABLE

    # 用户错误（排除语法相关和永久性错误）
    if "invalid" in error_msg or "validation" in error_msg:
        # 但排除语法错误
        if "syntax" in error_msg or "indentation" in error_msg:
            return ErrorCategory.NON_RETRYABLE
        return ErrorCategory.USER_ERROR

    if "permission" in error_msg or "unauthorized" in error_msg:
        return ErrorCategory.USER_ERROR

    # 默认：可重试（保守策略：允许重试未知错误）
    return ErrorCategory.RETRYABLE


def calculate_delay(attempt: int, config: RetryConfig) -> float:
    """计算重试延迟。

    Args:
        attempt: 当前尝试次数（从1开始）
        config: 重试配置

    Returns:
        延迟时间（秒）
    """
    if config.strategy == RetryStrategy.FIXED:
        delay = config.base_delay
    elif config.strategy == RetryStrategy.LINEAR:
        delay = config.base_delay * attempt
    else:  # EXPONENTIAL
        delay = config.base_delay * (config.backoff_multiplier ** (attempt - 1))

    # 限制最大延迟
    delay = min(delay, config.max_delay)

    # 添加抖动（避免惊群）
    if config.jitter:
        delay = delay * (0.5 + random.random() * 0.5)

    return delay


async def with_retry(
    factory: Callable[[], Awaitable[T]],
    max_attempts: int = 3,
    backoff_base: float = 1.0,
) -> T:
    """指数退避重试。

    Args:
        factory: 返回 awaitable 的工厂函数
        max_attempts: 最大尝试次数
        backoff_base: 退避基数（秒）

    Returns:
        函数执行结果

    Raises:
        最后一次执行的异常
    """
    last_exc: Exception | None = None
    for attempt in range(max_attempts):
        try:
            return await factory()
        except Exception as e:
            last_exc = e
            # 检查是否是不可重试的错误（包括用户错误）
            error_category = classify_error(e)
            if error_category in (ErrorCategory.NON_RETRYABLE, ErrorCategory.USER_ERROR):
                # 不可重试的错误立即抛出
                raise
            if attempt < max_attempts - 1:
                await asyncio.sleep(backoff_base * (2**attempt))
    assert last_exc is not None
    raise last_exc


async def retry_with_config(
    func: Callable[..., Any],
    config: RetryConfig,
    *args: Any,
    **kwargs: Any,
) -> RetryResult:
    """使用配置重试执行函数。

    Args:
        func: 要执行的异步函数
        config: 重试配置
        *args: 函数位置参数
        **kwargs: 函数关键字参数

    Returns:
        重试结果
    """
    start_time = time.time()
    attempt_history: list[RetryAttempt] = []
    last_error: Exception | None = None

    for attempt in range(1, config.max_attempts + 1):
        try:
            result = await func(*args, **kwargs)

            return RetryResult(
                success=True,
                result=result,
                attempts=attempt,
                attempt_history=attempt_history,
                total_time=time.time() - start_time,
            )

        except Exception as e:
            last_error = e
            error_category = classify_error(e)

            # 不可重试的错误（包括用户错误）直接失败
            if error_category in (ErrorCategory.NON_RETRYABLE, ErrorCategory.USER_ERROR):
                logger.warning(f"不可重试错误（{error_category.value}，尝试 {attempt}/{config.max_attempts}）: {e}")
                return RetryResult(
                    success=False,
                    error=e,
                    attempts=attempt,
                    attempt_history=attempt_history,
                    total_time=time.time() - start_time,
                )

            # 记录尝试（只记录非最后一次失败的尝试，因为最后一次会返回结果）
            if attempt < config.max_attempts:
                delay = calculate_delay(attempt, config)
                attempt_history.append(
                    RetryAttempt(
                        attempt=attempt,
                        timestamp=time.time(),
                        delay=delay,
                        error=str(e),
                    )
                )

            # 最后一次尝试，不再重试
            if attempt >= config.max_attempts:
                logger.error(f"重试失败（已达最大次数 {config.max_attempts}）: {e}")
                return RetryResult(
                    success=False,
                    error=e,
                    attempts=attempt,
                    attempt_history=attempt_history,
                    total_time=time.time() - start_time,
                )

            # 等待后重试
            logger.warning(
                f"可重试错误（尝试 {attempt}/{config.max_attempts}），"
                f"{delay:.2f}秒后重试: {e}"
            )
            await asyncio.sleep(delay)

    return RetryResult(
        success=False,
        error=last_error,
        attempts=config.max_attempts,
        attempt_history=attempt_history,
        total_time=time.time() - start_time,
    )
