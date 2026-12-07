---
icon: pulse
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 7. Smoothing
{.lead}
A smoother estimates the state of a system at a past time using measurements taken after that time as well as before it. Because it uses future data, a smoother is more accurate than a Kalman filter at the same time step, and it applies to recorded data or to a live signal that is allowed to lag.

{download}`This page as a notebook <smoothing.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses a simulated position log and requires no hardware.

## Overview

A [Kalman filter](https://en.wikipedia.org/wiki/Kalman_filter) is recursive. Its estimate at step $k$ is computed from the estimate at step $k-1$ and the measurement at step $k$, so it depends on every earlier measurement, with the most recent weighted most. It never uses a measurement that arrives later.[^book-smoothing] That restriction, called causality, is what allows the filter to run live. It also limits the filter's accuracy, as the next section shows. The filters themselves are covered in [One-dimensional Kalman filter](kalman-filter-1d.md) and [Multivariate Kalman filter](multivariate-kalman.md).

```{figure} images/wood-anderson-seismograph-recorder.jpg
:alt: A black-and-white photograph of a large metal drum with a wheel-shaped spoked end, geared to a shaft on the right, on a dark base with wires, a small knob and a ruler in front, and a battery box at the lower left
:width: 60%

A Wood-Anderson seismograph recorder, whose synchronous AC motor turns the drum at a constant 1 mm per second. A seismograph is a seismometer joined to a recording device; its output, a seismogram, was formerly recorded on paper and is now recorded and processed digitally.[^wiki-seismometer] A seismogram is a record of ground motion as a function of time, the kind of finished recording to which a fixed-interval smoother applies.[^wiki-seismogram] Photo by the US Bureau of Reclamation, [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Wood-Anderson_seismograph_recorder,_with_synchronous_AC_motor_that_drives_its_drum_at_a_constant_speed_of_1_mm_per_second._-TuesdayTrivia_(34675162556).jpg).
```

A [smoother](https://en.wikipedia.org/wiki/Smoothing_problem_(stochastic_processes)) adds the measurements after step $k$ to the estimate for step $k$. The measurement at $k+1$ has the most effect, the one at $k+2$ less, and so on.[^book-smoothing] The result is the best estimate that the model and all of the data support, not a low-pass filtered version of the data. A low-pass filter removes real variation as readily as noise, whereas a smoother keeps the variation that the system model permits.[^book-smoothing] Model-free smoothing in the statistical sense, such as a [moving average](https://en.wikipedia.org/wiki/Moving_average) or a [Savitzky-Golay filter](https://en.wikipedia.org/wiki/Savitzky%E2%80%93Golay_filter), instead averages or fits a low-degree polynomial to the points in a window of the data.[^wiki-moving][^wiki-sg] The Kalman smoothers on this page also use a model of the system.[^wiki-smoothing-problem]

## Why future data matters

A position log is flat near 10.0 and then shows a single reading of 11.4. A filter that has seen only the past cannot decide what that reading means. The aircraft or actuator may have started to move some time ago, with earlier readings too noisy to show it. It may be moving now, with a noisy reading. It may be stationary, with an outlier. The filter weights the reading by its Kalman gain and carries on.[^book-smoothing]

The plot shows two possible continuations of the same log. Readings that keep climbing identify the jump as the start of a move. Readings that return to 10.0 identify it as noise. A smoother applied after the fact has the continuation available and resolves the ambiguity; a filter at the time of the jump does not.

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from learning.style import set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes
```

```{code-cell} ipython3
past = [10.1, 10.2, 9.8, 10.1, 10.2, 10.3, 10.1, 9.9, 10.2, 10.0, 9.9, 11.4]
moves = [11.2, 12.3, 13.1, 14.0, 14.4, 15.3]  # the position keeps rising
noise_only = [9.9, 10.2, 10.0, 10.1, 9.8, 10.2]  # the position stays near 10

fig = go.Figure()
fig.add_scatter(y=past, mode="lines+markers", name="Log up to the jump")
fig.add_scatter(
    x=list(range(11, 18)),
    y=[past[-1]] + moves,
    mode="lines+markers",
    name="Continuation A: a move began",
)
fig.add_scatter(
    x=list(range(11, 18)),
    y=[past[-1]] + noise_only,
    mode="lines+markers",
    name="Continuation B: an outlier",
)
fig.update_xaxes(title_text="Sample")
fig.update_yaxes(title_text="Position (mm)")
fig.update_layout(height=320)
fig
```

