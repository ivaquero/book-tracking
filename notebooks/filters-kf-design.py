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
    _rng = np.random.default_rng(3)
    pos, vel = ((4, 3), (2, 1))
    _sensor = linear.MovingTarget2D(pos=pos, vel=vel, meas_std=1, rng=_rng)
    _ps = np.array([_sensor.sample() for _ in range(50)])
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_zs(_ax, xs=_ps[:, 0], ys=_ps[:, 1])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## A Demo KF
    """)


@app.cell
def _(kalman, linalg, noise, np):
    R_std = 0.025
    _Q_std = 1
    dt = 1
    dim_x = 4
    dim_z = 2

    def tracker1():
        tracker = kalman.KalmanFilter(dim_x=dim_x, dim_z=dim_z)
        dt = 1.0
        tracker.F = np.array([[1, dt, 0, 0], [0, 1, 0, 0], [0, 0, 1, dt], [0, 0, 0, 1]])  # time step
        tracker.H = np.array([[1 / 0.3048, 0, 0, 0], [0, 0, 1 / 0.3048, 0]])
        tracker.R = np.eye(dim_z) * R_std ** 2
        q = noise.white_noise_discrete(dim=2, dt=1, var=_Q_std ** 2)
        tracker.Q = linalg.block_diag(q, q)
        tracker.P = np.eye(dim_x) * 50.0
        tracker.x = np.array([[0, 0, 0, 0]]).T
        return tracker

    return R_std, tracker1


@app.cell
def _(R_std, linear, np, plot_common, plot_kf, plt, tracker1):
    _rng = np.random.default_rng(6)
    N = 50
    _sensor = linear.MovingTarget2D(pos=(0, 0), vel=(2, 0.2), meas_std=R_std, rng=_rng)
    zs = np.array([_sensor.sample() for _ in range(N)])
    robot_tracker = tracker1()
    mu, cov, _, _ = robot_tracker.batch_filter(zs)
    _, _ax = plt.subplots(figsize=(8, 4))
    for _x, _P in zip(mu, cov):
        cov_xy = np.array([[_P[0, 0], _P[2, 0]], [_P[0, 2], _P[2, 2]]])
        mean = (_x[0, 0], _x[2, 0])
        plot_common.plot_cov_ellipse(_ax, mean, cov=cov_xy, facecolor='g', stds=[3], alpha=0.5)
    zs = zs * 0.3048
    plot_common.plot_zs(_ax, zs[:, 0], zs[:, 1])
    plot_kf.plot_kf(_ax, mu[:, 0], mu[:, 2])


@app.cell
def _(linear, np, plot_common, plt):
    _rng = np.random.default_rng(124)
    _cvobj = linear.CVObject(rng=_rng)
    xs, zs_1 = ([], [])
    for _ in range(50):
        _x = _cvobj.update()
        z = _cvobj.sense()
        xs.append(_x)
        zs_1.append(z)
    xs = np.asarray(xs)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_track(_ax, xs[:, 0])
    plot_common.plot_zs(_ax, range(len(zs_1)), zs_1)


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
    _rng = np.random.default_rng(11)
    R, Q = (1, 0.03)
    _cvobj = linear.CVObject(vel_std=Q, meas_std=R, rng=_rng)
    _tr = _cvobj.simulate(num=50)
    xs_1, zs_2 = (_tr.x, _tr.z[:, 0])
    return Q, R, xs_1, zs_2


@app.cell
def _(Q, R, const_vel, filter_data, np, plot_kf, plt, xs_1, zs_2):
    _P = np.array([[100, 0], [0, 1]])
    kf = const_vel.constant_velocity_filter_2d(P=_P, R=R, Q=Q, dt=1)
    data = filter_data(kf, zs_2)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_kf.plot_kf_track(_ax, xs_1, data.x, data.z)
    return (data,)


@app.cell
def _(data, plot_common, plt, xs_1):
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_resids(_ax, xs_1[:, 0], data, col=0, title='1st Order Position Residuals (1σ)', ylabel='meters')


@app.cell
def _(data, plot_common, plt, xs_1):
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_resids(_ax, xs_1[:, 1], data, col=1, title='1st Order Position Residuals (1σ)', ylabel='meters')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 0th Order
    """)


