<p align="left">
  <img src="assets/icon.svg" alt="skill-builder icon" width="72" height="72" />
</p>

# skill-builder

> Turn repeatable workflows, SOPs or scripts into installable, triggerable, testable Agent Skills.

[中文](README.md) ｜ [English](README.en.md)

![skill-builder banner](assets/banner.svg)

## 🧩 What it is

`skill-builder` is a skill that builds skills. It does not write you a prompt; it compresses something you already do repeatedly into a skill directory:

**free-form description → 7-group interview → brief → rule-based generation → automated tests → delivery**

Since v2 it runs in three modes: **Create** (build from scratch), **Improve** (diagnose → 100-point score → fix item by item) and **Retest** (test only, no changes). Slash invocation asks for the mode first; Chinese mode words work too.

The problem it solves is process capture. You release every week, produce the same report, review the same kind of document, clean the same data — and re-explain it every time. `skill-builder` turns that explanation into files the agent can follow, plus a way to check whether it actually did.

**Good for**: frequent, stable, well-bounded workflows, and existing skills that need tightening.
**Not for**: one-off tasks or single prompt polishing.

## ✨ Features

| Feature | What it does |
|---|---|
| Interview-driven intake | 7 groups (purpose/users/type, triggers, boundaries, dependencies, platforms, distribution, extras), max 3 questions per round, every answer lands in `brief` |
| Brief as contract | One YAML file defines triggers, exclusions, permissions, dependencies, platforms and distribution; defaults are explicit and tagged |
| Rule-based generation | `brief` → directory tree → section content → script skeleton → test cases, specified in `references/generation-rules.md` |
| Automated tests | One command runs R1 triggers, R2 structure and R3 script smoke; `--plan` first, `--yes` after confirmation |
| Quality gate | `validate_skill.py` with 20+ static checks; nothing is packaged unless it passes |
| Multi-platform | DSH, Claude Code and generic Agent Skills packages in v1; others marked "supported, unverified" |
| Worked example | `examples/pdf-rotate/` is a complete artifact from brief to report |
| Three modes | Create / Improve / Retest; explicit wins, slash asks, mode is fixed for the run |
| Improve an existing skill | Diagnose → 100-point score → fix item by item → `-improve` report; diagnose-only never writes or retests |

## 🧭 Workflow

![workflow](assets/workflow.svg)

On failure, fix the matching group and rerun; R4 blind read is done by a human or subagent.

For an existing skill, Improve runs: intake (three-line confirmation) → baseline → 3-minute checklist → ten-item deep check → short interview → severity → plan → confirm → apply → retest → `-improve` report. See `skill-builder/references/improve.md`.

## 📦 Repository layout

```
skill-builder/
├── README.md                  # Chinese
├── README.en.md               # English (this file)
├── assets/                    # banner, workflow, test card
├── .gitignore
├── skill-builder/             # the skill itself
│   ├── SKILL.md               # entry: three modes (Create / Improve / Retest)
│   ├── brief.template.md      # single input contract
│   ├── references/
│   │   ├── interview.md       # question bank and routing
│   │   ├── generation-rules.md# brief → tree/sections/scripts/evals rules
│   │   ├── host-matrix.md     # platform paths, fields, packaging
│   │   ├── method.md          # rationale and anti-patterns
│   │   ├── improve.md         # Improve: S0–S10, 100-point rubric, report layout
│   │   └── quality-gates.md   # 14 checks and R1–R4
│   ├── scripts/
│   │   ├── validate_skill.py  # 20+ structural checks
│   │   ├── test_skill.py      # automated R1/R2/R3
│   │   ├── init_skill.py      # scaffold
│   │   └── package_skill.py   # validate, then package .skill
│   └── evals/self-cases.yaml  # 3 positive / 3 negative / 3 near-miss
└── examples/
    └── pdf-rotate/
        ├── brief.md
        ├── SKILL.md
        ├── scripts/rotate.py
        ├── evals/cases.yaml
        └── report.md
```

## ⚡ Install

Requires Python 3.9+.

```bash
git clone git@github.com:fjdaj0419/skill-builder.git
cp -R skill-builder/skill-builder ~/.dsh/skills/skill-builder
```

For Claude Code:

```bash
cp -R skill-builder/skill-builder ~/.claude/skills/skill-builder
```

No restart is required; the skill is discovered from the directory. If it does not appear, check that `SKILL.md` exists in the target directory.

## 🛠️ Usage

### Invocation

Most hosts let you call it directly with a slash:

```text
/skill-builder
```

Type `/` and pick the name. If your host does not support slash commands, the natural-language triggers below work just as well.

