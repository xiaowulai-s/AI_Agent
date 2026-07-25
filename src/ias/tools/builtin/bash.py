"""BashTool —— 执行 Shell 命令（Claude Code 风格）。

核心能力：
1. 执行 Shell 命令（PowerShell/Bash）
2. 超时控制
3. 安全黑名单（防止危险命令）
4. stdout/stderr 捕获
5. 退出码检查

安全特性：
- 命令黑名单（rm -rf /、format、dd 等）
- 超时控制（默认 60 秒，最大 300 秒）
- 输出大小限制（防止内存耗尽）
- 工作区目录限制（可选）
"""

from __future__ import annotations

import logging
import subprocess
from pathlib import Path
from typing import Any

from ias.tools.base import Tool, ToolResult
from ias.tools.schema import object_schema, string_schema

logger = logging.getLogger(__name__)

# 危险命令黑名单
BLACKLISTED_COMMANDS = [
    # Windows 危险命令
    "format",
    "del /f /s /q C:\\",
    "del /f /s /q D:\\",
    "rd /s /q C:\\",
    "rd /s /q D:\\",
    "cipher /w:C:\\",
    "rd /s /q C:\\Windows",
    # Unix/Linux 危险命令
    "rm -rf /",
    "rm -rf /*",
    "rm -rf ~",
    "rm -rf ~/",
    "dd if=/dev/zero",
    "dd if=/dev/random",
    "mkfs",
    "mkfs.ext4",
    "fdisk",
    ":(){ :|:& };:",  # Fork bomb
    # 危险管道
    "| rm",
    "| del",
    # 权限提升
    "sudo rm",
    "sudo del",
    "chmod -R 777 /",
]

# 最大输出大小（字符数）
MAX_OUTPUT_SIZE = 1_000_000  # 1MB

# 默认超时（秒）
DEFAULT_TIMEOUT = 60

# 最大超时（秒）
MAX_TIMEOUT = 300


class BashTool(Tool):
    """执行 Shell 命令。

    使用方式:
    - 运行 Python 脚本: `python script.py`
    - 运行 pytest: `pytest tests/`
    - Git 操作: `git status`, `git commit -m "msg"`
    - 安装依赖: `pip install package`
    """

    name = "bash"
    description = "执行 Shell 命令（PowerShell/Bash），支持超时和安全限制"
    parameters = object_schema(
        properties={
            "command": string_schema("要执行的 Shell 命令"),
            "timeout": string_schema(
                f"超时时间（秒，默认 {DEFAULT_TIMEOUT}，最大 {MAX_TIMEOUT}）"
            ),
            "cwd": string_schema("工作目录（默认 workspace 根目录）"),
        },
        required=["command"],
    )

    def __init__(self, workspace_root: str | Path, shell: str | None = None):
        super().__init__()
        self._root = Path(workspace_root).resolve()
        self._root.mkdir(parents=True, exist_ok=True)
        self._shell = shell or self._detect_shell()

    def _detect_shell(self) -> str:
        """检测系统 Shell。"""
        import platform
        system = platform.system()
        if system == "Windows":
            return "powershell"
        else:
            return "/bin/bash"

    def _resolve_safe(self, rel_path: str) -> Path | None:
        """将相对路径解析到 workspace 根下，越界返回 None。"""
        if not rel_path:
            return self._root
        target = (self._root / rel_path).resolve()
        try:
            target.relative_to(self._root)
        except ValueError:
            return None
        return target

    def _is_blacklisted(self, command: str) -> tuple[bool, str]:
        """检查命令是否在黑名单中。

        Returns:
            (is_blacklisted, reason)
        """
        command_lower = command.lower().strip()

        for blacklisted in BLACKLISTED_COMMANDS:
            if blacklisted.lower() in command_lower:
                return True, f"Command contains blacklisted pattern: {blacklisted}"

        return False, ""

    async def execute(self, **params: Any) -> ToolResult:
        """执行 Shell 命令。

        Args:
            command: Shell 命令
            timeout: 超时时间（秒）
            cwd: 工作目录

        Returns:
            ToolResult(ok=True, data={stdout, stderr, exit_code})
        """
        command = params.get("command", "")
        timeout = params.get("timeout", str(DEFAULT_TIMEOUT))
        cwd = params.get("cwd", "")

        if not command:
            return ToolResult(ok=False, error="command is required")

        # 解析超时
        try:
            timeout_sec = int(timeout)
            if timeout_sec <= 0 or timeout_sec > MAX_TIMEOUT:
                timeout_sec = DEFAULT_TIMEOUT
        except (ValueError, TypeError):
            timeout_sec = DEFAULT_TIMEOUT

        # 解析工作目录
        if cwd:
            safe_cwd = self._resolve_safe(cwd)
            if safe_cwd is None:
                return ToolResult(ok=False, error="cwd escapes workspace")
            cwd_path = str(safe_cwd)
        else:
            cwd_path = str(self._root)

        # 黑名单检查
        is_blacklisted, reason = self._is_blacklisted(command)
        if is_blacklisted:
            logger.warning("Blocked blacklisted command: %s", command)
            return ToolResult(ok=False, error=f"Command blocked: {reason}")

        try:
            logger.info("Executing command: %s (cwd=%s, timeout=%ds)", command, cwd_path, timeout_sec)

            # 执行命令
            if self._shell == "powershell":
                # PowerShell
                result = subprocess.run(
                    ["powershell", "-Command", command],
                    cwd=cwd_path,
                    capture_output=True,
                    text=True,
                    timeout=timeout_sec,
                    encoding="utf-8",
                    errors="replace",
                )
            else:
                # Bash
                result = subprocess.run(
                    command,
                    shell=True,
                    cwd=cwd_path,
                    capture_output=True,
                    text=True,
                    timeout=timeout_sec,
                    encoding="utf-8",
                    errors="replace",
                )

            stdout = result.stdout
            stderr = result.stderr

            # 限制输出大小
            if len(stdout) > MAX_OUTPUT_SIZE:
                stdout = stdout[:MAX_OUTPUT_SIZE] + "\n... [output truncated]"
            if len(stderr) > MAX_OUTPUT_SIZE:
                stderr = stderr[:MAX_OUTPUT_SIZE] + "\n... [output truncated]"

            exit_code = result.returncode

            logger.info(
                "Command completed: exit_code=%d, stdout=%d chars, stderr=%d chars",
                exit_code, len(stdout), len(stderr)
            )

            return ToolResult(
                ok=exit_code == 0,
                data={
                    "stdout": stdout,
                    "stderr": stderr,
                    "exit_code": exit_code,
                    "command": command,
                    "cwd": cwd_path,
                },
                metadata={"timeout": timeout_sec}
            )

        except subprocess.TimeoutExpired:
            logger.error("Command timeout after %ds: %s", timeout_sec, command)
            return ToolResult(
                ok=False,
                error=f"Command timed out after {timeout_sec}s: {command}"
            )
        except FileNotFoundError as e:
            logger.error("Command not found: %s", command)
            return ToolResult(
                ok=False,
                error=f"Command not found: {e}"
            )
        except Exception as e:
            logger.exception("Command execution failed: %s", command)
            return ToolResult(ok=False, error=str(e))
