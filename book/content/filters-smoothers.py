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
    # Smoothers
    """)


@app.cell
def _():
    import matplotlib.pyplot as plt
    import numpy as np

    return np, plt


@app.cell
def _():
    from filters import kalman, smoothers
    from plots import plot_smoother
    from plots.figures import save_figure

    return kalman, plot_smoother, save_figure, smoothers


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Fixed-Interval Smoothing
    """)


@app.cell
def _(np, plot_smoother, plt, save_figure):
    rng_1 = np.random.default_rng(4)
    _, ax_1 = plt.subplots(figsize=(8, 4))
    plot_smoother.plot_rts(ax_1, 7.0, rng=rng_1)
    save_figure("smoother-rts.png")


@app.cell
def _(np, plot_smoother, plt):
    rng_2 = np.random.default_rng(5)
    _, ax_2 = plt.subplots(figsize=(8, 4))
    plot_smoother.plot_rts(ax_2, 1.0, rng=rng_2)


@app.cell
def _(np, plot_smoother, plt):
    rng_3 = np.random.default_rng(6)
    _, ax_3 = plt.subplots(figsize=(8, 4))
    plot_smoother.plot_rts(ax_3, R=7.0, Q=0.1, rng=rng_3)


@app.cell
def _(np, plot_smoother, plt):
    rng_4 = np.random.default_rng(7)
    _, ax_4 = plt.subplots(figsize=(8, 4))
    plot_smoother.plot_rts(ax_4, 7.0, show_velocity=True, rng=rng_4)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Fixed-Lag Smoothing
    """)


@app.cell
def _(kalman, np, plt, save_figure, smoothers):
    rng_5 = np.random.default_rng(9)
    fls = smoothers.FixedLagSmoother(dim_x=2, dim_z=1, N=8)
    fls.x = np.array([0.0, 0.5])
    fls.F = np.array([[1.0, 1.0], [0.0, 1.0]])
    fls.H = np.array([[1.0, 0.0]])
    fls.P *= 200
    fls.R *= 5.0
    fls.Q *= 0.001
    kf = kalman.KalmanFilter(dim_x=2, dim_z=1)
    kf.x = np.array([0.0, 0.5])
    kf.F = np.array([[1.0, 1.0], [0.0, 1.0]])
    kf.H = np.array([[1.0, 0.0]])
    kf.P *= 200
    kf.R *= 5.0
    kf.Q *= 0.001
    nom = np.array([t / 2.0 for t in range(40)])
    zs = np.array([t + rng_5.standard_normal() * 5.1 for t in nom])  # size of lag
    for z in zs:
        fls.smooth(z)
    kf_x, _, _, _ = kf.batch_filter(zs)
    x_smooth = np.array(fls.xSmooth)[:, 0]
    fls_res = np.abs(x_smooth - nom)
    kf_res = np.abs(kf_x[:, 0] - nom)
    _, ax_5 = plt.subplots(figsize=(8, 4))
    ax_5.plot(zs, "o", alpha=0.5, label="zs")
    ax_5.plot(x_smooth, label="FLS")
    ax_5.plot(kf_x[:, 0], label="KF", ls="--")
    ax_5.legend(loc=4)
    print(f"standard deviation fixed-lag: {np.mean(fls_res):.3f}")
    print(f"standard deviation kalman: {np.mean(kf_res):.3f}")
    save_figure("smoother-fls.png")


if __name__ == "__main__":
    app.run()
