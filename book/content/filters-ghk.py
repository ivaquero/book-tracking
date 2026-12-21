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
    # Filters with Constant Gains
    """)


@app.cell
def _():
    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd

    return np, pd, plt


@app.cell
def _():
    from filters.ghk import GFilter, GHFilter, print_steps
    from plots.figures import save_figure
    from plots.plot_gh import plot_gh_compar_data, plot_gh_compar_param
    from simulators.datagen import gen_cvca

    return (
        GFilter,
        GHFilter,
        gen_cvca,
        plot_gh_compar_data,
        plot_gh_compar_param,
        print_steps,
        save_figure,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## g-h Filter
    """)


@app.cell
def _(mo, pd):
    # Resolve data relative to the notebook, not the process working directory.
    data_dir_1 = mo.notebook_location().parent / "data"
    heights = pd.read_csv(data_dir_1 / "heights.csv", header=None).to_numpy().flatten()
    heights
    return (heights,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Predict With Constant Steps
    """)


@app.cell
def _(GFilter, heights, print_steps):
    init_estimate_1 = 160.0
    time_step_1 = 1
    gain_scale_1 = 1
    gf_1 = GFilter(x0=init_estimate_1, dx=time_step_1, dt=1, g=gain_scale_1)
    ests_1, preds_1 = gf_1.batch_filter(heights, save_preds=True)
    print_steps(ests_1[:, 0], preds_1)


@app.cell
def _(GFilter, heights, np, plot_gh_compar_param, plt, save_figure):
    rng_1 = np.random.default_rng(7)
    init_estimates = [160] * 2
    gain_rates_1 = [1, -1]
    gain_scales_1 = [4.0 / 10] * 2
    filters_1 = []
    for x0_1, dx_1, g_1 in zip(
        init_estimates, gain_rates_1, gain_scales_1, strict=True
    ):
        gf_2 = GFilter(x0=x0_1, dx=dx_1, dt=1, g=g_1)
        filters_1.append(gf_2)
    _, axes_1 = plt.subplots(2, 1, figsize=(8, 4), constrained_layout=True)
    plot_gh_compar_param(
        axes_1,
        heights,
        filters=filters_1,
        x0s=init_estimates,
        vary_obj="dx",
        show_preds=True,
        combined=False,
        rng=rng_1,
    )
    save_figure("gh-cv.png")
    return (init_estimates,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Predict With Changing Steps
    """)


@app.cell
def _(GHFilter, heights, print_steps):
    init_estimate_2 = 160.0
    time_step_2 = 1
    gain_scale_2 = 1
    height_scale = 4.0 / 10
    ghf_1 = GHFilter(
        x0=init_estimate_2, dx=time_step_2, dt=1, g=gain_scale_2, h=height_scale
    )
    ests_2, preds_2 = ghf_1.batch_filter(heights, save_preds=True)
    print_steps(ests_2[:, 0], preds_2)


@app.cell
def _(GHFilter, heights, init_estimates, np, plot_gh_compar_param, plt):
    rng_2 = np.random.default_rng(10)
    gain_rates_2 = [1, -1]
    gain_scales_2 = [1.0 / 3] * 2
    height_scales = [4.0 / 10] * 2
    filters_2 = []
    for x0_2, dx_2, g_2, h_1 in zip(
        init_estimates, gain_rates_2, gain_scales_2, height_scales, strict=False
    ):
        ghf_2 = GHFilter(x0=x0_2, dx=dx_2, dt=1, g=g_2, h=h_1)
        filters_2.append(ghf_2)
    _, axes_2 = plt.subplots(2, 1, figsize=(8, 4), constrained_layout=True)
    plot_gh_compar_param(
        axes_2,
        heights,
        filters=filters_2,
        x0s=init_estimates,
        vary_obj="dx",
        show_preds=True,
        combined=False,
        rng=rng_2,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Varying Noise
    """)


@app.cell
def _(GHFilter, gen_cvca, np, plot_gh_compar_data, plt):
    rng_3 = np.random.default_rng(12)
    tr1 = gen_cvca(num=100, x0=5.0, vel=2.0, meas_var=100, rng=rng_3)
    zs1 = tr1.z[:, 0]
    tr2 = gen_cvca(num=100, x0=5.0, vel=2.0, meas_var=100 * 2, rng=rng_3)
    zs2 = tr2.z[:, 0]
    ghf_3 = GHFilter(x0=5.0, dx=2.0, dt=1.0, g=0.2, h=0.02)
    _, axes_3 = plt.subplots(2, 1, figsize=(8, 4), constrained_layout=True)
    plot_gh_compar_data(axes_3, data_ls=[zs1, zs2], filt=ghf_3, x0=5.0, show_preds=True)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Varying g
    """)


@app.cell
def _(GHFilter, gen_cvca, np, plot_gh_compar_param, plt, save_figure):
    rng_4 = np.random.default_rng(14)
    tr_1 = gen_cvca(num=50, x0=5.0, vel=5.0, meas_var=50, rng=rng_4)
    zs_1 = tr_1.z[:, 0]
    starts_1 = [0] * 3
    dxs_1 = [1] * 3
    gs_1 = [0.1, 0.4, 0.8]
    hs_1 = [0.01] * 3
    filters_3 = []
    for x0_3, dx_3, g_3, h_2 in zip(starts_1, dxs_1, gs_1, hs_1, strict=False):
        ghf_4 = GHFilter(x0=x0_3, dx=dx_3, dt=1, g=g_3, h=h_2)
        filters_3.append(ghf_4)
    _, ax_1 = plt.subplots(figsize=(8, 4))
    plot_gh_compar_param(
        ax_1, data=zs_1, filters=filters_3, x0s=starts_1, vary_obj="g", rng=rng_4
    )
    save_figure("gh-g.png")


