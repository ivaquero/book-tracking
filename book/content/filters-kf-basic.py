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
    # Kalman Filters
    """)


@app.cell
def _():
    import matplotlib.pyplot as plt
    import numpy as np

    return np, plt


@app.cell
def _():
    from filters import bayes, stats
    from models import const_vel
    from plots import plot_bayes, plot_common, plot_kf
    from plots.figures import save_figure
    from simulators import datagen, linear

    return (
        bayes,
        const_vel,
        datagen,
        linear,
        plot_bayes,
        plot_common,
        plot_kf,
        save_figure,
        stats,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## One Dimension
    """)


@app.cell
def _(np, plot_bayes, plt, save_figure, stats):
    z1 = stats.gaussian(8.5, 1.5)
    z2 = stats.gaussian(10.2, 0.5)
    zz = stats.gaussian_product(z1, z2)
    print(zz)
    _xs = np.arange(5, 15, 0.1)
    _, _ax = plt.subplots(figsize=(6, 4))
    plot_bayes.plot_gaussian_product(_ax, _xs, z1, z2)
    save_figure('gaussian-prod.png')


@app.cell
def _(bayes, linear, np, stats):
    _rng = np.random.default_rng(13)
    _Q = 1.0
    _R = 2.0
    velocity = 1
    _dt = 1.0
    _model = stats.gaussian(velocity * _dt, np.sqrt(_Q))
    x0 = stats.gaussian(0.0, 20.0)
    _dog = linear.DogSimulation(x0=x0.mean, model_mean=_model.mean, vel_var=_model.sigma ** 2, meas_var=_R, rng=_rng)
    zs = _dog.simulate(num=10).z[:, 0]
    _priors, _xs, _ps = bayes.prior_estimate(x0, _model, zs, _R, show_steps=True)
    return (x0,)


@app.cell
def _(bayes, linear, np, plot_common, plot_kf, plt, stats, x0):
    _rng = np.random.default_rng(6)
    _Q = 2.0
    _R = 4.5
    _model = stats.gaussian(1.0, np.sqrt(_Q))
    _dog = linear.DogSimulation(x0=x0.mean, model_mean=_model.mean, vel_var=_Q, meas_var=_R, rng=_rng)
    _tr = _dog.simulate(num=25)
    _xs, zs_1 = (_tr.x[:, 0], _tr.z[:, 0])
    _priors, _xs, _ps = bayes.prior_estimate(x0, _model, zs_1, _R)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_zs(_ax, zs_1)
    plot_common.plot_preds(_ax, _priors[:, 0], kind='scatter')
    plot_kf.plot_kf(_ax, _xs[:, 0], var=_priors[:, 1], band_color='orange')


@app.cell
def _(bayes, datagen, np, plot_common, plot_kf, plt, stats, x0):
    _rng = np.random.default_rng(7)
    actual_voltage, voltage_std = (16.3, 0.13)
    zs_2 = [datagen.add_jitter(actual_voltage, std=voltage_std, rng=_rng) for _ in range(50)]
    _Q = 0.05
    _R = voltage_std ** 2
    _model = stats.gaussian(0.0, np.sqrt(_Q))
    _priors, _xs, _ps = bayes.prior_estimate(x0, _model, zs_2, _R)
    _xmeans, _pmeans = (_xs[:, 0], _ps[:, 1])
    _, _axes = plt.subplots(2, 1, figsize=(8, 5), constrained_layout=True)
    plot_common.plot_zs(_axes[0], zs_2)
    plot_kf.plot_kf(_axes[0], _xmeans, var=_pmeans)
    _axes[0].set(xlabel='Step', ylabel='Volts', ylim=(15.5, 17))
    _axes[0].legend()
    _axes[1].plot(_ps[:, 1])
    _axes[1].set(title='Variance')
    print(f'Variance converges to {_pmeans[-1]:.3f}')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Incorrect Model Variance
    """)


@app.cell
def _(bayes, linear, np, plot_common, plot_kf, plt, stats):
    _rng = np.random.default_rng(42)
    _R = 20.0
    _Q = 0.01
    _model = stats.gaussian(1.0, np.sqrt(_Q))
    _pos = stats.gaussian(0.0, 500.0)
    _dog = linear.DogSimulation(x0=_pos.mean, model_mean=1, vel_var=_R, meas_var=_Q * 1000, rng=_rng)
    zs_3 = [_dog.move_and_sense(acc=0.04) for _ in range(100)]
    _priors, _xs, _ps = bayes.prior_estimate(_pos, _model, zs_3, _R)
    _xmeans, _pmeans = (_xs[:, 0], _ps[:, 1])
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_zs(_ax, zs_3)
    plot_kf.plot_kf(_ax, _xmeans, var=_pmeans)
    _ax.legend()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Bad Initial Estimate
    """)


