"""ProgressSignal —— 进度信号系统。

用于实时显示 LLM 生成进度。
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any

logger = logging.getLogger(__name__)


class ProgressType(Enum):
    """进度类型。"""
    STAGE_START = "stage_start"  # 阶段开始
    STAGE_COMPLETE = "stage_complete"  # 阶段完成
    LLM_CALL = "llm_call"  # LLM 调用
    LLM_THINKING = "llm_thinking"  # LLM 思考中
    LLM_TOKEN = "llm_token"  # LLM token（流式）
    LLM_COMPLETE = "llm_complete"  # LLM 完成
    FILE_WRITE = "file_write"  # 文件写入
    ERROR = "error"  # 错误
    INFO = "info"  # 普通信息


@dataclass
class ProgressSignal:
    """进度信号。"""
    type: ProgressType
    message: str
    timestamp: datetime = None
    data: dict[str, Any] | None = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


class ProgressEmitter:
    """进度发射器。

    用于在 Agent 执行过程中发射进度信号。
    """

    def __init__(self, callback: callable | None = None):
        self._callback = callback
        self._last_stage: str | None = None

    def emit(self, signal: ProgressSignal):
        """发射进度信号。"""
        if self._callback:
            try:
                self._callback(signal)
            except Exception as e:
                logger.warning("Progress callback failed: %s", e)

    def stage_start(self, stage: str, message: str = ""):
        """阶段开始。"""
        self._last_stage = stage
        self.emit(ProgressSignal(
            type=ProgressType.STAGE_START,
            message=message or f"开始 {stage}",
            data={"stage": stage}
        ))

    def stage_complete(self, stage: str, message: str = ""):
        """阶段完成。"""
        self.emit(ProgressSignal(
            type=ProgressType.STAGE_COMPLETE,
            message=message or f"{stage} 完成",
            data={"stage": stage}
        ))

    def llm_call(self, prompt_id: str, message: str = ""):
        """LLM 调用。"""
        self.emit(ProgressSignal(
            type=ProgressType.LLM_CALL,
            message=message or f"调用 LLM: {prompt_id}",
            data={"prompt_id": prompt_id}
        ))

    def llm_thinking(self, message: str = "LLM 思考中..."):
        """LLM 思考中。"""
        self.emit(ProgressSignal(
            type=ProgressType.LLM_THINKING,
            message=message
        ))

    def llm_token(self, token: str):
        """LLM token（流式）。"""
        self.emit(ProgressSignal(
            type=ProgressType.LLM_TOKEN,
            message=token,
            data={"token": token}
        ))

    def llm_complete(self, char_count: int = 0):
        """LLM 完成。"""
        self.emit(ProgressSignal(
            type=ProgressType.LLM_COMPLETE,
            message=f"LLM 响应完成 ({char_count:,} 字符)",
            data={"char_count": char_count}
        ))

    def file_write(self, filename: str):
        """文件写入。"""
        self.emit(ProgressSignal(
            type=ProgressType.FILE_WRITE,
            message=f"写入文件: {filename}",
            data={"filename": filename}
        ))

    def info(self, message: str):
        """普通信息。"""
        self.emit(ProgressSignal(
            type=ProgressType.INFO,
            message=message
        ))

    def error(self, message: str):
        """错误。"""
        self.emit(ProgressSignal(
            type=ProgressType.ERROR,
            message=message
        ))
