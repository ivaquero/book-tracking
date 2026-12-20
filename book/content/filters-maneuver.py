import marimo

__generated_with = "0.26.1"
app = marimo.App()


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Dealing with Maneuvering Objects
    """)


@app.cell
def _():
    from copy import deepcopy

    import matplotlib.pyplot as plt
    import numpy as np
    from scipy import linalg

    return deepcopy, linalg, np, plt


@app.cell
def _():
    from filters import imm, kalman
    from models import const_acc, const_vel, noise
    from plots import plot_common, plot_kf
    from plots.figures import save_figure
    from simulators import maneuver

    return (
        const_acc,
        const_vel,
        imm,
        kalman,
        maneuver,
        noise,
        plot_common,
        plot_kf,
        save_figure,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Adaptive Filters
    """)


@app.cell
def _(maneuver, np, plot_common, plt):
    _rng = np.random.default_rng(4)
    sensor_std = 2.0
    _tr = maneuver.simulate_maneuver(steady_count=50, meas_std=sensor_std, rng=_rng)
    _track, _zs = (_tr.x, _tr.z)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_zs(_ax, *zip(*_zs), alpha=0.5)
    _ax.plot(*zip(*_track), color='b', label='track')
    _ax.axis('equal')
    _ax.legend()
    _ax.set(title='Track vs Measurements', xlabel='X', ylabel='Y')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Kalman CV
    """)


@app.cell
def _(np):
    def init_filter(kf):
        kf.x.fill(0.0)
        kf.P = np.eye(kf.dim_x) * 0.1

    return (init_filter,)


@app.cell
def _(
    const_vel,
    init_filter,
    maneuver,
    np,
    plot_common,
    plot_kf,
    plt,
    save_figure,
):
    _rng = np.random.default_rng(7)
    sensor_std_1 = 2.0
    _dt = 0.1
    kf_cv = const_vel.constant_velocity_filter_2d(P=3, R=sensor_std_1, Q=0.02, dt=_dt)
    init_filter(kf_cv)
    _tr = maneuver.simulate_maneuver(steady_count=50, meas_std=sensor_std_1, rng=_rng)
    _track, _zs = (_tr.x, _tr.z)
    z_xs = _zs[:, 0]
    kxs, _, _, _ = kf_cv.batch_filter(z_xs)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_track(_ax, _track[:, 0], dt=_dt)
    plot_kf.plot_kf(_ax, kxs[:, 0], dt=_dt, label='KF')
    _ax.set(title='Track vs KF', xlabel='time', ylabel='X')
    _ax.legend()
    save_figure('adkf-cv.png')
    return kf_cv, sensor_std_1


@app.cell
def _(
    init_filter,
    kf_cv,
    maneuver,
    noise,
    np,
    plot_common,
    plot_kf,
    plt,
    save_figure,
    sensor_std_1,
):
    _rng = np.random.default_rng(8)
    _dt = 0.1
    init_filter(kf_cv)
    kf_cv.Q = noise.white_noise_discrete(dim=2, dt=_dt, var=50.0, block_size=kf_cv.dim_x // 2)
    _tr = maneuver.simulate_maneuver(steady_count=50, meas_std=sensor_std_1, rng=_rng)
    track2, _zs2 = (_tr.x, _tr.z)
    xs2 = track2[:, 0]
    z_xs2 = _zs2[:, 0]
    kxs_q50, _, _, _ = kf_cv.batch_filter(z_xs2)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_track(_ax, xs2, dt=_dt)
    plot_kf.plot_kf(_ax, kxs_q50[:, 0], dt=_dt, label='KF')
    _ax.set(title='Large Q (var=50.0)', xlabel='time', ylabel='X')
    _ax.legend()
    save_figure('adkf-cv-q.png')
    return xs2, z_xs2


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Kalman CA
    """)


@app.cell
def _(np):
    def init_const_accel(f):
        f.x = np.array([0.0, 0.0, 0.0])
        f.P = np.eye(3) * 3

    return (init_const_accel,)