@app.cell
def _(bayes, linear, np, plot_common, plot_kf, plt, stats):
    _rng = np.random.default_rng(11)
    R2 = 5.0 ** 2
    Q2 = 2.0
    model2 = stats.gaussian(1.0, np.sqrt(Q2))
    dog2 = linear.DogSimulation(x0=0, model_mean=1, vel_var=Q2, meas_var=R2, rng=_rng)
    zs2 = [dog2.move_and_sense() for _ in range(100)]
    pos2 = stats.gaussian(1000.0, 500.0)
    priors2, xs2, ps2 = bayes.prior_estimate(pos2, model2, zs2, R2)
    _xmeans, _pmeans = (xs2[:, 0], ps2[:, 1])
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_zs(_ax, zs2)
    plot_kf.plot_kf(_ax, _xmeans)
    _ax.legend()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Large Noise and Bad Initial Estimate
    """)


@app.cell
def _(bayes, linear, np, plot_common, plot_kf, plt, stats):
    _rng = np.random.default_rng(130)
    R_ = 30000.0
    Q_ = 2.0
    model_ = stats.gaussian(1.0, np.sqrt(Q_))
    dog_ = linear.DogSimulation(x0=0, model_mean=1, vel_var=Q_, meas_var=R_, rng=_rng)
    zs_ = [dog_.move_and_sense() for _ in range(1000)]
    pos_ = stats.gaussian(1000.0, 500.0)
    priors_, xs_, ps_ = bayes.prior_estimate(pos_, model_, zs_, R_)
    _xmeans, _pmeans = (xs_[:, 0], ps_[:, 1])
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_zs(_ax, zs_)
    plot_kf.plot_kf(_ax, _xmeans)
    _ax.legend()


@app.cell
def _(bayes, linear, np, plot_common, plot_kf, plt, stats):
    _rng = np.random.default_rng(140)
    R3 = 30000.0
    Q3 = 2.0
    model3 = stats.gaussian(1.0, np.sqrt(Q3))
    dog3 = linear.DogSimulation(x0=0, model_mean=1, vel_var=Q3, meas_var=R3, rng=_rng)
    zs3 = [dog3.move_and_sense() for _ in range(1000)]
    pos3 = stats.gaussian(zs3[0], 500.0)
    priors3, xs3, ps3 = bayes.prior_estimate(pos3, model3, zs3, R3)
    _xmeans, _pmeans = (xs3[:, 0], ps3[:, 1])
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_zs(_ax, zs3)
    plot_kf.plot_kf(_ax, _xmeans)
    _ax.legend()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Nonlinear Systems
    """)


@app.cell
def _(np, plt, stats):
    _rng = np.random.default_rng(16)
    _Q = 2.0
    _R = 30.0
    _pos = stats.gaussian(100.0, 500.0)
    _model = stats.gaussian(1.0, np.sqrt(_Q))
    zs_4, _ps = ([], [])
    for i in range(100):
        _pos = stats.gaussian_sum(_pos, _model)
        z = np.sin(i / 3.0) * 2 + _rng.standard_normal() * 1.2
        likelihood = stats.gaussian(z, np.sqrt(_R))
        _pos = stats.gaussian_product(_pos, likelihood)
        zs_4.append(z)
        _ps.append(_pos.mean)
    _, _ax = plt.subplots(figsize=(8, 4))
    _ax.plot(zs_4, c='r', linestyle='--', label='Measured')
    _ax.plot(_ps, c='#004080', label='Filter')
    _ax.legend()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Multi Dimension
    """)


@app.cell
def _(const_vel):
    _dt = 0.1
    kf_cv = const_vel.constant_velocity_filter_2d(P=500, R=5, Q=0.1, dt=_dt)


@app.cell
def _(const_vel, datagen, np, plot_kf, plt):
    _rng = np.random.default_rng(19)

    def run(zs, x0=(0.0, 0.0), P=500, R=0, Q=0, dt=1.0, **kwargs):
        kf = const_vel.constant_velocity_filter_2d(R=R, P=P, Q=Q, x=x0, dt=dt)
        xs, cov = ([], [])
        for z in zs:
            kf.predict()
            kf.update(z)
            xs.append(kf.x)
            cov.append(kf.P)
        return (np.array(xs), np.array(cov))
    _R = 10
    _Q = 0.01
    _tr = datagen.gen_jittered_vel(x0=0, vel=1, num=50, meas_var=_R, vel_var=_Q, rng=_rng)
    track, zs_5 = (_tr.x[:, 0], _tr.z[:, 0])
    _, _ax = plt.subplots(figsize=(8, 4))
    P = np.diag([500.0, 49.0])
    _Ms, _Ps = run(zs_5, count=50, R=10, Q=0.01, P=P)
    plot_kf.plot_kf_with_cov(_ax, _Ms[:, 0], _Ps, track, zs_5)
    return (run,)


@app.cell
def _(datagen, np, plot_kf, plt, run):
    _rng = np.random.default_rng(20)
    _dt = 1.0
    _R = 10
    _Q = 0.01
    x = np.array([[10.0, 4.5]]).T
    P_1 = np.diag([500, 49])
    F = np.array([[1, _dt], [0, 1]])
    H = np.array([[1.0, 0.0]])
    _R = np.array([[_R]])
    _tr = datagen.gen_jittered_vel(x0=0, vel=1, num=50, meas_var=_R[0, 0], vel_var=_Q, rng=_rng)
    track_1, zs_6 = (_tr.x[:, 0], _tr.z[:, 0])
    _Ms, _Ps = run(zs_6, count=50, R=_R, Q=_Q, P=P_1)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_kf.plot_kf_with_cov(_ax, _Ms[:, 0], _Ps, track_1, zs_6)
    return (P_1,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Varying Q
    """)


