# 生成引擎规则（Generation Rules）

> 版本：v0.5（R4 盲读复审要求：工作流去重、调用契约、失败表补全）｜ 输入：`brief.md`（[../brief.template.md](../brief.template.md)）｜ 输出：skill 目录、全部文件、生成报告
> 本文件是 Step 9 的**唯一事实源**。

---

## 0. 前置与基线

### 0.1 门禁（未通过不生成任何文件）

| ID | 条件（可判定） | 动作 |
|---|---|---|
| G0 | `status != confirmed` | 停止，输出待确认清单 |
| G1 | `identity.name` 不匹配 `^[a-z0-9][a-z0-9-]*$` | 规范化；仍为空→`skill-<yyyymmdd>` `[默认]` |
| G2 | `identity.one_liner` 或 `purpose.io` 为空 | 停止，回第 1 组 |
| G3 | 规范化后 `len(triggers.include) < 3` | 停止，回第 2 组 |
| G4 | 规范化后 `len(triggers.exclude) < 2`，或 `bias=avoid_false_positive` 且 `< 3` | 停止，回第 2 组 |
| G5 | `permissions.network=true` 且 `privacy=有` | 停止，二选一 |
| G6 | `deps.refs` 任一项缺 `source` 或 `source` 去空白后 <50 字符 | 停止，回第 4 组 |
| G7 | `frequency=one-off` 且 `deps` 任一非空（含 tools/env/refs/scripts/assets/templates/secrets） | 停止，要求改用 prompt 并清空 deps 后再做 |
| G8 | `mode` 含 `file_type` 且规范化后 `triggers.file_extensions` 为空 | 停止，回第 2 组补扩展名 |
| G9 | `bias=avoid_false_negative` 且规范化后 `len(triggers.synonyms) < 5` | 停止，回第 2 组补同义词 |

### 0.2 规范基线

1. `SKILL.md` 唯一入口；多平台 frontmatter 仅 `name`、`description`。
2. "何时使用/不使用"只在 `description`；正文禁止 `When to use`。
3. 三层渐进披露：元数据 → 正文 → `references/`、`scripts/`、`assets/`、`templates/` 按需读。
4. 引用只深一层；正文 ≤500 行（生成后按实际行数统计，§12 #6）。
5. 禁文件名 `README`、`CHANGELOG`、`QUICK_REFERENCE`、`INSTALL`、`CONTRIBUTING`（大小写不敏感）；扫描范围 = skill 根 + `references/` + `scripts/` + `evals/`；`assets/`、`templates/` 内素材除外。
6. 脚本可复跑；密钥只读环境变量，不落盘、不打印。

### 0.3 暂定策略（非规范结论）

| 项 | 策略 |
|---|---|
| `name` ≤64、`description` ≤500 字符 | 本引擎上限；**（待补充：标准 skill 规范的具体条目）** |
| 未知 frontmatter 字段 | host-matrix 标"未知/不支持"的一律删除（P1）；标"观察到使用"的仅单平台可按 P3 追加 |
| `.skill` 包结构 | zip 根为 `<name>/`；v1 只生成 `build.sh`，不产出 zip（P6） |
| Claude Code 插件市场 | v1 不覆盖；**（待补充：标准 skill 规范的具体条目）** |

### 0.4 流水线

```
D0 规范化(N0–N5) → D1 门禁(G0–G9) → D2 类型与段落集(§3.2)
→ D3 产物清单(F) → D4 refs(R) → D5 scripts(SC) → D6 assets/templates(A)
→ D7 evals(E) → D8 平台(P) → D9 GitHub(H) → D10 自检(§12) → D11 报告(§13)
```

**回写规则**：brief 不回改；F 清单只增不减，D4–D9 新增文件必须回写；目录树由最终 F 反推。

**覆盖优先级**：`G 门禁` > `P8 pure_prompt` > `B-01 一次性` > 常规。

---

## 1. 输入契约

