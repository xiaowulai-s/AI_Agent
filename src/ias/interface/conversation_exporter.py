"""对话导出模块。

支持将对话历史导出为不同格式（Markdown、JSON、TXT）。
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class ConversationExporter:
    """对话历史导出器。

    支持格式：
    - Markdown (.md) - 格式化的文档
    - JSON (.json) - 结构化数据
    - TXT (.txt) - 纯文本
    """

    conversation_history: list[dict[str, Any]] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def set_history(self, history: list[dict[str, str]]) -> None:
        """设置对话历史。

        Args:
            history: 对话历史列表，每项包含 role 和 content
        """
        self.conversation_history = history

    def set_metadata(self, metadata: dict[str, Any]) -> None:
        """设置元数据。

        Args:
            metadata: 元数据字典（项目名、时间、生成文件等）
        """
        self.metadata = metadata

    def export_markdown(self, output_path: str | Path) -> None:
        """导出为 Markdown 格式。

        Args:
            output_path: 输出文件路径
        """
        lines = []

        # 标题
        lines.append("# IAS 对话记录\n")

        # 元数据
        if self.metadata:
            lines.append("## 📋 项目信息\n")
            lines.append(f"- **导出时间**: {self.metadata.get('export_time', datetime.now().isoformat())}")
            lines.append(f"- **项目名称**: {self.metadata.get('project_name', 'N/A')}")
            lines.append(f"- **应用标题**: {self.metadata.get('app_title', 'N/A')}")
            lines.append(f"- **生成文件数**: {self.metadata.get('file_count', 0)}")
            lines.append("")

        # 对话内容
        lines.append("## 💬 对话记录\n")

        for msg in self.conversation_history:
            role = msg.get("role", "unknown")
            content = msg.get("content", "")

            if role == "user":
                lines.append("### 👤 用户\n")
                lines.append(f"> {content}\n")
            else:
                lines.append("### 🤖 IAS\n")
                lines.append(f"{content}\n")

            lines.append("---\n")

        # 附录：生成的代码（如果有）
        if "generated_code" in self.metadata:
            lines.append("\n## 📝 生成的代码\n")
            lines.append("```python\n")
            lines.append(self.metadata["generated_code"])
            lines.append("\n```\n")

        # 写入文件
        output_path = Path(output_path)
        output_path.write_text("\n".join(lines), encoding="utf-8")

    def export_json(self, output_path: str | Path) -> None:
        """导出为 JSON 格式。

        Args:
            output_path: 输出文件路径
        """
        data = {
            "metadata": self.metadata,
            "conversation": self.conversation_history,
            "export_time": datetime.now().isoformat(),
            "message_count": len(self.conversation_history),
        }

        output_path = Path(output_path)
        output_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

    def export_text(self, output_path: str | Path) -> None:
        """导出为纯文本格式。

        Args:
            output_path: 输出文件路径
        """
        lines = []

        # 标题
        lines.append("=" * 80)
        lines.append("IAS 对话记录")
        lines.append("=" * 80)
        lines.append("")

        # 元数据
        if self.metadata:
            lines.append("项目信息")
            lines.append("-" * 80)
            for key, value in self.metadata.items():
                if key not in ["generated_code"]:  # 跳过代码块
                    lines.append(f"{key}: {value}")
            lines.append("")

        # 对话内容
        lines.append("对话记录")
        lines.append("=" * 80)

        for i, msg in enumerate(self.conversation_history, 1):
            role = msg.get("role", "unknown")
            content = msg.get("content", "")

            if role == "user":
                lines.append(f"\n[{i}] 👤 用户:")
                lines.append("-" * 80)
            else:
                lines.append(f"\n[{i}] 🤖 IAS:")
                lines.append("-" * 80)

            lines.append(content)
            lines.append("")

        # 附录：生成的代码
        if "generated_code" in self.metadata:
            lines.append("\n" + "=" * 80)
            lines.append("生成的代码")
            lines.append("=" * 80)
            lines.append(self.metadata["generated_code"])

        # 写入文件
        output_path = Path(output_path)
        output_path.write_text("\n".join(lines), encoding="utf-8")

    def export(
        self,
        output_path: str | Path,
        format: str = "markdown",
    ) -> None:
        """导出对话历史。

        Args:
            output_path: 输出文件路径
            format: 导出格式（'markdown', 'json', 'text'）

        Raises:
            ValueError: 不支持的格式
        """
        format = format.lower()

        if format == "markdown" or format == "md":
            self.export_markdown(output_path)
        elif format == "json":
            self.export_json(output_path)
        elif format == "text" or format == "txt":
            self.export_text(output_path)
        else:
            raise ValueError(
                f"Unsupported format: {format}. "
                f"Supported formats: markdown, json, text"
            )


def get_supported_formats() -> list[str]:
    """获取支持的导出格式列表。

    Returns:
        格式列表 ['markdown', 'json', 'text']
    """
    return ["markdown", "json", "text"]


def get_format_extension(format: str) -> str:
    """获取格式对应的文件扩展名。

    Args:
        format: 格式名称

    Returns:
        文件扩展名（包含点号）
    """
    mapping = {
        "markdown": ".md",
        "md": ".md",
        "json": ".json",
        "text": ".txt",
        "txt": ".txt",
    }
    ext = mapping.get(format.lower())
    if not ext:
        raise ValueError(f"Unknown format: {format}")
    return ext
