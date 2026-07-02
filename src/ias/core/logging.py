"""日志配置：dictConfig + TimedRotatingFileHandler 按天滚动。"""

from __future__ import annotations

import logging
import logging.config
from pathlib import Path
from typing import Any


def setup_logging(
    level: str = "INFO",
    log_dir: str | Path = "logs",
    console: bool = True,
    file_enabled: bool = True,
    backup_count: int = 14,
    when: str = "midnight",
    encoding: str = "utf-8",
) -> None:
    """配置根 logger。重复调用会重置已有 handler。"""
    handlers: dict[str, Any] = {}
    formatters = {
        "standard": {
            "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            "datefmt": "%Y-%m-%d %H:%M:%S",
        }
    }
    root_handlers: list[str] = []

    if console:
        handlers["console"] = {
            "class": "logging.StreamHandler",
            "formatter": "standard",
            "level": level,
        }
        root_handlers.append("console")

    if file_enabled:
        log_path = Path(log_dir)
        log_path.mkdir(parents=True, exist_ok=True)
        handlers["file"] = {
            "class": "logging.handlers.TimedRotatingFileHandler",
            "filename": str(log_path / "ias.log"),
            "when": when,
            "backupCount": backup_count,
            "formatter": "standard",
            "encoding": encoding,
            "level": level,
        }
        root_handlers.append("file")

    config: dict[str, Any] = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": formatters,
        "handlers": handlers,
        "root": {"handlers": root_handlers, "level": level},
    }
    logging.config.dictConfig(config)


def get_logger(name: str) -> logging.Logger:
    """获取带绑定的 logger（后续可扩展 structlog 风格）。"""
    return logging.getLogger(name)