@app.cell
def _(
    const_acc,
    init_const_accel,
    plot_common,
    plot_kf,
    plt,
    save_figure,
    xs2,
    z_xs2,
):
    _dt = 0.1
    _kf_ca = const_acc.KFCA3d(P=3, R=2, Q=0.02, dt=_dt)
    init_const_accel(_kf_ca)
    kxs_ca, _, _, _ = _kf_ca.batch_filter(z_xs2)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_track(_ax, xs2, dt=_dt)
    plot_kf.plot_kf(_ax, kxs_ca[:, 0], dt=_dt, label='KF')
    _ax.set(title='Constant Acceleration Kalman Filter', xlabel='time', ylabel='X')
    _ax.legend()
    save_figure('adkf-ca.png')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Detecting Maneuvering
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Residual
    """)


@app.cell
def _(const_vel, init_filter, maneuver, noise, np, plot_kf, plt, save_figure):
    _rng = np.random.default_rng(14)
    _dt = 0.1
    sensor_std_2 = 0.2
    kf_cv_1 = const_vel.constant_velocity_filter_2d(P=3, R=sensor_std_2, Q=0.02, dt=_dt)
    init_filter(kf_cv_1)
    _tr = maneuver.simulate_maneuver(steady_count=150, meas_std=sensor_std_2, rng=_rng)
    _pos2, _zs2 = (_tr.x, _tr.z)
    xs2_1, z_xs2_1 = (_pos2[:, 0], _zs2[:, 0])
    kf_cv_1.Q = noise.white_noise_discrete(dim=2, dt=_dt, var=0.02)
    xs, res = ([], [])
    for _z in z_xs2_1:
        kf_cv_1.predict()
        kf_cv_1.update([_z])
        xs.append(kf_cv_1.x[0])
        res.append(kf_cv_1.y[0])
    xs = np.asarray(xs)
    _, _axes = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    plot_kf.plot_kf_with_resids(_axes, _dt, xs, z_xs2_1, res)
    save_figure('adaptive-residual.png')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Process Noise
    """)


@app.cell
def _(const_vel, linalg, maneuver, np, plt, save_figure):
    _rng = np.random.default_rng(16)
    _dt = 0.1
    sensor_std_3 = 0.2
    kf_cv_2 = const_vel.constant_velocity_filter_2d(P=3, R=sensor_std_3, Q=sensor_std_3 ** 2, dt=_dt)
    _tr = maneuver.simulate_maneuver(steady_count=150, meas_std=sensor_std_3, rng=_rng)
    _zs2 = _tr.z
    _epss = []
    for _z in _zs2[:, 0]:
        kf_cv_2.predict()
        kf_cv_2.update([_z])
        _y, _S = (kf_cv_2.y, kf_cv_2.S)
        _eps = np.dot(_y.T, linalg.inv(_S)).dot(_y).flatten()
        _epss.append(_eps)
    _, _ax = plt.subplots(figsize=(8, 4))
    t = np.arange(0, len(_epss) * _dt, _dt)
    _ax.plot(t, _epss)
    _ax.set(title='residual vs time', xlabel='time', ylabel='ϵ')
    save_figure('adkf-residual.png')


