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
    xs_1 = np.arange(5, 15, 0.1)
    _, ax_1 = plt.subplots(figsize=(6, 4))
    plot_bayes.plot_gaussian_product(ax_1, xs_1, z1, z2)
    save_figure("gaussian-prod.png")


@app.cell
def _(bayes, linear, np, stats):
    rng_1 = np.random.default_rng(13)
    Q_1 = 1.0
    R_1 = 2.0
    velocity = 1
    dt_1 = 1.0
    model_1 = stats.gaussian(velocity * dt_1, np.sqrt(Q_1))
    x0 = stats.gaussian(0.0, 20.0)
    dog_1 = linear.DogSimulation(
        x0=x0.mean,
        model_mean=model_1.mean,
        vel_var=model_1.sigma**2,
        meas_var=R_1,
        rng=rng_1,
    )
    zs = dog_1.simulate(num=10).z[:, 0]
    bayes.prior_estimate(x0, model_1, zs, R_1, show_steps=True)
    return (x0,)


@app.cell
def _(bayes, linear, np, plot_common, plot_kf, plt, stats, x0):
    rng_2 = np.random.default_rng(6)
    Q_2 = 2.0
    R_2 = 4.5
    model_2 = stats.gaussian(1.0, np.sqrt(Q_2))
    dog_2 = linear.DogSimulation(
        x0=x0.mean, model_mean=model_2.mean, vel_var=Q_2, meas_var=R_2, rng=rng_2
    )
    tr_1 = dog_2.simulate(num=25)
    zs_1 = tr_1.z[:, 0]
    priors_2, xs_3, _ = bayes.prior_estimate(x0, model_2, zs_1, R_2)
    _, ax_2 = plt.subplots(figsize=(8, 4))
    plot_common.plot_zs(ax_2, zs_1)
    plot_common.plot_preds(ax_2, priors_2[:, 0], kind="scatter")
    plot_kf.plot_kf(ax_2, xs_3[:, 0], var=priors_2[:, 1], band_color="orange")


@app.cell
def _(bayes, datagen, np, plot_common, plot_kf, plt, stats, x0):
    rng_3 = np.random.default_rng(7)
    actual_voltage, voltage_std = (16.3, 0.13)
    zs_2 = [
        datagen.add_jitter(actual_voltage, std=voltage_std, rng=rng_3)
        for _ in range(50)
    ]
    Q_3 = 0.05
    R_3 = voltage_std**2
    model_3 = stats.gaussian(0.0, np.sqrt(Q_3))
    _, xs_4, ps_3 = bayes.prior_estimate(x0, model_3, zs_2, R_3)
    xmeans_1, pmeans_1 = (xs_4[:, 0], ps_3[:, 1])
    _, axes_1 = plt.subplots(2, 1, figsize=(8, 5), constrained_layout=True)
    plot_common.plot_zs(axes_1[0], zs_2)
    plot_kf.plot_kf(axes_1[0], xmeans_1, var=pmeans_1)
    axes_1[0].set(xlabel="Step", ylabel="Volts", ylim=(15.5, 17))
    axes_1[0].legend()
    axes_1[1].plot(ps_3[:, 1])
    axes_1[1].set(title="Variance")
    print(f"Variance converges to {pmeans_1[-1]:.3f}")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Incorrect Model Variance
    """)


@app.cell
def _(bayes, linear, np, plot_common, plot_kf, plt, stats):
    rng_4 = np.random.default_rng(42)
    R_4 = 20.0
    Q_4 = 0.01
    model_4 = stats.gaussian(1.0, np.sqrt(Q_4))
    pos_1 = stats.gaussian(0.0, 500.0)
    dog_3 = linear.DogSimulation(
        x0=pos_1.mean, model_mean=1, vel_var=R_4, meas_var=Q_4 * 1000, rng=rng_4
    )
    zs_3 = [dog_3.move_and_sense(acc=0.04) for _ in range(100)]
    _, xs_5, ps_4 = bayes.prior_estimate(pos_1, model_4, zs_3, R_4)
    xmeans_2, pmeans_2 = (xs_5[:, 0], ps_4[:, 1])
    _, ax_3 = plt.subplots(figsize=(8, 4))
    plot_common.plot_zs(ax_3, zs_3)
    plot_kf.plot_kf(ax_3, xmeans_2, var=pmeans_2)
    ax_3.legend()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Bad Initial Estimate
    """)


