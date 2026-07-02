"""通用工具函数。"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from pathlib import Path


def new_id(prefix: str = "") -> str:
    """生成短唯一 id。格式: {prefix}-{8位hex} 或 {8位hex}。"""
    short = uuid.uuid4().hex[:8]
    return f"{prefix}-{short}" if prefix else short


def now_iso() -> str:
    """当前 UTC 时间 ISO8601 字符串。"""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def project_root() -> Path:
    """定位项目根目录（含 pyproject.toml 的目录）。

    从本文件向上查找，找到 pyproject.toml 即返回。
    """
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "pyproject.toml").exists():
            return parent
    return here.parents[3]


def ensure_dir(path: str | Path) -> Path:
    """确保目录存在，不存在则创建。返回 Path 对象。"""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p
