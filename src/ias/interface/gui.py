"""IAS GUI 主窗口 —— 完整版 IDE 界面。

布局:
  顶部: 需求输入 + 运行控制栏
  中心: 文件树 + 代码查看器 (QSplitter)
  底部: 日志面板
  多 Tab: 每个工作区一个 Tab

入口: ias gui
"""

from __future__ import annotations

import logging
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSplitter,
    QStatusBar,
    QTabWidget,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from ias.core.utils import project_root
from ias.interface.gui_settings import SettingsDialog
from ias.interface.gui_widgets import CodeViewer, FileTreePanel, LogPanel
from ias.interface.gui_worker import GenerationWorker
from ias.interface.gui_chat import ChatPanel

logger = logging.getLogger(__name__)


class WorkspaceTab(QWidget):
    """单个工作区 Tab：包含文件树 + 代码查看器。"""

    def __init__(self, workspace: Path) -> None:
        super().__init__()
        self.workspace = workspace
        self._setup_ui()
        self.load_workspace()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        splitter = QSplitter(Qt.Orientation.Horizontal)

        self.file_tree = FileTreePanel()
        self.file_tree.itemClicked.connect(self.file_tree.on_item_clicked)
        splitter.addWidget(self.file_tree)

        self.code_viewer = CodeViewer()
        self.file_tree.file_selected.connect(self.code_viewer.show_content)
        splitter.addWidget(self.code_viewer)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)
        layout.addWidget(splitter)

    def load_workspace(self) -> None:
        self.file_tree.load_workspace(self.workspace)


