"""with_retry —— 指数退避重试。

factory 每次调用返回新协程（旧协程已耗尽不可复用）。
"""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar

T = TypeVar("T")


async def with_retry(
    factory: Callable[[], Awaitable[T]],
    max_attempts: int = 3,
    backoff_base: float = 1.0,
) -> T:
    """指数退避重试。最后一次仍失败则抛原异常。"""
    last_exc: Exception | None = None
    for attempt in range(max_attempts):
        try:
            return await factory()
        except Exception as e:
            last_exc = e
            if attempt < max_attempts - 1:
                await asyncio.sleep(backoff_base * (2**attempt))
    assert last_exc is not None
    raise last_exc
