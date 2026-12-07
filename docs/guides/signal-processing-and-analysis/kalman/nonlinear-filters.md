---
icon: git-compare
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 5. Nonlinear filtering: EKF and UKF
{.lead}
The Kalman filter assumes linear process and measurement models. When either is nonlinear, as in a radar's range and bearing, the extended Kalman filter (EKF) linearizes the model at the current estimate, and the unscented Kalman filter (UKF) propagates a small set of sample points through the model.

{download}`This page as a notebook <nonlinear-filters.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses a simulated target and requires no sensor.

## Overview

The linear filter of [Multivariate Kalman filter](multivariate-kalman.md) predicts with a matrix $\mathbf F$ and converts a state to a measurement with a matrix $\mathbf H$. Many sensors do not fit that form. A [radar](https://en.wikipedia.org/wiki/Radar) or lidar at a fixed position reports range $r$ and bearing $\theta$ to a target, which are [polar coordinates](https://en.wikipedia.org/wiki/Polar_coordinate_system), and the target's position $(x, y)$ relates to them through a square root and an arctangent.[^wiki-radar][^wiki-polar] The process can be nonlinear too: drag on a falling object depends on its speed. The two models are then written as functions, $\mathbf x_k = f(\mathbf x_{k-1}, \mathbf u)$ and $\mathbf z = h(\mathbf x)$.[^book-ekf]

```{figure} images/Air-traffic-control-radar-and-antenna-at-HAL-Museum-7837.JPG
:alt: A large curved lattice antenna, panels in white and dark red, on a white pedestal in a garden, with a sign in front and trees behind
:width: 80%

An air-traffic-control radar antenna on display. A radar uses radio waves to determine the distance and direction of objects relative to the site, so a fixed antenna like this one reports each target as a range and a bearing, the measurement of the tracking example below.[^wiki-radar] Radar trackers apply the Kalman filter, and the EKF and UKF where the measurement relation is nonlinear, to such reports.[^wiki-tracker] Photo by Rameshng, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File%3AAir_traffic_control_radar_and_antenna_at_HAL_Museum_7837.JPG).
```

A nonlinear function breaks the filter's central property: a Gaussian passed through a linear function stays Gaussian, so the filter only has to track a mean and a covariance. Passed through a nonlinear function, a Gaussian becomes some other distribution.[^book-nonlinear] Two common approximations keep the mean-and-covariance form. The [EKF](https://en.wikipedia.org/wiki/Extended_Kalman_filter) replaces the function with its tangent. The UKF keeps the function and approximates the distribution with a few points, using the [unscented transform](https://en.wikipedia.org/wiki/Unscented_transform).[^book-ukf] Both appear in the tracking example below, a fixed sensor measuring range and bearing to a moving target, and a third family, the [particle filter](particle-filters.md), drops the Gaussian assumption.

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.linalg import cholesky

from learning.style import set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes
```

## A Gaussian through a nonlinear function

In one example, a target is known as a Gaussian in polar coordinates, with range $r \sim \mathcal N(100, 3^2)$ metres and bearing $\theta \sim \mathcal N(0.6, 0.25^2)$ radians, a bearing uncertainty of about 14 degrees. Its position is $(r\cos\theta,\ r\sin\theta)$. Drawing 20,000 samples and converting each shows the output distribution. It forms a curved arc, a banana shape, because a fixed bearing error moves the target a distance proportional to the range. The best-fit Gaussian, with the sample mean and covariance, is centered inside the bend and covers regions that contain no samples. The left panel shows this.[^book-nonlinear]

The right panel compares three Gaussian approximations of the same output, drawn at two standard deviations. The sample ellipse is the reference. The linearized ellipse uses the first-order approximation of the next section. The unscented ellipse uses five sigma points, explained in the section after it. The code of the UKF's building blocks, `sigma_points` and `unscented_transform`, is defined here and reused later.

