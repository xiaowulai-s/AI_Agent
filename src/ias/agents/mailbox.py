"""Mailbox —— Agent 间进程内异步消息传递。

基于 asyncio.Queue，每个 Agent 拥有独立队列。支持 send / receive / reply。
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any


@dataclass
class Message:
    sender: str
    recipient: str
    content: Any
    reply_to: str | None = None


class Mailbox:
    def __init__(self) -> None:
        self._queues: dict[str, asyncio.Queue[Message]] = {}

    def _queue(self, name: str) -> asyncio.Queue[Message]:
        if name not in self._queues:
            self._queues[name] = asyncio.Queue()
        return self._queues[name]

    async def send(self, to: str, message: Message) -> None:
        await self._queue(to).put(message)

    async def receive(self, name: str, timeout: float | None = None) -> Message:
        q = self._queue(name)
        if timeout is not None:
            return await asyncio.wait_for(q.get(), timeout=timeout)
        return await q.get()

    async def reply(self, to: str, original: Message, content: Any) -> None:
        msg = Message(
            sender=original.recipient,
            recipient=to,
            content=content,
            reply_to=original.sender,
        )
        await self.send(to, msg)