@app.cell
def _(Q, R, const_vel, filter_data, plot_common, plot_kf, plt, xs_1, zs_2):
    kf0 = const_vel.constant_velocity_filter_1d(P=20, R=R, Q=Q)
    data0 = filter_data(kf0, zs_2)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_kf.plot_kf_track(_ax, xs_1, data0.x, data0.z)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_resids(_ax, xs_1[:, 0], data0, col=0, title='0th Order Position Residuals (3σ)', ylabel='meters', stds=3)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2nd Order
    """)


@app.cell
def _(Q, R, const_acc, filter_data, plot_kf, plt, xs_1, zs_2):
    _kf2 = const_acc.KFCA3d(P=100, R=R ** 2, Q=Q, dt=1)
    data2 = filter_data(_kf2, zs_2)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_kf.plot_kf_track(_ax, xs_1, data2.x, data2.z)
    return (data2,)


@app.cell
def _(data, data2, plot_common, plt, xs_1):
    _res2 = xs_1[:, 0] - data2.x[:, 0]
    _res1 = xs_1[:, 0] - data.x[:, 0]
    _, _ax = plt.subplots(figsize=(8, 4))
    _ax.plot(_res1, ls='--', label='order 1')
    _ax.plot(_res2, label='order 2')
    plot_common.plot_resids_lims(_ax, data2.P[:, 0, 0])
    _ax.set(title='2nd Order Position Residuals', xlabel='time (sec)', ylabel='meters')
    _ax.legend()


@app.cell
def _(data, data2, plot_common, plt, xs_1):
    _res2 = xs_1[:, 1] - data2.x[:, 1]
    _res1 = xs_1[:, 1] - data.x[:, 1]
    _, _ax = plt.subplots(figsize=(8, 4))
    _ax.plot(_res2, label='order 2')
    _ax.plot(_res1, ls='--', label='order 1')
    plot_common.plot_resids_lims(_ax, data2.P[:, 1, 1])
    _ax.set(title='2nd Order Velocity Residuals', xlabel='time (sec)', ylabel='meters')
    _ax.legend()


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
    _kf2 = const_acc.KFCA3d(P=100, R=R ** 2, Q=0, dt=1)
    data2_1 = filter_data(_kf2, zs_2)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_kf.plot_kf_track(_ax, xs_1, data2_1.x, data2_1.z)


@app.cell
def _(const_acc, filter_data, linear, np, plot_common, plot_kf, plt):
    _rng = np.random.default_rng(1)
    R_1, Q_1 = (1, 0.03)
    _cvobj = linear.CVObject(vel_std=Q_1, rng=_rng)
    tr500 = _cvobj.simulate(num=500)
    xs500, zs500 = (tr500.x, tr500.z[:, 0])
    _kf2 = const_acc.KFCA3d(P=100, R=R_1 ** 2, Q=0, dt=1)
    data500 = filter_data(_kf2, zs500)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_kf.plot_kf_track(_ax, xs500, data500.x, data500.z)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_resids(_ax, xs500[:, 0], data500, col=0, title='2nd Order Position Residuals', ylabel='meters')


@app.cell
def _(linear, np, plt):
    _rng = np.random.default_rng(124)
    R_2, Q_2 = (6.0, 0.02)
    _caobj = linear.CAObject(acc_std=Q_2, meas_std=R_2, rng=_rng)
    _tr = _caobj.simulate(num=80)
    xs_2, zs_3 = (_tr.x, _tr.z[:, 0])
    _, _ax = plt.subplots(figsize=(8, 4))
    _ax.plot(xs_2[:, 0])
    return Q_2, R_2, xs_2, zs_3


@app.cell
def _(Q_2, R_2, const_acc, filter_data, plot_common, plot_kf, plt, xs_2, zs_3):
    _kf2 = const_acc.KFCA3d(P=100, R=R_2 ** 2, Q=Q_2, dt=1)
    data2_2 = filter_data(_kf2, zs_3)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_kf.plot_kf_track(_ax, xs_2, data2_2.x, data2_2.z)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_resids(_ax, xs_2[:, 0], data2_2, col=0, title='2nd Order Position Residuals', ylabel='meters')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Increase Q
    """)


@app.cell
def _(
    Q_2,
    R_2,
    const_vel,
    filter_data,
    np,
    plot_common,
    plot_kf,
    plt,
    xs_2,
    zs_3,
):
    kf3 = const_vel.constant_velocity_filter_2d(P=np.array([[100, 0], [0, 1]]), R=R_2 ** 2, Q=Q_2 * 10, dt=1)
    data3 = filter_data(kf3, zs_3)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_kf.plot_kf_track(_ax, xs_2, data3.x, data3.z)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_resids(_ax, xs_2[:, 0], data3, 0, title='First Order Position Residuals', ylabel='meters')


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
    R_std_1, _Q_std = (6.0, 0.02)
    n_runs, n_steps = (100, 80)
    nees = []
    for seed in range(n_runs):
        _caobj = linear.CAObject(acc_std=_Q_std, meas_std=R_std_1, rng=np.random.default_rng(seed))
        _tr = _caobj.simulate(num=n_steps)
        xs_3, zs_4 = (_tr.x, _tr.z[:, 0])
        _kf2 = const_acc.KFCA3d(P=100, R=R_std_1 ** 2, Q=_Q_std ** 2, dt=1)
        est_xs, _ps, _, _ = _kf2.batch_filter(zs_4)
        nees.extend(stats.NEES(xs_3, est_xs, _ps))
    eps = np.mean(nees)
    print(f'mean NEES is: {eps:.3f} (theoretical mean = dim_x = {_kf2.dim_x})')
    if eps < _kf2.dim_x:
        print('passed')
    else:
        print('failed')


if __name__ == "__main__":
    app.run()
