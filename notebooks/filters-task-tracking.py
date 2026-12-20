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
    # Tracking Tasks
    """)


@app.cell
def _():
    import math

    import matplotlib.pyplot as plt
    import numpy as np

    return math, np, plt


@app.cell
def _():
    from filters import kalman, kalman_ekf, kalman_ukf, robot_ekf, sigma_points
    from models import const_acc, const_vel, noise
    from plots import plot_common, plot_radar
    from plots.figures import save_figure
    from simulators import radar, robot, trajectory

    return (
        const_acc,
        const_vel,
        kalman,
        kalman_ekf,
        kalman_ukf,
        noise,
        plot_common,
        plot_radar,
        radar,
        robot,
        robot_ekf,
        save_figure,
        sigma_points,
        trajectory,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Tracking a Ball
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### No friction
    """)


@app.cell
def _(np, plt, trajectory):
    def test_ball_vacuum(noise, ax, rng=None):
        y = 15
        x = 0
        ball = trajectory.BallTrajectory2D(x0=x, y0=y, launch_angle_deg=60.0, speed=100.0, meas_std=noise, rng=rng)
        t = 0
        dt = 0.25
        while y >= 0:
            x, y = ball.step(dt=dt)
            t = t + dt
            if y >= 0:
                ax.scatter(x, y, color='r', marker='.', s=75, alpha=0.5)
    _, _ax = plt.subplots(figsize=(8, 4))
    test_ball_vacuum([1, 1], _ax, rng=np.random.default_rng(5))


@app.cell
def _(const_vel, kalman, math, np):
    def ball_kf(x, y, omega, v0, dt, r=0.5, q=0.0):
        kf = kalman.KalmanFilter(dim_x=4, dim_z=2, dim_u=1)
        kf.F = const_vel.constant_velocity_transition_matrix(4, dt)
        kf.H = np.array([[1.0, 0.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]])
        kf.G = np.array([[0.0, 0.0, 0.0, dt]]).T
        kf.R = kf.R * r
        kf.Q = kf.Q * q
        omega = math.radians(omega)
        vx = math.cos(omega) * v0
        vy = math.sin(omega) * v0
        kf.x = np.array([[x, vx, y, vy]]).T
        return kf

    return (ball_kf,)


