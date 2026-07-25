"""对话导出功能测试。"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ias.interface.conversation_exporter import (
    ConversationExporter,
    get_format_extension,
    get_supported_formats,
)


@pytest.fixture
def sample_history() -> list[dict[str, str]]:
    """示例对话历史。"""
    return [
        {"role": "user", "content": "开发一个计算器"},
        {"role": "system", "content": "好的，我将为您开发一个计算器。"},
        {"role": "user", "content": "添加科学计算功能"},
        {"role": "system", "content": "已添加科学计算功能。"},
    ]


@pytest.fixture
def sample_metadata() -> dict[str, Any]:
    """示例元数据。"""
    return {
        "project_name": "calculator",
        "app_title": "My Calculator",
        "file_count": 5,
    }


def test_supported_formats():
    """测试支持的格式列表。"""
    formats = get_supported_formats()
    assert "markdown" in formats
    assert "json" in formats
    assert "text" in formats
    assert "html" in formats


def test_get_format_extension():
    """测试格式扩展名映射。"""
    assert get_format_extension("markdown") == ".md"
    assert get_format_extension("json") == ".json"
    assert get_format_extension("text") == ".txt"
    assert get_format_extension("html") == ".html"


def test_export_markdown(tmp_path: Path, sample_history: list[dict[str, str]], sample_metadata: dict[str, Any]):
    """测试 Markdown 导出。"""
    exporter = ConversationExporter()
    exporter.set_history(sample_history)
    exporter.set_metadata(sample_metadata)

    output_file = tmp_path / "conversation.md"
    exporter.export_markdown(output_file)

    assert output_file.exists()
    content = output_file.read_text(encoding="utf-8")

    # 检查基本结构
    assert "# IAS 对话记录" in content
    assert "## 💬 对话记录" in content
    assert "👤 用户" in content
    assert "🤖 IAS" in content
    assert "开发一个计算器" in content


def test_export_json(tmp_path: Path, sample_history: list[dict[str, str]], sample_metadata: dict[str, Any]):
    """测试 JSON 导出。"""
    exporter = ConversationExporter()
    exporter.set_history(sample_history)
    exporter.set_metadata(sample_metadata)

    output_file = tmp_path / "conversation.json"
    exporter.export_json(output_file)

    assert output_file.exists()
    content = output_file.read_text(encoding="utf-8")
    data = json.loads(content)

    assert "metadata" in data
    assert "conversation" in data
    assert "export_time" in data
    assert data["message_count"] == 4
    assert len(data["conversation"]) == 4


def test_export_text(tmp_path: Path, sample_history: list[dict[str, str]], sample_metadata: dict[str, Any]):
    """测试纯文本导出。"""
    exporter = ConversationExporter()
    exporter.set_history(sample_history)
    exporter.set_metadata(sample_metadata)

    output_file = tmp_path / "conversation.txt"
    exporter.export_text(output_file)

    assert output_file.exists()
    content = output_file.read_text(encoding="utf-8")

    assert "IAS 对话记录" in content
    assert "👤 用户" in content
    assert "🤖 IAS" in content
    assert "开发一个计算器" in content


def test_export_auto_format(tmp_path: Path, sample_history: list[dict[str, str]]):
    """测试自动格式选择。"""
    exporter = ConversationExporter()
    exporter.set_history(sample_history)

    # Markdown
    md_file = tmp_path / "out.md"
    exporter.export(md_file, format="markdown")
    assert md_file.exists()

    # JSON
    json_file = tmp_path / "out.json"
    exporter.export(json_file, format="json")
    assert json_file.exists()

    # Text
    txt_file = tmp_path / "out.txt"
    exporter.export(txt_file, format="text")
    assert txt_file.exists()


def test_export_unsupported_format(tmp_path: Path, sample_history: list[dict[str, str]]):
    """测试不支持的格式抛出异常。"""
    exporter = ConversationExporter()
    exporter.set_history(sample_history)

    with pytest.raises(ValueError, match="Unsupported format"):
        exporter.export(tmp_path / "out.xml", format="xml")


def test_export_with_generated_code(tmp_path: Path, sample_history: list[dict[str, str]]):
    """测试包含生成代码的导出。"""
    exporter = ConversationExporter()
    exporter.set_history(sample_history)
    exporter.set_metadata({
        "project_name": "calculator",
        "generated_code": "print('Hello World')",
    })

    output_file = tmp_path / "conversation.md"
    exporter.export_markdown(output_file)

    content = output_file.read_text(encoding="utf-8")
    assert "生成的代码" in content
    assert "```python" in content
    assert "print('Hello World')" in content


def test_export_empty_history(tmp_path: Path):
    """测试空历史的导出。"""
    exporter = ConversationExporter()
    exporter.set_history([])

    output_file = tmp_path / "empty.md"
    exporter.export_markdown(output_file)

    assert output_file.exists()
    content = output_file.read_text(encoding="utf-8")
    assert "# IAS 对话记录" in content


def test_export_html(tmp_path: Path, sample_history: list[dict[str, str]], sample_metadata: dict[str, Any]):
    """测试 HTML 导出。"""
    exporter = ConversationExporter()
    exporter.set_history(sample_history)
    exporter.set_metadata(sample_metadata)

    output_file = tmp_path / "conversation.html"
    exporter.export_html(output_file)

    assert output_file.exists()
    content = output_file.read_text(encoding="utf-8")

    # 检查基本 HTML 结构
    assert "<!DOCTYPE html>" in content
    assert "<html" in content
    assert "<head>" in content
    assert "<body>" in content
    assert "IAS 对话记录" in content
    assert "👤" in content or "用户" in content
    assert "🤖" in content or "IAS" in content
    assert "开发一个计算器" in content


def test_export_html_auto_format(tmp_path: Path, sample_history: list[dict[str, str]]):
    """测试 HTML 自动格式选择。"""
    exporter = ConversationExporter()
    exporter.set_history(sample_history)

    html_file = tmp_path / "out.html"
    exporter.export(html_file, format="html")
    assert html_file.exists()

    content = html_file.read_text(encoding="utf-8")
    assert "<!DOCTYPE html>" in content