| # | 字段 | 类型 | 取值 | 必需 | 缺省 | 消费位置 |
|---|---|---|---|---|---|---|
| 1 | `status` | E | `draft`/`confirmed` | 是 | `draft` | G0 |
| 2 | `updated` | S | `YYYY-MM-DD` | 否 | 生成日 | 报告 |
| 3 | `source` | S | 文本 | 否 | 空 | 报告 |
| 4 | `identity.name` | S | `^[a-z0-9][a-z0-9-]*$` | 是 | G1 | 目录、frontmatter |
| 5 | `identity.one_liner` | S | "把 X 变成 Y" | 是 | — | G2、description、S1 |
| 6 | `identity.type` | E | `process`/`generate`/`analyze`/`integrate`/`knowledge`/`hybrid` | 是 | `process` `[默认]` | §3.2 |
| 7 | `identity.main_type` | E | 不含 `hybrid` | `hybrid` 时是 | `process` `[默认]` | §3.2 |
| 8 | `purpose.io` | S | "输入 → 输出" | 是 | — | G2、S1、S4、S5 |
| 9 | `purpose.examples` | L[O] | `{input, output}` | 否 | `[]` | S8、H7 |
| 10 | `purpose.success_criteria` | L[O] | `{text, check: manual\|script}` | 否 | `[{text:"产出文件存在且可打开",check:"manual"}]` `[默认]` | S5、S7、E5 |
| 11 | `users.who` | E | `self`/`team`/`client`/`public` | 否 | `self` | S10 禁止项宽严（§3.1 S10） |
| 12 | `users.frequency` | E | `daily`/`weekly`/`occasional`/`one-off` | 否 | `occasional` | E0、B-01 |
| 13 | `users.evidence` | L | 文本 | 否 | `[]` | 报告 §2 |
| 14 | `triggers.mode` | L | `task_verb`/`file_type`/`role`/`keyword`/`tool_present`/`explicit_only` | 否 | `[task_verb]` | §3.3、S3 |
| 15 | `triggers.include` | L | ≥3 条原话 | 是 | — | G3、description、E2 |
| 16 | `triggers.exclude` | L | ≥3（`avoid_false_negative` 时 ≥2） | 是 | — | G4、S1、S6、E3 |
| 16.1 | `triggers.file_extensions` | L | `pdf`/`docx`/`xlsx`… | `mode` 含 `file_type` 时 | `[]` | G8、§3.3 |
| 16.2 | `triggers.synonyms` | L | ≥5 条 | `bias=avoid_false_negative` 时 | `[]` | G9、§3.3 |
| 17 | `triggers.lang` | E | `zh`/`en`/`both` | 否 | `zh` | §3.3 |
| 18 | `triggers.bias` | E | `avoid_false_positive`/`avoid_false_negative` | 否 | `avoid_false_positive` | G4、§3.3 |
| 19 | `boundaries.dont` | L | 1–5 条 | 否 | `exclude` 前 2 条 `[推导]` | S1、S6 |
| 20 | `boundaries.input` | S | 分号/顿号分隔 | 否 | `"输入文件或路径"` `[默认]` | S4 |
| 21 | `boundaries.output.spec` | S | 格式/命名/必填/语言 | 否 | `"另存新文件，不覆盖原文件"` `[默认]` | S7、S10 |
| 21.1 | `boundaries.output.path_rule` | S | 输出路径解析规则 | 否 | `"用户指定；缺省为输入同目录、另存新文件名加处理后缀"` `[默认]` | S4、S10 |
| 22 | `boundaries.output.writes_files` | B | | 否 | `true` | S10 |
| 23 | `permissions.read` | L | 路径模式 | 否 | `[]` | S10 |
| 24 | `permissions.write` | L | 路径模式；空=用户指定路径或按输出位置推导的默认路径 | 否 | `[]` | S10 |
| 25 | `permissions.network` | B | | 否 | `false` | G5、K-02 |
| 26 | `permissions.paid_api` | B | | 否 | `false` | K-03 |
| 27 | `permissions.git_push` | B | | 否 | `false` | S10、H2 |
| 28 | `boundaries.failure` | E | `retry_n`/`degrade`/`stop_and_report` | 否 | `stop_and_report` | S3、S5、S9 |
| 29 | `boundaries.privacy` | E | `有`/`无` | 否 | `无` | G5、K-01、S10 |
| 30 | `deps.tools` | L[O] | `{name, check_cmd, out, network, paid}` | 否 | `[]` | S3、S5、K-02、K-03 |
| 31 | `deps.refs` | L[O] | `{file, source, when, max_words, title}` | 否 | `[]` | §4、S11 |
| 32 | `deps.scripts` | L[O] | `{name, args, out, idempotent, lang, author, when}` | 否 | `[]` | §5、S11 |
| 33 | `deps.assets` | L[O] | `{file, source, purpose}` | 否 | `[]` | §6、S11 |
| 34 | `deps.templates` | L[O] | `{file, source, when}` | 否 | `[]` | §6 |
| 35 | `deps.env` | S | OS/运行时/依赖 | 否 | 空 | S3 |
| 36 | `deps.secrets` | L | 环境变量名 | 否 | `[]` | S10、SC4 |
| 37 | `platforms.list` | L | `dsh`/`claude-code`/`generic`/`prompt`/其他 | 否 | `[generic]` | §8、N1 |
| 38 | `platforms.strategy` | E | `single_source_plus_adapter` | 否 | 该值 | P2 |
| 39 | `platforms.fields` | L | `allowed-tools`/`argument-hint`/`version`/`license`/`metadata`/`user-invocable` | 否 | `[]` | P1、P3 |
| 40 | `platforms.install` | E | `user`/`project` | 否 | `user` | P5 |
| 41 | `platforms.package` | E | `dir`/`skill-zip`/`both` | 否 | `dir` | P6 |
| 42 | `platforms.pure_prompt` | B | | 否 | `false` | P8 |
| 43 | `dist.github` | E | `none`/`private`/`public` | 否 | `none` | §9 |
| 44 | `dist.repo` | S | `owner/name` | `github≠none` 时是 | `<user>/<name>-skill` `[默认]` | H1 |
| 45 | `dist.license` | E | `MIT`/`Apache-2.0`/`private` | 否 | 公开→`MIT`，私有→`private` | H3 |
| 46 | `dist.contents` | L | `skill`/`readme`/`examples`/`ci` | 否 | `[skill]` | H1、H4、H7 |
| 47 | `dist.release` | B | | 否 | `false` | H5 |
| 48 | `dist.scan` | B | `true`/`false`（false 仅允许私有仓库，见 K-18） | 否 | `true` | H6、K-18 |
| 49 | `notes` | L | 文本 | 否 | `[]` | S9 |

**规范化**

- **N0（缺省补齐）**：凡 §1「缺省」列有值者一律补齐（下列为主要项），标注随 §1：默认值标 `[默认]`、由其他字段计算所得标 `[推导]`——`status=draft`、`updated=生成日`、`source=""`、`users.evidence=[]`、`identity.type=process`、`users.who=self`、`users.frequency=occasional`、`triggers.mode=[task_verb]`、`triggers.bias=avoid_false_positive`、`triggers.lang=zh`、`triggers.file_extensions=[]`、`triggers.synonyms=[]`、`boundaries.dont=exclude[:2]`、`boundaries.input="输入文件或路径"`、`boundaries.output={spec:"另存新文件，不覆盖原文件",writes_files:true,path_rule:"用户指定；缺省为输入同目录、另存新文件名加处理后缀"}`、`boundaries.failure=stop_and_report`、`boundaries.privacy=无`、`permissions.*=false/[]`、`deps.*=[]`、`deps.env=""`、`platforms.list=[generic]`、`platforms.strategy=single_source_plus_adapter`、`platforms.fields=[]`、`platforms.install=user`、`platforms.package=dir`、`platforms.pure_prompt=false`、`dist.github=none`、`dist.repo=<user>/<name>-skill`、`dist.contents=[skill]`、`dist.license`（`github=private` 时 `private`，否则 `MIT` `[推导]`）、`dist.release=false`、`dist.scan=true`、`notes=[]`、`purpose.success_criteria=[{text:"产出文件存在且可打开",check:"manual"}]`、`purpose.examples=[]`。无缺省字段 `include`/`exclude`/`one_liner`/`io` 缺失时置空，交 G2–G4 停止；`identity.name` 交 G1。
- **N1**：枚举转小写；`platforms.list` 含 `prompt` → 移除该项并置 `pure_prompt=true` `[推导]`；`file_extensions` 去前导点并小写；`synonyms` 去空去重；非法枚举值**替换为 §1 缺省值并标 `[默认]`**；无缺省字段（`include`/`exclude`/`one_liner`/`io`）置空，交 G2–G4。
- **N2**：旧格式兼容（字符串→对象，逐类型固定）：

