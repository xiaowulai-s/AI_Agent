"""通用枚举与类型定义。

放纯数据/类型，不含业务行为，供各层共享。
"""

from __future__ import annotations

from enum import Enum
from typing import Any


class AgentState(str, Enum):
    """Agent 生命周期状态。"""

    IDLE = "idle"
    PLANNING = "planning"
    EXECUTING = "executing"
    WAITING = "waiting"
    REVIEWING = "reviewing"
    FINISHED = "finished"
    ERROR = "error"


class Severity(str, Enum):
    """事件/日志级别。"""

    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


# JSON 兼容类型
JSON = dict[str, Any] | list[Any] | str | int | float | bool | None
