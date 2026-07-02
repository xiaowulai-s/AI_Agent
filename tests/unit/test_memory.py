"""Memory 层单元测试。"""

from __future__ import annotations

import pytest

from ias.memory.long_term import LongTermMemory
from ias.memory.project import ProjectMemory
from ias.memory.short_term import ShortTermMemory
from ias.memory.store import MemoryStore
from ias.repository.sqlite import get_connection


@pytest.fixture
def conn():
    return get_connection(":memory:")


def test_short_term_set_get():
    m = ShortTermMemory()
    m.set("k", "v")
    assert m.get("k") == "v"
    assert m.has("k")
    assert "k" in m.keys()
    assert m.get("missing", "d") == "d"


def test_short_term_pop_and_clear():
    m = ShortTermMemory()
    m.set("a", 1)
    assert m.pop("a") == 1
    assert not m.has("a")
    m.set("b", 2)
    m.clear()
    assert m.keys() == []


def test_project_memory_artifacts(conn):
    pm = ProjectMemory(conn)
    pm.add_artifact("proj", "main.py", "file")
    pm.add_artifact("proj", "README.md", "doc")
    arts = pm.list_artifacts("proj")
    assert len(arts) == 2
    assert arts[0]["path"] == "main.py"


def test_project_memory_snapshots(conn):
    pm = ProjectMemory(conn)
    rev1 = pm.save_snapshot("proj", {"files": ["a"]})
    rev2 = pm.save_snapshot("proj", {"files": ["a", "b"]})
    assert rev1 == 1 and rev2 == 2
    snaps = pm.list_snapshots("proj")
    assert len(snaps) == 2
    assert pm.load_snapshot("proj", 1) == {"files": ["a"]}


def test_long_term_save_load(conn):
    lt = LongTermMemory(conn)
    lt.save("habits", "ui_style", {"theme": "dark"})
    assert lt.load("habits", "ui_style") == {"theme": "dark"}
    assert lt.load("habits", "missing") is None
    assert "ui_style" in lt.list_keys("habits")


def test_memory_store_defaults():
    store = MemoryStore()
    assert store.short is not None
    assert store.project is None
    assert store.long is None


def test_memory_store_with_deps(conn):
    store = MemoryStore(project=ProjectMemory(conn), long_term=LongTermMemory(conn))
    assert store.project is not None
    assert store.long is not None
    store.short.set("ctx", "task1")
    assert store.short.get("ctx") == "task1"
