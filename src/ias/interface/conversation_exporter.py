"""对话导出模块。

支持将对话历史导出为不同格式（Markdown、JSON、TXT、HTML）。
"""

from __future__ import annotations

import html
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

    def export_html(self, output_path: str | Path) -> None:
        """导出为 HTML 格式。

        Args:
            output_path: 输出文件路径
        """
        # HTML 模板
        html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>IAS 对话记录</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
            padding: 20px;
        }}
        .container {{
            max-width: 900px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
        }}
        .header h1 {{
            font-size: 28px;
            margin-bottom: 10px;
        }}
        .metadata {{
            background: #f8f9fa;
            padding: 20px 30px;
            border-bottom: 1px solid #e9ecef;
        }}
        .metadata-item {{
            display: flex;
            margin-bottom: 8px;
        }}
        .metadata-label {{
            font-weight: 600;
            min-width: 140px;
            color: #495057;
        }}
        .metadata-value {{
            color: #212529;
        }}
        .conversation {{
            padding: 30px;
        }}
        .message {{
            margin-bottom: 30px;
            padding: 20px;
            border-radius: 8px;
            background: #f8f9fa;
        }}
        .message.user {{
            background: #e3f2fd;
            border-left: 4px solid #2196F3;
        }}
        .message.assistant {{
            background: #f3e5f5;
            border-left: 4px solid #9c27b0;
        }}
        .message-header {{
            display: flex;
            align-items: center;
            margin-bottom: 12px;
            font-weight: 600;
            font-size: 16px;
        }}
        .message.user .message-header {{
            color: #1976d2;
        }}
        .message.assistant .message-header {{
            color: #7b1fa2;
        }}
        .message-icon {{
            margin-right: 8px;
            font-size: 20px;
        }}
        .message-content {{
            padding-left: 28px;
            white-space: pre-wrap;
            word-wrap: break-word;
        }}
        .code-block {{
            background: #263238;
            color: #eeffff;
            padding: 16px;
            border-radius: 4px;
            overflow-x: auto;
            margin-top: 12px;
        }}
        .code-block pre {{
            margin: 0;
            font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
            font-size: 14px;
            line-height: 1.5;
        }}
        .timestamp {{
            font-size: 12px;
            color: #6c757d;
            margin-top: 8px;
        }}
        .footer {{
            background: #f8f9fa;
            padding: 20px 30px;
            text-align: center;
            color: #6c757d;
            font-size: 14px;
            border-top: 1px solid #e9ecef;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>💬 IAS 对话记录</h1>
            <p>Industrial AI Agent Studio - 对话导出</p>
        </div>

        <div class="metadata">
            {"".join(f'''
            <div class="metadata-item">
                <div class="metadata-label">{key}:</div>
                <div class="metadata-value">{value}</div>
            </div>
            ''' for key, value in self.metadata.items() if key not in ["generated_code"])}
        </div>

        <div class="conversation">
            {"".join(self._render_message_html(msg, i) for i, msg in enumerate(self.conversation_history, 1))}
        </div>

        <div class="footer">
            <p>Generated by Industrial AI Agent Studio v2.0.0</p>
            <p>导出时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
        </div>
    </div>
</body>
</html>"""

        output_path = Path(output_path)
        output_path.write_text(html_content, encoding="utf-8")

    def _render_message_html(self, msg: dict[str, Any], index: int) -> str:
        """渲染单条消息为 HTML。

        Args:
            msg: 消息字典
            index: 消息索引

        Returns:
            HTML 字符串
        """
        role = msg.get("role", "unknown")
        content = msg.get("content", "")
        timestamp = msg.get("timestamp", "")

        # 转义 HTML
        content_escaped = html.escape(content)

        # 检测并转换代码块
        if "```" in content_escaped:
            # 简单处理：保留 markdown 代码块
            content_html = content_escaped.replace(
                "```", '<div class="code-block"><pre>'
            ).replace(
                "\n", "<br>"
            ).replace(
                "</pre></div>", "</div>", 1
            )
            # 更复杂的处理需要 markdown 解析器，这里简化处理
            parts = content_escaped.split("```")
            if len(parts) >= 3:
                content_html = parts[0]
                for i in range(1, len(parts), 2):
                    if i + 1 < len(parts):
                        code = parts[i]
                        rest = parts[i + 1]
                        content_html += f'<div class="code-block"><pre>{code}</pre></div>{rest}'
            else:
                content_html = content_escaped
        else:
            content_html = content_escaped.replace("\n", "<br>")

        role_class = "user" if role == "user" else "assistant"
        role_icon = "👤" if role == "user" else "🤖"
        role_name = "用户" if role == "user" else "IAS"

        return f'''
        <div class="message {role_class}">
            <div class="message-header">
                <span class="message-icon">{role_icon}</span>
                <span>{role_name}</span>
                {f'<span class="timestamp"> - {timestamp}</span>' if timestamp else ''}
            </div>
            <div class="message-content">{content_html}</div>
        </div>
        '''

    def export(
        self,
        output_path: str | Path,
        format: str = "markdown",
    ) -> None:
        """导出对话历史。

        Args:
            output_path: 输出文件路径
            format: 导出格式（'markdown', 'json', 'text', 'html'）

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
        elif format == "html":
            self.export_html(output_path)
        else:
            raise ValueError(
                f"Unsupported format: {format}. "
                f"Supported formats: markdown, json, text, html"
            )


def get_supported_formats() -> list[str]:
    """获取支持的导出格式列表。

    Returns:
        格式列表 ['markdown', 'json', 'text', 'html']
    """
    return ["markdown", "json", "text", "html"]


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
        "html": ".html",
        "htm": ".htm",
    }
    ext = mapping.get(format.lower())
    if not ext:
        raise ValueError(f"Unknown format: {format}")
    return ext