```{code-cell} ipython3
def sigma_points(mean, cov, alpha=0.3, beta=2.0, kappa=None):
    """Van der Merwe's scaled sigma points and weights for N(mean, cov)."""
    n = mean.size
    kappa = 3 - n if kappa is None else kappa
    lam = alpha**2 * (n + kappa) - n
    root = cholesky(
        (n + lam) * cov, lower=True
    )  # a matrix square root of (n + lam) * cov
    pts = np.vstack(
        [mean, mean + root.T, mean - root.T]
    )  # 2n + 1 points, one per row
    wm = np.full(2 * n + 1, 1 / (2 * (n + lam)))  # weights for the mean
    wc = wm.copy()  # weights for the covariance
    wm[0] = lam / (n + lam)
    wc[0] = wm[0] + 1 - alpha**2 + beta
    return pts, wm, wc


def unscented_transform(pts, wm, wc, mean_fn=None, resid_fn=None):
    """Weighted mean and covariance of transformed sigma points."""
    mean = wm @ pts if mean_fn is None else mean_fn(pts, wm)
    resid = (
        pts - mean
        if resid_fn is None
        else np.array([resid_fn(p, mean) for p in pts])
    )
    return mean, (wc[:, None] * resid).T @ resid


def polar_to_xy(p):
    return np.array([p[0] * np.cos(p[1]), p[0] * np.sin(p[1])])


def ellipse(mean, cov, k=2.0, n=100):
    """Points on the k-sigma contour of a Gaussian."""
    t = np.linspace(0, 2 * np.pi, n)
    xy = mean[:, None] + k * cholesky(cov, lower=True) @ np.vstack(
        [np.cos(t), np.sin(t)]
    )
    return xy[0], xy[1]


mu, cov = np.array([100.0, 0.6]), np.diag([3.0**2, 0.25**2])
rng = np.random.default_rng(1)
xy = np.array([polar_to_xy(p) for p in rng.multivariate_normal(mu, cov, 20000)])
mean_mc, cov_mc = xy.mean(axis=0), np.cov(xy.T)

# Linearization: the Jacobian of polar_to_xy at the mean carries the covariance across
jac = np.array(
    [[np.cos(mu[1]), -mu[0] * np.sin(mu[1])], [np.sin(mu[1]), mu[0] * np.cos(mu[1])]]
)
mean_lin, cov_lin = polar_to_xy(mu), jac @ cov @ jac.T

# Unscented transform: five points through the function itself
pts, wm, wc = sigma_points(mu, cov)
mean_ut, cov_ut = unscented_transform(
    np.array([polar_to_xy(p) for p in pts]), wm, wc
)

fig = make_subplots(
    rows=1,
    cols=2,
    shared_yaxes=True,
    subplot_titles=("Samples and their best-fit Gaussian", "Three approximations"),
)
show = xy[:1500]
for col in (1, 2):
    fig.add_scatter(
        x=show[:, 0],
        y=show[:, 1],
        mode="markers",
        marker=dict(size=3, opacity=0.25),
        name="Samples",
        showlegend=col == 1,
        row=1,
        col=col,
    )
for col, name, mean, c, dash in (
    (1, "Best-fit Gaussian", mean_mc, cov_mc, "solid"),
    (2, "Sample", mean_mc, cov_mc, "solid"),
    (2, "Linearized (EKF)", mean_lin, cov_lin, "dash"),
    (2, "Unscented (UKF)", mean_ut, cov_ut, "dot"),
):
    ex, ey = ellipse(mean, c)
    fig.add_scatter(
        x=ex,
        y=ey,
        mode="lines",
        name=name,
        line=dict(width=3, dash=dash),
        row=1,
        col=col,
    )
    fig.add_scatter(
        x=[mean[0]],
        y=[mean[1]],
        mode="markers",
        marker=dict(size=9, symbol="x"),
        showlegend=False,
        row=1,
        col=col,
    )
fig.update_xaxes(title_text="x (m)")
fig.update_yaxes(title_text="y (m)", scaleanchor="x", row=1, col=1)
fig.update_yaxes(scaleanchor="x2", row=1, col=2)
fig.update_layout(height=420)
print(
    "sample mean:",
    mean_mc.round(1),
    " linearized:",
    mean_lin.round(1),
    " unscented:",
    mean_ut.round(1),
)
fig
```