@app.cell
def _(ball_kf, np, plt, trajectory):
    def track_ball_vacuum(dt, ax, rng=None):
        global kf
        x, y = (0.0, 1.0)
        theta = 35.0
        v0 = 80.0
        g = np.array([[-9.8]])
        ball = trajectory.BallTrajectory2D(x0=x, y0=y, launch_angle_deg=theta, speed=v0, meas_std=(0.2, 0.2), rng=rng)
        kf = ball_kf(x, y, theta, v0, dt)
        t = 0
        xs, ys = ([], [])
        while kf.x[2] > 0:
            t = t + dt
            x, y = ball.step(dt=dt)
            z = np.array([[x, y]]).T
            kf.update(z)
            xs.append(kf.x[0])
            ys.append(kf.x[2])
            kf.predict(u=g)
            p1 = ax.scatter(x, y, color='r', marker='.', s=75, alpha=0.5)
        p2, = ax.plot(xs, ys, lw=2)
        ax.legend([p2, p1], ['Kalman filter', 'Measurements'])
    _, _ax = plt.subplots(figsize=(8, 4))
    track_ball_vacuum(dt=1.0 / 10, ax=_ax, rng=np.random.default_rng(7))


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### With friction
    """)


@app.cell
def _(math, np, plt, save_figure):
    def mph_to_mps(x):
        return x * 0.447

    def drag_force(velocity):
        """Returns the force on a baseball due to air drag at the specified velocity. Units are SI"""
        return velocity * (0.0039 + 0.0058 / (1.0 + math.exp((velocity - 35.0) / 5.0)))
    _v = mph_to_mps(110.0)
    _x, _y = (0.0, 1.0)
    dt = 0.1
    theta = math.radians(35)

    def solve(x, y, vel, v_wind, launch_angle):
        xs = []
        ys = []
        v_x = vel * math.cos(launch_angle)
        v_y = vel * math.sin(launch_angle)
        while y >= 0:
            x = x + v_x * dt
            y = y + v_y * dt
            velocity = np.sqrt((v_x - v_wind) ** 2 + v_y ** 2)
            F = drag_force(velocity)
            v_x = v_x - F * (v_x - v_wind) * dt
            v_y = v_y - 9.8 * dt - F * v_y * dt
            xs.append(x)
            ys.append(y)
        return (xs, ys)
    _x, _y = solve(x=0, y=1, vel=_v, v_wind=0, launch_angle=theta)
    _, _ax = plt.subplots(figsize=(8, 4))
    _ax.scatter(_x, _y, color='blue', label='no wind')
    wind = mph_to_mps(10)
    _x, _y = solve(x=0, y=1, vel=_v, v_wind=wind, launch_angle=theta)
    _ax.scatter(_x, _y, color='green', marker='v', label='10mph wind')
    _ax.legend()
    save_figure('trk-parabola.png')


@app.cell
def _(ball_kf, np, plt, trajectory):
    _x, _y = (0, 1.0)
    θ = 35.0
    v0 = 50.0
    dt_1 = 1 / 10.0
    g = np.array([[-9.8]])
    _rng = np.random.default_rng(10)
    ball = trajectory.BaseballPath(x0=_x, y0=_y, launch_angle_deg=θ, speed=v0, meas_std=(0.3, 0.3), rng=_rng)
    f1 = ball_kf(_x, _y, θ, v0, dt_1, r=1.0)
    f2 = ball_kf(_x, _y, θ, v0, dt_1, r=10.0)
    _t = 0
    _xs, _ys = ([], [])
    xs2, ys2 = ([], [])
    _, _ax = plt.subplots(figsize=(8, 4))
    while f1.x[2] > 0:
        _t = _t + dt_1
        _x, _y = ball.update(dt=dt_1)
        _z = np.array([[_x, _y]]).T
        f1.update(_z)
        f2.update(_z)
        _xs.append(f1.x[0])
        _ys.append(f1.x[2])
        xs2.append(f2.x[0])
        ys2.append(f2.x[2])
        f1.predict(u=g)
        f2.predict(u=g)
        p1 = _ax.scatter(_x, _y, color='r', marker='.', s=75, alpha=0.5)
    p2, = _ax.plot(_xs, _ys, lw=2)
    p3, = _ax.plot(xs2, ys2, lw=4)
    _ax.legend([p1, p2, p3], ['Measurements', 'Filter (R=1)', 'Filter (R=10)'], loc='best')


@app.cell
def _(ball_kf, np, plt, save_figure, trajectory):
    def plot_ball_with_q(ax, q, r=1.0, noise=0.3, rng=None):
        x, y = (0.0, 1.0)
        θ = 35.0
        v0 = 50.0
        dt = 1 / 10.0
        g = np.array([[-9.8]])
        ball = trajectory.BaseballPath(x0=x, y0=y, launch_angle_deg=θ, speed=v0, meas_std=(noise, noise), rng=rng)
        f1 = ball_kf(x, y, θ, v0, dt, r=r, q=q)
        t = 0
        xs, ys = ([], [])
        while f1.x[2] > 0:
            t = t + dt
            x, y = ball.update(dt=dt)
            z = np.array([[x, y]]).T
            f1.update(z)
            xs.append(f1.x[0])
            ys.append(f1.x[2])
            f1.predict(u=g)
            p1 = ax.scatter(x, y, c='r', marker='.', s=75, alpha=0.5)
        p2, = ax.plot(xs, ys, lw=2)
        ax.legend([p1, p2], ['Measurements', f'KF with Q={q}'])
    _, _axes = plt.subplots(2, 1, figsize=(8, 6), constrained_layout=True)
    plot_ball_with_q(_axes[0], 0.01, rng=np.random.default_rng(11))
    plot_ball_with_q(_axes[1], 0.1, rng=np.random.default_rng(111))
    save_figure('trk-parabola-q.png')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Explain Filter Performance
    """)


