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
    # Data Fusion with Filters
    """)


@app.cell
def _():
    import math
    from copy import deepcopy

    import matplotlib.pyplot as plt
    import numpy as np

    return deepcopy, math, np, plt


@app.cell
def _():
    from filters import fusion, kalman
    from models import const_acc, const_vel, noise
    from plots import plot_common, plot_kf
    from plots.figures import save_figure
    from simulators import datagen, linear, radar

    return (
        const_acc,
        const_vel,
        datagen,
        fusion,
        kalman,
        linear,
        noise,
        plot_common,
        plot_kf,
        radar,
        save_figure,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Sensor Fusion
    """)


@app.cell
def _(fusion, np, plot_kf, plt):
    rng_1 = np.random.default_rng(4)
    _, ax_1 = plt.subplots(figsize=(8, 4))
    saver = fusion.fusion_kf2d(1.5, 3.0, rng=rng_1)
    plot_kf.plot_fusion_kf2d(ax_1, saver)


@app.cell
def _(fusion, plot_common, plt, radar):
    def fx(x, dt):
        """predict state x at 'dt' time in the future"""
        return x

    def hx(x, refpos=(0, 0)):
        """compute measurements corresponding to state x"""
        range_, angle = radar.range_bearing_xy(x, refpos=refpos)
        return (angle, range_)

    kf = fusion.fusion_ukf2d(hx=hx, fx=fx)
    x0, p0 = (kf.x.copy(), kf.P.copy())
    _, ax_2 = plt.subplots(figsize=(4, 4))
    plot_common.plot_cov_ellipse(ax_2, x0, p0, facecolor="y", edgecolor=None, alpha=0.6)
    return kf, p0, x0


@app.cell
def _(deepcopy, kf, math, p0, plot_common, plt, radar, x0):
    # Work on a copy: mutating a filter defined in another cell creates an
    # implicit dataflow edge and makes the reactive execution order ambiguous.
    kf_1 = deepcopy(kf)
    kf_1.R[0, 0] = math.radians(0.5) ** 2
    kf_1.R[1, 1] = 3.0**2
    dist, _ = radar.range_bearing_xy([0, 0], refpos=(50, 50))
    # compute position and covariance from first station
    kf_1.predict()
    kf_1.update([math.radians(45), dist], refpos=(50, 50))
    _, ax_3 = plt.subplots(figsize=(4, 4))
    x1, p1 = (kf_1.x.copy(), kf_1.P.copy())
    plot_common.plot_cov_ellipse(ax_3, x0, p0, facecolor="y", edgecolor=None, alpha=0.6)
    plot_common.plot_cov_ellipse(ax_3, x1, p1, facecolor="g", edgecolor="k", alpha=0.6)
    ax_3.scatter([100], [100], c="y", label="Initial")
    ax_3.scatter([100], [100], c="g", label="1st Station")
    ax_3.plot([92, 100], [92, 100], c="g", lw=2, ls="--")
    ax_3.legend(ncol=2)
    return dist, kf_1, p1, x1


