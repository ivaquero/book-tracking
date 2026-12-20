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
    from plots.plot_gh import plot_gh_compar_data, plot_gh_compar_param
    from plots.figures import save_figure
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
    _data_dir = mo.notebook_location().parent / "data"
    heights = pd.read_csv(_data_dir / "heights.csv", header=None).to_numpy().flatten()
    heights
    return (heights,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Predict With Constant Steps
    """)


@app.cell
def _(GFilter, heights, print_steps):
    _init_estimate = 160.0
    _time_step = 1
    _gain_scale = 1
    _gf = GFilter(x0=_init_estimate, dx=_time_step, dt=1, g=_gain_scale)
    _ests, _preds = _gf.batch_filter(heights, save_preds=True)
    print_steps(_ests[:, 0], _preds)


@app.cell
def _(GFilter, heights, np, plot_gh_compar_param, plt, save_figure):
    _rng = np.random.default_rng(7)
    init_estimates = [160] * 2
    _gain_rates = [1, -1]
    _gain_scales = [4.0 / 10] * 2
    _filters = []
    for _x0, _dx, _g in zip(init_estimates, _gain_rates, _gain_scales, strict=True):
        _gf = GFilter(x0=_x0, dx=_dx, dt=1, g=_g)
        _filters.append(_gf)
    _, _axes = plt.subplots(2, 1, figsize=(8, 4), constrained_layout=True)
    plot_gh_compar_param(_axes, heights, filters=_filters, x0s=init_estimates, vary_obj='dx', show_preds=True, combined=False, rng=_rng)
    save_figure('gh-cv.png')
    return (init_estimates,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Predict With Changing Steps
    """)


@app.cell
def _(GHFilter, heights, print_steps):
    _init_estimate = 160.0
    _time_step = 1
    _gain_scale = 1
    height_scale = 4.0 / 10
    _ghf = GHFilter(x0=_init_estimate, dx=_time_step, dt=1, g=_gain_scale, h=height_scale)
    _ests, _preds = _ghf.batch_filter(heights, save_preds=True)
    print_steps(_ests[:, 0], _preds)


@app.cell
def _(GHFilter, heights, init_estimates, np, plot_gh_compar_param, plt):
    _rng = np.random.default_rng(10)
    height = [160.0] * 2
    _gain_rates = [1, -1]
    _gain_scales = [1.0 / 3] * 2
    height_scales = [4.0 / 10] * 2
    _filters = []
    for _x0, _dx, _g, _h in zip(init_estimates, _gain_rates, _gain_scales, height_scales, strict=False):
        _ghf = GHFilter(x0=_x0, dx=_dx, dt=1, g=_g, h=_h)
        _filters.append(_ghf)
    _, _axes = plt.subplots(2, 1, figsize=(8, 4), constrained_layout=True)
    plot_gh_compar_param(_axes, heights, filters=_filters, x0s=init_estimates, vary_obj='dx', show_preds=True, combined=False, rng=_rng)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Varying Noise
    """)


@app.cell
def _(GHFilter, gen_cvca, np, plot_gh_compar_data, plt):
    _rng = np.random.default_rng(12)
    tr1 = gen_cvca(num=100, x0=5.0, vel=2.0, meas_var=100, rng=_rng)
    xs1, zs1 = (tr1.x[:, 0], tr1.z[:, 0])
    tr2 = gen_cvca(num=100, x0=5.0, vel=2.0, meas_var=100 * 2, rng=_rng)
    xs2, zs2 = (tr2.x[:, 0], tr2.z[:, 0])
    _ghf = GHFilter(x0=5.0, dx=2.0, dt=1.0, g=0.2, h=0.02)
    _, _axes = plt.subplots(2, 1, figsize=(8, 4), constrained_layout=True)
    plot_gh_compar_data(_axes, data_ls=[zs1, zs2], filt=_ghf, x0=5.0, show_preds=True)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Varying g
    """)


@app.cell
def _(GHFilter, gen_cvca, np, plot_gh_compar_param, plt, save_figure):
    _rng = np.random.default_rng(14)
    _tr = gen_cvca(num=50, x0=5.0, vel=5.0, meas_var=50, rng=_rng)
    _xs, _zs = (_tr.x[:, 0], _tr.z[:, 0])
    _starts = [0] * 3
    _dxs = [1] * 3
    _gs = [0.1, 0.4, 0.8]
    _hs = [0.01] * 3
    _filters = []
    for _x0, _dx, _g, _h in zip(_starts, _dxs, _gs, _hs, strict=False):
        _ghf = GHFilter(x0=_x0, dx=_dx, dt=1, g=_g, h=_h)
        _filters.append(_ghf)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_gh_compar_param(_ax, data=_zs, filters=_filters, x0s=_starts, vary_obj='g', rng=_rng)
    save_figure('gh-g.png')


