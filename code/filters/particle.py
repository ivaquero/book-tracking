"""Particle-filter primitives.

Randomness flows through an injected ``numpy.random.Generator`` so tests and
notebooks own the stream; the legacy ``seed=`` knobs are gone. When ``rng`` is
omitted we build a fresh unseeded generator, which matches the pattern used by
``filters._typing.resolve_rng``.
"""

from __future__ import annotations

import numpy as np
from scipy import stats

from ._typing import resolve_rng
from .resamplers import multinomial_resample

# Shared by ``weight`` and ``pf_update`` so both entry points behave the same.
_LIKELIHOOD_FLOOR = 1e-300


def _wrap_heading(heading):
    """Wrap headings into ``[-pi, pi)`` like ``simulators._angles.wrap_angle``."""

    return (heading + np.pi) % (2.0 * np.pi) - np.pi


def _weight_by_likelihood(weights, likelihood):
    """Multiply ``weights`` by a likelihood, add the floor and normalise."""

    weights *= likelihood
    weights += _LIKELIHOOD_FLOOR
    weights /= weights.sum()


class ParticleFilter:
    """Object-centric particle filter with uniform initial weights."""

    def __init__(
        self, N: int, x_dim: float, y_dim: float, rng: np.random.Generator | None = None
    ):
        self.rng = resolve_rng(rng)
        self.particles = np.empty((N, 3))  # x, y, heading
        self.N = N
        self.x_dim = x_dim
        self.y_dim = y_dim

        # distribute particles randomly with uniform weight
        self.weights = np.empty(N)
        self.weights.fill(1.0 / N)

        self.particles[:, 0] = self.rng.uniform(0, x_dim, size=N)
        self.particles[:, 1] = self.rng.uniform(0, y_dim, size=N)
        self.particles[:, 2] = self.rng.uniform(-np.pi, np.pi, size=N)

    def predict(self, u, std, dt: float = 1):
        """Move according to control input ``u`` with per-step noise ``std``."""
        pf_predict(self.particles, u, std, dt, rng=self.rng)

    def weight(self, z, var):
        dist = np.sqrt(
            (self.particles[:, 0] - z[0]) ** 2 + (self.particles[:, 1] - z[1]) ** 2
        )

        # simplification assumes variance is invariant to world projection
        n = stats.norm(0, np.sqrt(var))
        prob = n.pdf(dist)

        # particles far from a measurement will give us 0.0 for a probability due to floating point limits. Once we hit zero we can never recover, so add some small nonzero value to all points.
        _weight_by_likelihood(self.weights, prob)

    def neff(self) -> float:
        return neff(self.weights)

    def resample(self):
        """Resample particles with multinomial sampling and reset weights.

        Delegates to :func:`filters.resamplers.multinomial_resample`, which
        clamps the cumulative distribution at 1.0 and draws each ancestor
        independently. Call the resamplers module directly for systematic,
        stratified or residual schemes.
        """

        indexes = multinomial_resample(self.weights, rng=self.rng)

        self.particles = self.particles[indexes].copy()
        self.weights.fill(1.0 / self.N)

    def estimate(self):
        """Return mean and variance of the weighted particle positions."""
        return pf_estimate(self.particles, self.weights)


def neff(weights):
    return 1.0 / np.sum(np.square(weights))


def pf_estimate(particles, weights):
    """Return mean and variance of the weighted particles."""
    pos = particles[:, 0:2]
    mean = np.average(pos, weights=weights, axis=0)
    var = np.average((pos - mean) ** 2, weights=weights, axis=0)
    return mean, var


def pf_update(particles, weights, z, R, landmarks):
    """Reweight particles by landmark range measurements.

    ``R`` is a measurement *variance*, as everywhere else in the package;
    ``scipy.stats.norm`` takes a standard deviation as its second argument.
    """

    sigma = max(float(np.sqrt(R)), 1e-12)
    for i, landmark in enumerate(landmarks):
        distance = np.linalg.norm(particles[:, 0:2] - landmark, axis=1)
        _weight_by_likelihood(weights, stats.norm(distance, sigma).pdf(z[i]))


def pf_predict(
    particles, u, std, dt: float = 1.0, rng: np.random.Generator | None = None
):
    """Move particles according to control ``u`` with per-step noise ``std``.

    Heading is updated first, then each particle advances along its (noisy)
    commanded direction. Pass an explicit ``rng`` to keep figure output
    reproducible across calls.
    """
    generator = resolve_rng(rng)
    N = len(particles)

    # update heading
    particles[:, 2] = _wrap_heading(
        particles[:, 2] + u[0] + (generator.standard_normal(N) * std[0])
    )

    # move in the (noisy) commanded direction
    dist = (u[1] * dt) + (generator.standard_normal(N) * std[1])
    particles[:, 0] += np.cos(particles[:, 2]) * dist
    particles[:, 1] += np.sin(particles[:, 2]) * dist
