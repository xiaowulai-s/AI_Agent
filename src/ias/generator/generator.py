"""ProjectGenerator —— 编排模板渲染 + 协议生成 + 落盘。

被 GeneratorAgent 调用，是项目生成的核心引擎：
1. 从 ProjectTemplateCenter 渲染模板文件
2. 创建骨架目录
3. 写入渲染后的文件
4. 可选：从 ProtocolCenter 生成协议解析器
"""

from __future__ import annotations

import logging
from pathlib import Path

from ias.knowledge.project_center.center import ProjectTemplateCenter
from ias.knowledge.protocol_center.center import ProtocolCenter

logger = logging.getLogger(__name__)


class ProjectGenerator:
    def __init__(
        self,
        templates: ProjectTemplateCenter,
        protocols: ProtocolCenter,
    ) -> None:
        self._templates = templates
        self._protocols = protocols

    def generate(
        self,
        variables: dict[str, str],
        workspace: str | Path,
        use_modbus: bool = True,
        protocol_name: str = "modbus_tcp",
    ) -> list[str]:
        """生成项目，返回已写入文件的相对路径列表。

        Args:
            variables: 模板变量（须含 template 键指定模板名）
            workspace: 项目输出根目录
            use_modbus: 是否生成 Modbus 协议解析器
            protocol_name: 协议规格名（默认 modbus_tcp）
        """
        workspace = Path(workspace).resolve()
        workspace.mkdir(parents=True, exist_ok=True)

        template_name = variables.get("template", "pyside6_basic")

        # 1. 渲染模板文件
        files = self._templates.render(template_name, variables)

        # 2. 创建骨架目录
        for d in self._templates.get_skeleton_dirs(template_name):
            (workspace / d).mkdir(parents=True, exist_ok=True)

        # 3. 写入模板文件
        artifacts: list[str] = []
        for rel_path, content in files.items():
            full = workspace / rel_path
            full.parent.mkdir(parents=True, exist_ok=True)
            full.write_text(content, encoding="utf-8")
            artifacts.append(rel_path)

        # 4. 可选：生成协议解析器
        if use_modbus:
            parser_code = self._protocols.generate_parser(protocol_name)
            proto_dir = workspace / "protocol"
            proto_dir.mkdir(parents=True, exist_ok=True)
            proto_path = proto_dir / "parser.py"
            proto_path.write_text(parser_code, encoding="utf-8")
            artifacts.append("protocol/parser.py")

        logger.info("ProjectGenerator 生成了 %d 个文件", len(artifacts))
        return artifacts
