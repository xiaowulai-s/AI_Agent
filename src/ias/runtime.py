"""StudioRuntime —— 组合根，装配所有依赖。

一行 StudioRuntime(offline=True).run("需求") 即可走通
需求 → architect → generator → 落盘 的完整闭环。
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

import yaml

from ias.agents.base import AgentResult
from ias.agents.context import AgentDeps
from ias.agents.registry import AgentRegistry
from ias.core.config import ConfigCenter
from ias.core.utils import project_root
from ias.knowledge import KnowledgeBundle
from ias.knowledge.project_center.center import ProjectTemplateCenter
from ias.knowledge.protocol_center.center import ProtocolCenter
from ias.memory.store import MemoryStore
from ias.planner.task import Task
from ias.prompts.manager import PromptManager
from ias.providers.router import ProviderRouter
from ias.tools.builtin.filesystem import FilesystemTool
from ias.tools.manager import ToolManager

logger = logging.getLogger(__name__)


def _load_agent_config(config_dir: Path) -> dict[str, Any]:
    """加载 agent.yaml 配置。"""
    agent_yaml = config_dir / "agent.yaml"
    if not agent_yaml.exists():
        return {}
    return yaml.safe_load(agent_yaml.read_text(encoding="utf-8")) or {}


class StudioRuntime:
    """组合根：装配 config / provider / memory / tools / prompts / knowledge / agents。"""

    def __init__(
        self,
        config_dir: Path | None = None,
        offline: bool = False,
    ) -> None:
        root = project_root()
        self._root = root
        self._config_dir = config_dir or (root / "config")

        if offline:
            os.environ["IAS_OFFLINE"] = "1"

        # Config
        self.config = ConfigCenter(self._config_dir)

        # Provider
        self.provider = ProviderRouter.from_config(self.config)

        # Memory
        self.memory = MemoryStore()

        # Tools
        workspace_dir = self.config.get("paths.workspace_dir", "workspace")
        self._workspace = root / workspace_dir
        self.tools = ToolManager()
        self.tools.register(FilesystemTool(self._workspace))

        # 注册增强工具（Claude Code 风格）
        from ias.tools.builtin.bash import BashTool
        from ias.tools.builtin.edit import EditTool
        from ias.tools.builtin.glob import GlobTool
        from ias.tools.builtin.grep import GrepTool

        self.tools.register(EditTool(self._workspace))
        self.tools.register(GrepTool(self._workspace))
        self.tools.register(GlobTool(self._workspace))
        self.tools.register(BashTool(self._workspace))

        # Prompts
        prompts_dir = root / "src" / "ias" / "prompts" / "templates"
        self.prompts = PromptManager(prompts_dir)

        # Knowledge
        self.knowledge = KnowledgeBundle(
            templates=ProjectTemplateCenter(
                root / "src" / "ias" / "knowledge" / "project_center" / "templates"
            ),
            protocols=ProtocolCenter(
                root / "src" / "ias" / "knowledge" / "protocol_center" / "specs"
            ),
        )

        # Agents
        ctx = AgentDeps(
            provider=self.provider,
            memory=self.memory,
            tools=self.tools,
            prompts=self.prompts,
            knowledge=self.knowledge,
        )
        self.registry = AgentRegistry()
        agent_cfg = _load_agent_config(self._config_dir)
        self.registry.create_from_config(agent_cfg, ctx)

        logger.info(
            "StudioRuntime 初始化完成: offline=%s, agents=%s",
            self.provider.offline,
            self.registry.list(),
        )

    @property
    def workspace(self) -> Path:
        return self._workspace

    async def run(
        self,
        requirement: str,
        workspace: Path | None = None,
    ) -> AgentResult:
        """从需求生成工业项目。"""
        ws = str(workspace) if workspace else str(self._workspace)
        master = self.registry.require("master")
        task = Task(
            id="root",
            title=requirement[:60],
            agent="master",
            params={"requirement": requirement, "workspace": ws},
        )
        return await master.run(task)
