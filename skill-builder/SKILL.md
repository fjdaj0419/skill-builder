---
name: skill-builder
description: "把重复流程、提示词、SOP 或脚本，做成可安装、可触发、可复测的 Agent Skill 包：先让用户自由描述，再按解剖结构做 7 组访谈，产出 brief、SKILL.md、可选脚本/资料/素材，跑完 R1–R4 复测后交付。Use when the user asks to 做一个 skill / 把流程沉淀成技能 / 创建 skill / 技能包 / 造技能 / 生成 SKILL.md / 复测 skill。Do not use for 单次提示词优化、写普通文档、总结翻译、只要一段 prompt、改进他人已有 skill（v1 不含 Improve）。"
---

# Skill Builder

## 目标

把**一次真实做过的事**，压成一个可安装、可触发、可复测的 skill 包。产出物是文件，不是建议。

本 skill 只做两件事：**Create**（新建）与**复测**（Create 的闭环）。不改进他人已有 skill，不做单次提示词优化。

## 交互铁律

1. **一轮只问一组**，每轮最多 3 问（可多轮）；先给选项，再给默认值。
2. 用户答"不知道" → 用推荐值并标 `[默认]`，写入 brief，复测阶段可改。
3. 用户答"随便 / 你定" → 按第 1 组定下的类型给推荐组合，并说明理由（一句话）。
4. **不替用户做权限决定**：写、删、发布、付费、`git push` 一律默认"否"，逐项确认。
5. **冲突当场报**（如"要联网"与"数据不能外传"），不静默取舍。
6. 每轮结束更新 `brief.md`；用户可随时说"看方案"，输出当前 brief 摘要。

## 流程

### Step 0 自由描述（不打断）

只问一句：**"这个 skill 是干什么的？你在什么场景下会想用它？"**

只记录、不追问。从中抽取四项作为后续访谈的预填值：**动词**（做什么）、**对象**（对什么做）、**场景**（什么时候）、**频率**（多久一次）。已答过的不重问。

### Step 1–7 分组访谈

按 [references/interview.md](references/interview.md) 逐组提问，一组一落 brief：

| 组 | 主题 | 关键产出 |
|---|---|---|
| 1 | 作用、使用者、类型 | 一句话能力、类型（决定骨架）、成功判据 |
| 2 | 什么时候触发 | 正例原话、排除项、中英关键词 |
| 3 | 边界要求 | 不做的事、输入/输出契约、权限、失败策略 |
| 4 | 依赖 | 外部工具、references、脚本、素材、环境、密钥 |
| 5 | 平台 / 框架 | 勾选平台（全保留，用户选）、字段、安装位置、打包 |
| 6 | GitHub | 传不传、仓库信息、仓库内容、release、敏感信息扫描 |
| 7 | 补充 + 回读 | 坑与偏好、brief 逐条确认 |

### Step 8 回读确认

把 brief 压成一页，**逐条**念给用户（不是问"我理解得对吗"）。用户改哪条改哪条；确认后 `status: confirmed`。**未确认不进入生成。**

### Step 9 生成

按 brief 推导文件，顺序固定：

1. 先写 `description`（触发是生死线，规则见 [references/generation-rules.md](references/generation-rules.md) §3.3）。
2. 再写 `SKILL.md` 正文，按 [references/generation-rules.md](references/generation-rules.md) §3 的段落模板（唯一事实源）。
3. 按需生成 `scripts/`、`references/`、`assets/`、`templates/`、`evals/`。
4. 多平台时**单源正文 + 适配层**，平台差异查 [references/host-matrix.md](references/host-matrix.md)；不为每个平台复制一份正文。

### Step 10 复测

**先问再做**（不得跳过）：

1. 运行 `python3 scripts/test_skill.py <skill-dir> --brief <brief.md> --plan`，把计划原样念给用户：R1 几条触发用例、R2 几项结构检查、R3 几个脚本、R4 需人工。
2. 问用户：**"是否开始测试？"** 同意才继续；不同意则记录"未测试"，直接进 Step 11。

用户同意后：

