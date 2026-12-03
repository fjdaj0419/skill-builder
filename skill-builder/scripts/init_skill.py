#!/usr/bin/env python3
"""Scaffold a minimal Agent Skill package.

Usage:
    init_skill.py <name> --path <parent-dir> [--with scripts,refs,assets,evals]

Exit codes:
    0  created
    1  refused (exists / invalid name)
    2  bad arguments
    3  prerequisite not met (parent dir missing)
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

TEMPLATE = """---
name: {name}
description: "<把 X 变成 Y>。当用户要求<触发说法 1/2/3>时使用；不要用于<排除 1、2、3>。"
---

# {title}

## 目标

把 {{输入}} 变成 {{输出}}。仅处理 {{范围}}，不处理 {{边界}}。

## 输入

- 必需：<输入项 1>
- 可选：<输入项 2>（默认 <值>）
- 缺失时：停下来问 <缺什么>

## 工作流

1. 读取并校验输入（见「输入」）→ 产出：校验结果；失败判定：缺项即停止。
2. 执行 <核心动作> → 产出：<中间产物>；失败判定：退出码≠0。
3. 按「输出规范」生成 <输出> → 产出：<输出>；失败判定：生成失败即停止。
4. 对照成功判据逐条校验（<n> 条）→ 产出：校验结果；失败判定：任一不满足即停止。

## 输出规范

格式：<格式>
命名：<命名>
判定：<判据 1（manual）；判据 2（manual）>

## 失败处理

| 现象 | 处理 |
|---|---|
| 前置检查不通过 | 停止并报告缺失项 |

## 权限与安全

允许：无（不写盘）
禁止：禁止联网、禁止调用付费接口、禁止推送、禁止修改原文件
密钥：无（只读环境变量）

## 资源索引

- `scripts/<file>` — <何时运行>
"""

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def main() -> int:
    ap = argparse.ArgumentParser(description="Scaffold a minimal Agent Skill package")
    ap.add_argument("name")
    ap.add_argument("--path", required=True)
    ap.add_argument("--with", dest="with_parts", default="", help="scripts,refs,assets,evals")
    args = ap.parse_args()

    if not NAME_RE.match(args.name):
        print(f"[ERROR] invalid name: {args.name} (^[a-z0-9][a-z0-9-]*$)", file=sys.stderr)
        return 2

    parent = Path(args.path).expanduser().resolve()
    if not parent.is_dir():
        print(f"[ERROR] parent not found: {parent}", file=sys.stderr)
        return 3

    target = parent / args.name
    if target.exists():
        print(f"[ERROR] exists: {target}", file=sys.stderr)
        return 1

    target.mkdir(parents=True)
    (target / "SKILL.md").write_text(
        TEMPLATE.format(name=args.name, title=args.name), encoding="utf-8"
    )

    parts = {p.strip() for p in args.with_parts.split(",") if p.strip()}
    mapping = {"scripts": "scripts", "refs": "references", "assets": "assets", "evals": "evals"}
    for key, dirname in mapping.items():
        if key in parts:
            (target / dirname).mkdir(exist_ok=True)

    if "evals" in parts:
        (target / "evals" / "cases.yaml").write_text(
            "version: 1\nskill: {}\ncases: []  # TODO：补 3 条正例、2 条负例、近义与输出用例\n".format(args.name),
            encoding="utf-8",
        )

    print(f"created {target} ({date.today().isoformat()})")
    print("next: 填 SKILL.md 与 evals/cases.yaml，然后运行 scripts/validate_skill.py <dir>")
    print("note: evals 未填前，validate 会按预期报 evals_coverage FAIL")
    return 0


if __name__ == "__main__":
    sys.exit(main())
