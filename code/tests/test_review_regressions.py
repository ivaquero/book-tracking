"""Regression tests for the engineering-review fixes."""

from __future__ import annotations

import math
import sys

import numpy as np
import pytest

from filters import fusion
from filters.helpers import KFSaver
from filters.imm import IMMEstimator, MMAEFilterBank
from filters.kalman import KalmanFilter
from filters.kalman_ckf import CubatureKalmanFilter
from filters.kalman_ekf import ExtendedKalmanFilter
from filters.kalman_ukf import UnscentedKalmanFilter
from filters.particle import ParticleFilter, pf_update
from filters.sigma_points import MerweScaledSigmas
from models.ssmodel_linear import LinearModel


def _bank_member(q: float, r: float) -> KalmanFilter:
    kf = KalmanFilter(2, 1)
    kf.F = np.array([[1.0, 1.0], [0.0, 1.0]])
    kf.H = np.array([[1.0, 0.0]])
    kf.Q = np.eye(2) * q
    kf.R = np.array([[r]])
    return kf


def _static_ukf() -> UnscentedKalmanFilter:
    return UnscentedKalmanFilter(
        2,
        1,
        1.0,
        hx=lambda x: np.asarray(x)[:1],
        fx=lambda x, dt: np.asarray(x),
        points=MerweScaledSigmas(n=2, kappa=0),
    )


def test_ekf_predict_with_control_matrix_allows_missing_u():
    ekf = ExtendedKalmanFilter(4, 2, dim_u=2)
    ekf.x = np.array([[1.0], [0.0], [2.0], [0.0]])
    ekf.G = np.ones((4, 2))

    ekf.predict()

    assert ekf.x.shape == (4, 1)
    assert np.allclose(ekf.x, [[1.0], [0.0], [2.0], [0.0]])


def test_imm_missing_measurement_uses_predicted_mode_probabilities():
    bank = IMMEstimator(
        [_bank_member(0.01, 0.1), _bank_member(1.0, 10.0)],
        np.array([0.5, 0.5]),
        np.array([[0.9, 0.1], [0.1, 0.9]]),
    )
    for z in (1.0, 1.1):
        bank.predict()
        bank.update(np.array([z]))

    bank.predict()
    expected = bank.cbar.copy()
    bank.update(None)

    assert np.allclose(bank.mu, expected)
    assert np.isclose(bank.mu.sum(), 1.0)


def test_mmae_missing_measurement_keeps_model_probabilities():
    bank = MMAEFilterBank(
        [_bank_member(0.01, 0.1), _bank_member(1.0, 10.0)], p=[0.5, 0.5], dim_x=2
    )
    bank.predict()
    bank.update(1.0)
    before = bank.p.copy()

    bank.predict()
    bank.update(None)

    assert np.allclose(bank.p, before)


def test_linear_model_without_noise_input_rejects_silent_zero_q():
    model = LinearModel(F=[[1.0, 1.0], [0.0, 1.0]], H=[[1.0, 0.0]])

    with pytest.raises(NotImplementedError, match="process noise"):
        model.process_cov()
    with pytest.raises(ValueError, match="process-noise"):
        model.fx([0.0, 0.0], w=[1.0])
    with pytest.raises(ValueError, match="process-noise"):
        model.fx_many(np.zeros((3, 2)), w=np.ones((3, 1)))


def test_ukf_initialises_posterior_snapshots_and_drops_msqrt():
    ukf = _static_ukf()

    assert ukf.x_post.shape == (2,)
    assert ukf.P_post.shape == (2, 2)
    assert not hasattr(ukf, "msqrt")


def test_particle_heading_stays_in_half_open_symmetric_range():
    pf = ParticleFilter(200, 10.0, 10.0, rng=np.random.default_rng(0))

    for _ in range(5):
        pf.predict(u=(3.0, 1.0), std=(0.8, 0.5))
        assert pf.particles[:, 2].min() >= -np.pi
        assert pf.particles[:, 2].max() < np.pi


