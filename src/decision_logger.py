"""
TDDSoloEngine — Solo 模式下自动执行 RED→GREEN 循环
每个决策都记录到 DECISION_LOG.md
"""

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

class DecisionLogger:
    """决策日志记录器"""

    def __init__(self, log_path: str):
        self.log_path = Path(log_path)
        self._ensure_header()

    def _ensure_header(self):
        if not self.log_path.exists():
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.log_path, 'w', encoding='utf-8') as f:
                f.write(f"# TDD Solo Decision Log — {datetime.now().strftime('%Y-%m-%d')}\n\n")

    def log_step(self, step_num: int, behavior: str, decision: str,
                 reason: str, would_ask: str = None, status: str = "pending"):
        """记录一个 RED→GREEN 步骤"""
        timestamp = datetime.now().strftime('%H:%M')
        entry = f"""
## Step {step_num} [{timestamp}]
**行为**：{behavior}
**决策**：{decision}
**理由**：{reason}
**状态**：{status}
"""
        if would_ask:
            entry += f"**如果没有solo模式，会问**：{would_ask}\n"

        with open(self.log_path, 'a', encoding='utf-8') as f:
            f.write(entry)

        return entry

    def log_decision_point(self, point_id: str, question: str,
                           answer: str, reasons: list, would_ask: list = None):
        """记录一个架构/方向决策"""
        timestamp = datetime.now().strftime('%H:%M')
        entry = f"""
## Decision Point [{point_id}] [{timestamp}]
**问题**：{question}
**我的回答**：{answer}
**理由**：
"""
        for r in reasons:
            entry += f"- {r}\n"

        if would_ask:
            entry += "**如果没有solo模式，会问**：\n"
            for q in would_ask:
                entry += f"- {q}\n"

        with open(self.log_path, 'a', encoding='utf-8') as f:
            f.write(entry)

        return entry

    def get_summary(self) -> dict:
        """读取日志摘要"""
        if not self.log_path.exists():
            return {"total_steps": 0, "completed": 0, "pending": 0, "current": 0}

        with open(self.log_path, 'r', encoding='utf-8') as f:
            content = f.read()

        lines = content.split('\n')
        step_count = sum(1 for l in lines if l.startswith('## Step '))
        decision_count = sum(1 for l in lines if l.startswith('## Decision Point'))

        # 找当前状态
        completed = content.count('**状态**：✅ 通过')
        pending = content.count('**状态**：❌ 失败')

        return {
            "total_steps": step_count,
            "total_decisions": decision_count,
            "completed": completed,
            "failed": pending,
            "in_progress": step_count - completed - pending
        }


class SoloState:
    """Solo 模式断点状态"""

    def __init__(self, state_path: str):
        self.state_path = Path(state_path)
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self._load()

    def _load(self):
        if self.state_path.exists():
            with open(self.state_path, 'r', encoding='utf-8') as f:
                self.state = json.load(f)
        else:
            self.state = self._default()

    def _default(self) -> dict:
        return {
            "mode": "collab",  # collab | solo
            "current_step": 0,
            "current_project": None,
            "started_at": None,
            "last_resume_at": None,
            "completed_steps": []
        }

    def save(self):
        with open(self.state_path, 'w', encoding='utf-8') as f:
            json.dump(self.state, f, ensure_ascii=False, indent=2)

    def enter_solo(self, project: str):
        self.state["mode"] = "solo"
        self.state["current_project"] = project
        self.state["started_at"] = datetime.now().isoformat()
        self.save()

    def exit_solo(self):
        self.state["mode"] = "collab"
        self.state["last_resume_at"] = datetime.now().isoformat()
        self.save()

    def advance_step(self, step_num: int):
        self.state["current_step"] = step_num
        self.save()

    def mark_completed(self, step_num: int):
        if step_num not in self.state["completed_steps"]:
            self.state["completed_steps"].append(step_num)
        self.save()
