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
    # Non-Linear Kalman Filters
    """)


@app.cell
def _():
    import matplotlib.pyplot as plt
    import numpy as np
    from scipy import stats

    return np, plt, stats


@app.cell
def _():
    from filters import kalman, kalman_enkf, kalman_ukf, sigma_points
    from models import noise
    from plots import plot_common, plot_kf_plus
    from plots.figures import save_figure

    return (
        kalman,
        kalman_enkf,
        kalman_ukf,
        noise,
        plot_common,
        plot_kf_plus,
        save_figure,
        sigma_points,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Gaussian Distribution
    """)


@app.cell
def _(np, plt):
    _rng = np.random.default_rng(123)
    data = _rng.normal(loc=0.0, scale=1.0, size=500000)
    _, _ax = plt.subplots(figsize=(6, 3))
    _ax.hist(2 * data + 1, 1000)
    return (data,)


@app.cell
def _(data, plot_common, save_figure):
    def g1(x):
        return 2 * x + 1


    plot_common.plot_transferred_gaussian(data, g1, func_name="2x+1", figsize=(6, 4))

    save_figure("gaussian-linear.png")


@app.cell
def _(np, plot_common, save_figure):
    _rng = np.random.default_rng(6)
    gaussian = (0.0, 1.0)
    data_1 = _rng.normal(loc=gaussian[0], scale=gaussian[1], size=500000)

    def f(x):
        return np.cos(2 * x + 2.8) - 1.3 * x
    plot_common.plot_transferred_gaussian(data_1, f, func_name='cos(2x+2.8)-1.3x', figsize=(6, 4))
    save_figure('gaussian-nonlinear.png')
    return data_1, f


@app.cell
def _(data_1, f, plot_common, save_figure):
    N = 30000
    plot_common.plot_distributed_scatters(data_1, f, N)
    save_figure('gaussian-nonlinear-scatter.png')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Sigma Points
    """)


@app.cell
def _(np, plot_common, plt):
    _rng = np.random.default_rng(9)

    def f_nonlinear_xy(x, y):
        return np.array([x + y, 0.1 * x ** 2 + y * y])
    _mean = (0.0, 0.0)
    _p = np.array([[32.0, 15.0], [15.0, 40.0]])
    mean_fx = f_nonlinear_xy(*_mean)
    _xs, _ys = _rng.multivariate_normal(mean=_mean, cov=_p, size=10000).T
    _, _axes = plt.subplots(1, 2, figsize=(8, 4), constrained_layout=True)
    # Compute linearized mean
    # generate random points
    plot_common.plot_monte_carlo_mean(_axes, _xs, _ys, f_nonlinear_xy, mean_fx, 'Linearized Mean', figsize=(6, 3))
    return (f_nonlinear_xy,)


@app.cell
def _(plot_kf_plus, plt, save_figure, sigma_points):
    sigmas = sigma_points.JulierSigmas(n=2, kappa=1)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_kf_plus.plot_sigmas(_ax, sigmas, x=[3, 17], cov=[[1, 0.5], [0.5, 3]])
    save_figure('sigmas-julier.png')
    return (sigmas,)


@app.cell
def _(kalman_ukf, noise, np, plt, sigmas):
    _rng = np.random.default_rng(11)

    def _fx(x, dt):
        xout = np.empty_like(x)
        xout[0] = x[1] * dt + x[0]
        xout[1] = x[1]
        return xout

    def _hx(x):
        return x[:1]
    ukf = kalman_ukf.UnscentedKalmanFilter(dim_x=2, dim_z=1, dt=1.0, hx=_hx, fx=_fx, points=sigmas)
    ukf.P = ukf.P * 10
    ukf.R = ukf.R * 0.5
    ukf.Q = noise.white_noise_discrete(2, dt=1.0, var=0.03)
    _zs, _xs = ([], [])
    for _i in range(50):
        _z = _i + _rng.standard_normal() * 0.5
        ukf.predict()
        ukf.update(_z)
        _xs.append(ukf.x[0])
        _zs.append(_z)
    _, _ax = plt.subplots(figsize=(8, 4))
    _ax.plot(_xs)
    _ax.plot(_zs, marker='x', ls='')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Choosing Sigma Points
    """)


@app.cell
def _(np, plt, save_figure, stats):
    def show_3_sigma_points(ax):
        xs = np.arange(-4, 4, 0.1)
        var = 1.5
        ys = [stats.norm(0, var).pdf(x) for x in xs]
        samples = [0, 1.2, -1.2]
        for x in samples:
            ax.scatter([x], [stats.norm(0, var).pdf(x)], s=80)
        ax.plot(xs, ys)
    _, _ax = plt.subplots(figsize=(8, 4))
    show_3_sigma_points(_ax)
    save_figure('sigmas-3.png')


