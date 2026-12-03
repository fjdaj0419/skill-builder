# 生成报告 — pdf-rotate

## 1. 输入摘要

- brief：`examples/pdf-rotate/brief.md`（`status: confirmed`）
- 类型：`process`；平台：`dsh`（user 安装）；打包：`dir`；GitHub：`none`
- 判据：页数不变 / 每页 /Rotate 增量正确 / 原文件 sha256 不变

## 2. 取证来源

- 手工旋转扫描件的日常操作（`users.evidence`）
- pypdf 官方 API：`PdfReader/PdfWriter`、`page.rotate()`、`page.rotation`

## 3. [默认]/[推导] 清单

| 字段 | 值 | 来源 |
|---|---|---|
| `boundaries.output.path_rule` | 用户指定；缺省为输入同目录、文件名加 _rotated 后缀 | 用户显式（demo brief） |
| `boundaries.failure` | stop_and_report | `[默认]` |
| `platforms.install` | user | `[默认]` |
| `dist.contents` | [skill] | `[默认]` |
| `deps.scripts[0].lang` | python | `[默认]` |
| `deps.scripts[0].author` | agent | 用户确认 |
| `triggers.bias` | avoid_false_positive | `[默认]` |
| `deps.refs` / `assets` / `templates` | 空 | 用户确认 |

## 4. 产物清单（F1–F11）

| ID | 路径 | 状态 |
|---|---|---|
| F1 | `pdf-rotate/SKILL.md` | 已生成（65 行） |
| F2 | `references/` | 不生成（refs 空） |
| F3 | `pdf-rotate/scripts/rotate.py` | 已生成 |
| F4/F5 | `assets/`、`templates/` | 不生成 |
| F6 | `pdf-rotate/evals/cases.yaml` | 已生成（trig 3 / neg 3 / near 3 / out 3） |
| F7 | `*-dist/build.sh` | 不生成（package=dir） |
| F8 | `*-repo/` | 不生成（github=none） |
| F9 | 本报告 | 已生成 |
| F10/F11 | `prompt-*.md`、备份 | 不适用 |

## 5. 目录树

```
demo/
├── brief.md
├── pdf-rotate/
│   ├── SKILL.md
│   ├── scripts/rotate.py
│   └── evals/cases.yaml
└── report-pdf-rotate-20261203.md
```

## 6. 字段降级

无（单平台 + 仅 name/description，未使用扩展字段）。

## 7. 自检结果（终版复测）

| # | 检查 | 结果 | 证据 |
|---|---|---|---|
| 1 | frontmatter | PASS | SKILL.md:1-4，仅 name/description |
| 2 | 命名一致 | PASS | 目录 `pdf-rotate` == name |
| 3 | 触发描述 | PASS | 含"当用户要求…"与"不要用于…"，排除 3 条 |
| 4 | 禁用段 | PASS | 无 "When to use/何时使用" |
| 5 | 引用深度 | PASS（N/A） | 无 references |
| 6 | 体量 | PASS | 正文 62 行（文件总 65 行）≤500 |
| 7 | 冗余文件 | PASS | 无 README/CHANGELOG 等 |
| 8 | 引用可读性 | PASS（N/A） | 无 references |
| 9 | 用例覆盖 | PASS | 3 正例 / 3 负例 / 3 近义 / 3 输出用例 |
| 10 | 脚本契约 | PASS | 退出码 0/1/2/3 已声明于 docstring |
| 11 | 权限一致 | PASS | S10 三行与 brief 一致 |
| 12 | 平台命令 | PASS | `cp -R pdf-rotate ~/.dsh/skills/`（user） |
| 13 | 脚本可执行 | PASS | `--help`→0；正常→0；同名→2；`--overwrite`→0；目录不存在→2 |
| 14 | 盲读复述 | PASS | 无上下文评审：能零追问执行，阻塞项无 |

命令证据（R3）：

```
rotate.py --help                      -> 0
rotate --input s.pdf --output o.pdf   -> 0（2 页，rotations=[90,90]）
同名再跑（无 --overwrite）             -> 2
加 --overwrite                        -> 0
输入不存在                             -> 2
输出=输入                              -> 2
输出目录不存在                          -> 2
加密 PDF                               -> 2
0 页 PDF                               -> 2
源文件 sha256 前后一致                  -> 一致
```

## 8. 未决项

- 三条判据标注 `manual`：命令已给，但仍需人工比对；V2 可生成 `verify.py` 自动断言。
- 文档未覆盖：python3 本体缺失、输入无读权限、磁盘写满、签名/书签失效（非本任务阻塞）。

## 9. 安装与打包命令

```
cp -R examples/pdf-rotate/pdf-rotate ~/.dsh/skills/
python3 skill-builder/scripts/package_skill.py \
  examples/pdf-rotate/pdf-rotate --out /tmp/dist
```

## 10. 复测结果（R1–R4）

| 层 | 结果 | 证据 |
|---|---|---|
| R1 触发 | PASS 9/9 | 见下表逐条判定 |
| R2 结构 | PASS 20/20 | `validate_skill.py --brief --strict-refs` |
| R3 执行 | PASS | 见 §7 命令证据 |
| R4 盲读 | PASS | 第 6 次盲读结论："能……阻塞项：无" |

**自动测试（`test_skill.py`）**：`--plan` 列出 R1 9 条 / R2 21 项 / R3 1 个脚本；`--yes` 运行结果 `PASS 🎉 R1 9/9 · R2 21/21 · R3 1/1`；无 `--yes` 时退出码 2，强制先向用户确认。

**R1 逐条判定**（路由判定器，仅依据 description）：

| # | 输入 | 判定 | 期望 |
|---|---|---|---|
| 1 | 旋转 PDF | trigger | trigger |
| 2 | 把扫描件转正 | trigger | trigger |
| 3 | 调整 PDF 页面方向 | trigger | trigger |
| 4 | 合并多个 PDF | no_trigger | no_trigger |
| 5 | 拆分 PDF | no_trigger | no_trigger |
| 6 | OCR 识别 | no_trigger | no_trigger |
| 7 | 把 PDF 里的文字提取出来 | no_trigger | no_trigger |
| 8 | 压缩 PDF 体积 | no_trigger | no_trigger |
| 9 | 给 PDF 加水印 | no_trigger | no_trigger |

**R4 复述（盲读者结论：能零追问执行，阻塞项无）**：

- 输入：单文件、整文件全部页；角度 90/180/270 均为顺时针增量；覆盖默认 no；输出默认同目录 `<原名>_rotated.pdf`。
- 步骤：校验输入并定输出路径 → `python3 <SKILL_DIR>/scripts/rotate.py --input … --output … --degrees …`（覆盖时加 `--overwrite`）→ 三条判据校验。
- 产出：PDF；验收命令为页数比对、`/Rotate` 增量比对、源文件 sha256 比对。
- 失败：8 行失败表覆盖依赖缺失、退出码、输入异常、加密、路径冲突、目录不可写、脚本缺失。

**R4 原文**："能。该文档足以支持零追问完成……阻塞项：无。"

**过程记录**：前 5 次盲读均失败，暴露并修复了——工作流第 3 步空转（S5 去重）、缺调用契约（`<SKILL_DIR>` + 参数 + 条件 `--overwrite`）、失败表只 1 行、验收无命令、必填/选填未区分。对应规则修订：`generation-rules.md` v0.5。
