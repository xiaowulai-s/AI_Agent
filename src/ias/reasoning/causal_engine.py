"""因果推理引擎 —— 理解代码变更的连锁影响。

核心能力：
1. 依赖关系分析
2. 变更影响预测
3. 测试策略建议
4. 风险等级评估
"""

from __future__ import annotations

import ast
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class DependencyInfo:
    """依赖信息。"""

    source: str  # 源文件
    target: str  # 目标文件
    dependency_type: str  # "import", "call", "inheritance"
    line_number: int = 0
    confidence: float = 1.0  # 0.0 - 1.0

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "source": self.source,
            "target": self.target,
            "dependency_type": self.dependency_type,
            "line_number": self.line_number,
            "confidence": self.confidence,
        }


@dataclass
class ImpactAnalysis:
    """影响分析结果。"""

    changed_file: str
    impacted_files: list[str]
    risk_level: str  # "low", "medium", "high", "critical"
    reason: str
    suggested_tests: list[str] = field(default_factory=list)
    dependencies: list[DependencyInfo] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "changed_file": self.changed_file,
            "impacted_files": self.impacted_files,
            "risk_level": self.risk_level,
            "reason": self.reason,
            "suggested_tests": self.suggested_tests,
            "dependencies": [dep.to_dict() for dep in self.dependencies],
            "impact_count": len(self.impacted_files),
        }


