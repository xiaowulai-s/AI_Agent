"""IAS Web API - FastAPI REST API 服务。

提供 RESTful API 接口：
- POST /api/generate - 生成代码
- GET /api/projects - 列出项目
- GET /api/projects/{id} - 获取项目详情
- POST /api/chat - 对话接口
- GET /api/health - 健康检查
"""

from __future__ import annotations

import logging
import uuid
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

logger = logging.getLogger(__name__)

# 创建 FastAPI 应用
app = FastAPI(
    title="Industrial AI Agent Studio API",
    description="IAS REST API - 工业级 AI Agent 开发平台",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


# 请求/响应模型
class GenerateRequest(BaseModel):
    """生成代码请求。"""

    requirement: str
    workspace: str | None = None
    model: str | None = None


class GenerateResponse(BaseModel):
    """生成代码响应。"""

    success: bool
    project_id: str
    message: str
    files: list[str] | None = None


class ChatRequest(BaseModel):
    """对话请求。"""

    message: str
    session_id: str | None = None


class ChatResponse(BaseModel):
    """对话响应。"""

    success: bool
    response: str
    session_id: str


class ProjectInfo(BaseModel):
    """项目信息。"""

    id: str
    name: str
    path: str
    files: list[str]
    created_at: str


class HealthResponse(BaseModel):
    """健康检查响应。"""

    status: str
    version: str
    providers: list[str]


# 内存存储（生产环境应该使用数据库）
_projects: dict[str, dict[str, Any]] = {}
_sessions: dict[str, list[dict[str, str]]] = {}


@app.get("/")
async def root():
    """根路径。"""
    return {
        "message": "Industrial AI Agent Studio API",
        "version": "2.0.0",
        "docs": "/docs",
    }


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """健康检查。"""
    from ias.providers.registry import get_registry

    try:
        registry = get_registry()
        providers = list(registry.providers.keys())
    except Exception:
        providers = ["stepfun", "mock"]

    return HealthResponse(
        status="healthy",
        version="2.0.0",
        providers=providers,
    )


@app.post("/api/generate", response_model=GenerateResponse)
async def generate_code(request: GenerateRequest):
    """生成代码项目。

    Args:
        request: 生成请求

    Returns:
        生成结果
    """
    try:
        # 生成项目 ID
        project_id = str(uuid.uuid4())[:8]

        # TODO: 集成代码生成器
        # 当前返回占位符响应
        workspace = Path(request.workspace or "./workspace")
        workspace.mkdir(exist_ok=True)

        project_path = workspace / project_id

        # 保存项目信息
        _projects[project_id] = {
            "id": project_id,
            "name": request.requirement[:50],
            "path": str(project_path),
            "files": [],
            "created_at": "2026-07-25T00:00:00",
            "requirement": request.requirement,
        }

        logger.info(f"生成项目: {project_id}, 需求: {request.requirement[:50]}")

        return GenerateResponse(
            success=True,
            project_id=project_id,
            message=f"项目 {project_id} 已创建（注意：实际代码生成功能待集成）",
            files=[],
        )

    except Exception as e:
        logger.error(f"生成失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/projects", response_model=list[ProjectInfo])
async def list_projects():
    """列出所有项目。

    Returns:
        项目列表
    """
    return [
        ProjectInfo(
            id=project["id"],
            name=project["name"],
            path=project["path"],
            files=project["files"],
            created_at=project["created_at"],
        )
        for project in _projects.values()
    ]


@app.get("/api/projects/{project_id}", response_model=ProjectInfo)
async def get_project(project_id: str):
    """获取项目详情。

    Args:
        project_id: 项目 ID

    Returns:
        项目信息

    Raises:
        HTTPException: 项目不存在
    """
    if project_id not in _projects:
        raise HTTPException(status_code=404, detail="项目不存在")

    project = _projects[project_id]

    return ProjectInfo(
        id=project["id"],
        name=project["name"],
        path=project["path"],
        files=project["files"],
        created_at=project["created_at"],
    )


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """对话接口。

    Args:
        request: 对话请求

    Returns:
        对话响应
    """
    try:
        # 生成或获取 session ID
        session_id = request.session_id or str(uuid.uuid4())[:8]

        # 初始化 session
        if session_id not in _sessions:
            _sessions[session_id] = []

        # 保存用户消息
        _sessions[session_id].append({
            "role": "user",
            "content": request.message,
        })

        # TODO: 集成对话引擎
        # 当前返回占位符响应
        response_text = f"收到您的消息: {request.message[:100]}..."

        # 保存助手响应
        _sessions[session_id].append({
            "role": "assistant",
            "content": response_text,
        })

        return ChatResponse(
            success=True,
            response=response_text,
            session_id=session_id,
        )

    except Exception as e:
        logger.error(f"对话失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/providers")
async def list_providers():
    """列出所有可用的 LLM Provider。

    Returns:
        Provider 列表
    """
    try:
        from ias.providers.registry import get_registry

        registry = get_registry()
        providers = {}

        for name, provider in registry.providers.items():
            providers[name] = {
                "name": name,
                "configured": provider.is_configured(),
                "model": getattr(provider, "default_model", "unknown"),
            }

        return {"providers": providers}

    except Exception as e:
        logger.error(f"获取 providers 失败: {e}")
        return {"providers": {"stepfun": {"name": "stepfun", "configured": False, "model": "unknown"}}}


def create_app() -> FastAPI:
    """创建 FastAPI 应用。

    Returns:
        FastAPI 应用实例
    """
    return app


if __name__ == "__main__":
    import uvicorn

    logging.basicConfig(level=logging.INFO)
    uvicorn.run(app, host="0.0.0.0", port=8000)
