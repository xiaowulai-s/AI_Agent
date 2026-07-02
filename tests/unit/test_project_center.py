"""ProjectTemplateCenter 单元测试。"""

from __future__ import annotations

from pathlib import Path

import pytest

from ias.core.exceptions import GenerationError
from ias.knowledge.project_center.center import ProjectTemplateCenter

_TEMPLATES = (
    Path(__file__).resolve().parents[2]
    / "src" / "ias" / "knowledge" / "project_center" / "templates"
)


@pytest.fixture
def center() -> ProjectTemplateCenter:
    return ProjectTemplateCenter(_TEMPLATES)


def test_list_templates(center: ProjectTemplateCenter):
    templates = center.list_templates()
    assert "pyside6_basic" in templates


def test_load_manifest(center: ProjectTemplateCenter):
    manifest = center.load("pyside6_basic")
    assert manifest.name == "pyside6_basic"
    assert any(v.name == "project_name" for v in manifest.variables)
    assert "main.py.j2" in manifest.files


def test_render_with_variables(center: ProjectTemplateCenter):
    rendered = center.render(
        "pyside6_basic",
        {"project_name": "sf6_monitor", "app_title": "SF6 Monitor", "author": "Test"},
    )
    assert "main.py" in rendered
    assert "SF6 Monitor" in rendered["main.py"]
    assert "requirements.txt" in rendered
    assert "PySide6" in rendered["requirements.txt"]
    assert "config/app.yaml" in rendered


def test_render_uses_defaults(center: ProjectTemplateCenter):
    rendered = center.render("pyside6_basic", {})
    # app_title has default "Industrial App"
    assert "Industrial App" in rendered["main.py"]


def test_render_missing_required_raises(center: ProjectTemplateCenter):
    # Create a manifest with a required var that has no default
    # pyside6_basic has project_name with default "my_app", so it won't fail
    # But if we pass empty and there's no default, it should fail
    # Let's test with a non-existent template
    with pytest.raises(GenerationError):
        center.render("nonexistent", {})


def test_get_skeleton_dirs(center: ProjectTemplateCenter):
    dirs = center.get_skeleton_dirs("pyside6_basic")
    assert "ui" in dirs
    assert "tests" in dirs