@app.cell
def _(bayes, linear, np, plot_common, plot_kf, plt, stats):
    rng_5 = np.random.default_rng(11)
    R2 = 5.0**2
    Q2 = 2.0
    model2 = stats.gaussian(1.0, np.sqrt(Q2))
    dog2 = linear.DogSimulation(x0=0, model_mean=1, vel_var=Q2, meas_var=R2, rng=rng_5)
    zs2 = [dog2.move_and_sense() for _ in range(100)]
    pos2 = stats.gaussian(1000.0, 500.0)
    _, xs2, _ = bayes.prior_estimate(pos2, model2, zs2, R2)
    xmeans_3 = xs2[:, 0]
    _, ax_4 = plt.subplots(figsize=(8, 4))
    plot_common.plot_zs(ax_4, zs2)
    plot_kf.plot_kf(ax_4, xmeans_3)
    ax_4.legend()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Large Noise and Bad Initial Estimate
    """)


@app.cell
def _(bayes, linear, np, plot_common, plot_kf, plt, stats):
    rng_6 = np.random.default_rng(130)
    R_ = 30000.0
    Q_ = 2.0
    model_ = stats.gaussian(1.0, np.sqrt(Q_))
    dog_ = linear.DogSimulation(x0=0, model_mean=1, vel_var=Q_, meas_var=R_, rng=rng_6)
    zs_ = [dog_.move_and_sense() for _ in range(1000)]
    pos_ = stats.gaussian(1000.0, 500.0)
    _, xs_, _ = bayes.prior_estimate(pos_, model_, zs_, R_)
    xmeans_4 = xs_[:, 0]
    _, ax_5 = plt.subplots(figsize=(8, 4))
    plot_common.plot_zs(ax_5, zs_)
    plot_kf.plot_kf(ax_5, xmeans_4)
    ax_5.legend()


@app.cell
def _(bayes, linear, np, plot_common, plot_kf, plt, stats):
    rng_7 = np.random.default_rng(140)
    R3 = 30000.0
    Q3 = 2.0
    model3 = stats.gaussian(1.0, np.sqrt(Q3))
    dog3 = linear.DogSimulation(x0=0, model_mean=1, vel_var=Q3, meas_var=R3, rng=rng_7)
    zs3 = [dog3.move_and_sense() for _ in range(1000)]
    pos3 = stats.gaussian(zs3[0], 500.0)
    _, xs3, _ = bayes.prior_estimate(pos3, model3, zs3, R3)
    xmeans_5 = xs3[:, 0]
    _, ax_6 = plt.subplots(figsize=(8, 4))
    plot_common.plot_zs(ax_6, zs3)
    plot_kf.plot_kf(ax_6, xmeans_5)
    ax_6.legend()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Nonlinear Systems
    """)


@app.cell
def _(np, plt, stats):
    rng_8 = np.random.default_rng(16)
    Q_5 = 2.0
    R_5 = 30.0
    pos_2 = stats.gaussian(100.0, 500.0)
    model_5 = stats.gaussian(1.0, np.sqrt(Q_5))
    zs_4, ps_5 = ([], [])
    for i in range(100):
        pos_2 = stats.gaussian_sum(pos_2, model_5)
        z = np.sin(i / 3.0) * 2 + rng_8.standard_normal() * 1.2
        likelihood = stats.gaussian(z, np.sqrt(R_5))
        pos_2 = stats.gaussian_product(pos_2, likelihood)
        zs_4.append(z)
        ps_5.append(pos_2.mean)
    _, ax_7 = plt.subplots(figsize=(8, 4))
    ax_7.plot(zs_4, c="r", linestyle="--", label="Measured")
    ax_7.plot(ps_5, c="#004080", label="Filter")
    ax_7.legend()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Multi Dimension
    """)


@app.cell
def _(const_vel):
    dt_2 = 0.1
    const_vel.constant_velocity_filter_2d(P=500, R=5, Q=0.1, dt=dt_2)


@app.cell
def _(const_vel, datagen, np, plot_kf, plt):
    rng_9 = np.random.default_rng(19)

    def run(zs, x0=(0.0, 0.0), P=500, R=0, Q=0, dt=1.0, **kwargs):
        kf = const_vel.constant_velocity_filter_2d(R=R, P=P, Q=Q, x=x0, dt=dt)
        xs, cov = ([], [])
        for z in zs:
            kf.predict()
            kf.update(z)
            xs.append(kf.x)
            cov.append(kf.P)
        return (np.array(xs), np.array(cov))

    R_6 = 10
    Q_6 = 0.01
    tr_2 = datagen.gen_jittered_vel(
        x0=0, vel=1, num=50, meas_var=R_6, vel_var=Q_6, rng=rng_9
    )
    track, zs_5 = (tr_2.x[:, 0], tr_2.z[:, 0])
    _, ax_8 = plt.subplots(figsize=(8, 4))
    P = np.diag([500.0, 49.0])
    Ms_1, Ps_1 = run(zs_5, count=50, R=10, Q=0.01, P=P)
    plot_kf.plot_kf_with_cov(ax_8, Ms_1[:, 0], Ps_1, track, zs_5)
    return (run,)


@app.cell
def _(datagen, np, plot_kf, plt, run):
    rng_10 = np.random.default_rng(20)
    R_7 = 10
    Q_7 = 0.01
    P_1 = np.diag([500, 49])
    R_7 = np.array([[R_7]])
    tr_3 = datagen.gen_jittered_vel(
        x0=0, vel=1, num=50, meas_var=R_7[0, 0], vel_var=Q_7, rng=rng_10
    )
    track_1, zs_6 = (tr_3.x[:, 0], tr_3.z[:, 0])
    Ms_2, Ps_2 = run(zs_6, count=50, R=R_7, Q=Q_7, P=P_1)
    _, ax_9 = plt.subplots(figsize=(8, 4))
    plot_kf.plot_kf_with_cov(ax_9, Ms_2[:, 0], Ps_2, track_1, zs_6)
    return (P_1,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Varying Q
    """)