| 旧值 | 新值 |
|---|---|
| `deps.tools: ["foo --v"]` | `{name:"foo --v", check_cmd:"", out:"执行结果", network:false, paid:false}` |
| `deps.refs: ["a.md"]` | `{file:"a.md", source:"", when:"", max_words:10000, title:"a"}` |
| `deps.scripts: ["x.py"]` | `{name:"x.py", args:"", out:"执行结果", idempotent:true, lang:"python", author:"agent", when:"按工作流调用"}` |
| `deps.assets: ["a.png"]` | `{file:"a.png", source:"", purpose:"按输出规范使用"}` |
| `deps.templates: ["t.md"]` | `{file:"t.md", source:"", when:""}` |
| `success_criteria: ["页数不变"]` | `{text:"页数不变", check:"manual"}` |
| `examples: ["场景"]` | `{input:"场景", output: io.out}` |
| `boundaries.output: "另存新文件"` | `{spec:"另存新文件", writes_files:true}` |
- **N3**：`permissions` 缺键补 `false`/`[]`；`deps.*` 缺键补 `[]`，但 `deps.env` 补空字符串 `""`；列表去重保序。
- **N4**：引擎填入值分两类并记录：`[默认]`=用户未答取预设；`[推导]`=由其他字段计算得出。二者全部进报告 §3。
- **N5**：`permissions.write=[]` 的语义固定为"用户指定路径，或按「输出位置」推导的默认路径"，不是"禁止写盘"。

---

## 2. 产物闭包与目录树

### 2.1 文件清单

| ID | 路径 | 条件 |
|---|---|---|
| F1 | `<workspace>/<name>/SKILL.md` | `pure_prompt=false` |
| F2 | `<workspace>/<name>/references/<slug>.md` | `deps.refs` 非空 |
| F3 | `<workspace>/<name>/scripts/<slug>.<ext>` | `deps.scripts` 非空，或 SC6 |
| F4 | `<workspace>/<name>/assets/**` | `deps.assets` 非空，或 A2 |
| F5 | `<workspace>/<name>/templates/**` | `deps.templates` 非空 |
| F6 | `<workspace>/<name>/evals/cases.yaml` | E0 为真 |
| F7 | `<workspace>/<name>-dist/build.sh` | `package ∈ {skill-zip,both}` 且 `pure_prompt=false` |
| F8 | `<workspace>/<name>-repo/**` | `github≠none` 且 `pure_prompt=false` |
| F9 | `<workspace>/report-<name>-<YYYYMMDD>.md` | G0–G9 全部通过（任一 G 停止时只输出待确认清单，不写 F9） |
| F10 | `<workspace>/prompt-<name>.md` | `pure_prompt=true` |
| F11 | `<workspace>/<name>.bak-<date>/**` | K-09 触发 |

`<workspace>` = `brief.md` 所在目录；F7–F11 均在 skill 目录之外。

### 2.2 目录树（由 F 反推）

```
<workspace>/
├── brief.md
├── report-<name>-<date>.md
├── prompt-<name>.md             # F10
├── <name>.bak-<date>/           # F11
├── <name>/
│   ├── SKILL.md
│   ├── references/*.md          # F2
│   ├── scripts/*                # F3
│   ├── assets/**                # F4
│   ├── templates/**             # F5
│   └── evals/cases.yaml         # F6
├── <name>-dist/build.sh         # F7
└── <name>-repo/                 # F8
```

### 2.3 组合速查

| 组合 | 产物 |
|---|---|
| 最小（纯文档） | F1+F9 |
| 文档型 | F1+F2+F9 |
| 脚本型 | F1+F3+F9 |
| 完整型 | F1–F6+F9 |
| 一次性 | F1+F9（F2–F8 全部不生成） |
| 纯 prompt | F9+F10（F1–F8 不生成） |
| 公开仓库 | 常规 + F8 |
| 打包 | 常规 + F7（不产出 zip） |

---

## 3. `SKILL.md` 推导

### 3.1 段落模板与填充算法

**S1 目标**
```
把 {io.in} 变成 {io.out}。仅处理 {scope}，不处理 {neg}。
```
- `io.in` / `io.out` = `purpose.io` 按 `→` 切分，去空白。
- `scope` = `io.in` 取首个 `的` 之前部分；无 `的` 取 `io.in` 全部；超过 12 字取前 11 字 + `…`。
- `neg` = `boundaries.dont[0]`，空则 `triggers.exclude[0]`；二者皆空则删去"不处理…"分句并标 `[推导]`。

**S3 前置检查**（`deps.tools` 或 `deps.env` 非空时）
```
- 需要 {name}；检测：`{check}`；缺失时：{handle}。
- 环境：{env}；缺失时：{handle}。
```
- `check` = `deps.tools[].check_cmd`，缺省 `command -v {name 首 token}` `[推导]`。
- `handle` 由 `failure` 映射：`stop_and_report→停止并报告缺失项`；`degrade→降级继续并记录`；`retry_n→重试 1 次后停止`。
- 每个工具一行；`deps.env` 非空追加环境行。

