"""
TDDSoloEngine — Solo 模式下自动执行 RED→GREEN 循环
"""

import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, Callable

# 添加 P3 Swarm 路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "extensions" / "skills" / "src"))

from decision_logger import DecisionLogger, SoloState


class TDDSoloEngine:
    """
    TDD Solo 模式引擎
    在 solo 模式下，每个 RED→GREEN 循环自动执行
    所有决策都记录到 DECISION_LOG.md
    """

    def __init__(self,
                 project_path: str,
                 project_name: str,
                 log_dir: str = None):
        self.project_path = Path(project_path)
        self.project_name = project_name

        if log_dir is None:
            log_dir = self.project_path / ".tdd_logs"
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        self.log_path = self.log_dir / "DECISION_LOG.md"
        self.state_path = self.log_dir / ".solo_state.json"

        self.logger = DecisionLogger(str(self.log_path))
        self.state = SoloState(str(self.state_path))

        # 当前步骤计数
        self.step_num = self.state.state.get("current_step", 0)

        # 回调：当需要刘总确认时触发
        self.on_waiting_user: Optional[Callable] = None

    # ─────────────────────────────────────────────────────────────
    # 核心 RED→GREEN 循环
    # ─────────────────────────────────────────────────────────────

    def run_solo_cycle(self,
                      test_name: str,
                      test_code: str,
                      implementation_hint: str = None,
                      would_ask_first: str = None):
        """
        执行一个 RED→GREEN 循环（solo 模式）

        参数：
            test_name: 测试函数名
            test_code: 测试代码
            implementation_hint: 实现提示（可选，solo 模式下自己判断）
            would_ask_first: 如果不是 solo 模式，会先问什么问题
        """
        self.step_num += 1
        step = self.step_num

        # ── RED: 写测试 ─────────────────────────────────────────
        self.logger.log_step(
            step_num=step,
            behavior=f"写测试 `{test_name}`",
            decision="创建测试文件，写入 RED 测试代码",
            reason="TDD 规则：先写失败测试，证明行为不存在",
            would_ask=f"测试的输入输出是什么？{would_ask_first}" if would_ask_first else None,
            status="⏳ 执行中"
        )

        # 写入测试文件
        test_file = self._ensure_test_file()
        self._append_test(test_file, test_name, test_code)

        # ── 运行测试，验证 RED 状态 ─────────────────────────────
        red_result = self._run_test(test_name)
        if red_result["passed"]:
            # 如果 RED 就通过了，说明测试没有捕捉到行为
            msg = f"[SOLO-WARN] 测试 {test_name} 在 RED 阶段就通过了，说明测试没有验证新行为"
            print(msg)
            self.logger.log_step(step, msg, decision="跳过 GREEN（测试已通过）",
                                reason="RED阶段通过=测试无效，需要重写测试",
                                status="⚠️ 跳过")
            return {"status": "skipped", "reason": "test_passed_at_red"}

        # ── GREEN: 写实现 ───────────────────────────────────────
        # Solo 模式：自己判断实现方式
        if implementation_hint:
            impl = implementation_hint
            reason = "使用提供的实现提示"
        else:
            # 自己推断实现
            impl = self._infer_implementation(test_name, test_code)
            reason = "Solo 模式：自行推断最小实现"

        self.logger.log_step(
            step_num=step,
            behavior=f"写实现 `{test_name}`",
            decision=f"实现代码：{impl[:100]}...",
            reason=reason,
            status="✅ 完成"
        )

        # 写入实现
        self._write_implementation(test_name, impl)

        # ── 再次运行测试 ───────────────────────────────────────
        green_result = self._run_test(test_name)
        if green_result["passed"]:
            self.logger.log_step(step, "GREEN 测试通过", decision="✅ 行为验证通过",
                                reason="实现满足测试要求",
                                status="✅ 通过")
            self.state.mark_completed(step)
        else:
            self.logger.log_step(step, "GREEN 测试失败", decision="❌ 需要修复",
                                reason=f"失败信息：{green_result.get('error', 'unknown')}",
                                status="❌ 失败")
            # Solo 模式遇到失败，记录并停止，等待刘总介入
            return {"status": "failed", "error": green_result.get("error")}

        self.state.advance_step(step)
        return {"status": "passed", "step": step}

    # ─────────────────────────────────────────────────────────────
    # Solo 模式决策
    # ─────────────────────────────────────────────────────────────

    def make_decision(self,
                     decision_id: str,
                     question: str,
                     options: list,
                     recommended: int = 0,
                     would_ask: list = None):
        """
        记录一个架构/方向决策（solo 模式）

        参数：
            decision_id: 决策ID，如 "DB-CHOICE"
            question: 问题描述
            options: 选项列表 ["A", "B", "C"]
            recommended: 推荐选项索引
            would_ask: 如果不是 solo 模式会问的问题列表
        """
        answer = options[recommended]
        reasons = self._generate_reasons(question, answer, options)

        self.logger.log_decision_point(
            point_id=decision_id,
            question=question,
            answer=answer,
            reasons=reasons,
            would_ask=would_ask
        )

        return {
            "decision_id": decision_id,
            "answer": answer,
            "reasons": reasons
        }

    def _generate_reasons(self, question: str, answer: str, options: list) -> list:
        """Solo 模式自行生成决策理由"""
        # 这里调用 LLM 生成理由，或者用规则判断
        # 简化版：用规则推断
        reasons = []

        if "数据库" in question or "DB" in question.upper():
            if "SQLite" in answer:
                reasons = [
                    f"数据量 < 10万条，SQLite 足够",
                    "零配置，部署简单",
                    "未来可迁移到 PostgreSQL"
                ]
            elif "PostgreSQL" in answer:
                reasons = [
                    "数据量大，需要并发支持",
                    "需要远程访问或多实例",
                    "有运维团队支持"
                ]
        elif "API" in question:
            reasons = [
                "REST 最通用，最容易集成",
                "优先考虑简单性",
                "未来可扩展到 GraphQL"
            ]
        else:
            reasons = [
                "选择最简单可行的方案",
                "保持灵活性，避免过度设计",
                "满足当前需求，不预测未来"
            ]

        return reasons

    # ─────────────────────────────────────────────────────────────
    # 内部工具
    # ─────────────────────────────────────────────────────────────

    def _ensure_test_file(self) -> Path:
        """确保测试文件存在"""
        tests_dir = self.project_path / "tests"
        tests_dir.mkdir(exist_ok=True)

        test_file = tests_dir / f"test_tdd_solo_{self.project_name}.py"

        if not test_file.exists():
            with open(test_file, 'w', encoding='utf-8') as f:
                f.write(f'"""TDD Solo Tests for {self.project_name}"""\n')
                f.write("import pytest\n\n")

        return test_file

    def _append_test(self, test_file: Path, test_name: str, test_code: str):
        """追加测试代码到测试文件"""
        with open(test_file, 'a', encoding='utf-8') as f:
            f.write(f"\ndef test_{test_name}():\n")
            f.write(f"    \"\"\"Auto-generated by TDDSoloEngine\"\"\"\n")
            for line in test_code.split('\n'):
                f.write(f"    {line}\n")

    def _write_implementation(self, test_name: str, impl: str):
        """写入实现代码（简化版，实际需要解析 test_name 对应的实现位置）"""
        # 实际场景需要更复杂的逻辑，这里只是示例
        pass

    def _run_test(self, test_name: str) -> dict:
        """运行单个测试"""
        test_file = self.project_path / "tests" / f"test_tdd_solo_{self.project_name}.py"

        if not test_file.exists():
            return {"passed": False, "error": "test file not found"}

        # 使用 pytest 运行
        import subprocess
        result = subprocess.run(
            [sys.executable, "-m", "pytest", f"{test_file}::test_{test_name}", "-v"],
            capture_output=True,
            text=True,
            cwd=str(self.project_path)
        )

        return {
            "passed": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr
        }

    def _infer_implementation(self, test_name: str, test_code: str) -> str:
        """从测试推断最小实现（简化版）"""
        # 实际场景需要 LLM 来推断
        return "# TODO: Implement based on test requirements"

    # ─────────────────────────────────────────────────────────────
    # 状态管理
    # ─────────────────────────────────────────────────────────────

    def get_progress(self) -> dict:
        """获取当前进度"""
        summary = self.logger.get_summary()
        return {
            **summary,
            "current_step": self.step_num,
            "mode": self.state.state.get("mode", "collab"),
            "project": self.project_name
        }

    def print_progress(self):
        """打印进度摘要"""
        progress = self.get_progress()
        print(f"""
╔══════════════════════════════════════════════════════╗
║  TDD Solo Progress — {self.project_name}
╠══════════════════════════════════════════════════════╣
║  Mode: {progress['mode']}
║  Total Steps: {progress['total_steps']}
║  Completed: {progress['completed']}
║  Failed: {progress['failed']}
║  In Progress: {progress['in_progress']}
╚══════════════════════════════════════════════════════╝
""")
