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
    # Kalman Filter Design
    """)


@app.cell
def _():
    import matplotlib.pyplot as plt
    import numpy as np
    from scipy import linalg

    return linalg, np, plt


@app.cell
def _():
    from filters import helpers, kalman, stats
    from models import const_acc, const_vel, noise
    from plots import plot_common, plot_kf
    from simulators import linear

    return (
        const_acc,
        const_vel,
        helpers,
        kalman,
        linear,
        noise,
        plot_common,
        plot_kf,
        stats,
    )


@app.cell
def _(linear, np, plot_common, plt):
    rng_1 = np.random.default_rng(3)
    pos, vel = ((4, 3), (2, 1))
    sensor_1 = linear.MovingTarget2D(pos=pos, vel=vel, meas_std=1, rng=rng_1)
    ps_1 = np.array([sensor_1.sample() for _ in range(50)])
    _, ax_1 = plt.subplots(figsize=(8, 4))
    plot_common.plot_zs(ax_1, xs=ps_1[:, 0], ys=ps_1[:, 1])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## A Demo KF
    """)


@app.cell
def _(kalman, linalg, noise, np):
    R_std = 0.025
    Q_std_1 = 1
    dim_x = 4
    dim_z = 2

    def tracker1():
        tracker = kalman.KalmanFilter(dim_x=dim_x, dim_z=dim_z)
        dt = 1.0
        tracker.F = np.array(
            [[1, dt, 0, 0], [0, 1, 0, 0], [0, 0, 1, dt], [0, 0, 0, 1]]
        )  # time step
        tracker.H = np.array([[1 / 0.3048, 0, 0, 0], [0, 0, 1 / 0.3048, 0]])
        tracker.R = np.eye(dim_z) * R_std**2
        q = noise.white_noise_discrete(dim=2, dt=1, var=Q_std_1**2)
        tracker.Q = linalg.block_diag(q, q)
        tracker.P = np.eye(dim_x) * 50.0
        tracker.x = np.array([[0, 0, 0, 0]]).T
        return tracker

    return R_std, tracker1


@app.cell
def _(R_std, linear, np, plot_common, plot_kf, plt, tracker1):
    rng_2 = np.random.default_rng(6)
    N = 50
    sensor_2 = linear.MovingTarget2D(
        pos=(0, 0), vel=(2, 0.2), meas_std=R_std, rng=rng_2
    )
    zs = np.array([sensor_2.sample() for _ in range(N)])
    robot_tracker = tracker1()
    mu, cov, _, _ = robot_tracker.batch_filter(zs)
    _, ax_2 = plt.subplots(figsize=(8, 4))
    for x_1, P_1 in zip(mu, cov, strict=True):
        cov_xy = np.array([[P_1[0, 0], P_1[2, 0]], [P_1[0, 2], P_1[2, 2]]])
        mean = (x_1[0, 0], x_1[2, 0])
        plot_common.plot_cov_ellipse(
            ax_2, mean, cov=cov_xy, facecolor="g", stds=[3], alpha=0.5
        )
    zs = zs * 0.3048
    plot_common.plot_zs(ax_2, zs[:, 0], zs[:, 1])
    plot_kf.plot_kf(ax_2, mu[:, 0], mu[:, 2])


@app.cell
def _(linear, np, plot_common, plt):
    rng_3 = np.random.default_rng(124)
    cvobj_1 = linear.CVObject(rng=rng_3)
    xs, zs_1 = ([], [])
    for _ in range(50):
        x_2 = cvobj_1.update()
        z = cvobj_1.sense()
        xs.append(x_2)
        zs_1.append(z)
    xs = np.asarray(xs)
    _, ax_3 = plt.subplots(figsize=(8, 4))
    plot_common.plot_track(ax_3, xs[:, 0])
    plot_common.plot_zs(ax_3, range(len(zs_1)), zs_1)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Varying Order
    """)


@app.cell
def _(helpers):
    def filter_data(kf, zs):
        s = helpers.KFSaver(kf)
        kf.batch_filter(zs, saver=s)
        s.to_array()
        return s

    return (filter_data,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 1st Order
    """)


