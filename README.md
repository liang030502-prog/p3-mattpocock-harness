# P3 Mattpocock Harness

> 整合 TDD + GRILL-ME + to-PRD 三大技能，支持 Solo 模式（无人值守自主推进）和协作模式（逐个问题确认）的 P3 Swarm 插件。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![GitHub release](https://img.shields.io/github/v/release/liang030502-prog/p3-mattpocock-harness)](https://github.com/liang030502-prog/p3-mattpocock-harness/releases)

---

## 🌟 概述

**P3 Mattpocock Harness** 是 P3 Swarm 架构下的一个多模式 AI 开发辅助插件，灵感来源于 Matt Pocock 的 TDD 方法论。它将**测试驱动开发（TDD）、设计追问审查（GRILL-ME）、产品需求文档生成（to-PRD）** 三大能力整合为一个可插拔的工具包。

### 核心特色

| 特性 | 说明 |
|------|------|
| 🤖 **Solo 模式** | 无人值守自主推进，所有决策自动记录 |
| 🤝 **协作模式** | 逐个问题确认，每步等反馈再推进 |
| 🎯 **TDD 红绿循环** | 自动执行 RED→GREEN 循环，记录测试与实现 |
| 🔍 **GRILL-ME 追问** | 苏格拉底式逐层追问，覆盖所有决策分支 |
| 📝 **to-PRD 生成** | 基于对话上下文自动生成产品需求文档 |
| 📋 **决策日志** | 所有决策理由持久化到 DECISION_LOG.md |

### 适用场景

- **代码审查**：对核心模块进行 TDD 覆盖，GRILL-ME 追问设计决策
- **新项目启动**：使用 to-PRD 生成项目文档，TDD 逐步推进实现
- **Bug 修复**：先用测试暴露问题（RED），再写修复（GREEN）
- **架构决策**：GRILL-ME 帮忙追问边界情况、权衡取舍、可逆性

---

## 🚀 快速开始

### 安装

```bash
git clone https://github.com/liang030502-prog/p3-mattpocock-harness.git
cd p3-mattpocock-harness

# （可选）安装到 Python 环境
pip install -e .
```

### 基本使用

```python
from p3_mattpocock_harness import MattpocockHarness

# 初始化 Harness
harness = MattpocockHarness(
    project_path="/path/to/your/project",
    user_intent="继续推进"  # 自动检测模式
)

# 激活
result = harness.activate()
print(f"模式: {result['mode']}")
print(f"状态: {result['status']}")
```

### 命令行演示

```bash
python scripts/start_harness.py
```

---

## 🎮 工作模式

### Solo 模式（无人值守）

触发词：`"继续推进"` / `"独自进行"` / `"不用问我"`

行为规则：
1. 所有原本要问用户的问题，先用自身判断回答
2. 每个决策写入 `DECISION_LOG.md`
3. 日志标注："**如果没有 solo 模式，会问**：..."
4. 每完成一个 RED→GREEN 循环，输出进度摘要
5. 遇到关键决策（依赖变更、架构调整）自动暂停

### 协作模式（默认）

- 每个决策点逐个问题确认
- 每步等用户反馈后执行
- 可随时说"继续推进"切换到 Solo 模式

### GRILL-ME 审查

触发词：`"审查"` / `"追问"` / `"grill"`

包含 6 个追问维度：
- **边界情况**：方案在什么情况下会失败？
- **依赖关系**：决策依赖什么前提？
- **权衡取舍**：为什么选 A 不选 B？
- **扩展性**：用户量 10x 会怎样？
- **可逆性**：这个决策多久能逆转？
- **盲点**：有什么理所当然但可能不对的？

### to-PRD 生成

触发词：`"PRD"` / `"文档"` / `"需求"`

将当前对话上下文合成完整 PRD 文档。

---

## 🏗️ 架构

```
┌─────────────────────────────────────────────────────┐
│  LEADER（to-PRD 整合）                               │
│  - 任务分解成 Phase                                 │
│  - 调用 Supervisor                                   │
│  - 最终 VerificationGate 验收                       │
└──────────────────────┬──────────────────────────────┘
                       │
        ┌──────────────┴──────────────┐
        ▼                             ▼
┌───────────────────────┐  ┌───────────────────────────┐
│ SUPERVISOR（GRILL-ME）  │  │ SUPERVISOR（TDDSoloEngine）│
│ 决策节点追问           │  │ RED→GREEN 循环管理        │
│ 记录判断理由           │  │ solo 模式自主执行          │
└───────────┬───────────┘  └─────────────┬───────────────┘
            │                          │
            │              ┌────────────┴────────────┐
            │              ▼                         ▼
            │       ┌────────────┐           ┌────────────┐
            │       │ WORKER     │           │ WORKER     │
            │       │ RED测试   │           │ GREEN实现  │
            │       └────────────┘           └────────────┘
            │              │                         │
            │              └─────────────┬───────────┘
            │                            ▼
            │                   ┌─────────────────┐
            │                   │ VERIFICATION    │
            │                   │ GATE            │
            │                   │ 每步质量检查    │
            │                   └─────────────────┘
            ▼
     ┌──────────────────┐
     │ DECISION_LOG.md  │
     │ 决策理由记录      │
     └──────────────────┘
```

### 组件说明

| 组件 | 文件 | 职责 |
|------|------|------|
| `MattpocockHarness` | `src/mattpocock_harness.py` | 主入口，模式检测与路由 |
| `TDDSoloEngine` | `src/solo_engine.py` | Solo 模式 RED→GREEN 循环 |
| `GrillMeSoloSupervisor` | `src/grill_me_supervisor.py` | GRILL-ME 追问式审查 |
| `DecisionLogger` | `src/decision_logger.py` | 决策日志持久化 |
| `SoloState` | `src/decision_logger.py` | Solo 模式断点状态 |

---

## 📄 决策日志格式

所有决策自动写入 `DECISION_LOG.md`：

```markdown
# TDD Solo Decision Log — 2026-04-27

## Step 7 [14:30]
**行为**：为 `export_memory()` 添加空输入保护
**决策**：返回空 Bundle 对象，exit_code=0
**理由**：空输入是合法场景，不应报错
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
```

---

## 📁 项目结构

```
p3-mattpocock-harness/
├── README.md                       # 本文件
├── LICENSE                         # MIT 许可证
├── PKG-INFO                        # 包信息
├── setup.py                        # Python 安装脚本
├── pyproject.toml                  # 项目元数据
├── P3_INTEGRATION_PLAN.md          # 整合方案文档
├── SKILL.md                        # OpenClaw 技能定义
├── src/
│   ├── __init__.py                 # 包入口，导出所有类
│   ├── mattpocock_harness.py       # 主类：MattpocockHarness
│   ├── solo_engine.py              # TDDSoloEngine：Solo RED→GREEN
│   ├── grill_me_supervisor.py      # GrillMeSoloSupervisor：追问审查
│   └── decision_logger.py          # DecisionLogger + SoloState
└── scripts/
    ├── start_harness.py            # 启动/演示脚本
    └── test_plugin.py              # 插件测试脚本
```

---

## 🧪 开发

```bash
# 克隆仓库
git clone https://github.com/liang030502-prog/p3-mattpocock-harness.git
cd p3-mattpocock-harness

# 运行演示
python scripts/start_harness.py
```

### 添加新组件

1. 在 `src/` 下创建新的模块
2. 在 `src/__init__.py` 中导出
3. 在 `MattpocockHarness` 中注册

---

## 🔗 相关项目

- [P3 Swarm Leader](https://github.com/liang030502-prog) — P3 多 Agent 协作框架
- [mattpocock-grill-me](https://github.com/liang030502-prog) — GRILL-ME 追问技能
- [mattpocock-tdd](https://github.com/liang030502-prog) — TDD 红绿重构技能
- [mattpocock-to-prd](https://github.com/liang030502-prog) — PRD 生成技能

---

## 📝 许可证

[MIT](LICENSE) © 2026 liang030502-prog
