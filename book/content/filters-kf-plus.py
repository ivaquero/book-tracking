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
    rng_1 = np.random.default_rng(123)
    data = rng_1.normal(loc=0.0, scale=1.0, size=500000)
    _, ax_1 = plt.subplots(figsize=(6, 3))
    ax_1.hist(2 * data + 1, 1000)
    return (data,)


@app.cell
def _(data, plot_common, save_figure):
    def g1(x):
        return 2 * x + 1

    plot_common.plot_transferred_gaussian(data, g1, func_name="2x+1", figsize=(6, 4))

    save_figure("gaussian-linear.png")


@app.cell
def _(np, plot_common, save_figure):
    rng_2 = np.random.default_rng(6)
    gaussian = (0.0, 1.0)
    data_1 = rng_2.normal(loc=gaussian[0], scale=gaussian[1], size=500000)

    def f(x):
        return np.cos(2 * x + 2.8) - 1.3 * x

    plot_common.plot_transferred_gaussian(
        data_1, f, func_name="cos(2x+2.8)-1.3x", figsize=(6, 4)
    )
    save_figure("gaussian-nonlinear.png")
    return data_1, f


@app.cell
def _(data_1, f, plot_common, save_figure):
    N = 30000
    plot_common.plot_distributed_scatters(data_1, f, N)
    save_figure("gaussian-nonlinear-scatter.png")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Sigma Points
    """)


@app.cell
def _(np, plot_common, plt):
    rng_3 = np.random.default_rng(9)

    def f_nonlinear_xy(x, y):
        return np.array([x + y, 0.1 * x**2 + y * y])

    mean_1 = (0.0, 0.0)
    p_1 = np.array([[32.0, 15.0], [15.0, 40.0]])
    mean_fx = f_nonlinear_xy(*mean_1)
    xs_1, ys_1 = rng_3.multivariate_normal(mean=mean_1, cov=p_1, size=10000).T
    _, axes_1 = plt.subplots(1, 2, figsize=(8, 4), constrained_layout=True)
    # Compute linearized mean
    # generate random points
    plot_common.plot_monte_carlo_mean(
        axes_1, xs_1, ys_1, f_nonlinear_xy, mean_fx, "Linearized Mean", figsize=(6, 3)
    )
    return (f_nonlinear_xy,)


@app.cell
def _(plot_kf_plus, plt, save_figure, sigma_points):
    sigmas = sigma_points.JulierSigmas(n=2, kappa=1)
    _, ax_2 = plt.subplots(figsize=(8, 4))
    plot_kf_plus.plot_sigmas(ax_2, sigmas, x=[3, 17], cov=[[1, 0.5], [0.5, 3]])
    save_figure("sigmas-julier.png")
    return (sigmas,)


@app.cell
def _(kalman_ukf, noise, np, plt, sigmas):
    rng_4 = np.random.default_rng(11)

    def fx_1(x, dt):
        xout = np.empty_like(x)
        xout[0] = x[1] * dt + x[0]
        xout[1] = x[1]
        return xout

    def hx_1(x):
        return x[:1]

    ukf = kalman_ukf.UnscentedKalmanFilter(
        dim_x=2, dim_z=1, dt=1.0, hx=hx_1, fx=fx_1, points=sigmas
    )
    ukf.P = ukf.P * 10
    ukf.R = ukf.R * 0.5
    ukf.Q = noise.white_noise_discrete(2, dt=1.0, var=0.03)
    zs_1, xs_2 = ([], [])
    for i_1 in range(50):
        z_1 = i_1 + rng_4.standard_normal() * 0.5
        ukf.predict()
        ukf.update(z_1)
        xs_2.append(ukf.x[0])
        zs_1.append(z_1)
    _, ax_3 = plt.subplots(figsize=(8, 4))
    ax_3.plot(xs_2)
    ax_3.plot(zs_1, marker="x", ls="")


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

    _, ax_4 = plt.subplots(figsize=(8, 4))
    show_3_sigma_points(ax_4)
    save_figure("sigmas-3.png")


@app.cell
def _(plot_kf_plus, plt, save_figure):
    _, ax_5 = plt.subplots()
    plot_kf_plus.plot_sigmas_selection(ax_5)
    save_figure("sigmas-selection.png")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Comparison
    """)


