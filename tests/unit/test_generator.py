"""ProjectGenerator 单元测试。"""

from __future__ import annotations

from pathlib import Path

import pytest

from ias.generator.generator import ProjectGenerator
from ias.knowledge.project_center.center import ProjectTemplateCenter
from ias.knowledge.protocol_center.center import ProtocolCenter

_TEMPLATES = (
    Path(__file__).resolve().parents[2]
    / "src" / "ias" / "knowledge" / "project_center" / "templates"
)
_SPECS = (
    Path(__file__).resolve().parents[2]
    / "src" / "ias" / "knowledge" / "protocol_center" / "specs"
)


@pytest.fixture
def generator() -> ProjectGenerator:
    return ProjectGenerator(
        templates=ProjectTemplateCenter(_TEMPLATES),
        protocols=ProtocolCenter(_SPECS),
    )


@pytest.fixture
def variables() -> dict[str, str]:
    return {
        "project_name": "sf6_monitor",
        "template": "pyside6_basic",
        "app_title": "SF6 Monitor",
        "author": "IAS",
    }


def test_generate_basic_template(generator: ProjectGenerator, variables, tmp_path):
    artifacts = generator.generate(variables, tmp_path)
    assert "main.py" in artifacts
    assert "requirements.txt" in artifacts
    assert "README.md" in artifacts
    assert "config/app.yaml" in artifacts


def test_generate_creates_skeleton_dirs(generator: ProjectGenerator, variables, tmp_path):
    generator.generate(variables, tmp_path)
    for d in ("ui", "services", "config", "tests"):
        assert (tmp_path / d).is_dir(), f"skeleton dir missing: {d}"


def test_generate_with_modbus(generator: ProjectGenerator, variables, tmp_path):
    artifacts = generator.generate(variables, tmp_path, use_modbus=True)
    assert "protocol/parser.py" in artifacts
    assert (tmp_path / "protocol" / "parser.py").exists()


def test_generate_without_modbus(generator: ProjectGenerator, variables, tmp_path):
    artifacts = generator.generate(variables, tmp_path, use_modbus=False)
    assert "protocol/parser.py" not in artifacts
    assert not (tmp_path / "protocol").exists()


def test_generate_artifacts_list_complete(generator: ProjectGenerator, variables, tmp_path):
    artifacts = generator.generate(variables, tmp_path, use_modbus=True)
    assert len(artifacts) >= 5  # 4 template files + parser
    for a in artifacts:
        assert (tmp_path / a).exists(), f"artifact not on disk: {a}"


def test_generate_content_has_project_name(generator: ProjectGenerator, variables, tmp_path):
    generator.generate(variables, tmp_path)
    main_py = (tmp_path / "main.py").read_text(encoding="utf-8")
    assert "sf6_monitor" in main_py or "SF6 Monitor" in main_py
