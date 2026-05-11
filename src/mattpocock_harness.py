"""
MattpocockHarness — P3 Swarm 插件，整合 TDD + GRILL-ME + to-PRD
支持 Solo 模式（自主决策）和协作模式（逐个确认）
"""

import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional, Literal

# 添加 src 到路径（用于直接运行）
_SRC_DIR = Path(__file__).parent
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

# 导入核心组件
from decision_logger import DecisionLogger, SoloState
from solo_engine import TDDSoloEngine
from grill_me_supervisor import GrillMeSoloSupervisor


class MattpocockHarness:
    """
    P3 Swarm Mattpocock 插件主类

    用法：
        harness = MattpocockHarness(
            project_path="D:/Steel_Defect_Project",
            user_intent="继续推进"
        )
        result = harness.activate()
    """

    def __init__(
        self,
        project_path: str,
        user_intent: str = "",
        log_dir: Optional[str] = None,
        auto_suggest: bool = True
    ):
        self.project_path = Path(project_path)
        self.user_intent = user_intent
        self.auto_suggest = auto_suggest

        # 日志目录
        if log_dir is None:
            log_dir = self.project_path / ".tdd_logs"
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        # 核心组件
        self.log_path = self.log_dir / "DECISION_LOG.md"
        self.state_path = self.log_dir / ".harness_state.json"

        self.logger = DecisionLogger(str(self.log_path))
        self.state = SoloState(str(self.state_path))

        # 当前模式
        self.mode = self._detect_mode()

    def _detect_mode(self) -> Literal["solo", "collab", "grill-me", "to-prd"]:
        """根据 user_intent 检测模式"""
        intent = self.user_intent.lower()

        if any(kw in intent for kw in ["继续", "独自", "不管", "自己"]):
            return "solo"
        elif any(kw in intent for kw in ["审查", "追问", "grill", "质疑"]):
            return "grill-me"
        elif any(kw in intent for kw in ["prd", "文档", "需求"]):
            return "to-prd"
        else:
            return "collab"

    def activate(self) -> dict:
        """
        激活插件，根据模式执行对应逻辑
        返回执行结果摘要
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')

        result = {
            "activated_at": timestamp,
            "mode": self.mode,
            "project": str(self.project_path),
            "status": "pending",
            "steps": [],
            "decisions": []
        }

        if self.mode == "solo":
            result.update(self._run_tdd_solo())
        elif self.mode == "grill-me":
            result.update(self._run_grill_me())
        elif self.mode == "to-prd":
            result.update(self._run_to_prd())
        else:
            result.update(self._run_collab())

        result["status"] = "completed"
        self._write_summary(result)

        return result

    def _run_tdd_solo(self) -> dict:
        """执行 TDD Solo 模式"""
        project_name = self.project_path.name
        self.state.enter_solo(project_name)

        # 初始化 TDD 引擎
        engine = TDDSoloEngine(
            project_path=str(self.project_path),
            project_name=project_name,
            log_dir=str(self.log_dir)
        )

        # 记录启动
        self.logger.log_decision_point(
            point_id="HARNESS-START",
            question="启动 TDD Solo 模式",
            answer="自主执行 RED→GREEN 循环",
            reasons=[
                f"项目: {self.project_path.name}",
                f"触发词: {self.user_intent}",
                "在 solo 模式下自主决策，记录所有理由到 DECISION_LOG.md"
            ],
            would_ask=None
        )

        return {
            "engine": "TDDSoloEngine",
            "status": "ready",
            "log_path": str(self.log_path)
        }

    def _run_grill_me(self) -> dict:
        """执行 GRILL-ME 审查模式"""
        supervisor = GrillMeSoloSupervisor(
            project_path=str(self.project_path),
            log_path=str(self.log_path)
        )

        return {
            "engine": "GrillMeSoloSupervisor",
            "status": "ready",
            "log_path": str(self.log_path)
        }

    def _run_to_prd(self) -> dict:
        """执行 to-PRD 生成模式"""
        return {
            "engine": "ToPRD",
            "status": "ready",
            "log_path": str(self.log_path)
        }

    def _run_collab(self) -> dict:
        """协作模式（默认）"""
        return {
            "engine": "CollabMode",
            "status": "ready",
            "suggestions": self._generate_suggestions()
        }

    def _generate_suggestions(self) -> list:
        """生成改进建议（当 auto_suggest=True 时）"""
        suggestions = []

        tests_dir = self.project_path / "tests"
        if not tests_dir.exists():
            suggestions.append({
                "type": "test_coverage",
                "message": "建议建立测试目录，使用 TDD 补充测试覆盖",
                "priority": "high"
            })

        log_dir = self.project_path / ".tdd_logs"
        if not log_dir.exists():
            suggestions.append({
                "type": "decision_log",
                "message": "建议启用决策日志，记录所有架构决策",
                "priority": "medium"
            })

        return suggestions

    def _write_summary(self, result: dict):
        """写入执行摘要"""
        summary_path = self.log_dir / "HARNESS_SUMMARY.md"

        with open(summary_path, 'a', encoding='utf-8') as f:
            f.write(f"\n## MattpocockHarness 执行记录 — {result['activated_at']}\n")
            f.write(f"**模式**: {result['mode']}\n")
            f.write(f"**状态**: {result['status']}\n")
            f.write(f"**项目**: {result['project']}\n")

            if result.get("steps"):
                f.write(f"\n**执行步骤**: {len(result['steps'])} 个\n")

            if result.get("decisions"):
                f.write(f"**决策数**: {len(result['decisions'])} 个\n")

            f.write("---\n")

    @staticmethod
    def suggest(user_message: str, project_path: str) -> Optional[str]:
        """
        根据用户消息和项目状态，主动建议使用 mattpocock skill
        被 OpenClaw 在日常对话中调用

        返回：建议话术（如果需要建议），None（如果不需要）
        """
        project = Path(project_path)
        msg_lower = user_message.lower()
        suggestions = []

        # 关键词匹配（只有提到相关话题才建议）
        architecture_keywords = ["架构", "设计", "方案", "决策", "改", "重构"]
        new_project_keywords = ["新项目", "新模块", "开始", "创建"]
        test_keywords = ["测试", "覆盖", "bug", "报错", "失败"]

        has_arch_topic = any(kw in msg_lower for kw in architecture_keywords)
        has_new_topic = any(kw in msg_lower for kw in new_project_keywords)
        has_test_topic = any(kw in msg_lower for kw in test_keywords)

        # 检查项目状态
        tests_dir = project / "tests"
        log_dir = project / ".tdd_logs"
        no_tests = not tests_dir.exists()

        # 架构/决策话题 → 建议 GRILL-ME
        if has_arch_topic and no_tests:
            suggestions.append("建议用 TDD 补充测试覆盖")
        if has_arch_topic and not log_dir.exists():
            suggestions.append("这个决策建议用 GRILL-ME 追问一下")

        # 新项目话题 → 建议 to-PRD
        if has_new_topic:
            suggestions.append("建议先用 to-PRD 建立文档")

        # 测试话题 → 建议 TDD
        if has_test_topic and no_tests:
            suggestions.append("建议用 TDD 补充测试覆盖")

        if suggestions:
            return "，".join(suggestions) + "？"
        return None
