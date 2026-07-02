"""with_timeout —— asyncio.wait_for 封装。"""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable
from typing import TypeVar

T = TypeVar("T")


async def with_timeout(coro: Awaitable[T], seconds: float) -> T:
    """超时则抛 asyncio.TimeoutError。"""
    return await asyncio.wait_for(coro, timeout=seconds)
