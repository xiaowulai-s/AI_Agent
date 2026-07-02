"""ConfigCenter —— 加载 + 校验 + 热更新。

加载 config/ 下所有 YAML：config.yaml 用强类型 AppConfig 校验，
其余文件（provider.yaml 等）以原始 dict 存储，由各模块自行用 pydantic 解析。
热更新基于 watchfiles，变更时重载并经 EventBus 广播 config.changed 事件；
校验失败则保留上一有效版本，绝不让坏配置生效。
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field, ValidationError

from ias.core.events import Event, EventBus
from ias.core.exceptions import ConfigError

logger = logging.getLogger(__name__)


class FileLoggingConfig(BaseModel):
    enabled: bool = True
    when: str = "midnight"
    backup_count: int = 14
    encoding: str = "utf-8"


class LoggingConfig(BaseModel):
    level: str = "INFO"
    console: bool = True
    file: FileLoggingConfig = Field(default_factory=FileLoggingConfig)


class PathsConfig(BaseModel):
    data_dir: str = "data"
    log_dir: str = "logs"
    workspace_dir: str = "workspace"
    config_dir: str = "config"


class AppSection(BaseModel):
    name: str = "Industrial AI Agent Studio"
    version: str = "0.1.0"
    offline: bool = False


class AppConfig(BaseModel):
    app: AppSection = Field(default_factory=AppSection)
    paths: PathsConfig = Field(default_factory=PathsConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)


class ConfigCenter:
    def __init__(self, config_dir: str | Path, bus: EventBus | None = None) -> None:
        self.config_dir = Path(config_dir)
        self.bus = bus
        self._config: AppConfig = AppConfig()
        self._raw: dict[str, dict] = {}
        self.load()

    def load(self) -> AppConfig:
        if not self.config_dir.exists():
            logger.warning("Config dir not found: %s, using defaults", self.config_dir)
            self._config = AppConfig()
            return self._config

        self._raw = {}
        for yml in self.config_dir.glob("*.yaml"):
            with open(yml, encoding="utf-8") as f:
                self._raw[yml.stem] = yaml.safe_load(f) or {}

        main = self._raw.get("config", {})
        try:
            self._config = AppConfig.model_validate(main)
        except ValidationError as e:
            raise ConfigError(f"Invalid config.yaml: {e}") from e

        logger.info("Config loaded from %s", self.config_dir)
        return self._config

    @property
    def config(self) -> AppConfig:
        return self._config

    def get_section(self, name: str) -> dict:
        """获取某个配置文件原始内容，如 'provider' -> provider.yaml。"""
        return self._raw.get(name, {})

    def get(self, dotted: str, default: Any = None) -> Any:
        """点号路径访问 config.yaml，如 'app.offline'。"""
        obj: Any = self._config.model_dump()
        for part in dotted.split("."):
            if isinstance(obj, dict) and part in obj:
                obj = obj[part]
            else:
                return default
        return obj

    async def start_watching(self) -> None:
        """监听 config 目录变更，重载并广播 config.changed 事件。

        watchfiles 缺失时静默降级（不阻断主流程）。
        """
        try:
            from watchfiles import awatch
        except ImportError:
            logger.warning("watchfiles 未安装，配置热更新不可用")
            return

        async for changes in awatch(str(self.config_dir)):
            logger.info("Config changed (%d files), reloading", len(changes))
            try:
                self.load()
                if self.bus:
                    await self.bus.publish(
                        Event(type="config.changed", data={"changes": len(changes)})
                    )
            except ConfigError as e:
                logger.error("Config reload failed, kept previous version: %s", e)
