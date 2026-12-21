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
    rng_1 = np.random.default_rng(4)
    sensor_std = 2.0
    tr_1 = maneuver.simulate_maneuver(steady_count=50, meas_std=sensor_std, rng=rng_1)
    track_1, zs_1 = (tr_1.x, tr_1.z)
    _, ax_1 = plt.subplots(figsize=(8, 4))
    plot_common.plot_zs(ax_1, *zip(*zs_1, strict=False), alpha=0.5)
    ax_1.plot(*zip(*track_1, strict=False), color="b", label="track")
    ax_1.axis("equal")
    ax_1.legend()
    ax_1.set(title="Track vs Measurements", xlabel="X", ylabel="Y")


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
def _(const_vel, init_filter, maneuver, np, plot_common, plot_kf, plt, save_figure):
    rng_2 = np.random.default_rng(7)
    sensor_std_1 = 2.0
    dt_1 = 0.1
    kf_cv = const_vel.constant_velocity_filter_2d(P=3, R=sensor_std_1, Q=0.02, dt=dt_1)
    init_filter(kf_cv)
    tr_2 = maneuver.simulate_maneuver(steady_count=50, meas_std=sensor_std_1, rng=rng_2)
    track_2, zs_2 = (tr_2.x, tr_2.z)
    z_xs = zs_2[:, 0]
    kxs, _, _, _ = kf_cv.batch_filter(z_xs)
    _, ax_2 = plt.subplots(figsize=(8, 4))
    plot_common.plot_track(ax_2, track_2[:, 0], dt=dt_1)
    plot_kf.plot_kf(ax_2, kxs[:, 0], dt=dt_1, label="KF")
    ax_2.set(title="Track vs KF", xlabel="time", ylabel="X")
    ax_2.legend()
    save_figure("adkf-cv.png")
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
    rng_3 = np.random.default_rng(8)
    dt_2 = 0.1
    init_filter(kf_cv)
    kf_cv.Q = noise.white_noise_discrete(
        dim=2, dt=dt_2, var=50.0, block_size=kf_cv.dim_x // 2
    )
    tr_3 = maneuver.simulate_maneuver(steady_count=50, meas_std=sensor_std_1, rng=rng_3)
    track2, zs2_1 = (tr_3.x, tr_3.z)
    xs2 = track2[:, 0]
    z_xs2 = zs2_1[:, 0]
    kxs_q50, _, _, _ = kf_cv.batch_filter(z_xs2)
    _, ax_3 = plt.subplots(figsize=(8, 4))
    plot_common.plot_track(ax_3, xs2, dt=dt_2)
    plot_kf.plot_kf(ax_3, kxs_q50[:, 0], dt=dt_2, label="KF")
    ax_3.set(title="Large Q (var=50.0)", xlabel="time", ylabel="X")
    ax_3.legend()
    save_figure("adkf-cv-q.png")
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
def _(const_acc, init_const_accel, plot_common, plot_kf, plt, save_figure, xs2, z_xs2):
    dt_3 = 0.1
    kf_ca_1 = const_acc.KFCA3d(P=3, R=2, Q=0.02, dt=dt_3)
    init_const_accel(kf_ca_1)
    kxs_ca, _, _, _ = kf_ca_1.batch_filter(z_xs2)
    _, ax_4 = plt.subplots(figsize=(8, 4))
    plot_common.plot_track(ax_4, xs2, dt=dt_3)
    plot_kf.plot_kf(ax_4, kxs_ca[:, 0], dt=dt_3, label="KF")
    ax_4.set(title="Constant Acceleration Kalman Filter", xlabel="time", ylabel="X")
    ax_4.legend()
    save_figure("adkf-ca.png")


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
    rng_4 = np.random.default_rng(14)
    dt_4 = 0.1
    sensor_std_2 = 0.2
    kf_cv_1 = const_vel.constant_velocity_filter_2d(
        P=3, R=sensor_std_2, Q=0.02, dt=dt_4
    )
    init_filter(kf_cv_1)
    tr_4 = maneuver.simulate_maneuver(
        steady_count=150, meas_std=sensor_std_2, rng=rng_4
    )
    z_xs2_1 = tr_4.z[:, 0]
    kf_cv_1.Q = noise.white_noise_discrete(dim=2, dt=dt_4, var=0.02)
    xs, res = ([], [])
    for z_1 in z_xs2_1:
        kf_cv_1.predict()
        kf_cv_1.update([z_1])
        xs.append(kf_cv_1.x[0])
        res.append(kf_cv_1.y[0])
    xs = np.asarray(xs)
    _, axes_1 = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    plot_kf.plot_kf_with_resids(axes_1, dt_4, xs, z_xs2_1, res)
    save_figure("adaptive-residual.png")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Process Noise
    """)


@app.cell
def _(const_vel, linalg, maneuver, np, plt, save_figure):
    rng_5 = np.random.default_rng(16)
    dt_5 = 0.1
    sensor_std_3 = 0.2
    kf_cv_2 = const_vel.constant_velocity_filter_2d(
        P=3, R=sensor_std_3, Q=sensor_std_3**2, dt=dt_5
    )
    tr_5 = maneuver.simulate_maneuver(
        steady_count=150, meas_std=sensor_std_3, rng=rng_5
    )
    zs2_2 = tr_5.z
    epss_1 = []
    for z_2 in zs2_2[:, 0]:
        kf_cv_2.predict()
        kf_cv_2.update([z_2])
        y_1, S_1 = (kf_cv_2.y, kf_cv_2.S)
        eps_1 = np.dot(y_1.T, linalg.inv(S_1)).dot(y_1).flatten()
        epss_1.append(eps_1)
    _, ax_5 = plt.subplots(figsize=(8, 4))
    t = np.arange(0, len(epss_1) * dt_5, dt_5)
    ax_5.plot(t, epss_1)
    ax_5.set(title="residual vs time", xlabel="time", ylabel="ϵ")
    save_figure("adkf-residual.png")


@app.cell
def _(const_vel, linalg, maneuver, np, plot_common, plot_kf, plt, save_figure):
    rng_6 = np.random.default_rng(17)
    dt_6 = 0.1
    sensor_std_4 = 0.2
    kf_cv_3 = const_vel.constant_velocity_filter_2d(
        P=3, R=sensor_std_4, Q=sensor_std_4**2, dt=dt_6
    )
    tr_6 = maneuver.simulate_maneuver(
        steady_count=180, meas_std=sensor_std_4, rng=rng_6
    )
    zs2_3 = tr_6.z
    Q_scale_factor = 1000.0
    eps_max = 4.0
    xs_1, epss_2 = ([], [])
    count = 0
    for z_3 in zs2_3[:, 0]:
        kf_cv_3.predict()
        kf_cv_3.update([z_3])
        y_2, S_2 = (kf_cv_3.y, kf_cv_3.S)
        eps_2 = np.dot(y_2.T, linalg.inv(S_2)).dot(y_2)
        epss_2.append(eps_2)
        xs_1.append(kf_cv_3.x[0])
        if eps_2 > eps_max:
            kf_cv_3.Q = kf_cv_3.Q * Q_scale_factor
            count = count + 1
        elif count > 0:
            kf_cv_3.Q = kf_cv_3.Q / Q_scale_factor
            count = count - 1
    _, ax_6 = plt.subplots(figsize=(8, 4))
    t_1 = np.arange(0, len(epss_2) * dt_6, dt_6)
    plot_common.plot_zs(ax_6, zs2_3[:, 0], dt=dt_6, label="z", alpha=0.5)
    plot_kf.plot_kf(ax_6, t_1, xs_1, dt=dt_6, label="filter")
    ax_6.set(title="ϵ = 4", xlabel="time", ylabel="ϵ")
    ax_6.legend()
    save_figure("adkf-e.png")
    return Q_scale_factor, sensor_std_4


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Zarchan Method
    """)


