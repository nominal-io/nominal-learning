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

# 2. One-dimensional Kalman filter
{.lead}
A one-dimensional [Kalman filter](https://en.wikipedia.org/wiki/Kalman_filter) estimates a single quantity, such as a temperature or an altitude, by combining a prediction from a model with a noisy measurement. Both are represented as Gaussian distributions, so the estimate is a mean and a variance, and each step of the filter is a short formula.

{download}`This page as a notebook <kalman-filter-1d.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses simulated data and requires no sensor.

## Overview

The [discrete Bayes filter](discrete-bayes.md) represents a belief as a histogram, which can have several peaks, and updates it by predicting and then correcting with each measurement. The [Kalman filter](https://en.wikipedia.org/wiki/Kalman_filter) keeps that predict and update cycle and replaces the histogram with a single Gaussian curve. A Gaussian needs two numbers, and the update rules for those two numbers are closed-form. The filter can therefore be written as a few lines of arithmetic that run on every sample. It is a recursive estimator: each new estimate needs only the previous estimate, its uncertainty and the latest measurement.[^wiki-kalman][^book-ch04] Combining a model and a sensor in this way is a case of [sensor fusion](https://en.wikipedia.org/wiki/Sensor_fusion), the combination of data from different sources so that the result has less uncertainty than any source alone.[^wiki-fusion]

```{figure} images/Apollo-Guidance-Computer-NASM-.JPG
:alt: A gray metal unit with a keypad of numbered keys and two display panels on its front face, and a dark rear housing, mounted on a wall inside a museum display case
:width: 70%

An Apollo Guidance Computer on display. The Apollo navigation computer incorporated a Kalman filter to estimate the spacecraft's trajectory.[^wiki-kalman][^wiki-agc] Photo by Tamorlan, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File%3AApollo_Guidance_Computer_%28NASM%29.JPG).
```

The filter is named after the Hungarian-American engineer [Rudolf E. Kálmán](https://en.wikipedia.org/wiki/Rudolf_E._K%C3%A1lm%C3%A1n), who co-invented and developed it.[^wiki-rek] Stanley F. Schmidt is generally credited with the first implementation, and his application of Kálmán's ideas to trajectory estimation for the Apollo program resulted in the filter's incorporation in the Apollo navigation computer.[^wiki-kalman] That computer, the [Apollo Guidance Computer](https://en.wikipedia.org/wiki/Apollo_Guidance_Computer), was installed in each Apollo command module and lunar module and provided computation for the guidance, navigation and control of the spacecraft.[^wiki-agc]

The examples are simulated. The code is plain NumPy and SciPy, so each step of the algorithm is visible.

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import stats

from learning.style import set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes
```

## A Gaussian as a belief

A Gaussian, or normal, distribution is a bell-shaped probability density described by its mean $\mu$ and variance $\sigma^2$.[^wiki-normal] The mean is the center of the belief and the most likely value. The variance is the expected squared deviation from the mean, and the standard deviation $\sigma$ is its square root, in the units of the quantity itself.[^wiki-variance] A reading of 20 °C with $\sigma = 1.5$ °C states that the temperature is probably near 20 °C and that a value more than a few degrees away is unlikely. A narrow curve is a confident belief and a wide curve is a vague one. The spread of repeated readings is described the same way in [Statistical analysis and DOE](../../statistical-analysis.md), by its {gloss}`standard deviation`, and [Measurement quality](../../measurement-quality.md) covers the {gloss}`noise` that causes it.

The probability of the value falling within $k$ standard deviations of the mean is fixed, which is the 68-95-99.7 rule: about 68% within one, 95% within two and 99.7% within three.[^wiki-normal][^book-ch03] The plot computes these shares from the normal distribution and shades the three bands.

```{code-cell} ipython3
mu, sigma = 20.0, 1.5  # a belief about a temperature, in °C
x = np.linspace(mu - 4.5 * sigma, mu + 4.5 * sigma, 400)
pdf = stats.norm.pdf(x, mu, sigma)

fig = go.Figure()
for k in (3, 2, 1):
    inside = np.abs(x - mu) <= k * sigma
    share = stats.norm.cdf(k) - stats.norm.cdf(-k)
    fig.add_scatter(
        x=x[inside],
        y=pdf[inside],
        fill="tozeroy",
        mode="none",
        name=f"±{k}σ: {share:.1%}",
    )
fig.add_scatter(x=x, y=pdf, name="Density", line=dict(width=3))
fig.update_xaxes(title_text="Temperature (°C)")
fig.update_yaxes(title_text="Density (1/°C)")
fig.update_layout(height=320)
fig
```

The two numbers can be carried through a computation because Gaussians stay Gaussian under the two operations a filter needs: multiplication and addition.

## Updating: multiplying Gaussians

A measurement is also a belief. A sensor reading $z$ with noise variance $R$ is a Gaussian centered on $z$, and the prior belief is a Gaussian with mean $\bar\mu$ and variance $\bar\sigma^2$. Bayes' rule, covered in the [discrete Bayes filter](discrete-bayes.md), combines them by multiplying the prior and the likelihood and rescaling the product to have an area of 1. For Gaussians the result is again a Gaussian:[^book-ch03]

$$\mu = \frac{\sigma_z^2\,\bar\mu + \bar\sigma^2 z}{\bar\sigma^2 + \sigma_z^2}, \qquad \sigma^2 = \frac{\bar\sigma^2\,\sigma_z^2}{\bar\sigma^2 + \sigma_z^2}$$

The mean lies between the prior and the measurement, closer to the one with the smaller variance. The variance is smaller than either input, because two independent pieces of evidence are more informative than one. A noisy measurement still sharpens a vague prior, and a vague measurement never makes a sharp prior worse.

## Predicting: adding Gaussians

Between measurements the state changes, and the filter applies a process model. If the quantity is expected to change by a known amount $u$ with its own uncertainty $Q$, the new belief is the sum of two independent Gaussians, which is a Gaussian whose means add and whose variances add:[^book-ch03]

$$\bar\mu = \mu + u, \qquad \bar\sigma^2 = \sigma^2 + Q$$

Prediction shifts the curve and widens it. Without measurements, the belief loses confidence at every step. In the plot, the left panel multiplies a prior $N(20, 4)$ by a measurement $N(24, 1)$ and the right panel adds a move $N(3, 1)$ to the same prior.

```{code-cell} ipython3
def product(m1, v1, m2, v2):
    """Multiply two Gaussians and rescale: the mean and variance of the result."""
    return (v2 * m1 + v1 * m2) / (v1 + v2), v1 * v2 / (v1 + v2)


prior, meas = (20.0, 4.0), (24.0, 1.0)  # (mean in °C, variance in °C²)
post = product(*prior, *meas)
moved = (prior[0] + 3.0, prior[1] + 1.0)  # add a move of mean 3 and variance 1

t = np.linspace(10, 32, 500)


def pdf_of(g):
    return stats.norm.pdf(t, g[0], np.sqrt(g[1]))


fig = make_subplots(
    rows=1,
    cols=2,
    shared_yaxes=True,
    subplot_titles=("Update: multiply", "Predict: add"),
)
for g, name in ((prior, "Prior"), (meas, "Measurement"), (post, "Posterior")):
    fig.add_scatter(
        x=t, y=pdf_of(g), name=f"{name} N({g[0]:.1f}, {g[1]:.2f})", row=1, col=1
    )
fig.add_scatter(x=t, y=pdf_of(prior), name="Before", row=1, col=2)
fig.add_scatter(x=t, y=pdf_of(moved), name="After", row=1, col=2)
fig.update_xaxes(title_text="Temperature (°C)")
fig.update_yaxes(title_text="Density (1/°C)", col=1)
fig.update_layout(height=340)
fig
```

The posterior is $N(23.2, 0.8)$. The measurement has a quarter of the prior's variance, so the result sits four fifths of the way to the measurement, and its variance, 0.8, is below the measurement's 1. The predicted curve has its mean moved by 3 and its variance raised from 4 to 5.

## The Kalman gain

The update can be written as a correction to the prediction. With the prior $\bar x$ and variance $\bar P$ from the predict step, the filter computes the gain $K$ and applies it to the residual $z - \bar x$, the difference between the measurement and the prediction:[^book-ch04][^wiki-kalman]

$$K = \frac{\bar P}{\bar P + R}, \qquad x = \bar x + K\,(z - \bar x), \qquad P = (1 - K)\,\bar P$$

$K$ lies between 0 and 1 and is the weight given to the measurement, while $1-K$ is the weight given to the prediction. If the prediction is uncertain ($\bar P \gg R$), $K$ approaches 1 and the estimate follows the sensor. If the sensor is noisy ($R \gg \bar P$), $K$ approaches 0 and the estimate follows the model. The weight $K$ is computed from the variances at each step, so it changes as the uncertainties change instead of being set in advance.[^book-ch04] The $K$ formulas are the product of two Gaussians written in a different form.

## The predict-update cycle

The filter alternates the two operations on every sample. Both steps carry a mean and a variance, and only the values after the update are passed to the next cycle.[^book-ch04]

```{raw} html
<svg viewBox="0 0 880 270" role="img" aria-label="The Kalman filter cycle: a prior belief goes through predict, which adds the process model and process variance, then update, which combines the measurement using the Kalman gain, and the posterior returns as the next prior" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="k1d-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <!-- initial belief -->
  <rect x="10" y="85" width="140" height="70" rx="8"/>
  <text x="80" y="115" text-anchor="middle" fill="currentColor" stroke="none">Belief</text>
  <text x="80" y="137" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">x, P</text>
  <path d="M150 120H215" marker-end="url(#k1d-arrow)"/>
  <!-- predict -->
  <rect x="220" y="60" width="210" height="120" rx="8" stroke-width="3"/>
  <text x="325" y="90" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Predict</text>
  <text x="325" y="120" text-anchor="middle" fill="currentColor" stroke="none">x&#772; = x + u</text>
  <text x="325" y="145" text-anchor="middle" fill="currentColor" stroke="none">P&#772; = P + Q</text>
  <text x="325" y="168" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">variance grows</text>
  <path d="M430 120H495" marker-end="url(#k1d-arrow)"/>
  <!-- update -->
  <rect x="500" y="60" width="230" height="120" rx="8" stroke-width="3"/>
  <text x="615" y="90" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Update</text>
  <text x="615" y="115" text-anchor="middle" fill="currentColor" stroke="none">K = P&#772; / (P&#772; + R)</text>
  <text x="615" y="140" text-anchor="middle" fill="currentColor" stroke="none">x = x&#772; + K (z &#8722; x&#772;)</text>
  <text x="615" y="165" text-anchor="middle" fill="currentColor" stroke="none">P = (1 &#8722; K) P&#772;</text>
  <path d="M730 120H790" marker-end="url(#k1d-arrow)"/>
  <rect x="795" y="85" width="75" height="70" rx="8"/>
  <text x="832" y="115" text-anchor="middle" fill="currentColor" stroke="none">Estimate</text>
  <text x="832" y="137" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">x, P</text>
  <!-- measurement input -->
  <rect x="535" y="215" width="160" height="40" rx="8" stroke-width="1.5"/>
  <text x="615" y="240" text-anchor="middle" fill="currentColor" stroke="none" font-size="14">sensor: z, variance R</text>
  <path d="M615 215V185" marker-end="url(#k1d-arrow)"/>
  <!-- process input -->
  <rect x="245" y="215" width="160" height="40" rx="8" stroke-width="1.5"/>
  <text x="325" y="240" text-anchor="middle" fill="currentColor" stroke="none" font-size="14">model: u, variance Q</text>
  <path d="M325 215V185" marker-end="url(#k1d-arrow)"/>
  <!-- feedback -->
  <path d="M832 85V25H80V80" stroke-dasharray="6 6" opacity=".6" marker-end="url(#k1d-arrow)"/>
  <text x="456" y="17" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">the estimate is the next cycle's belief</text>
</svg>
```

The filter is started with an initial guess $x_0$ and a variance $P_0$. A large $P_0$ states that the guess is poor, which gives the first measurements a gain near 1, so the filter locks onto the data within a few samples.[^book-ch04]

## A simulated run

The simulated example is an oven whose temperature is commanded to rise by 0.5 °C per sample. The true change per sample is 0.5 °C plus a random disturbance with variance $Q = 0.05$ °C², and a [thermocouple](https://en.wikipedia.org/wiki/Thermocouple) reports the temperature with noise of variance $R = 2.25$ °C² ($\sigma = 1.5$ °C). A thermocouple is two dissimilar conductors joined at a junction, which produces a temperature-dependent voltage, and it is widely used as a temperature sensor. Its main limitation is accuracy: system errors of less than one degree Celsius can be difficult to achieve, so a noise of this size is plausible.[^wiki-tc] The filter starts from a wrong guess of 25 °C with $P_0 = 100$ °C². The function below is the whole filter.

```{figure} images/Thermocouple-K-2-.jpg
:alt: A coil of twisted green and white wire with a bare tip at one end and a small green two-pin plug at the other, on a white background
:width: 60%

A type K thermocouple, a temperature sensor of two dissimilar wires joined at a measuring tip and fitted with a standard two-pin connector. Its reading plays the role of the noisy measurement $z$ in the simulation.[^wiki-tc] Photo by Harke. Public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File%3AThermocouple_K_%282%29.jpg).
```

```{code-cell} ipython3
def simulate(steps, rng, step_at=None):
    """Return a true temperature and a noisy sensor reading of it."""
    u, q, r = 0.5, 0.05, 2.25
    truth = [20.0]
    for k in range(1, steps):
        jump = 6.0 if k == step_at else 0.0  # an unmodeled event
        truth.append(truth[-1] + u + jump + rng.normal(0, np.sqrt(q)))
    truth = np.array(truth)
    return truth, truth + rng.normal(0, np.sqrt(r), steps)


def kalman_1d(z, x0, p0, u, q, r):
    """Run a 1-D Kalman filter over the measurements z."""
    x, p = x0, p0
    xs, ps, ks = [], [], []
    for zk in z:
        x, p = x + u, p + q  # predict: the means add, and so do the variances
        k = p / (p + r)  # Kalman gain
        x, p = x + k * (zk - x), (1 - k) * p  # update with the residual
        xs.append(x)
        ps.append(p)
        ks.append(k)
    return np.array(xs), np.array(ps), np.array(ks)


truth, z = simulate(60, np.random.default_rng(3))
xs, ps, ks = kalman_1d(z, x0=25.0, p0=100.0, u=0.5, q=0.05, r=2.25)
n = np.arange(60)
sd = np.sqrt(ps)

fig = go.Figure()
fig.add_scatter(
    x=n,
    y=xs + sd,
    mode="lines",
    line=dict(width=0),
    showlegend=False,
    hoverinfo="skip",
)
fig.add_scatter(
    x=n,
    y=xs - sd,
    mode="lines",
    line=dict(width=0),
    fill="tonexty",
    name="Estimate ±1σ",
    hoverinfo="skip",
)
fig.add_scatter(x=n, y=z, mode="markers", name="Measurement")
fig.add_scatter(x=n, y=truth, name="True temperature", line=dict(dash="dash"))
fig.add_scatter(x=n, y=xs, name="Estimate", line=dict(width=3))
fig.update_xaxes(title_text="Sample")
fig.update_yaxes(title_text="Temperature (°C)")
fig.update_layout(height=360)
fig.show()

rms = lambda e: np.sqrt(np.mean(e**2))
print(f"RMS error: sensor {rms(z - truth):.2f} °C, filter {rms(xs - truth):.2f} °C")
print(f"Gain: first {ks[0]:.2f}, last {ks[-1]:.3f}; final sigma {sd[-1]:.2f} °C")
print(f"Truth inside the band: {np.mean(np.abs(xs - truth) <= sd):.0%} of samples")
```

The estimate converges to the true temperature within a few samples. Its RMS error, 0.45 °C, is about a quarter of the sensor's 1.63 °C, and the shaded band narrows from the large initial variance to $\sigma \approx 0.56$ °C. The true temperature is inside the one-sigma band for about 85% of the samples in this run, above the 68% that a one-sigma band covers on average. Consecutive errors are correlated, so a single run varies. The gain falls from 0.98 on the first sample to 0.14, where it stays: the filter trusts the sensor strongly while it knows little, and increasingly trusts its model as it accumulates evidence. The variance reaches a steady value in which the growth from $Q$ at each prediction balances the reduction from each measurement.

## Sensor and process variances

The filter takes two noise variances as inputs, and the gain depends on their ratio. $R$ is the variance of the {gloss}`sensor`'s noise, the square of the standard deviation of its readings (see [Sensors and instrumentation](../../sensors-and-instrumentation.md)). $Q$ is the variance added by the model at each step, and covers whatever the model leaves out. It is usually the harder of the two to set.[^book-ch04]

The next run feeds one data set to three filters that differ only in $R$. The data contain a 6 °C step at sample 40, an event that the model does not include.

```{code-cell} ipython3
truth2, z2 = simulate(80, np.random.default_rng(5), step_at=40)
runs = {
    "Trust sensor (R = 0.25)": 0.25,
    "Matched (R = 2.25)": 2.25,
    "Trust model (R = 25)": 25.0,
}
n2 = np.arange(80)

fig = make_subplots(rows=1, cols=2, subplot_titles=("Estimate", "Kalman gain"))
fig.add_scatter(
    x=n2,
    y=z2,
    mode="markers",
    name="Measurement",
    marker=dict(opacity=0.5),
    row=1,
    col=1,
)
for name, r in runs.items():
    xs2, _, ks2 = kalman_1d(z2, x0=25.0, p0=100.0, u=0.5, q=0.05, r=r)
    fig.add_scatter(x=n2, y=xs2, name=name, row=1, col=1)
    fig.add_scatter(x=n2, y=ks2, name=name, showlegend=False, row=1, col=2)
    print(
        f"{name}: RMS error {rms(xs2[10:] - truth2[10:]):.2f} °C, final gain {ks2[-1]:.2f}"
    )
fig.update_xaxes(title_text="Sample")
fig.update_yaxes(title_text="Temperature (°C)", col=1)
fig.update_layout(height=340)
fig.show()
```

A small $R$ gives a large gain, so the estimate follows the sensor, including its noise, and reacts to the step quickly. A large $R$ gives a small gain: the estimate is smooth, but it lags behind the step because it trusts the model, which has no step. The matched setting sits between them and still lags, because $Q$ is small and the filter's variance does not allow for a jump. The RMS errors after sample 10 are 0.78, 1.07 and 1.68 °C for the three settings, and the step dominates them. Choosing $Q$ and $R$ is covered in [Designing and tuning Kalman filters](tuning-kalman-filters.md).

## Limits of one dimension

One variable per filter ignores relationships between quantities. A position measurement carries information about velocity, and a filter that tracks both uses it. The [multivariate Kalman filter](multivariate-kalman.md) generalizes the equations above to vectors and matrices, with $P$ and $Q$ as covariance matrices and $K$ as a matrix. The assumptions stay the same: a linear model and Gaussian noise. Nonlinear models are the subject of [Nonlinear filtering: EKF and UKF](nonlinear-filters.md), and non-Gaussian beliefs of [Particle filters](particle-filters.md). Using later measurements to improve past estimates is covered in [Smoothing](smoothing.md).

## Kalman filters in Nominal

A filtered estimate is a {gloss}`derived channel`: it is calculated from a measured channel and stored beside it. [Derived channels](../../derived-channels.md) describes writing a filter's definition down, with its type, parameters and direction, so that every run is processed the same way, and a Kalman filter's $x_0$, $P_0$, $u$, $Q$ and $R$ belong in that definition. [Time-series data](../../time-series-data.md) covers how channels are timestamped and aligned, which a filter's fixed time step assumes.

A sensor reaches Nominal through an instrument driver. [instro](https://instro.nominal.io)'s [data acquisition interface](https://instro.nominal.io/daq/) reads analog and digital inputs from acquisition devices of several vendors and maps a vendor's channel name, such as `AIN0`, to a logical name, such as `temperature_sensor`.[^instro-daq] [Sensors and instrumentation](../../sensors-and-instrumentation.md) covers how a signal becomes a channel.

## Further reading

- [Kalman and Bayesian Filters in Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python), the book this series condenses, and its [Gaussians](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/master/03-Gaussians.ipynb) and [one-dimensional Kalman filter](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/master/04-One-Dimensional-Kalman-Filters.ipynb) chapters.
- [Kalman filter](https://en.wikipedia.org/wiki/Kalman_filter), [Normal distribution](https://en.wikipedia.org/wiki/Normal_distribution), [Variance](https://en.wikipedia.org/wiki/Variance), [Sensor fusion](https://en.wikipedia.org/wiki/Sensor_fusion), [Thermocouple](https://en.wikipedia.org/wiki/Thermocouple), [Apollo Guidance Computer](https://en.wikipedia.org/wiki/Apollo_Guidance_Computer) and [Rudolf E. Kálmán](https://en.wikipedia.org/wiki/Rudolf_E._K%C3%A1lm%C3%A1n) on Wikipedia.
- [EE363: Linear Dynamical Systems](https://web.stanford.edu/class/ee363/), a Stanford course whose description lists the Kalman filter.
- [Multivariate Kalman filter](multivariate-kalman.md), the next page in this series.
- [instro data acquisition interface](https://instro.nominal.io/daq/) and [Sensors and instrumentation](../../sensors-and-instrumentation.md).

## References

[^book-ch03]: Roger R. Labbe Jr., ["Probabilities, Gaussians, and Bayes' Theorem,"](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/master/03-Gaussians.ipynb) in *Kalman and Bayesian Filters in Python*: the mean and variance of a Gaussian, the 68-95-99.7 rule, and the product and the sum of Gaussians. Text licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), code MIT. Accessed 2026-12-07.

[^book-ch04]: Roger R. Labbe Jr., ["One Dimensional Kalman Filters,"](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/master/04-One-Dimensional-Kalman-Filters.ipynb) in *Kalman and Bayesian Filters in Python*: the predict and update steps, the Kalman gain, and the names $P$, $Q$, $R$ and $z$. Text licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), code MIT. Accessed 2026-12-07.

[^wiki-kalman]: [Kalman filter](https://en.wikipedia.org/wiki/Kalman_filter), Wikipedia: a recursive estimator that updates its estimate with a weighted average of prediction and measurement, where the Kalman gain is the weight; the history, including Schmidt's implementation and the incorporation of the filter in the Apollo navigation computer. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-normal]: [Normal distribution](https://en.wikipedia.org/wiki/Normal_distribution), Wikipedia: the mean and variance as the parameters, and the 68-95-99.7 rule. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-variance]: [Variance](https://en.wikipedia.org/wiki/Variance), Wikipedia: the expected value of the squared deviation from the mean, with the standard deviation as its square root. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-fusion]: [Sensor fusion](https://en.wikipedia.org/wiki/Sensor_fusion), Wikipedia: the definition as combining sensor data so that the result has less uncertainty than the sources alone. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-rek]: [Rudolf E. Kálmán](https://en.wikipedia.org/wiki/Rudolf_E._K%C3%A1lm%C3%A1n), Wikipedia: a Hungarian-American electrical engineer, mathematician and inventor, noted for co-inventing and developing the Kalman filter. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-agc]: [Apollo Guidance Computer](https://en.wikipedia.org/wiki/Apollo_Guidance_Computer), Wikipedia: a digital computer installed on each Apollo command module and lunar module, providing computation for guidance, navigation and control. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-tc]: [Thermocouple](https://en.wikipedia.org/wiki/Thermocouple), Wikipedia: two dissimilar conductors forming a junction that produces a temperature-dependent voltage, widely used as temperature sensors, with accuracy as the main limitation. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^instro-daq]: [Data Acquisition (DAQ)](https://instro.nominal.io/daq/), instro documentation: `InstroDAQ` is a hardware abstraction layer for data acquisition devices, with drivers for DewesoftX, Keysight 34980A, LabJack T-series, Measurement Computing and National Instruments devices, analog and digital input and output, and aliases that map vendor channel names, such as `AIN0`, to logical names, such as `temperature_sensor`. Accessed 2026-12-07.
