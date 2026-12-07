---
icon: graph
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 3. Multivariate Kalman filter
{.lead}
A multivariate Kalman filter estimates a vector of related quantities, such as a vehicle's position and velocity, from noisy measurements of some of them. It represents its uncertainty as a covariance matrix, whose off-diagonal terms let a measurement of one quantity correct the estimate of another.

{download}`This page as a notebook <multivariate-kalman.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses a simulated vehicle and requires no hardware.

## Overview

The [one-dimensional Kalman filter](kalman-filter-1d.md) tracks a single quantity with a scalar mean and variance. Many systems have several quantities that depend on each other. In a vehicle track, position changes at a rate given by velocity, so an error in the velocity estimate becomes an error in the position estimate one step later. A filter that treats the two as independent discards that relationship. The multivariate [Kalman filter](https://en.wikipedia.org/wiki/Kalman_filter) keeps the relationship in its covariance matrix and in a model of how the quantities evolve.[^book-ch06]

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item}
```{figure} images/IMU-28-inertial-measurement-unit.jpg
:alt: A metal and white plastic gimbaled mechanism with red-lit inner assemblies, wiring and mounting brackets, on a table at an exhibition
:width: 70%

An inertial measurement unit, a device that measures a body's acceleration and rotation rate with accelerometers and gyroscopes; its outputs are one input to a state estimate.[^wiki-imu] Photo by VictorAnyakin, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:IMU-28_inertial_measurement_unit.jpg).
```
:::

:::{grid-item}
```{figure} images/Adafruit-GPS-Module-Breakout.jpg
:alt: A small blue circuit board with a square ceramic patch antenna marked GTPA010, a row of labeled pins and surface-mount components
:width: 55%

A GPS receiver module. A receiver computes its position from the signals of several satellites, which supplies the position measurement in the example below.[^wiki-gps] Photo by oomlout, [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Adafruit_GPS_Module_Breakout.jpg).
```
:::

::::

Real vehicles often carry several sensors that measure different quantities. An inertial measurement unit (IMU) reports acceleration and rotation rate, and a satellite receiver reports position.[^wiki-imu][^wiki-gps] Combining sensors so that the result has less uncertainty than any one alone is called sensor fusion, and the Kalman filter is among its algorithms.[^wiki-fusion]

This page follows one example: a vehicle moving along a line, whose position is measured every second with a noise of several meters and whose velocity is never measured, as with a position-only receiver. The data are simulated.

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.stats import chi2

from learning.style import set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes
```

## State vector and covariance matrix

The **state** $\mathbf{x}$ is a column vector that holds every quantity the filter estimates. For the vehicle, $\mathbf{x} = [p, v]^T$, position and velocity. The filter's belief about the state is a [multivariate normal distribution](https://en.wikipedia.org/wiki/Multivariate_normal_distribution), written $\mathcal{N}(\mathbf{x}, \mathbf{P})$, with a mean vector $\mathbf{x}$ and a covariance matrix $\mathbf{P}$.[^wiki-mvn]

