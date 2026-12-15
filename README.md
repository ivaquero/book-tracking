# Tracking

![code size](https://img.shields.io/github/languages/code-size/ivaquero/book-tracking.svg)
![repo size](https://img.shields.io/github/repo-size/ivaquero/book-tracking.svg)

A collection of reproducible notes, notebooks and code on target tracking.
The repository pairs two views of the same material:

- **Typst notes** (`01-参数估计.typ` … `14-交互多模型.typ`,
  `A-雷达数据处理流程.typ`) — Chinese typeset chapters with embedded figures
  and bibliography (`lib/`).
- **Jupyter Book + Python toolkit** (`notebooks/`, `blog-filters/`) — executable
  derivations and a reusable Kalman-family package (`filters`, `models`,
  `plots`, `simulators`, `symbols`).

## Filters

- α-β Filter (g-h Filter)
- α-β-γ Filter (g-h-k Filter)
- Kalman Filter (KF)
- Unscented Kalman Filter (UKF)
- Extended Kalman Filter (EKF)
- Ensemble Kalman Filter (EnKF)
- Particle Filter (PF)
- Interacting Multiple Model (IMM)

## Repository layout

```text
*.typ                 Typst chapters (source for the Chinese tracking notes)
lib/                  Typst helpers, bibliography and metadata
slides/               Typst slides
data/                 CSV data shared by the Typst notes and the notebooks
images/               Figures included by the Typst chapters
notebooks/            Tutorial notebooks (Jupyter Book pages)
blog-filters/         Python toolkit (`filters`, `models`, `plots`, …)
myst.yml              Jupyter Book 2 / MyST configuration (repository root)
```

## Python toolkit and notebook book

The Kalman filter simulation toolkit and its documentation live in
[`blog-filters/`](blog-filters/README.md), while the notebooks it powers are in
`notebooks/`. All runtime/book/dev dependencies are declared in
`blog-filters/pyproject.toml`. From the repository root:

```bash
# Install the toolkit with every extra (book, dev, sim)
uv sync --project blog-filters --all-extras

# Build the Jupyter Book and execute every notebook
uv run --project blog-filters jupyter-book build --html --execute

# Or run the regression suite / linters
uv run --project blog-filters pytest
uv run --project blog-filters ruff check
uv run --project blog-filters ty check --error-on-warning
```

### Figures for the Typst notes

Most PNGs in `images/` are produced by the notebooks in `notebooks/`; the
plotting cells call the modules in `blog-filters/` and mark their intended
output with `# plt.savefig("../images/<name>.png")`. After refreshing notebook
outputs, export them to the Typst book with:

```bash
uv run --project blog-filters python blog-filters/scripts/sync_typ_figures.py
# validate coverage only
uv run --project blog-filters python blog-filters/scripts/sync_typ_figures.py --check
```

The chapter-to-module mapping (both notebook and Typst chapters) is documented
in [`blog-filters/README.md`](blog-filters/README.md).

## Credits

- [Kalman and Bayesian Filters in Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python)
