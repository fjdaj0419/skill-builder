<p align="left">
  <img src="assets/icon.svg" alt="skill-builder icon" width="72" height="72" />
</p>

# skill-builder

> 把重复流程、SOP 或脚本，做成可安装、可触发、可复测的 Agent Skill。

[中文](README.md) ｜ [English](README.en.md)

![skill-builder 横幅](assets/banner.svg)

## 🧩 简介

`skill-builder` 是一个"造 skill 的 skill"。它不替你写一段提示词，而是把一次真实做过的事，沿固定流程压成一个 skill 目录：

**自由描述 → 7 组访谈 → brief → 规则化生成 → 自动测试 → 交付**

v2 起支持三种模式：**Create 新建**（从零造）、**Improve 改进**（诊断 → 100 分评分 → 逐项修复）、**Retest 复测**（只测不改）。斜杠调用未指明模式时先问模式，中文说法同样识别。

它解决的问题是"流程沉淀"：你每周都在做发版、出报表、审文档、洗数据，但每次都要重新交代一遍。`skill-builder` 把这些交代固化成文件，让 Agent 下次自己照着做，并且能验证"做对了没有"。

**适合**：高频、步骤稳定、有明确输入输出的流程；手头已有但不够好的 skill。
**不适合**：一次性任务、单次提示词优化。

## ✨ 核心特性

| 特性 | 说明 |
|---|---|
| 访谈式采集 | 7 组问题（作用/使用者/类型、触发、边界、依赖、平台、分发、补充），每组最多 3 问，答案逐条落进 `brief` |
| brief 契约 | 一份 YAML 定义触发词、排除项、权限、依赖、平台、分发；字段有默认值并标注来源 |
| 规则化生成 | `brief` → 目录树 → 每段正文 → 脚本骨架 → 测试用例；规则见 `references/generation-rules.md`，不靠临场发挥 |
| 自动测试 | 一条命令跑 R1 触发、R2 结构、R3 脚本冒烟；先 `--plan` 给你看计划，确认后 `--yes` |
| 质量闸门 | `validate_skill.py` 20+ 项静态检查；不通过不打包 |
| 多平台 | 首版支持 DSH、Claude Code、通用 Agent Skills 包；其余平台标"支持但未验证" |
| 示例驱动 | `examples/pdf-rotate/` 是完整产物，从 brief 到报告可直接对照 |
| 三模式入口 | Create 新建 / Improve 改进 / Retest 复测；显式优先、斜杠先问、模式定下不换 |
| 改进已有 skill | Improve：十项诊断 + 100 分评分 + 逐项确认修复 + `-improve` 报告；只诊断路径不动文件、不复测 |

## 🧭 工作流

![工作流](assets/workflow.svg)

失败时回改对应组再重跑；R4 盲读由人工或子代理完成。

改进已有 skill 走 Improve：受理（三行确认）→ 基线 → 三分钟清单 → 十项深查 → 轻访谈 → 定级 → 计划 → 确认 → 实施 → 复测 → `-improve` 报告。规则见 `skill-builder/references/improve.md`。

## 📦 仓库结构

```
skill-builder/
├── README.md                  # 中文说明（本文件）
├── README.en.md               # English
├── assets/                    # 图示（banner / workflow / test）
├── .gitignore
├── skill-builder/             # 技能本体
│   ├── SKILL.md               # 入口：三模式（Create / Improve / Retest）
│   ├── brief.template.md      # 唯一输入契约
│   ├── references/
│   │   ├── interview.md       # 7 组问题库与跳转逻辑
│   │   ├── generation-rules.md# brief → 目录/段落/脚本/用例 的推导规则
│   │   ├── host-matrix.md     # 平台路径、字段、打包、验证状态
│   │   ├── method.md          # 设计依据与反模式
│   │   ├── improve.md         # Improve：S0–S10、100 分制、报告结构
│   │   └── quality-gates.md   # 14 项自检与 R1–R4
│   ├── scripts/
│   │   ├── validate_skill.py  # 结构校验（20+ 项）
│   │   ├── test_skill.py      # 自动测试（R1/R2/R3）
│   │   ├── init_skill.py      # 脚手架
│   │   └── package_skill.py   # 校验后打包 .skill
│   └── evals/self-cases.yaml  # 自身触发用例（3 正 / 3 负 / 3 近义）
└── examples/
    └── pdf-rotate/            # 端到端示例
        ├── brief.md
        ├── SKILL.md
        ├── scripts/rotate.py
        ├── evals/cases.yaml
        └── report.md
```

## ⚡ 安装

要求 Python 3.9+。

```bash
git clone git@github.com:fjdaj0419/skill-builder.git
cp -R skill-builder/skill-builder ~/.dsh/skills/skill-builder
```

Claude Code 用户把目标目录换成：

```bash
cp -R skill-builder/skill-builder ~/.claude/skills/skill-builder
```

安装后无需重启，Agent 的技能列表会自动发现；若未出现，检查目标目录下是否存在 `SKILL.md`。

## 🛠️ 使用

### 调用方式

大多数宿主支持直接用斜杠调用：

```text
/skill-builder
```