The sample mean is near (80.2, 54.5) m. The linearized mean, the function evaluated at the input mean, is (82.5, 56.5) m, about 3 m away. The unscented mean is (80.0, 54.7) m, within 0.3 m. The linearized ellipse is also too large along the bend: the tangent assumes the arc is straight. The effect grows with the bearing uncertainty and shrinks when the uncertainty is small compared with the range at which the function curves.

## The extended Kalman filter

The EKF keeps the linear filter's equations and replaces $\mathbf F$ and $\mathbf H$ by the [Jacobians](https://en.wikipedia.org/wiki/Jacobian_matrix_and_determinant) of $f$ and $h$, evaluated at the current estimate. The Jacobian is the matrix of partial derivatives of each output with respect to each input, and gives the best linear approximation of a function near a point.[^wiki-jacobian] For the range-bearing measurement of the state $\mathbf x = (x, \dot x, y, \dot y)$,

$$h(\mathbf x) = \begin{bmatrix} \sqrt{x^2 + y^2} \\ \operatorname{atan2}(y, x) \end{bmatrix}, \qquad \mathbf H = \frac{\partial h}{\partial \mathbf x}\bigg|_{\bar{\mathbf x}} = \begin{bmatrix} \dfrac{x}{r} & 0 & \dfrac{y}{r} & 0 \\[2mm] -\dfrac{y}{r^2} & 0 & \dfrac{x}{r^2} & 0 \end{bmatrix}.$$

The filter then runs the predict and update steps of the linear filter. In the predict step, the state moves through $f$ and the covariance through the Jacobian $\mathbf F$ of $f$. In the update step, the residual uses the nonlinear function and the gain uses the Jacobian:

$$\bar{\mathbf x} = f(\mathbf x), \quad \bar{\mathbf P} = \mathbf F \mathbf P \mathbf F^\mathsf{T} + \mathbf Q, \quad \mathbf y = \mathbf z - h(\bar{\mathbf x}), \quad \mathbf K = \bar{\mathbf P}\mathbf H^\mathsf{T}(\mathbf H \bar{\mathbf P}\mathbf H^\mathsf{T} + \mathbf R)^{-1}, \quad \mathbf x = \bar{\mathbf x} + \mathbf K\mathbf y.$$

The state is propagated with $f$ and the residual computed with $h$, not with $\mathbf{Fx}$ and $\mathbf{H}\bar{\mathbf x}$, because the linearization is accurate only for small deviations.[^book-ekf] The EKF is a first-order Taylor approximation, so higher-order variants exist, which help mainly when the measurement noise is small.[^wiki-ekf] The EKF is also not optimal, because the Jacobian is evaluated at an estimate that differs from the truth. The measurement residual contains a bearing, so the angle difference must be wrapped to $[-\pi, \pi)$, a detail that any filter with angular measurements needs.

## The unscented transform

The unscented transform (UT) approximates the output distribution of a function without derivatives. It chooses a small set of points, the sigma points, whose weighted mean and covariance equal the input's. It passes each point through the function, then computes the weighted mean and covariance of the results.[^wiki-ut] A Monte Carlo run with hundreds of thousands of samples would give the same answer but cost far more, and the count grows rapidly with the dimension. The UT uses $2n + 1$ points for $n$ dimensions.[^book-ukf]

