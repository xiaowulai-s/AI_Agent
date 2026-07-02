"""Agent 状态机 —— 7 态有限状态机。

合法迁移由 TRANSITIONS 定义，非法迁移抛 IllegalStateTransition。
状态：Idle → Planning → Executing → Waiting/Reviewing → Finished/Error
"""

from __future__ import annotations

from ias.core.exceptions import IllegalStateTransition
from ias.core.types import AgentState

TRANSITIONS: dict[AgentState, set[AgentState]] = {
    AgentState.IDLE: {AgentState.PLANNING, AgentState.ERROR},
    AgentState.PLANNING: {AgentState.EXECUTING, AgentState.ERROR},
    AgentState.EXECUTING: {
        AgentState.WAITING,
        AgentState.REVIEWING,
        AgentState.FINISHED,
        AgentState.ERROR,
    },
    AgentState.WAITING: {AgentState.EXECUTING, AgentState.ERROR},
    AgentState.REVIEWING: {AgentState.EXECUTING, AgentState.FINISHED, AgentState.ERROR},
    AgentState.FINISHED: set(),
    AgentState.ERROR: {AgentState.IDLE},
}


class AgentStateMachine:
    """包装 AgentState，提供受控迁移。"""

    def __init__(self) -> None:
        self._state: AgentState = AgentState.IDLE

    @property
    def current(self) -> AgentState:
        return self._state

    def can_transition(self, new_state: AgentState) -> bool:
        return new_state in TRANSITIONS.get(self._state, set())

    def transition(self, new_state: AgentState) -> None:
        if not self.can_transition(new_state):
            raise IllegalStateTransition(
                f"Cannot transition from {self._state.value} to {new_state.value}"
            )
        self._state = new_state

    def reset(self) -> None:
        self._state = AgentState.IDLE