输入 `/` 后按名字选择即可；不支持斜杠的宿主，用下面的自然语言说法同样可以触发。

### 触发

对 Agent 说：

- "帮我把每周发版这套流程做成一个 skill"
- "写个技能，能自动检查 PDF 并转正"
- "把这个 SOP 沉淀成可复用的技能包，顺便跑一下复测"

它会先问一句"这个 skill 是干什么的"，再开始 7 组访谈。

### 命令行

```bash
# 结构校验（生成后、交付前）
python3 skill-builder/scripts/validate_skill.py <skill-dir> [--brief <brief.md>] [--strict-refs]

# 自动测试：先看计划，确认后执行
python3 skill-builder/scripts/test_skill.py <skill-dir> --brief <brief.md> --plan
python3 skill-builder/scripts/test_skill.py <skill-dir> --brief <brief.md> --yes

# 脚手架
python3 skill-builder/scripts/init_skill.py <name> --path <dir> --with scripts,refs,evals

# 校验通过后打包为 .skill（zip）
python3 skill-builder/scripts/package_skill.py <skill-dir> [--out <dir>]
```

### 测试流程

1. `--plan` 打印测试范围：R1 几条、R2 几项、R3 几个脚本、R4 需人工。
2. 脚本在无 `--yes` 时以退出码 `2` 拒绝运行，强制先向用户确认。
3. 退出码 `0`：通过，输出 `PASS 🎉`；`1`：有失败项，列出回改建议；`3`：缺产物。

## 🧪 示例：pdf-rotate

`examples/pdf-rotate/` 是一次完整走查的产物：

- `brief.md`：3 条正例、3 条排除项、输出路径规则、3 条成功判据
- `SKILL.md`：3 步工作流、8 行失败表、3 条可执行验收
- `scripts/rotate.py`：`--help` 退出 0，支持 `--overwrite`，拒绝输出=输入
- `evals/cases.yaml`：3 正 / 3 负 / 3 近义 / 3 输出用例
- `report.md`：R1–R4 记录与命令证据

复现：

```bash
python3 skill-builder/scripts/validate_skill.py examples/pdf-rotate \
  --brief examples/pdf-rotate/brief.md --strict-refs

python3 skill-builder/scripts/test_skill.py examples/pdf-rotate \
  --brief examples/pdf-rotate/brief.md --yes
```

## ✅ 自测与校验

| 对象 | 命令 | 结果 |
|---|---|---|
| 自身结构 | `validate_skill.py skill-builder --meta` | 15/15 |
| 示例结构 | `validate_skill.py examples/pdf-rotate … --strict-refs` | 21/21 |
| 示例测试 | `test_skill.py examples/pdf-rotate … --yes` | `PASS 🎉 R1 9/9 · R2 21/21 · R3 1/1` |

![测试结果](assets/test-pass.svg)

R1–R4 的含义：

| 层 | 测什么 | 自动化 |
|---|---|---|
| R1 触发 | 正例必中、负例不中、近义不误触 | 启发式判定（描述覆盖 + 排除项命中） |
| R2 结构 | frontmatter、命名、引用、体量、禁名、用例覆盖 | 全自动 |
| R3 执行 | 脚本 `--help` 退出 0、样例可跑 | 全自动 |
| R4 盲读 | 不知情 agent 只读 `SKILL.md` 复述流程 | 人工/子代理 |

> R1 是启发式预判，用于快速回归；争议样本仍建议人工或模型复核。

## 🆚 与 skill-creator 的边界

| 维度 | skill-creator | skill-builder |
|---|---|---|
| 形态 | 以创建指南、最佳实践为主 | 可执行的流水线：访谈 + 规则 + 工具 |
| 输入 | 你已有的想法或材料 | 7 组访谈产出的 `brief` |
| 产出 | `SKILL.md` 与资源建议 | 完整包 + 测试用例 + 生成报告 |
| 验证 | 结构/最佳实践检查 | 一条命令跑 R1–R3，R4 盲读 |
| 适用 | 想快速了解"怎么写" | 想把流程沉淀并长期维护 |

两者不冲突：先用 `skill-creator` 建立判断力，再用 `skill-builder` 把流程落成可维护的包。

## 🌍 平台支持

| 平台 | 状态 |
|---|---|
| DeepSeek Harness（DSH） | 首版支持，已验证安装路径 |
| Claude Code | 首版支持，字段与路径已覆盖 |
| 通用 Agent Skills 包 | 首版支持（结构约定） |
| Codex / Cursor / OpenClaw / Hermes 等 | 支持但未验证，不生成适配层 |

## ⚠️ 限制

- v2 起支持 **Create / Improve / Retest**；Improve 默认只诊断或改副本，改原目录需备份并逐项确认。
- R1 为启发式判定，不等同真实模型路由。
- R4 需要人工/子代理执行，未自动化。
- 未在 Windows 上验证；`shasum` 在 Linux 需换 `sha256sum`。

## 📝 待补充

- **LICENSE**：(待补充：开源许可证尚未选定)
- **版本号**：(待补充：尚未在仓库中声明版本)
- **贡献指南**：(待补充：CONTRIBUTING 尚未编写)
