"""IAS CLI —— 命令行入口。

入口点: ias = "ias.interface.cli:app"
用法:
  ias run "开发一个支持 Modbus TCP 的 SF6 监测软件" --offline
  ias info
"""

from __future__ import annotations

import asyncio
from pathlib import Path

import typer

app = typer.Typer(
    name="ias",
    help="Industrial AI Agent Studio — 工业级 AI Agent 开发平台",
    no_args_is_help=True,
)


@app.command()
def run(
    requirement: str = typer.Argument(..., help="自然语言需求描述"),
    offline: bool = typer.Option(False, "--offline", help="离线模式（使用 MockProvider）"),
    workspace: str = typer.Option("workspace", "--workspace", "-w", help="项目输出目录"),
) -> None:
    """从需求生成工业项目。"""
    from ias.runtime import StudioRuntime

    rt = StudioRuntime(offline=offline)
    ws = Path(workspace)
    result = asyncio.run(rt.run(requirement, workspace=ws))

    if result.ok:
        typer.echo(f"生成 {len(result.artifacts)} 个文件:")
        for artifact in result.artifacts:
            typer.echo(f"  - {artifact}")
    else:
        typer.echo(f"失败: {result.error}", err=True)
        raise typer.Exit(1)


@app.command()
def info(
    offline: bool = typer.Option(False, "--offline", help="离线模式"),
) -> None:
    """显示系统信息：providers / agents / templates / protocols。"""
    from ias.runtime import StudioRuntime

    rt = StudioRuntime(offline=offline)

    typer.echo("=== Industrial AI Agent Studio ===")
    typer.echo(f"Offline: {rt.provider.offline}")
    typer.echo(f"Workspace: {rt.workspace}")
    typer.echo(f"Agents: {', '.join(rt.registry.list())}")
    typer.echo(f"Templates: {', '.join(rt.knowledge.templates.list_templates())}")
    typer.echo(f"Protocols: {', '.join(rt.knowledge.protocols.list_protocols())}")


@app.command()
def gui() -> None:
    """启动 GUI 界面（完整版 IDE）。"""
    from ias.interface.gui import main as gui_main

    gui_main()


if __name__ == "__main__":
    app()