**S4 输入**
```
- {item1}
- …
- {itemN}            # N = 3–5，仅输入项
- 缺失时：{failure 映射}   # 固定行，不计入 N
```
- `items` = `boundaries.input` 按 `[；;、\n]` 切分、去空、去重；取前 3–5 条。
- 不足 3 条时按顺序追加通用输入项，**补足到 3 条即停**：① `输入来源（文件/路径/文本）` ② `处理范围与限制`。
- 固定行之前插入一行：`- 输出位置：{output.path_rule}`。
- 超过 5 条截断，标 `[推导]`；末尾恒有一行`缺失时：{failure 映射}`（不计入 3–5 条）。

**S5 工作流**（步骤数 3–7，编号连续）
```
1. 读取并校验输入（见「输入」），确定输出绝对路径 → 产出：校验结果与输出路径；失败判定：缺项或不可写即停止。
2..k+1 调用 {command} → 产出：{out}；失败判定：退出码≠0。
k+2 对照成功判据逐条校验（{n} 条）→ 产出：校验结果；失败判定：任一不满足即停止。
```
- `m = len(deps.tools[:2])`，`s = len(deps.scripts[:2])`，`k = m + s`；先 tools 后 scripts。
- `{command}` = `{interp} <SKILL_DIR>/scripts/{file} {args}`；`<SKILL_DIR>` = SKILL.md 所在目录，正文首次出现处必须写明该定义；`args` 按 brief 原样追加，**可选参数写成 `[--flag]` 并注明触发条件**；`interp`：`python→python3`、`bash→bash`、`node→node`。
- 调用步的 `{out}` = `deps.tools[].out` / `deps.scripts[].out`；工具无 `out` 时写 `执行结果` `[推导]`。
- **去重规则**：若任一 `scripts[].out` 等于 `io.out`，脚本步即产出步骤，**不再追加"按输出规范生成"步**；此时 `k=1` 为 3 步（读取→调用→校验）。
- `k=0` 时保留生成步，共 3 步：`1 读取 → 2 按「输出规范」生成 {io.out} → 3 校验`。

**S6 判断与分支**（`dont` 非空 或 `exclude≥3` 时）
```
- 若请求命中「{exclude[i]}」→ 拒绝并说明边界。
- 若涉及「{dont[0]}」→ 拒绝。
```
- 取 `exclude` 前 3 条 + `dont[0]`，**按文本去重**后各一行，最多 4 行。
- 不足 2 行时补：`若输入不满足「输入」要求 → 停止并列出缺项。`

**S7 输出规范**
```
格式：{fmt}
命名：{name}
判定：{criteria}
```
- `fmt` / `name`：`output.spec` 按 `；` 切分，第 1 段→`fmt`，第 2 段→`name`；无第 2 段时 `name = 沿用输入文件名 + 后缀`，后缀取 `io.out` 的扩展名，无扩展名则沿用输入扩展名，再无则不加后缀 `[推导]`。
- `criteria` = 每条 `success_criteria` 写作 `{text}（{check}）`；`manual` 人工核对、`script` 脚本断言。

**S8 示例**（`examples` 非空，或 `type = generate`）
```
输入：{examples[i].input}
输出：{examples[i].output}
```
- 取前 2 条直接渲染，不做改写。
- `examples` 为空且 `type = generate` 时，用 `{input: io.in, output: io.out}` 生成 1 条并标 `[推导]`。
- 其余情况不出 S8。

**S9 失败处理**（3–8 行）
```
| 现象 | 处理 |
|---|---|
| 前置检查不通过 | 停止并报告缺失项 |
| 脚本退出码非 0 | 按退出码处理：2 参数错误、3 依赖缺失、1 执行失败 |
| 输出校验不通过 | 停止，保留产物并报告不合格项 |
```
- 固定 3 行；无 `scripts` 时删去第 2 行；`notes` 每条追加一行，总数不超过 8 行。

**S10 权限与安全**（恒 3 行，优先级自上而下）
```
允许：{allow}
禁止：{deny}
密钥：{secrets 或 无}（只读环境变量）
```
- `allow` 判定顺序：① `writes_files=false` → `无（不写盘）`（忽略 `write`）；② `permissions.write=[]` → `用户指定路径，或按「输出位置」推导的默认路径`；③ 否则 → `write` 白名单。
- `deny` = `network=false→禁止联网`、`paid_api=false→禁止调用付费接口`、`git_push=false→禁止推送`、恒含 `禁止修改原文件`；`users.who=public` 追加 `禁止收集个人信息`。
- 三项顺序固定，不增删行。

**S11 资源索引**（`refs`/`scripts`/`assets`/`templates` 任一非空）
```
- [{title}](references/x.md) — {when}
- `{command}` — {何时运行}
- `assets/z` — {用途}
- `templates/t` — {何时用}
- 检索：{kw1 / … / kw5}       # 3–5 个关键词
```
- `title` = `deps.refs[].title`，缺省取 slug；脚本"何时运行" = `deps.scripts[].when`，缺省`按工作流调用`；素材"用途" = `deps.assets[].purpose`，缺省`按输出规范使用`；模板"何时用" = `deps.templates[].when`，空时 `按需复制使用`。
- 按 F2→F3→F4→F5 顺序；`检索` 行仅在 R6 拆分成功或用户补关键词后出现。

**硬约束**：S2 恒不生成；S9、S10 恒生成；正文出现 "When to use/何时使用" 即失败。

### 3.2 类型 → 段落矩阵

| 类型 | 必备 | 可选（条件见下） |
|---|---|---|
| `process` | S1 S4 S5 S7 S9 S10 | S3 S6 S8 S11 |
| `generate` | S1 S4 S5 S7 S8 S9 S10 | S3 S6 S11 |
| `analyze` | S1 S4 S5 S6 S7 S9 S10 | S3 S8 S11 |
| `integrate` | S1 S3 S4 S5 S7 S9 S10 | S6 S8 S11 |
| `knowledge` | S1 S4 S5 S6 S9 S10 | S8 S11 |
| `hybrid` | 同 `main_type` | 次类型追加 1 段（≤10 行） |