```{raw} html
<svg viewBox="0 0 880 300" role="img" aria-label="Five sigma points of a Gaussian ellipse pass through a nonlinear function and become a curved set of points, whose weighted mean and covariance form a new ellipse" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="nl-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <!-- input Gaussian -->
  <ellipse cx="170" cy="150" rx="105" ry="48" transform="rotate(-30 170 150)" opacity=".7"/>
  <path d="M60 255H290M60 255V205" opacity=".35"/>
  <circle cx="170" cy="150" r="11" fill="currentColor" stroke="none"/>
  <circle cx="261" cy="97" r="7" fill="currentColor" stroke="none"/>
  <circle cx="79" cy="203" r="7" fill="currentColor" stroke="none"/>
  <circle cx="192" cy="189" r="7" fill="currentColor" stroke="none"/>
  <circle cx="148" cy="111" r="7" fill="currentColor" stroke="none"/>
  <text x="170" y="40" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Input: mean and covariance</text>
  <text x="170" y="285" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">2n + 1 = 5 sigma points, size shows weight</text>
  <!-- function -->
  <path d="M320 150H540" marker-end="url(#nl-arrow)" stroke-width="3"/>
  <text x="430" y="132" text-anchor="middle" fill="currentColor" stroke="none" font-size="18">y = f(x)</text>
  <text x="430" y="182" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">each point alone</text>
  <!-- output -->
  <path d="M610 70Q690 100 700 170T760 250" stroke-dasharray="4 6" opacity=".35"/>
  <ellipse cx="690" cy="160" rx="120" ry="26" transform="rotate(-70 690 160)" stroke-dasharray="7 5" opacity=".8"/>
  <circle cx="692" cy="158" r="11" fill="currentColor" stroke="none"/>
  <circle cx="620" cy="75" r="7" fill="currentColor" stroke="none"/>
  <circle cx="745" cy="238" r="7" fill="currentColor" stroke="none"/>
  <circle cx="665" cy="132" r="7" fill="currentColor" stroke="none"/>
  <circle cx="742" cy="195" r="7" fill="currentColor" stroke="none"/>
  <text x="700" y="40" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Output: weighted mean and covariance</text>
  <text x="700" y="285" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">dashed ellipse fitted to the transformed points</text>
</svg>
```

The sigma points depend only on the input's mean $\boldsymbol\mu$ and covariance $\boldsymbol\Sigma$, not on the function. Many schemes exist; the scaled scheme of Van der Merwe, the one in `sigma_points` above, places one point at the mean and two along each column of a matrix square root of $(n + \lambda)\boldsymbol\Sigma$, with $\lambda = \alpha^2(n + \kappa) - n$:

$$\boldsymbol\chi_0 = \boldsymbol\mu, \qquad \boldsymbol\chi_i = \boldsymbol\mu \pm \left[\sqrt{(n + \lambda)\boldsymbol\Sigma}\,\right]_i, \qquad W^m_0 = \frac{\lambda}{n + \lambda}, \quad W^c_0 = W^m_0 + 1 - \alpha^2 + \beta, \quad W_i = \frac{1}{2(n + \lambda)}.$$

The parameter $\alpha$, between 0 and 1, sets how far the points spread from the mean, and $\beta = 2$ and $\kappa = 3 - n$ are recommended for Gaussian inputs.[^book-ukf] The weights for the mean sum to one, but the weights for the covariance need not, and the center weight can be negative. After the points pass through the function as $\mathcal Y_i = f(\boldsymbol\chi_i)$, the new estimate is

$$\boldsymbol\mu' = \sum_i W^m_i\, \mathcal Y_i, \qquad \boldsymbol\Sigma' = \sum_i W^c_i\, (\mathcal Y_i - \boldsymbol\mu')(\mathcal Y_i - \boldsymbol\mu')^\mathsf{T}.$$

The Wikipedia article on the unscented transform notes that, unlike the EKF, the approach uses the full nonlinear function and needs no Jacobian.[^wiki-ut]