@app.cell
def _(linear, np):
    rng_4 = np.random.default_rng(11)
    R, Q = (1, 0.03)
    cvobj_2 = linear.CVObject(vel_std=Q, meas_std=R, rng=rng_4)
    tr_1 = cvobj_2.simulate(num=50)
    xs_1, zs_2 = (tr_1.x, tr_1.z[:, 0])
    return Q, R, xs_1, zs_2


@app.cell
def _(Q, R, const_vel, filter_data, np, plot_kf, plt, xs_1, zs_2):
    P_2 = np.array([[100, 0], [0, 1]])
    kf = const_vel.constant_velocity_filter_2d(P=P_2, R=R, Q=Q, dt=1)
    data = filter_data(kf, zs_2)
    _, ax_4 = plt.subplots(figsize=(8, 4))
    plot_kf.plot_kf_track(ax_4, xs_1, data.x, data.z)
    return (data,)


@app.cell
def _(data, plot_common, plt, xs_1):
    _, ax_5 = plt.subplots(figsize=(8, 4))
    plot_common.plot_resids(
        ax_5,
        xs_1[:, 0],
        data,
        col=0,
        title="1st Order Position Residuals (1σ)",
        ylabel="meters",
    )


@app.cell
def _(data, plot_common, plt, xs_1):
    _, ax_6 = plt.subplots(figsize=(8, 4))
    plot_common.plot_resids(
        ax_6,
        xs_1[:, 1],
        data,
        col=1,
        title="1st Order Position Residuals (1σ)",
        ylabel="meters",
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 0th Order
    """)


@app.cell
def _(Q, R, const_vel, filter_data, plot_common, plot_kf, plt, xs_1, zs_2):
    kf0 = const_vel.constant_velocity_filter_1d(P=20, R=R, Q=Q)
    data0 = filter_data(kf0, zs_2)
    _, ax_7 = plt.subplots(figsize=(8, 4))
    plot_kf.plot_kf_track(ax_7, xs_1, data0.x, data0.z)
    _, ax_7 = plt.subplots(figsize=(8, 4))
    plot_common.plot_resids(
        ax_7,
        xs_1[:, 0],
        data0,
        col=0,
        title="0th Order Position Residuals (3σ)",
        ylabel="meters",
        stds=3,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2nd Order
    """)


@app.cell
def _(Q, R, const_acc, filter_data, plot_kf, plt, xs_1, zs_2):
    kf2_1 = const_acc.KFCA3d(P=100, R=R**2, Q=Q, dt=1)
    data2 = filter_data(kf2_1, zs_2)
    _, ax_8 = plt.subplots(figsize=(8, 4))
    plot_kf.plot_kf_track(ax_8, xs_1, data2.x, data2.z)
    return (data2,)


@app.cell
def _(data, data2, plot_common, plt, xs_1):
    res2_1 = xs_1[:, 0] - data2.x[:, 0]
    res1_1 = xs_1[:, 0] - data.x[:, 0]
    _, ax_9 = plt.subplots(figsize=(8, 4))
    ax_9.plot(res1_1, ls="--", label="order 1")
    ax_9.plot(res2_1, label="order 2")
    plot_common.plot_resids_lims(ax_9, data2.P[:, 0, 0])
    ax_9.set(title="2nd Order Position Residuals", xlabel="time (sec)", ylabel="meters")
    ax_9.legend()