class CausalReasoningEngine:
    """因果推理引擎。

    分析代码变更的连锁影响。

    使用方式：
        engine = CausalReasoningEngine()
        impact = engine.analyze_change("main.py", codebase)
    """

    def __init__(self):
        """初始化引擎。"""
        self.dependency_graph: dict[str, set[str]] = {}
        self.reverse_graph: dict[str, set[str]] = {}
        self.analyzed_files: set[str] = set()
        logger.info("CausalReasoningEngine 初始化")

    def build_dependency_graph(self, codebase: dict[str, str]) -> None:
        """构建依赖关系图。

        Args:
            codebase: 代码库 {文件路径: 文件内容}
        """
        self.dependency_graph = {}
        self.reverse_graph = {}
        self.analyzed_files = set()
        self._module_to_file: dict[str, str] = {}

        # 构建模块名到文件路径的映射
        for file_path in codebase.keys():
            module_name = Path(file_path).stem
            self._module_to_file[module_name] = file_path
            # 也添加完整文件名（不含扩展名）
            self._module_to_file[Path(file_path).with_suffix("").name] = file_path

        for file_path, content in codebase.items():
            self._analyze_file(file_path, content)

        # 构建反向图（谁依赖我）
        for source, targets in self.dependency_graph.items():
            for target in targets:
                # 将模块名转换为文件路径
                target_file = self._module_to_file.get(target, target)
                if target_file not in self.reverse_graph:
                    self.reverse_graph[target_file] = set()
                self.reverse_graph[target_file].add(source)

        logger.info(f"依赖图构建完成: {len(self.dependency_graph)} 个文件, "
                     f"{sum(len(v) for v in self.dependency_graph.values())} 条依赖")

    def _analyze_file(self, file_path: str, content: str) -> None:
        """分析单个文件的依赖关系。

        Args:
            file_path: 文件路径
            content: 文件内容
        """
        try:
            tree = ast.parse(content)
        except SyntaxError:
            logger.warning(f"无法解析 {file_path}: 语法错误")
            return

        self.analyzed_files.add(file_path)
        imports = set()

        # 遍历 AST 查找 import 语句
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    module = alias.name
                    imports.add(module)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.add(node.module)

        # 记录依赖
        self.dependency_graph[file_path] = imports

    def analyze_change(self, changed_file: str, codebase: dict[str, str]) -> ImpactAnalysis:
        """分析变更的影响。

        Args:
            changed_file: 变更的文件路径
            codebase: 代码库 {文件路径: 文件内容}

        Returns:
            影响分析结果
        """
        # 确保依赖图是最新的
        if not self.dependency_graph:
            self.build_dependency_graph(codebase)

        # 找到所有受影响的文件
        impacted = self._find_impacted_files(changed_file)

        # 评估风险等级
        risk_level = self._assess_risk(changed_file, impacted, codebase)

        # 生成测试建议
        suggested_tests = self._suggest_tests(changed_file, impacted, codebase)

        # 收集依赖信息
        dependencies = self._get_dependencies(changed_file)

        # 生成原因说明
        reason = self._generate_reason(changed_file, impacted, risk_level)

        return ImpactAnalysis(
            changed_file=changed_file,
            impacted_files=sorted(impacted),
            risk_level=risk_level,
            reason=reason,
            suggested_tests=suggested_tests,
            dependencies=dependencies,
        )

    def _find_impacted_files(self, changed_file: str) -> set[str]:
        """找到受影响的文件。

        Args:
            changed_file: 变更的文件路径

        Returns:
            受影响的文件集合
        """
        impacted: set[str] = set()
        to_check: set[str] = {changed_file}

        while to_check:
            current = to_check.pop()
            # 找到依赖当前文件的文件
            dependents = self.reverse_graph.get(current, set())
            for dependent in dependents:
                if dependent not in impacted and dependent != changed_file:
                    impacted.add(dependent)
                    to_check.add(dependent)

        return impacted

    def _assess_risk(self, changed_file: str, impacted: set[str], codebase: dict[str, str]) -> str:
        """评估风险等级。

        Args:
            changed_file: 变更的文件
            impacted: 受影响的文件
            codebase: 代码库

        Returns:
            风险等级
        """
        # 检查是否有核心模块被影响
        core_modules = {"main.py", "config.py", "app.py", "core.py"}

        changed_name = Path(changed_file).name
        if changed_name in core_modules or any(
            Path(f).name in core_modules for f in impacted
        ):
            return "critical"

        # 根据影响范围评估
        if len(impacted) > 10:
            return "high"
        elif len(impacted) > 5:
            return "medium"
        elif len(impacted) > 0:
            return "low"
        else:
            return "low"

    def _suggest_tests(self, changed_file: str, impacted: set[str], codebase: dict[str, str]) -> list[str]:
        """建议测试策略。

        Args:
            changed_file: 变更的文件
            impacted: 受影响的文件
            codebase: 代码库

        Returns:
            测试建议列表
        """
        suggestions = []

        # 建议单元测试
        changed_name = Path(changed_file).stem
        suggestions.append(f"运行 {changed_name} 的单元测试")

        # 建议集成测试
        if impacted:
            suggestions.append(f"运行受影响的 {len(impacted)} 个文件的集成测试")

        # 建议端到端测试
        if len(impacted) > 3:
            suggestions.append("运行完整端到端测试套件")

        # 检查是否修改了核心逻辑
        content = codebase.get(changed_file, "")
        if any(keyword in content for keyword in ["def ", "class ", "import "]):
            suggestions.append("添加针对修改函数的单元测试")

        return suggestions

    def _get_dependencies(self, changed_file: str) -> list[DependencyInfo]:
        """获取变更文件的依赖信息。

        Args:
            changed_file: 变更的文件

        Returns:
            依赖信息列表
        """
        dependencies = []

        # 出站依赖（我依赖谁）
        outbound = self.dependency_graph.get(changed_file, set())
        for dep in outbound:
            dependencies.append(
                DependencyInfo(
                    source=changed_file,
                    target=dep,
                    dependency_type="import",
                )
            )

        # 入站依赖（谁依赖我）
        inbound = self.reverse_graph.get(changed_file, set())
        for dep in inbound:
            dependencies.append(
                DependencyInfo(
                    source=dep,
                    target=changed_file,
                    dependency_type="import",
                )
            )

        return dependencies

    def _generate_reason(self, changed_file: str, impacted: set[str], risk_level: str) -> str:
        """生成影响原因说明。

        Args:
            changed_file: 变更的文件
            impacted: 受影响的文件
            risk_level: 风险等级

        Returns:
            原因说明
        """
        if not impacted:
            return f"{changed_file} 的变更不会影响其他文件（无依赖）。"

        reason_parts = [
            f"变更 {changed_file} 会影响 {len(impacted)} 个文件:",
        ]

        for file in sorted(impacted)[:5]:  # 只列出前5个
            reason_parts.append(f"  - {file}")

        if len(impacted) > 5:
            reason_parts.append(f"  ... 还有 {len(impacted) - 5} 个文件")

        reason_parts.append(f"风险等级: {risk_level.upper()}")

        return "\n".join(reason_parts)

    def get_impact_summary(self, analysis: ImpactAnalysis) -> dict[str, Any]:
        """获取影响分析摘要。

        Args:
            analysis: 影响分析结果

        Returns:
            摘要字典
        """
        return {
            "changed_file": analysis.changed_file,
            "impacted_count": len(analysis.impacted_files),
            "risk_level": analysis.risk_level,
            "test_suggestions": len(analysis.suggested_tests),
            "dependencies_count": len(analysis.dependencies),
            "summary": analysis.reason,
        }
