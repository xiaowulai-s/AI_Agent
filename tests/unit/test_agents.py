"""Agent 引擎单元测试。"""

from __future__ import annotations

import pytest

from ias.agents.base import Agent, AgentResult
from ias.agents.mailbox import Mailbox, Message
from ias.agents.registry import AgentRegistry
from ias.agents.state import AgentStateMachine
from ias.core.exceptions import IllegalStateTransition
from ias.core.types import AgentState

# ---- AgentStateMachine ----


def test_state_machine_legal_transitions():
    sm = AgentStateMachine()
    assert sm.current == AgentState.IDLE
    sm.transition(AgentState.PLANNING)
    sm.transition(AgentState.EXECUTING)
    sm.transition(AgentState.WAITING)
    sm.transition(AgentState.EXECUTING)
    sm.transition(AgentState.FINISHED)
    assert sm.current == AgentState.FINISHED


def test_state_machine_illegal_transition():
    sm = AgentStateMachine()
    with pytest.raises(IllegalStateTransition):
        sm.transition(AgentState.EXECUTING)  # IDLE → EXECUTING 非法


def test_state_machine_error_reset():
    sm = AgentStateMachine()
    sm.transition(AgentState.ERROR)
    sm.transition(AgentState.IDLE)
    assert sm.current == AgentState.IDLE


def test_state_machine_finished_is_terminal():
    sm = AgentStateMachine()
    sm.transition(AgentState.PLANNING)
    sm.transition(AgentState.EXECUTING)
    sm.transition(AgentState.FINISHED)
    with pytest.raises(IllegalStateTransition):
        sm.transition(AgentState.EXECUTING)


# ---- AgentRegistry ----


class _DummyAgent(Agent):
    name = "dummy"
    role = "tester"

    async def run(self, task):  # type: ignore[no-untyped-def]
        return AgentResult(ok=True, data=task)


def test_registry_register_and_get():
    reg = AgentRegistry()
    agent = _DummyAgent(ctx=None)  # type: ignore[arg-type]
    reg.register(agent)
    assert reg.get("dummy") is agent
    assert "dummy" in reg.list()
    assert reg.require("dummy") is agent


def test_registry_require_missing():
    reg = AgentRegistry()
    with pytest.raises(KeyError):
        reg.require("nonexistent")


# ---- Mailbox ----


async def test_mailbox_send_receive():
    mb = Mailbox()
    msg = Message(sender="alice", recipient="bob", content="hello")
    await mb.send("bob", msg)
    received = await mb.receive("bob")
    assert received.content == "hello"
    assert received.sender == "alice"


async def test_mailbox_reply():
    mb = Mailbox()
    original = Message(sender="alice", recipient="bob", content="ping")
    await mb.send("bob", original)
    received = await mb.receive("bob")
    await mb.reply("alice", received, "pong")
    reply = await mb.receive("alice")
    assert reply.content == "pong"
    assert reply.reply_to == "alice"


async def test_mailbox_receive_timeout():
    mb = Mailbox()
    with pytest.raises(TimeoutError):
        await mb.receive("nobody", timeout=0.05)