@app.cell
def _(P_1, datagen, np, plot_kf, plt, run, save_figure):
    _rng = np.random.default_rng(22)
    _tr = datagen.gen_jittered_vel(x0=0, vel=1, num=50, meas_var=225, vel_var=0.02, rng=_rng)
    track_2, zs_7 = (_tr.x[:, 0], _tr.z[:, 0])
    _Rs = [225, 225]
    _Qs = [200, 0.02]
    _, _axes = plt.subplots(2, 1, figsize=(8, 6), constrained_layout=True)
    for _R, _Q, _ax in zip(_Rs, _Qs, _axes.flatten(), strict=False):
        _Ms, _Ps = run(track=track_2, zs=zs_7, R=_R, Q=_Q, P=P_1)
        plot_kf.plot_kf_with_cov(_ax, _Ms[:, 0], _Ps, track_2, zs_7, title=f'R = {_R} $m^2$, Q = {_Q} $m^2$')
    save_figure('kalman-q.png')
    return track_2, zs_7


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Varying P
    """)


@app.cell
def _(np, plot_kf, plt, run, save_figure, track_2, zs_7):
    _R = 27.5
    _Q = 0.02
    _Ps = [100, 0.01]
    _, _axes = plt.subplots(2, 1, figsize=(8, 6), constrained_layout=True)
    for P_2, _ax in zip(_Ps, _axes.flatten(), strict=False):
        _Ms, _Ps = run(track=track_2, zs=zs_7, R=_R, Q=_Q, P=P_2, x0=np.array([100.0, 0.0]))
        plot_kf.plot_kf_with_cov(_ax, _Ms[:, 0], _Ps, track_2, zs_7, title=f'R = {_R}, Q = {_Q}, P = {P_2}')
    save_figure('kalman-p.png')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Varying R
    """)


@app.cell
def _(datagen, np, plot_common, plt, run, save_figure):
    _rng = np.random.default_rng(26)
    _Rs = [1, 0.01]
    _Qs = [0.1, 0.1]
    P_3 = 20
    num = 20
    _, _axes = plt.subplots(1, 2, figsize=(8, 4), constrained_layout=True)
    for _R, _Q, _ax in zip(_Rs, _Qs, _axes.flatten(), strict=True):
        _tr = datagen.gen_jittered_vel(x0=0, vel=1, num=num, meas_var=_R, vel_var=_Q, rng=_rng)
        track_3, zs_8 = (_tr.x[:, 0], _tr.z[:, 0])
        _Ms, _Ps = run(track=track_3, zs=zs_8, R=_R, Q=_Q, P=P_3, x0=np.array([0.0, 0.0]))
        p = plot_common.plot_track_ellipses(_ax, _Ms[:, 0], _Ps, title=f'R = {_R}')
        _ax.legend(handles=None, labels=['$σ^2_{pos} = $' + f'{p[0, 0]:.2f}, ' + '$σ^2_{vel} = $' + f'{p[1, 1]:.2f}'])
    save_figure('kalman-r.png')


if __name__ == "__main__":
    app.run()
