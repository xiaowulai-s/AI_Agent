"""自愈工作流 - 持续监控、检测、修复代码问题。

核心能力：
1. 持续监控代码
2. 自动检测错误
3. 自动修复
4. 学习优化
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from ias.healing.code_analyzer import CodeAnalyzer, CodeIssue
from ias.healing.diagnosis_engine import DiagnosisEngine, Diagnosis
from ias.healing.fix_executor import FixExecutor, FixResult

logger = logging.getLogger(__name__)


@dataclass
class HealingSession:
    """自愈会话。"""

    session_id: str
    file_path: str
    issues_found: int = 0
    issues_fixed: int = 0
    start_time: datetime = field(default_factory=datetime.now)
    end_time: datetime | None = None
    results: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "session_id": self.session_id,
            "file_path": self.file_path,
            "issues_found": self.issues_found,
            "issues_fixed": self.issues_fixed,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "results": self.results,
        }


class SelfHealingWorkflow:
    """自愈工作流。

    持续监控代码，自动检测和修复问题。

    使用方式：
        workflow = SelfHealingWorkflow()
        session = workflow.heal_file("main.py")
    """

    def __init__(self, auto_fix: bool = False, dry_run: bool = True):
        """初始化工作流。

        Args:
            auto_fix: 是否自动应用修复（默认 False，需要确认）
            dry_run: 是否仅模拟运行（不实际修改文件）
        """
        self.auto_fix = auto_fix
        self.dry_run = dry_run

        # 初始化组件
        self.analyzer = CodeAnalyzer()
        self.diagnosis_engine = DiagnosisEngine()
        self.fix_executor = FixExecutor()

        # 自愈历史
        self.sessions: list[HealingSession] = []

        logger.info(f"SelfHealingWorkflow 初始化 (auto_fix={auto_fix}, dry_run={dry_run})")

    def heal_file(self, file_path: str | Path) -> HealingSession:
        """自愈单个文件。

        Args:
            file_path: 文件路径

        Returns:
            自愈会话
        """
        import uuid

        file_path = Path(file_path)
        session_id = str(uuid.uuid4())[:8]

        logger.info(f"开始自愈文件: {file_path} (session: {session_id})")

        session = HealingSession(
            session_id=session_id,
            file_path=str(file_path),
        )

        try:
            # 1. 分析代码
            logger.info("步骤 1/4: 分析代码")
            issues = self.analyzer.analyze_file(file_path)
            session.issues_found = len(issues)

            if not issues:
                logger.info("未发现问题")
                session.end_time = datetime.now()
                return session

            logger.info(f"发现 {len(issues)} 个问题")

            # 2. 诊断问题
            logger.info("步骤 2/4: 诊断问题")
            diagnoses = []
            for issue in issues:
                diagnosis = self.diagnosis_engine.diagnose(issue)
                diagnoses.append(diagnosis)

            # 3. 修复问题
            logger.info("步骤 3/4: 修复问题")
            fixed_count = 0

            for diagnosis in diagnoses:
                issue = diagnosis.issue

                # 跳过低严重程度的问题
                if issue.severity in ["low", "medium"] and not self.auto_fix:
                    logger.info(f"跳过 {issue.severity} 级别问题: {issue.message}")
                    session.results.append({
                        "status": "skipped",
                        "issue": issue.to_dict(),
                        "reason": "severity_too_low",
                    })
                    continue

                # 应用修复
                if not self.dry_run:
                    result = self.fix_executor.apply_fix(file_path, diagnosis.to_dict())

                    if result.success:
                        fixed_count += 1
                        logger.info(f"修复成功: {issue.message}")
                    else:
                        logger.warning(f"修复失败: {result.error}")

                    session.results.append({
                        "status": "fixed" if result.success else "failed",
                        "issue": issue.to_dict(),
                        "diagnosis": diagnosis.to_dict(),
                        "result": result.to_dict(),
                    })
                else:
                    # Dry run：只记录
                    logger.info(f"[Dry Run] 将修复: {issue.message}")
                    session.results.append({
                        "status": "would_fix",
                        "issue": issue.to_dict(),
                        "diagnosis": diagnosis.to_dict(),
                    })
                    fixed_count += 1

            session.issues_fixed = fixed_count

            # 4. 验证修复
            if not self.dry_run and fixed_count > 0:
                logger.info("步骤 4/4: 验证修复")
                remaining_issues = self.analyzer.analyze_file(file_path)
                logger.info(f"修复后剩余问题: {len(remaining_issues)}")

        except Exception as e:
            logger.error(f"自愈过程失败: {e}", exc_info=True)
            session.results.append({
                "status": "error",
                "error": str(e),
            })

        finally:
            session.end_time = datetime.now()

        # 记录会话
        self.sessions.append(session)

        logger.info(
            f"自愈完成: {file_path}, "
            f"发现 {session.issues_found} 个问题, "
            f"修复 {session.issues_fixed} 个"
        )

        return session

    def heal_directory(
        self,
        directory: str | Path,
        pattern: str = "**/*.py",
    ) -> list[HealingSession]:
        """自愈目录中的所有文件。

        Args:
            directory: 目录路径
            pattern: 文件匹配模式

        Returns:
            自愈会话列表
        """
        directory = Path(directory)
        sessions = []

        for file_path in directory.glob(pattern):
            if file_path.is_file():
                session = self.heal_file(file_path)
                sessions.append(session)

        logger.info(f"目录自愈完成: {directory}, 处理 {len(sessions)} 个文件")
        return sessions

    def get_summary(self) -> dict[str, Any]:
        """获取自愈摘要。

        Returns:
            摘要信息
        """
        if not self.sessions:
            return {"total_sessions": 0}

        total_files = len(self.sessions)
        total_issues = sum(s.issues_found for s in self.sessions)
        total_fixed = sum(s.issues_fixed for s in self.sessions)

        return {
            "total_sessions": total_files,
            "total_issues_found": total_issues,
            "total_issues_fixed": total_fixed,
            "fix_rate": total_fixed / total_issues if total_issues > 0 else 0,
            "dry_run": self.dry_run,
            "auto_fix": self.auto_fix,
        }