## Three kinds of smoother

Smoothers are classified by which estimate they refine and when.[^book-smoothing]

```{raw} html
<svg viewBox="0 0 880 330" role="img" aria-label="Three timelines of measurements: a filter estimates the present from past data, a fixed-lag smoother estimates a time N steps ago, and a fixed-interval smoother estimates any time in a recording using all of it" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <!-- now marker -->
  <path d="M630 30V250" stroke-dasharray="6 6" opacity=".6"/>
  <text x="630" y="20" text-anchor="middle" fill="currentColor" stroke="none" opacity=".8">now (step k)</text>
  <!-- row 1: filter -->
  <text x="10" y="68" fill="currentColor" stroke="none" font-weight="600">Filter</text>
  <path d="M170 75H820" opacity=".5"/>
  <g id="sm-ticks-1" fill="currentColor" stroke="none">
    <circle cx="200" cy="75" r="4"/><circle cx="260" cy="75" r="4"/><circle cx="320" cy="75" r="4"/><circle cx="380" cy="75" r="4"/><circle cx="440" cy="75" r="4"/><circle cx="500" cy="75" r="4"/><circle cx="560" cy="75" r="4"/><circle cx="620" cy="75" r="4"/>
    <circle cx="680" cy="75" r="4" opacity=".3"/><circle cx="740" cy="75" r="4" opacity=".3"/><circle cx="800" cy="75" r="4" opacity=".3"/>
  </g>
  <path d="M200 95H620" stroke-width="4"/>
  <circle cx="620" cy="75" r="11" stroke-width="3"/>
  <text x="410" y="120" text-anchor="middle" fill="currentColor" stroke="none" opacity=".8">estimate at k from data up to k</text>
  <!-- row 2: fixed lag -->
  <text x="10" y="158" fill="currentColor" stroke="none" font-weight="600">Fixed-lag</text>
  <path d="M170 165H820" opacity=".5"/>
  <g fill="currentColor" stroke="none">
    <circle cx="200" cy="165" r="4"/><circle cx="260" cy="165" r="4"/><circle cx="320" cy="165" r="4"/><circle cx="380" cy="165" r="4"/><circle cx="440" cy="165" r="4"/><circle cx="500" cy="165" r="4"/><circle cx="560" cy="165" r="4"/><circle cx="620" cy="165" r="4"/>
    <circle cx="680" cy="165" r="4" opacity=".3"/><circle cx="740" cy="165" r="4" opacity=".3"/><circle cx="800" cy="165" r="4" opacity=".3"/>
  </g>
  <path d="M440 185H620" stroke-width="4"/>
  <circle cx="440" cy="165" r="11" stroke-width="3"/>
  <path d="M440 205H620M440 198V212M620 198V212" stroke-width="1.5"/>
  <text x="530" y="228" text-anchor="middle" fill="currentColor" stroke="none" opacity=".8">lag of N steps</text>
  <!-- row 3: fixed interval -->
  <text x="10" y="278" fill="currentColor" stroke="none" font-weight="600">Fixed-interval</text>
  <path d="M170 285H820" opacity=".5"/>
  <g fill="currentColor" stroke="none">
    <circle cx="200" cy="285" r="4"/><circle cx="260" cy="285" r="4"/><circle cx="320" cy="285" r="4"/><circle cx="380" cy="285" r="4"/><circle cx="440" cy="285" r="4"/><circle cx="500" cy="285" r="4"/><circle cx="560" cy="285" r="4"/><circle cx="620" cy="285" r="4"/><circle cx="680" cy="285" r="4"/><circle cx="740" cy="285" r="4"/><circle cx="800" cy="285" r="4"/>
  </g>
  <path d="M200 305H800" stroke-width="4"/>
  <circle cx="440" cy="285" r="11" stroke-width="3"/>
  <text x="500" y="326" text-anchor="middle" fill="currentColor" stroke="none" opacity=".8">any estimate, from the whole recording</text>
</svg>
```

Circles outlined in the diagram are the estimates; the bar under each row spans the measurements used.