@app.cell
def _(const_vel, init_filter, maneuver, noise, np, sensor_std_4):
    rng_7 = np.random.default_rng(19)

    def adkf_zarchan(Q_scale_factor, std_scale, dt=0.1):
        kf_cv = const_vel.constant_velocity_filter_2d(
            P=3, R=0.2, Q=sensor_std_4**2, dt=dt
        )
        tr = maneuver.simulate_maneuver(steady_count=180 - 30, meas_std=0.2, rng=rng_7)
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
    dt_7 = 0.1
    _, axes_2 = plt.subplots(
        len(std_scales), 2, figsize=(8, 8), constrained_layout=True
    )
    axes_2 = axes_2.flatten()
    for ind_1, std_scale_1 in enumerate(std_scales):
        xs_2, z_xs2_2 = adkf_zarchan(1000, std_scale_1)
        plot_kf.plot_adaptive_2d(
            axes_2[ind_1 * 2 : ind_1 * 2 + 2],
            xs_2,
            z_xs2_2,
            dt=dt_7,
            Q_scale_factor=Q_scale_factor,
            std_scale=std_scale_1,
            std_title=True,
        )
    save_figure("adkf-zarchan-std.png")


@app.cell
def _(adkf_zarchan, plot_kf, plt, save_figure):
    Q_scale_factors = [1, 10, 100, 1000]
    std_scale_2 = 2
    dt_8 = 0.1
    _, axes_3 = plt.subplots(
        len(Q_scale_factors), 2, figsize=(8, 8), constrained_layout=True
    )
    axes_3 = axes_3.flatten()
    for ind_2, Q_scale_factor_1 in enumerate(Q_scale_factors):
        xs_3, z_xs2_3 = adkf_zarchan(Q_scale_factor_1, std_scale_2)
        plot_kf.plot_adaptive_2d(
            axes_3[ind_2 * 2 : ind_2 * 2 + 2],
            xs_3,
            z_xs2_3,
            dt=dt_8,
            Q_scale_factor=Q_scale_factor_1,
            std_scale=std_scale_2,
            Q_title=True,
        )
    save_figure("adkf-zarchan-q.png")
    return (z_xs2_3,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Multiple Model
    """)


@app.cell
def _(const_acc, const_vel, maneuver, np, plot_kf, plt, save_figure):
    rng_8 = np.random.default_rng(23)

    def run_filter_bank(axes, threshold, show_zs=True):
        dt = 0.1
        kf_cv = const_vel.constant_velocity_filter_2d(P=3, R=0.8, Q=0.02, dt=dt)
        kf_ca = const_acc.KFCA3d(P=3, R=0.8, Q=0.02, dt=dt)
        tr = maneuver.simulate_maneuver(steady_count=120, meas_std=0.8, rng=rng_8)
        zs = tr.z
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

    _, axes_4 = plt.subplots(1, 2, figsize=(8, 3), constrained_layout=True)
    run_filter_bank(axes_4, threshold=1.4)
    save_figure("adkf-mm.png")
    return (run_filter_bank,)


@app.cell
def _(plt, run_filter_bank):
    _, axes_5 = plt.subplots(1, 2, figsize=(8, 3), constrained_layout=True)
    run_filter_bank(axes_5, threshold=1.4, show_zs=False)


@app.cell
def _(const_acc, const_vel, maneuver, np, plt):
    rng_9 = np.random.default_rng(25)

    def run_filter_bank_1(axes):
        dt = 0.1
        kf_cv = const_vel.constant_velocity_filter_2d(P=3, R=0.2, Q=0.02, dt=dt)
        kf_ca = const_acc.KFCA3d(P=3, R=0.2, Q=0.02, dt=dt)
        tr = maneuver.simulate_maneuver(steady_count=120, meas_std=0.2, rng=rng_9)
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

    _, axes_6 = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    xs_4, probs = run_filter_bank_1(axes_6)
    return probs, xs_4


@app.cell
def _(np, plt, probs, xs_4):
    _, ax_7 = plt.subplots(figsize=(8, 4))
    dt_9 = 0.1
    t_2 = np.arange(0, len(xs_4) * dt_9, dt_9)
    ax_7.plot(t_2[: len(probs)], probs)
    ax_7.set(title="probability ratio p(cv)/p(ca)", label="time")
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
    rng_10 = np.random.default_rng(29)
    N = 600
    dt_10 = 1.0
    imm_track = maneuver.simulate_turning(num=N).x
    zs_3 = np.zeros((N, 2))
    r = 1
    for i in range(N):
        zs_3[i, 0] = imm_track[i, 0] + rng_10.standard_normal() * r
        zs_3[i, 1] = imm_track[i, 2] + rng_10.standard_normal() * r
    kf_ca_2 = kalman.KalmanFilter(6, 2)
    F = const_acc.FCA(3, dt_10)
    kf_ca_2.F = linalg.block_diag(F, F)
    kf_ca_2.x = np.array([[2000.0, 0, 0, 10000, -15, 0]]).T
    kf_ca_2.P = kf_ca_2.P * 1e-12
    kf_ca_2.R = kf_ca_2.R * r**2
    q = np.array([[0.05, 0.125, 1 / 6], [0.125, 1 / 3, 0.5], [1 / 6, 0.5, 1]]) * 0.001
    kf_ca_2.Q = linalg.block_diag(q, q)
    kf_ca_2.H = np.array([[1, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0]])
    kf_cano = deepcopy(kf_ca_2)
    kf_cano.Q = kf_cano.Q * 0
    filters = [kf_ca_2, kf_cano]
    M = np.array([[0.97, 0.03], [0.03, 0.97]])
    mu = np.array([0.5, 0.5])
    bank = imm.IMMEstimator(filters, mu, M)
    xs_5, probs_1 = ([], [])
    for z_4 in zs_3:
        z_4 = np.array([z_4]).T
        bank.predict()
        bank.update(z_4)
        xs_5.append(bank.x.copy())
        probs_1.append(bank.mu.copy())
    xs_5 = np.array(xs_5)
    probs_1 = np.array(probs_1)
    _, axes_7 = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    axes_7[0].plot(xs_5[:, 0], xs_5[:, 3], "k")
    axes_7[0].scatter(zs_3[:, 0], zs_3[:, 1], marker="+")
    axes_7[1].plot(probs_1[:, 0])
    axes_7[1].plot(probs_1[:, 1])
    axes_7[1].set(ylim=(-1.5, 1.5), title="probability ratio p(cv)/p(ca)")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Fading Memory Filter
    """)


