# Tracking

A collection of reproducible notes, notebooks and code on target tracking.
The material is a beginner-friendly tutorial on Kalman-family filters,
reorganized from Richard Labbe's
[Kalman-and-Bayesian-Filters-in-Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python).

This site is the executable view of the material: the notebook chapters under
`book/content/` pair derivations with runnable code. The repository also carries a
Chinese typeset counterpart (`01-参数估计.typ` … `14-交互多模型.typ`,
`A-雷达数据处理流程.typ`), maintained in the same repository as Typst source.

## How to read

- **Filter Implementation** — from the grid Bayes filter and the linear Kalman
  filter to sigma-point filters (UKF), ensemble filters (EnKF), particle
  filters and RTS / fixed-lag smoothers.
- **Real Scenario Simulation** — IMM maneuvering-target tracking, radar / robot
  / projectile tracking, and two-sensor data fusion.

## Filters covered

- α-β Filter (g-h Filter)
- α-β-γ Filter (g-h-k Filter)
- Kalman Filter (KF)
- Unscented Kalman Filter (UKF)
- Extended Kalman Filter (EKF)
- Ensemble Kalman Filter (EnKF)
- Particle Filter (PF)
- Interacting Multiple Model (IMM)

## Source

The full source, build instructions and module-level reference live in the
[repository](https://github.com/ivaquero/book-tracking); see its `README.md`
for the contributor workflow. Content is derived from
[Kalman and Bayesian Filters in Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python)
by Richard Labbe, distributed under the MIT license.
