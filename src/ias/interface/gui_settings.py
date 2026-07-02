"""设置对话框 —— Provider 配置、模板浏览、协议浏览。

所有设置均可在此对话框中可视化编辑，保存时写入 config/provider.yaml。
"""

from __future__ import annotations

import logging

import yaml
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPlainTextEdit,
    QSpinBox,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from ias.core.utils import project_root

logger = logging.getLogger(__name__)


class SettingsDialog(QDialog):
    """设置对话框，包含三个 Tab：Provider / 模板 / 协议。"""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("IAS 设置")
        self.setMinimumSize(640, 520)
        self._root = project_root()
        self._provider_yaml = self._root / "config" / "provider.yaml"
        self._provider_data: dict = {}
        self._setup_ui()
        self._load_provider_config()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        tabs = QTabWidget()
        tabs.addTab(self._build_provider_tab(), "Provider 配置")
        tabs.addTab(self._build_templates_tab(), "项目模板")
        tabs.addTab(self._build_protocols_tab(), "协议规格")
        layout.addWidget(tabs)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _build_provider_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)

        chain_group = QGroupBox("降级链配置")
        chain_layout = QFormLayout(chain_group)
        self.default_combo = QComboBox()
        self.default_combo.addItems(["stepfun", "qwen", "openai", "ollama", "mock"])
        chain_layout.addRow("默认 Provider:", self.default_combo)

        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(5, 600)
        self.timeout_spin.setSuffix(" 秒")
        chain_layout.addRow("调用超时:", self.timeout_spin)

        self.chain_edit = QLineEdit()
        self.chain_edit.setPlaceholderText("stepfun,qwen,openai,ollama,mock")
        chain_layout.addRow("降级链 (逗号分隔):", self.chain_edit)
        layout.addWidget(chain_group)

        providers_group = QGroupBox("各 Provider 连接配置")
        providers_layout = QVBoxLayout(providers_group)

        for name in ["stepfun", "qwen", "openai", "ollama"]:
            group = QGroupBox(name)
            form = QFormLayout(group)
            base_url_edit = QLineEdit()
            model_edit = QLineEdit()
            api_key_env_edit = QLineEdit()
            form.addRow("Base URL:", base_url_edit)
            form.addRow("Model:", model_edit)
            form.addRow("API Key 环境变量:", api_key_env_edit)
            providers_layout.addWidget(group)
            setattr(self, f"{name}_base_url", base_url_edit)
            setattr(self, f"{name}_model", model_edit)
            setattr(self, f"{name}_api_key_env", api_key_env_edit)

        layout.addWidget(providers_group)
        return tab

    def _build_templates_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)

        from ias.knowledge.project_center.center import ProjectTemplateCenter

        templates_dir = self._root / "src" / "ias" / "knowledge" / "project_center" / "templates"
        center = ProjectTemplateCenter(templates_dir)
        templates = center.list_templates()

        list_widget = QListWidget()
        for name in templates:
            list_widget.addItem(name)
        layout.addWidget(QLabel(f"可用模板 ({len(templates)}):"))
        layout.addWidget(list_widget)

        self.template_detail = QPlainTextEdit()
        self.template_detail.setReadOnly(True)
        layout.addWidget(QLabel("模板详情:"))
        layout.addWidget(self.template_detail)

        def show_detail(item) -> None:
            name = item.text()
            try:
                manifest = center.load(name)
                if manifest:
                    self.template_detail.setPlainText(
                        f"名称: {manifest.name}\n"
                        f"版本: {manifest.version}\n"
                        f"描述: {manifest.description}\n"
                        f"变量: {[v.name for v in manifest.variables]}\n"
                        f"文件: {manifest.files}\n"
                        f"骨架目录: {manifest.skeleton_dirs}"
                    )
            except Exception as exc:
                self.template_detail.setPlainText(f"加载失败: {exc}")

        list_widget.currentItemChanged.connect(show_detail)
        return tab

    def _build_protocols_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)

        from ias.knowledge.protocol_center.center import ProtocolCenter

        specs_dir = self._root / "src" / "ias" / "knowledge" / "protocol_center" / "specs"
        center = ProtocolCenter(specs_dir)
        protocols = center.list_protocols()

        list_widget = QListWidget()
        for name in protocols:
            list_widget.addItem(name)
        layout.addWidget(QLabel(f"可用协议 ({len(protocols)}):"))
        layout.addWidget(list_widget)

        self.protocol_detail = QPlainTextEdit()
        self.protocol_detail.setReadOnly(True)
        layout.addWidget(QLabel("协议详情:"))
        layout.addWidget(self.protocol_detail)

        def show_detail(item) -> None:
            name = item.text()
            try:
                spec = center.load(name)
                if spec:
                    fields_info = "\n".join(
                        f"  - {f.name} (offset={f.offset}, len={f.length}, type={f.type})"
                        for f in spec.fields
                    )
                    crc_info = "无"
                    if spec.crc_config:
                        crc_info = (
                            f"algorithm={spec.crc_config.get('algorithm')}, "
                            f"polynomial={spec.crc_config.get('polynomial', 'N/A')}"
                        )
                    self.protocol_detail.setPlainText(
                        f"名称: {spec.name}\n"
                        f"版本: {spec.version}\n"
                        f"传输: {spec.transport}\n"
                        f"描述: {spec.description}\n"
                        f"字段:\n{fields_info}\n"
                        f"CRC: {crc_info}"
                    )
            except Exception as exc:
                self.protocol_detail.setPlainText(f"加载失败: {exc}")

        list_widget.currentItemChanged.connect(show_detail)
        return tab

    def _load_provider_config(self) -> None:
        if not self._provider_yaml.exists():
            logger.warning("provider.yaml not found at %s", self._provider_yaml)
            return
        self._provider_data = yaml.safe_load(
            self._provider_yaml.read_text(encoding="utf-8")
        ) or {}

        self.default_combo.setCurrentText(self._provider_data.get("default", "stepfun"))
        self.timeout_spin.setValue(self._provider_data.get("timeout_seconds", 60))

        chain = self._provider_data.get("fallback_chain", [])
        self.chain_edit.setText(",".join(chain))

        providers = self._provider_data.get("providers", {})
        for name in ["stepfun", "qwen", "openai", "ollama"]:
            cfg = providers.get(name, {})
            getattr(self, f"{name}_base_url").setText(cfg.get("base_url", ""))
            getattr(self, f"{name}_model").setText(cfg.get("model", ""))
            getattr(self, f"{name}_api_key_env").setText(cfg.get("api_key_env", ""))

    def _save(self) -> None:
        data = self._provider_data.copy()
        data["default"] = self.default_combo.currentText()
        data["timeout_seconds"] = self.timeout_spin.value()

        chain_text = self.chain_edit.text().strip()
        if chain_text:
            data["fallback_chain"] = [s.strip() for s in chain_text.split(",")]
        else:
            data["fallback_chain"] = ["mock"]

        providers = data.get("providers", {})
        for name in ["stepfun", "qwen", "openai", "ollama"]:
            if name not in providers:
                providers[name] = {}
            providers[name]["base_url"] = getattr(self, f"{name}_base_url").text()
            providers[name]["model"] = getattr(self, f"{name}_model").text()
            providers[name]["api_key_env"] = getattr(self, f"{name}_api_key_env").text()
        data["providers"] = providers

        try:
            self._provider_yaml.write_text(
                yaml.dump(data, default_flow_style=False, allow_unicode=True),
                encoding="utf-8",
            )
            logger.info("Provider config saved to %s", self._provider_yaml)
            self.accept()
        except OSError as exc:
            QMessageBox.critical(self, "保存失败", f"写入配置文件失败:\n{exc}")