@app.cell
def _(GHFilter, np, plot_gh_compar_param, plt, save_figure):
    _rng = np.random.default_rng(15)
    _zs = [5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
    _zs.extend((14 for _ in range(50)))
    _zs = np.array(_zs)
    _starts = [4] * 3
    _dxs = [1] * 3
    _gs = [0.1, 0.4, 0.8]
    _hs = [0.01] * 3
    _filters = []
    for _x0, _dx, _g, _h in zip(_starts, _dxs, _gs, _hs, strict=False):
        _ghf = GHFilter(x0=_x0, dx=_dx, dt=1, g=_g, h=_h)
        _filters.append(_ghf)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_gh_compar_param(_ax, data=_zs, filters=_filters, x0s=_starts, vary_obj='g', rng=_rng)
    save_figure('gh-g.png')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Varying h
    """)


@app.cell
def _(GHFilter, np, plot_gh_compar_param, plt, save_figure):
    _rng = np.random.default_rng(17)
    _zs = np.linspace(0, 10, 50)
    _starts = [0] * 3
    _dxs = [2] * 3
    _gs = [0.2] * 3
    _hs = [0.05, 0.1, 0.2]
    _filters = []
    for _x0, _dx, _g, _h in zip(_starts, _dxs, _gs, _hs, strict=False):
        _ghf = GHFilter(x0=_x0, dx=_dx, dt=1, g=_g, h=_h)
        _filters.append(_ghf)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_gh_compar_param(_ax, data=_zs, filters=_filters, x0s=_starts, vary_obj='h', rng=_rng)
    save_figure('gh-h.png')


@app.cell
def _(mo, pd):
    _data_dir = mo.notebook_location().parent / "data"
    data = pd.read_csv(_data_dir / "demo.csv", header=None).to_numpy().flatten()
    data
    return (data,)


@app.cell
def _(GHFilter, data, np, plot_gh_compar_param, plt, save_figure):
    _rng = np.random.default_rng(19)
    _starts = [4] * 4
    _dxs = [1] * 4
    _gs = [0.1, 1, 2, 0.01]
    _hs = [2, 1, 0.1, 0.01]
    _filters = []
    for _x0, _dx, _g, _h in zip(_starts, _dxs, _gs, _hs, strict=False):
        _ghf = GHFilter(x0=_x0, dx=_dx, dt=1, g=_g, h=_h)
        _filters.append(_ghf)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_gh_compar_param(_ax, data=data, filters=_filters, x0s=_starts, vary_obj='gh', rng=_rng)
    save_figure('gh-gh.png')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Dependent Data
    """)


@app.cell
def _(GHFilter, gen_cvca, np, plot_gh_compar_param, plt):
    _rng = np.random.default_rng(21)
    _x0 = 23 * 1000
    _dx = 15
    _tr = gen_cvca(num=100, x0=_x0, vel=_dx, dt=1.0, meas_var=500, rng=_rng)
    _xs, _zs = (_tr.x[:, 0], _tr.z[:, 0])
    _starts = [_x0] * 3
    _dxs = [_dx] * 3
    _gs = [0.01, 0.2]
    _hs = [0.001, 0.001]
    _filters = []
    for _x0, _dx, _g, _h in zip(_starts, _dxs, _gs, _hs, strict=False):
        _ghf = GHFilter(x0=_x0, dx=_dx, dt=1, g=_g, h=_h)
        _filters.append(_ghf)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_gh_compar_param(_ax, data=_zs, filters=_filters, x0s=_starts, vary_obj='gh', rng=_rng)


@app.cell
def _(GHFilter, gen_cvca, np, plot_gh_compar_param, plt):
    _rng = np.random.default_rng(22)
    _x0 = 23 * 1000
    _dx = 15
    _tr = gen_cvca(num=100, x0=_x0, vel=_dx, acc=0.2, dt=1.0, meas_var=500, rng=_rng)
    x, _zs = (_tr.x[:, 0], _tr.z[:, 0])
    _starts = [_x0] * 3
    _dxs = [_dx] * 3
    _gs = [0.01, 0.2, 0.01]
    _hs = [0.001, 0.001, 0.01]
    _filters = []
    for _x0, _dx, _g, _h in zip(_starts, _dxs, _gs, _hs, strict=False):
        _ghf = GHFilter(x0=_x0, dx=_dx, dt=1, g=_g, h=_h)
        _filters.append(_ghf)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_gh_compar_param(_ax, data=_zs, filters=_filters, x0s=_starts, vary_obj='gh', rng=_rng)


if __name__ == "__main__":
    app.run()
