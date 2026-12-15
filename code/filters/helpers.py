import contextlib
import inspect
import math
import sys
from collections import defaultdict, deque
from copy import deepcopy
from typing import Any

import numpy as np
from scipy import stats

from shared import as_covariance  # noqa: F401  # re-exported for filters.*


class KFSaver:
    def __init__(
        self,
        kf,
        ignore=(),
        *,
        save_current=False,
        skip_private=False,
        skip_callable=False,
    ):
        self._kf = kf
        self._DL = defaultdict(list)
        # Arrays built by ``to_array``; kept apart from ``_DL`` so ``save()``
        # can keep appending raw values without mixing flattened/unflattened
        # rows.
        self._arrays: dict[str, Any] | None = None
        self._skip_private = skip_private
        self._skip_callable = skip_callable
        self._ignore = ignore
        self._len = 0

        properties = inspect.getmembers(type(kf), lambda o: isinstance(o, property))
        self.properties = [p for p in properties if p[0] not in ignore]

        if save_current:
            self.save()

    def __getattr__(self, name: str) -> Any:
        # Statically-typed escape hatch: ``save()`` copies every filter
        # attribute into ``__dict__``, so dynamic names cannot be declared.
        raise AttributeError(
            f"{type(self).__name__!r} object has no attribute {name!r}"
        )

    def save(self):
        kf = self._kf

        # force all attributes to be computed.
        for prop in self.properties:
            self._DL[prop[0]].append(getattr(kf, prop[0]))

        v = deepcopy(kf.__dict__)

        if self._skip_private:
            for key in list(v.keys()):
                if key.startswith("_"):
                    del v[key]

        if self._skip_callable:
            for key in list(v.keys()):
                if callable(v[key]):
                    del v[key]

        for ig in self._ignore:
            if ig in v:
                del v[ig]

        for key in list(v.keys()):
            self._DL[key].append(v[key])

        self._arrays = None
        self.__dict__.update(self._DL)
        self._len += 1

    def __getitem__(self, key):
        if self._arrays is not None and key in self._arrays:
            return self._arrays[key]
        return self._DL[key]

    def __setitem__(self, key, newvalue):
        self._DL[key] = newvalue
        if self._arrays is not None:
            self._arrays[key] = newvalue
            self.__dict__.update(self._arrays)
        else:
            self.__dict__.update(self._DL)

    def __len__(self):
        return self._len

    @property
    def keys(self):
        """list of all keys"""
        return list(self._DL.keys())

    def to_array(self, *, flatten=False):
        arrays = {}
        for key in self.keys:
            try:
                arrays[key] = np.array(self._DL[key])
            except Exception as e:
                # keep the mapping and the attribute view consistent
                self._arrays = None
                self.__dict__.update(self._DL)
                error_message = f"could not convert {key} into np.array"
                raise ValueError(error_message) from e
        self._arrays = arrays
        self.__dict__.update(self._arrays)
        if flatten:
            self.flatten()

    def flatten(self):
        """Drop trailing singleton axes, e.g. ``(n, 3, 1)`` to ``(n, 3)``.

        The old ``shape[2]`` lookup raised on 1-D and 2-D arrays and the
        exception was swallowed, so column vectors were never flattened.
        """

        if self._arrays is None:
            return
        for key in self.keys:
            arr = self._arrays.get(key)
            if not isinstance(arr, np.ndarray):
                continue
            while arr.ndim > 1 and arr.shape[-1] == 1:
                arr = arr[..., 0]
            self._arrays[key] = arr
        self.__dict__.update(self._arrays)

    def __repr__(self):
        return f"<KFSaver object at {hex(id(self))}\n  Keys: {' '.join(self.keys)}>"


