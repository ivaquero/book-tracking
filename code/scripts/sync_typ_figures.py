#!/usr/bin/env python3
"""Export notebook figures into the Typst book's ``images/`` directory.

The Typst chapters in the repository root reference figures by file name, e.g.
``02-常增益滤波.typ`` includes ``images/gh-cv.png``.  Those figures are produced
by the notebooks in ``notebooks/`` through ``plots.figures.save_figure(...)``,
which writes into ``images/`` whenever the notebook runs.  This script closes
the loop between the two halves of the project:

1. scan every ``*.typ`` chapter for referenced ``images/*.png`` files;
2. locate the notebook cell that calls ``save_figure`` for that file;
3. (re-)export the PNG from the executed notebook's stored output.

``--check`` only validates coverage (every Typst image has a producing notebook
cell and an existing PNG on disk) and never writes files.  Normal regeneration
happens during notebook execution; the export mode below is a fallback for
notebooks whose stored outputs already contain the PNG.

    uv run --project blog-filters python blog-filters/scripts/sync_typ_figures.py
    uv run --project blog-filters python blog-filters/scripts/sync_typ_figures.py --check
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK_DIR = REPO_ROOT / "notebooks"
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


def notebook_sources() -> dict[str, tuple[Path, int]]:
    """Map intended image names to the last notebook cell that saves them.

    A couple of notebooks reuse the same savefig name in two consecutive cells
    (for example ``gh-g.png``); taking the last match is deterministic and
    matches the final cell that renders the figure.
    """

    sources: dict[str, tuple[Path, int]] = {}
    for notebook in sorted(NOTEBOOK_DIR.glob("*.ipynb")):
        cells = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
        for index, cell in enumerate(cells):
            if cell.get("cell_type") != "code":
                continue
            source = "".join(cell.get("source", []))
            for name in SAVEFIG_RE.findall(source):
                sources[name] = (notebook, index)
    return sources


def extract_png(notebook: Path, index: int, name: str) -> bytes:
    """Decode the PNG output of one notebook cell."""

    cells = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
    outputs = [
        output
        for output in cells[index].get("outputs", [])
        if "image/png" in output.get("data", {})
    ]
    if not outputs:
        msg = f"{notebook.name} cell {index} has no PNG output for {name}; re-execute the notebook"
        raise RuntimeError(msg)
    return base64.b64decode(outputs[-1]["data"]["image/png"])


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
        help="validate coverage and on-disk files without writing anything",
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

    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    written = 0
    for name in sorted(references):
        notebook, index = sources[name]
        payload = extract_png(notebook, index, name)
        target = IMAGE_DIR / name
        previous = target.stat().st_size if target.exists() else 0
        target.write_bytes(payload)
        written += 1
        print(
            f"  {name}: {notebook.stem}[{index}] -> images/{name} "
            f"({format_size(previous)} -> {format_size(len(payload))})"
        )

    print(f"Updated {written} figure(s) in {IMAGE_DIR.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
