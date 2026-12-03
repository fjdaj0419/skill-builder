# skill-builder

把重复流程、提示词、SOP 或脚本，做成**可安装、可触发、可复测**的 Agent Skill 包。

一个 skill 工厂：先让你自由描述，再按结构做 7 组访谈 → 产出 `brief` → 按规则生成 `SKILL.md` / 脚本 / 资料 / 用例 → 自动测试 → 通过后交付。

## 它解决什么

- 不是"帮你写一段提示词"，而是产出**一个能装进 Agent 的 skill 目录**
- 每条规则可执行：brief 字段 → 目录树 → 每段写什么 → 脚本骨架 → 测试用例
- 自带质量闸门：结构校验 + 触发测试 + 脚本冒烟 + 盲读复测

## 安装

```bash
git clone git@github.com:fjdaj0419/skill-builder.git
cp -R skill-builder/skill-builder ~/.dsh/skills/skill-builder
```

（Claude Code 用户把目标目录换成 `~/.claude/skills/skill-builder`。）

## 使用

对 Agent 说：

> 帮我把每周发版这套流程做成一个 skill

它会先问一句"这个 skill 是干什么的"，然后按 7 组访谈收集：作用/使用者/类型、触发、边界、依赖、平台、GitHub、补充。

产出后可跑测试：

```bash
# 先看计划（不执行）
python3 skill-builder/scripts/test_skill.py <skill-dir> --brief <brief.md> --plan

# 用户确认后执行
python3 skill-builder/scripts/test_skill.py <skill-dir> --brief <brief.md> --yes
```

- 通过：`PASS 🎉 R1 9/9 · R2 21/21 · R3 1/1`
- 未通过：列出失败项与回改建议，问你要不要修

## 目录

```
skill-builder/
├── SKILL.md                 # 入口：7 组访谈 + 生成 + 复测流程
├── brief.template.md        # 唯一输入契约
├── references/
│   ├── interview.md         # 问题库与跳转逻辑
│   ├── generation-rules.md  # brief → 目录/段落/脚本/用例 的推导规则
│   ├── host-matrix.md       # 平台路径、字段、打包
│   ├── method.md            # 设计依据与反模式
│   └── quality-gates.md     # 14 项自检与 R1–R4
├── scripts/
│   ├── validate_skill.py    # 结构校验（20+ 项）
│   ├── test_skill.py        # 自动测试（R1/R2/R3）
│   ├── init_skill.py        # 脚手架
│   └── package_skill.py     # 校验后打包 .skill
└── evals/self-cases.yaml    # 自身触发用例
```

## 示例

`examples/pdf-rotate/` 是一个真实产物：访谈 brief、生成的 SKILL.md、脚本、测试用例与生成报告。

```bash
python3 skill-builder/scripts/validate_skill.py examples/pdf-rotate --brief examples/pdf-rotate/brief.md --strict-refs
# PASS 21/21
```

## 要求

- Python 3.9+
- 生成带脚本的 skill 时，按该 skill 的 `deps.env` 自备依赖

## 说明

v1 只做 **Create + 复测**，不含"改进他人已有 skill"。平台首版覆盖 DSH、Claude Code、通用 Agent Skills 包；其余平台在 `host-matrix.md` 标为"支持但未验证"。
