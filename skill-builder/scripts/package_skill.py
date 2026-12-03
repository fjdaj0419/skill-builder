#!/usr/bin/env python3
"""Validate then package a skill directory into <name>.skill (zip, dir at root).

Usage:
    package_skill.py <skill-dir> [--out <dir>] [--force]

Exit codes:
    0  packaged
    1  validation failed or output exists without --force
    2  bad arguments
    3  prerequisite not met (SKILL.md missing)
"""
from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_skill import run  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Package a validated skill into .skill (zip)")
    ap.add_argument("skill_dir")
    ap.add_argument("--out", default=None)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    skill = Path(args.skill_dir).expanduser().resolve()
    if not skill.is_dir() or not (skill / "SKILL.md").is_file():
        print(f"[ERROR] not a skill dir: {skill}", file=sys.stderr)
        return 3

    results = run(skill, None, strict_refs=True)
    failed = [r for r in results if not r["ok"]]
    if failed:
        for r in failed:
            print(f"[FAIL] {r['id']}: {r['detail']}", file=sys.stderr)
        print("[ABORT] validation failed; nothing packaged", file=sys.stderr)
        return 1

    out_dir = Path(args.out).expanduser().resolve() if args.out else skill.parent / f"{skill.name}-dist"
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{skill.name}.skill"
    if target.exists() and not args.force:
        print(f"[ERROR] exists: {target} (use --force)", file=sys.stderr)
        return 1

    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(skill.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts:
                zf.write(p, Path(skill.name) / p.relative_to(skill))

    print(f"packaged {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
