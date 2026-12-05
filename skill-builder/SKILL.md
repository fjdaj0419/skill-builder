---
name: skill-builder
description: "把重复流程、SOP 或脚本沉淀成可复用的技能包，或把已有 skill 改好、只做复测：Create 新建先访谈再生成 brief、SKILL.md 与脚本；Improve 改进按十项特点诊断、打分、逐项修复并出改进报告；Retest 复测只跑 R1–R4 不出评分卡。当用户要求 做一个 skill / 把流程做成一个 skill / 把流程沉淀成技能 / 创建 skill / 生成 SKILL.md / 改进已有 skill / 优化已有 skill / 诊断打分 / 复测 skill 时使用；斜杠调用未指明模式时先问模式。不要用于 单次提示词优化、只回答什么是优秀 skill 的问答、写普通文档、总结翻译、与 skill 包无关的代码修改。"
---

# Skill Builder

## 目标

产出物是文件，不是建议。

本 skill 做三件事：**Create**（新建，把一次真实做过的事压成 skill）、**Improve**（改进已有 skill）、**Retest**（只测不改）。Create 的复测是它自己的闭环；Improve 与 Retest 复用同一套 R1–R4 后端。不做单次提示词优化。

## 调用与模式

### 三种模式

| 模式 | 一句话 | 入口 |
|---|---|---|
| Create 新建 | 从零做一个新 skill | 下面的 Step 0–11 |
| Improve 改进 | 把已有的 skill 改到合格 | [references/improve.md](references/improve.md) |
| Retest 复测 | 只测不改，不出评分卡 | Step 10 的单技能版 |

### 怎么定模式

1. **显式优先**：用户说了“新建 / 改进 / 复测”，按用户说的。
2. **斜杠先问**：`/skill-builder` 没带模式词，先列上面三个选项问；带了模式词就不再问，但模式仍要进 S0 第一行。
3. **先看事实**：先看目标目录在不在、有没有 `SKILL.md`，再看用户用了什么动词。
4. **一次一个**：给了多个目录只取第一个，回一句“先处理 A；B、C 先不动，需要再说”。
5. **模式定下不换**：要换就重走 S0。

**斜杠指定的模式不许偷改**：`/skill-builder improve` 指到不存在的目录 → 报“目录不存在”，退出码 3，不自动转 Create。

### S0 三行确认

顺序固定：**模式 → 对象 → 权限**。三行念给用户，可改任意一行；没被打回才进下一步。

1. 模式：Create 新建 / Improve 改进 / Retest 复测。
2. 对象：哪个目录；多个只取第一个。
3. 权限：只诊断（只看不改）/ 改副本 / 改原目录（先备份，每改一项问一次）。

## 交互铁律

1. **一轮只问一组**，每轮最多 3 问（可多轮）；先给选项，再给默认值。
2. 用户答"不知道" → 用推荐值并标 `[默认]`，写入 brief，复测阶段可改（Create 适用）。
3. 用户答"随便 / 你定" → 按第 1 组定下的类型给推荐组合，并说明理由（一句话）。
4. **不替用户做权限决定**：写、删、发布、付费、`git push` 一律默认"否"，逐项确认。
5. **冲突当场报**（如"要联网"与"数据不能外传"），不静默取舍。
6. 每轮结束更新 `brief.md`（Create 适用）；用户可随时说"看方案"，输出当前 brief 摘要。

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

**Retest 模式**直接走本步（单技能版）：报告命名 `report-<name>-<date>-retest.md`，只含 R1–R4，不出十项评分卡；用户要改，必须切 Improve 重走 S0。

### Step 11 交付

- 安装：按 [references/host-matrix.md](references/host-matrix.md) 给路径与命令。
- 打包：生成 `dist/build.sh` 与打包命令（需用户确认后执行，产出 `.skill` zip）；或目录直装。
- GitHub：**只生成仓库文件与命令，不代执行建仓/推送**；执行前逐次确认。

## Improve 流程（v2）

详细规则见 [references/improve.md](references/improve.md)，这里只留骨架：

S0 受理（三行确认）→ S1 基线 → S2 三分钟清单 → S3 十项深查 → S4 轻访谈（≤3 问）→ S5 归并定级 → S6 计划 → S7 确认 → S8 实施 → S9 复测 → S10 出 `-improve` 报告。

- **只诊断**：S0–S6 出计划后直接 S10，不动文件、不复测。
- **改副本**：可整轮改完再看 diff，每轮最多 3 项。
- **改原目录**：先备份；每执行一项修复前问一次，不设“整轮免问”。
- 评分 100 分（十项权重）、报告四节结构、与 Retest 的边界，都在 reference 里。

## 输出契约

**Create 必出**：`brief.md`、`<skill-name>/SKILL.md`、生成报告（含复测记录）。
**Improve 必出**：`report-<name>-<date>-improve.md`（评分卡、清单 10 问、计划与执行记录、复测对照）；改过才出改进后的目录与 diff 摘要。
**Retest 必出**：`report-<name>-<date>-retest.md`（只含 R1–R4，不含评分卡）。
**按需**：`scripts/`、`references/`、`assets/`、`evals/`。
**可选**：GitHub 仓库文件 + 命令清单。
**禁止**：skill 目录内放 `README`/`CHANGELOG`/`QUICK_REFERENCE`/`INSTALL`/`CONTRIBUTING`；写入密钥；为"支持但未验证"的平台生成适配层。

## 权限与安全

允许：只写用户指定的输出目录与目标 skill 目录；Improve 改原目录须先备份并逐项确认
禁止：禁止联网、禁止调用付费接口、禁止推送、禁止修改未经授权的原文件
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
| 给了多个 skill 目录 | 只取第一个，其余标注“先不动，需要再说” |
| 斜杠模式指向不存在的目录 | 报“目录不存在”，退出码 3，不转 Create |
| Improve 中途要换模式 | 停，回 S0 三行重新确认 |
| 同一会话第二次调用 | 按全新一次处理，不继承上次模式与授权 |

## 资源

- [references/interview.md](references/interview.md) — 7 组问题库、选项、跳转逻辑
- [references/host-matrix.md](references/host-matrix.md) — 平台路径、字段、打包、验证状态
- [references/generation-rules.md](references/generation-rules.md) — brief → 目录/段落/脚本/evals 的推导规则
- [references/method.md](references/method.md) — 设计依据与反模式
- [references/improve.md](references/improve.md) — Improve 的流程、100 分评分表、报告结构与 Retest 边界
- [references/quality-gates.md](references/quality-gates.md) — 14 项自检的人读版与验收口径
- [brief.template.md](brief.template.md) — 唯一输入模板
- `evals/self-cases.yaml` — 本 skill 自身的触发用例（R1 人工对照）

## 工具

- 校验：`python3 scripts/validate_skill.py <skill-dir> [--brief <brief.md>] [--strict-refs] [--meta] [--json]`
- 脚手架：`python3 scripts/init_skill.py <name> --path <dir> [--with scripts,refs,assets,evals]`
- 打包：`python3 scripts/package_skill.py <skill-dir> [--out <dir>] [--force]`（先校验含 references 五节，通过才打包）
- 测试：`python3 scripts/test_skill.py <skill-dir> [--brief <brief.md>] --plan|--yes [--json]`（`--plan` 先给用户看，确认后 `--yes`）

退出码：0 通过 / 1 校验失败或测试未过 / 2 参数错误或未确认 / 3 前置不满足。
