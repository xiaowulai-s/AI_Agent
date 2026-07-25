"""GUI 组件单元测试 —— headless 模式。

需要在导入 PySide6 前设置 QT_QPA_PLATFORM=offscreen。
"""

from __future__ import annotations

import os
from unittest.mock import patch

# 必须在导入 PySide6 之前设置
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

from ias.interface.gui import MainWindow
from ias.interface.gui_settings import SettingsDialog
from ias.interface.gui_widgets import CodeViewer, FileTreePanel, LogPanel


@pytest.fixture(scope="module")
def qapp():
    """单例 QApplication，整个模块共享。"""
    app = QApplication.instance() or QApplication([])
    yield app
    app.processEvents()


class TestLogPanel:
    def test_append_and_read(self, qapp):
        panel = LogPanel()
        panel._append("[INFO] test message")
        assert "test message" in panel.toPlainText()

    def test_readonly(self, qapp):
        panel = LogPanel()
        assert panel.isReadOnly()


class TestFileTreePanel:
    def test_load_workspace(self, qapp, tmp_path):
        (tmp_path / "main.py").write_text("print('hi')", encoding="utf-8")
        (tmp_path / "config").mkdir()
        (tmp_path / "config" / "app.yaml").write_text("app: test", encoding="utf-8")

        panel = FileTreePanel()
        panel.load_workspace(tmp_path)

        assert panel.topLevelItemCount() == 1
        root = panel.topLevelItem(0)
        assert root is not None
        assert root.childCount() >= 2  # main.py + config/

    def test_load_nonexistent(self, qapp, tmp_path):
        panel = FileTreePanel()
        panel.load_workspace(tmp_path / "nonexistent")
        assert panel.topLevelItemCount() == 0

    def test_file_click_signal(self, qapp, tmp_path):
        (tmp_path / "hello.py").write_text("print('hello')", encoding="utf-8")
        panel = FileTreePanel()
        panel.load_workspace(tmp_path)

        received: list[tuple[str, str]] = []
        panel.file_selected.connect(lambda p, c: received.append((p, c)))

        root = panel.topLevelItem(0)
        # 找到 hello.py 子项
        for i in range(root.childCount()):
            child = root.child(i)
            if child.text(0) == "hello.py":
                panel.on_item_clicked(child, 0)
                break

        assert len(received) == 1
        assert "hello" in received[0][1]


class TestCodeViewer:
    def test_show_content(self, qapp):
        viewer = CodeViewer()
        viewer.show_content("test.py", "def foo():\n    return 42")
        assert "def foo" in viewer.toPlainText()
        assert viewer.current_path == "test.py"

    def test_readonly(self, qapp):
        viewer = CodeViewer()
        assert viewer.isReadOnly()


class TestSettingsDialog:
    def test_load_provider_config(self, qapp):
        dlg = SettingsDialog()
        assert dlg.default_combo.currentText() == "stepfun"
        assert dlg.timeout_spin.value() == 120  # config/provider.yaml 中设置的 timeout_seconds
        assert "stepfun" in dlg.chain_edit.text()

    def test_provider_fields_populated(self, qapp):
        dlg = SettingsDialog()
        assert dlg.stepfun_base_url.text() != ""
        assert dlg.stepfun_model.text() != ""
        assert dlg.qwen_base_url.text() != ""


class TestMainWindow:
    def test_create_window(self, qapp):
        window = MainWindow()
        assert window.windowTitle() == "Industrial AI Agent Studio"
        assert window.chat_panel is not None
        assert window.run_btn is not None
        assert window.offline_check.isChecked() is True
        window.close()

    def test_run_without_requirement_shows_warning(self, qapp):
        window = MainWindow()
        # 清空聊天面板（模拟无需求）
        window.chat_panel.clear_conversation()
        with patch("PySide6.QtWidgets.QMessageBox.warning") as mock_warn:
            window._run_generation()
            mock_warn.assert_called_once()
        window.close()

    def test_workspace_edit_default(self, qapp):
        window = MainWindow()
        assert window.workspace_edit.text() != ""
        window.close()
