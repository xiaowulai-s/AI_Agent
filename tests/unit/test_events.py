"""EventBus 单元测试。"""

from __future__ import annotations

import pytest

from ias.core.events import Event, EventBus


@pytest.mark.asyncio
async def test_publish_subscribe():
    bus = EventBus()
    received: list = []
    bus.subscribe("test", lambda e: received.append(e.data))
    await bus.publish(Event(type="test", data="hello"))
    assert received == ["hello"]


@pytest.mark.asyncio
async def test_wildcard_subscribes_all():
    bus = EventBus()
    seen: list[str] = []
    bus.subscribe("*", lambda e: seen.append(e.type))
    await bus.publish(Event(type="a"))
    await bus.publish(Event(type="b"))
    assert seen == ["a", "b"]


@pytest.mark.asyncio
async def test_async_handler():
    bus = EventBus()
    received: list = []

    async def handler(e: Event) -> None:
        received.append(e.data)

    bus.subscribe("x", handler)
    await bus.publish(Event(type="x", data=42))
    assert received == [42]


@pytest.mark.asyncio
async def test_handler_exception_isolated():
    bus = EventBus()
    ok: list = []

    def bad(e: Event) -> None:
        raise RuntimeError("boom")

    def good(e: Event) -> None:
        ok.append(e.data)

    bus.subscribe("x", bad)
    bus.subscribe("x", good)
    await bus.publish(Event(type="x", data=1))
    assert ok == [1]


@pytest.mark.asyncio
async def test_unsubscribe():
    bus = EventBus()
    received: list = []
    h = lambda e: received.append(e.data)  # noqa: E731
    bus.subscribe("t", h)
    await bus.publish(Event(type="t", data=1))
    bus.unsubscribe("t", h)
    await bus.publish(Event(type="t", data=2))
    assert received == [1]
