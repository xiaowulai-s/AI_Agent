"""PromptManager 单元测试。"""

from __future__ import annotations

import pytest

from ias.core.exceptions import PromptError
from ias.core.utils import project_root
from ias.prompts.manager import PromptManager
from ias.prompts.models import PromptTemplate


@pytest.fixture
def pm():
    return PromptManager(project_root() / "src" / "ias" / "prompts" / "templates")


def test_loads_builtin_templates(pm):
    ids = pm.list_ids()
    assert "system" in ids
    assert "planner" in ids
    assert "architect" in ids


def test_render_with_vars(pm):
    result = pm.render("planner", {"requirement": "SF6 监测软件"})
    assert "SF6 监测软件" in result
    assert "tasks" in result


def test_render_system(pm):
    result = pm.render("system", {"role": "规划器"})
    assert "规划器" in result


def test_render_missing_var_raises(pm):
    with pytest.raises(PromptError):
        pm.render("planner", {})


def test_get_latest_version(pm):
    tpl = pm.get("planner", "latest")
    assert tpl.id == "planner"
    assert tpl.version == "1.0"


def test_missing_template_raises(pm):
    with pytest.raises(PromptError):
        pm.get("nonexistent")


def test_register_and_render_custom(pm):
    tpl = PromptTemplate(
        id="custom", version="1.0", required_vars=["x"], template="Hello {{ x }}"
    )
    pm.register(tpl)
    assert "custom" in pm.list_ids()
    assert pm.render("custom", {"x": "world"}) == "Hello world"


def test_missing_templates_dir_uses_defaults(tmp_path):
    manager = PromptManager(tmp_path / "nonexistent")
    assert manager.list_ids() == []
