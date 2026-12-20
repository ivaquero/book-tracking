#!/usr/bin/env python3
"""Regenerate Typst figures from the marimo notebooks.

The Typst chapters reference ``images/<name>.png``. Those PNGs are produced by
the notebooks through ``plots.figures.save_figure``; ``images/`` is gitignored,
so a fresh checkout must run the notebooks before compiling the chapters.

This script:

1. scans every ``*.typ`` chapter for ``images/*.png`` references;
2. scans ``book/content/*.py`` for ``save_figure`` markers;
3. executes the producing marimo notebooks (which writes the PNGs), then
   validates that every referenced figure exists on disk.

``--check`` only validates coverage and on-disk files without executing
anything. It is safe to run locally or in CI.

    uv run python scripts/sync_typ_figures.py
    uv run python scripts/sync_typ_figures.py --check
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_DIR = REPO_ROOT / "book" / "content"
IMAGE_DIR = REPO_ROOT / "images"

TYP_IMAGE_RE = re.compile(r"images/([A-Za-z0-9_.-]+\.png)")
SAVEFIG_RE = re.compile(
    r"""(?:savefig\(\s*['"](?:\.\./)?images/|save_figure\(\s*['"])"""
    r"""([^'"]+\.png)['"]"""
)


def typ_references() -> dict[str, list[str]]:
    """Map each referenced image name to the Typst chapters that include it."""
    references: dict[str, list[str]] = {}
    for chapter in sorted(REPO_ROOT.glob("*.typ")):
        text = chapter.read_text(encoding="utf-8")
        for name in TYP_IMAGE_RE.findall(text):
            references.setdefault(name, []).append(chapter.name)
    return references


def notebook_sources() -> dict[str, Path]:
    """Map image names to the marimo notebook that saves them."""
    sources: dict[str, Path] = {}
    for notebook in sorted(NOTEBOOK_DIR.glob("*.py")):
        text = notebook.read_text(encoding="utf-8")
        for name in SAVEFIG_RE.findall(text):
            sources[name] = notebook
    return sources


def execute_notebooks(notebooks: set[Path]) -> bool:
    """Execute marimo notebooks so their ``save_figure`` calls write the PNGs."""
    if not notebooks:
        return True
    with tempfile.TemporaryDirectory(prefix="typst_figures_") as tmp:
        for notebook in sorted(notebooks):
            target = Path(tmp) / f"{notebook.stem}.html"
            print(f"  executing {notebook.relative_to(REPO_ROOT)}")
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "marimo",
                    "export",
                    "html",
                    str(notebook),
                    "-o",
                    str(target),
                ],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            if result.returncode != 0:
                print(result.stderr, file=sys.stderr)
                return False
    return True


def format_size(size: int) -> str:
    """Human-readable byte count for the sync summary."""
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KiB"
    return f"{size / (1024 * 1024):.1f} MiB"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate coverage and on-disk files without executing notebooks",
    )
    args = parser.parse_args()

    references = typ_references()
    sources = notebook_sources()
    missing_sources = sorted(name for name in references if name not in sources)
    missing_files = sorted(
        name for name in references if not (IMAGE_DIR / name).is_file()
    )

    if missing_sources:
        print("Typst images without a notebook source:", file=sys.stderr)
        for name in missing_sources:
            chapters = ", ".join(references[name])
            print(f"  - {name} ({chapters})", file=sys.stderr)
    if missing_files:
        print("Typst images missing from images/:", file=sys.stderr)
        for name in missing_files:
            print(f"  - {name}", file=sys.stderr)

    print(f"Typst references: {len(references)}")
    print(f"Notebook savefig markers: {len(sources)}")

    if args.check:
        return 1 if (missing_sources or missing_files) else 0
    if missing_sources:
        return 1

    if missing_files:
        producers = {sources[name] for name in missing_files}
        if not execute_notebooks(producers):
            print("Failed to execute producing notebooks", file=sys.stderr)
            return 1

    still_missing = sorted(
        name for name in references if not (IMAGE_DIR / name).is_file()
    )
    if still_missing:
        print("Typst images still missing after execution:", file=sys.stderr)
        for name in still_missing:
            print(f"  - {name}", file=sys.stderr)
        return 1

    for name in sorted(references):
        path = IMAGE_DIR / name
        print(f"  {name}: {format_size(path.stat().st_size)}")
    print(f"Verified {len(references)} figure(s) in {IMAGE_DIR.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
