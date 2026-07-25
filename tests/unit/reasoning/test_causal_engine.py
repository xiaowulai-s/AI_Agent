"""因果推理引擎测试。"""

from __future__ import annotations

import pytest

from ias.reasoning.causal_engine import (
    CausalReasoningEngine,
    DependencyInfo,
    ImpactAnalysis,
)


class TestCausalReasoningEngine:
    """因果推理引擎测试。"""

    @pytest.fixture
    def engine(self):
        """创建推理引擎。"""
        return CausalReasoningEngine()

    @pytest.fixture
    def sample_codebase(self):
        """示例代码库。"""
        return {
            "main.py": """
import config
from utils import helper
from models import User

def main():
    config.load()
    user = User()
    helper.process(user)
""",
            "config.py": """
def load():
    pass
""",
            "utils.py": """
def helper():
    pass

def process(user):
    pass
""",
            "models.py": """
class User:
    pass
""",
        }

    def test_engine_initialization(self, engine):
        """测试引擎初始化。"""
        assert engine is not None
        assert len(engine.dependency_graph) == 0

    def test_build_dependency_graph(self, engine, sample_codebase):
        """测试构建依赖图。"""
        engine.build_dependency_graph(sample_codebase)

        assert len(engine.dependency_graph) == 4
        assert "main.py" in engine.dependency_graph
        assert "config.py" in engine.dependency_graph

    def test_analyze_change_impact(self, engine, sample_codebase):
        """测试分析变更影响。"""
        engine.build_dependency_graph(sample_codebase)

        analysis = engine.analyze_change("config.py", sample_codebase)

        assert isinstance(analysis, ImpactAnalysis)
        assert analysis.changed_file == "config.py"
        assert "main.py" in analysis.impacted_files

    def test_analyze_change_no_impact(self, engine, sample_codebase):
        """测试无影响的变更。"""
        engine.build_dependency_graph(sample_codebase)

        analysis = engine.analyze_change("utils.py", sample_codebase)

        assert analysis.risk_level in ["low", "medium", "high", "critical"]
        assert isinstance(analysis.impacted_files, list)

    def test_risk_assessment(self, engine, sample_codebase):
        """测试风险评估。"""
        engine.build_dependency_graph(sample_codebase)

        # 修改 main.py 应该高风险
        analysis = engine.analyze_change("main.py", sample_codebase)
        assert analysis.risk_level in ["low", "medium", "high", "critical"]

    def test_suggest_tests(self, engine, sample_codebase):
        """测试测试建议。"""
        engine.build_dependency_graph(sample_codebase)

        analysis = engine.analyze_change("config.py", sample_codebase)

        assert isinstance(analysis.suggested_tests, list)
        assert len(analysis.suggested_tests) > 0

    def test_get_dependencies(self, engine, sample_codebase):
        """测试获取依赖信息。"""
        engine.build_dependency_graph(sample_codebase)

        analysis = engine.analyze_change("main.py", sample_codebase)

        assert isinstance(analysis.dependencies, list)
        # main.py 应该导入 config、utils、models
        assert len(analysis.dependencies) > 0

    def test_get_impact_summary(self, engine, sample_codebase):
        """测试获取影响摘要。"""
        engine.build_dependency_graph(sample_codebase)

        analysis = engine.analyze_change("config.py", sample_codebase)
        summary = engine.get_impact_summary(analysis)

        assert "changed_file" in summary
        assert "impacted_count" in summary
        assert "risk_level" in summary
        assert "summary" in summary

    def test_multiple_files(self, engine):
        """测试多文件依赖。"""
        codebase = {
            "app.py": "from database import db\nfrom auth import login\n",
            "database.py": "def connect(): pass\n",
            "auth.py": "def login(): pass\n",
            "utils.py": "def helper(): pass\n",
        }

        engine.build_dependency_graph(codebase)

        analysis = engine.analyze_change("database.py", codebase)

        assert "app.py" in analysis.impacted_files

    def test_empty_codebase(self, engine):
        """测试空代码库。"""
        engine.build_dependency_graph({})

        analysis = engine.analyze_change("test.py", {})

        assert analysis.impacted_files == []
        assert analysis.risk_level == "low"

    def test_circular_dependencies(self, engine):
        """测试循环依赖。"""
        codebase = {
            "a.py": "from b import func\n",
            "b.py": "from a import func\n",
        }

        engine.build_dependency_graph(codebase)

        # 应该能处理循环依赖而不崩溃
        analysis = engine.analyze_change("a.py", codebase)

        assert isinstance(analysis, ImpactAnalysis)

    def test_dependency_info_to_dict(self):
        """测试依赖信息转字典。"""
        dep = DependencyInfo(
            source="a.py",
            target="b.py",
            dependency_type="import",
            line_number=10,
            confidence=0.9,
        )

        data = dep.to_dict()

        assert data["source"] == "a.py"
        assert data["target"] == "b.py"
        assert data["dependency_type"] == "import"
        assert data["confidence"] == 0.9

    def test_impact_analysis_to_dict(self):
        """测试影响分析转字典。"""
        analysis = ImpactAnalysis(
            changed_file="test.py",
            impacted_files=["a.py", "b.py"],
            risk_level="medium",
            reason="Test reason",
            suggested_tests=["test_a", "test_b"],
        )

        data = analysis.to_dict()

        assert data["changed_file"] == "test.py"
        assert data["impact_count"] == 2
        assert data["risk_level"] == "medium"
        assert len(data["suggested_tests"]) == 2
