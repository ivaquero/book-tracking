#!/usr/bin/env bash
# Regenerate Typst figures and build the marimo-book site.
#
# The marimo notebooks live in `book/content/` and import the Python packages
# in `code/`. This script:
#   1. executes the notebooks that produce figures referenced by the Typst
#      chapters and writes PNGs into `images/` via plots.figures.save_figure;
#   2. builds the published site from `book/book.yml` into `book/_site`.
#
# Usage:
#   ./scripts/generate_figures.sh              # refresh figures, build the site
#   ./scripts/generate_figures.sh --clean      # drop marimo-book caches first
#
# Requires the dependencies from pyproject.toml:
#   uv sync --all-extras

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

BUILD_ARGS=()
if [[ "${1:-}" == "--clean" ]]; then
    BUILD_ARGS+=(--clean)
fi

echo "[generate_figures] regenerating Typst figures"
uv run python scripts/sync_typ_figures.py

echo "[generate_figures] building marimo-book site"
uv run marimo-book build -b book/book.yml -o _site "${BUILD_ARGS[@]}"

echo "[generate_figures] done. Open book/_site/index.html to review."
echo "[generate_figures] verify coverage: uv run python scripts/sync_typ_figures.py --check"
