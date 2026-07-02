"""MockProvider —— 离线确定性 Provider。

不发起任何网络请求，返回固定结构化输出。这是 Phase1 在无网络/无 API Key
环境下跑通"需求→规划→生成"闭环的关键护城河。

默认 JSON 响应是一个合法的 TaskTree（供 Planner 解析），可通过构造参数覆盖。
Token 用量按字符数粗略估算（≈4 字符/token），仅用于统计展示。
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Any

from ias.providers.base import LLMProvider
from ias.providers.messages import ChatMessage, LLMResponse, TokenUsage

DEFAULT_TASK_TREE: dict[str, Any] = {
    "tasks": [
        {
            "id": "t1",
            "title": "创建项目骨架",
            "description": "生成 PySide6 工程目录结构与 manifest",
            "agent": "generator",
            "dependencies": [],
        },
        {
            "id": "t2",
            "title": "生成 Modbus 协议解析器",
            "description": "依据 modbus_tcp 协议规格生成 parser.py 与 CRC 校验",
            "agent": "protocol",
            "dependencies": ["t1"],
        },
        {
            "id": "t3",
            "title": "生成主程序与配置",
            "description": "渲染 main.py、requirements.txt、README.md",
            "agent": "ui",
            "dependencies": ["t1"],
        },
        {
            "id": "t4",
            "title": "落盘项目",
            "description": "将产物写入 workspace 目录",
            "agent": "generator",
            "dependencies": ["t2", "t3"],
        },
    ]
}

DEFAULT_ARCHITECT_VARS: dict[str, Any] = {
    "project_name": "sf6_monitor",
    "template": "pyside6_basic",
    "app_title": "SF6 在线监测系统",
    "author": "IAS",
    "use_modbus": True,
    "description": "支持 Modbus TCP 的 SF6 在线监测软件",
    "main_py_code": None,  # Mock 模式不生成完整代码
}


def _estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


class MockProvider(LLMProvider):
    name = "mock"
    default_model = "mock-1.0"

    def __init__(self, json_response: dict[str, Any] | None = None) -> None:
        self._json = json_response
        self._custom = json_response is not None

    async def chat(
        self,
        messages: list[ChatMessage],
        *,
        model: str | None = None,
        temperature: float = 0.2,
        response_format: str = "text",
        **kwargs: Any,
    ) -> LLMResponse:
        if response_format == "json":
            if self._custom:
                payload = self._json
            else:
                last = messages[-1].content if messages else ""
                if "项目变量" in last:
                    payload = DEFAULT_ARCHITECT_VARS
                else:
                    payload = DEFAULT_TASK_TREE
            content = json.dumps(payload, ensure_ascii=False)
        else:
            last = messages[-1].content if messages else ""
            # 检测是否请求生成代码
            if "生成完整的" in last or "生成 main.py" in last or "architect_code" in last:
                # 返回占位符代码
                content = '''"""{{ app_title }} —— 由 IAS 自动生成的 PySide6 工程。"""

import sys

from PySide6.QtWidgets import QApplication, QLabel, QMainWindow


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("{{ app_title }}")
        self.resize(800, 600)
        label = QLabel("{{ app_title }}", self)
        self.setCentralWidget(label)


def main() -> None:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()'''
            else:
                content = f"[Mock] 已处理需求: {last[:80]}"

        prompt_tokens = sum(_estimate_tokens(m.content) for m in messages)
        completion_tokens = _estimate_tokens(content)
        return LLMResponse(
            content=content,
            usage=TokenUsage(
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=prompt_tokens + completion_tokens,
            ),
            model=model or self.default_model,
            finish_reason="stop",
        )

    async def stream(
        self,
        messages: list[ChatMessage],
        *,
        model: str | None = None,
        temperature: float = 0.2,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        content = f"[Mock] 流式响应: {messages[-1].content[:50]}" if messages else "[Mock] 空"
        for word in content.split():
            yield word + " "

    async def embed(self, texts: list[str]) -> list[list[float]]:
        return [[0.0] * 8 for _ in texts]
