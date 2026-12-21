# Tracking

![code size](https://img.shields.io/github/languages/code-size/ivaquero/book-tracking.svg)
![repo size](https://img.shields.io/github/repo-size/ivaquero/book-tracking.svg)

A collection of reproducible notes, notebooks and code on target tracking.
The material is a beginner-friendly tutorial on Kalman-family filters,
reorganized from Richard Labbe's
[Kalman-and-Bayesian-Filters-in-Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python).

The reader-facing introduction is [`book/content/intro.md`](book/content/intro.md),
which is the homepage of the [online book](https://ivaquero.github.io/book-tracking/).
This file documents the repository itself: the two source views are the
**Typst notes** (`01-参数估计.typ` … `14-交互多模型.typ`,
`A-雷达数据处理流程.typ`, Chinese typeset chapters in `lib/`) and the
**marimo + Python toolkit** (`book/content/`, `code/` — executable derivations
calling `filters`, `models`, `plots`, `simulators`, `symbols`; published through
`book/book.yml`).

## Repository layout

```text
*.typ                 Typst chapters (source for the Chinese tracking notes)
lib/                  Typst helpers, bibliography and metadata
slides/               Typst slides
book/data/            CSV data shared by the Typst notes and the notebooks
images/               Figures included by the Typst chapters
book/                 marimo-book config and notebook chapters (site source)
code/                 Python toolkit (`filters`, `models`, `plots`, …)
scripts/              Figure export / verification scripts
```

## Run locally

The toolkit targets **Python 3.14** and is managed with [uv](https://docs.astral.sh/uv/).
Project dependencies — runtime, `book`, `dev`, `sim` — are declared in
`pyproject.toml` only. Linters (`ruff`, `ty`) live in the system environment and
are intentionally not project dependencies. Run the commands from the
repository root:

```bash
# 1. Create the pinned environment (marimo-book lives in the dev dependency group)
uv sync --all-extras

# 2. Build the static book from the marimo notebooks (book/book.yml)
uv run marimo-book check -b book/book.yml
uv run marimo-book build -b book/book.yml -o _site

# 3. Open the rendered HTML
open book/_site/index.html       # Windows: start book/_site/index.html

# 4. Regenerate the notebook figures used by the Typst notes
uv run python scripts/sync_typ_figures.py

# 5. Run the regression suite (project env) and linters (system tools)
uv run pytest
ruff check code scripts book
ruff format --check code scripts book
ty check --error-on-warning code scripts
python scripts/check_notebooks.py
```

Continuous integration mirrors the local workflow — `ruff check`, `ruff format
--check`, `ty check --error-on-warning`, the notebook naming check
(`scripts/check_notebooks.py`), `pytest`, Typst chapter compilation,
and finally `marimo-book build` — and runs on every push. The generated site
in `book/_site/` is published to GitHub Pages.

## Chapter ↔ module map

| Chapter (Part 1 · Filter Implementation)              | Filter modules                                                                        | Support modules                                                                                                         |
| ----------------------------------------------------- | ------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `filters-bayes` — Grid Bayes filter                   | `filters.bayes`                                                                       | `plots.plot_bayes`                                                                                                      |
| `filters-kf-basic` — Linear Kalman filter             | `filters.bayes`, `filters.stats`                                                      | `models.const_vel`, `plots.plot_bayes`, `plots.plot_common`, `plots.plot_kf`, `simulators.datagen`, `simulators.linear` |
| `filters-kf-design` — Designing the KF (Q, R, tuning) | `filters.kalman`, `filters.helpers`, `filters.stats`                                  | `models.const_acc`, `models.const_vel`, `models.noise`, `plots.plot_common`, `plots.plot_kf`, `simulators.linear`       |
| `filters-ghk` — α-β and α-β-γ filters                 | `filters.ghk`                                                                         | `plots.plot_gh`, `simulators.datagen`                                                                                   |
| `filters-kf-plus` — Nonlinear KF (UKF, EnKF)          | `filters.kalman`, `filters.kalman_ukf`, `filters.kalman_enkf`, `filters.sigma_points` | `models.noise`, `plots.plot_common`, `plots.plot_kf_plus`                                                               |
| `filters-smoothers` — RTS & fixed-lag smoothers       | `filters.kalman`, `filters.smoothers`                                                 | `plots.plot_smoother`                                                                                                   |
| `filters-pf` — Particle filter                        | (inlined in the notebook)                                                             | `plots.plot_pf`, `simulators.robot`                                                                                     |

| Chapter (Part 2 · Real Scenario Simulation)                   | Filter modules                                                                       | Support modules                                                                                                                                             |
| ------------------------------------------------------------- | ------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `filters-maneuver` — IMM maneuvering target                   | `filters.imm`, `filters.kalman`                                                      | `models.const_acc`, `models.const_vel`, `models.noise`, `plots.plot_common`, `plots.plot_kf`, `simulators.maneuver`                                         |
| `filters-task-tracking` — Radar / robot / projectile tracking | `filters.kalman`, `filters.kalman_ekf`, `filters.kalman_ukf`, `filters.sigma_points` | `models.const_acc`, `models.const_vel`, `models.noise`, `plots.plot_common`, `simulators.radar`, `simulators.robot`, `simulators.trajectory`                |
| `filters-task-fusion` — Two-sensor data fusion                | `filters.fusion`, `filters.kalman`                                                   | `models.const_acc`, `models.const_vel`, `models.noise`, `plots.plot_common`, `plots.plot_kf`, `simulators.datagen`, `simulators.linear`, `simulators.radar` |

## Typst notes ↔ toolkit map

The Chinese Typst notes at the repository root (`01-参数估计.typ` …
`14-交互多模型.typ`, `A-雷达数据处理流程.typ`) are the typeset counterpart of
the same material. Dataset files used by both halves live in `book/data/`.

| Typst chapter            | Topic                                                               | Notebook(s)                                   | Toolkit modules                                                                                                                                                            |
| ------------------------ | ------------------------------------------------------------------- | --------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `01-参数估计.typ`        | MLE / MAP / LSE / MMSE and estimator properties                     | — (theory; recursive LSE demo not yet ported) | `filters.lsq`, `filters.stats`                                                                                                                                             |
| `02-常增益滤波.typ`      | α-β and α-β-γ (g-h / g-h-k) filters                                 | `filters-ghk`                                 | `filters.ghk`, `simulators.datagen`, `plots.plot_gh`                                                                                                                       |
| `03-一维卡尔曼滤波.typ`  | One-dimensional Kalman filter                                       | `filters-kf-basic`                            | `filters.kalman`, `filters.stats`, `models.const_vel`, `simulators.linear`                                                                                                 |
| `04-多维卡尔曼滤波.typ`  | Multi-dimensional Kalman filter                                     | `filters-kf-basic`                            | `filters.kalman`, `models.const_vel`                                                                                                                                       |
| `05-卡尔曼滤波设计.typ`  | Process/measurement noise, NEES, likelihood, initialization         | `filters-kf-design`                           | `filters.kalman`, `filters.helpers`, `filters.stats`, `models.const_acc`, `models.const_vel`, `models.noise`, `simulators.linear`                                          |
| `06-无迹卡尔曼滤波.typ`  | Unscented Kalman filter and sigma points                            | `filters-kf-plus`                             | `filters.kalman_ukf`, `filters.sigma_points`, `filters.kalman`, `plots.plot_kf_plus`                                                                                       |
| `07-扩展卡尔曼滤波.typ`  | Extended Kalman filter                                              | `filters-kf-plus`, `filters-task-tracking`    | `filters.kalman_ekf`, `filters.kalman`, `plots.plot_kf_plus`                                                                                                               |
| `08-随机卡尔曼滤波.typ`  | Ensemble Kalman filter                                              | `filters-kf-plus`                             | `filters.kalman_enkf`                                                                                                                                                      |
| `09-粒子滤波.typ`        | Particle filter and resampling schemes                              | `filters-pf`                                  | `simulators.robot`, `plots.plot_pf` (inline loop; `filters.particle`, `filters.resamplers` available)                                                                      |
| `10-传感融合.typ`        | Measurement fusion and state fusion                                 | `filters-task-fusion`                         | `filters.fusion`, `filters.kalman`, `plots.plot_kf`                                                                                                                        |
| `11-跟踪仿真.typ`        | Projectile, aircraft and bicycle-robot tracking                     | `filters-task-tracking`                       | `filters.kalman`, `filters.kalman_ekf`, `filters.kalman_ukf`, `filters.robot_ekf`, `filters.sigma_points`, `simulators.trajectory`, `simulators.radar`, `simulators.robot` |
| `12-平滑.typ`            | Fixed-interval RTS and fixed-lag smoothing                          | `filters-smoothers`                           | `filters.smoothers`, `plots.plot_smoother`                                                                                                                                 |
| `13-机动目标跟踪.typ`    | Adaptive Q, fading memory, coordinated turn                         | `filters-maneuver`                            | `filters.kalman` (fade-memory `alpha`), `filters.kalman_fm`, `filters.imm`, `models.const_acc`, `models.const_vel`, `models.coord_turn`, `simulators.maneuver`             |
| `14-交互多模型.typ`      | MMAE and IMM                                                        | `filters-maneuver`                            | `filters.imm`, `filters.kalman`                                                                                                                                            |
| `A-雷达数据处理流程.typ` | Radar data-processing pipeline (TAS/TWS, clutter, track management) | — (system-level notes)                        | `simulators.radar`, `models.clutter`, `plots.plot_radar`, `symbols.radar`                                                                                                  |

## Figures shared with the Typst notes

Most PNGs in the root `images/` directory are produced by the notebooks in
`book/content/`, which call the toolkit's
`plots.figures.save_figure("<name>.png")` helper after drawing a figure. The
helper resolves the repository's `images/` directory from its own location, so
the write works no matter which directory the marimo kernel starts in. File
names match the corresponding `.typ` chapter include
(`image("images/adkf-cv.png")`).

```bash
# Validate that every image referenced by a .typ file has a notebook source
# and an existing PNG on disk (never writes files).
uv run python scripts/sync_typ_figures.py --check

# Fallback: re-export the PNGs from the notebooks' stored cell outputs.
uv run python scripts/sync_typ_figures.py
```

The check reports every referenced figure (`37` at the time of writing). The
CI workflow runs this script before compiling the Typst chapters, so a fresh
checkout can validate all figures without a separate execution step.

## Toolkit structure

### `filters` — filter implementations

- [x] `bayes` — grid Bayesian filter
- [x] `fusion` — multi-sensor fusion helpers
- [x] `ghk` — α-β-γ filtering
- [ ] `ghq` — Gauss-Hermite quadrature helpers (not yet integrated into a chapter)
- [x] `helpers` — `KFSaver` and other auxiliary tools
- [x] `imm` — interacting multiple models
- [x] `kalman` — linear Kalman filter
- [ ] `kalman_ckf` — cubature Kalman filter (not yet integrated into a chapter)
- [x] `kalman_ekf` — extended Kalman filter
- [x] `kalman_enkf` — ensemble Kalman filter
- [ ] `kalman_fm` — fading-memory filter (not yet integrated into a chapter)
- [ ] `kalman_hinf` — H∞ filter (not yet integrated into a chapter)
- [x] `kalman_ukf` — unscented Kalman filter
- [ ] `lsq` — least-squares filter (not yet integrated into a notebook; backs the estimation notes)
- [ ] `particle` — particle filter class (not yet integrated; the PF chapter inlines its own loop)
- [ ] `resamplers` — particle resampling schemes (not yet integrated into a chapter)
- [x] `sigma_points` — unscented sigma-point generators
- [x] `smoothers` — RTS and fixed-lag smoothers
- [ ] `solvers` — Runge-Kutta and ODE helpers (not yet integrated into a chapter)
- [x] `stats` — statistical helpers (`gaussian`, `gaussian_pdf`, …)
- [ ] `transformers` — measurement / state transforms (not yet integrated into a chapter)

### `models` — motion & noise models

- [x] `const_acc` — constant-acceleration model
- [x] `const_vel` — constant-velocity model
- [x] `coord_turn` — coordinated-turn model
- [x] `clutter` — Poisson clutter generator (used by scenario code, not by any chapter yet)
- [x] `noise` — process & measurement noise helpers
- [x] `ssmodel` / `ssmodel_linear` / `ssmodel_nonlinear` — state-space base classes

The classes are the supported entry point. `StateSpaceModel` fixes the contract
(`fx`, `hx`, `jacobian_x`, `jacobian_h`, `process_cov`, `measurement_cov`) and
satisfies `filters._typing.StateSpaceModelLike` structurally, so a model is
handed straight to either estimator:

```python
from models import ConstantVelocity
from filters.kalman_ekf import ExtendedKalmanFilter
from filters.kalman_ukf import UnscentedKalmanFilter
from filters.sigma_points import MerweScaledSigmas

model = ConstantVelocity(dt=0.1, axes=2, process_var=0.01, measurement_var=0.25)
ekf = ExtendedKalmanFilter.from_model(model, x0=[0, 1, 0, 1], P0=500.0)
ukf = UnscentedKalmanFilter.from_model(
    model, MerweScaledSigmas(n=model.dim_x, alpha=1e-3, beta=2.0, kappa=3 - model.dim_x)
)
```

A nonlinear model only has to implement `fx`/`hx`: the Jacobians fall back to
central differences, and `LinearModel(F=..., H=..., L=...)` covers an arbitrary
linear plant without a new class. The free functions
(`constant_velocity_transition_matrix`, `KFCA3d`, …) stay public for the
notebooks; they are no longer the only way in. Note the legacy suffix counts
*state entries per axis* (`KFCA3d` is a three-state single-axis filter), so
prefer the classes' explicit `axes=` argument in new code.

Models also expose `fx_many`/`hx_many` for vectorised propagation: they accept
either one state `(dim_x,)` or a batch `(n, dim_x)` and are numerically
identical to looping over `fx`/`hx`. The UKF picks the batch path automatically
when its `fx`/`hx` are the attached model's own methods, cutting sigma-point
propagation from ~75 ms to <1 ms per 20 000 points. A custom `fx=` callable
keeps the original per-point loop.

Numeric type aliases and `resolve_rng` live in the package-neutral `shared.py`;
both `filters` and `models` import from it. `filters._typing` still re-exports
them, so existing imports are unchanged, and importing `models` no longer pulls
in any `filters` module.

### `plots` — plotting helpers

- [x] `figures` — `save_figure` exporter for the Typst book's `images/`
- [x] `plot_bayes` — Bayesian grid plots
- [x] `plot_common` — measurement / trajectory / residual plots
- [x] `plot_gh` — α-β-γ plots
- [x] `plot_kf` — linear KF plots
- [x] `plot_kf_plus` — nonlinear KF plots (UKF / EnKF / sigma points)
- [x] `plot_pf` — particle-filter plots
- [x] `plot_radar` — radar / two-sensor plots
- [x] `plot_smoother` — smoother plots

### `simulators` — synthetic data & scenarios

- [x] `datagen` — CV/CA trajectory & measurement generators
- [x] `linear` — linear-motion simulator
- [x] `maneuver` — maneuvering-target simulator
- [x] `radar` — ground-radar simulator
- [x] `robot` — differential-drive robot simulator
- [x] `trajectory` — projectile / ballistic simulator

### `symbols` — symbolic derivations

- [x] `radar` — SymPy Jacobian for the slant-range measurement
- [x] `robot` — SymPy Jacobians for the bicycle-model robot

## Notes on the code

The toolkit is a clean-room reorganisation of the filterpy codebase rather than
a compatibility fork: the goal is to demonstrate what a Kalman-family teaching
library looks like when it is written **for** Python 3.14 instead of ported to
it. That shows up in three places.

- **Typing is first-class.** Every package ships a PEP 561 `py.typed` marker
  and uses PEP 695 `type` aliases plus `numpy.typing.NDArray[np.float64]` in
  `filters._typing`. `KalmanFilter`, `ExtendedKalmanFilter`, and friends
  satisfy the runtime-checkable `Filter` protocol, so IMM / MMAE / plotting
  helpers accept anything structural instead of requiring inheritance.
- **Batch and smoother APIs return `NamedTuple`s.** `BatchOutput`,
  `Batch2Output`, `RtsOutput`, `UkfRtsOutput`, `SmootherOutput`, and
  `IMMOutput` expose `.means` / `.covs` / `.x` / `.P` fields while still
  unpacking as ordinary tuples — no existing notebook or test breaks.
- **Randomness is injected, not global.** Simulators, plotting helpers,
  resamplers, and clutter models take an explicit
  `numpy.random.Generator` (`rng=`) resolved through `filters._typing.resolve_rng`.
  The legacy `seed=` keyword is retired; pass `rng=np.random.default_rng(seed)`
  at the call site to pin reproducibility bit-for-bit.
- **Notebook variables never use a leading underscore.** In `book/content/*.py`
  every variable — including cell-local scratch names — is plainly named;
  cell-local duplicates are disambiguated with numeric suffixes (`ax_1`,
  `xs_2`, `rng_3`). Only the `_` placeholder (unused unpacked values and loop
  counters) and dunders (`__generated_with`, `__name__`) are exempt.
  `scripts/check_notebooks.py` enforces the rule in CI.

Every module is a plain Python package (no `sys.path` hacks) so you can
`uv sync` or `pip install -e .` and import
from anywhere.

## TODO

- Chapter-end **Summary / Key terms / Exercises / Further reading** sections
  (present in the original rlabbe book, not yet ported).
- Wire the "not yet integrated" filters (`ghq`, `kalman_ckf`, `kalman_fm`,
  `kalman_hinf`, `lsq`, `particle`, `resamplers`, `solvers`, `transformers`)
  into dedicated notebook chapters, matching the Typst notes.
- Add PDA / clutter-aware tracking chapter that consumes `models.clutter` and
  documents the radar pipeline from `A-雷达数据处理流程.typ`.
- Add Singer motion model (`models.singer`) for maneuver-target literature.

## Credits

- [Kalman and Bayesian Filters in Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python)

## License

Content derived from
[Kalman-and-Bayesian-Filters-in-Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python)
by Richard Labbe, distributed under the MIT license.