@app.cell
def _(np, plot_radar, plt, save_figure):
    _rng = np.random.default_rng(13)
    _, _ax = plt.subplots(figsize=(4, 4))
    plot_radar.plot_moving_target(_ax, rng=_rng)
    save_figure('radar-moving-target.png')


@app.cell
def _(np, plot_radar, plt, save_figure):
    _rng = np.random.default_rng(14)
    _, _axes = plt.subplots(1, 2, figsize=(7, 4), constrained_layout=True)
    plot_radar.plot_iscts_two_sensors(_axes, rng=_rng)
    save_figure('radar-two-sensors.png')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Tracking an Airplane
    """)


@app.cell
def _(plot_radar, plt, save_figure):
    fig, _ax = plt.subplots(figsize=(6, 4))
    plot_radar.show_radar_chart(_ax)
    save_figure('radar.png', bbox_inches='tight', pad_inches=-0.1)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### UKF
    """)


@app.cell
def _(
    const_acc,
    kalman_ukf,
    math,
    noise,
    np,
    plot_radar,
    plt,
    radar,
    sigma_points,
):
    dt_2 = 3.0
    _range_std = 5
    _elev_std = math.radians(0.5)
    radar_pos = (0.0, 0.0)
    points = sigma_points.MerweScaledSigmas(n=3, kappa=0.0, alpha=0.1, beta=2.0)
    _ukf = kalman_ukf.UnscentedKalmanFilter(3, 2, dt_2, fx=const_acc.FxCA, hx=radar.range_bearing_xz, points=points)
    _ukf.P = np.diag([300 ** 2, 30 ** 2, 150 ** 2])
    _ukf.Q[0:2, 0:2] = noise.white_noise_discrete(2, dt=dt_2, var=0.1)
    _ukf.Q[2, 2] = 0.1
    _ukf.R = np.diag([_range_std ** 2, _elev_std ** 2])
    _ukf.x = np.array([0.0, 90.0, 1100.0])
    _rng = np.random.default_rng(200)
    pos = (0, 0)
    radarr = radar.RadarStation(pos, range_std=_range_std, bearing_std=_elev_std, rng=_rng)
    pos_acc = (0.0, 1000.0)
    vel_acc = (100.0, 0.0)
    _acc = radar.ACSim(pos_acc, vel_acc, vel_std=0.02, rng=_rng)
    _time = np.arange(0, 360 + dt_2, dt_2)
    _xs = np.zeros((len(_time), 3))
    for _idx, _ in enumerate(_time):
        _acc.update(dt=dt_2)
        _r = radarr.reading(_acc.pos)
        _ukf.predict()
        _ukf.update([_r[0], _r[1]], refpos=pos)
        _xs[_idx] = np.array(_ukf.x)
    _, _axes = plt.subplots(3, 1, figsize=(8, 6), constrained_layout=True)
    plot_radar.plot_radar3d(_axes, _time, _xs)
    return (radarr,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Tracking Maneuvering Aircraft
    """)


@app.cell
def _(
    const_vel,
    kalman_ukf,
    math,
    noise,
    np,
    plt,
    radar,
    radarr,
    sigma_points,
):
    def UKF_cv(fx, hx, dt, R_std):
        points = sigma_points.MerweScaledSigmas(n=4, kappa=-1.0, alpha=0.1, beta=2.0)
        kf = kalman_ukf.UnscentedKalmanFilter(4, len(R_std), dt, fx=fx, hx=hx, points=points)
        kf.Q[0:2, 0:2] = noise.white_noise_discrete(2, dt=dt, var=0.1)
        kf.Q[2:4, 2:4] = noise.white_noise_discrete(2, dt=dt, var=0.1)
        kf.R = np.dot(np.diag(R_std), np.diag(R_std))
        kf.x = np.array([0.0, 90.0, 1100.0, 0.0])
        kf.P = np.diag([300 ** 2, 3 ** 2, 150 ** 2, 3 ** 2])
        return kf
    _rng = np.random.default_rng(200)
    pos_acc_1 = (0.0, 1000.0)
    vel_acc_1 = (100.0, 0.0)
    radar_pos_1 = (0.0, 0.0)
    _acc = radar.ACSim(pos_acc_1, vel_acc_1, vel_std=0.02, rng=_rng)
    dt_3 = 3.0
    _range_std = 5
    _elev_std = math.radians(0.5)
    kf_cv = UKF_cv(const_vel.constant_velocity_transition_function, radar.range_bearing_xz, dt_3, R_std=[_range_std, _elev_std])
    _time = np.arange(0, 360 + dt_3, dt_3)
    _xs, _ys = ([], [])
    for _t in _time:
        if _t >= 60:
            _acc.vel[1] = 300 / 60
        _acc.update(dt=dt_3)
        _r = radarr.reading(_acc.pos)
        _ys.append(_acc.pos[1])
        kf_cv.predict()
        kf_cv.update([_r[0], _r[1]], refpos=radar_pos_1)
        _xs.append(kf_cv.x)
    _, _ax = plt.subplots(figsize=(8, 4))
    return UKF_cv, dt_3


@app.cell
def _(UKF_cv, const_vel, dt_3, math, np, plot_radar, plt, radar):
    _range_std = 500.0
    _elev_std = math.degrees(0.5)
    _rng = np.random.default_rng(200)
    radar_pos_2 = (0, 0)
    pos_acc_2 = (0.0, 1000.0)
    vel_acc_2 = (100.0, 0.0)
    radarr_1 = radar.RadarStation(radar_pos_2, range_std=_range_std, bearing_std=_elev_std, rng=_rng)
    _acc = radar.ACSim(pos_acc_2, vel_acc_2, vel_std=0.02, rng=_rng)
    kf_sf = UKF_cv(const_vel.constant_velocity_transition_function, radar.range_bearing_xz, dt=dt_3, R_std=[_range_std, _elev_std])
    _time = np.arange(0, 360 + dt_3, dt_3)
    _xs = []
    for _ in _time:
        _acc.update(dt=dt_3)
        _r = radarr_1.reading(_acc.pos)
        kf_sf.predict()
        kf_sf.update([_r[0], _r[1]], refpos=radar_pos_2)
        _xs.append(kf_sf.x)
    _xs = np.asarray(_xs)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_radar.plot_radar3d_zs(_ax, _time, _xs, obj='velocity')
    print(f'Velocity std {np.std(_xs[10:, 1]):.1f} m/s')
    return pos_acc_2, radar_pos_2, vel_acc_2


@app.cell
def _(
    UKF_cv,
    const_vel,
    dt_3,
    math,
    np,
    plot_radar,
    plt,
    pos_acc_2,
    radar,
    radar_pos_2,
    vel_acc_2,
):
    _range_std = 500.0
    _elev_std = math.degrees(0.5)
    vel_std = 2.0
    _rng = np.random.default_rng(200)
    ac = radar.ACSim(pos_acc_2, vel_acc_2, vel_std=0.02, rng=_rng)
    radarr_2 = radar.RadarStation((0, 0), range_std=_range_std, bearing_std=_elev_std, rng=_rng)
    kf_sf2 = UKF_cv(const_vel.constant_velocity_transition_function, radar.range_bearing_doppler, dt=dt_3, R_std=[_range_std, _elev_std, vel_std, vel_std])
    _time = np.arange(0, 360 + dt_3, dt_3)
    _xs = []
    for _ in _time:
        ac.update(dt=dt_3)
        _r = radarr_2.reading(ac.pos)
        vx = ac.vel[0] + _rng.standard_normal() * vel_std
        vz = ac.vel[1] + _rng.standard_normal() * vel_std
        kf_sf2.predict()
        kf_sf2.update([_r[0], _r[1], vx, vz], refpos=radar_pos_2)
        _xs.append(kf_sf2.x)
    _xs = np.asarray(_xs)
    _, _ax = plt.subplots(figsize=(8, 4))
    plot_radar.plot_radar3d_zs(_ax, _time, _xs, obj='velocity')
    print(f'Velocity std {np.std(_xs[10:, 1]):.1f} m/s')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### EKF
    """)


