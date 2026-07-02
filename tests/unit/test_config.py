"""ConfigCenter 单元测试。"""

from __future__ import annotations

from ias.core.config import ConfigCenter
from ias.core.utils import project_root


def test_load_config_from_yaml():
    cc = ConfigCenter(project_root() / "config")
    assert cc.config.app.name == "Industrial AI Agent Studio"
    assert cc.config.app.offline is False
    assert cc.config.paths.workspace_dir == "workspace"
    assert cc.config.logging.level == "INFO"


def test_get_dotted_path():
    cc = ConfigCenter(project_root() / "config")
    assert cc.get("app.offline") is False
    assert cc.get("logging.level") == "INFO"
    assert cc.get("paths.data_dir") == "data"
    assert cc.get("nonexistent.path", "fallback") == "fallback"


def test_get_section_returns_raw():
    cc = ConfigCenter(project_root() / "config")
    section = cc.get_section("config")
    assert "app" in section
    assert section["app"]["name"] == "Industrial AI Agent Studio"


def test_missing_config_dir_uses_defaults(tmp_path):
    cc = ConfigCenter(tmp_path / "nonexistent")
    assert cc.config.app.name == "Industrial AI Agent Studio"
    assert cc.config.app.offline is False
