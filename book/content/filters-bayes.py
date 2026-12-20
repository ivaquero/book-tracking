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
    # Bayes Filter
    """)


@app.cell
def _():
    import numpy as np

    return (np,)


@app.cell
def _():
    from filters import bayes
    from plots import plot_bayes

    return bayes, plot_bayes


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Discrete Bayes Filter
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Belief vs. Prior
    """)


@app.cell
def _(bayes, plot_bayes):
    _belief = [0, 0, 0.4, 0.6, 0, 0, 0, 0, 0, 0]
    _prior = bayes.prior_with_jitter(_belief, 2, 0.8, 0.1, 0.1)
    plot_bayes.plot_belief_prior(_belief, _prior, ylim=(0, 0.6))


@app.cell
def _(bayes, plot_bayes):
    _belief = [0.05, 0.05, 0.05, 0.05, 0.55, 0.05, 0.05, 0.05, 0.05, 0.05]
    _prior = bayes.prior_by_convol(_belief, offset=1, kernel=[0.1, 0.8, 0.1])
    plot_bayes.plot_belief_prior(_belief, _prior, ylim=(0, 0.6))


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Prior vs. Posterior
    """)


@app.cell
def _(bayes, np, plot_bayes):
    data = np.array([1, 1, 0, 0, 0, 0, 0, 0, 1, 0])
    _prior = np.array([0.1] * 10)
    _likelihood = bayes.likelihood(data, z=1, z_prob=0.75)
    posterior = bayes.posterior(_likelihood, _prior)
    plot_bayes.plot_prior_posterior(_prior, posterior, ylim=(0, 0.6))
    return data, posterior


@app.cell
def _(bayes, data, plot_bayes, posterior):
    kernel = (0.1, 0.8, 0.1)
    _prior = bayes.prior_by_convol(posterior, 1, kernel)
    _likelihood = bayes.likelihood(data, z=1, z_prob=0.75)
    posterior_1 = bayes.posterior(_likelihood, _prior)
    plot_bayes.plot_prior_posterior(_prior, posterior_1, ylim=(0, 0.6))
    return kernel, posterior_1


@app.cell
def _(bayes, data, kernel, plot_bayes, posterior_1):
    _prior = bayes.prior_by_convol(posterior_1, 1, kernel)
    _likelihood = bayes.likelihood(data, z=0, z_prob=0.75)
    posterior_2 = bayes.posterior(_likelihood, _prior)
    plot_bayes.plot_prior_posterior(_prior, posterior_2, ylim=(0, 0.6))
    return (posterior_2,)


@app.cell
def _(bayes, data, kernel, plot_bayes, posterior_2):
    _prior = bayes.prior_by_convol(posterior_2, 1, kernel)
    _likelihood = bayes.likelihood(data, z=0, z_prob=0.75)
    posterior_3 = bayes.posterior(_likelihood, _prior)
    plot_bayes.plot_prior_posterior(_prior, posterior_3, ylim=(0, 0.6))


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Simulation
    """)


if __name__ == "__main__":
    app.run()
