#!/usr/bin/env python3
"""Validate a generated Agent Skill package against skill-builder §12 (R2 subset).

Usage:
    validate_skill.py <skill-dir> [--brief <brief.md>] [--strict-refs] [--meta] [--json]

Flags:
    --strict-refs  references must have the five fixed sections (generated skills)
    --meta         allow references to cross-link (skill-builder's own design docs)

Exit codes:
    0  all checks pass
    1  one or more checks fail
    2  bad arguments / path missing
    3  prerequisite not met (no SKILL.md)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

BANNED = {"readme", "changelog", "quick_reference", "install", "contributing"}
SCAN_SKIP_DIRS = {"assets", "templates", "node_modules", "__pycache__"}
FIVE_SECTIONS = ["用途", "何时读", "要点", "示例", "禁忌"]


def parse_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    raw = text[3:end].strip("\n")
    body = text[end + 4 :]
    data = {}
    for line in raw.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z0-9_.-]+)\s*:\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
                val = val[1:-1]
            data[key] = val
    return data, body


def parse_brief(path: Path | None) -> dict:
    if not path or not path.is_file():
        return {}
    text = path.read_text(encoding="utf-8")

    def items(key: str) -> list[str]:
        m = re.search(rf"^(\s*){key}:\s*(.*)$", text, re.M)
        if not m:
            return []
        base = len(m.group(1))
        rest = m.group(2).strip()
        if rest.startswith("["):
            inner = rest[1 : rest.rfind("]")]
            return [x.strip().strip('"').strip("'") for x in inner.split(",") if x.strip()]
        out = []
        for line in text[m.end() :].splitlines():
            if not line.strip():
                continue
            indent = len(line) - len(line.lstrip())
            if indent <= base and not line.lstrip().startswith("-"):  # next key at same level
                break
            mm = re.match(r"^\s*-\s*(.+)$", line)
            if mm:
                out.append(mm.group(1).strip().strip('"').strip("'"))
            elif re.match(r"^\s+\w+:", line):
                continue
            else:
                break
        return out

    return {
        "include": items("include"),
        "exclude": items("exclude"),
        "bias": (re.search(r"bias:\s*(\w+)", text) or [None, ""])[1],
        "network": bool(re.search(r"network:\s*true", text)),
    }


def check(cid: str, ok: bool, detail: str) -> dict:
    return {"id": cid, "ok": bool(ok), "detail": detail}


def run(skill: Path, brief: Path | None = None, strict_refs: bool = False, meta: bool = False) -> list[dict]:
    r: list[dict] = []
    skill_md = skill / "SKILL.md"
    if not skill_md.is_file():
        return [check("frontmatter", False, "SKILL.md 不存在")]

    text = skill_md.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(text)
    b = parse_brief(brief)

    extra = set(fm) - {"name", "description"}
    r.append(check("frontmatter", {"name", "description"} <= set(fm), f"fields={sorted(fm)}"))
    r.append(check("frontmatter_portable", not extra, f"额外字段={sorted(extra)}"))
    r.append(check("name_matches_dir", fm.get("name") == skill.name, f"{fm.get('name')} vs {skill.name}"))

    desc = fm.get("description", "")
    has_use = bool(re.search(r"(Use when|当用户要求|用于)", desc, re.I))
    has_not = bool(re.search(r"(Do not use|不要用于|不用于)", desc, re.I))
    r.append(check("description_trigger", has_use and has_not, f"len={len(desc)}"))

    tail = desc.split("不要用于")[-1] if "不要用于" in desc else desc.split("Do not use for")[-1]
    n_ex = len([x for x in re.split(r"[、,，;；]", tail) if x.strip()])
    need = 2 if b.get("bias") == "avoid_false_negative" else 3
    r.append(check("description_exclusions", n_ex >= need, f"排除项={n_ex} need>={need}"))

    r.append(check("description_length", len(desc) <= 500, f"len={len(desc)} <= 500"))
    r.append(check("no_when_to_use_section", not re.search(r"^##\s*(When to use|何时使用)", body, re.M | re.I), "正文无该段"))
    r.append(check("body_line_limit", len(body.splitlines()) <= 500, f"{len(body.splitlines())} lines"))

    links = re.findall(r"\[[^\]]*\]\((references/[^)]+\.md)\)", body)
    r.append(check("reference_links_exist", all((skill / l).is_file() for l in links), f"缺失={[l for l in links if not (skill / l).is_file()]}"))

    refs = sorted((skill / "references").glob("*.md")) if (skill / "references").is_dir() else []
    r.append(check("references_have_when", all("何时读" in x.read_text(encoding="utf-8") for x in refs), f"{len(refs)} 份"))

    if strict_refs:
        bad = [x.name for x in refs if not all(f"## {k}" in x.read_text(encoding="utf-8") for k in FIVE_SECTIONS)]
        r.append(check("references_five_sections", not bad, f"不合规={bad}"))

    if not meta:
        nested = []
        for ref in refs:
            for target in re.findall(r"\]\(([^)]+\.md)\)", ref.read_text(encoding="utf-8")):
                resolved = (ref.parent / target).resolve()
                if not resolved.exists():
                    continue
                try:
                    resolved.relative_to((skill / "references").resolve())
                    nested.append(f"{ref.name}->{target}")
                except ValueError:
                    pass
        r.append(check("references_one_level", not nested, f"references 互链={nested}"))

    banned = []
    for p in skill.rglob("*"):
        if p.is_file() and not (p.relative_to(skill).parts and p.relative_to(skill).parts[0] in SCAN_SKIP_DIRS):
            if p.name.lower() in BANNED or p.stem.lower() in BANNED:
                banned.append(str(p.relative_to(skill)))
    r.append(check("no_banned_files", not banned, f"命中={banned}"))

    r.append(check("has_failure_section", "## 失败处理" in body, "S9 存在"))
    perm = [l for l in body.split("## 权限与安全", 1)[-1].splitlines() if l.strip().startswith(("允许：", "禁止：", "密钥："))]
    r.append(check("has_permission_section", "## 权限与安全" in body and len(perm) >= 3, f"行数={len(perm)}"))

    scripts = sorted((skill / "scripts").glob("*.py")) if (skill / "scripts").is_dir() else []
    bad_scripts = []
    for sc in scripts:
        st = sc.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"Exit codes:(.*?)(?:\"\"\"|$)", st, re.S | re.I)
        block = m.group(1) if m else ""
        if not all(re.search(rf"\b{i}\b", block) for i in (0, 1, 2, 3)):
            bad_scripts.append(sc.name)
    r.append(check("script_contract", not bad_scripts, f"缺退出码说明={bad_scripts}"))

    eval_files = sorted((skill / "evals").glob("*.yaml")) if (skill / "evals").is_dir() else []
    et = "\n".join(f.read_text(encoding="utf-8") for f in eval_files)
    trig = len(re.findall(r"expect:\s*trigger", et))
    neg = len(re.findall(r"expect:\s*no_trigger", et))
    r.append(check("evals_coverage", trig >= 3 and neg >= 2, f"trigger={trig} no_trigger={neg}"))

    if brief:
        missing = [k for k in ("include", "exclude") if not b.get(k)]
        r.append(check("brief_parse", not missing, f"未解析到={missing}（检查缩进/写法）"))

    if b.get("include") and et:
        miss = [x for x in b["include"] if x not in et]
        r.append(check("evals_matches_include", not miss, f"缺正例={miss}"))
    if b.get("exclude") and et:
        miss = [x for x in b["exclude"] if x not in et]
        r.append(check("evals_matches_exclude", not miss, f"缺负例={miss}"))

    if b and not b.get("network") and "## 权限与安全" in body:
        r.append(check("permissions_match_brief", "禁止联网" in body, "network=false 时 S10 含禁止联网"))

    return r


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate an Agent Skill package")
    ap.add_argument("skill_dir")
    ap.add_argument("--brief", default=None)
    ap.add_argument("--strict-refs", action="store_true")
    ap.add_argument("--meta", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    skill = Path(args.skill_dir).expanduser().resolve()
    if not skill.is_dir():
        print(f"[ERROR] not a directory: {skill}", file=sys.stderr)
        return 2
    brief = Path(args.brief).expanduser().resolve() if args.brief else None

    results = run(skill, brief, strict_refs=args.strict_refs, meta=args.meta)
    failed = [x for x in results if not x["ok"]]

    if args.json:
        print(json.dumps({"skill": str(skill), "ok": not failed, "results": results}, ensure_ascii=False, indent=2))
    else:
        print(f"# validate: {skill.name}")
        for x in results:
            print(f"- [{'PASS' if x['ok'] else 'FAIL'}] {x['id']}: {x['detail']}")
        print(f"\n{'PASS' if not failed else 'FAIL'} {len(results) - len(failed)}/{len(results)}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
