"""日志配置单元测试。"""

from __future__ import annotations

import logging

from ias.core.logging import get_logger, setup_logging


def test_setup_console_only(tmp_path):
    setup_logging(level="DEBUG", log_dir=str(tmp_path), console=True, file_enabled=False)
    log = get_logger("test.console")
    log.info("console message")
    assert log.getEffectiveLevel() <= logging.INFO


def test_setup_creates_log_file(tmp_path):
    setup_logging(level="INFO", log_dir=str(tmp_path), console=False, file_enabled=True)
    log = get_logger("test.file")
    log.warning("file message")
    assert (tmp_path / "ias.log").exists()