@app.cell
def _(const_vel, linalg, maneuver, np, plot_common, plot_kf, plt, save_figure):
    _rng = np.random.default_rng(17)
    _dt = 0.1
    sensor_std_4 = 0.2
    kf_cv_3 = const_vel.constant_velocity_filter_2d(P=3, R=sensor_std_4, Q=sensor_std_4 ** 2, dt=_dt)
    _tr = maneuver.simulate_maneuver(steady_count=180, meas_std=sensor_std_4, rng=_rng)
    _zs2 = _tr.z
    Q_scale_factor = 1000.0
    eps_max = 4.0
    xs_1, _epss = ([], [])
    count = 0
    for _z in _zs2[:, 0]:
        kf_cv_3.predict()
        kf_cv_3.update([_z])
        _y, _S = (kf_cv_3.y, kf_cv_3.S)
        _eps = np.dot(_y.T, linalg.inv(_S)).dot(_y)
        _epss.append(_eps)
        xs_1.append(kf_cv_3.x[0])
        if _eps > eps_max:
            kf_cv_3.Q = kf_cv_3.Q * Q_scale_factor
            count = count + 1
        elif count > 0:
            kf_cv_3.Q = kf_cv_3.Q / Q_scale_factor
            count = count - 1
    _, _ax = plt.subplots(figsize=(8, 4))
    t_1 = np.arange(0, len(_epss) * _dt, _dt)
    plot_common.plot_zs(_ax, _zs2[:, 0], dt=_dt, label='z', alpha=0.5)
    plot_kf.plot_kf(_ax, t_1, xs_1, dt=_dt, label='filter')
    _ax.set(title='ϵ = 4', xlabel='time', ylabel='ϵ')
    _ax.legend()
    save_figure('adkf-e.png')
    return Q_scale_factor, sensor_std_4


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Zarchan Method
    """)


@app.cell
def _(const_vel, init_filter, maneuver, noise, np, sensor_std_4):
    _rng = np.random.default_rng(19)

    def adkf_zarchan(Q_scale_factor, std_scale, dt=0.1):
        kf_cv = const_vel.constant_velocity_filter_2d(P=3, R=0.2, Q=sensor_std_4 ** 2, dt=dt)
        tr = maneuver.simulate_maneuver(steady_count=180 - 30, meas_std=0.2, rng=_rng)
        pos2, zs2 = (tr.x, tr.z)
        _, z_xs2 = (pos2[:, 0], zs2[:, 0])
        init_filter(kf_cv)
        kf_cv.R = np.eye(1) * 0.2
        phi = 0.02
        kf_cv.Q = noise.white_noise_discrete(dim=2, dt=dt, var=phi)
        xs, ys = ([], [])
        count = 0
        for z in z_xs2:
            kf_cv.predict()
            kf_cv.update([z])
            y = kf_cv.y
            S = kf_cv.S
            std = np.sqrt(S)
            xs.append(kf_cv.x)
            ys.append(y)
            if abs(y[0]) > std_scale * std:
                phi = phi + Q_scale_factor
                count = count + 1
            elif count > 0:
                phi = phi - Q_scale_factor
                count = count - 1
            kf_cv.Q = noise.white_noise_discrete(2, dt, phi)
        return (np.asarray(xs), z_xs2)

    return (adkf_zarchan,)


@app.cell
def _(Q_scale_factor, adkf_zarchan, plot_kf, plt, save_figure):
    std_scales = [0.1, 1, 2, 3]
    _dt = 0.1
    _, _axes = plt.subplots(len(std_scales), 2, figsize=(8, 8), constrained_layout=True)
    _axes = _axes.flatten()
    for _ind, _std_scale in enumerate(std_scales):
        xs_2, z_xs2_2 = adkf_zarchan(1000, _std_scale)
        plot_kf.plot_adaptive_2d(_axes[_ind * 2:_ind * 2 + 2], xs_2, z_xs2_2, dt=_dt, Q_scale_factor=Q_scale_factor, std_scale=_std_scale, std_title=True)
    save_figure('adkf-zarchan-std.png')


@app.cell
def _(adkf_zarchan, plot_kf, plt, save_figure):
    Q_scale_factors = [1, 10, 100, 1000]
    _std_scale = 2
    _dt = 0.1
    _, _axes = plt.subplots(len(Q_scale_factors), 2, figsize=(8, 8), constrained_layout=True)
    _axes = _axes.flatten()
    for _ind, Q_scale_factor_1 in enumerate(Q_scale_factors):
        xs_3, z_xs2_3 = adkf_zarchan(Q_scale_factor_1, _std_scale)
        plot_kf.plot_adaptive_2d(_axes[_ind * 2:_ind * 2 + 2], xs_3, z_xs2_3, dt=_dt, Q_scale_factor=Q_scale_factor_1, std_scale=_std_scale, Q_title=True)
    save_figure('adkf-zarchan-q.png')
    return (z_xs2_3,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Multiple Model
    """)