```bash
python3 scripts/test_skill.py <skill-dir> --brief <brief.md> --yes
```

| 退出码 | 含义 | 下一步 |
|---|---|---|
| 0 | R1/R2/R3 全过 | **恭喜用户 🎉**，报三项数字与报告路径 |
| 1 | 有失败项 | 列出失败项，问 **"要不要修？"**；要修 → 按失败层回对应组修完重跑；不修 → 记录并标注"未通过测试" |
| 2 | 未确认 | 回到第 2 步，先问用户 |
| 3 | 缺产物 | 回 Step 9 补齐 `SKILL.md` / `evals/cases.yaml` |

失败回改对应：R1 → 第 2 组（description）；R2 → 按检查项回 §3/§4/§8 或 P1；R3 → 第 4 组（脚本）。

**R4 盲读**不自动跑：另起一个不知情的 agent 只读 `SKILL.md`，复述"输入→步骤→产出→失败处理"，结论写入报告。

### Step 11 交付

- 安装：按 [references/host-matrix.md](references/host-matrix.md) 给路径与命令。
- 打包：生成 `dist/build.sh` 与打包命令（需用户确认后执行，产出 `.skill` zip）；或目录直装。
- GitHub：**只生成仓库文件与命令，不代执行建仓/推送**；执行前逐次确认。

## 输出契约

**必出**：`brief.md`、`<skill-name>/SKILL.md`、生成报告（含复测记录）。
**按需**：`scripts/`、`references/`、`assets/`、`evals/`。
**可选**：GitHub 仓库文件 + 命令清单。
**禁止**：skill 目录内放 `README`/`CHANGELOG`/`QUICK_REFERENCE`/`INSTALL`/`CONTRIBUTING`；写入密钥；为"支持但未验证"的平台生成适配层。

## 权限与安全

允许：只写用户指定的输出目录与目标 skill 目录
禁止：禁止联网、禁止调用付费接口、禁止推送、禁止修改用户原文件
密钥：无（只读环境变量）

## 失败处理

| 现象 | 处理 |
|---|---|
| 用户答不出关键项 | 给推荐值 + `[默认]` 标记，写进 brief，复测时校验 |
| 判断为一次性任务 | 说明"做成 prompt 更快"，用户坚持才继续 |
| 权限与隐私冲突 | 停下来让用户二选一，不做折中 |
| 平台不支持所选字段 | 标注"该平台会忽略/校验失败"，由用户决定保留与否 |
| 复测不过 | 定位到组回改；同一处改 2 次仍不过，回头质疑 brief |
| 资料超 `max_words` | 按 generation-rules R6 拆分；无法拆则要求给检索关键词，写进 S11"检索"行 |

## 资源

- [references/interview.md](references/interview.md) — 7 组问题库、选项、跳转逻辑
- [references/host-matrix.md](references/host-matrix.md) — 平台路径、字段、打包、验证状态
- [references/generation-rules.md](references/generation-rules.md) — brief → 目录/段落/脚本/evals 的推导规则
- [references/method.md](references/method.md) — 设计依据与反模式
- [references/quality-gates.md](references/quality-gates.md) — 14 项自检的人读版与验收口径
- [brief.template.md](brief.template.md) — 唯一输入模板
- `evals/self-cases.yaml` — 本 skill 自身的触发用例（R1 人工对照）

## 工具

- 校验：`python3 scripts/validate_skill.py <skill-dir> [--brief <brief.md>] [--strict-refs] [--meta] [--json]`
- 脚手架：`python3 scripts/init_skill.py <name> --path <dir> [--with scripts,refs,assets,evals]`
- 打包：`python3 scripts/package_skill.py <skill-dir> [--out <dir>] [--force]`（先校验含 references 五节，通过才打包）
- 测试：`python3 scripts/test_skill.py <skill-dir> [--brief <brief.md>] --plan|--yes [--json]`（`--plan` 先给用户看，确认后 `--yes`）

退出码：0 通过 / 1 校验失败或测试未过 / 2 参数错误或未确认 / 3 前置不满足。