@app.cell
def _(GHFilter, np, plot_gh_compar_param, plt, save_figure):
    rng_5 = np.random.default_rng(15)
    zs_2 = [5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
    zs_2.extend(14 for _ in range(50))
    zs_2 = np.array(zs_2)
    starts_2 = [4] * 3
    dxs_2 = [1] * 3
    gs_2 = [0.1, 0.4, 0.8]
    hs_2 = [0.01] * 3
    filters_4 = []
    for x0_4, dx_4, g_4, h_3 in zip(starts_2, dxs_2, gs_2, hs_2, strict=False):
        ghf_5 = GHFilter(x0=x0_4, dx=dx_4, dt=1, g=g_4, h=h_3)
        filters_4.append(ghf_5)
    _, ax_2 = plt.subplots(figsize=(8, 4))
    plot_gh_compar_param(
        ax_2, data=zs_2, filters=filters_4, x0s=starts_2, vary_obj="g", rng=rng_5
    )
    save_figure("gh-g.png")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Varying h
    """)


@app.cell
def _(GHFilter, np, plot_gh_compar_param, plt, save_figure):
    rng_6 = np.random.default_rng(17)
    zs_3 = np.linspace(0, 10, 50)
    starts_3 = [0] * 3
    dxs_3 = [2] * 3
    gs_3 = [0.2] * 3
    hs_3 = [0.05, 0.1, 0.2]
    filters_5 = []
    for x0_5, dx_5, g_5, h_4 in zip(starts_3, dxs_3, gs_3, hs_3, strict=False):
        ghf_6 = GHFilter(x0=x0_5, dx=dx_5, dt=1, g=g_5, h=h_4)
        filters_5.append(ghf_6)
    _, ax_3 = plt.subplots(figsize=(8, 4))
    plot_gh_compar_param(
        ax_3, data=zs_3, filters=filters_5, x0s=starts_3, vary_obj="h", rng=rng_6
    )
    save_figure("gh-h.png")


@app.cell
def _(mo, pd):
    data_dir_2 = mo.notebook_location().parent / "data"
    data = pd.read_csv(data_dir_2 / "demo.csv", header=None).to_numpy().flatten()
    data
    return (data,)


@app.cell
def _(GHFilter, data, np, plot_gh_compar_param, plt, save_figure):
    rng_7 = np.random.default_rng(19)
    starts_4 = [4] * 4
    dxs_4 = [1] * 4
    gs_4 = [0.1, 1, 2, 0.01]
    hs_4 = [2, 1, 0.1, 0.01]
    filters_6 = []
    for x0_6, dx_6, g_6, h_5 in zip(starts_4, dxs_4, gs_4, hs_4, strict=False):
        ghf_7 = GHFilter(x0=x0_6, dx=dx_6, dt=1, g=g_6, h=h_5)
        filters_6.append(ghf_7)
    _, ax_4 = plt.subplots(figsize=(8, 4))
    plot_gh_compar_param(
        ax_4, data=data, filters=filters_6, x0s=starts_4, vary_obj="gh", rng=rng_7
    )
    save_figure("gh-gh.png")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Dependent Data
    """)


@app.cell
def _(GHFilter, gen_cvca, np, plot_gh_compar_param, plt):
    rng_8 = np.random.default_rng(21)
    x0_7 = 23 * 1000
    dx_7 = 15
    tr_2 = gen_cvca(num=100, x0=x0_7, vel=dx_7, dt=1.0, meas_var=500, rng=rng_8)
    zs_4 = tr_2.z[:, 0]
    starts_5 = [x0_7] * 3
    dxs_5 = [dx_7] * 3
    gs_5 = [0.01, 0.2]
    hs_5 = [0.001, 0.001]
    filters_7 = []
    for x0_7, dx_7, g_7, h_6 in zip(starts_5, dxs_5, gs_5, hs_5, strict=False):
        ghf_8 = GHFilter(x0=x0_7, dx=dx_7, dt=1, g=g_7, h=h_6)
        filters_7.append(ghf_8)
    _, ax_5 = plt.subplots(figsize=(8, 4))
    plot_gh_compar_param(
        ax_5, data=zs_4, filters=filters_7, x0s=starts_5, vary_obj="gh", rng=rng_8
    )


@app.cell
def _(GHFilter, gen_cvca, np, plot_gh_compar_param, plt):
    rng_9 = np.random.default_rng(22)
    x0_8 = 23 * 1000
    dx_8 = 15
    tr_3 = gen_cvca(
        num=100, x0=x0_8, vel=dx_8, acc=0.2, dt=1.0, meas_var=500, rng=rng_9
    )
    zs_5 = tr_3.z[:, 0]
    starts_6 = [x0_8] * 3
    dxs_6 = [dx_8] * 3
    gs_6 = [0.01, 0.2, 0.01]
    hs_6 = [0.001, 0.001, 0.01]
    filters_8 = []
    for x0_8, dx_8, g_8, h_7 in zip(starts_6, dxs_6, gs_6, hs_6, strict=False):
        ghf_9 = GHFilter(x0=x0_8, dx=dx_8, dt=1, g=g_8, h=h_7)
        filters_8.append(ghf_9)
    _, ax_6 = plt.subplots(figsize=(8, 4))
    plot_gh_compar_param(
        ax_6, data=zs_5, filters=filters_8, x0s=starts_6, vary_obj="gh", rng=rng_9
    )


if __name__ == "__main__":
    app.run()