## The unscented Kalman filter

The UKF applies the transform twice per step. The predict step generates sigma points from $(\mathbf x, \mathbf P)$, passes them through the process model, and recomputes the prior mean and covariance, to which $\mathbf Q$ is added. The update step generates sigma points of the prior, passes them through the measurement function $h$, and computes the predicted measurement $\mathbf z_\mu$ and its covariance $\mathbf P_z$, to which $\mathbf R$ is added. The cross covariance of the state and measurement points,

$$\mathbf P_{xz} = \sum_i W^c_i\, (\boldsymbol\chi_i - \bar{\mathbf x})(\mathcal Z_i - \mathbf z_\mu)^\mathsf{T},$$

replaces $\bar{\mathbf P}\mathbf H^\mathsf{T}$ in the gain: $\mathbf K = \mathbf P_{xz}\mathbf P_z^{-1}$, and then $\mathbf x = \bar{\mathbf x} + \mathbf K(\mathbf z - \mathbf z_\mu)$, $\mathbf P = \bar{\mathbf P} - \mathbf K \mathbf P_z \mathbf K^\mathsf{T}$.[^book-ukf] Only functions are supplied, with no matrices.

A bearing needs special handling here too. The mean of angles near $\pm\pi$ cannot be an ordinary weighted average, so the code below averages the sine and cosine of the bearing and takes the arctangent, and it wraps every angle residual.

## Tracking a target by range and bearing

A target moves at roughly constant velocity from (40, 120) m, with a small random acceleration, and a sensor at the origin measures range with a standard deviation of 5 m and bearing with a standard deviation of 0.03 rad. Both filters use the same constant-velocity model, the same initial estimate from the first measurement, and the same $\mathbf Q$ and $\mathbf R$. The process model is linear, so $f$ is a matrix and only the measurement is nonlinear. Choosing $\mathbf Q$ and $\mathbf R$ is the subject of [Designing and tuning Kalman filters](tuning-kalman-filters.md).

```{figure} images/L-scope-radar-display.jpg
:alt: A round cathode-ray-tube bezel containing a square graticule with a vertical bright trace down the middle, a horizontal spike on both sides of it near the top and a short spike on its right side lower down, with control knobs and connectors around it
:width: 50%

An L-scope radar display, a modified A-scope. An A-scope shows only the range to targets, and the L-scope places two such traces side by side, one for each of two antennas, so that comparing the signal strength on either side of the center line gives the rough direction of a target.[^wiki-display] The display shows the raw range and direction measurements that a filter receives, including the noise that makes the trace ragged. Image from the US Navy, Radar Bulletin No. 2A, 1946. Public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File%3AL-scope_radar_display.jpg).
```

