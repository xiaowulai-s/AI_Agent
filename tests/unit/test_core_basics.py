"""result / utils 单元测试。"""

from __future__ import annotations

from ias.core.result import Err, Ok
from ias.core.utils import ensure_dir, new_id, now_iso, project_root


def test_ok():
    r = Ok(5)
    assert r.ok is True
    assert r.value == 5
    assert r.error is None


def test_err():
    r = Err("failed", code="E_X")
    assert r.ok is False
    assert r.value is None
    assert r.message == "failed"
    assert r.code == "E_X"


def test_new_id_unique_and_length():
    a = new_id()
    b = new_id()
    assert a != b
    assert len(a) == 8


def test_new_id_prefix():
    assert new_id("task").startswith("task-")


def test_now_iso_has_t():
    assert "T" in now_iso()


def test_project_root_has_pyproject():
    assert (project_root() / "pyproject.toml").exists()


def test_ensure_dir_creates_nested(tmp_path):
    p = ensure_dir(tmp_path / "a" / "b" / "c")
    assert p.exists() and p.is_dir()
