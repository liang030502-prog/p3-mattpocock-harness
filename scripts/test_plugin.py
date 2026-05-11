"""
测试 p3-mattpocock-harness 插件
"""

import sys
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from mattpocock_harness import MattpocockHarness

def test_plugin():
    print("=" * 60)
    print("P3 Mattpocock Harness 插件测试")
    print("=" * 60)

    # 测试项目路径
    project_path = r"D:\OpenClaw\workspace\skills\playwright-omni"

    # 测试 1: Solo 模式
    print("\n[测试1] Solo 模式")
    harness = MattpocockHarness(
        project_path=project_path,
        user_intent="继续推进"
    )
    print(f"  模式检测: {harness.mode}")
    result = harness.activate()
    print(f"  状态: {result['status']}")
    print(f"  日志: {result['log_path']}")

    # 测试 2: GRILL-ME 模式
    print("\n[测试2] GRILL-ME 模式")
    harness2 = MattpocockHarness(
        project_path=project_path,
        user_intent="开始审查这个架构"
    )
    print(f"  模式检测: {harness2.mode}")
    result2 = harness2.activate()
    print(f"  状态: {result2['status']}")

    # 测试 3: to-PRD 模式
    print("\n[测试3] to-PRD 模式")
    harness3 = MattpocockHarness(
        project_path=project_path,
        user_intent="生成项目文档"
    )
    print(f"  模式检测: {harness3.mode}")
    result3 = harness3.activate()
    print(f"  状态: {result3['status']}")

    # 测试 4: 主动建议
    print("\n[测试4] 主动建议")
    suggestion = MattpocockHarness.suggest(
        user_message="我在想这个项目的架构怎么改",
        project_path=project_path
    )
    print(f"  建议: {suggestion}")

    # 测试 5: 无需建议
    print("\n[测试5] 无需建议")
    suggestion2 = MattpocockHarness.suggest(
        user_message="今天天气怎么样",
        project_path=project_path
    )
    print(f"  建议: {suggestion2}")

    print("\n✅ 所有测试完成!")

if __name__ == "__main__":
    test_plugin()