@app.cell
def _(const_acc, const_vel, maneuver, np, plot_kf, plt, save_figure):
    _rng = np.random.default_rng(23)

    def run_filter_bank(axes, threshold, show_zs=True):
        dt = 0.1
        kf_cv = const_vel.constant_velocity_filter_2d(P=3, R=0.8, Q=0.02, dt=dt)
        kf_ca = const_acc.KFCA3d(P=3, R=0.8, Q=0.02, dt=dt)
        tr = maneuver.simulate_maneuver(steady_count=120, meas_std=0.8, rng=_rng)
        pos, zs = (tr.x, tr.z)
        z_xs = zs[:, 0]
        xs, res = ([], [])
        for z in z_xs:
            kf_cv.predict()
            kf_ca.predict()
            kf_cv.update([z])
            kf_ca.update([z])
            std = np.sqrt(kf_cv.R[0, 0])
            if abs(kf_cv.y[0]) < 2 * std:
                xs.append(kf_cv.x[0])
            else:
                xs.append(kf_ca.x[0])
            res.append(kf_cv.y[0])
        xs = np.asarray(xs)
        if show_zs:
            plot_kf.plot_kf_with_resids(axes, dt, xs, z_xs, res)
        else:
            plot_kf.plot_kf_with_resids(axes, dt, xs, None, res)
    _, _axes = plt.subplots(1, 2, figsize=(8, 3), constrained_layout=True)
    run_filter_bank(_axes, threshold=1.4)
    save_figure('adkf-mm.png')
    return (run_filter_bank,)


@app.cell
def _(plt, run_filter_bank):
    _, _axes = plt.subplots(1, 2, figsize=(8, 3), constrained_layout=True)
    run_filter_bank(_axes, threshold=1.4, show_zs=False)


@app.cell
def _(const_acc, const_vel, maneuver, np, plt):
    _rng = np.random.default_rng(25)

    def run_filter_bank_1(axes):
        dt = 0.1
        kf_cv = const_vel.constant_velocity_filter_2d(P=3, R=0.2, Q=0.02, dt=dt)
        kf_ca = const_acc.KFCA3d(P=3, R=0.2, Q=0.02, dt=dt)
        tr = maneuver.simulate_maneuver(steady_count=120, meas_std=0.2, rng=_rng)
        zs = tr.z
        z_xs = zs[:, 0]
        xs, probs = ([], [])
        pv, pa = (0.8, 0.2)
        for z in z_xs:
            kf_cv.predict()
            kf_ca.predict()
            kf_cv.update([z])
            kf_ca.update([z])
            cv_likelihood = kf_cv.likelihood * pv
            ca_likelihood = kf_ca.likelihood * pa
            pv = cv_likelihood / (cv_likelihood + ca_likelihood)
            pa = ca_likelihood / (cv_likelihood + ca_likelihood)
            x = pv * kf_cv.x[0] + pa * kf_ca.x[0]
            xs.append(x)
            probs.append(pv / pa)
        xs = np.asarray(xs)
        t = np.arange(0, len(xs) * dt, dt)
        axes[0].plot(t, xs)
        axes[1].plot(t, xs)
        axes[1].plot(t, z_xs)
        return (xs, probs)
    _, _axes = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    xs_4, probs = run_filter_bank_1(_axes)
    return probs, xs_4