**可选段条件**：S3 = `deps.tools` 或 `deps.env` 非空；S6 = `dont` 非空 或 `exclude≥3`；S8 = `examples` 非空 或 `type = generate`；S11 = `refs`/`scripts`/`assets`/`templates` 任一非空。条件为真必加，为假必不加。

**特例**：`integrate` 必备 S3，若 `tools` 与 `env` 皆空，S3 写一行 `- 环境：{未知}；缺失时：停止并报告。` 标 `[推导]`。`hybrid` 的"追加 1 段"= 次类型必备段中主类型未包含的第一个段（按 S1→S11 顺序），≤10 行；若次类型没有主类型未包含的必备段，则不追加。

### 3.3 `description`

```
{one}。{触发句}
```

**关键词提取（唯一算法）**：`kws = [strip_prefix(x) for x in include[:3]]`；`strip_prefix` 按 `请→帮我→麻烦→帮忙→把` 顺序，只移除开头命中的**一个**前缀，再截到 ≤14 字；按原序以 `/` 拼接。`exs = exclude[:3]` 原文，以 `、` 拼接。

| `lang` | 触发句 |
|---|---|
| `zh` | `当用户要求{kws 以 / 连接}时使用；不要用于{exs 以、连接}。` |
| `en` | `Use when the user asks to {kws 以 / 连接}. Do not use for {exs 以 , 连接}.` |
| `both` | 中文句 + 英文句，同一组 kws/exs |

**拼接模型（唯一顺序）**：
```
one = one_liner 去掉末尾的 "。" 或 "."
description = one + "。" + 触发句 + [fileType 句] + [explicitOnly 句] + [synonyms 句] + [bias 句]
```
- `lang=both`：`触发句 = 中文触发句 + " " + 英文触发句`（一个半角空格分隔）；追加句只写中文，不重复英文。
- 触发句见上表：`zh` 以 `。` 结尾，`en` 以 `.` 结尾。
- `fileType 句`（`mode` 含 `file_type`）：`支持 {file_extensions 以 / 连接}。`
- `explicitOnly 句`（`mode` 含 `explicit_only`）：`仅当用户显式点名 {name} 时使用。`
- `synonyms 句`（`bias=avoid_false_negative`）：`包括但不限于 {synonyms 以、连接}。`
- `bias 句`（`bias=avoid_false_positive`，默认）：`仅当用户明确要求时使用。`
- 各追加句按上述顺序拼接，缺条件则整句省略；空列表视为缺条件。
- `lang=en` 时追加句用对应英文版：`Supports {ext}.`（`ext` 用 `/` 连接） / `Use only when the user explicitly names {name}.` / `Including but not limited to {synonyms}.`（`synonyms` 用 `, ` 连接） / `Use only when the user explicitly requests it.`

**超长裁剪**（`len > 500`，按序执行到满足为止）：① 删 `仅当…` / `only when…` 类修饰语；② `lang=both` 先删英文句修饰语（`only when` / `including but not limited to` / `supports` 引导的从句）；③ 将 kws 截短到 ≤8 字；④ include 减到 1 个；⑤ 仍超 → 截断到 500 字符并标 `[推导]`，但**排除项必须完整保留**；若第 ⑤ 步会切断排除项，则回第 2 组补短句，不得截断。

---

## 4. `references/` 推导

| ID | 条件 | 结果 |
|---|---|---|
| R1 | `deps.refs` 非空 | 生成 `references/<slug>.md`：slug 取 `file` basename、去 `references/` 与扩展名、小写连字符化；冲突加 `-2` |
| R2 | 每份结构 | 固定五节：`## 用途`、`## 何时读`（= `when`）、`## 要点`（3–10 条）、`## 示例`（≥1）、`## 禁忌`（≥1） |
| R3 | 内容来源 | 只从 `source` 提炼；`source` 接受本地路径或粘贴正文，**不接受 URL**；不补写 source 之外的事实 |
| R4 | 深度 | 仅 `SKILL.md → references/*`；references 互不链接 |
| R5 | 索引 | S11 每条 `- [{title}](references/x.md) — {when}` |
| R6 | 拆分 | `len(source 去空白) > refs[i].max_words`（默认 10000）→ 按 `source` 的 H2 标题拆；无 H2 → 按用户主题列表；仍无法拆 → **停止并要求用户给 3–5 个检索关键词**，补入后写 S11「检索」行再重跑 |
| R7 | 内容不足 | `source` 去空白 <50 字符，或提炼后要点 <3 条 → 停止，回第 4 组 |

---

## 5. `scripts/` 推导

| ID | 条件 | 结果 |
|---|---|---|
| SC1 | `author=agent` | 生成 `scripts/<slug>.<ext>`；`lang→ext`：`python→py`、`bash→sh`、`node→js`，缺省 `python` |
| SC2 | 骨架 | shebang + docstring（用途/入参/出参/退出码）+ `argparse` + `main() -> int` + `sys.exit(main())` |
| SC3 | 退出码 | `0` 成功、`1` 执行失败、`2` 参数错误、`3` 前置不满足；写入 docstring 与 `--help` 输出 |
| SC4 | 密钥 | 只读 `os.environ[<name>]`；缺失→退出 3 并提示变量名；禁止默认值、禁止打印 |
| SC5 | 幂等 | `idempotent=false` → 支持 `--dry-run`，默认 dry-run，`--apply` 才写 |
| SC6 | `scripts` 空且有 `check=script` 的判据 | 生成 `scripts/verify.py`：仅检查文件存在/字段非空，业务处 `TODO` |
| SC7 | `author=user` | 只生成占位 + 调用契约（入参/出参/退出码），实现留 `TODO`，S11 注"实现由用户提供" |

---

## 6. `assets/` 与 `templates/`