### Triggering

Say to the agent:

- "Turn our weekly release process into a skill."
- "Write a skill that checks and rotates PDFs."
- "Turn this SOP into a reusable skill package and run the tests."

It starts with one question — what is this skill for? — then runs the 7-group interview.

### CLI

```bash
# Structural validation (after generation, before delivery)
python3 skill-builder/scripts/validate_skill.py <skill-dir> [--brief <brief.md>] [--strict-refs]

# Automated tests: plan first, then run after confirmation
python3 skill-builder/scripts/test_skill.py <skill-dir> --brief <brief.md> --plan
python3 skill-builder/scripts/test_skill.py <skill-dir> --brief <brief.md> --yes

# Scaffold
python3 skill-builder/scripts/init_skill.py <name> --path <dir> --with scripts,refs,evals

# Package after validation
python3 skill-builder/scripts/package_skill.py <skill-dir> [--out <dir>]
```

### Test flow

1. `--plan` prints the scope: how many R1 cases, R2 checks, R3 scripts, and that R4 is manual.
2. Without `--yes` the script exits `2`, forcing an explicit confirmation.
3. Exit `0` = pass (`PASS 🎉`), `1` = failures with fix hints, `3` = missing artifacts.

## 🧪 Example: pdf-rotate

`examples/pdf-rotate/` is a full walkthrough:

- `brief.md`: 3 positive cases, 3 exclusions, output path rule, 3 success criteria
- `SKILL.md`: 3-step workflow, 8-row failure table, 3 executable checks
- `scripts/rotate.py`: `--help` exits 0, supports `--overwrite`, rejects output=input
- `evals/cases.yaml`: 3 positive / 3 negative / 3 near-miss / 3 output cases
- `report.md`: R1–R4 records and command evidence

Reproduce:

```bash
python3 skill-builder/scripts/validate_skill.py examples/pdf-rotate \
  --brief examples/pdf-rotate/brief.md --strict-refs

python3 skill-builder/scripts/test_skill.py examples/pdf-rotate \
  --brief examples/pdf-rotate/brief.md --yes
```

## ✅ Self-checks

| Target | Command | Result |
|---|---|---|
| The skill itself | `validate_skill.py skill-builder --meta` | 15/15 |
| The example | `validate_skill.py examples/pdf-rotate … --strict-refs` | 21/21 |
| The example tests | `test_skill.py examples/pdf-rotate … --yes` | `PASS 🎉 R1 9/9 · R2 21/21 · R3 1/1` |

![test output](assets/test-pass.svg)

What R1–R4 mean:

| Layer | Tests | Automation |
|---|---|---|
| R1 triggers | positives fire, negatives do not, near-misses stay quiet | heuristic (description overlap + exclusion hits) |
| R2 structure | frontmatter, naming, references, size, banned files, case coverage | fully automatic |
| R3 execution | scripts `--help` exit 0, sample runs | fully automatic |
| R4 blind read | an uninformed agent restates the flow | human/subagent |

> R1 is a heuristic pre-check for fast regression; disputed samples still deserve human or model review.

## 🆚 How it differs from skill-creator

| | skill-creator | skill-builder |
|---|---|---|
| Shape | A creation guide and best practices | An executable pipeline: interview + rules + tooling |
| Input | Notes or material you already have | A `brief` produced by the 7-group interview |
| Output | `SKILL.md` plus resource advice | Full package + test cases + generation report |
| Verification | Structural / best-practice checks | One command for R1–R3, plus R4 blind read |
| Best for | Learning how to write one | Capturing a process and maintaining it long-term |

They complement each other: use `skill-creator` to build judgment, then `skill-builder` to turn a process into a maintainable package.

## 🌍 Platform support

| Platform | Status |
|---|---|
| DeepSeek Harness (DSH) | v1 support, install path verified |
| Claude Code | v1 support, fields and paths covered |
| Generic Agent Skills package | v1 support (structural convention) |
| Codex / Cursor / OpenClaw / Hermes etc. | Supported but unverified; no adapters generated |

## ⚠️ Limitations

- Since v2: **Create / Improve / Retest**; Improve defaults to diagnose-only or a copy, in-place edits need a backup and per-item confirmation.
- R1 is heuristic, not real model routing.
- R4 is manual/subagent-driven, not automated.
- Not verified on Windows; on Linux use `sha256sum` instead of `shasum`.

## 📝 To be added

- **LICENSE**: (待补充：no license chosen yet)
- **Version**: (待补充：no version declared in the repo)
- **Contributing**: (待补充：CONTRIBUTING not written yet)