@app.cell
def _(plot_kf_plus, plt, save_figure):
    _, _ax = plt.subplots()
    plot_kf_plus.plot_sigmas_selection(_ax)
    save_figure('sigmas-selection.png')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Comparison
    """)


@app.cell
def _(f_nonlinear_xy, kalman_ukf, np, plot_common, plt, sigma_points):
    _mean = (0.0, 0.0)
    _p = np.array([[32.0, 15], [15.0, 40.0]])
    _points = sigma_points.JulierSigmas(n=2, kappa=0.1)
    sigmas_1 = _points.sigma_points(_mean, _p)
    _sigmas_f = np.empty((5, 2))
    for _i in range(5):
        _sigmas_f[_i] = f_nonlinear_xy(sigmas_1[_i, 0], sigmas_1[_i, 1])
    _ukf_mean, _ukf_cov = kalman_ukf.unscented_transform(_sigmas_f, _points.Wm, _points.Wc)
    _rng = np.random.default_rng(100)
    _xs, _ys = _rng.multivariate_normal(mean=_mean, cov=_p, size=5000).T
    _, _axes = plt.subplots(1, 2, figsize=(8, 4), constrained_layout=True)
    _axes[0].scatter(sigmas_1[:, 0], sigmas_1[:, 1], c='r', s=30)
    plot_common.plot_monte_carlo_mean(_axes, _xs, _ys, f_nonlinear_xy, _ukf_mean, 'Unscented Mean')


@app.cell
def _(f_nonlinear_xy, kalman_ukf, np, plot_common, plt, sigma_points):
    _mean = (0.0, 0.0)
    _p = np.array([[32.0, 15], [15.0, 40.0]])
    _points = sigma_points.MerweScaledSigmas(n=2, kappa=0.1, alpha=0.3, beta=2.0)
    sigmas_2 = _points.sigma_points(_mean, _p)
    _sigmas_f = np.empty((5, 2))
    for _i in range(5):
        _sigmas_f[_i] = f_nonlinear_xy(sigmas_2[_i, 0], sigmas_2[_i, 1])
    _ukf_mean, _ukf_cov = kalman_ukf.unscented_transform(_sigmas_f, _points.Wm, _points.Wc)
    _rng = np.random.default_rng(100)
    _xs, _ys = _rng.multivariate_normal(mean=_mean, cov=_p, size=5000).T
    _, _axes = plt.subplots(1, 2, figsize=(8, 4), constrained_layout=True)
    _axes[0].scatter(sigmas_2[:, 0], sigmas_2[:, 1], c='r', s=30)
    plot_common.plot_monte_carlo_mean(_axes, _xs, _ys, f_nonlinear_xy, _ukf_mean, 'Unscented Mean')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Unscented Kalman Filter
    """)


@app.cell
def _(plot_kf_plus, plt, save_figure):
    _, _axes = plt.subplots(1, 2, figsize=(8, 4), constrained_layout=True)
    plot_kf_plus.plot_sigmas_compar_param(_axes, obj='alpha')
    save_figure('sigmas-merwe.png')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Extended Kalman Filter
    """)


@app.cell
def _(plot_kf_plus, plt, save_figure):
    _, _ax = plt.subplots(figsize=(6, 3))
    plot_kf_plus.show_linearization(_ax, tan_x=1.5)
    save_figure('efk-linearization.png')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Comparison
    """)


@app.cell
def _(np, plot_kf_plus, plt, save_figure):
    _rng = np.random.default_rng(23)
    _, _axes = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    plot_kf_plus.plot_ekf_vs_mc(_axes[0], rng=_rng)
    plot_kf_plus.plot_ukf_vs_mc(_axes[1], rng=_rng)
    save_figure('efk-ufk.png')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Ensemble Kalman Filter
    """)


@app.cell
def _(kalman, kalman_enkf, noise, np, plot_common, plt):
    _rng = np.random.default_rng(1234)

    def _hx(x):
        return np.array([x[0]])

    def _fx(x, dt):
        return np.dot(F, x)
    F = np.array([[1.0, 1.0], [0.0, 1.0]])
    x = np.array([0.0, 1.0])
    P = np.eye(2) * 100.0
    enkf = kalman_enkf.EnsembleKalmanFilter(x=x, P=P, dim_z=1, dt=1.0, N=20, hx=_hx, fx=_fx, rng=_rng)
    std_noise = 10.0
    enkf.R = enkf.R * std_noise ** 2
    enkf.Q = noise.white_noise_discrete(2, 1.0, 0.001)
    kf = kalman.KalmanFilter(dim_x=2, dim_z=1)
    kf.x = np.array([x]).T
    kf.F = F.copy()
    kf.P = P.copy()
    kf.R = enkf.R.copy()
    kf.Q = enkf.Q.copy()
    kf.H = np.array([[1.0, 0.0]])
    measurements = []
    results = []
    ps = []
    kf_results = []
    _zs = []
    for t in range(100):
        _z = t + _rng.standard_normal() * std_noise
        _zs.append(_z)
        enkf.predict()
        enkf.update(np.asarray([_z]))
        kf.predict()
        kf.update(np.asarray([[_z]]))
        results.append(enkf.x[0])
        kf_results.append(kf.x[0, 0])
        measurements.append(_z)
        ps.append(3 * enkf.P[0, 0] ** 0.5)
    results = np.asarray(results)
    ps = np.asarray(ps)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_common.plot_zs(_ax, measurements)
    _ax.plot(results, label='EnKF')
    _ax.plot(kf_results, label='KF', c='b', lw=2)
    _ax.plot(results - ps, c='k', linestyle=':', lw=1, label='1$\\sigma$')
    _ax.plot(results + ps, c='k', linestyle=':', lw=1)
    _ax.fill_between(range(100), results - ps, results + ps, facecolor='y', alpha=0.3)
    _ax.legend()


if __name__ == "__main__":
    app.run()