| ID | 条件 | 结果 |
|---|---|---|
| A1 | `deps.assets` 非空 | 落到 `assets/<file>`：`source` 为本地路径→复制；粘贴正文→写入；无 source→占位（含 `TODO`）标 `[默认]` |
| A2 | `output.spec` 含 `PPT`/`HTML`/`表格` 关键词且 `assets` 空 | 生成 `assets/<format>-template/` + `使用说明.md`（不用 README 命名），S11 标注 |
| A3 | `deps.templates` 非空 | 落到 `templates/<file>`，规则同 A1；`when` 用于 S11 |
| A4 | 二进制素材 | 扩展名命中 `png/jpg/jpeg/gif/svg/ttf/otf/zip/pptx/xlsx/pdf` → 只登记不读取，S11 标"不载入上下文" |

---

## 7. `evals/`

**E0**：`frequency ≠ one-off` 且 `pure_prompt=false`。

| ID | 结果 |
|---|---|
| E1 | `evals/cases.yaml`，`version: 1`，`skill: <name>` |
| E2 | 正例 = `include` 全量，`kind: trigger`，`expect: trigger`，ID `trig-001…` |
| E3 | 负例 = `exclude` 全量，`kind: trigger`，`expect: no_trigger`，ID `neg-001…` |
| E4 | 近义 = 每条负例派生 1 条，`near_miss: true`，ID `near-001…`，内容为"同领域不同任务"模板句，**人工判定** |
| E5 | 输出用例 = 每条 `success_criteria` 一条，`kind: output`，ID `out-001…`；`check.type` 取 `manual`/`script`，`script` 时 `ref: scripts/<f> --case <id>` |
| E6 | 去重按 `input` 完全相等，保留首次；排序 trig→neg→near→out |

```yaml
version: 1
skill: <name>
cases:
  - id: trig-001
    kind: trigger
    input: "<原话>"
    expect: trigger
    near_miss: false
  - id: near-001
    kind: trigger
    input: "<同领域不同任务>"
    expect: no_trigger
    near_miss: true
  - id: out-001
    kind: output
    input: "<样例输入>"
    expect: "<可观察结果>"
    check: {type: manual}
```

---

## 8. 平台

| ID | 条件 | 结果 |
|---|---|---|
| P1 | `platforms.fields` 含 host-matrix 标"未知/不支持"的字段 | 删除，报告 §6 记录（字段/平台/原因） |
| P2 | `len(platforms.list) > 1` | frontmatter 仅 `name`+`description` |
| P3 | `len(platforms.list) = 1` 且属首版 | 可追加 host-matrix 标"观察到使用"的字段；其余仍删 |
| P4 | 含未验证平台 | 不生成该平台适配层；生成通用包；报告标"路径未验证" |
| P5 | `install=user` | DSH `cp -R <name> ~/.dsh/skills/`；Claude Code `cp -R <name> ~/.claude/skills/` |
| P5b | `install=project` | Claude Code `cp -R <name> <repo>/.claude/skills/`；DSH `<repo>/.dsh/skills/` 并标"未验证，失败改 user" |
| P6 | `package ∈ {skill-zip,both}` | 只生成 `dist/build.sh` 与打包命令，**不产出 zip**；执行需用户确认 |
| P7 | `platforms.list` 空 | 按 `[generic]` |
| P8 | `pure_prompt=true` | 仅生成 F9+F10；不生成 F1–F8；忽略 `package`/`install`/`fields`/`deps`（不引用脚本/工具）；`dist.github` 强制 `none` `[推导]`；F10 模板：五行 `角色：{one_liner}`、`输入：{io.in}`、`步骤：{S5 动作逐行}`、`输出：{io.out}`、`禁止：{dont[0] + exclude[:2] 以、连接}`；合计 >200 字时：① 步骤压到 ≤5 行并以`…`结尾；② 删`禁止`行；③ 步骤压到 3 行（读取/生成/校验）；④ 仍超则停止并报告"请精简 one_liner/io"；产物不是 skill，不适用规范基线 |

---

## 9. GitHub

```
<name>-repo/
├── README.md                  # contents 含 readme 时
├── LICENSE                    # license ≠ private 时
├── COMMANDS.md                # 恒有
├── RELEASE.md                 # release=true 时
├── examples/<slug>.md         # contents 含 examples 时
├── .github/workflows/validate.yml   # contents 含 ci 时
└── <name>/                    # skill 目录副本
```

| ID | 条件 | 结果 |
|---|---|---|
| H1 | `github≠none` | 生成 F8；README/LICENSE/examples/RELEASE 按 `contents` 与 `release` 逐项决定 |
| H2 | `github≠none` | 只写 `COMMANDS.md`，不执行 `git` 命令 |
| H3 | `license=MIT/Apache-2.0` | 生成对应 LICENSE 全文 |
| H4 | `contents` 含 `ci` | `validate.yml` 仅用 Python 标准库：检查 `SKILL.md` 存在、frontmatter 含 `name`/`description`、禁名文件零命中；扫描 `<name>/`，不依赖外部脚本 |
| H5 | `release=true` | `RELEASE.md`：`0.1.0` 起、semver、`git tag` 命令、安装说明 |
| H6 | `github=public` | 按 §9.1 扫描；自动命中即阻止；人工清单（客户名/真实数据）须逐项确认后方可交付 |
| H7 | `contents` 含 `examples` | 每条 `examples` 生成 `examples/<slug>.md`（输入/期望输出/说明） |

### 9.1 敏感扫描（H6）

| 类型 | 规则（标准库 `re`） |
|---|---|
| 密钥 | `(?i)(api[_-]?key\|secret\|token\|password)\s*[:=]\s*['\"][^'\"]{8,}` |
| 私钥 | `-----BEGIN (RSA\|OPENSSH\|EC) PRIVATE KEY-----` |
| 内网地址 | `\b(10\.\|192\.168\.\|172\.(1[6-9]\|2\d\|3[01])\.)` |
| 客户名/真实数据 | 报告中列人工确认清单，**人工判定** |

范围：`<workspace>/<name>/` + `<workspace>/<name>-repo/`；命中即停，不提供绕过。

---

## 10. 冲突矩阵

