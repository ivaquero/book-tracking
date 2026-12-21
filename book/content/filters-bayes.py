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
    belief_1 = [0, 0, 0.4, 0.6, 0, 0, 0, 0, 0, 0]
    prior_1 = bayes.prior_with_jitter(belief_1, 2, 0.8, 0.1, 0.1)
    plot_bayes.plot_belief_prior(belief_1, prior_1, ylim=(0, 0.6))


@app.cell
def _(bayes, plot_bayes):
    belief_2 = [0.05, 0.05, 0.05, 0.05, 0.55, 0.05, 0.05, 0.05, 0.05, 0.05]
    prior_2 = bayes.prior_by_convol(belief_2, offset=1, kernel=[0.1, 0.8, 0.1])
    plot_bayes.plot_belief_prior(belief_2, prior_2, ylim=(0, 0.6))


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Prior vs. Posterior
    """)


@app.cell
def _(bayes, np, plot_bayes):
    data = np.array([1, 1, 0, 0, 0, 0, 0, 0, 1, 0])
    prior_3 = np.array([0.1] * 10)
    likelihood_1 = bayes.likelihood(data, z=1, z_prob=0.75)
    posterior = bayes.posterior(likelihood_1, prior_3)
    plot_bayes.plot_prior_posterior(prior_3, posterior, ylim=(0, 0.6))
    return data, posterior


@app.cell
def _(bayes, data, plot_bayes, posterior):
    kernel = (0.1, 0.8, 0.1)
    prior_4 = bayes.prior_by_convol(posterior, 1, kernel)
    likelihood_2 = bayes.likelihood(data, z=1, z_prob=0.75)
    posterior_1 = bayes.posterior(likelihood_2, prior_4)
    plot_bayes.plot_prior_posterior(prior_4, posterior_1, ylim=(0, 0.6))
    return kernel, posterior_1


@app.cell
def _(bayes, data, kernel, plot_bayes, posterior_1):
    prior_5 = bayes.prior_by_convol(posterior_1, 1, kernel)
    likelihood_3 = bayes.likelihood(data, z=0, z_prob=0.75)
    posterior_2 = bayes.posterior(likelihood_3, prior_5)
    plot_bayes.plot_prior_posterior(prior_5, posterior_2, ylim=(0, 0.6))
    return (posterior_2,)


@app.cell
def _(bayes, data, kernel, plot_bayes, posterior_2):
    prior_6 = bayes.prior_by_convol(posterior_2, 1, kernel)
    likelihood_4 = bayes.likelihood(data, z=0, z_prob=0.75)
    posterior_3 = bayes.posterior(likelihood_4, prior_6)
    plot_bayes.plot_prior_posterior(prior_6, posterior_3, ylim=(0, 0.6))


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Simulation
    """)


if __name__ == "__main__":
    app.run()