For $n$ state variables, the [covariance matrix](https://en.wikipedia.org/wiki/Covariance_matrix) $\mathbf{P}$ is an $n \times n$ symmetric, positive semi-definite matrix. Its diagonal holds the variance of each variable. Each off-diagonal entry is the covariance of a pair of variables, which measures how they vary together.[^wiki-cov]

$$\mathbf{P} = \begin{bmatrix} \sigma_p^2 & \sigma_{pv} \\ \sigma_{pv} & \sigma_v^2 \end{bmatrix}, \qquad \rho = \frac{\sigma_{pv}}{\sigma_p \sigma_v}$$

The [correlation coefficient](https://en.wikipedia.org/wiki/Pearson_correlation_coefficient) $\rho$ rescales the covariance to the range from -1 to 1.[^wiki-pearson] A $\rho$ near 0 means the errors in the two variables are independent. A $\rho$ near 1 means that when the position estimate is too high, the velocity estimate tends to be too high as well.

The belief can be drawn as a **covariance ellipse**, a contour of constant probability density. Its axes are the eigenvectors of $\mathbf{P}$, and its half-lengths are the square roots of the eigenvalues, scaled by a factor $k$. For two dimensions, the contour that contains a probability $q$ has $k^2$ equal to the chi-squared quantile with two degrees of freedom, so $k \approx 2.45$ for $q = 0.95$.[^wiki-mvn] A tilted ellipse indicates correlation.

## Why correlation improves the estimate

The correlation between position and velocity arises in the prediction. If position and velocity are initially independent, the position after one step is $p + v\,\Delta t$, which contains the uncertain velocity, so the predicted position error and velocity error become correlated.[^book-ch05]

The correlation is what allows a position measurement to correct velocity. In one case, the filter predicts a position of 60 m and a velocity of 10 m/s, and the measurement reads 55 m. The position is 5 m behind the prediction. Because the position error and the velocity error are correlated, the likeliest explanation is that the velocity was also lower than predicted, and the update moves both estimates.

```{raw} html
<svg viewBox="0 0 880 330" role="img" aria-label="Kalman filter loop: the predict block applies the transition matrix F and process noise Q, the update block combines the prediction with a measurement z through H and R, and the updated state and covariance feed back to the predict block" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="mkf-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <!-- initial -->
  <rect x="10" y="95" width="120" height="70" rx="8"/>
  <text x="70" y="124" text-anchor="middle" fill="currentColor" stroke="none">Initial</text>
  <text x="70" y="146" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75">x, P</text>
  <path d="M130 130H185" marker-end="url(#mkf-arrow)"/>
  <!-- predict -->
  <rect x="190" y="70" width="230" height="120" rx="8" stroke-width="3"/>
  <text x="305" y="98" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Predict</text>
  <text x="305" y="128" text-anchor="middle" fill="currentColor" stroke="none">x = F x</text>
  <text x="305" y="154" text-anchor="middle" fill="currentColor" stroke="none">P = F P Fᵀ + Q</text>
  <text x="305" y="178" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75" font-size="13">model and process noise</text>
  <path d="M420 130H475" marker-end="url(#mkf-arrow)"/>
  <!-- update -->
  <rect x="480" y="50" width="260" height="160" rx="8" stroke-width="3"/>
  <text x="610" y="78" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Update</text>
  <text x="610" y="106" text-anchor="middle" fill="currentColor" stroke="none">y = z − H x</text>
  <text x="610" y="130" text-anchor="middle" fill="currentColor" stroke="none">K = P Hᵀ (H P Hᵀ + R)⁻¹</text>
  <text x="610" y="154" text-anchor="middle" fill="currentColor" stroke="none">x = x + K y</text>
  <text x="610" y="178" text-anchor="middle" fill="currentColor" stroke="none">P = (I − K H) P</text>
  <!-- measurement in -->
  <rect x="520" y="0" width="180" height="1" stroke="none"/>
  <path d="M610 12V46" marker-end="url(#mkf-arrow)"/>
  <text x="620" y="22" fill="currentColor" stroke="none" opacity=".85">measurement z, noise R</text>
  <!-- output -->
  <path d="M740 130H800" marker-end="url(#mkf-arrow)"/>
  <rect x="805" y="95" width="70" height="70" rx="8"/>
  <text x="840" y="124" text-anchor="middle" fill="currentColor" stroke="none">x, P</text>
  <text x="840" y="146" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75">estimate</text>
  <!-- feedback -->
  <path d="M610 210V280H305V194" stroke-dasharray="6 6" marker-end="url(#mkf-arrow)"/>
  <text x="457" y="305" text-anchor="middle" fill="currentColor" stroke="none" opacity=".85">next time step</text>
</svg>
```

## Model matrices

The filter's design is a set of matrices that state what is known about the system.[^book-ch06]

- $\mathbf{F}$, the state transition matrix, advances the state one step. For constant velocity over an interval $\Delta t$, $p \leftarrow p + v\,\Delta t$ and $v \leftarrow v$.
- $\mathbf{H}$, the measurement function, maps a state to the measurement the sensor would produce. A sensor that reads position gives $\mathbf{H} = [1,\ 0]$, which ignores the velocity.
- $\mathbf{Q}$, the process noise covariance, represents the motion the model omits. A vehicle that accelerates unpredictably is modeled with a random acceleration of variance $\sigma_a^2$ in each step, which gives the matrix below.
- $\mathbf{R}$, the measurement noise covariance, holds the variance of the sensor's noise. It is a $1 \times 1$ matrix $[\sigma_z^2]$ for a single position sensor.

$$\mathbf{F} = \begin{bmatrix} 1 & \Delta t \\ 0 & 1 \end{bmatrix}, \quad \mathbf{H} = \begin{bmatrix} 1 & 0 \end{bmatrix}, \quad \mathbf{Q} = \sigma_a^2 \begin{bmatrix} \Delta t^4/4 & \Delta t^3/2 \\ \Delta t^3/2 & \Delta t^2 \end{bmatrix}$$

This $\mathbf{Q}$ is the discrete white-noise acceleration model.[^book-ch06] Choosing $\mathbf{Q}$ and $\mathbf{R}$ is the main tuning task; see [Designing and tuning Kalman filters](tuning-kalman-filters.md).

## Predict and update

**Predict.** The filter advances the mean with the model and grows the covariance by the process noise.[^wiki-kf]

$$\bar{\mathbf{x}} = \mathbf{F}\mathbf{x}, \qquad \bar{\mathbf{P}} = \mathbf{F}\mathbf{P}\mathbf{F}^T + \mathbf{Q}$$

The term $\mathbf{F}\mathbf{P}\mathbf{F}^T$ is the covariance of the transformed state. It is where the off-diagonal terms appear: with $\mathbf{P} = \mathrm{diag}(\sigma_p^2, \sigma_v^2)$, the product is $\begin{bmatrix} \sigma_p^2 + \Delta t^2\sigma_v^2 & \Delta t\,\sigma_v^2 \\ \Delta t\,\sigma_v^2 & \sigma_v^2 \end{bmatrix}$.

**Update.** The filter compares the measurement with the prediction and weights the difference by the Kalman gain.[^wiki-kf]

$$\mathbf{y} = \mathbf{z} - \mathbf{H}\bar{\mathbf{x}}, \qquad \mathbf{S} = \mathbf{H}\bar{\mathbf{P}}\mathbf{H}^T + \mathbf{R}, \qquad \mathbf{K} = \bar{\mathbf{P}}\mathbf{H}^T\mathbf{S}^{-1}$$

$$\mathbf{x} = \bar{\mathbf{x}} + \mathbf{K}\mathbf{y}, \qquad \mathbf{P} = (\mathbf{I} - \mathbf{K}\mathbf{H})\bar{\mathbf{P}}$$

The residual $\mathbf{y}$ is the part of the measurement the prediction did not explain, and $\mathbf{S}$ is its covariance. The gain $\mathbf{K}$ has one row per state variable. It is large when the prior covariance is large relative to $\mathbf{R}$, so a noisy sensor gets little weight. With $\mathbf{H} = [1,\ 0]$, the second row of $\mathbf{K}$ is $\bar\sigma_{pv}/S$, which is zero when the correlation is zero. The scalar case is in [One-dimensional Kalman filter](kalman-filter-1d.md).

The cell implements both steps and applies them once, with the numbers from the example above: a prior of $50 \pm 2$ m and $10 \pm 3$ m/s with independent errors, a measurement of 55 m, and a sensor noise of 4 m.

```{code-cell} ipython3
def predict(x, P, F, Q):
    """Advance the mean with the model and grow the covariance by the process noise."""
    return F @ x, F @ P @ F.T + Q


def update(x, P, z, H, R):
    """Correct the prediction with a measurement z; return the new x, P and the gain K."""
    y = z - H @ x  # residual
    S = H @ P @ H.T + R  # residual covariance
    K = P @ H.T @ np.linalg.inv(S)  # Kalman gain
    return x + K @ y, (np.eye(len(x)) - K @ H) @ P, K


def ellipse(mean, cov, q=0.95, n=100):
    """Points on the contour that contains probability q of a 2-D normal distribution."""
    vals, vecs = np.linalg.eigh(cov)
    angle = np.linspace(0, 2 * np.pi, n)
    circle = (
        np.sqrt(chi2.ppf(q, 2))
        * np.sqrt(vals)[:, None]
        * np.array([np.cos(angle), np.sin(angle)])
    )
    pts = mean[:, None] + vecs @ circle
    return pts[0], pts[1]


dt = 1.0
F = np.array([[1.0, dt], [0.0, 1.0]])
H = np.array([[1.0, 0.0]])
Q = 0.2**2 * np.array([[dt**4 / 4, dt**3 / 2], [dt**3 / 2, dt**2]])
R = np.array([[4.0**2]])

x0, P0 = np.array([50.0, 10.0]), np.diag([2.0**2, 3.0**2])
x_pred, P_pred = predict(x0, P0, F, Q)
x_post, P_post, K = update(x_pred, P_pred, np.array([55.0]), H, R)
rho = P_pred[0, 1] / np.sqrt(P_pred[0, 0] * P_pred[1, 1])
print(f"predicted {x_pred}, correlation {rho:.2f}")
print(f"gain {K.ravel().round(2)}, updated {x_post.round(2)}")

fig = go.Figure()
fig.add_vrect(
    x0=55 - 4,
    x1=55 + 4,
    opacity=0.15,
    line_width=0,
    annotation_text="Measurement ±4 m",
)
for name, m, C in (
    ("Prior", x0, P0),
    ("Predicted", x_pred, P_pred),
    ("Updated", x_post, P_post),
):
    ex, ey = ellipse(m, C)
    fig.add_scatter(x=ex, y=ey, mode="lines", name=f"{name} (95%)")
    fig.add_scatter(x=[m[0]], y=[m[1]], mode="markers", showlegend=False)
fig.update_xaxes(title_text="Position (m)")
fig.update_yaxes(title_text="Velocity (m/s)")
fig.update_layout(height=420)
fig
```

The prior ellipse is axis-aligned. Prediction shifts it to 60 m, stretches it along position, and tilts it, with a correlation of 0.83. The 5 m residual is nearly a full standard deviation of the measurement noise, so the update moves the position estimate to 57.8 m and, through the tilt, the velocity estimate to 8.4 m/s, although velocity was never measured. The updated ellipse is smaller than the predicted one in both directions.

## Tracking a simulated vehicle

The simulation runs the true vehicle with random accelerations of standard deviation $\sigma_a = 0.3$ m/s², which matches the filter's $\mathbf{Q}$ in form, starting at 0 m and 10 m/s. The sensor measures position with $\sigma_z = 4$ m. The filter starts with the first measurement as position, a velocity of 0 m/s and a deliberately large velocity variance.

```{code-cell} ipython3
rng = np.random.default_rng(7)
steps, sigma_a, sigma_z = 60, 0.3, 4.0
Q = sigma_a**2 * np.array([[dt**4 / 4, dt**3 / 2], [dt**3 / 2, dt**2]])
R = np.array([[sigma_z**2]])

# truth: random acceleration each step; measurements: position plus noise
truth = np.zeros((steps, 2))
truth[0] = [0.0, 10.0]
for k in range(1, steps):
    a = rng.normal(0, sigma_a)
    truth[k] = F @ truth[k - 1] + [0.5 * a * dt**2, a * dt]
z = truth[:, 0] + rng.normal(0, sigma_z, steps)

# filter
x, P = np.array([z[0], 0.0]), np.diag([sigma_z**2, 10.0**2])
est, cov = [x], [P]
for k in range(1, steps):
    x, P = predict(x, P, F, Q)
    x, P, _ = update(x, P, z[k : k + 1], H, R)
    est.append(x)
    cov.append(P)
est = np.array(est)

t = np.arange(steps) * dt
rmse = lambda e: np.sqrt(np.mean(e[10:] ** 2))  # after the first 10 steps
print(
    f"position error: measurements {rmse(z - truth[:, 0]):.2f} m, filter {rmse(est[:, 0] - truth[:, 0]):.2f} m"
)
print(f"velocity error: filter {rmse(est[:, 1] - truth[:, 1]):.2f} m/s")

fig = make_subplots(
    rows=2,
    cols=1,
    shared_xaxes=True,
    vertical_spacing=0.1,
    subplot_titles=("Position", "Velocity (never measured)"),
)
fig.add_scatter(x=t, y=z, mode="markers", name="Measurement", row=1, col=1)
fig.add_scatter(
    x=t, y=truth[:, 0], name="Truth", line=dict(dash="dot"), row=1, col=1
)
fig.add_scatter(x=t, y=est[:, 0], name="Estimate", row=1, col=1)
fig.add_scatter(
    x=t,
    y=truth[:, 1],
    name="Truth",
    line=dict(dash="dot"),
    showlegend=False,
    row=2,
    col=1,
)
fig.add_scatter(x=t, y=est[:, 1], name="Estimate", showlegend=False, row=2, col=1)
fig.update_xaxes(title_text="Time (s)", row=2, col=1)
fig.update_yaxes(title_text="m", row=1, col=1)
fig.update_yaxes(title_text="m/s", row=2, col=1)
fig.update_layout(height=520)
fig
```

After the first ten steps, the position estimate has a root-mean-square error of 2.3 m against 3.4 m for the raw measurements, and the velocity estimate has an error of 0.8 m/s. The velocity estimate leaves its initial error of 10 m/s after the first update. The filter derives the velocity from the sequence of position residuals alone: a run of measurements above the prediction raises the velocity estimate, through the off-diagonal term of $\mathbf{P}$.[^book-ch06]

## The covariance over time

Each ellipse in the next plot is centered on the estimate error, the estimate minus the truth, so the origin is the true state. An estimate whose error lies inside its 95% ellipse is consistent with the filter's claim about its own accuracy.

```{code-cell} ipython3
fig = go.Figure()
for k in (1, 2, 4, 8, 30):
    ex, ey = ellipse(est[k] - truth[k], cov[k])
    fig.add_scatter(x=ex, y=ey, mode="lines", name=f"Step {k}")
    fig.add_scatter(
        x=[est[k, 0] - truth[k, 0]],
        y=[est[k, 1] - truth[k, 1]],
        mode="markers",
        showlegend=False,
    )
fig.add_scatter(
    x=[0], y=[0], mode="markers", marker=dict(symbol="x", size=10), name="Truth"
)
fig.update_xaxes(title_text="Position error (m)")
fig.update_yaxes(title_text="Velocity error (m/s)")
fig.update_layout(height=420)
fig
```

The ellipses shrink and the estimates move toward the origin as measurements accumulate. After the early steps the ellipse stops shrinking: process noise adds covariance at each prediction, and the update removes it, so $\mathbf{P}$ settles to a steady state fixed by $\mathbf{Q}$, $\mathbf{R}$ and the model. A filter with $\mathbf{Q}$ too small for the real motion stays confident while its error grows, a failure covered in [Designing and tuning Kalman filters](tuning-kalman-filters.md).

## Removing the correlation

The role of the off-diagonal term can be tested by deleting it. The next cell runs the same measurements through a filter that sets $\bar\sigma_{pv}$ to zero after every prediction.

```{code-cell} ipython3
x, P = np.array([z[0], 0.0]), np.diag([sigma_z**2, 10.0**2])
est_diag = [x]
for k in range(1, steps):
    x, P = predict(x, P, F, Q)
    P = np.diag(np.diag(P))  # discard the correlation
    x, P, _ = update(x, P, z[k : k + 1], H, R)
    est_diag.append(x)
est_diag = np.array(est_diag)

fig = go.Figure()
fig.add_scatter(x=t, y=est[:, 1] - truth[:, 1], name="With correlation")
fig.add_scatter(x=t, y=est_diag[:, 1] - truth[:, 1], name="Correlation discarded")
fig.update_xaxes(title_text="Time (s)")
fig.update_yaxes(title_text="Velocity error (m/s)")
fig.update_layout(height=320)
fig
```

Without the correlation, the second row of $\mathbf{K}$ is zero, so the velocity estimate never changes from its initial value of 0 m/s and its error stays near the true velocity of about 10 m/s. The measurement still corrects position, but the filter cannot learn a hidden variable from a variable it observes. A matrix with off-diagonal terms is what makes velocity observable from position measurements alone.[^book-ch06]

## Practical points

The covariance should be initialized with a large variance for the unknown states, so that early measurements dominate; the example uses a velocity standard deviation of 10 m/s. The update's covariance form $(\mathbf{I} - \mathbf{K}\mathbf{H})\bar{\mathbf{P}}$ is correct only for the optimal gain and is less numerically stable than the Joseph form, $(\mathbf{I} - \mathbf{K}\mathbf{H})\bar{\mathbf{P}}(\mathbf{I} - \mathbf{K}\mathbf{H})^T + \mathbf{K}\mathbf{R}\mathbf{K}^T$, which applications often use.[^wiki-kf] A model with acceleration as a third state, or with a nonlinear $\mathbf{F}$ or $\mathbf{H}$ such as a range-and-bearing sensor, extends the same equations; the nonlinear case is in [Nonlinear filtering: EKF and UKF](nonlinear-filters.md). [Smoothing](smoothing.md) uses later measurements to refine earlier estimates.

## Kalman filtering in Nominal

Position and velocity are channels in recorded test data, and a filter's estimate, such as a smoothed velocity derived from a noisy position channel, is a new channel computed from existing ones. See [Derived channels](../../derived-channels.md) for computing channels in Nominal, [Time series data](../../time-series-data.md) for how channels are stored, and [Measurement quality](../../measurement-quality.md) and [Sensors and instrumentation](../../sensors-and-instrumentation.md) for the sensor noise that sets $\mathbf{R}$. [Statistical analysis](../../statistical-analysis.md) covers variance and correlation of recorded channels, which can estimate $\mathbf{R}$ from a stationary recording.

## Further reading

- [Multivariate Gaussians](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/master/05-Multivariate-Gaussians.ipynb) and [Multivariate Kalman Filters](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/master/06-Multivariate-Kalman-Filters.ipynb), the book chapters this page condenses.
- On Wikipedia: [Kalman filter](https://en.wikipedia.org/wiki/Kalman_filter), [Multivariate normal distribution](https://en.wikipedia.org/wiki/Multivariate_normal_distribution), [Covariance matrix](https://en.wikipedia.org/wiki/Covariance_matrix), [Sensor fusion](https://en.wikipedia.org/wiki/Sensor_fusion), [Inertial measurement unit](https://en.wikipedia.org/wiki/Inertial_measurement_unit) and [Global Positioning System](https://en.wikipedia.org/wiki/Global_Positioning_System).
- Greg Welch and Gary Bishop, [An Introduction to the Kalman Filter](https://www.cs.cmu.edu/~motionplanning/papers/sbp_papers/kalman/welch_intro_kalman.pdf), a University of North Carolina technical report, as hosted by Carnegie Mellon University.
- [One-dimensional Kalman filter](kalman-filter-1d.md), the scalar case, and [Designing and tuning Kalman filters](tuning-kalman-filters.md), on choosing $\mathbf{Q}$ and $\mathbf{R}$.

## References

[^book-ch05]: Roger R. Labbe Jr., "Multivariate Gaussians," in [Kalman and Bayesian Filters in Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/master/05-Multivariate-Gaussians.ipynb): covariance, correlation, and using correlation to improve an estimate. Text licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), code MIT. Accessed 2026-12-07.

[^book-ch06]: Roger R. Labbe Jr., "Multivariate Kalman Filters," in [Kalman and Bayesian Filters in Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/master/06-Multivariate-Kalman-Filters.ipynb): the state, transition, measurement and noise matrices, and the effect of hidden variables. Text licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), code MIT. Accessed 2026-12-07.

[^wiki-kf]: [Kalman filter](https://en.wikipedia.org/wiki/Kalman_filter), Wikipedia: the predict and update equations, the Kalman gain, the usual covariance update, valid only for the optimal gain, and the Joseph form, which is numerically more stable. Accessed 2026-12-07. Licensed CC BY-SA 4.0.

[^wiki-mvn]: [Multivariate normal distribution](https://en.wikipedia.org/wiki/Multivariate_normal_distribution), Wikipedia: the mean vector and covariance matrix, and the ellipse of points within a chi-squared quantile of the mean. Accessed 2026-12-07. Licensed CC BY-SA 4.0.

[^wiki-cov]: [Covariance matrix](https://en.wikipedia.org/wiki/Covariance_matrix), Wikipedia: a symmetric, positive semi-definite matrix with the variances on its diagonal. Accessed 2026-12-07. Licensed CC BY-SA 4.0.

[^wiki-pearson]: [Pearson correlation coefficient](https://en.wikipedia.org/wiki/Pearson_correlation_coefficient), Wikipedia: the covariance divided by the product of the standard deviations, from -1 to 1. Accessed 2026-12-07. Licensed CC BY-SA 4.0.

[^wiki-imu]: [Inertial measurement unit](https://en.wikipedia.org/wiki/Inertial_measurement_unit), Wikipedia: a device that measures a body's specific force and angular rate with accelerometers and gyroscopes, used in inertial navigation systems. Accessed 2026-12-07. Licensed CC BY-SA 4.0.

[^wiki-gps]: [Global Positioning System](https://en.wikipedia.org/wiki/Global_Positioning_System), Wikipedia: a receiver computes its position from the time of arrival of signals from satellites. Accessed 2026-12-07. Licensed CC BY-SA 4.0.

[^wiki-fusion]: [Sensor fusion](https://en.wikipedia.org/wiki/Sensor_fusion), Wikipedia: combining sensor data so the result has less uncertainty than any source alone; the Kalman filter is listed among its algorithms, and GPS and inertial data are fused with an extended Kalman filter. Accessed 2026-12-07. Licensed CC BY-SA 4.0.