| ID | 条件 | 动作 |
|---|---|---|
| K-01 | `privacy=有` 且 `github≠none` | 强制 `github=none` `[推导]`，报告说明；**无绕过**；用户须改 brief 后重跑 G5 |
| K-02 | 任一 `tools[].network=true` 且 `network=false` | 停止，要求开网络或换离线方案 |
| K-03 | 任一 `tools[].paid=true` 且 `paid_api=false` | 停止，要求确认计费 |
| K-04 | `secrets` 非空且 `deps.env` 为空 | 补 `env` 一行，S10 写变量名 |
| K-05 | `writes_files=true` 且 `permissions.write=[]` | 按 N5：`allow=用户指定路径，或按「输出位置」推导的默认路径`，不停止；`writes_files=false` 时忽略 `write`（S10 优先级①） |
| K-06 | 任一 `scripts[].idempotent=false` 且 `failure=retry_n` | 重试上限降为 1，S9 注明 |
| K-07 | `type=hybrid` 且 `main_type` 缺失 | 按 `process`，标 `[默认]` |
| K-08 | `refs` 缺 `when` | 填"当 S5 第 2 步判断依据不足时读" `[默认]` |
| K-09 | 目标目录已存在 | 备份到 F11 后覆盖；用户要求保留旧版才用 `-v2…-v5`，超出报错 |
| K-10 | 字段平台不支持 | 见 P1 |
| K-11 | `frequency=one-off` | 见 B-01；先提示"建议改用 prompt" |
| K-12 | 要求 skill 目录内放 README | 拒绝；README 只进仓库根 |
| K-13 | `notes` 为空 | S9 仅固定首行（1 行） |
| K-15 | 中文名 | `name` 用拼音/英文 slug；`display_name` 仅单平台且 host-matrix 支持时写 |
| K-16 | `description` 超长 | 见 §3.3 裁剪；排除项不得少于阈值 |
| K-18 | `github=public` 且 `scan=false` | 强制 `private` `[推导]`；用户改 `scan=true` 才可公开 |

---

## 11. 边界

| ID | 情况 | 结果 |
|---|---|---|
| B-01 | 一次性任务（`deps` 已由 G7 保证为空） | F2–F8 全部不生成；仅 F1+F9（若目标目录已存在，K-09 生成 F11）；正文 ≤80 行；报告首行标"建议改用 prompt" |
| B-02 | `permissions` 五项为 false、`writes_files` 为 true（默认） | S10 仍三行；`allow` 按 S10 优先级判定（`writes_files` 默认 true → "用户指定路径，或按「输出位置」推导的默认路径"）；`deny` 含四项 + who 追加 |
| B-03 | 平台全不在首版 | 通用包；报告标"全部平台未验证" |
| B-04 | refs 超 `max_words` | R6 拆分；拆不动停止 |
| B-05 | 无 deps 且 `type=knowledge` | S9 固定首行；S10 三行 |
| B-06 | 公开仓库扫描未过 | 停止交付，输出清单 |
| B-07 | `package=both` | 生成 F7 + 两种安装命令；**不产出 zip** |
| B-08 | `pure_prompt=true` 且 `github≠none` | 归一：`github=none`、`package=dir`、`install=user`，报告标 `[推导]` |
| B-09 | 目标目录只读 | 停止，报告路径与权限 |
| B-10 | source 内容为空 | 同 R7 停止 |

---

## 12. 自检与 R1–R4

| # | 检查 | 判据 | 映射 | 失败回到 |
|---|---|---|---|---|
| 1 | frontmatter | 多平台仅两字段；单平台仅 host-matrix"观察到使用"的字段；YAML 合法 | R2 | P1/P3 |
| 2 | 命名一致 | `name == 目录名` | R2 | G1 |
| 3 | 触发描述 | 含触发句；排除项 ≥3（`avoid_false_negative` 时 ≥2） | R1 | §3.3 |
| 4 | 禁用段 | 无 "When to use/何时使用" | R2 | §3.1 |
| 5 | 引用深度 | 全部引用一层可达 | R2 | §4 |
| 6 | 体量 | 正文行数 ≤500（生成后 `wc -l` 统计） | R2 | 压缩：① S8 删到 1 组；② S11 同类合并为一行并保留全部链接（其余仍按模板）；③ 仍超则停止并报告；压缩后仍须通过 #5 |
| 7 | 冗余文件 | 五类禁名在扫描范围零命中 | R2 | §2 |
| 8 | 引用可读性 | 每份 reference 有 `when` 与五节 | R1/R2 | R2 |
| 9 | 用例覆盖 | 正例=include；负例=exclude + near_miss | R1 | E2–E4 |
| 10 | 脚本契约 | 退出码 0/1/2/3 声明；密钥只读环境变量 | R3 | §5 |
| 11 | 权限一致 | S10 三行与 permissions 一致；K-05 场景按 N5 判 | R2 | S10 |
| 12 | 平台命令 | 命令匹配 `install`；未验证平台无适配层 | R2 | §8 |
| 13 | 脚本可执行 | 干净目录 `--help` 退出 0；样例输入符合判据 | R3 | 复测执行 |
| 14 | 盲读复述 | 无上下文 agent 复述不跑偏 | R4 | 复测执行 |

结果写入 F9；13/14 未执行时写"未执行"，不得写"通过"。

---

## 13. 生成报告（F9）

路径：`<workspace>/report-<name>-<YYYYMMDD>.md`

```markdown
# 生成报告 — <name>
## 1. 输入摘要
## 2. 取证来源
## 3. [默认]/[推导] 清单
## 4. 产物清单（F1–F11）
## 5. 目录树
## 6. 字段降级
## 7. 自检结果（§12）
## 8. 未决项
## 9. 安装与打包命令
## 10. 下一步（R1–R4 复测）
```

---

## 14. 回归基线（示例走查）

**输入（完整）**：

