---
icon: sliders
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 4. Designing and tuning Kalman filters
{.lead}
Designing a [Kalman filter](https://en.wikipedia.org/wiki/Kalman_filter) means choosing its state, model and noise covariances, and tuning means checking with its residuals that these choices agree with the data.

{download}`This page as a notebook <tuning-kalman-filters.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses simulated data and requires no hardware.

```{youtube-short} 6YOb7TQpcYs
:title: Kalman filter tuning, explained
:length: 1:35
:uploaded: 2026-12-18T05:21:56-08:00
:description: How the process noise Q changes a Kalman filter's estimate, and how to check Q with the residuals, with a rocket sled on a track as the example.
```

## How to tune a Kalman filter

Tuning a Kalman filter means adjusting the measurement noise R and the process noise Q until the filter's performance stays within the bounds its own covariance predicts.[^kbf-design]

1. Set R from the sensor. Start from the manufacturer's specification, then check it against recorded data, because real sensors rarely perform to spec.[^wiki-mu][^kbf-design]
2. Size Q to the motion the model leaves out. If Q is too small, the filter is overconfident in its prediction and diverges. If it is too large, the noise in the measurements unduly influences the estimate.[^kbf-math]
3. Run the filter on representative data and plot the residuals, the difference between each measurement and its prediction. When the filter works optimally, they are white noise.[^wiki-kalman]
4. Adjust Q and run again. Choosing it is not an exact science, and takes experiments with representative data.[^kbf-design]

## Overview

The filter equations are in [Multivariate Kalman filter](multivariate-kalman.md), and the scalar case is in [One-dimensional Kalman filter](kalman-filter-1d.md). They are fixed. What differs between applications is the model: the state $\mathbf x$, the matrices $\mathbf F$, $\mathbf H$, $\mathbf Q$ and $\mathbf R$, and the starting values $\hat{\mathbf x}_0$ and $\mathbf P_0$. A filter with correct equations and a poor model gives poor estimates, and in the worst case diverges.[^kbf-design]

```{figure} images/Thermocouple-Multiplexer-Agilent.jpg
:alt: An open plug-in module, a green circuit board with a row of 20 numbered screw terminals, a row of small cream-colored relays, integrated circuits, and a bundle of green twisted wires entering from the right, inside a gray plastic housing
:width: 90%

A 20-channel thermocouple multiplexer module, a plug-in card for a data acquisition system that routes many sensor channels to one measuring instrument.[^wiki-daq] The noise and accuracy of such a measurement chain are stated in the manufacturer's specification, which supplies the starting value of $\mathbf R$.[^wiki-mu] Photo by Harke. Public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File%3AThermocouple_Multiplexer_Agilent.jpg).
```

The example used on this page is a cart on a track. A position sensor with a standard deviation of 0.5 m reports every 0.1 s. The cart cruises, accelerates at 1 m/s² for 8 s, cruises, and brakes at 1 m/s² for 8 s. The filter estimates position and velocity.

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.stats import chi2

from learning.style import set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes
```

## Choosing the state and the model

The state holds the quantities the filter reports and the derivatives needed to predict them. A model of order one, position and velocity, predicts that velocity stays constant between samples. A model of order two adds acceleration and predicts that acceleration stays constant. A model of order zero, position only, predicts no motion.[^kbf-design]

The order follows the physics of the object. A model of lower order than the motion lags: a constant-velocity filter on an accelerating cart always trails it. A model of higher order than the motion adds an estimated quantity that is mostly noise, which raises the variance of the estimates. Because every real velocity varies a little, the usual choice is the lowest order whose unmodeled part can be treated as process noise, with $\mathbf Q$ sized to cover it.[^kbf-design] The cart above has piecewise constant acceleration, and a constant-velocity model with process noise is adequate.

Only part of the state needs a sensor. Velocity is not measured on the cart, and the filter infers it from the change in position, which is possible because the state is [observable](https://en.wikipedia.org/wiki/Observability) from the measurements: observability is a measure of how well the internal states of a system can be inferred from its outputs.[^wiki-observability] The measurement matrix $\mathbf H = [1\;\,0]$ selects the observed component.

## Discretizing the model

A physical model is continuous: $\dot{\mathbf x} = \mathbf A\mathbf x + \mathbf B\mathbf u + \mathbf w$. The filter needs the discrete form over a step $\Delta t$, and the transition matrix is the matrix exponential, $\mathbf F = e^{\mathbf A \Delta t}$.[^kbf-math] For position and velocity this gives $\mathbf F = \begin{bmatrix}1 & \Delta t\\ 0 & 1\end{bmatrix}$. Discretization is the general process of converting a continuous model into a discrete one.[^wiki-discretization] Numerical methods such as the one by Van Loan compute $\mathbf F$ and $\mathbf Q$ together when no closed form is convenient.[^kbf-math]

The process noise $\mathbf Q$, the covariance of the random disturbance on the state (a [covariance matrix](https://en.wikipedia.org/wiki/Covariance_matrix)), represents the motion the model does not describe, and the book calls its design among the hardest parts of filter design.[^kbf-math] Two standard models exist. In the continuous white noise model, the highest derivative is driven by white noise of spectral density $q$. In the discrete white noise acceleration model, the acceleration is constant within each step but independent between steps, with variance $\sigma_a^2$. The noise enters through the gain vector $\boldsymbol\Gamma = [\tfrac12\Delta t^2\;\;\Delta t]^\mathsf T$, so that $\mathbf Q = \sigma_a^2\,\boldsymbol\Gamma\boldsymbol\Gamma^\mathsf T$:

$$\mathbf Q = \sigma_a^2\begin{bmatrix}\tfrac14\Delta t^4 & \tfrac12\Delta t^3\\ \tfrac12\Delta t^3 & \Delta t^2\end{bmatrix}$$

The continuous model gives $q\begin{bmatrix}\Delta t^3/3 & \Delta t^2/2\\ \Delta t^2/2 & \Delta t\end{bmatrix}$ instead. Neither is exact, and the book recommends choosing by experiment.[^kbf-math] The discrete form is easier to set, because $\sigma_a$ is in the units of acceleration and can be chosen from the size of the maneuvers expected. A common simplification keeps only the last diagonal term of $\mathbf Q$ and sets the rest to zero, which holds for small $\Delta t$ but needs checking against the application.[^kbf-math] For a constant-acceleration model, $\boldsymbol\Gamma = [\tfrac12\Delta t^2\;\;\Delta t\;\;1]^\mathsf T$ and the noise drives the jerk.

## Measurement noise and the initial state

The measurement noise $\mathbf R$ is the variance of the sensor's error. Input estimates for an uncertainty analysis come from manufacturers' specifications and from the analysis of measurement data, the Type B and Type A evaluations of [measurement uncertainty](https://en.wikipedia.org/wiki/Measurement_uncertainty).[^wiki-mu] The first source is therefore the sensor's or instrument's specification, which gives a noise density, a standard deviation or an accuracy class; [Measurement quality](../../measurement-quality.md) and [Sensors and instrumentation](../../sensors-and-instrumentation.md) cover how these are stated. The second is data: the variance of readings from a stationary target, taken with the sensor in its real installation. Real sensors seldom behave exactly as specified, and noise can be non-Gaussian or correlated in time, which breaks the filter's assumptions.[^kbf-design] For several independent axes, $\mathbf R$ is diagonal.

The initial state $\hat{\mathbf x}_0$ is the best available guess, usually the first measurement for position and zero for velocity. The initial covariance $\mathbf P_0$ states how much that guess is trusted. The filter's invariants hold when $\hat{\mathbf x}_0$ and $\mathbf P_0$ accurately reflect the distribution of the initial state, which is the criterion for choosing $\mathbf P_0$.[^wiki-kalman] When the guess is a pure guess, the book sets $\mathbf P_0$ to a large value.[^kbf-design] A larger $\mathbf P_0$ gives a larger first gain, so early measurements weigh more. On the cart, $\mathbf P_0 = \mathrm{diag}(\sigma_r^2,\,25)$ sets the position uncertainty to the sensor's and the velocity uncertainty to 5 m/s.

## A filter with a diagnostic output

The implementation below is a plain NumPy filter. It returns the estimates, the residuals $\mathbf y_k = \mathbf z_k - \mathbf H\bar{\mathbf x}_k$ and their covariances $\mathbf S_k = \mathbf H\bar{\mathbf P}_k\mathbf H^\mathsf T + \mathbf R$. The covariance update uses the Joseph form, described in [Numerical care](#numerical-care).

```{code-cell} ipython3
dt, n, sig_r = 0.1, 400, 0.5
t = np.arange(n) * dt

# True motion: cruise, accelerate at +1 m/s^2, cruise, brake at -1 m/s^2
rng = np.random.default_rng(7)
acc = np.where((t >= 8) & (t < 16), 1.0, 0.0) + np.where(
    (t >= 26) & (t < 34), -1.0, 0.0
)
vel = np.cumsum(acc) * dt
pos = np.cumsum(vel) * dt
z = pos + rng.normal(0, sig_r, n)  # position sensor, sigma_r = 0.5 m

F = np.array([[1, dt], [0, 1]])
H = np.array([[1.0, 0.0]])
R = np.array([[sig_r**2]])
I2 = np.eye(2)


def q_dwna(sigma_a):
    """Process noise of the discrete white noise acceleration model."""
    return sigma_a**2 * np.array([[dt**4 / 4, dt**3 / 2], [dt**3 / 2, dt**2]])


def kalman(z, sigma_a):
    """Run the filter. Return estimates, residuals y and residual variances S."""
    x, P, Q = np.array([z[0], 0.0]), np.diag([sig_r**2, 25.0]), q_dwna(sigma_a)
    xs, ys, Ss = [], [], []
    for zk in z:
        x, P = F @ x, F @ P @ F.T + Q  # predict
        y = zk - (H @ x)[0]  # innovation
        S = (H @ P @ H.T + R)[0, 0]  # its predicted variance
        K = (P @ H.T / S).ravel()
        x = x + K * y
        A = I2 - np.outer(K, H)
        P = A @ P @ A.T + np.outer(K, K) * R[0, 0]  # Joseph form
        xs.append(x), ys.append(y), Ss.append(S)
    return np.array(xs), np.array(ys), np.array(Ss)
```

## Q too small, right and too large

The same measurements are filtered with three values of $\sigma_a$. The plot shows the velocity estimate, which is not measured and shows the effect of $\mathbf Q$ most clearly.

```{code-cell} ipython3
cases = {
    "σₐ = 0.05 (too small)": 0.05,
    "σₐ = 1.5 (adequate)": 1.5,
    "σₐ = 30 (too large)": 30.0,
}
fig = make_subplots(rows=1, cols=3, shared_yaxes=True, subplot_titles=list(cases))
for col, sigma_a in enumerate(cases.values(), start=1):
    est, _, _ = kalman(z, sigma_a)
    fig.add_scatter(
        x=t,
        y=vel,
        name="True velocity",
        line=dict(dash="dot"),
        showlegend=col == 1,
        legendgroup="t",
        row=1,
        col=col,
    )
    fig.add_scatter(
        x=t,
        y=est[:, 1],
        name="Estimate",
        showlegend=col == 1,
        legendgroup="e",
        row=1,
        col=col,
    )
fig.update_xaxes(title_text="Time (s)")
fig.update_yaxes(title_text="Velocity (m/s)", col=1)
fig.update_layout(height=340)
fig
```

With $\mathbf Q$ too small, the filter treats its constant-velocity prediction as nearly certain. The gain falls toward zero, the measurements are down-weighted, and the estimate lags the true motion by seconds. If the model is wrong for long enough, the estimate drifts away from the data while the covariance $\mathbf P$ stays small, so the filter reports high confidence in a wrong answer. That is divergence.[^kbf-design] With $\mathbf Q$ too large, the filter trusts the model so little that it passes most of the measurement noise into the estimate, which shows as jitter, most visible in the unmeasured velocity. A $\mathbf Q$ that fits the maneuver tracks the changes with a small lag and little noise.

## Reading the residuals

The [innovation](https://en.wikipedia.org/wiki/Innovation_(signal_processing)) $\mathbf y_k$ is the part of each measurement that the prediction did not explain. When the model, $\mathbf Q$ and $\mathbf R$ are right, $\mathbf y_k$ is zero-mean, white (uncorrelated in time) Gaussian noise with covariance $\mathbf S_k$.[^wiki-kalman] Three checks follow.

- **Bounds.** About 95% of the normalized residuals $y_k/\sqrt{S_k}$ lie within $\pm 2$, and about 99.7% within $\pm 3$.
- **Whiteness.** The autocorrelation of the normalized residuals is near zero at every lag other than zero. Over $N$ samples its standard error is about $1/\sqrt N$, so values beyond $\pm 2/\sqrt N$ are significant. Long runs of one sign show an unmodeled trend.
- **Consistency (NIS).** The normalized innovation squared, $\epsilon_k = \mathbf y_k^\mathsf T\mathbf S_k^{-1}\mathbf y_k$, follows a [chi-squared distribution](https://en.wikipedia.org/wiki/Chi-squared_distribution) with as many degrees of freedom as the measurement has components, because it is a sum of squares of standardized Gaussian variables.[^wiki-chi2] Its expected value is that number, which is one for the cart, so its average over time is compared with one.

The related normalized estimation error squared, $\tilde{\mathbf x}^\mathsf T\mathbf P^{-1}\tilde{\mathbf x}$, tests the covariance $\mathbf P$ itself but needs the true state, so it applies to simulations.[^kbf-design] The innovation tests need only the data and apply to recorded telemetry.

```{code-cell} ipython3
def consistency(y, S):
    """Normalized residuals, mean NIS, fraction within 2 sigma, lag-1 autocorrelation."""
    e = y / np.sqrt(S)
    return e, np.mean(e**2), np.mean(np.abs(e) < 2), np.corrcoef(e[1:], e[:-1])[0, 1]


fig = make_subplots(
    rows=1, cols=2, shared_yaxes=True, subplot_titles=("σₐ = 0.05", "σₐ = 1.5")
)
for col, sigma_a in enumerate((0.05, 1.5), start=1):
    _, y, S = kalman(z, sigma_a)
    e, nis, inside, rho = consistency(y, S)
    fig.add_scatter(
        x=t,
        y=e,
        mode="markers",
        marker=dict(size=4),
        showlegend=False,
        row=1,
        col=col,
    )
    for bound in (-2, 2):
        fig.add_hline(y=bound, line_dash="dash", row=1, col=col)
    fig.layout.annotations[
        col - 1
    ].text += f": NIS {nis:.1f}, {inside:.0%} within ±2, lag-1 r = {rho:.2f}"
fig.update_xaxes(title_text="Time (s)")
fig.update_yaxes(title_text="Normalized residual", col=1)
fig.update_layout(height=340)
fig
```

The residuals of the small-$\mathbf Q$ filter are far outside the bounds during both maneuvers and almost perfectly correlated from one step to the next, which indicates a model that cannot follow the motion. The residuals of the adequate filter sit inside the bounds, with an NIS near one.

## Sweeping Q

Because the tests need no ground truth, they can be evaluated across a range of $\sigma_a$. The sweep below also plots the velocity error against the simulated truth, available here only because the data are simulated. The shaded band is the 95% interval of the mean NIS over $N$ samples if the filter is consistent, from the chi-squared distribution.

```{code-cell} ipython3
sigmas = np.logspace(-2, 2, 25)
nis, rms = [], []
for s in sigmas:
    est, y, S = kalman(z, s)
    nis.append(consistency(y, S)[1])
    rms.append(np.sqrt(np.mean((est[:, 1] - vel) ** 2)))
lo, hi = (
    chi2.ppf([0.025, 0.975], n) / n
)  # 95% interval for the mean of N chi-squared(1) values

fig = make_subplots(
    rows=1,
    cols=2,
    subplot_titles=("Mean NIS (target 1)", "Velocity error against truth"),
)
fig.add_scatter(x=sigmas, y=nis, name="Mean NIS", row=1, col=1)
fig.add_hrect(y0=lo, y1=hi, opacity=0.2, line_width=0, row=1, col=1)
fig.add_scatter(x=sigmas, y=rms, name="RMS velocity error (m/s)", row=1, col=2)
fig.update_xaxes(title_text="σₐ (m/s²)", type="log")
fig.update_yaxes(type="log", col=1)
fig.update_layout(height=340)
fig
```

The mean NIS falls from several hundred toward one as $\sigma_a$ grows, and drops below one when $\mathbf Q$ is too large, because $\mathbf S = \mathbf H\bar{\mathbf P}\mathbf H^\mathsf T + \mathbf R$ then overstates the residual spread. The true error is smallest in a broad minimum, and the NIS reaches one near its left edge. A consistent filter does not have to be the most accurate one: NIS checks that the filter's stated uncertainty matches its actual error, and a $\mathbf Q$ a little above the consistent value often reduces error further, at the price of an overstated $\mathbf P$. The residual checks therefore select a range of acceptable $\mathbf Q$ values, and the application's need for smoothness or for responsiveness sets the choice within it.

## A tuning procedure

The diagram shows the order in which the checks are applied. A failed bound check with correlated residuals points to the model or to a $\mathbf Q$ that is too small. A mean NIS below one means that $\mathbf S$ overstates the residual spread, and since $\mathbf S$ grows with both $\mathbf Q$ and $\mathbf R$, either may be too large; this follows from the definition of $\mathbf S$ and is not a rule from the cited sources. A single outlier in otherwise good residuals is a bad measurement, which gating handles by rejecting measurements whose normalized residual is far outside the bounds.[^kbf-design]

```{raw} html
<svg viewBox="0 0 880 270" role="img" aria-label="A tuning loop: set R from the sensor, set Q from the expected maneuvers, run the filter, test the residuals, and adjust the model or Q" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="tk-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <rect x="10" y="40" width="150" height="70" rx="8"/>
  <text x="85" y="70" text-anchor="middle" fill="currentColor" stroke="none">Set R</text>
  <text x="85" y="92" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">sensor specification</text>
  <path d="M160 75H200" marker-end="url(#tk-arrow)"/>
  <rect x="205" y="40" width="150" height="70" rx="8"/>
  <text x="280" y="70" text-anchor="middle" fill="currentColor" stroke="none">Set F, Q, P0</text>
  <text x="280" y="92" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">physics, maneuvers</text>
  <path d="M355 75H395" marker-end="url(#tk-arrow)"/>
  <rect x="400" y="40" width="150" height="70" rx="8"/>
  <text x="475" y="70" text-anchor="middle" fill="currentColor" stroke="none">Run the filter</text>
  <text x="475" y="92" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">y and S at each step</text>
  <path d="M550 75H590" marker-end="url(#tk-arrow)"/>
  <rect x="595" y="25" width="275" height="100" rx="8" stroke-width="3"/>
  <text x="732" y="55" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Test the residuals</text>
  <text x="732" y="78" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">within ±2σ and ±3σ</text>
  <text x="732" y="97" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">white (autocorrelation near 0)</text>
  <text x="732" y="116" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">mean NIS near its degrees of freedom</text>
  <path d="M732 125V175" marker-end="url(#tk-arrow)"/>
  <text x="742" y="155" fill="currentColor" stroke="none" opacity=".7" font-size="13">fail</text>
  <rect x="595" y="180" width="275" height="70" rx="8"/>
  <text x="732" y="206" text-anchor="middle" fill="currentColor" stroke="none" font-size="14">Correlated, NIS above 1: model or Q</text>
  <text x="732" y="230" text-anchor="middle" fill="currentColor" stroke="none" font-size="14">NIS below 1: Q or R too large</text>
  <path d="M595 215H280V115" stroke-dasharray="6 6" marker-end="url(#tk-arrow)"/>
  <text x="440" y="207" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">revise the model or Q, then re-run</text>
  <text x="732" y="145" text-anchor="end" fill="currentColor" stroke="none" opacity=".7" font-size="13" transform="translate(130 0)">pass: use the filter</text>
</svg>
```

## Numerical care

The textbook covariance update, $\mathbf P = (\mathbf I - \mathbf K\mathbf H)\bar{\mathbf P}$, subtracts nearly equal quantities when the measurement is precise. Rounding can then make $\mathbf P$ asymmetric or give it a negative eigenvalue, after which the filter's gain is meaningless. The Joseph form, $\mathbf P = (\mathbf I - \mathbf K\mathbf H)\bar{\mathbf P}(\mathbf I - \mathbf K\mathbf H)^\mathsf T + \mathbf K\mathbf R\mathbf K^\mathsf T$, is symmetric by construction and stays positive semi-definite for any gain. It is more stable numerically, which is why many applications use it.[^wiki-kalman][^kbf-math] A $\mathbf P$ whose diagonal turns negative, or whose off-diagonal terms stop matching, shows that the update has lost accuracy. Both are inexpensive checks for a running filter.

## Tuning in Nominal

A filtered channel can be treated as a derived channel computed from a raw one, as in [Derived channels](../../derived-channels.md). The residual $y_k$ and the normalized residual are themselves derived channels, and plotting them beside the raw telemetry on a shared time axis, as in [Time series data](../../time-series-data.md), shows where the filter and the sensor disagree. Residual excursions that coincide with sensor dropouts or saturation point to a data-quality problem rather than a model error; [Measurement quality](../../measurement-quality.md) covers those checks, and [Statistical analysis](../../statistical-analysis.md) covers outliers and run checks on a series.

The raw channel comes from acquisition hardware. [instro](https://instro.nominal.io)'s [data acquisition interface](https://instro.nominal.io/daq/) lists the supported devices and the channel aliases that name them, and [Sensors and instrumentation](../../sensors-and-instrumentation.md) covers how a signal becomes a channel and how to choose a sensor.[^instro-daq]

## Questions

### What do Q and R mean in a Kalman filter?

Q is the covariance of the process noise, the random disturbance on the state. R is the covariance of the observation noise, the error of the sensor.[^wiki-kalman]

### What happens if Q is too small or too large?

If Q is too small, the filter is overconfident in its prediction model and diverges from the actual solution. If Q is too large, the noise in the measurements unduly influences the filter and it performs sub-optimally.[^kbf-math]

### How do I choose R?

Start from the manufacturer's specification for the sensor, then analyze measurement data.[^wiki-mu] Check the specification against data, because real sensors rarely perform to spec and rarely in a Gaussian manner.[^kbf-design]

### What should the initial covariance P be?

When the initial state is a pure guess, set P to a large value.[^kbf-design] When more is known, set P to reflect the distribution of the initial state.[^wiki-kalman]

### How do I know a Kalman filter is tuned well?

Look at its residuals. When the filter works optimally, the innovation sequence is white noise.[^wiki-kalman] When it performs correctly, 99% of the residuals fall within three standard deviations.[^kbf-design]

### What is the difference between NIS and NEES?

NIS, the normalized innovation squared, scales each innovation by its predicted covariance S, so it needs only the measurements. NEES, the normalized estimated error squared, scales the error in the state by P. It needs the true state, so it is only possible in simulations, where its average should be less than the number of state variables.[^kbf-design]

### Can Q and R be estimated automatically?

Yes. Good estimates of Q and R are difficult to get, and methods exist to estimate them from data. One is the autocovariance least-squares technique, which uses the time-lagged autocovariances of routine operating data.[^wiki-kalman]

### Is a higher-order model safer?

No. A filter of higher order than the physical process often diverges and never recovers. A filter of lower order lags, and more process noise can account for the lag to an extent.[^kbf-design]

## Further reading

- [Kalman and Bayesian Filters in Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python), chapters 7 and 8, the source of this page.
- [Kalman filter](https://en.wikipedia.org/wiki/Kalman_filter) on Wikipedia, with sections on the Joseph form, the innovation and the estimation of the noise covariances.
- [Discretization](https://en.wikipedia.org/wiki/Discretization), [Chi-squared distribution](https://en.wikipedia.org/wiki/Chi-squared_distribution), [Innovation (signal processing)](https://en.wikipedia.org/wiki/Innovation_(signal_processing)), [Covariance matrix](https://en.wikipedia.org/wiki/Covariance_matrix), [Observability](https://en.wikipedia.org/wiki/Observability), [Measurement uncertainty](https://en.wikipedia.org/wiki/Measurement_uncertainty) and [Data acquisition](https://en.wikipedia.org/wiki/Data_acquisition) on Wikipedia.
- [Smoothing](smoothing.md), on using later measurements to refine the estimates after the fact.
- [Nonlinear filtering: EKF and UKF](nonlinear-filters.md), where the same residual checks apply.
- [instro data acquisition interface](https://instro.nominal.io/daq/) and [Sensors and instrumentation](../../sensors-and-instrumentation.md).

## References

[^kbf-design]: Roger R. Labbe Jr., "Designing Kalman Filters," in [Kalman and Bayesian Filters in Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/master/08-Designing-Kalman-Filters.ipynb): filter order, initial conditions, evaluating performance with residuals, gating, sensors that do not perform to spec, NEES and likelihood, and divergence. Text licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), code MIT. Accessed 2026-12-07.

[^kbf-math]: Roger R. Labbe Jr., "Kalman Filter Math," in [Kalman and Bayesian Filters in Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/master/07-Kalman-Filter-Math.ipynb): the state-space model, the matrix exponential, Van Loan's method, process noise models, the effect of a $\mathbf Q$ that is too small or too large, and the Joseph form. CC BY 4.0. Accessed 2026-12-07.

[^wiki-kalman]: [Kalman filter](https://en.wikipedia.org/wiki/Kalman_filter), Wikipedia: $\mathbf Q$ and $\mathbf R$ are the covariances of the process noise and the observation noise, the innovation sequence of an optimal filter is white noise, the invariants hold when the initial state and covariance reflect the initial distribution, good estimates of the noise covariances are difficult to get and the autocovariance least-squares technique estimates them from data, and the Joseph form is numerically more stable. CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-discretization]: [Discretization](https://en.wikipedia.org/wiki/Discretization), Wikipedia: the process of transferring continuous models and equations into discrete counterparts. CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-chi2]: [Chi-squared distribution](https://en.wikipedia.org/wiki/Chi-squared_distribution), Wikipedia: the sum of the squares of $k$ independent standard normal variables follows a chi-squared distribution with $k$ degrees of freedom. CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-observability]: [Observability](https://en.wikipedia.org/wiki/Observability), Wikipedia: a measure of how well the internal states of a system can be inferred from knowledge of its external outputs; introduced by Rudolf Kálmán. CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-mu]: [Measurement uncertainty](https://en.wikipedia.org/wiki/Measurement_uncertainty), Wikipedia: estimates of input quantities are obtained from certificates, manufacturers' specifications and the analysis of measurement data (Type B and Type A evaluation). CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-daq]: [Data acquisition](https://en.wikipedia.org/wiki/Data_acquisition), Wikipedia: DAQ hardware often contains a multiplexer, an ADC and other components. CC BY-SA 4.0. Accessed 2026-12-07.

[^instro-daq]: [Data Acquisition (DAQ)](https://instro.nominal.io/daq/), instro documentation: `InstroDAQ` is a hardware abstraction layer for data acquisition devices, with drivers for DewesoftX, Keysight 34980A, LabJack T-series, Measurement Computing and National Instruments devices, analog and digital input and output, and aliases that map vendor channel names, such as `AIN0`, to logical names, such as `temperature_sensor`. Accessed 2026-12-07.