@app.cell
def _(data, data2, plot_common, plt, xs_1):
    res2_2 = xs_1[:, 1] - data2.x[:, 1]
    res1_2 = xs_1[:, 1] - data.x[:, 1]
    _, ax_10 = plt.subplots(figsize=(8, 4))
    ax_10.plot(res2_2, label="order 2")
    ax_10.plot(res1_2, ls="--", label="order 1")
    plot_common.plot_resids_lims(ax_10, data2.P[:, 1, 1])
    ax_10.set(
        title="2nd Order Velocity Residuals", xlabel="time (sec)", ylabel="meters"
    )
    ax_10.legend()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Varying Q
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Q=0
    """)


@app.cell
def _(R, const_acc, filter_data, plot_kf, plt, xs_1, zs_2):
    kf2_2 = const_acc.KFCA3d(P=100, R=R**2, Q=0, dt=1)
    data2_1 = filter_data(kf2_2, zs_2)
    _, ax_11 = plt.subplots(figsize=(8, 4))
    plot_kf.plot_kf_track(ax_11, xs_1, data2_1.x, data2_1.z)


@app.cell
def _(const_acc, filter_data, linear, np, plot_common, plot_kf, plt):
    rng_5 = np.random.default_rng(1)
    R_1, Q_1 = (1, 0.03)
    cvobj_3 = linear.CVObject(vel_std=Q_1, rng=rng_5)
    tr500 = cvobj_3.simulate(num=500)
    xs500, zs500 = (tr500.x, tr500.z[:, 0])
    kf2_3 = const_acc.KFCA3d(P=100, R=R_1**2, Q=0, dt=1)
    data500 = filter_data(kf2_3, zs500)
    _, ax_12 = plt.subplots(figsize=(8, 4))
    plot_kf.plot_kf_track(ax_12, xs500, data500.x, data500.z)
    _, ax_12 = plt.subplots(figsize=(8, 4))
    plot_common.plot_resids(
        ax_12,
        xs500[:, 0],
        data500,
        col=0,
        title="2nd Order Position Residuals",
        ylabel="meters",
    )


@app.cell
def _(linear, np, plt):
    rng_6 = np.random.default_rng(124)
    R_2, Q_2 = (6.0, 0.02)
    caobj_1 = linear.CAObject(acc_std=Q_2, meas_std=R_2, rng=rng_6)
    tr_2 = caobj_1.simulate(num=80)
    xs_2, zs_3 = (tr_2.x, tr_2.z[:, 0])
    _, ax_13 = plt.subplots(figsize=(8, 4))
    ax_13.plot(xs_2[:, 0])
    return Q_2, R_2, xs_2, zs_3


@app.cell
def _(Q_2, R_2, const_acc, filter_data, plot_common, plot_kf, plt, xs_2, zs_3):
    kf2_4 = const_acc.KFCA3d(P=100, R=R_2**2, Q=Q_2, dt=1)
    data2_2 = filter_data(kf2_4, zs_3)
    _, ax_14 = plt.subplots(figsize=(8, 4))
    plot_kf.plot_kf_track(ax_14, xs_2, data2_2.x, data2_2.z)
    _, ax_14 = plt.subplots(figsize=(8, 4))
    plot_common.plot_resids(
        ax_14,
        xs_2[:, 0],
        data2_2,
        col=0,
        title="2nd Order Position Residuals",
        ylabel="meters",
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Increase Q
    """)


@app.cell
def _(Q_2, R_2, const_vel, filter_data, np, plot_common, plot_kf, plt, xs_2, zs_3):
    kf3 = const_vel.constant_velocity_filter_2d(
        P=np.array([[100, 0], [0, 1]]), R=R_2**2, Q=Q_2 * 10, dt=1
    )
    data3 = filter_data(kf3, zs_3)
    _, ax_15 = plt.subplots(figsize=(8, 4))
    plot_kf.plot_kf_track(ax_15, xs_2, data3.x, data3.z)
    _, ax_15 = plt.subplots(figsize=(8, 4))
    plot_common.plot_resids(
        ax_15,
        xs_2[:, 0],
        data3,
        0,
        title="First Order Position Residuals",
        ylabel="meters",
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Performance
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### State Variable
    """)


@app.cell
def _(const_acc, linear, np, stats):
    R_std_1, Q_std_2 = (6.0, 0.02)
    n_runs, n_steps = (100, 80)
    nees = []
    for seed in range(n_runs):
        caobj_2 = linear.CAObject(
            acc_std=Q_std_2, meas_std=R_std_1, rng=np.random.default_rng(seed)
        )
        tr_3 = caobj_2.simulate(num=n_steps)
        xs_3, zs_4 = (tr_3.x, tr_3.z[:, 0])
        kf2_5 = const_acc.KFCA3d(P=100, R=R_std_1**2, Q=Q_std_2**2, dt=1)
        est_xs, ps_2, _, _ = kf2_5.batch_filter(zs_4)
        nees.extend(stats.NEES(xs_3, est_xs, ps_2))
    eps = np.mean(nees)
    print(f"mean NEES is: {eps:.3f} (theoretical mean = dim_x = {kf2_5.dim_x})")
    if eps < kf2_5.dim_x:
        print("passed")
    else:
        print("failed")


if __name__ == "__main__":
    app.run()
