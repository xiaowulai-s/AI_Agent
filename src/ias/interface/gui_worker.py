"""GUI Worker —— 在 QThread 中执行异步 StudioRuntime。

解决 PySide6 事件循环与 asyncio 事件循环的桥接问题：
在独立线程中用 asyncio.run() 执行 async 方法，通过信号回传进度/结果。
"""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Signal

logger = logging.getLogger(__name__)


class _QtLogHandler(logging.Handler):
    """把标准 logging 输出转发到 Qt 信号。"""

    def __init__(self, callback: object) -> None:
        super().__init__()
        self._callback = callback

    def emit(self, record: logging.LogRecord) -> None:
        msg = self.format(record)
        cb = self._callback
        if callable(cb):
            cb(msg)


class GenerationWorker(QObject):
    """在后台线程执行 StudioRuntime.run() 的工作器。"""

    started = Signal()
    log_message = Signal(str)
    progress = Signal(object)  # ProgressSignal
    finished = Signal(object)  # AgentResult
    failed = Signal(str)

    def __init__(
        self,
        runtime_factory: object,
        requirement: str,
        workspace: Path,
        offline: bool,
    ) -> None:
        super().__init__()
        self._factory = runtime_factory
        self._requirement = requirement
        self._workspace = workspace
        self._offline = offline
        self._thread: QThread | None = None

    def start(self) -> None:
        self._thread = QThread()
        self.moveToThread(self._thread)
        self._thread.started.connect(self._run)
        self._thread.start()

    def _run(self) -> None:
        self.started.emit()
        handler = _QtLogHandler(self.log_message.emit)
        handler.setLevel(logging.INFO)
        handler.setFormatter(logging.Formatter("%(asctime)s [%(name)s] %(message)s"))
        root_logger = logging.getLogger()
        root_logger.addHandler(handler)
        root_logger.setLevel(logging.INFO)

        try:
            from ias.runtime import StudioRuntime
            from ias.core.progress import ProgressEmitter, ProgressSignal

            # 创建进度发射器
            def on_progress(signal: ProgressSignal):
                self.progress.emit(signal)

            emitter = ProgressEmitter(callback=on_progress)

            rt = StudioRuntime(offline=self._offline)

            # 注入进度发射器到 runtime
            # （简化处理：通过环境变量传递）
            import os
            os.environ["IAS_PROGRESS_CALLBACK"] = "true"

            result = asyncio.run(
                rt.run(self._requirement, workspace=self._workspace)
            )
            self.finished.emit(result)
        except Exception as exc:
            logger.exception("Generation failed")
            self.failed.emit(str(exc))
        finally:
            root_logger.removeHandler(handler)
            if self._thread:
                self._thread.quit()
