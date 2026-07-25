"""Web API 测试。"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from ias.api.main import app


@pytest.fixture
def client():
    """创建测试客户端。"""
    return TestClient(app)


class TestHealthEndpoint:
    """健康检查端点测试。"""

    def test_health_check(self, client):
        """测试健康检查。"""
        response = client.get("/api/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
        assert "providers" in data


class TestRootEndpoint:
    """根路径测试。"""

    def test_root(self, client):
        """测试根路径。"""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data


class TestGenerateEndpoint:
    """生成代码端点测试。"""

    def test_generate_code(self, client):
        """测试生成代码。"""
        response = client.post(
            "/api/generate",
            json={"requirement": "开发一个计算器"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "project_id" in data
        assert "message" in data

    def test_generate_code_with_workspace(self, client):
        """测试指定 workspace 生成代码。"""
        response = client.post(
            "/api/generate",
            json={
                "requirement": "开发一个计算器",
                "workspace": "/tmp/test_workspace",
            },
        )

        assert response.status_code == 200


class TestProjectsEndpoint:
    """项目管理端点测试。"""

    def test_list_projects(self, client):
        """测试列出项目。"""
        response = client.get("/api/projects")

        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_get_nonexistent_project(self, client):
        """测试获取不存在的项目。"""
        response = client.get("/api/projects/nonexistent")

        assert response.status_code == 404


class TestChatEndpoint:
    """对话端点测试。"""

    def test_chat(self, client):
        """测试对话。"""
        response = client.post(
            "/api/chat",
            json={"message": "你好"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "response" in data
        assert "session_id" in data

    def test_chat_with_session(self, client):
        """测试带 session 的对话。"""
        # 第一次请求
        response1 = client.post(
            "/api/chat",
            json={"message": "你好"},
        )

        assert response1.status_code == 200
        session_id = response1.json()["session_id"]

        # 第二次请求（同一个 session）
        response2 = client.post(
            "/api/chat",
            json={"message": "继续", "session_id": session_id},
        )

        assert response2.status_code == 200
        assert response2.json()["session_id"] == session_id


class TestProvidersEndpoint:
    """Provider 列表端点测试。"""

    def test_list_providers(self, client):
        """测试列出 providers。"""
        response = client.get("/api/providers")

        assert response.status_code == 200
        data = response.json()
        assert "providers" in data
        assert isinstance(data["providers"], dict)