- **Fixed-interval smoothing** is batch processing. It waits for all of the data, then estimates the state at every step using every measurement. It suits an experiment whose result is needed only when the experiment is over.[^book-smoothing]
- **Fixed-lag smoothing** delays the output by a fixed number of steps $N$. When measurement $k$ arrives, it outputs the estimate for step $k-N$, which uses the $N$ measurements after it. It needs only a window of data and suits a process that can tolerate a short delay, such as a vision-based monitor of a manufacturing line.[^book-smoothing]
- **Fixed-point smoothing** behaves as a normal filter but also keeps refining the estimate at one chosen time $j$ as later measurements arrive. It suits an event at a known time, such as the position of a robot when it took a photograph.[^book-smoothing]

The fixed-point smoother's cost is high, because the stored estimate is recomputed for each new measurement. The fixed-lag smoother's cost is modest, but its output always trails the input and is less smooth than a fixed-interval result. The fixed-interval smoother gives the most accurate estimates, and the forward and backward passes together cost about twice a filter pass.[^book-smoothing] The remaining sections treat the fixed-interval and fixed-lag cases.

## The Rauch-Tung-Striebel smoother

The Rauch-Tung-Striebel (RTS) smoother is the fixed-interval smoother in most common use. It was published in 1965 and is a standard algorithm of linear estimation.[^rts-paper][^wiki-interval] It runs in two passes:

1. A forward pass runs the Kalman filter over the whole record and stores, for each step $k$, the filtered state $\mathbf{x}_k$ and covariance $\mathbf{P}_k$, which include data up to $k$ only.
2. A backward pass starts from the last step, where the filtered estimate already uses all of the data, and moves toward the first. Each step corrects the filtered estimate with the already-smoothed estimate of the following step.

With state-transition matrix $\mathbf{F}$ and process noise covariance $\mathbf{Q}$, the backward pass at step $k$ is

$$
\begin{aligned}
\mathbf{P}^{-}_{k+1} &= \mathbf{F}\mathbf{P}_k\mathbf{F}^\mathsf{T} + \mathbf{Q} \\
\mathbf{K}_k &= \mathbf{P}_k\mathbf{F}^\mathsf{T}\left(\mathbf{P}^{-}_{k+1}\right)^{-1} \\
\mathbf{x}^s_k &= \mathbf{x}_k + \mathbf{K}_k\left(\mathbf{x}^s_{k+1} - \mathbf{F}\mathbf{x}_k\right) \\
\mathbf{P}^s_k &= \mathbf{P}_k + \mathbf{K}_k\left(\mathbf{P}^s_{k+1} - \mathbf{P}^{-}_{k+1}\right)\mathbf{K}_k^\mathsf{T}
\end{aligned}
$$

where $\mathbf{P}^{-}_{k+1}$ is the filter's predicted covariance for the next step and the superscript $s$ marks a smoothed quantity.[^book-smoothing] The term $\mathbf{x}^s_{k+1} - \mathbf{F}\mathbf{x}_k$ is the difference between what the smoothed future says the state became and what the filter at step $k$ predicted. The smoother gain $\mathbf{K}_k$ decides how much of that difference to pass back. When the predicted covariance is large, because the process noise is large, the gain is small and the future is of little help; when the model is nearly deterministic, the gain approaches $\mathbf{F}^{-1}$ and the future determines the past.