```{code-cell} ipython3
DT, SIG_R, SIG_B, SIG_A = (
    1.0,
    5.0,
    0.03,
    0.3,
)  # step (s), range (m), bearing (rad), acceleration (m/s^2)
F = np.kron(np.eye(2), [[1, DT], [0, 1]])  # state is (x, vx, y, vy)
Q = (
    np.kron(np.eye(2), np.array([[DT**4 / 4, DT**3 / 2], [DT**3 / 2, DT**2]]))
    * SIG_A**2
)
R = np.diag([SIG_R**2, SIG_B**2])


def h(x):
    """Range and bearing of a state, from a sensor at the origin."""
    return np.array([np.hypot(x[0], x[2]), np.arctan2(x[2], x[0])])


def jacobian_h(x):
    r2 = x[0] ** 2 + x[2] ** 2
    r = np.sqrt(r2)
    return np.array([[x[0] / r, 0, x[2] / r, 0], [-x[2] / r2, 0, x[0] / r2, 0]])


def residual(z, z_pred):
    y = z - z_pred
    y[1] = (y[1] + np.pi) % (2 * np.pi) - np.pi  # wrap the bearing difference
    return y


def simulate(rng, steps=60):
    x, truth, meas = np.array([40.0, 6.0, 120.0, -2.0]), [], []
    for _ in range(steps):
        a = rng.normal(0, SIG_A, 2)
        x = F @ x + np.array(
            [a[0] * DT**2 / 2, a[0] * DT, a[1] * DT**2 / 2, a[1] * DT]
        )
        truth.append(x)
        meas.append(h(x) + rng.normal(0, [SIG_R, SIG_B]))
    return np.array(truth), np.array(meas)


def ekf_step(x, P, z):
    x, P = F @ x, F @ P @ F.T + Q
    H = jacobian_h(x)
    K = P @ H.T @ np.linalg.inv(H @ P @ H.T + R)
    return x + K @ residual(z, h(x)), (np.eye(4) - K @ H) @ P


def bearing_mean(pts, wm):
    """Weighted mean of (range, bearing) points, averaging the bearing on the unit circle."""
    return np.array(
        [wm @ pts[:, 0], np.arctan2(wm @ np.sin(pts[:, 1]), wm @ np.cos(pts[:, 1]))]
    )


def ukf_step(x, P, z):
    pts, wm, wc = sigma_points(x, P)
    x, P = unscented_transform(
        pts @ F.T, wm, wc
    )  # predict through the (linear) process model
    P = P + Q
    pts, wm, wc = sigma_points(x, P)  # new sigma points of the prior
    z_pts = np.array([h(p) for p in pts])
    z_mean, Pz = unscented_transform(z_pts, wm, wc, bearing_mean, residual)
    Pxz = sum(
        w * np.outer(p - x, residual(zi, z_mean)) for w, p, zi in zip(wc, pts, z_pts)
    )
    K = Pxz @ np.linalg.inv(Pz + R)
    return x + K @ residual(z, z_mean), P - K @ (Pz + R) @ K.T


def run(step, meas):
    r, b = meas[0]
    x, P = np.array([r * np.cos(b), 0, r * np.sin(b), 0]), np.eye(4) * 25.0
    est = []
    for z in meas[1:]:
        x, P = step(x, P, z)
        est.append(x)
    return np.array(est)


def position_rmse(est, truth):
    return np.sqrt(np.mean((est[:, [0, 2]] - truth[1:, [0, 2]]) ** 2))


rmse = {"EKF": [], "UKF": []}
for seed in range(200):  # 200 simulated targets
    truth, meas = simulate(np.random.default_rng(seed))
    rmse["EKF"].append(position_rmse(run(ekf_step, meas), truth))
    rmse["UKF"].append(position_rmse(run(ukf_step, meas), truth))
print({k: f"{np.mean(v):.2f} m" for k, v in rmse.items()})

truth, meas = simulate(np.random.default_rng(3))
ekf, ukf = run(ekf_step, meas), run(ukf_step, meas)
raw = np.c_[meas[:, 0] * np.cos(meas[:, 1]), meas[:, 0] * np.sin(meas[:, 1])]

fig = make_subplots(
    rows=1,
    cols=2,
    column_widths=[0.55, 0.45],
    subplot_titles=("Track", "Position error"),
)
fig.add_scatter(
    x=raw[:, 0],
    y=raw[:, 1],
    mode="markers",
    marker=dict(size=4),
    name="Measurements",
    row=1,
    col=1,
)
fig.add_scatter(
    x=truth[:, 0], y=truth[:, 2], name="Truth", line=dict(width=3), row=1, col=1
)
fig.add_scatter(x=ekf[:, 0], y=ekf[:, 2], name="EKF", row=1, col=1)
fig.add_scatter(
    x=ukf[:, 0], y=ukf[:, 2], name="UKF", line=dict(dash="dot"), row=1, col=1
)
steps = np.arange(1, len(truth)) * DT
for name, est in (("EKF", ekf), ("UKF", ukf)):
    err = np.hypot(est[:, 0] - truth[1:, 0], est[:, 2] - truth[1:, 2])
    fig.add_scatter(x=steps, y=err, name=name, showlegend=False, row=1, col=2)
fig.update_xaxes(title_text="x (m)", row=1, col=1)
fig.update_yaxes(title_text="y (m)", row=1, col=1)
fig.update_xaxes(title_text="Time (s)", row=1, col=2)
fig.update_yaxes(title_text="Error (m)", row=1, col=2)
fig.update_layout(height=400)
fig
```

