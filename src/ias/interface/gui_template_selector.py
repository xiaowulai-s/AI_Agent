"""需求模板选择对话框。

为 GUI 提供可视化模板选择界面。
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
from ias.knowledge.requirement_templates import (
    RequirementTemplate,
    RequirementTemplateLibrary,
)


class TemplatePreviewWidget(QWidget):
    """模板预览组件。"""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        # 标题
        self.title_label = QLabel("模板详情")
        self.title_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(self.title_label)

        # 分类
        self.category_label = QLabel()
        self.category_label.setStyleSheet("color: gray;")
        layout.addWidget(self.category_label)

        # 描述
        self.description_label = QLabel()
        self.description_label.setWordWrap(True)
        layout.addWidget(self.description_label)

        # 示例
        example_group = QGroupBox("示例")
        example_layout = QVBoxLayout(example_group)
        self.example_text = QTextEdit()
        self.example_text.setReadOnly(True)
        self.example_text.setMaximumHeight(80)
        example_layout.addWidget(self.example_text)
        layout.addWidget(example_group)

        # 标签
        self.tags_label = QLabel()
        self.tags_label.setWordWrap(True)
        self.tags_label.setStyleSheet("color: #0066cc;")
        layout.addWidget(self.tags_label)

        layout.addStretch()

    def update_preview(self, template: RequirementTemplate) -> None:
        """更新预览内容。"""
        self.title_label.setText(template.name)
        self.category_label.setText(f"📁 {template.category}")
        self.description_label.setText(template.description)
        self.example_text.setText(template.example)
        self.tags_label.setText("🏷️ " + ", ".join(template.tags))


class TemplateSelectDialog(QDialog):
    """模板选择对话框。

    Signal:
        template_selected: 用户选择了模板 (template_id: str, requirement_text: str)
    """

    template_selected = Signal(str, str)  # template_id, requirement_text

    def __init__(
        self,
        library: RequirementTemplateLibrary,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._library = library
        self._selected_template: RequirementTemplate | None = None
        self.setWindowTitle("选择需求模板")
        self.resize(800, 600)
        self._setup_ui()
        self._load_categories()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        # 搜索框
        search_layout = QHBoxLayout()
        search_label = QLabel("🔍 搜索:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入关键词搜索模板...")
        self.search_input.textChanged.connect(self._on_search)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)

        # 分类筛选
        category_layout = QHBoxLayout()
        category_label = QLabel("分类:")
        self.category_combo = QComboBox()
        self.category_combo.currentTextChanged.connect(self._on_category_changed)
        category_layout.addWidget(category_label)
        category_layout.addWidget(self.category_combo)
        category_layout.addStretch()
        layout.addLayout(category_layout)

        # 分割器：左侧模板列表，右侧预览
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # 左侧：模板列表
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)

        self.template_list = QListWidget()
        self.template_list.itemClicked.connect(self._on_template_selected)
        left_layout.addWidget(self.template_list)

        splitter.addWidget(left_widget)

        # 右侧：预览
        self.preview_widget = TemplatePreviewWidget()
        splitter.addWidget(self.preview_widget)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        layout.addWidget(splitter)

        # 底部按钮
        button_layout = QHBoxLayout()

        self.use_template_btn = QPushButton("使用此模板")
        self.use_template_btn.setEnabled(False)
        self.use_template_btn.clicked.connect(self._on_use_template)
        button_layout.addWidget(self.use_template_btn)

        button_layout.addStretch()

        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        layout.addLayout(button_layout)

    def _load_categories(self) -> None:
        """加载分类列表。"""
        self.category_combo.clear()
        self.category_combo.addItem("全部分类")
        for category in self._library.get_categories():
            self.category_combo.addItem(category)

    def _on_category_changed(self, category: str) -> None:
        """分类筛选变化。"""
        self._filter_templates()

    def _on_search(self, keyword: str) -> None:
        """搜索关键词变化。"""
        self._filter_templates()

    def _filter_templates(self) -> None:
        """根据分类和关键词筛选模板。"""
        keyword = self.search_input.text().strip()
        category = self.category_combo.currentText()

        # 筛选模板
        if category == "全部分类":
            templates = self._library.list_templates()
        else:
            templates = self._library.list_templates(category=category)

        if keyword:
            templates = self._library.search_templates(keyword)

        # 更新列表
        self.template_list.clear()
        for template in templates:
            item = QListWidgetItem(f"{template.name} ({template.category})")
            item.setData(Qt.ItemDataRole.UserRole, template.id)
            self.template_list.addItem(item)

    def _on_template_selected(self, item: QListWidgetItem) -> None:
        """模板被选中。"""
        template_id = item.data(Qt.ItemDataRole.UserRole)
        template = self._library.get_template(template_id)

        if template:
            self._selected_template = template
            self.preview_widget.update_preview(template)
            self.use_template_btn.setEnabled(True)

    def _on_use_template(self) -> None:
        """用户点击"使用此模板"。"""
        if not self._selected_template:
            return

        # 生成需求文本
        requirement_text = self._library.generate_requirement_text(
            self._selected_template.id
        )

        if requirement_text:
            self.template_selected.emit(
                self._selected_template.id,
                requirement_text,
            )
            self.accept()