@app.cell
def _(const_vel, maneuver, noise, np, plot_common, plt, save_figure):
    rng_11 = np.random.default_rng(31)
    tr_maneuver_1 = maneuver.simulate_maneuver(
        steady_count=70, meas_std=1.2, rng=rng_11
    )
    z_xs2_local_1 = tr_maneuver_1.z[:, 0]

    def run_kalman_filter(ax, alpha, sensor_std, var, dt, title):
        kf_cv = const_vel.constant_velocity_filter_2d(P=3, R=sensor_std, Q=var, dt=dt)
        kf_cv.x.fill(0.0)
        kf_cv.Q = noise.white_noise_discrete(dim=2, dt=dt, var=var)
        kf_cv.alpha = alpha
        xs, res = ([], [])
        for z in z_xs2_local_1:
            kf_cv.predict()
            kf_cv.update([z])
            xs.append(kf_cv.x[0])
            res.append(kf_cv.y[0])
        xs = np.asarray(xs)
        plot_common.plot_zs(ax, z_xs2_local_1, dt=dt, label="z")
        # Use the same sample count as the locally simulated measurements.
        ax.plot(np.arange(len(xs)) * dt, xs, label="filter")
        ax.legend()
        ax.set(title=title)

    _, axes_8 = plt.subplots(2, 2, figsize=(10, 6), constrained_layout=True)
    vars_ = [0.02, 20.0, 0.02, 0.02]
    alphas = [1.0, 1.0, 1.02, 1.05]
    titles = [
        "Standard Kalman Filter",
        "$Q = 20$",
        "Fading Memory (α = 1.02)",
        "Fading Memory (α = 1.05)",
    ]
    dt_11 = 0.1
    sensor_std_5 = 1.2
    for ax_8, var, alpha, title in zip(
        axes_8.flatten(), vars_, alphas, titles, strict=True
    ):
        run_kalman_filter(ax_8, alpha, sensor_std_5, var, dt_11, title)
    save_figure("adkf-alpha.png")


if __name__ == "__main__":
    app.run()