The two filters are nearly indistinguishable here. The mean position error over 200 simulated targets is 3.3 m for both, against a raw measurement error of 5 m in range and 4 to 12 m crosswise at the target's ranges of about 125 to 400 m. The estimate's uncertainty is small compared with the range, so $h$ is nearly linear across it and the linearization loses little. The book's robot-localization example likewise finds the EKF and UKF roughly equal in the accuracy of the state estimate, with the UKF better in its error ellipse.[^book-ekf]

## Choosing between the EKF and the UKF

The EKF needs the Jacobians of $f$ and $h$. They are derived by hand, with errors that are hard to find, or by automatic differentiation or finite differences. The UKF needs only the functions, with no derivation step, which makes it quicker to write and change. Its cost per step is $2n + 1$ evaluations of each function and a matrix square root, against one evaluation and one Jacobian for the EKF.

For accuracy, the book reports that UKFs often perform better than EKFs, because the EKF linearizes at a single point and the UKF samples $2n + 1$ points. In its example of a Gaussian passed through a nonlinear function, five sigma points gave a mean error of about 0.5 where the linearized mean was off by over 43.[^book-ukf] The gap matters when the function is strongly curved across the uncertainty, as in the first plot. When it is nearly linear, as in the tracking run, the two are close, and the EKF's simplicity and widespread use favor it. Both filters assume the state's distribution is close to a Gaussian, and neither is optimal.

When the distribution is multimodal, such as a bearing-only measurement with two possible positions, or the model is so nonlinear that one Gaussian cannot describe it, neither filter works, and the [particle filter](particle-filters.md) represents the distribution with many weighted samples. The [Smoothing](smoothing.md) page covers the use of later measurements to refine earlier estimates, which applies to both filters.

## Nonlinear filters in Nominal

A filter run over a recording yields estimated position and velocity, each a quantity calculated from other channels rather than measured. [Derived channels](../../derived-channels.md) defines such a channel and describes how to keep the raw data, store a named and versioned definition beside it, and apply the definition to every run. [Time-series data](../../time-series-data.md) describes channels as timestamped values that do not share timestamps, which matters here because a filter needs the range and bearing of one time step together. The measurement noise $\mathbf R$ comes from the sensor's accuracy and noise, which [Measurement quality](../../measurement-quality.md) covers, including a noise check that compares the spread of readings under a steady condition. [Sensors and instrumentation](../../sensors-and-instrumentation.md) describes how a driver turns a sensor's signal into a channel in engineering units. Those pages do not describe recursive filters in Nominal, so the code on this page runs outside the platform.

## Further reading