@app.cell
def _(P_1, datagen, np, plot_kf, plt, run, save_figure):
    rng_11 = np.random.default_rng(22)
    tr_4 = datagen.gen_jittered_vel(
        x0=0, vel=1, num=50, meas_var=225, vel_var=0.02, rng=rng_11
    )
    track_2, zs_7 = (tr_4.x[:, 0], tr_4.z[:, 0])
    Rs_1 = [225, 225]
    Qs_1 = [200, 0.02]
    _, axes_2 = plt.subplots(2, 1, figsize=(8, 6), constrained_layout=True)
    for R_8, Q_8, ax_10 in zip(Rs_1, Qs_1, axes_2.flatten(), strict=False):
        Ms_3, Ps_3 = run(track=track_2, zs=zs_7, R=R_8, Q=Q_8, P=P_1)
        plot_kf.plot_kf_with_cov(
            ax_10,
            Ms_3[:, 0],
            Ps_3,
            track_2,
            zs_7,
            title=f"R = {R_8} $m^2$, Q = {Q_8} $m^2$",
        )
    save_figure("kalman-q.png")
    return track_2, zs_7


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Varying P
    """)


@app.cell
def _(np, plot_kf, plt, run, save_figure, track_2, zs_7):
    R_9 = 27.5
    Q_9 = 0.02
    Ps_4 = [100, 0.01]
    _, axes_3 = plt.subplots(2, 1, figsize=(8, 6), constrained_layout=True)
    for P_2, ax_11 in zip(Ps_4, axes_3.flatten(), strict=False):
        Ms_4, Ps_4 = run(
            track=track_2, zs=zs_7, R=R_9, Q=Q_9, P=P_2, x0=np.array([100.0, 0.0])
        )
        plot_kf.plot_kf_with_cov(
            ax_11,
            Ms_4[:, 0],
            Ps_4,
            track_2,
            zs_7,
            title=f"R = {R_9}, Q = {Q_9}, P = {P_2}",
        )
    save_figure("kalman-p.png")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Varying R
    """)


@app.cell
def _(datagen, np, plot_common, plt, run, save_figure):
    rng_12 = np.random.default_rng(26)
    Rs_2 = [1, 0.01]
    Qs_2 = [0.1, 0.1]
    P_3 = 20
    num = 20
    _, axes_4 = plt.subplots(1, 2, figsize=(8, 4), constrained_layout=True)
    for R_10, Q_10, ax_12 in zip(Rs_2, Qs_2, axes_4.flatten(), strict=True):
        tr_5 = datagen.gen_jittered_vel(
            x0=0, vel=1, num=num, meas_var=R_10, vel_var=Q_10, rng=rng_12
        )
        track_3, zs_8 = (tr_5.x[:, 0], tr_5.z[:, 0])
        Ms_5, Ps_5 = run(
            track=track_3, zs=zs_8, R=R_10, Q=Q_10, P=P_3, x0=np.array([0.0, 0.0])
        )
        p = plot_common.plot_track_ellipses(
            ax_12, Ms_5[:, 0], Ps_5, title=f"R = {R_10}"
        )
        ax_12.legend(
            handles=None,
            labels=[f"$σ^2_{{pos}} = ${p[0, 0]:.2f}, $σ^2_{{vel}} = ${p[1, 1]:.2f}"],
        )
    save_figure("kalman-r.png")


if __name__ == "__main__":
    app.run()
