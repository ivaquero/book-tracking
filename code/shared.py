"""Package-neutral numeric vocabulary shared by ``filters`` and ``models``.

These aliases and the RNG helper used to live in ``filters._typing``, which made
``models`` — the layer ``filters`` consumes — import from ``filters`` in turn.
Both packages now depend on this leaf module instead, so no filter needs to
import a model (or vice versa) merely to share a type name.

``filters._typing`` re-exports everything here, so all pre-existing imports such
as ``from filters._typing import Matrix`` keep working unchanged.

Uses Python 3.14 native PEP 695 ``type`` aliases — no ``from __future__`` needed.
"""

from typing import Any

import numpy as np
import numpy.typing as npt

type Matrix = npt.NDArray[np.float64]
type Vector = npt.NDArray[np.float64]
type Measurement = npt.NDArray[np.float64]
# Any caller-supplied measurement — ndarray, list, tuple, or scalar — before
# `reshape_z` normalises it into a `Measurement`.
type MeasurementLike = npt.ArrayLike

type FloatLike = float | np.floating
type MatrixLike = Matrix | FloatLike

type StateLayout = npt.NDArray[np.float64]
type CovarianceLayout = npt.NDArray[np.float64]

__all__ = [
    "CovarianceLayout",
    "FloatLike",
    "Matrix",
    "MatrixLike",
    "Measurement",
    "MeasurementLike",
    "StateLayout",
    "Vector",
    "as_covariance",
    "resolve_rng",
]


def resolve_rng(rng: np.random.Generator | None = None) -> np.random.Generator:
    """Return `rng` when provided, otherwise a fresh unseeded generator.

    Every simulator, resampler and plotting helper that touches randomness
    accepts a `numpy.random.Generator`, so a caller can pin a stream, share
    it across several objects, or thread it through a test fixture. Passing
    `None` matches `np.random.default_rng()` semantics.
    """

    return np.random.default_rng() if rng is None else rng


def as_covariance(value: Any, dim: int, name: str = "P") -> Matrix:
    """Expand a scalar variance to ``value * I`` or validate a full matrix.

    A scalar (including a 0-dimensional array) is broadcast onto the diagonal.
    An array must already be a symmetric ``(dim, dim)`` matrix: a 1-D input used
    to be quietly promoted to a single-row ``(1, dim)`` matrix by
    ``np.atleast_2d``, which then produced broadcast-shaped garbage further down
    the pipeline.
    """

    array = np.asarray(value, dtype=float)
    if array.ndim == 0:
        return np.eye(dim) * float(array)
    if array.shape != (dim, dim):
        raise ValueError(
            f"{name} must be a scalar or a ({dim}, {dim}) matrix, "
            f"got shape {array.shape}"
        )
    if not np.allclose(array, array.T, rtol=1e-10, atol=1e-12):
        raise ValueError(f"{name} must be symmetric")
    return array
