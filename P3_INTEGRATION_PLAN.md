# P3-Swarm + Mattpocock 整合方案

## 目标

将 TDD + GRILL-ME + to-PRD 三个 mattpocock skill 整合进 P3-Swarm，使其：
1. **支持口头激活**：刘总说"继续推进"/"开始任务"时触发
2. **支持主动建议**：刘总没提时，自动在日常工作中建议使用

---

## 整合架构

```
刘总（口头指令）
    │
    │ "继续推进" / "开始任务" / "独自进行"
    ▼
MattpocockHarness.activate(user_intent)
    │
    ├─→ to-prd 集成（Leader 层）
    │     当需要任务分解或生成 PRD 时
    │
    ├─→ grill-me 集成（Supervisor 层）
    │     每个决策节点前自动追问
    │
    └─→ tdd-solo 集成（Worker 层）
          自主执行 RED→GREEN 循环

每步决策 → DECISION_LOG.md
最终验收 → VerificationGate
```

---

## 触发机制

### 显式触发（刘总主动说）

| 刘总说 | 激活 |
|--------|------|
| "继续推进" / "独自进行" | Solo 模式，TDDSoloEngine 自主执行 |
| "开始任务" / "开始审查" | 协作模式，GRILL-ME 逐个追问 |
| "生成PRD" / "写成PRD" | to-PRD Leader 生成文档 |
| "TDD" / "红绿重构" | tdd-solo 引擎执行 RED→GREEN |

### 隐式触发（自动建议）

| 场景 | 自动建议 |
|------|---------|
| 新建项目/模块 | "建议先用 to-PRD 建立文档？" |
| 修改核心模块（orchestrator, vision_decision） | "这个改动建议用 GRILL-ME 审查？" |
| 长时间（>1周）无测试的模块 | "这些模块建议补充 TDD 测试？" |
| 遇到 Bug | "建议用 triage-issue 溯源？" |
| 架构决策（数据库、API设计） | "这个决策需要 GRILL-ME 追问吗？" |

---

## 实现方式

### 方案 A：修改现有 SKILL.md（轻量）

在每个 mattpocock SKILL.md 的 description 中添加：

```yaml
description: |
  自动触发建议：
  - 当刘总说"继续推进"/"独自进行"时激活
  - 当检测到新项目/新模块时建议使用
  - 当遇到架构决策时自动 GRILL-ME 追问
```

**优点**：无需新代码，修改 SKILL.md 即可
**缺点**：触发依赖模型判断，可能不准确

### 方案 B：创建 MattpocockHarness 插件（推荐）

```python
# p3-mattpocock-harness/src/__init__.py
from .solo_engine import TDDSoloEngine
from .grill_me_supervisor import GrillMeSoloSupervisor
from .decision_logger import DecisionLogger

class MattpocockHarness:
    """
    整合 TDD + GRILL-ME + to-PRD 的 P3 Swarm 插件
    """
    def __init__(self, project_path: str, user_intent: str):
        self.project_path = project_path
        self.user_intent = user_intent
        self.logger = DecisionLogger(f"{project_path}/.tdd_logs/DECISION_LOG.md")
        
    def activate(self):
        """根据 user_intent 决定激活哪个组件"""
        if "继续" in self.user_intent or "独自" in self.user_intent:
            return self._run_tdd_solo()
        elif "审查" in self.user_intent or "追问" in self.user_intent:
            return self._run_grill_me()
        elif "PRD" in self.user_intent or "文档" in self.user_intent:
            return self._run_to_prd()
```

**优点**：清晰可控，支持复杂逻辑
**缺点**：需要新文件

### 方案 C：集成到 SwarmLeader（深度整合）

修改 `swarm-leader SKILL.md`，在 Leader 的 `run()` 生成器中加入 Mattpocock 检查点：

```python
# 在每个 Phase 开始前
phase_start_check = grill_me_supervisor.review(
    plan=phase.name,
    context=get_current_context()
)

# 如果是 solo 模式且需要决策
if phase.get("solo_mode"):
    # 自主决策，记录理由
    decision = tdd_solo_engine.make_decision(...)
    logger.log_decision_point(...)
```

**优点**：深度融入 P3 架构
**缺点**：改动 SwarmLeader 核心逻辑

---

## 推荐方案：方案 B（MattpocockHarness 插件）

### 文件结构

```
p3-mattpocock-harness/
├── SKILL.md                      # 入口
├── src/
│   ├── __init__.py              # MattpocockHarness 类
│   ├── solo_engine.py           # TDDSoloEngine（已有）
│   ├── grill_me_supervisor.py   # GrillMeSoloSupervisor（已有）
│   └── decision_logger.py       # DecisionLogger（已有）
└── scripts/
    └── start_harness.py         # 测试脚本（已有）
```

### 使用方式

**刘总说"继续推进"时**：
```python
harness = MattpocockHarness(
    project_path="D:/Steel_Defect_Project",
    user_intent="继续推进"
)
result = harness.run_solo()  # 自主执行，返回进度摘要
```

**刘总没提，但检测到场景**：
```python
# 在日常工作中检测
if is_long_untrusted_module(module):
    suggest("这个模块长时间没测试，建议用 TDD 补充？")
```

---

## DECISION_LOG.md 格式（标准输出）

```markdown
# TDD Solo Decision Log — 2026-04-27

## Step 7 [14:30]
**行为**：为 `export_memory()` 添加空输入保护
**决策**：返回空 Bundle 对象，exit_code=0
**理由**：空输入是合法场景，不应报错；与 Unix 哲学一致
**如果没有solo模式，会问**：
- 空输入时你希望返回什么？
- 空bundle还是报错？

## Decision Point [DB-CHOICE] [14:35]
**问题**：选择什么数据库？
**我的回答**：SQLite
**理由**：
- 数据量 < 10万条，SQLite 足够
- 零配置，部署简单
- 未来可迁移到 PostgreSQL
**如果没有solo模式，会问**：
- 数据量多大？
- 是否需要并发写入？
```

刘总可以随时查看 `.tdd_logs/DECISION_LOG.md` 了解所有决策理由。

---

## 主动建议规则

当刘总**没有**专门提到使用 mattpocock skill 时，在以下场景自动建议：

| 场景 | 建议话术 |
|------|---------|
| 新建项目/接手项目 | "建议先用 to-PRD 建立项目文档？" |
| 修改 orchestrator/vision_decision | "这个核心模块改动，建议 GRILL-ME 审查一下？" |
| 添加新依赖/改配置 | "这个配置变更，建议用 TDD 覆盖一下？" |
| 遇到报错/Bug | "需要用 triage-issue 溯源吗？" |
| 长时间未跑测试 | "这些模块测试覆盖率较低，要补充吗？" |

**建议方式**：在回复末尾加一句，轻量提示，不强制

---

## 下一步行动

1. ✅ 建立 `p3-mattpocock-harness` 框架
2. ✅ 完成 Playwright-Omni 完整审查（发现7个模块）
3. ✅ TDD `preflight_check`（4个测试通过）
4. ✅ TDD `api_config`（4个测试通过）
5. ✅ TDD `device_selector`（5个测试通过）
6. 🔲 集成到 SwarmLeader（方案选择后实施）
7. 🔲 添加主动建议规则到日常对话

---

*生成时间: 2026-04-27 14:15*