def mahalanobis(y, S) -> float:
    """Mahalanobis distance of the innovation ``y`` under covariance ``S``.

    Returns 0.0 before the first update (``S`` still all zeros) and falls back
    to the pseudo-inverse when ``S`` is singular, so reading the property never
    raises. Accepts ``y`` as either ``(dim_z,)`` or ``(dim_z, 1)``.
    """
    y = np.asarray(y, dtype=float).reshape(-1)
    S = np.asarray(S, dtype=float)
    if not np.any(S):
        return 0.0
    try:
        squared = float(y @ np.linalg.solve(S, y))
    except np.linalg.LinAlgError:
        squared = float(y @ np.linalg.pinv(S) @ y)
    return math.sqrt(max(squared, 0.0))


_MIN_LIKELIHOOD = sys.float_info.min
_LOG_MIN_LIKELIHOOD = math.log(_MIN_LIKELIHOOD)


def log_likelihood_of(y, S) -> float:
    """Gaussian log-likelihood of innovation ``y`` under covariance ``S``.

    Single implementation shared by KF/EKF/UKF/CKF and :func:`likelihood_of`.
    Singular covariances are accepted (``allow_singular=True``) so the four
    filters no longer disagree on degenerate ``S``; an all-zero covariance
    (before the first update) returns the same floor the class initialisers
    use instead of raising.
    """

    y_arr = np.asarray(y, dtype=float).reshape(-1)
    S_arr = np.asarray(S, dtype=float)
    if y_arr.size == 0 or not np.any(S_arr):
        return _LOG_MIN_LIKELIHOOD
    value = float(
        stats.multivariate_normal.logpdf(x=y_arr, cov=S_arr, allow_singular=True)
    )
    return value if math.isfinite(value) else _LOG_MIN_LIKELIHOOD


def likelihood_from_log(log_likelihood: float) -> float:
    """Exponentiate a log-likelihood, floored at ``sys.float_info.min``."""

    value = float(np.exp(log_likelihood))
    return _MIN_LIKELIHOOD if value == 0.0 else value


def likelihood_of(filt) -> float:
    """Likelihood of ``filt``'s last innovation, for IMM/MMAE mode weights.

    Filters such as KF/EKF/UKF/CKF expose a ``likelihood`` property. Others
    (notably `HInfinityFilter`) do not, which used to raise ``AttributeError``
    as soon as they were mixed into a bank. Reconstruct a Gaussian likelihood
    from ``f.y`` and the innovation/noise covariance (``S`` or ``V``) when the
    property is missing, and fall back to the smallest positive float when
    no covariance is available — the same floor the native properties use.
    """

    value = getattr(filt, "likelihood", None)
    if value is not None:
        return float(np.asarray(value).reshape(-1)[0])

    y = np.asarray(getattr(filt, "y", [])).reshape(-1)
    S = getattr(filt, "S", None)
    if S is None or not np.any(S):
        S = getattr(filt, "V", None)
    if y.size == 0 or S is None or not np.any(S):
        return _MIN_LIKELIHOOD

    try:
        log_value = log_likelihood_of(y, S)
    except np.linalg.LinAlgError, ValueError:
        return _MIN_LIKELIHOOD
    return max(likelihood_from_log(log_value), _MIN_LIKELIHOOD)


def pretty_str(label, arr):
    def is_col(a):
        """return true if a is a column vector"""
        try:
            return a.shape[0] > 1 and a.shape[1] == 1
        except AttributeError, IndexError:
            return False

    # display empty lists correctly
    with contextlib.suppress(TypeError):
        if len(arr) == 0:
            return f"{label} = {type(arr)()!s}"
    if isinstance(arr, list | tuple | deque):
        return "\n".join(
            [pretty_str(f"{label}[{i!s}]", x) for (i, x) in enumerate(arr)]
        )

    if label is None:
        label = ""

    if label:
        label += " = "

    if is_col(arr):
        return label + str(arr.T).replace("\n", "") + ".T"

    rows = str(arr).split("\n")
    if not rows:
        return ""

    s = label + rows[0]
    pad = " " * len(label)
    for line in rows[1:]:
        s = s + "\n" + pad + line

    return s