@app.cell
def _(deepcopy, dist, kf_1, math, p0, p1, plot_common, plt, save_figure, x0, x1):
    # Continue from the previous cell's copy instead of mutating shared state.
    kf_2 = deepcopy(kf_1)
    kf_2.predict()
    kf_2.update([math.radians(135), dist], refpos=(150, 50))
    _, ax_4 = plt.subplots(figsize=(5, 4.5))
    plot_common.plot_cov_ellipse(
        ax_4, x0, p0, facecolor="y", edgecolor="k", alpha=0.6, show_title=False
    )
    plot_common.plot_cov_ellipse(
        ax_4, x1, p1, facecolor="g", edgecolor="k", alpha=0.6, show_title=False
    )
    plot_common.plot_cov_ellipse(
        ax_4, kf_2.x, kf_2.P, facecolor="b", edgecolor="k", alpha=0.6, show_title=False
    )
    ax_4.scatter([100], [100], c="y", label="Initial")
    ax_4.scatter([100], [100], c="g", label="1st Station")
    ax_4.scatter([100], [100], c="b", label="2nd Station")
    ax_4.plot([92, 100], [92, 100], c="g", lw=2, ls="--")
    ax_4.plot([108, 100], [92, 100], c="b", lw=2, ls="--")
    ax_4.legend(ncol=3)
    save_figure("fusion-radar.png")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### GPS
    """)


@app.cell
def _(const_acc, linear, np, plot_kf, plt):
    rng_2 = np.random.default_rng(124)
    R = 5.0
    Q = 0.02
    caobj = linear.CAObject(acc_std=Q, meas_std=R, rng=rng_2)
    tr = caobj.simulate(num=30)
    xs, zs = (tr.x, tr.z[:, 0])
    kf0 = const_acc.KFCA3d(P=100, R=R, Q=Q, dt=1)
    kf1 = const_acc.KFCA3d(P=100, R=R, Q=Q, dt=1)
    kf2 = const_acc.KFCA3d(P=100, R=R, Q=Q, dt=1)
    fxs0, _, _, _ = kf0.batch_filter(zs)
    fxs1, _, _, _ = kf1.batch_filter(fxs0[:, 0])
    # filter twice more, using the state as the input
    fxs2, _, _, _ = kf2.batch_filter(fxs1[:, 0])
    _, axes_1 = plt.subplots(3, 1, figsize=(6, 6), constrained_layout=True)
    plot_kf.plot_kf_track(axes_1[0], xs, fxs0, zs, label="Filter", title="KF")
    plot_kf.plot_kf_track(
        axes_1[1], xs, fxs1, fxs0[:, 0], label="Filter", title="1 iteration"
    )
    plot_kf.plot_kf_track(
        axes_1[2], xs, fxs2, fxs1[:, 0], label="Filter", title="2 iterations"
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Different Data Rates
    """)


@app.cell
def _(const_vel, datagen, kalman, noise, np, plot_kf, plt):
    rng_3 = np.random.default_rng(11)

    def fusion_test(axes, pos_data, vel_data, pos_std, vel_std):
        kf = kalman.KalmanFilter(dim_x=2, dim_z=1)
        kf.F = const_vel.constant_velocity_transition_matrix(dim_x=2, dt=1)
        kf.H = np.array([[1.0, 0.0], [1.0, 0.0]])
        kf.x = np.array([[0.0], [1.0]])
        kf.P *= 100
        xs, ts = ([], [])  # copy data for plotting
        zs_pos = np.array(pos_data)
        zs_vel = np.array(vel_data)
        last_t = 0
        while len(pos_data) * len(vel_data) > 0:
            if pos_data[0][0] < vel_data[0][0]:
                t, z = pos_data.pop(0)
                dt = t - last_t
                last_t = t
                kf.R[0, 0] = pos_std**2
            else:
                t, z = vel_data.pop(0)
                dt = t - last_t
                last_t = t
                kf.H = np.array([[0.0, 1.0]])
                kf.R[0, 0] = vel_std**2
            kf.F[0, 1] = dt
            kf.Q = noise.white_noise_discrete(2, dt=dt, var=0.02)
            kf.predict()
            kf.update(np.array([z]))
            xs.append(kf.x.T[0])
            ts.append(t)
        plot_kf.plot_fusion_kf(axes, xs, ts, zs_pos, zs_vel)

    _, axes_2 = plt.subplots(2, 1, figsize=(8, 4), constrained_layout=True)
    pos_data, vel_data = datagen.gen_async_sensor_data(
        duration=25, pos_std=1.5, vel_std=3.0, rng=rng_3
    )
    fusion_test(axes_2, pos_data, vel_data, pos_std=3.0, vel_std=1.5)


if __name__ == "__main__":
    app.run()
