"""
P3 Mattpocock Harness — 启动脚本
用于测试 Solo 模式效果
"""

import sys
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from solo_engine import TDDSoloEngine
from grill_me_supervisor import GrillMeSoloSupervisor
from decision_logger import DecisionLogger

def demo_tdd_solo():
    """演示 TDD Solo 模式"""
    print("=" * 60)
    print("P3 Mattpocock Harness — TDD Solo 模式演示")
    print("=" * 60)

    # 使用临时测试项目
    project_path = r"D:\OpenClaw\workspace\temp\p3_harness_test"
    project_name = "demo"

    # 确保目录存在
    Path(project_path).mkdir(parents=True, exist_ok=True)
    Path(project_path, "tests").mkdir(exist_ok=True)

    # 初始化引擎
    engine = TDDSoloEngine(project_path, project_name)
    engine.state.enter_solo(project_name)

    print(f"\n[1] Solo 模式启动")
    print(f"    项目: {project_name}")
    print(f"    日志: {engine.log_path}")

    # ── Demo Step 1: RED 测试 — 参数校验 ──────────────────────
    print(f"\n[2] RED: 写测试 — 参数校验")
    result = engine.run_solo_cycle(
        test_name="validate_positive_input",
        test_code='''
    # 测试：正数输入应正常处理
    result = some_function(5)
    assert result > 0, "正数输入应返回正数"
''',
        would_ask_first="如果输入是负数或零，你希望怎么处理？"
    )
    print(f"    结果: {result['status']}")

    # ── Demo Step 2: RED 测试 — 空输入保护 ───────────────────
    print(f"\n[3] RED: 写测试 — 空输入保护")
    result = engine.run_solo_cycle(
        test_name="handle_empty_input",
        test_code='''
    # 测试：空输入应返回默认值
    result = some_function(None)
    assert result == {}, "空输入应返回空字典"
''',
        would_ask_first="空输入时你希望返回什么？空值、空字典还是报错？"
    )
    print(f"    结果: {result['status']}")

    # ── Demo Step 3: 架构决策 ─────────────────────────────────
    print(f"\n[4] 架构决策 — 数据库选择")
    decision = engine.make_decision(
        decision_id="DB-CHOICE",
        question="选择什么数据库？",
        options=["SQLite", "PostgreSQL", "MySQL"],
        recommended=0,
        would_ask=["数据量多大？", "是否需要并发写入？", "是否需要远程访问？"]
    )
    print(f"    决策: {decision['answer']}")
    print(f"    理由: {decision['reasons']}")

    # ── Demo Step 4: GRILL-ME Solo ─────────────────────────────
    print(f"\n[5] GRILL-ME Solo 设计审查")
    grill = GrillMeSoloSupervisor(project_path)
    review_result = grill.start_review("用户认证模块设计")

    print(f"    审查问题数: {review_result['total_questions']}")
    for i, q in enumerate(review_result["questions_answered"][:2], 1):
        print(f"    Q{i}: {q['question'][:40]}...")
        print(f"      → {q['answer'][:60]}...")

    # ── 输出进度 ───────────────────────────────────────────────
    print(f"\n[6] 最终进度")
    engine.print_progress()

    # ── 退出 solo ─────────────────────────────────────────────
    engine.state.exit_solo()

    print(f"\n✅ Demo 完成！")
    print(f"   决策日志: {engine.log_path}")
    print(f"   可以在 {engine.log_path} 查看所有决策理由")

    return engine.log_path


if __name__ == "__main__":
    log_path = demo_tdd_solo()

    # 读取并显示日志内容
    print("\n" + "=" * 60)
    print("DECISION_LOG.md 内容:")
    print("=" * 60)
    with open(log_path, 'r', encoding='utf-8') as f:
        print(f.read())
