# 平台矩阵

## 何时读

当 brief 勾选平台、需要路径/字段/打包差异时读。


**状态口径**
- **首版支持**：本次生成会为之产出适配层 / 安装命令。
- **支持但未验证**：保留在清单里，只给字段说明，不生成适配层；用户选它时明确告知风险。

首版覆盖：**DSH、Claude Code、通用 Agent Skills 包**。

---

## 1. 首版支持

| 平台 | 安装路径 | 必需字段 | 可选字段 | 打包 | 验证状态 |
|---|---|---|---|---|---|
| **DSH** | 用户级 `~/.dsh/skills/<name>/`；`$DSH_HOME/skills/<name>/` | `name`、`description` | 未验证（建议只用两个必需字段） | 目录直装 | **已验证**：本机 `~/.dsh/skills/` 实际加载 |
| **Claude Code** | 用户级 `~/.claude/skills/<name>/`；项目级 `.claude/skills/<name>/` | `name`、`description` | `allowed-tools`、`argument-hint`、`version`、`user-invocable` | 目录直装；插件市场另说 | **部分验证**：字段观察自实际 skill 包；安装路径来自外部文档 |
| **通用 Agent Skills 包** | 放入宿主可发现的 skills 目录 | `name`、`description` | 不建议加（可移植性优先） | `.skill`（zip，目录在根） | **约定**：结构遵循通用约定，未在第三方宿主逐一实测 |

> DSH 项目级是否为 `.dsh/skills/`、`$DSH_HOME` 变体是否都生效，**待验证**；当前只保证用户级路径。

---

## 2. 支持但未验证（只给说明，不生成适配层）

以下路径来自第三方安装文档（distilly 等），**未在本机验证**，选择时提示风险：

| 平台 | 用户级 | 项目级 |
|---|---|---|
| Codex | `~/.agents/skills/` | `.agents/skills/` |
| Cursor | 待验证 | `.cursor/skills/`（待验证） |
| OpenClaw | `~/.openclaw/workspace/skills/` | — |
| Hermes | `~/.hermes/skills/` | `.hermes/skills/` |
| Pi | `~/.pi/agent/skills/` | — |
| Grok Build | `~/.grok/skills/` | — |
| OpenCode | `~/.config/opencode/skills/` | `.opencode/skills/` |

---

## 3. 字段支持矩阵

| 字段 | DSH | Claude Code | 通用包 | 备注 |
|---|---|---|---|---|
| `name` | 必需 | 必需 | 必需 | 小写连字符，与目录名一致 |
| `description` | 必需 | 必需 | 必需 | 唯一触发依据 |
| `allowed-tools` | 未知 | 观察到使用 | 不建议 | 严格校验器可能拒绝未知字段 |
| `argument-hint` | 未知 | 观察到使用 | 不建议 | 仅影响调用提示 |
| `version` | 未知 | 观察到使用 | 不建议 | 建议放仓库而非 frontmatter |
| `license` | 未知 | 未知 | 不建议 | 通用包不要依赖 |
| `user-invocable` | 未知 | 观察到使用 | 不建议 | 仅影响是否出现在调用列表 |
| `metadata` / `display_name` | 未知 | 观察到使用 | 不建议 | 跨平台时最易失效 |

**结论**：跨平台时**只写 `name` + `description`**，其余字段按用户勾选的单一平台追加，并在生成时提示"其他平台可能忽略"。

---

## 4. 打包与安装

| 方式 | 命令 / 说明 | 适用 |
|---|---|---|
| 目录直装 | `cp -R <skill-dir> ~/.dsh/skills/`（Claude Code 换成 `~/.claude/skills/`） | DSH、Claude Code |
| `.skill` | zip 打包，目录置于压缩包根；重命名为 `<name>.skill` | 通用包、分发 |
| 项目级 | 放入 `<repo>/.claude/skills/` 等，随仓库走 | 团队共享 |

**GitHub**：只生成仓库文件与命令清单，**不代执行** `git init/commit/push`；执行前逐次确认。公开仓库必须先过敏感信息扫描（密钥、内网地址、客户名、真实数据）。

---

## 5. 生成时的平台适配规则

1. **单源正文**：`SKILL.md` 只写一份，正文不出现平台专属表述。
2. **适配层**：平台差异只落在两处——frontmatter 字段、安装/打包说明。
3. **不复制正文**：多平台不生成多份 `SKILL.md`，避免漂移。
4. **不确定就降级**：平台字段支持未知时，只写 `name` + `description`，并在复测记录里标"字段未验证"。