@app.cell
def _(kalman_ekf, noise, np, radar):
    _rng = np.random.default_rng(200)
    dt_4 = 0.05
    efk = kalman_ekf.ExtendedKalmanFilter(dim_x=3, dim_z=1)
    radarr_3 = radar.RadarSim(dt=dt_4, pos=0.0, vel=100.0, alt=1000.0, rng=_rng)
    efk.F = np.eye(3) + np.array([[0, 1, 0], [0, 0, 0], [0, 0, 0]]) * dt_4
    efk.x = np.array([radarr_3.pos, radarr_3.vel - 10, radarr_3.alt + 100])
    _range_std = 5.0
    efk.R = np.diag([_range_std ** 2])
    efk.Q[0:2, 0:2] = noise.white_noise_discrete(2, dt=dt_4, var=0.1)
    efk.Q[2, 2] = 0.1
    efk.P = efk.P * 50
    _time = int(20 / dt_4)
    _xs = np.zeros((_time, 3))
    track = np.zeros((_time, 3))
    for _idx in range(_time):
        _z = radarr_3.measure()
        track[_idx] = [radarr_3.pos, radarr_3.vel, radarr_3.alt]
        efk.predict()
        efk.update(np.array([_z]), radar.slant_range_jacobian, radar.slant_range)
        _xs[_idx] = efk.x
    track = np.array(track)
    _time = np.arange(0, len(_xs) * dt_4, dt_4)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Robot Localization
    """)


@app.cell
def _(plt):
    def show_bicycle_chart(ax):
        # ax.add_patch(plt.Rectangle((10,0), 10, 20,  fill=False, ec='k')) #car
        ax.add_patch(plt.Rectangle((17, 1), 0.70, 1.6, fill=False, ec="k"))
        # slant rectangle
        ax.add_patch(plt.Rectangle((17.33, 7.3), 0.70, 1.6, fill=False, ec="k", angle=26.5))
        # slant angle
        ax.plot([17.375, 16.25], [8, 10.5], color="k", lw=1)
        ax.plot([17.375, 17.125], [8, 10.5], color="k", lw=1)

        # direction arrow
        ax.arrow(17.375, 2.0, 0, 5.8, fc="k", ec="k", head_width=0.3, head_length=0.5)
        ax.text(16.7, 9.75, "α", fontsize="medium")
        ax.text(12.3, 8, "w (wheelbase)", fontsize="medium")

        # direction rectangle
        ax.add_patch(
            plt.Rectangle(
                (17.0, 4.0), 0.70, 1.6, fill=True, ec="k", angle=5, ls="dashdot", alpha=0.3
            )
        )
        ax.arrow(18.375, 2, 0, 2.5, fc="k", ec="k", head_width=0.3, head_length=0.5)
        ax.text(19, 3, "d", fontsize="medium")

        # ax.add_patch(plt.Rectangle((10,0), 10, 20,  fill=False, ec='k'))
        ax.text(11, 1.0, "R", fontsize="medium")

        ax.text(0, 1, "C", fontsize="medium")

        ax.text(8, 2.4, "β", fontsize="medium")
        ax.arrow(0, 2, 16.4, 3, fc="k", ec="k", head_width=0.3, head_length=0.5)
        ax.arrow(0, 2, 16.5, 0, fc="k", ec="k", head_width=0.3, head_length=0.5)

        ax.axis("scaled")
        ax.axis("off")
        # ax.set(xlim=(0, 25))

    return (show_bicycle_chart,)


@app.cell
def _(plt, save_figure, show_bicycle_chart):
    _, _ax = plt.subplots(figsize=(8, 4))
    show_bicycle_chart(_ax)
    save_figure('model-bicycle.png')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### UKF
    """)


