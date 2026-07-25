"""Agent 抽象基类 —— 定义统一生命周期与辅助方法。

子类实现 run(task)；invoke_llm / use_tool 提供受控的 LLM 调用与工具调用。
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from ias.agents.context import AgentDeps
from ias.agents.state import AgentStateMachine
from ias.core.types import AgentState
from ias.providers.messages import ChatMessage, LLMResponse, Role
from ias.tools.base import ToolResult


@dataclass
class AgentResult:
    ok: bool
    data: Any = None
    error: str | None = None
    artifacts: list[str] = field(default_factory=list)


class Agent(ABC):
    name: str = ""
    role: str = ""

    def __init__(self, ctx: AgentDeps) -> None:
        self.ctx = ctx
        self._sm = AgentStateMachine()

    @property
    def state(self) -> AgentState:
        return self._sm.current

    @abstractmethod
    async def run(self, task: Any) -> AgentResult:
        """执行任务，返回 AgentResult。"""

    async def invoke_llm(
        self,
        prompt_id: str,
        *,
        response_format: str = "text",
        **variables: Any,
    ) -> LLMResponse:
        """渲染 prompt 并调用 LLM。EXECUTING 态自动迁移到 WAITING 再回来。"""
        was_executing = self._sm.current == AgentState.EXECUTING
        if was_executing:
            self._sm.transition(AgentState.WAITING)
        try:
            rendered = self.ctx.prompts.render(prompt_id, variables)
            messages = [
                ChatMessage(role=Role.SYSTEM, content=f"You are {self.role}."),
                ChatMessage(role=Role.USER, content=rendered),
            ]
            return await self.ctx.provider.chat(messages, response_format=response_format)
        finally:
            if was_executing:
                self._sm.transition(AgentState.EXECUTING)

    async def invoke_llm_stream(
        self,
        prompt_id: str,
        *,
        response_format: str = "text",
        callback: callable | None = None,
        **variables: Any,
    ) -> LLMResponse:
        """渲染 prompt 并流式调用 LLM。

        Args:
            prompt_id: Prompt 模板 ID
            response_format: 响应格式
            callback: 回调函数，接收 token 字符串
            **variables: Prompt 变量

        Returns:
            LLMResponse（完整响应）
        """
        was_executing = self._sm.current == AgentState.EXECUTING
        if was_executing:
            self._sm.transition(AgentState.WAITING)
        try:
            rendered = self.ctx.prompts.render(prompt_id, variables)
            messages = [
                ChatMessage(role=Role.SYSTEM, content=f"You are {self.role}."),
                ChatMessage(role=Role.USER, content=rendered),
            ]

            # 流式收集
            full_content = ""
            async for chunk in self.ctx.provider.stream(messages, response_format=response_format):
                full_content += chunk
                if callback:
                    callback(chunk)

            # 构造完整响应
            return LLMResponse(
                content=full_content,
                model="stream",
                finish_reason="stop",
                usage=None,
            )
        finally:
            if was_executing:
                self._sm.transition(AgentState.EXECUTING)

    async def use_tool(self, tool_name: str, params: dict[str, Any] | None = None) -> ToolResult:
        """经 ToolManager 调用工具（含鉴权与异常捕获）。"""
        return await self.ctx.tools.invoke(tool_name, params or {}, caller=self.name)
