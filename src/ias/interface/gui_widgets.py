"""GUI 组件 —— 日志面板、文件树、代码查看器。

所有自定义 widget 集中在此模块，方便主窗口引用。
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import (
    QColor,
    QFont,
    QSyntaxHighlighter,
    QTextCharFormat,
    QTextCursor,
)
from PySide6.QtWidgets import (
    QPlainTextEdit,
    QTreeWidget,
    QTreeWidgetItem,
)

logger = logging.getLogger(__name__)


class LogPanel(QPlainTextEdit):
    """只读日志面板，支持 append_log 信号驱动追加。"""

    append_signal = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.setReadOnly(True)
        self.setMaximumBlockCount(5000)
        font = QFont("Consolas", 9)
        if not font.exactMatch():
            font = QFont("Courier New", 9)
        self.setFont(font)
        self._handler = _LogHandler(self)
        self._handler.setLevel(logging.INFO)
        self._handler.setFormatter(
            logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s",
                              datefmt="%H:%M:%S")
        )
        self.append_signal.connect(self._append)

    def _append(self, msg: str) -> None:
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(msg + "\n")
        self.setTextCursor(cursor)
        sb = self.verticalScrollBar()
        sb.setValue(sb.maximum())

    def attach_logger(self, name: str = "ias") -> None:
        logging.getLogger(name).addHandler(self._handler)

    def detach_logger(self, name: str = "ias") -> None:
        logging.getLogger(name).removeHandler(self._handler)


class _LogHandler(logging.Handler):
    def __init__(self, panel: LogPanel) -> None:
        super().__init__()
        self._panel = panel

    def emit(self, record: logging.LogRecord) -> None:
        msg = self.format(record)
        try:
            self._panel.append_signal.emit(msg)
        except RuntimeError:
            # Signal source 已被 Qt 删除，移除自身
            logging.getLogger().removeHandler(self)


class FileTreePanel(QTreeWidget):
    """文件树面板，展示生成项目结构。点击文件触发 file_selected 信号。"""

    file_selected = Signal(str, str)  # (relative_path, content)

    def __init__(self) -> None:
        super().__init__()
        self.setHeaderLabel("项目文件")
        self.setColumnCount(1)

    def load_workspace(self, workspace: Path) -> None:
        """加载 workspace 目录树。"""
        self.clear()
        if not workspace.exists():
            return
        root_item = QTreeWidgetItem([workspace.name])
        root_item.setData(0, Qt.ItemDataRole.UserRole, str(workspace))
        root_item.setIcon(0, self.style().standardIcon(
            self.style().StandardPixmap.SP_DirIcon
        ))
        self.addTopLevelItem(root_item)
        self._add_dir_children(root_item, workspace, workspace)
        root_item.setExpanded(True)

    def _add_dir_children(
        self, parent: QTreeWidgetItem, dir_path: Path, root: Path
    ) -> None:
        try:
            entries = sorted(dir_path.iterdir(), key=lambda p: (not p.is_dir(), p.name))
        except PermissionError:
            return
        for entry in entries:
            if entry.name.startswith(".") or entry.name in {"__pycache__", ".venv"}:
                continue
            item = QTreeWidgetItem([entry.name])
            item.setData(0, Qt.ItemDataRole.UserRole, str(entry))
            if entry.is_dir():
                item.setIcon(0, self.style().standardIcon(
                    self.style().StandardPixmap.SP_DirIcon
                ))
                parent.addChild(item)
                self._add_dir_children(item, entry, root)
            else:
                item.setIcon(0, self.style().standardIcon(
                    self.style().StandardPixmap.SP_FileIcon
                ))
                parent.addChild(item)

    def on_item_clicked(self, item: QTreeWidgetItem, _column: int) -> None:
        path_str = item.data(0, Qt.ItemDataRole.UserRole)
        if not path_str:
            return
        path = Path(path_str)
        if path.is_file():
            try:
                content = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                content = "(二进制文件或无法读取)"
            self.file_selected.emit(path_str, content)


class CodeViewer(QPlainTextEdit):
    """代码查看器，带 Python 语法高亮。"""

    def __init__(self) -> None:
        super().__init__()
        self.setReadOnly(True)
        font = QFont("Consolas", 10)
        if not font.exactMatch():
            font = QFont("Courier New", 10)
        self.setFont(font)
        self._highlighter = _PythonHighlighter(self.document())
        self._current_path: str | None = None

    def show_content(self, path: str, content: str) -> None:
        self._current_path = path
        self.setPlainText(content)

    @property
    def current_path(self) -> str | None:
        return self._current_path


class _PythonHighlighter(QSyntaxHighlighter):
    """简易 Python 语法高亮。"""

    def __init__(self, parent: object) -> None:
        super().__init__(parent)
        self._rules: list[tuple[re.Pattern[str], QTextCharFormat]] = []

        kw_fmt = QTextCharFormat()
        kw_fmt.setForeground(QColor("#569cd6"))
        kw_fmt.setFontWeight(QFont.Weight.Bold)
        keywords = [
            "def", "class", "import", "from", "return", "if", "elif", "else",
            "for", "while", "try", "except", "finally", "with", "as", "async",
            "await", "yield", "lambda", "pass", "break", "continue", "raise",
            "global", "nonlocal", "assert", "del", "in", "is", "not", "and",
            "or", "None", "True", "False", "self",
        ]
        for kw in keywords:
            self._rules.append((re.compile(rf"\b{kw}\b"), kw_fmt))

        str_fmt = QTextCharFormat()
        str_fmt.setForeground(QColor("#ce9178"))
        self._rules.append((re.compile(r'"[^"\\]*(?:\\.[^"\\]*)*"'), str_fmt))
        self._rules.append((re.compile(r"'[^'\\]*(?:\\.[^'\\]*)*'"), str_fmt))

        comment_fmt = QTextCharFormat()
        comment_fmt.setForeground(QColor("#6a9955"))
        comment_fmt.setFontItalic(True)
        self._rules.append((re.compile(r"#[^\n]*"), comment_fmt))

        func_fmt = QTextCharFormat()
        func_fmt.setForeground(QColor("#dcdcaa"))
        self._rules.append((re.compile(r"\b[a-z_]\w*(?=\()"), func_fmt))

        num_fmt = QTextCharFormat()
        num_fmt.setForeground(QColor("#b5cea8"))
        self._rules.append((re.compile(r"\b\d+\.?\d*\b"), num_fmt))

    def highlightBlock(self, text: str) -> None:
        for pattern, fmt in self._rules:
            for match in pattern.finditer(text):
                start = match.start()
                length = match.end() - start
                self.setFormat(start, length, fmt)
