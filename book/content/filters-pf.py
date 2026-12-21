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
    # Particle Filter
    """)


@app.cell
def _():
    import matplotlib.pyplot as plt
    import numpy as np

    return np, plt


@app.cell
def _():
    from plots import plot_pf
    from plots.figures import save_figure
    from simulators import robot

    return plot_pf, robot, save_figure


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Localization
    """)


@app.cell
def _(np, plot_pf, plt, robot):
    _, ax_1 = plt.subplots(figsize=(8, 4))
    run_1 = robot.simulate_robot_pf(num_particles=5000, rng=np.random.default_rng(2))
    plot_pf.plot_robot_pf(ax_1, run_1)
    ax_1.set(xlim=(0, 20), ylim=(0, 20))


@app.cell
def _(np, plot_pf, plt, robot):
    _, ax_2 = plt.subplots(figsize=(8, 4))
    run_2 = robot.simulate_robot_pf(
        num_particles=5000, iters=8, keep_particles=True, rng=np.random.default_rng(2)
    )
    plot_pf.plot_robot_pf(ax_2, run_2, show_particles=True)
    ax_2.set(xlim=(0, 8), ylim=(0, 8))


@app.cell
def _(np, plot_pf, plt, robot):
    _, ax_3 = plt.subplots(figsize=(8, 4))
    run_3 = robot.simulate_robot_pf(
        num_particles=5000,
        keep_particles=True,
        initial_state=(1, 1, np.pi / 4),
        rng=np.random.default_rng(6),
    )
    plot_pf.plot_robot_pf(ax_3, run_3, show_particles=True)
    ax_3.set(xlim=(0, 20), ylim=(0, 20))


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Resampling
    """)


@app.cell
def _(np, plot_pf, save_figure):
    a = [0.1, 0.2, 0.3, 0.4, 0.2, 0.3, 0.1]

    plot_pf.show_resample_multinomial(a, figsize=(6, 1.5), rng=np.random.default_rng(8))

    save_figure("resample_multinomial.png")
    return (a,)


@app.cell
def _(a, np, plot_pf, save_figure):
    rng_1 = np.random.default_rng(9)
    plot_pf.show_resample_residual(a, figsize=(6, 1.5), rng=rng_1)
    save_figure("resample_residual.png")


@app.cell
def _(a, np, plot_pf, save_figure):
    rng_2 = np.random.default_rng(10)
    plot_pf.show_resample_stratified(a, figsize=(6, 1.5), rng=rng_2)
    save_figure("resample_stratified.png")


@app.cell
def _(a, np, plot_pf, save_figure):
    rng_3 = np.random.default_rng(11)
    plot_pf.show_resample_systematic(a, figsize=(6, 1.5), rng=rng_3)
    save_figure("resample_systematic.png")


if __name__ == "__main__":
    app.run()