@app.cell
def _(f_nonlinear_xy, kalman_ukf, np, plot_common, plt, sigma_points):
    mean_2 = (0.0, 0.0)
    p_2 = np.array([[32.0, 15], [15.0, 40.0]])
    points_1 = sigma_points.JulierSigmas(n=2, kappa=0.1)
    sigmas_1 = points_1.sigma_points(mean_2, p_2)
    sigmas_f_1 = np.empty((5, 2))
    for i_2 in range(5):
        sigmas_f_1[i_2] = f_nonlinear_xy(sigmas_1[i_2, 0], sigmas_1[i_2, 1])
    ukf_mean_1, _ = kalman_ukf.unscented_transform(sigmas_f_1, points_1.Wm, points_1.Wc)
    rng_5 = np.random.default_rng(100)
    xs_3, ys_2 = rng_5.multivariate_normal(mean=mean_2, cov=p_2, size=5000).T
    _, axes_2 = plt.subplots(1, 2, figsize=(8, 4), constrained_layout=True)
    axes_2[0].scatter(sigmas_1[:, 0], sigmas_1[:, 1], c="r", s=30)
    plot_common.plot_monte_carlo_mean(
        axes_2, xs_3, ys_2, f_nonlinear_xy, ukf_mean_1, "Unscented Mean"
    )


@app.cell
def _(f_nonlinear_xy, kalman_ukf, np, plot_common, plt, sigma_points):
    mean_3 = (0.0, 0.0)
    p_3 = np.array([[32.0, 15], [15.0, 40.0]])
    points_2 = sigma_points.MerweScaledSigmas(n=2, kappa=0.1, alpha=0.3, beta=2.0)
    sigmas_2 = points_2.sigma_points(mean_3, p_3)
    sigmas_f_2 = np.empty((5, 2))
    for i_3 in range(5):
        sigmas_f_2[i_3] = f_nonlinear_xy(sigmas_2[i_3, 0], sigmas_2[i_3, 1])
    ukf_mean_2, _ = kalman_ukf.unscented_transform(sigmas_f_2, points_2.Wm, points_2.Wc)
    rng_6 = np.random.default_rng(100)
    xs_4, ys_3 = rng_6.multivariate_normal(mean=mean_3, cov=p_3, size=5000).T
    _, axes_3 = plt.subplots(1, 2, figsize=(8, 4), constrained_layout=True)
    axes_3[0].scatter(sigmas_2[:, 0], sigmas_2[:, 1], c="r", s=30)
    plot_common.plot_monte_carlo_mean(
        axes_3, xs_4, ys_3, f_nonlinear_xy, ukf_mean_2, "Unscented Mean"
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Unscented Kalman Filter
    """)


@app.cell
def _(plot_kf_plus, plt, save_figure):
    _, axes_4 = plt.subplots(1, 2, figsize=(8, 4), constrained_layout=True)
    plot_kf_plus.plot_sigmas_compar_param(axes_4, obj="alpha")
    save_figure("sigmas-merwe.png")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Extended Kalman Filter
    """)


@app.cell
def _(plot_kf_plus, plt, save_figure):
    _, ax_6 = plt.subplots(figsize=(6, 3))
    plot_kf_plus.show_linearization(ax_6, tan_x=1.5)
    save_figure("efk-linearization.png")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Comparison
    """)


@app.cell
def _(np, plot_kf_plus, plt, save_figure):
    rng_7 = np.random.default_rng(23)
    _, axes_5 = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    plot_kf_plus.plot_ekf_vs_mc(axes_5[0], rng=rng_7)
    plot_kf_plus.plot_ukf_vs_mc(axes_5[1], rng=rng_7)
    save_figure("efk-ufk.png")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Ensemble Kalman Filter
    """)


@app.cell
def _(kalman, kalman_enkf, noise, np, plot_common, plt):
    rng_8 = np.random.default_rng(1234)

    def hx_2(x):
        return np.array([x[0]])

    def fx_2(x, dt):
        return np.dot(F, x)

    F = np.array([[1.0, 1.0], [0.0, 1.0]])
    x = np.array([0.0, 1.0])
    P = np.eye(2) * 100.0
    enkf = kalman_enkf.EnsembleKalmanFilter(
        x=x, P=P, dim_z=1, dt=1.0, N=20, hx=hx_2, fx=fx_2, rng=rng_8
    )
    std_noise = 10.0
    enkf.R = enkf.R * std_noise**2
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
    zs_2 = []
    for t in range(100):
        z_2 = t + rng_8.standard_normal() * std_noise
        zs_2.append(z_2)
        enkf.predict()
        enkf.update(np.asarray([z_2]))
        kf.predict()
        kf.update(np.asarray([[z_2]]))
        results.append(enkf.x[0])
        kf_results.append(kf.x[0, 0])
        measurements.append(z_2)
        ps.append(3 * enkf.P[0, 0] ** 0.5)
    results = np.asarray(results)
    ps = np.asarray(ps)
    _, ax_7 = plt.subplots(figsize=(8, 4))
    plot_common.plot_zs(ax_7, measurements)
    ax_7.plot(results, label="EnKF")
    ax_7.plot(kf_results, label="KF", c="b", lw=2)
    ax_7.plot(results - ps, c="k", linestyle=":", lw=1, label="1$\\sigma$")
    ax_7.plot(results + ps, c="k", linestyle=":", lw=1)
    ax_7.fill_between(range(100), results - ps, results + ps, facecolor="y", alpha=0.3)
    ax_7.legend()


if __name__ == "__main__":
    app.run()