def test_particle_weight_and_pf_update_share_likelihood_floor():
    pf = ParticleFilter(4, 10.0, 10.0, rng=np.random.default_rng(1))
    pf.particles = np.array(
        [[0.0, 0.0, 0.0], [1000.0, 0.0, 0.0], [0.0, 1000.0, 0.0], [500.0, 500.0, 0.0]]
    )
    pf.weights.fill(0.25)
    function_weights = pf.weights.copy()

    pf_update(pf.particles.copy(), function_weights, [0.0], 1e-6, [(0.0, 0.0)])
    pf.weight((0.0, 0.0), 1e-6)

    assert np.all(np.isfinite(pf.weights))
    assert np.allclose(pf.weights, function_weights)


def test_kfsaver_mapping_and_attributes_stay_in_sync():
    kf = _bank_member(0.1, 0.5)
    saver = KFSaver(kf)
    for z in (1.0, 2.0):
        kf.predict()
        kf.update(z)
        saver.save()

    saver.to_array(flatten=True)

    assert saver.x.shape == np.asarray(saver["x"]).shape
    assert np.array_equal(saver.x, np.asarray(saver["x"]))

    kf.predict()
    kf.update(3.0)
    saver.save()
    saver.to_array(flatten=True)

    assert len(saver) == 3
    assert saver.x.shape == (3, 2)
    assert np.array_equal(saver.x, np.asarray(saver["x"]))


def test_kalman_hypothetical_log_likelihood_uses_shared_floor():
    kf = _bank_member(0.1, 0.5)
    kf.predict()

    assert kf.log_likelihood_of(1.0) == math.log(sys.float_info.min)

    kf.update(1.0)

    assert np.isfinite(kf.log_likelihood_of(1.0))


def test_missing_measurement_floors_likelihood_consistently():
    kf = _bank_member(0.1, 0.5)
    ekf = ExtendedKalmanFilter(2, 1)
    ekf.H = np.array([[1.0, 0.0]])
    ukf = _static_ukf()
    ckf = CubatureKalmanFilter(
        2, 1, 1.0, hx=lambda x: np.asarray(x)[:1], fx=lambda x, dt: np.asarray(x)
    )

    kf.predict()
    kf.update(np.array([1.0]))
    kf.update(None)
    ekf.predict()
    ekf.update(
        np.array([1.0]),
        HJac=lambda x, *a: np.array([[1.0, 0.0]]),
        Hx=lambda x, *a: np.asarray(x)[:1],
    )
    ekf.update(None)
    ukf.predict()
    ukf.update(np.array([1.0]))
    ukf.update(None)
    ckf.predict()
    ckf.update(np.array([1.0]))
    ckf.update(None)

    for filt in (kf, ekf, ukf, ckf):
        assert filt.likelihood == sys.float_info.min
        assert filt.mahalanobis == 0.0


def test_ckf_log_likelihood_is_finite_for_singular_innovation_covariance():
    ckf = CubatureKalmanFilter(
        2, 2, 1.0, hx=lambda x: np.asarray(x), fx=lambda x, dt: np.asarray(x)
    )
    ckf.y = np.array([[1.0], [2.0]])
    ckf.S = np.array([[1.0, 1.0], [1.0, 1.0]])

    assert np.isfinite(ckf.log_likelihood)


def test_fusion_kf2d_is_configurable_and_quiet(capsys):
    saver = fusion.fusion_kf2d(1.5, 3.0, rng=np.random.default_rng(4), steps=12)

    assert len(saver) == 12
    assert np.isfinite(saver.y).all()
    assert capsys.readouterr().out == ""


def test_symbols_package_no_longer_exposes_datagen():
    import importlib.util

    import symbols

    assert not hasattr(symbols, "datagen")
    assert importlib.util.find_spec("symbols.datagen") is None