class MainWindow(QMainWindow):
    """IAS 主窗口。"""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Industrial AI Agent Studio")
        self.resize(1200, 800)
        self._root = project_root()
        self._worker: GenerationWorker | None = None
        self._setup_ui()
        self._setup_menu()
        self._setup_toolbar()
        self._setup_statusbar()
        self._log_panel.attach_logger("ias")

    def _setup_ui(self) -> None:
        central = QWidget()
        layout = QVBoxLayout(central)

        req_group = QWidget()
        req_layout = QVBoxLayout(req_group)
        req_layout.setContentsMargins(4, 4, 4, 4)

        req_label = QLabel("需求描述:")
        req_layout.addWidget(req_label)

        # 使用对话式输入面板
        self.chat_panel = ChatPanel()
        self.chat_panel.message_sent.connect(self._on_chat_message)
        req_layout.addWidget(self.chat_panel)

        ctrl_layout = QHBoxLayout()
        self.offline_check = QCheckBox("离线模式")
        self.offline_check.setChecked(True)
        self.offline_check.setToolTip("离线模式使用 MockProvider，无需 API Key")
        ctrl_layout.addWidget(self.offline_check)

        # 模型信息标签
        self.model_label = QLabel("模型: 加载中...")
        self.model_label.setToolTip("当前使用的 LLM 模型")
        ctrl_layout.addWidget(self.model_label)

        ctrl_layout.addWidget(QLabel("工作区:"))
        self.workspace_edit = QLineEdit(str(self._root / "workspace"))
        ctrl_layout.addWidget(self.workspace_edit)

        browse_btn = QPushButton("浏览...")
        browse_btn.clicked.connect(self._browse_workspace)
        ctrl_layout.addWidget(browse_btn)

        ctrl_layout.addStretch()

        self.run_btn = QPushButton("▶ 生成项目")
        self.run_btn.clicked.connect(self._run_generation)
        self.run_btn.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 20px; }")
        ctrl_layout.addWidget(self.run_btn)
        req_layout.addLayout(ctrl_layout)
        layout.addWidget(req_group)

        main_splitter = QSplitter(Qt.Orientation.Vertical)

        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.tabCloseRequested.connect(self._close_tab)
        main_splitter.addWidget(self.tab_widget)

        self._log_panel = LogPanel()
        self._log_panel.setMinimumHeight(150)
        main_splitter.addWidget(self._log_panel)

        main_splitter.setStretchFactor(0, 4)
        main_splitter.setStretchFactor(1, 1)
        layout.addWidget(main_splitter)

        self.setCentralWidget(central)

        # 更新模型信息
        self._update_model_info()

    def _setup_menu(self) -> None:
        menubar = self.menuBar()
        file_menu = menubar.addMenu("文件(&F)")

        new_action = QAction("新建工作区", self)
        new_action.setShortcut("Ctrl+N")
        new_action.triggered.connect(self._new_workspace)
        file_menu.addAction(new_action)

        open_action = QAction("打开目录...", self)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self._open_workspace)
        file_menu.addAction(open_action)

        file_menu.addSeparator()
        exit_action = QAction("退出", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        settings_menu = menubar.addMenu("设置(&S)")
        provider_action = QAction("Provider 配置...", self)
        provider_action.triggered.connect(self._open_settings)
        settings_menu.addAction(provider_action)

        help_menu = menubar.addMenu("帮助(&H)")
        about_action = QAction("关于", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _setup_toolbar(self) -> None:
        toolbar = QToolBar("主工具栏")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        run_action = QAction("▶ 运行", self)
        run_action.setShortcut("F5")
        run_action.triggered.connect(self._run_generation)
        toolbar.addAction(run_action)

        stop_action = QAction("■ 停止", self)
        stop_action.setShortcut("Shift+F5")
        stop_action.triggered.connect(self._stop_generation)
        toolbar.addAction(stop_action)

        toolbar.addSeparator()
        settings_action = QAction("⚙ 设置", self)
        settings_action.triggered.connect(self._open_settings)
        toolbar.addAction(settings_action)

    def _setup_statusbar(self) -> None:
        self._status = QStatusBar()
        self.setStatusBar(self._status)
        self._status.showMessage("就绪")

    def _update_model_info(self) -> None:
        """更新模型信息显示。"""
        try:
            from ias.core.config import ConfigCenter
            from ias.core.utils import project_root

            config = ConfigCenter(project_root() / "config")
            providers = config.get_section("provider")
            provider_name = providers.get("default", "unknown")
            provider_cfg = providers.get("providers", {}).get(provider_name, {})
            model = provider_cfg.get("model", "unknown")

            self.model_label.setText(f"模型: {provider_name} / {model}")
            self.model_label.setToolTip(
                f"Provider: {provider_name}\n"
                f"Model: {model}\n"
                f"Base URL: {provider_cfg.get('base_url', 'N/A')}"
            )
        except Exception as e:
            logger.error("Failed to update model info: %s", e)
            self.model_label.setText("模型: 未知")

    def _browse_workspace(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "选择工作区目录")
        if path:
            self.workspace_edit.setText(path)

    def _new_workspace(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "选择或创建工作区目录")
        if path:
            self.workspace_edit.setText(path)
            self._add_workspace_tab(Path(path))

    def _open_workspace(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "打开工作区目录")
        if path:
            self._add_workspace_tab(Path(path))

    def _add_workspace_tab(self, workspace: Path) -> None:
        tab = WorkspaceTab(workspace)
        self.tab_widget.addTab(tab, workspace.name)
        self.tab_widget.setCurrentWidget(tab)

    def _close_tab(self, index: int) -> None:
        self.tab_widget.removeTab(index)

    def _run_generation(self) -> None:
        # 从对话面板获取最后一条用户消息
        requirement = self.chat_panel.get_last_user_message()
        if not requirement:
            QMessageBox.warning(self, "提示", "请输入需求描述")
            return

        workspace = Path(self.workspace_edit.text().strip())
        workspace.mkdir(parents=True, exist_ok=True)

        # 检测是否是迭代修改
        existing_main_py = workspace / "main.py"
        is_iteration = existing_main_py.exists()

        # 如果是迭代修改，读取现有代码作为上下文
        if is_iteration:
            try:
                existing_code = existing_main_py.read_text(encoding="utf-8")
                # 在需求前添加现有代码上下文
                requirement = f"[现有代码修改请求]\n\n{existing_code}\n\n[修改要求]\n{requirement}"
                logger.info("检测到现有项目，添加到修改上下文 (%d 字符)", len(existing_code))
            except Exception as e:
                logger.warning("读取现有代码失败: %s", e)
                is_iteration = False

        offline = self.offline_check.isChecked()

        # 添加系统消息
        mode = "离线模式（Mock）" if offline else "在线模式（StepFun）"
        action = "修改项目" if is_iteration else "生成新项目"
        self.chat_panel.add_system_message(
            f"🚀 开始{action}...\n\n"
            f"需求：{requirement[:200]}{'...' if len(requirement) > 200 else ''}\n"
            f"工作区：{workspace}\n"
            f"模式：{mode}\n\n"
            f"请稍候，正在{'分析修改需求' if is_iteration else '分析需求和生成代码'}..."
        )

        self.run_btn.setEnabled(False)
        self.chat_panel.set_input_enabled(False)
        self._status.showMessage("生成中...")

        self._worker = GenerationWorker(
            runtime_factory=None,
            requirement=requirement,
            workspace=workspace,
            offline=offline,
        )
        self._worker.started.connect(self._on_started)
        self._worker.log_message.connect(self._on_log)
        self._worker.finished.connect(self._on_finished)
        self._worker.failed.connect(self._on_failed)
        self._worker.start()

    def _stop_generation(self) -> None:
        if self._worker and self._worker._thread and self._worker._thread.isRunning():
            self._worker._thread.terminate()
            self._status.showMessage("已终止")
            self.run_btn.setEnabled(True)

    def _on_started(self) -> None:
        self._status.showMessage("开始生成...")

    def _on_chat_message(self, message: str) -> None:
        """处理用户发送的聊天消息。

        Args:
            message: 用户消息内容。
        """
        # 可以在这里添加对话历史管理逻辑
        logger.info("用户消息: %s", message[:100])

    def _on_log(self, msg: str) -> None:
        """处理来自后台 Worker 的日志消息，并更新对话面板。"""
        # 更新状态栏 - 提取核心消息
        self._status.showMessage(msg.split(']')[-1].strip() if ']' in msg else msg)

        # 解析日志并添加到对话面板
        try:
            # 提取核心内容（去掉时间戳前缀）
            # 日志格式: "13:49:22 [INFO] ias.agents.builtin.master: MasterAgent 启动: ..."
            if '] ' in msg:
                core_msg = msg.split('] ', 1)[-1]
            elif '[' in msg:
                core_msg = msg.split('[', 1)[-1]
            else:
                core_msg = msg

            # MasterAgent 启动
            if 'MasterAgent 启动' in core_msg or 'MasterAgent start' in core_msg:
                requirement = core_msg.split(':', 1)[-1].strip() if ':' in core_msg else ''
                self.chat_panel.add_system_message(
                    f"🧠 **分析阶段**\n\n"
                    f"📋 需求：{requirement[:150]}{'...' if len(requirement) > 150 else ''}\n"
                    f"⏳ 正在分析需求并规划项目结构..."
                )

            # ArchitectAgent 开始
            elif 'Architect 开始生成完整代码' in core_msg or 'Architect start' in core_msg:
                project_name = core_msg.split(':', 1)[-1].strip() if ':' in core_msg else ''
                self.chat_panel.add_system_message(
                    f"🏗️ **架构设计阶段**\n\n"
                    f"📦 项目：{project_name}\n"
                    f"⏳ 正在设计项目结构和生成完整代码..."
                )

            # Architect 输出变量
            elif 'Architect 输出变量' in core_msg or 'Architect output' in core_msg:
                project_name = core_msg.split(':', 1)[-1].strip() if ':' in core_msg else ''
                self.chat_panel.add_system_message(
                    f"✅ **需求分析完成**\n\n"
                    f"📦 项目名称：{project_name}\n"
                    f"⏳ 正在生成完整代码..."
                )

            # Architect 代码生成完成
            elif 'Architect 代码生成完成' in core_msg or 'Architect code done' in core_msg:
                import re
                match = re.search(r'(\d+) 字符', core_msg)
                char_count = match.group(1) if match else '?'
                self.chat_panel.add_system_message(
                    f"✅ **代码生成完成**\n\n"
                    f"📊 代码大小：{int(char_count):,} 字符\n"
                    f"⏳ 正在写入文件..."
                )

            # MasterAgent 完成
            elif 'MasterAgent 完成' in core_msg or 'MasterAgent done' in core_msg:
                import re
                match = re.search(r'生成 (\d+) 个文件', core_msg)
                file_count = match.group(1) if match else '?'
                self.chat_panel.add_system_message(
                    f"🎉 **项目生成完成**\n\n"
                    f"📁 生成文件数：{file_count}\n"
                    f"✅ 你可以在左侧文件树查看代码"
                )

            # 检测到现有项目
            elif '检测到现有项目' in core_msg or 'existing project' in core_msg.lower():
                import re
                match = re.search(r'(\d+) 字符', core_msg)
                char_count = match.group(1) if match else '?'
                self.chat_panel.add_system_message(
                    f"🔄 **检测到现有项目**\n\n"
                    f"📊 现有代码：{int(char_count):,} 字符\n"
                    f"⏳ 正在读取代码并准备修改..."
                )

            # LLM 调用
            elif 'Calling invoke_llm' in core_msg or 'invoke_llm' in core_msg:
                if 'architect_code' in core_msg:
                    self.chat_panel.add_system_message(
                        f"🤖 **LLM 思考中**\n\n"
                        f"💭 正在分析需求并生成完整代码...\n"
                        f"⏳ 这可能需要 10-30 秒"
                    )

        except Exception as e:
            logger.debug("解析日志消息失败: %s", e)

        # 同时输出到日志面板（只显示重要的进度消息）
        if '] ' in msg:
            short_msg = msg.split('] ', 1)[-1]
            # 只有重要的进度消息才显示在日志面板
            if any(keyword in short_msg for keyword in [
                '开始', '完成', 'MasterAgent', 'Architect', 'Generator',
                '检测到', 'Calling invoke_llm', 'Code response', '输出变量'
            ]):
                self._log_panel.append(short_msg)

    def _on_finished(self, result: object) -> None:
        self.run_btn.setEnabled(True)
        self.chat_panel.set_input_enabled(True)
        ok = getattr(result, "ok", False)
        if ok:
            artifacts = getattr(result, "artifacts", [])
            workspace = Path(self.workspace_edit.text().strip())

            # 检测是新项目还是修改
            is_iteration = (workspace / "main.py").exists() and len(artifacts) > 0

            if is_iteration:
                # 检查是否真的有修改
                message = f"✅ 项目已更新！\n\n修改文件：\n"
            else:
                message = f"✅ 项目生成完成！\n\n已生成 {len(artifacts)} 个文件：\n"

            for artifact in artifacts:
                message += f"  • {artifact}\n"
            message += f"\n工作区：{workspace}\n\n{'你可以在左侧文件树中查看修改后的代码，或继续告诉我需要调整什么。' if is_iteration else '你可以在左侧文件树中查看代码，或告诉我需要修改什么。'}"
            self.chat_panel.add_system_message(message)

            self._status.showMessage(f"生成完成: {len(artifacts)} 个文件")
            self._add_workspace_tab(workspace)

            QMessageBox.information(
                self, "生成完成",
                f"成功生成 {len(artifacts)} 个文件:\n" + "\n".join(artifacts)
            )
        else:
            error = getattr(result, "error", "未知错误")
            self._status.showMessage(f"生成失败: {error}")

            # 添加系统回复
            self.chat_panel.add_system_message(
                f"❌ 生成失败：{error}\n\n"
                f"你可以告诉我哪里出了问题，或调整需求后重新生成。"
            )

            QMessageBox.warning(self, "生成失败", str(error))

    def _on_failed(self, error: str) -> None:
        self.run_btn.setEnabled(True)
        self.chat_panel.set_input_enabled(True)
        self._status.showMessage(f"异常: {error}")

        # 添加系统回复
        self.chat_panel.add_system_message(
            f"⚠️ 执行异常：{error}\n\n"
            f"请检查配置或网络连接，然后重试。"
        )

        QMessageBox.critical(self, "执行异常", error)

    def _open_settings(self) -> None:
        dialog = SettingsDialog(self)
        dialog.exec()

    def _show_about(self) -> None:
        QMessageBox.about(
            self, "关于 IAS",
            "<h3>Industrial AI Agent Studio</h3>"
            "<p>工业级 AI Agent 开发平台</p>"
            "<p>从自然语言需求生成可运行的工业上位机项目</p>"
            "<p>Version 0.1.0</p>"
        )

    def closeEvent(self, event: object) -> None:
        self._log_panel.detach_logger("ias")
        super().closeEvent(event)


def main() -> None:
    """GUI 入口: python -m ias gui 或 ias gui"""
    import sys

    app = QApplication(sys.argv)
    app.setApplicationName("IAS")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
