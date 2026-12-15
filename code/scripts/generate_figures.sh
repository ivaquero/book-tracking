#!/usr/bin/env bash
# Regenerate every figure that the tutorial notebooks produce.
#
# The notebooks live in `notebooks/` at the repository root and import the
# Python packages in `blog-filters/`. `jupyter-book build --html --execute`
# (Jupyter Book 2 / MyST, configured by the root `myst.yml`) runs each notebook
# top-to-bottom and re-renders the inline outputs. Executed outputs are cached
# under `_build/execute`, so a second run only re-executes notebooks whose code
# changed -- delete that directory (or pass `--clean`) to force a full re-run.
#
# The Typst chapters (`*.typ`) include figures from `images/`; executing the
# notebooks writes them through `plots.figures.save_figure`. Verify coverage
# afterwards with:
#   uv run --project blog-filters python blog-filters/scripts/sync_typ_figures.py --check
#
# Usage:
#   ./blog-filters/scripts/generate_figures.sh              # execute everything, build the site
#   ./blog-filters/scripts/generate_figures.sh --clean      # drop the execution cache first
#
# Requires the `book` + `sim` extras from blog-filters/pyproject.toml
# (jupyter-book>=2, jupyter-server, ipykernel, pandas, PyYAML). Install with:
#   uv sync --project blog-filters --all-extras

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

if command -v uv >/dev/null 2>&1 && [[ -f "$ROOT/blog-filters/pyproject.toml" ]]; then
    JUPYTER_BOOK=(uv run --project "$ROOT/blog-filters" --all-extras jupyter-book)
else
    JUPYTER_BOOK=(jupyter-book)
fi

command -v "${JUPYTER_BOOK[0]}" >/dev/null 2>&1 || {
    echo "[generate_figures] ${JUPYTER_BOOK[0]} not found on PATH. Run: uv sync --project blog-filters --all-extras" >&2
    exit 127
}

if [[ "${1:-}" == "--clean" ]]; then
    echo "[generate_figures] clearing _build/execute"
    "${JUPYTER_BOOK[@]}" clean --execute
fi

# MyST builds the whole project as one site; there is no per-notebook export
# target, so a single-notebook re-run is not expressible here. The execution
# cache keeps repeated runs cheap instead.
echo "[generate_figures] building site with notebook execution from $ROOT"
"${JUPYTER_BOOK[@]}" build --html --execute

echo "[generate_figures] done. Open _build/html/index.html to review."
echo "[generate_figures] verify typst figures: uv run --project blog-filters python blog-filters/scripts/sync_typ_figures.py --check"
