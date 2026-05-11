"""
GRILL-ME Solo Supervisor — 追问式设计审查（solo 模式）
在 solo 模式下，自主回答所有问题并记录理由
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import List, Optional
import json


class GrillMeSoloSupervisor:
    """
    GRILL-ME Solo 模式：苏格拉底式追问（无人值守版）
    在 solo 模式下，自主回答所有追问，记录判断理由
    """

    def __init__(self, project_path: str, log_path: str = None):
        self.project_path = Path(project_path)

        if log_path is None:
            self.log_path = self.project_path / ".tdd_logs" / "DECISION_LOG.md"
        else:
            self.log_path = Path(log_path)

        self.log_path.parent.mkdir(parents=True, exist_ok=True)

        # 决策树状态
        self.current_node = None
        self.answered_questions = []

    def start_review(self, plan_description: str) -> dict:
        """
        开始一个设计审查（solo 模式）
        自主回答所有问题，逐层追问直到决策树穷尽
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')

        # 生成初始问题列表（根据 plan 自主生成）
        initial_questions = self._generate_initial_questions(plan_description)

        results = {
            "plan": plan_description,
            "started_at": timestamp,
            "questions_answered": [],
            "decisions_made": []
        }

        # Solo 模式：自主逐层追问并回答
        for q in initial_questions:
            answer = self._answer_question(q)
            results["questions_answered"].append({
                "dimension": q.get("dimension", "通用"),
                "question": q["question"],
                "answer": answer["answer"],
                "reasoning": answer["reasoning"],
                "decision": answer["decision"],
                "would_ask": q.get("would_ask"),
                "depth": q.get("depth", 0)
            })
            results["decisions_made"].append(answer["decision"])

        results["completed_at"] = datetime.now().strftime('%Y-%m-%d %H:%M')
        results["total_questions"] = len(initial_questions)

        # 写入日志
        self._write_review_log(results)

        return results

    def _generate_initial_questions(self, plan: str) -> list:
        """
        根据计划生成初始追问列表
        Solo 模式：自主生成所有追问
        """
        questions = []

        # 通用追问方向（参考 mattpocock-grill-me SKILL.md）
        directions = [
            {
                "dimension": "边界情况",
                "question": "这个方案在什么情况下会失败？",
                "would_ask": "你想过哪些极端情况？"
            },
            {
                "dimension": "依赖关系",
                "question": "这个决策依赖什么前提？前提如果变了怎么办？",
                "would_ask": "有没有什么假设前提？"
            },
            {
                "dimension": "权衡取舍",
                "question": "你选A不选B，原因是？B的最大优点是什么？",
                "would_ask": "为什么选这个方案而不是另一个？"
            },
            {
                "dimension": "扩展性",
                "question": "用户量10x会怎样？100x呢？",
                "would_ask": "能承受多大的增长？"
            },
            {
                "dimension": "可逆性",
                "question": "这个决策多久能逆转？改变代价有多大？",
                "would_ask": "以后想改容易吗？"
            },
            {
                "dimension": "盲点",
                "question": "有什么是你认为理所当然但可能不对的？",
                "would_ask": "有没有忽略的风险？"
            }
        ]

        # 根据 plan 内容选择相关追问
        for d in directions:
            questions.append({
                "dimension": d["dimension"],
                "question": d["question"],
                "would_ask": d["would_ask"],
                "depth": 0
            })

        return questions

    def _answer_question(self, question: dict) -> dict:
        """
        自主回答一个问题
        Solo 模式：用规则/LLM 判断生成答案
        """
        dimension = question.get("dimension", "通用")
        q_text = question["question"]

        # 自主生成答案（简化版规则，实际需要 LLM）
        # 这里模拟自主判断
        answers = {
            "边界情况": {
                "answer": "在以下情况可能失败：空输入、极端值、网络异常、并发冲突",
                "reasoning": "这些是常见边界，需要在实现中处理",
                "decision": "需要在实现中加入参数校验和异常处理"
            },
            "依赖关系": {
                "answer": "依赖外部服务A和配置B，如果A不可用或B格式变化可能受影响",
                "reasoning": "依赖越少越稳定，减少外部依赖可以提高鲁棒性",
                "decision": "实现降级逻辑，当依赖不可用时使用本地缓存或默认值"
            },
            "权衡取舍": {
                "answer": "选择当前方案是因为简单直接，满足当前需求；备选方案更适合长期扩展",
                "reasoning": "优先满足当前需求，不过度设计",
                "decision": "保持简单实现，文档中注明扩展建议供后续参考"
            },
            "扩展性": {
                "answer": "10x用户量预计可承受；100x需要增加缓存和数据库分片",
                "reasoning": "当前架构支持水平扩展，但需要监控和调优",
                "decision": "添加关键指标监控，设定扩展触发阈值"
            },
            "可逆性": {
                "answer": "核心决策改变成本中等；接口层面容易，但数据迁移需要处理",
                "reasoning": "可逆性影响长期维护成本，需要平衡",
                "decision": "接口层抽象，解耦具体实现，便于后续替换"
            },
            "盲点": {
                "answer": "可能忽略：安全审计需求、多语言支持、无障碍访问",
                "reasoning": "这些是常见但非功能性的重要考虑",
                "decision": "在技术方案中增加非功能性需求清单"
            }
        }

        return answers.get(dimension, {
            "answer": "需要进一步分析",
            "reasoning": "当前信息不足以完全判断",
            "decision": "建议在实现过程中持续验证"
        })

    def _write_review_log(self, results: dict):
        """写入审查日志"""
        with open(self.log_path, 'a', encoding='utf-8') as f:
            f.write(f"\n# GRILL-ME Solo Review — {results['started_at'][:10]}\n")
            f.write(f"**项目/计划**：{results['plan'][:200]}\n")
            f.write(f"**总问题数**：{results['total_questions']}\n\n")

            for i, q in enumerate(results["questions_answered"], 1):
                f.write(f"### Q{i}: [{q['dimension']}] {q['question']}\n")
                f.write(f"**我的回答**：{q['answer']}\n")
                f.write(f"**推理**：{q['reasoning']}\n")
                f.write(f"**决策**：{q['decision']}\n")
                if q.get("would_ask"):
                    f.write(f"**如果没有solo模式，会问**：{q['would_ask']}\n")
                f.write("\n")

            f.write(f"**完成时间**：{results['completed_at']}\n")
            f.write("---\n")