@app.cell
def _(kalman_ukf, math, np, plot_common, robot, sigma_points):
    def plot_cov_ellipse_initial(ax, x, P, std_ellipse, facecolor, alpha):
        plot_common.plot_cov_ellipse(ax, (x[0], x[1]), P[0:2, 0:2], stds=std_ellipse, facecolor=facecolor, alpha=alpha, show_title=False)

    def plot_local_ukf(ax, dt, wheelbase, cmds, landmarks, std_vel, std_steer, std_range, std_bearing, std_ellipse=None, ellipse_step=1, step=10, rng: np.random.Generator | None=None):
        if rng is None:
            rng = np.random.default_rng()
        if std_ellipse is None:
            std_ellipse = [6]
        points = sigma_points.MerweScaledSigmas(n=3, alpha=1e-05, beta=2, kappa=0, subtract_method=robot.residual_state)
        ukf = kalman_ukf.UnscentedKalmanFilter(dim_x=3, dim_z=2 * len(landmarks), fx=robot.robot_move, hx=robot.landmark_ranges, dt=dt, points=points, x_mean_fn=robot.state_mean, z_mean_fn=robot.measurement_mean, residual_x=robot.residual_state, residual_z=robot.residual_landmark_array)
        ukf.x = np.array([2, 6, 0.3])
        ukf.P = np.diag([0.1, 0.1, 0.05])
        ukf.R = np.diag([std_range ** 2, std_bearing ** 2] * len(landmarks))
        ukf.Q = np.eye(3) * 0.0001
        sim_pos = ukf.x.copy()
        if len(landmarks) > 0:
            ax.scatter(landmarks[:, 0], landmarks[:, 1], marker='s', s=60)
        track = []
        for i, u in enumerate(cmds):
            sim_pos = robot.robot_move(sim_pos, dt / step, u=u, wheelbase=wheelbase)
            track.append(sim_pos)
            if i % step == 0:
                ukf.predict(u=u, wheelbase=wheelbase)
                if i % ellipse_step == 0:
                    plot_cov_ellipse_initial(ax, ukf.x, ukf.P, std_ellipse, 'k', 0.3)
                x, y = (sim_pos[0], sim_pos[1])
                z = []
                for lmark in landmarks:
                    dx, dy = (lmark[0] - x, lmark[1] - y)
                    dist = np.hypot(dx, dy) + rng.standard_normal() * std_range
                    bearing = math.atan2(dy, dx)
                    angle = robot.normalize_angle(bearing - sim_pos[2] + rng.standard_normal() * std_bearing)
                    z = z + [dist, angle]
                ukf.update(z, landmarks=landmarks)
                if i % ellipse_step == 0:
                    plot_cov_ellipse_initial(ax, ukf.x, ukf.P, std_ellipse, 'g', 0.8)
        track = np.array(track)
        ax.plot(track[:, 0], track[:, 1], color='k', lw=2)
        ax.set(title=f'Robot local in {ellipse_step} steps with {len(landmarks)} landmarks')
        return ukf  # plot landmarks

    return plot_cov_ellipse_initial, plot_local_ukf