@app.cell
def _(np, plt, probs, xs_4):
    _, _ax = plt.subplots(figsize=(8, 4))
    _dt = 0.1
    t_2 = np.arange(0, len(xs_4) * _dt, _dt)
    _ax.plot(t_2[:len(probs)], probs)
    _ax.set(title='probability ratio p(cv)/p(ca)', label='time')
    return (t_2,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### IMM
    """)


@app.cell
def _(plot_kf, save_figure):
    plot_kf.show_markov_chain(figsize=(3, 3))

    save_figure("adaptive-mc.png")


@app.cell
def _(const_acc, deepcopy, imm, kalman, linalg, maneuver, np, plt):
    _rng = np.random.default_rng(29)
    N = 600
    _dt = 1.0
    imm_track = maneuver.simulate_turning(num=N).x
    _zs = np.zeros((N, 2))
    r = 1
    for i in range(N):
        _zs[i, 0] = imm_track[i, 0] + _rng.standard_normal() * r
        _zs[i, 1] = imm_track[i, 2] + _rng.standard_normal() * r
    _kf_ca = kalman.KalmanFilter(6, 2)
    F = const_acc.FCA(3, _dt)
    _kf_ca.F = linalg.block_diag(F, F)
    _kf_ca.x = np.array([[2000.0, 0, 0, 10000, -15, 0]]).T
    _kf_ca.P = _kf_ca.P * 1e-12
    _kf_ca.R = _kf_ca.R * r ** 2
    q = np.array([[0.05, 0.125, 1 / 6], [0.125, 1 / 3, 0.5], [1 / 6, 0.5, 1]]) * 0.001
    _kf_ca.Q = linalg.block_diag(q, q)
    _kf_ca.H = np.array([[1, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0]])
    kf_cano = deepcopy(_kf_ca)
    kf_cano.Q = kf_cano.Q * 0
    filters = [_kf_ca, kf_cano]
    M = np.array([[0.97, 0.03], [0.03, 0.97]])
    mu = np.array([0.5, 0.5])
    bank = imm.IMMEstimator(filters, mu, M)
    xs_5, probs_1 = ([], [])
    for _z in _zs:
        _z = np.array([_z]).T
        bank.predict()
        bank.update(_z)
        xs_5.append(bank.x.copy())
        probs_1.append(bank.mu.copy())
    xs_5 = np.array(xs_5)
    probs_1 = np.array(probs_1)
    _, _axes = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    _axes[0].plot(xs_5[:, 0], xs_5[:, 3], 'k')
    _axes[0].scatter(_zs[:, 0], _zs[:, 1], marker='+')
    _axes[1].plot(probs_1[:, 0])
    _axes[1].plot(probs_1[:, 1])
    _axes[1].set(ylim=(-1.5, 1.5), title='probability ratio p(cv)/p(ca)')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Fading Memory Filter
    """)


@app.cell
def _(
    const_vel,
    maneuver,
    noise,
    np,
    plot_common,
    plt,
    save_figure,
):
    _rng = np.random.default_rng(31)
    _tr_maneuver = maneuver.simulate_maneuver(steady_count=70, meas_std=1.2, rng=_rng)
    _z_xs2_local = _tr_maneuver.z[:, 0]

    def run_kalman_filter(ax, alpha, sensor_std, var, dt, title):
        kf_cv = const_vel.constant_velocity_filter_2d(P=3, R=sensor_std, Q=var, dt=dt)
        kf_cv.x.fill(0.0)
        kf_cv.Q = noise.white_noise_discrete(dim=2, dt=dt, var=var)
        kf_cv.alpha = alpha
        xs, res = ([], [])
        for z in _z_xs2_local:
            kf_cv.predict()
            kf_cv.update([z])
            xs.append(kf_cv.x[0])
            res.append(kf_cv.y[0])
        xs = np.asarray(xs)
        plot_common.plot_zs(ax, _z_xs2_local, dt=dt, label='z')
        # Use the same sample count as the locally simulated measurements.
        ax.plot(np.arange(len(xs)) * dt, xs, label='filter')
        ax.legend()
        ax.set(title=title)
    _tr = maneuver.simulate_maneuver(steady_count=70, meas_std=1.2, rng=_rng)
    _pos2, _zs2 = (_tr.x, _tr.z)
    xs2_2 = _pos2[:, 0]
    z_xs2_4 = _zs2[:, 0]
    _, _axes = plt.subplots(2, 2, figsize=(10, 6), constrained_layout=True)
    vars_ = [0.02, 20.0, 0.02, 0.02]
    alphas = [1.0, 1.0, 1.02, 1.05]
    titles = ['Standard Kalman Filter', '$Q = 20$', 'Fading Memory (α = 1.02)', 'Fading Memory (α = 1.05)']
    _dt = 0.1
    sensor_std_5 = 1.2
    for _ax, var, alpha, title in zip(_axes.flatten(), vars_, alphas, titles):
        run_kalman_filter(_ax, alpha, sensor_std_5, var, _dt, title)
    save_figure('adkf-alpha.png')


if __name__ == "__main__":
    app.run()
