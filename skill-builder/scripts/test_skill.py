#!/usr/bin/env python3
"""Test a generated skill: R1 trigger (heuristic), R2 structure, R3 script smoke.

Usage:
    test_skill.py <skill-dir> [--brief <brief.md>] [--plan | --yes] [--json]

Behavior:
    --plan   print what will be tested, change nothing  (use before asking the user)
    --yes    run the test suite
    (none)   refuse and ask for confirmation (exit 2)

Exit codes:
    0  all executed layers pass
    1  one or more layers fail
    2  confirmation/arguments missing
    3  prerequisite missing (SKILL.md / cases.yaml)
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_skill import run as validate_run  # noqa: E402

STRIP_PREFIX = ("请", "帮我", "麻烦", "帮忙", "把")


def split_cases(text: str) -> list[dict]:
    cases = []
    cur: dict = {}
    for line in text.splitlines():
        m = re.match(r"^\s*-\s+id:\s*(\S+)", line)
        if m:
            if cur:
                cases.append(cur)
            cur = {"id": m.group(1)}
            continue
        for key in ("kind", "input", "expect", "near_miss"):
            m = re.match(rf"^\s*{key}:\s*(.+?)\s*$", line)
            if m and cur is not None:
                cur[key] = m.group(1).strip().strip('"').strip("'")
    if cur:
        cases.append(cur)
    return cases


def describe_parts(desc: str) -> tuple[str, str]:
    for marker in ("不要用于", "Do not use for"):
        if marker in desc:
            head, tail = desc.split(marker, 1)
            return head, tail
    return desc, ""


def strip_prefix(s: str) -> str:
    for p in STRIP_PREFIX:
        if s.startswith(p):
            return s[len(p) :]
    return s


def bigrams(s: str) -> set[str]:
    s = re.sub(r"[\s，。；、,.!?！？:：/]+", "", s.lower())
    return {s[i : i + 2] for i in range(len(s) - 1)}


def judge(inp: str, pos: str, neg: str) -> tuple[str, str]:
    s = strip_prefix(inp.strip())
    for part in re.split(r"[、，,；;。/]", neg):
        part = part.strip()
        if len(part) >= 2 and part in inp:
            return "no_trigger", f"命中排除项「{part}」"
    if len(s) >= 2 and s in pos:
        return "trigger", "命中触发描述"
    pos_bg = bigrams(pos)
    inp_bg = bigrams(inp)
    if not inp_bg:
        return "no_trigger", "空输入"
    cov = len(inp_bg & pos_bg) / len(inp_bg)
    return ("trigger" if cov >= 0.5 else "no_trigger"), f"描述覆盖率 {cov:.2f}"


def plan(skill: Path, cases: list[dict], checks: int, scripts: list[Path]) -> str:
    trig = [c for c in cases if c.get("kind", "trigger") == "trigger"]
    pos = [c for c in trig if c.get("expect") == "trigger"]
    neg = [c for c in trig if c.get("expect") == "no_trigger"]
    lines = [
        f"计划测试 `{skill.name}`：",
        f"- R1 触发：{len(trig)} 条（正例 {len(pos)} / 负例 {len(neg)}，启发式判定）",
        f"- R2 结构：{checks} 项静态检查（validate_skill）",
        f"- R3 执行：{len(scripts)} 个脚本跑 `--help`",
        "- R4 盲读：不自动执行，需人工/子代理另做",
        "",
        "预计 <10 秒；只读，不修改任何文件。确认后加 `--yes` 运行。",
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Test a generated skill")
    ap.add_argument("skill_dir")
    ap.add_argument("--brief", default=None)
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--yes", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    skill = Path(args.skill_dir).expanduser().resolve()
    if not skill.is_dir() or not (skill / "SKILL.md").is_file():
        print(f"[ERROR] not a skill dir: {skill}", file=sys.stderr)
        return 3

    cases_file = next(iter(sorted((skill / "evals").glob("*.yaml"))), None) if (skill / "evals").is_dir() else None
    if cases_file is None:
        print("[ERROR] no evals/*.yaml", file=sys.stderr)
        return 3
    cases = split_cases(cases_file.read_text(encoding="utf-8"))
    scripts = sorted((skill / "scripts").glob("*.py")) if (skill / "scripts").is_dir() else []

    brief = Path(args.brief).expanduser().resolve() if args.brief else None
    checks = validate_run(skill, brief, strict_refs=True)

    if args.plan:
        print(plan(skill, cases, len(checks), scripts))
        return 0
    if not args.yes:
        print(plan(skill, cases, len(checks), scripts))
        print("\n[WAIT] 未运行：先向用户确认，再加 --yes。", file=sys.stderr)
        return 2

    desc = (skill / "SKILL.md").read_text(encoding="utf-8")
    fm = re.search(r"^---\n(.*?)\n---", desc, re.S)
    d = re.search(r"^description:\s*(.*)$", fm.group(1), re.M).group(1).strip().strip('"') if fm else ""
    pos, neg = describe_parts(d)

    results = {"R1": [], "R2": [], "R3": []}
    for c in cases:
        if c.get("kind", "trigger") != "trigger":
            continue
        actual, why = judge(c.get("input", ""), pos, neg)
        results["R1"].append({"id": c["id"], "input": c.get("input"), "expect": c.get("expect"), "actual": actual, "why": why, "ok": actual == c.get("expect")})

    for chk in checks:
        results["R2"].append({"id": chk["id"], "ok": chk["ok"], "detail": chk["detail"]})

    for sc in scripts:
        try:
            p = subprocess.run([sys.executable, str(sc), "--help"], capture_output=True, text=True, timeout=20)
            ok, detail = p.returncode == 0, f"exit={p.returncode}"
        except Exception as exc:  # noqa: BLE001
            ok, detail = False, str(exc)
        results["R3"].append({"id": sc.name, "ok": ok, "detail": detail})

    summary = {k: (sum(1 for x in v if x["ok"]), len(v)) for k, v in results.items()}
    passed = all(ok == total for ok, total in summary.values()) and bool(cases)

    if args.json:
        print(json.dumps({"skill": skill.name, "passed": passed, "summary": summary, "results": results}, ensure_ascii=False, indent=2))
    else:
        print(f"# test: {skill.name}\n")
        for k, rows in results.items():
            for x in rows:
                mark = "PASS" if x["ok"] else "FAIL"
                extra = x.get("why") or x.get("detail", "")
                print(f"- [{mark}] {k} {x['id']}: {extra}")
            ok, total = summary[k]
            print(f"  {k}: {ok}/{total}\n")
        print(("PASS 🎉 " if passed else "FAIL ") + f"R1 {summary['R1'][0]}/{summary['R1'][1]} · R2 {summary['R2'][0]}/{summary['R2'][1]} · R3 {summary['R3'][0]}/{summary['R3'][1]}")
        if not passed:
            print("\n失败项回改建议：")
            if any(not x["ok"] for x in results["R1"]):
                print("- R1 触发：回第 2 组改 description（触发句/排除项/同义词）")
            if any(not x["ok"] for x in results["R2"]):
                print("- R2 结构：按失败检查项回 §3/§4/§8 或 P1")
            if any(not x["ok"] for x in results["R3"]):
                print("- R3 执行：修对应脚本，确保 --help 退出 0")

    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