The derivation of these equations takes several pages and is omitted here; the [Rauch-Tung-Striebel section](https://en.wikipedia.org/wiki/Kalman_filter#Rauch%E2%80%93Tung%E2%80%93Striebel) of the Wikipedia article on the Kalman filter lists the same recursion in a different notation.[^wiki-interval] The equations apply to a linear filter. Versions for the extended and unscented filters of [Nonlinear filtering](nonlinear-filters.md) exist.[^book-smoothing]

## Worked example: a position log

The simulated log is an actuator's position, sampled at 1 Hz for 120 s after a test. The actuator is stationary, accelerates, travels at a constant speed and decelerates to rest, so the true velocity is a trapezoid. Position readings carry noise with a standard deviation of 6 mm. The filter uses a constant-velocity model with state $(\text{position}, \text{velocity})$; the trapezoid is not a constant-velocity profile, and the process noise $\mathbf{Q}$ lets the filter follow the changes in speed. Choosing $\mathbf{Q}$ and $\mathbf{R}$ is the subject of [Designing and tuning Kalman filters](tuning-kalman-filters.md).

```{code-cell} ipython3
rng = np.random.default_rng(7)
t = np.arange(0.0, 121.0)  # seconds, sampled at 1 Hz
speed = np.interp(t, [0, 20, 35, 70, 85, 120], [0, 0, 2, 2, 0, 0])  # mm/s, trapezoid
truth = np.cumsum(speed)  # true position, mm
sigma = 6.0  # measurement noise, mm
z = truth + rng.normal(0, sigma, t.size)

F = np.array([[1.0, 1.0], [0.0, 1.0]])  # constant velocity, dt = 1 s
H = np.array([[1.0, 0.0]])  # only the position is measured
Q = 0.02 * np.array([[1 / 4, 1 / 2], [1 / 2, 1.0]])  # process noise
R = np.array([[sigma**2]])  # measurement noise covariance


def kalman_filter(z):
    """Forward pass. Return filtered states and covariances, and predicted covariances."""
    x, P = np.array([z[0], 0.0]), np.diag([sigma**2, 4.0])
    xs, Ps, Pp = [], [], []
    for k, zk in enumerate(z):
        if k > 0:
            x, P = F @ x, F @ P @ F.T + Q  # predict
        Pp.append(P)
        K = P @ H.T @ np.linalg.inv(H @ P @ H.T + R)  # Kalman gain
        x = x + K @ (zk - H @ x)  # update the state with the residual
        P = (np.eye(2) - K @ H) @ P
        xs.append(x)
        Ps.append(P)
    return np.array(xs), np.array(Ps), np.array(Pp)


def rts_smoother(xs, Ps, Pp):
    """Backward pass over the filter output. Pp[k + 1] is the covariance predicted from step k."""
    xr = xs.copy()
    for k in range(len(xs) - 2, -1, -1):
        K = Ps[k] @ F.T @ np.linalg.inv(Pp[k + 1])  # smoother gain
        xr[k] = xs[k] + K @ (xr[k + 1] - F @ xs[k])
    return xr


xs, Ps, Pp = kalman_filter(z)
xr = rts_smoother(xs, Ps, Pp)


def rmse(estimate):
    return np.sqrt(np.mean((estimate - truth) ** 2))


print(
    f"RMSE (mm): raw {rmse(z):.2f}, filter {rmse(xs[:, 0]):.2f}, RTS {rmse(xr[:, 0]):.2f}"
)
```

The root-mean-square error (RMSE) of the raw readings is the measurement noise, about 5 to 6 mm. The filter reduces it to about 3.5 mm, and the RTS smoother to about 1.5 mm, less than half the filter's error. The plot shows the estimates and their absolute errors.

```{code-cell} ipython3
fig = make_subplots(
    rows=2,
    cols=1,
    shared_xaxes=True,
    row_heights=[0.65, 0.35],
    vertical_spacing=0.08,
)
fig.add_scatter(
    x=t,
    y=z,
    mode="markers",
    name="Readings",
    marker=dict(size=5, opacity=0.5),
    row=1,
    col=1,
)
fig.add_scatter(
    x=t, y=truth, name="True position", line=dict(dash="dot"), row=1, col=1
)
fig.add_scatter(x=t, y=xs[:, 0], name="Kalman filter", row=1, col=1)
fig.add_scatter(
    x=t, y=xr[:, 0], name="RTS smoother", line=dict(width=3), row=1, col=1
)
fig.add_scatter(
    x=t,
    y=np.abs(xs[:, 0] - truth),
    name="Filter error",
    showlegend=False,
    row=2,
    col=1,
)
fig.add_scatter(
    x=t, y=np.abs(xr[:, 0] - truth), name="RTS error", showlegend=False, row=2, col=1
)
fig.update_yaxes(title_text="Position (mm)", row=1, col=1)
fig.update_yaxes(title_text="Absolute error (mm)", row=2, col=1)
fig.update_xaxes(title_text="Time (s)", row=2, col=1)
fig.update_layout(height=520)
fig
```

The filter wanders from the true track whenever several readings in a row fall on one side of it, and its estimate lags where the speed changes. The RTS estimate stays close to the true track, because it sees which way the readings went afterward. The smoothing depends on the model. If the process noise is large, as for a vehicle in gusty wind, the smoother cannot tell erratic motion from noise, and its advantage shrinks.[^book-smoothing]

## Fixed-lag smoothing

A fixed-lag smoother gives the estimate for step $k-N$ when measurement $k$ arrives. One way to compute it is to run the RTS backward recursion over the $N$ most recent filter outputs. This gives the same estimate as the formal fixed-lag smoother, which instead augments the state with the $N$ previous states into one large vector and filters it.[^book-smoothing][^wiki-lag] The code below uses the backward recursion and measures the error for lags from 0 to 40 steps, averaged over 40 simulated logs. A lag of 0 is the ordinary filter.

```{code-cell} ipython3
lags = [0, 1, 2, 4, 8, 12, 16, 24, 32, 40]
trials, margin = 40, max(lags)  # score only steps that have every lag available
sq_error = {n: [] for n in lags}
sq_error["rts"] = []
for _ in range(trials):
    z_i = truth + rng.normal(0, sigma, t.size)
    x_i, P_i, Pp_i = kalman_filter(z_i)
    r_i = rts_smoother(x_i, P_i, Pp_i)
    sq_error["rts"].append((r_i[:-margin, 0] - truth[:-margin]) ** 2)
    for n in lags:
        est = np.empty(t.size - margin)
        for k in range(t.size - margin):
            x_s = x_i[k + n]  # at k + n, the filter output is the starting point
            for j in range(k + n - 1, k - 1, -1):  # backward over the window
                K = P_i[j] @ F.T @ np.linalg.inv(Pp_i[j + 1])
                x_s = x_i[j] + K @ (x_s - F @ x_i[j])
            est[k] = x_s[0]
        sq_error[n].append((est - truth[:-margin]) ** 2)

rmse_lag = [np.sqrt(np.mean(sq_error[n])) for n in lags]
rmse_full = np.sqrt(np.mean(sq_error["rts"]))

fig = go.Figure()
fig.add_scatter(x=lags, y=rmse_lag, mode="lines+markers", name="Fixed-lag smoother")
fig.add_hline(
    y=rmse_full,
    line_dash="dash",
    annotation_text="Fixed-interval (RTS)",
    annotation_position="top right",
)
fig.update_xaxes(title_text="Lag N (s, at 1 Hz)")
fig.update_yaxes(title_text="RMSE (mm)")
fig.update_layout(height=340)
print("RMSE by lag (mm):", {n: round(float(e), 2) for n, e in zip(lags, rmse_lag)})
print(f"RMSE of the fixed-interval smoother: {rmse_full:.2f} mm")
fig
```

The error falls steeply for the first few steps of lag, from about 3.2 mm at a lag of 0 to about 1.7 mm at a lag of 8 steps, and then stays within a few percent of the fixed-interval error of about 1.6 mm. The nearest future measurements are the most informative about the present state, and measurements far in the future carry little information about it. Past a lag of about 8 steps in this log, a longer delay adds latency and almost no accuracy. The right lag is a property of the system's dynamics and noise: it is the shortest lag whose error is acceptable.

## Choosing between a filter and a smoother

The choice depends on whether the estimate is needed before more data exist.

| Situation | Method | Latency | Accuracy |
| --- | --- | --- | --- |
| Control or an alarm acting on the present value | Kalman filter | None | Lowest |
| Live display that tolerates a short delay | Fixed-lag smoother | $N$ steps | Close to the best, from a modest $N$ |
| Review of a finished recording | Fixed-interval (RTS) smoother | The whole test | Highest |
| The best value at one past event, as data accumulate | Fixed-point smoother | None for the present | Highest for that event |

A smoothed estimate must not feed a control loop or a live limit check, because it depends on data that do not exist yet. Using a smoother in that role requires a delay, which the fixed-lag smoother makes explicit.

## Smoothing in Nominal

[Live monitoring and post-test review](../../live-monitoring-vs-post-test-review.md) separates a test's two jobs: watching it while it runs, which needs the latest values with little {gloss}`latency`, and studying the whole recording afterward. The filter and the smoother correspond to those jobs. A filtered estimate suits the live job, and a smoothed estimate, computed once the recording is complete, suits the review. A {gloss}`derived channel` is calculated from other channels, a filter being one of its kinds, and its raw inputs are kept as the record of the test. [Derived channels](../../derived-channels.md) covers how such a calculation is defined with a name, a version and a stated filter type, which also applies to a smoother. [Time-series data](../../time-series-data.md) covers how channels with different timestamps are aligned, which the smoother's fixed time step requires beforehand.

## Further reading

- [Kalman and Bayesian Filters in Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python), Roger Labbe, the book this series condenses, and its [Smoothing chapter](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/04b2bea802321086effbd99402fc13c893d11110/13-Smoothing.ipynb).
- [Kalman filter](https://en.wikipedia.org/wiki/Kalman_filter) on Wikipedia, with its [fixed-lag](https://en.wikipedia.org/wiki/Kalman_filter#Fixed-lag_smoother) and [fixed-interval](https://en.wikipedia.org/wiki/Kalman_filter#Fixed-interval_smoothers) smoother sections, and [Smoothing problem (stochastic processes)](https://en.wikipedia.org/wiki/Smoothing_problem_(stochastic_processes)).
- [Smoothing](https://en.wikipedia.org/wiki/Smoothing), [Moving average](https://en.wikipedia.org/wiki/Moving_average) and [Savitzky-Golay filter](https://en.wikipedia.org/wiki/Savitzky%E2%80%93Golay_filter) on Wikipedia, for smoothing without a system model.
- Stanford EE363, [Linear Dynamical Systems](https://web.stanford.edu/class/ee363/lectures.html), whose lecture list includes the Kalman filter.
- [Designing and tuning Kalman filters](tuning-kalman-filters.md), on choosing $\mathbf{Q}$ and $\mathbf{R}$, which sets how much a smoother improves on a filter.
- [Particle filters](particle-filters.md), for systems that these linear smoothers do not fit.
- [Measurement quality](../../measurement-quality.md) and [Statistical analysis](../../statistical-analysis.md), on noise and the error statistics used above.

## References

[^book-smoothing]: Roger R. Labbe Jr., "Smoothing," in [Kalman and Bayesian Filters in Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/04b2bea802321086effbd99402fc13c893d11110/13-Smoothing.ipynb), chapter 13. Text licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), code MIT. Accessed 2026-12-07.

[^wiki-interval]: [Kalman filter, section "Fixed-interval smoothers"](https://en.wikipedia.org/wiki/Kalman_filter#Fixed-interval_smoothers), Wikipedia: the optimal fixed-interval smoother estimates the state at step $k$ from all measurements in a fixed interval, and the Rauch-Tung-Striebel smoother is a two-pass algorithm for it whose forward pass is the regular Kalman filter. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-lag]: [Kalman filter, section "Fixed-lag smoother"](https://en.wikipedia.org/wiki/Kalman_filter#Fixed-lag_smoother), Wikipedia: the optimal fixed-lag smoother estimates the state at step $k-N$ from measurements up to $k$, and can be derived with an augmented state. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-smoothing-problem]: [Smoothing problem (stochastic processes)](https://en.wikipedia.org/wiki/Smoothing_problem_(stochastic_processes)), Wikipedia: a smoother is an algorithm that solves the problem of updating estimates of past states as new observations arrive, typically based on recursive Bayesian estimation, and is often a two-pass process. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-moving]: [Moving average](https://en.wikipedia.org/wiki/Moving_average), Wikipedia: a moving average is commonly used with time series data to smooth out short-term fluctuations. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-sg]: [Savitzky-Golay filter](https://en.wikipedia.org/wiki/Savitzky%E2%80%93Golay_filter), Wikipedia: the filter smooths data by fitting successive subsets of adjacent points with a low-degree polynomial by linear least squares. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-seismometer]: [Seismometer](https://en.wikipedia.org/wiki/Seismometer), Wikipedia: a seismometer and a recording device form a seismograph, whose output was formerly recorded on paper or film and is now recorded and processed digitally. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-seismogram]: [Seismogram](https://en.wikipedia.org/wiki/Seismogram), Wikipedia: a seismogram is a graph output by a seismograph, a record of ground motion at a measuring station as a function of time. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^rts-paper]: H. E. Rauch, F. Tung and C. T. Striebel, "Maximum likelihood estimates of linear dynamic systems," *AIAA Journal*, 3(8), 1445-1450, August 1965, [doi:10.2514/3.3166](https://doi.org/10.2514/3.3166), the paper that introduced the smoother. The publisher's DOI page does not respond to automated requests; the reference is as listed in the book and Wikipedia.