- Roger R. Labbe Jr., [Kalman and Bayesian Filters in Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python), the book this series condenses, in particular its chapters on [nonlinear filtering](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/04b2bea802321086effbd99402fc13c893d11110/09-Nonlinear-Filtering.ipynb), the [UKF](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/04b2bea802321086effbd99402fc13c893d11110/10-Unscented-Kalman-Filter.ipynb) and the [EKF](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/04b2bea802321086effbd99402fc13c893d11110/11-Extended-Kalman-Filters.ipynb).
- [Extended Kalman filter](https://en.wikipedia.org/wiki/Extended_Kalman_filter), [Unscented transform](https://en.wikipedia.org/wiki/Unscented_transform) and [Jacobian matrix and determinant](https://en.wikipedia.org/wiki/Jacobian_matrix_and_determinant) on Wikipedia.
- Wikipedia, [Radar](https://en.wikipedia.org/wiki/Radar), [Radar tracker](https://en.wikipedia.org/wiki/Radar_tracker), [Radar display](https://en.wikipedia.org/wiki/Radar_display) and [Polar coordinate system](https://en.wikipedia.org/wiki/Polar_coordinate_system).
- Microwaves101, [Radar101](https://www.microwaves101.com/encyclopedias/radar101), an overview of radar and its subtopics.[^m101-radar]
- [Multivariate Kalman filter](multivariate-kalman.md) and [Designing and tuning Kalman filters](tuning-kalman-filters.md), the linear filter and its tuning.

## References

[^book-nonlinear]: Roger R. Labbe Jr., "Nonlinear Filtering," in [Kalman and Bayesian Filters in Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/04b2bea802321086effbd99402fc13c893d11110/09-Nonlinear-Filtering.ipynb), chapter 9: a Gaussian passed through a nonlinear function is no longer Gaussian. Text licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), code MIT. Accessed 2026-12-07.

[^book-ukf]: Roger R. Labbe Jr., "Unscented Kalman Filter," in [Kalman and Bayesian Filters in Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/04b2bea802321086effbd99402fc13c893d11110/10-Unscented-Kalman-Filter.ipynb), chapter 10: sigma points, weights, the unscented transform, the UKF's predict and update steps and Van der Merwe's scaled algorithm. Text licensed CC BY 4.0, code MIT. Accessed 2026-12-07.

[^book-ekf]: Roger R. Labbe Jr., "Extended Kalman Filters," in [Kalman and Bayesian Filters in Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/04b2bea802321086effbd99402fc13c893d11110/11-Extended-Kalman-Filters.ipynb), chapter 11: nonlinear process and measurement models, linearization with the Jacobian, the EKF equations and the aircraft-tracking comparison with the UKF. Text licensed CC BY 4.0, code MIT. Accessed 2026-12-07.

[^wiki-ekf]: [Extended Kalman filter](https://en.wikipedia.org/wiki/Extended_Kalman_filter), Wikipedia: the filter linearizes the models about the current estimate, and higher-order variants keep more Taylor terms. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-ut]: [Unscented transform](https://en.wikipedia.org/wiki/Unscented_transform), Wikipedia: sigma points encode a known mean and covariance, are propagated through the nonlinear function, and the transformed points give the new estimate, without the linearization of the EKF. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-jacobian]: [Jacobian matrix and determinant](https://en.wikipedia.org/wiki/Jacobian_matrix_and_determinant), Wikipedia: the matrix of first-order partial derivatives, the best linear approximation of a differentiable function near a point. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-radar]: [Radar](https://en.wikipedia.org/wiki/Radar), Wikipedia: a system that uses radio waves to determine the distance, direction (azimuth and elevation angles) and radial velocity of objects relative to the site. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-polar]: [Polar coordinate system](https://en.wikipedia.org/wiki/Polar_coordinate_system), Wikipedia: a point is given by its distance from a reference point and an angle from a reference direction. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-tracker]: [Radar tracker](https://en.wikipedia.org/wiki/Radar_tracker), Wikipedia: plots are reported in polar coordinates of range and bearing, the Kalman filter smooths tracks, and the extended and unscented Kalman filters handle non-linear measurement and motion relations. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-display]: [Radar display](https://en.wikipedia.org/wiki/Radar_display), Wikipedia: the A-scope shows range but not direction, and the L-scope is two A-scopes side by side, whose signal strengths indicate the rough direction of a blip. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^m101-radar]: Microwaves101, [Radar101](https://www.microwaves101.com/encyclopedias/radar101): radar stands for radio detection and ranging, and has been extended to range-rate (velocity) measurements; the page links to topics such as the radar range equation. Accessed 2026-12-07. No license stated.