```yaml
status: confirmed
identity:
  name: pdf-rotate
  one_liner: "把 PDF 文件变成旋转后的 PDF"
  type: process
purpose:
  io: "PDF 文件 → 旋转后的 PDF"
  examples: []
  success_criteria: [{text: "页数不变", check: manual}, {text: "每页旋转角等于指定角度", check: manual}, {text: "原文件未被修改", check: manual}]
users: {who: self, frequency: weekly, evidence: []}
triggers:
  mode: [task_verb]
  include: ["旋转 PDF", "把扫描件转正", "调整 PDF 页面方向"]
  exclude: ["合并多个 PDF", "拆分 PDF", "OCR 识别"]
  file_extensions: []
  synonyms: []
  lang: zh
  bias: avoid_false_positive
boundaries:
  dont: ["PDF 加密/解密"]
  input: "PDF 文件路径；旋转角度"
  output: {spec: "PDF；<原名>_rotated.pdf；页面顺序不变", writes_files: true, path_rule: "用户指定；缺省为输入同目录、文件名加 _rotated 后缀"}
  permissions: {read: [], write: [], network: false, paid_api: false, git_push: false}
  failure: stop_and_report
  privacy: 无
deps:
  tools: []
  refs: []
  scripts: [{name: "rotate.py", args: "--input/--output/--degrees", out: "旋转后 PDF", idempotent: true, lang: python, author: agent}]
  assets: []
  templates: []
  env: ""
  secrets: []
platforms: {list: [dsh], strategy: single_source_plus_adapter, fields: [], install: user, package: dir, pure_prompt: false}
dist: {github: none, repo: "", license: MIT, contents: [skill], release: false, scan: true}
notes: ["输出路径不得等于输入路径", "同名输出且 overwrite=no 时停止，不自动改名"]
```

**推导**：

| 产物 | 结果 | 依据 |
|---|---|---|
| 段落集 | S1 S4 S5 S6 S7 S9 S10 S11 | S3 无 tools/env；S8 examples 空且 type=process；S11 有 scripts |
| S1 | `把 PDF 文件变成旋转后的 PDF。仅处理 PDF 文件，不处理 PDF 加密/解密。` | io 无"的"取全部；neg=dont[0] |
| S4 | 5 行：`PDF 文件路径（必需）`、`旋转角度 90/180/270，均为顺时针增量（必需）`、`是否覆盖同名输出 yes/no（可选，默认 no）`、`输出位置：用户指定；缺省为输入同目录、文件名加 _rotated 后缀`、`必需项缺失时：停止并报告缺项；可选项缺失取默认值` | input 3 条 + 输出位置行 + 固定行 |
| S5 | 3 步：读取校验并确定输出路径 / 调用 `python3 scripts/rotate.py --input … --output … --degrees …`（产出"旋转后 PDF"）/ 校验 3 条判据 | k=1，script.out==io.out，省略生成步 |
| S6 | 4 行：合并多个 PDF、拆分 PDF、OCR 识别、PDF 加密/解密 | exclude 3 + dont[0]，文本去重后 4 行 |
| S7 | `格式：PDF` / `命名：<原名>_rotated.pdf` / `判定：页数不变（manual）；每页旋转角等于指定角度（manual）；原文件未被修改（manual）` | spec 取前两段；criteria 带 check |
| S9 | 8 行：前置检查 / 退出码 / 校验失败 / 输入异常 / 加密 PDF / 输出路径冲突 / 目录不可写 / 脚本缺失 | 固定 3 + notes 合并 1 行 + 场景 4（输入异常/加密/目录/脚本缺失） |
| S10 | `允许：用户指定路径，或按「输出位置」推导的默认路径` / `禁止：禁止联网、禁止调用付费接口、禁止推送、禁止修改原文件` / `密钥：无（只读环境变量）` | writes_files=true 且 write=[]；三项权限 false |
| S11 | `- \`python3 scripts/rotate.py --input <pdf> --output <pdf> --degrees 90|180|270\` — 按工作流调用` | scripts 非空；command 由 interp+file+args 拼接 |
| description | `把 PDF 文件变成旋转后的 PDF。当用户要求旋转 PDF/扫描件转正/调整 PDF 页面方向时使用；不要用于合并多个 PDF、拆分 PDF、OCR 识别。仅当用户明确要求时使用。` | kws=include[:3] 去前缀；exs=exclude[:3]；默认 bias 追加句 |
| F1 | `SKILL.md` | — |
| F3 | `scripts/rotate.py` | author=agent |
| F6 | trig-001..003、neg-001..003、near-001..003、out-001..003 | E2–E5 |
| F7/F8 | 无 | package=dir、github=none |
| F9 | 报告；G0–G9 通过；13/14 写"未执行" | §12 |

**反例**：`exclude` 仅 2 条且默认 bias → G4 停止，不生成任何文件（含 F9，仅输出待确认清单）。

---

## 15. 文档关系

[brief.template.md](../brief.template.md) ｜ [host-matrix.md](host-matrix.md) ｜ [interview.md](interview.md) ｜ [../SKILL.md](../SKILL.md)

## 16. 变更记录

| 版本 | 改了什么 | 对应评审 |
|---|---|---|
| v0.5 | R4 盲读复审：S5 去重（脚本产出即成品）、调用契约（`<SKILL_DIR>` + args + 可选参数条件传入）、S4 输出位置、S7 判定方式、S9 失败表（≤8 行）、S10 默认路径、S11 命令 | R4 盲读 |
| v0.4 | examples 结构化；writes_files 默认 true 与 S10 优先级；S5 工具 out 与编号；S1/S7/S8 回退算法；删除 137 预算与 B-11；R6 与检索关键词统一；prompt.md 模板；§14 完整输入可复算；K-14/K-17/B-11 删除；跨文档同步 | E1–E8 / 第四轮 |
| v0.3 | S1–S6 填充算法；F10/F11 进闭包；S9 1–4 行、S10 三分支；description 裁剪保排除项；未知字段 P1 单一裁定；pure_prompt 全链路；打包只出 build.sh；H6 正则表；§14 精确化 | M1–M16 / 第三轮 |
| v0.2 | 模板、闭包、报告、结构化字段、S9/S10 恒出 | M1–M17 / 第二轮 |