@app.cell
def _(np, plot_local_ukf, plt):
    dt_5 = 1.0
    _wheelbase = 0.5
    _landmarks = np.array([[5, 10], [10, 5], [15, 15]])
    _cmds = [np.array([1.1, 0.01])] * 200
    _, _ax = plt.subplots(figsize=(8, 4))
    _ukf = plot_local_ukf(_ax, dt_5, _wheelbase, _cmds, _landmarks, std_vel=0.1, std_steer=np.radians(1), std_range=0.3, std_bearing=0.1, std_ellipse=[6], rng=np.random.default_rng(30))
    print('Final P:', _ukf.P.diagonal())


@app.cell
def _(np, plot_local_ukf, plt, robot, save_figure):
    _landmarks = np.array([[5, 10], [10, 5], [15, 15], [20, 5], [0, 30], [50, 30], [40, 10]])
    dt_6 = 0.1
    _wheelbase = 0.5
    sigma_range = 0.3
    sigma_bearing = 0.1
    _cmds = [[v, 0.0] for v in np.linspace(0.001, 1.1, 30)]
    _cmds = _cmds + [_cmds[-1]] * 50
    _v = _cmds[-1][0]
    _cmds = _cmds + robot.robot_turn(speed=_v, start_deg=0, end_deg=2, steps=15).tolist()
    _cmds = _cmds + [_cmds[-1]] * 100
    _cmds = _cmds + robot.robot_turn(speed=_v, start_deg=2, end_deg=-2, steps=15).tolist()
    _cmds = _cmds + [_cmds[-1]] * 200
    _cmds = _cmds + robot.robot_turn(speed=_v, start_deg=-2, end_deg=0, steps=15).tolist()
    _cmds = _cmds + [_cmds[-1]] * 150
    _cmds = _cmds + robot.robot_turn(speed=_v, start_deg=0, end_deg=1, steps=25).tolist()
    _cmds = _cmds + [_cmds[-1]] * 100
    _, _axes = plt.subplots(2, 1, figsize=(8, 6), constrained_layout=True)
    _ukf = plot_local_ukf(_axes[0], dt_6, _wheelbase, _cmds, _landmarks, std_vel=0.1, std_steer=np.radians(1), std_range=0.3, std_bearing=0.1, std_ellipse=[6], step=1, ellipse_step=20, rng=np.random.default_rng(200))
    print('final covariance', _ukf.P.diagonal())
    _ukf = plot_local_ukf(_axes[1], dt_6, _wheelbase, _cmds, _landmarks[:2], std_vel=0.1, std_steer=np.radians(1), std_range=0.3, std_bearing=0.1, std_ellipse=[6], step=1, ellipse_step=20, rng=np.random.default_rng(201))
    print('final covariance', _ukf.P.diagonal())
    save_figure('model-robot.png')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### EKF
    """)


@app.cell
def _(np, plot_cov_ellipse_initial, plt, robot, robot_ekf):
    def plot_local_ekf(ax, dt, wheelbase, landmarks, std_vel, std_steer, std_range, std_bearing, std_ellipse=(6,), step=10, ellipse_step=20, ylim=None, rng: np.random.Generator | None=None):
        if rng is None:
            rng = np.random.default_rng()
        ekf = robot_ekf.RobotEKF(dt, wheelbase=wheelbase, std_vel=std_vel, std_steer=std_steer)
        ekf.x = np.array([[2, 6, 0.3]]).T
        ekf.P = np.diag([0.1, 0.1, 0.1])
        ekf.Q = np.zeros((3, 3))
        ekf.R = np.diag([std_range ** 2, std_bearing ** 2])
        sim_pos = ekf.x.copy()
        u = np.array([1.1, 0.01])
        ax.scatter(landmarks[:, 0], landmarks[:, 1], marker='s', s=60)
        track = []
        for i in range(200):
            sim_pos = ekf.move(sim_pos, u, dt / step)
            track.append(sim_pos.reshape(-1))
            if i % step == 0:
                ekf.predict(u=u)
                if i % ellipse_step == 0:
                    plot_cov_ellipse_initial(ax, (ekf.x[0, 0], ekf.x[1, 0]), ekf.P[0:2, 0:2], std_ellipse, 'k', 0.3)
                for lmark in landmarks:
                    z = robot.landmark_reading(lmark, sim_pos, range_std=std_range, bearing_std=std_bearing, rng=rng)
                    ekf.update(z, HJac=robot.landmark_jacobian, Hx=robot.landmark_range, residual=robot.residual_range_bearing, args=(lmark,), hx_args=(lmark,))
                if i % ellipse_step == 0:
                    plot_cov_ellipse_initial(ax, (ekf.x[0, 0], ekf.x[1, 0]), ekf.P[0:2, 0:2], std_ellipse, 'g', 0.8)
        track = np.array(track)
        ax.plot(track[:, 0], track[:, 1], color='k', lw=2)
        ax.set(title=f'Robot local in {ellipse_step} steps with {len(landmarks)} landmarks')
        if ylim is not None:
            ax.set(ylim=[*ylim])
        return ekf
    dt_7 = 1.0
    _wheelbase = 0.5
    _landmarks = np.array([[5, 10], [10, 5], [15, 15]])
    _, _ax = plt.subplots(figsize=(8, 4))
    ekf = plot_local_ekf(_ax, dt_7, wheelbase=_wheelbase, landmarks=_landmarks, std_vel=0.1, std_steer=np.radians(1), std_range=0.3, std_bearing=0.1, std_ellipse=[6], rng=np.random.default_rng(200))
    print('Final P:', ekf.P.diagonal())


if __name__ == "__main__":
    app.run()
