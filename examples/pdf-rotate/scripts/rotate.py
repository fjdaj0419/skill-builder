#!/usr/bin/env python3
"""Rotate every page of a PDF by 90/180/270 degrees.

Usage:
    rotate.py --input <in.pdf> --output <out.pdf> --degrees {90,180,270} [--overwrite]

    scripts/ is resolved relative to the SKILL.md directory.

Exit codes:
    0  success (page count unchanged)
    1  processing failed / page count changed
    2  bad arguments (missing file, same input/output, bad degrees, output exists without --overwrite, missing output dir, encrypted/0-page PDF)
    3  prerequisite not met (pypdf missing)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Rotate every page of a PDF")
    p.add_argument("--input", required=True, help="input PDF path")
    p.add_argument("--output", required=True, help="output PDF path")
    p.add_argument("--degrees", required=True, type=int, choices=(90, 180, 270), help="clockwise degrees")
    p.add_argument("--overwrite", action="store_true", help="allow replacing an existing output file")
    return p


def main() -> int:
    args = build_parser().parse_args()

    src = Path(args.input).expanduser()
    dst = Path(args.output).expanduser()

    if not src.is_file():
        print(f"[ERROR] input not found: {src}", file=sys.stderr)
        return 2
    if src.resolve() == dst.resolve():
        print("[ERROR] refuse to overwrite input; choose another --output", file=sys.stderr)
        return 2
    if dst.exists() and not args.overwrite:
        print(f"[ERROR] output exists: {dst} (pass --overwrite)", file=sys.stderr)
        return 2
    if not dst.parent.is_dir():
        print(f"[ERROR] output directory missing: {dst.parent}", file=sys.stderr)
        return 2

    try:
        from importlib.metadata import version
        from pypdf import PdfReader, PdfWriter
        if tuple(int(x) for x in version("pypdf").split(".")[:1]) < (5,):
            print(f"[ERROR] pypdf>=5.0 required, found {version('pypdf')}", file=sys.stderr)
            return 3
    except ImportError:
        print("[ERROR] pypdf>=5.0 is required: pip install 'pypdf>=5.0'", file=sys.stderr)
        return 3

    try:
        reader = PdfReader(str(src))
        if reader.is_encrypted:
            print("[ERROR] encrypted PDF: decrypt first", file=sys.stderr)
            return 2
        if len(reader.pages) == 0:
            print("[ERROR] 0-page PDF", file=sys.stderr)
            return 2
        writer = PdfWriter()
        for page in reader.pages:
            page.rotate(args.degrees)
            writer.add_page(page)
        with open(dst, "wb") as fh:
            writer.write(fh)
    except Exception as exc:  # noqa: BLE001
        print(f"[ERROR] rotate failed: {exc}", file=sys.stderr)
        return 1

    if len(PdfReader(str(dst)).pages) != len(reader.pages):
        print("[ERROR] page count changed", file=sys.stderr)
        return 1

    rots = [p.rotation for p in PdfReader(str(dst)).pages]
    print(f"rotated {len(reader.pages)} page(s) by {args.degrees}° -> {dst}; rotations={rots}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
