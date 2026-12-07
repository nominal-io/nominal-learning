---
icon: iterations
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 6. Particle filters
{.lead}
A particle filter estimates the state of a system by representing its probability distribution with a set of weighted samples, called particles. Each particle is a candidate state; the filter moves the particles with the system model, reweights them by how well they match each measurement, and resamples them when a few particles carry most of the weight. It handles nonlinear models and non-Gaussian, multimodal distributions.

{download}`This page as a notebook <particle-filters.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses a simulated vehicle and requires no hardware.

## Overview

The filters earlier in this series each assume something about the belief. The [discrete Bayes filter](discrete-bayes.md) stores it as a histogram, which is multimodal but limited to a few discrete dimensions. The [Kalman filter](kalman-filter-1d.md) and its [multivariate form](multivariate-kalman.md) store a mean and covariance, which is exact and cheap for linear models with Gaussian noise, and wrong for a belief with two peaks. The [extended and unscented Kalman filters](nonlinear-filters.md) handle nonlinear models, but still describe the belief with one Gaussian.[^book-ch12]

```{figure} images/Omron-LD-Mobile-Robot.png
:alt: A white wheeled platform with a flat top, two black antennas, a small control panel with red, green and amber buttons, and a glowing blue ring on its side, with the name Omron printed on the body
:width: 60%

A wheeled mobile robot, the Omron LD. Robots of this kind must estimate their pose on a map from motion commands and sensor readings, the problem that Monte Carlo localization solves with a particle filter.[^wiki-mcl] Photo by Auledas, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Omron_LD_Mobile_Robot.png).
```

A particle filter drops the parametric form. It applies the same Bayesian predict and update cycle to thousands of random samples of the state, a [Monte Carlo method](https://en.wikipedia.org/wiki/Monte_Carlo_method),[^wiki-mc] and reads the estimate from weighted statistics of those samples.[^book-ch12] The technique is also called [sequential Monte Carlo](https://en.wikipedia.org/wiki/Particle_filter).[^wiki-pf] Its standard use in robotics is [Monte Carlo localization](https://en.wikipedia.org/wiki/Monte_Carlo_localization), in which particles are candidate positions of a robot on a map; the [particle filter](https://en.wikipedia.org/wiki/Particle_filter) article calls it a de facto standard in mobile robot localization.[^wiki-mcl][^wiki-pf]

## The algorithm

A particle $i$ is a state vector $x^{(i)}$ with a weight $w^{(i)}$. The weights are nonnegative and sum to 1. The set $\{x^{(i)}, w^{(i)}\}$ approximates the belief: a region with many heavy particles is probable, and a region with none is not. One cycle has four steps.[^book-ch12]

```{raw} html
<svg viewBox="0 0 880 300" role="img" aria-label="The particle filter loop: initialize particles, predict by moving each particle, update by weighting with the measurement, resample when the effective sample size is low, and compute the estimate" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="pf-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <!-- initialize -->
  <rect x="10" y="95" width="120" height="90" rx="8"/>
  <text x="70" y="125" text-anchor="middle" fill="currentColor" stroke="none">Initialize</text>
  <text x="70" y="146" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">N particles,</text>
  <text x="70" y="164" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">weights 1/N</text>
  <path d="M130 140H175" marker-end="url(#pf-arrow)"/>
  <!-- predict -->
  <rect x="180" y="95" width="140" height="90" rx="8"/>
  <text x="250" y="125" text-anchor="middle" fill="currentColor" stroke="none">Predict</text>
  <text x="250" y="146" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">move each particle</text>
  <text x="250" y="164" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">add process noise</text>
  <path d="M320 140H365" marker-end="url(#pf-arrow)"/>
  <!-- update -->
  <rect x="370" y="95" width="140" height="90" rx="8"/>
  <text x="440" y="125" text-anchor="middle" fill="currentColor" stroke="none">Update</text>
  <text x="440" y="146" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">w &#8592; w &#215; p(z | x)</text>
  <text x="440" y="164" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">normalize</text>
  <path d="M510 140H555" marker-end="url(#pf-arrow)"/>
  <!-- resample -->
  <rect x="560" y="95" width="150" height="90" rx="8"/>
  <text x="635" y="125" text-anchor="middle" fill="currentColor" stroke="none">Resample</text>
  <text x="635" y="146" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">if N_eff &lt; N/2,</text>
  <text x="635" y="164" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">weights back to 1/N</text>
  <path d="M710 140H755" marker-end="url(#pf-arrow)"/>
  <!-- estimate -->
  <rect x="760" y="95" width="110" height="90" rx="8" stroke-width="3"/>
  <text x="815" y="125" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Estimate</text>
  <text x="815" y="146" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">weighted mean</text>
  <text x="815" y="164" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">and covariance</text>
  <!-- loop back -->
  <path d="M635 185V245H250V190" stroke-dasharray="6 6" marker-end="url(#pf-arrow)" opacity=".7"/>
  <text x="442" y="268" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">next time step: control u and measurement z</text>
  <!-- inputs -->
  <path d="M250 40V90" marker-end="url(#pf-arrow)"/>
  <text x="250" y="30" text-anchor="middle" fill="currentColor" stroke="none">control u</text>
  <path d="M440 40V90" marker-end="url(#pf-arrow)"/>
  <text x="440" y="30" text-anchor="middle" fill="currentColor" stroke="none">measurement z</text>
</svg>
```

**Predict.** Each particle is moved by the system model with the control input $u$, and a random draw of process noise is added to each particle separately. The noise spreads the particles, which represents the growth of uncertainty between measurements.

**Update.** A measurement $z$ gives each particle a likelihood $p(z \mid x^{(i)})$, the probability of the measurement if the true state were that particle. The weights are multiplied by it and renormalized:

$$w^{(i)} \leftarrow \frac{w^{(i)}\, p(z \mid x^{(i)})}{\sum_j w^{(j)}\, p(z \mid x^{(j)})}$$

This is Bayes' rule with the particles as the prior. With several independent measurements, such as ranges to several landmarks, the likelihoods multiply.

**Resample.** When too few particles carry weight, new particles are drawn in proportion to the weights and the weights reset to $1/N$. The criterion and the methods follow in the next section.

**Estimate.** The state estimate is the weighted mean $\hat{x} = \sum_i w^{(i)} x^{(i)}$, and the weighted covariance gives its uncertainty.[^book-ch12] The mean of a multimodal distribution can lie between the modes, where no particle is, so a multimodal belief is better read from the particles themselves or from clusters of them.

## A localization example

A vehicle drives in a 10 m by 10 m arena with a beacon at each corner. Its on-board control gives the commanded displacement per step, with 0.15 m of motion noise. A sensor measures the range to each beacon with 0.5 m of Gaussian noise. The filter has to find the vehicle from the ranges alone. The simulation and the filter, in plain NumPy, are in the first cell below. The measurement and motion models are known here; [Designing and tuning Kalman filters](tuning-kalman-filters.md) covers how such noise values are chosen in practice.

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.stats import norm

from learning.style import set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes

landmarks = np.array(
    [[0.0, 0.0], [10.0, 0.0], [10.0, 10.0], [0.0, 10.0]]
)  # known beacons, in metres
SIGMA_Q = 0.15  # process noise per step, in metres
SIGMA_R = 0.5  # range-measurement noise, in metres
STEPS = 40

# Simulate a vehicle that bounces around the arena. The control u is the commanded
# displacement per step; the true motion adds noise to it.
sim = np.random.default_rng(3)
u = np.zeros((STEPS, 2))
truth = np.zeros((STEPS, 2))
truth[0] = (2.0, 6.0)
heading = np.array([0.25, -0.2])
for k in range(1, STEPS):
    if not 1.5 < truth[k - 1, 0] < 8.5:
        heading[0] = -heading[0]
    if not 1.5 < truth[k - 1, 1] < 8.5:
        heading[1] = -heading[1]
    u[k] = heading
    truth[k] = truth[k - 1] + u[k] + sim.normal(0, SIGMA_Q, 2)
z_all = np.linalg.norm(truth[:, None] - landmarks, axis=2) + sim.normal(
    0, SIGMA_R, (STEPS, 4)
)


def predict(particles, control, rng):
    """Move every particle by the control, plus its own process noise."""
    return particles + control + rng.normal(0, SIGMA_Q, particles.shape)


def update(particles, weights, z, beacons=slice(None)):
    """Multiply each weight by the likelihood of the measured ranges, then normalize."""
    expected = np.linalg.norm(particles[:, None] - landmarks[beacons], axis=2)
    weights = (
        weights * np.prod(norm.pdf(z, loc=expected, scale=SIGMA_R), axis=1) + 1e-300
    )
    return weights / weights.sum()


def n_eff(weights):
    """Effective sample size: N for equal weights, 1 when one particle holds all the weight."""
    return 1.0 / np.sum(weights**2)


def multinomial(weights, rng):
    """Draw N indices independently, with probability equal to the weights."""
    return rng.choice(weights.size, size=weights.size, p=weights)


def systematic(weights, rng):
    """Draw N indices from one random offset and N evenly spaced points on the cumulative weights."""
    n = weights.size
    points = (rng.random() + np.arange(n)) / n
    return np.minimum(np.searchsorted(np.cumsum(weights), points), n - 1)


def run(n, resample, seed, threshold=0.5):
    """Run the filter on the simulated drive. Returns estimates, N_eff and the steps that resampled."""
    rng = np.random.default_rng(seed)
    particles = rng.uniform(0, 10, (n, 2))
    weights = np.full(n, 1 / n)
    est, ess, resampled = (
        np.zeros((STEPS, 2)),
        np.zeros(STEPS),
        np.zeros(STEPS, bool),
    )
    for k in range(STEPS):
        if k > 0:
            particles = predict(particles, u[k], rng)
        weights = update(particles, weights, z_all[k])
        est[k] = weights @ particles  # weighted mean
        ess[k] = n_eff(weights)
        if resample is not None and ess[k] < threshold * n:
            idx = resample(weights, rng)
            particles, weights = particles[idx], np.full(n, 1 / n)
            resampled[k] = True
    return est, ess, resampled
```

The filter starts with no knowledge of the position: 1,000 particles uniform over the arena with equal weights. The first measurement here uses only two beacons, at opposite corners. Two ranges fix a position only up to a reflection across the line between the beacons, so the belief has two peaks, one at the vehicle and one at its mirror image. A Kalman filter cannot represent this belief. The three panels show the prior, the particles after the update, and the particles after resampling.

```{code-cell} ipython3
rng = np.random.default_rng(1)
n = 1000
pair = [0, 2]  # two beacons on a diagonal leave two candidate positions
particles = rng.uniform(0, 10, (n, 2))
weights = update(particles, np.full(n, 1 / n), z_all[0, pair], pair)
resampled = particles[systematic(weights, rng)] + rng.normal(
    0, 0.02, (n, 2)
)  # jitter only for display
print(f"N_eff before resampling: {n_eff(weights):.0f} of {n}")

fig = make_subplots(
    rows=1,
    cols=3,
    shared_yaxes=True,
    horizontal_spacing=0.03,
    subplot_titles=(
        "1. Prior: uniform",
        "2. Weighted by two ranges",
        "3. After resampling",
    ),
)
w_scaled = weights / weights.max()
panels = [
    (particles, 4, None),
    (particles, 3 + 9 * w_scaled, w_scaled),
    (resampled, 4, None),
]
for col, (pts, size, color) in enumerate(panels, start=1):
    marker = (
        dict(size=size, opacity=0.6)
        if color is None
        else dict(size=size, color=color, colorscale="Viridis", opacity=0.8)
    )
    first = col == 1  # one legend entry per trace type
    fig.add_scatter(
        x=pts[:, 0],
        y=pts[:, 1],
        mode="markers",
        marker=marker,
        name="Particles",
        showlegend=first,
        row=1,
        col=col,
    )
    fig.add_scatter(
        x=landmarks[pair, 0],
        y=landmarks[pair, 1],
        mode="markers",
        marker=dict(symbol="diamond", size=11, color="#888"),
        name="Beacons",
        showlegend=first,
        row=1,
        col=col,
    )
    fig.add_scatter(
        x=[truth[0, 0]],
        y=[truth[0, 1]],
        mode="markers",
        marker=dict(symbol="x", size=12, color="red", line=dict(width=2)),
        name="True position",
        showlegend=first,
        row=1,
        col=col,
    )
fig.update_xaxes(range=[-0.5, 10.5], title_text="x (m)")
fig.update_yaxes(range=[-0.5, 10.5], title_text="y (m)", col=1)
fig.update_yaxes(scaleanchor="x", row=1, col=1)
fig.update_layout(height=380)
fig
```

In the second panel, the weight is concentrated on two arcs, narrowed by the 0.5 m range noise, which cross at two points. The effective sample size has fallen from 1,000 to 79. In the third panel, resampling has replaced the light particles with copies of the heavy ones, so the particles cluster at both candidate positions, and the next measurements from the other two beacons remove the false one.

## Degeneracy and resampling

Particle weights are [importance weights](https://en.wikipedia.org/wiki/Importance_sampling), which let samples from one distribution estimate properties of another.[^wiki-is] Without resampling, the weights of particles that disagree with the measurements shrink at every update, and after a few steps a handful of particles carry nearly all the weight. This is the degeneracy problem: most of the computation goes to particles that no longer contribute to the estimate.[^wiki-pf]

The [effective sample size](https://en.wikipedia.org/wiki/Effective_sample_size) measures it. The concept comes from survey sampling, where Kish's design effect for unequal weights yields the form below for normalized weights:[^wiki-ess]

$$\hat{N}_\text{eff} = \frac{1}{\sum_i \big(w^{(i)}\big)^2}$$

It equals $N$ when all weights are equal, and 1 when one particle holds all the weight. A common rule resamples when $\hat{N}_\text{eff}$ falls below a threshold, with $N/2$ as a starting point that varies by problem.[^book-ch12] Resampling on every step is avoided: with no new measurement, for example, it has no information to use.[^book-ch12]

Resampling draws $N$ new particles from the current set with probability proportional to weight, then resets all weights to $1/N$. Heavy particles are duplicated and light ones disappear. The algorithms differ in how they draw:

- **Multinomial resampling** draws $N$ independent indices from the weights. It is the simplest, and its random variation can drop a heavy particle or keep a light one.
- **Systematic resampling** draws one random offset in $[0, 1/N)$ and takes $N$ evenly spaced points on the cumulative sum of the weights, which is the version in the code above. It runs in $O(N)$ and spaces the draws evenly, which keeps a heavy particle from being missed. The book's complete example uses it.[^book-ch12]
- **Stratified and residual resampling** are variants with the same aim of low variance. Stratified sampling, proposed by Kitagawa, is optimal in a variance sense.[^wiki-pf]

```{raw} html
<svg viewBox="0 0 880 190" role="img" aria-label="Systematic resampling: four particles with weights 0.1, 0.5, 0.15 and 0.25 laid end to end on a line from 0 to 1, with four evenly spaced pointers selecting particle 2 twice, particle 3 once and particle 4 once" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="sys-arrow" viewBox="0 0 10 10" refX="5" refY="8" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 0L5 10z" fill="currentColor" stroke="none"/></marker></defs>
  <!-- cumulative weight bar: width 800 from x=40; boundaries 0.1, 0.6, 0.75, 1.0 -->
  <rect x="40" y="90" width="80" height="44"/>
  <rect x="120" y="90" width="400" height="44" fill="currentColor" fill-opacity=".12"/>
  <rect x="520" y="90" width="120" height="44"/>
  <rect x="640" y="90" width="200" height="44" fill="currentColor" fill-opacity=".12"/>
  <text x="80" y="118" text-anchor="middle" fill="currentColor" stroke="none">1: 0.10</text>
  <text x="320" y="118" text-anchor="middle" fill="currentColor" stroke="none">2: 0.50</text>
  <text x="580" y="118" text-anchor="middle" fill="currentColor" stroke="none">3: 0.15</text>
  <text x="740" y="118" text-anchor="middle" fill="currentColor" stroke="none">4: 0.25</text>
  <text x="40" y="156" text-anchor="middle" fill="currentColor" stroke="none" font-size="13" opacity=".7">0</text>
  <text x="840" y="156" text-anchor="middle" fill="currentColor" stroke="none" font-size="13" opacity=".7">1</text>
  <!-- pointers at (0.18 + i)/4 -->
  <path d="M185 50V86" marker-end="url(#sys-arrow)"/>
  <path d="M385 50V86" marker-end="url(#sys-arrow)"/>
  <path d="M585 50V86" marker-end="url(#sys-arrow)"/>
  <path d="M785 50V86" marker-end="url(#sys-arrow)"/>
  <text x="185" y="40" text-anchor="middle" fill="currentColor" stroke="none" font-size="13">u + 0/4</text>
  <text x="385" y="40" text-anchor="middle" fill="currentColor" stroke="none" font-size="13">u + 1/4</text>
  <text x="585" y="40" text-anchor="middle" fill="currentColor" stroke="none" font-size="13">u + 2/4</text>
  <text x="785" y="40" text-anchor="middle" fill="currentColor" stroke="none" font-size="13">u + 3/4</text>
  <text x="440" y="180" text-anchor="middle" fill="currentColor" stroke="none" opacity=".8">u is one random offset in [0, 1/4). Particle 2 is selected twice, particles 3 and 4 once, particle 1 not at all.</text>
</svg>
```

The run below applies the filter with 500 particles to the full drive, using all four beacons and systematic resampling. The right panel shows $\hat{N}_\text{eff}$ before each resampling decision, with the steps that triggered resampling circled.

```{code-cell} ipython3
est, ess, did = run(500, systematic, seed=0)
err = np.linalg.norm(est - truth, axis=1)

fig = make_subplots(
    rows=1,
    cols=2,
    column_widths=[0.45, 0.55],
    subplot_titles=("Track", "Effective sample size"),
)
fig.add_scatter(
    x=landmarks[:, 0],
    y=landmarks[:, 1],
    mode="markers",
    marker=dict(symbol="diamond", size=10, color="#888"),
    name="Beacons",
    row=1,
    col=1,
)
fig.add_scatter(x=truth[:, 0], y=truth[:, 1], name="True path", row=1, col=1)
fig.add_scatter(
    x=est[:, 0],
    y=est[:, 1],
    name="Weighted mean",
    line=dict(dash="dot"),
    row=1,
    col=1,
)
step_axis = np.arange(STEPS)
fig.add_scatter(x=step_axis, y=ess, name="N_eff", row=1, col=2)
fig.add_scatter(
    x=step_axis[did],
    y=ess[did],
    mode="markers",
    marker=dict(symbol="circle-open", size=10),
    name="Resampled",
    row=1,
    col=2,
)
fig.add_hline(
    y=250, line_dash="dash", opacity=0.5, annotation_text="N/2", row=1, col=2
)
fig.update_xaxes(title_text="x (m)", row=1, col=1)
fig.update_yaxes(title_text="y (m)", scaleanchor="x", row=1, col=1)
fig.update_xaxes(title_text="Step", row=1, col=2)
fig.update_yaxes(title_text="N_eff", type="log", row=1, col=2)
fig.update_layout(height=380)
print(
    f"Mean error after the first 5 steps: {err[5:].mean():.2f} m; resampled on {did.sum()} of {STEPS} steps"
)
fig
```

After the first few steps the weighted mean follows the true path to within a mean error of 0.22 m, below the 0.5 m noise of a single range, because the four ranges and the motion model are combined. $\hat{N}_\text{eff}$ drops sharply after every informative measurement and returns to $N$ after each resampling. The filter resampled on 22 of the 40 steps.

## Particle count and the cost of the filter

The cost per step is linear in $N$: each particle is moved and weighted once, and systematic resampling is $O(N)$. The accuracy depends on $N$. The plot repeats the drive for several particle counts, 20 seeds each, with no resampling, multinomial resampling and systematic resampling, and compares the root-mean-square position error after step 5.

```{code-cell} ipython3
counts = [10, 30, 100, 300, 1000, 3000]
schemes = {
    "No resampling": None,
    "Multinomial": multinomial,
    "Systematic": systematic,
}
fig = go.Figure()
for name, scheme in schemes.items():
    rmse = []
    for n_p in counts:
        errs = [
            np.linalg.norm(run(n_p, scheme, s)[0] - truth, axis=1)[5:]
            for s in range(20)
        ]
        rmse.append(np.sqrt(np.mean(np.square(errs))))
    print(name, np.round(rmse, 2))
    fig.add_scatter(x=counts, y=rmse, mode="lines+markers", name=name)
fig.update_xaxes(title_text="Particles N", type="log")
fig.update_yaxes(title_text="RMSE after step 5 (m)", type="log")
fig.update_layout(height=340)
fig
```

Without resampling, the error is 1.90 m at 10 particles and 0.44 m at 3,000, because few particles stay near the vehicle. With resampling, the error is 0.5 m at 10 particles and levels near 0.24 m from about 100 to 300 particles. The two resampling schemes differ little in this problem; systematic resampling is the cheaper of the two and has lower variance by construction.

Three limits constrain the method.

- **[Curse of dimensionality](https://en.wikipedia.org/wiki/Curse_of_dimensionality).** The volume of a space grows so fast with its dimension that the available samples become sparse, and the data needed for a reliable result often grows exponentially with the dimension.[^wiki-curse] Particle filters do not perform well on very high-dimensional systems.[^wiki-pf] The book states that more dimensions require exponentially more particles, so it minimizes the number of random variables in the state.[^book-ch12] The 2-D position in the example needs a few hundred particles.
- **Sample impoverishment.** Resampling creates no new states; it only duplicates existing particles. If the measurement noise is very narrow, or the true state is far from every particle, the particle set collapses to copies of a few particles and the filter diverges with no way to recover.[^book-ch12] Remedies include adding a small jitter to the duplicates, injecting random particles, as Monte Carlo localization does to recover from a robot being moved without notice,[^wiki-mcl] and increasing $N$.
- **No closed form.** The estimate is random and varies between runs, and the filter has no equivalent of the Kalman filter's optimality guarantee. A Kalman filter is preferable whenever the problem is linear and Gaussian, because it is optimal under those assumptions.[^book-ch12]

## Choosing a filter

The choice follows the shape of the belief and the model. A histogram, as in the [discrete Bayes filter](discrete-bayes.md), suits a low-dimensional or discrete state. The [Kalman filter](kalman-filter-1d.md) suits a linear model with Gaussian noise, and the [EKF and UKF](nonlinear-filters.md) suit a smoothly nonlinear model whose belief remains close to one Gaussian. A particle filter suits a multimodal belief, strongly nonlinear dynamics or measurements, or noise that is not Gaussian, in a state of low dimension. The filters in this series estimate the state at the current time; [Smoothing](smoothing.md) uses later measurements to refine earlier estimates.

## Particle filters in Nominal

A filter's estimate is a calculated series: a position, a heading or a fault flag computed from recorded measurements. [Derived channels](../../derived-channels.md) describes how to keep the raw recording and store the definition of a calculation beside it, and [Time-series data](../../time-series-data.md) describes aligning channels with different timestamps, which the update step needs when beacons report at different rates. The noise values the filter assumes are properties of the sensors; [Measurement quality](../../measurement-quality.md) and [Statistical analysis](../../statistical-analysis.md) cover how to estimate them from data.

## Further reading

- Roger R. Labbe Jr., [Particle Filters](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/master/12-Particle-Filters.ipynb), the chapter this page condenses, in *Kalman and Bayesian Filters in Python*.
- [Particle filter](https://en.wikipedia.org/wiki/Particle_filter) and [Monte Carlo localization](https://en.wikipedia.org/wiki/Monte_Carlo_localization) on Wikipedia.
- [Importance sampling](https://en.wikipedia.org/wiki/Importance_sampling), [Effective sample size](https://en.wikipedia.org/wiki/Effective_sample_size), [Monte Carlo method](https://en.wikipedia.org/wiki/Monte_Carlo_method) and [Curse of dimensionality](https://en.wikipedia.org/wiki/Curse_of_dimensionality) on Wikipedia.
- [Nonlinear filtering: EKF and UKF](nonlinear-filters.md) and [Smoothing](smoothing.md), the neighboring pages in this series.

## References

[^book-ch12]: Roger R. Labbe Jr., ["Particle Filters"](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/master/12-Particle-Filters.ipynb), chapter 12 of *Kalman and Bayesian Filters in Python*, commit 04b2bea. Text licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), code MIT. Accessed 2026-12-07. Source of the algorithm's steps, the weighted-mean estimate, the effective sample size and its N/2 threshold, systematic resampling, not resampling at every step, sample impoverishment, and the statement that more dimensions require exponentially more particles.

[^wiki-pf]: [Particle filter](https://en.wikipedia.org/wiki/Particle_filter), Wikipedia: also called sequential Monte Carlo methods; resampling avoids degeneracy, in which all but one importance weight is close to zero; Kitagawa's stratified sampling is optimal in terms of variance. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-mcl]: [Monte Carlo localization](https://en.wikipedia.org/wiki/Monte_Carlo_localization), Wikipedia: particles as candidate robot poses on a map, and the addition of random particles at every iteration to be robust against particle deprivation and the kidnapped robot. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-curse]: [Curse of dimensionality](https://en.wikipedia.org/wiki/Curse_of_dimensionality), Wikipedia: as dimensionality increases the volume of the space increases so fast that the available data becomes sparse, and the amount of data needed often grows exponentially with the dimensionality. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-mc]: [Monte Carlo method](https://en.wikipedia.org/wiki/Monte_Carlo_method), Wikipedia: a broad class of computational algorithms based on repeated random sampling for obtaining numerical results. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-is]: [Importance sampling](https://en.wikipedia.org/wiki/Importance_sampling), Wikipedia: a Monte Carlo method for evaluating properties of a particular distribution while only having samples generated from a different distribution. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-ess]: [Effective sample size](https://en.wikipedia.org/wiki/Effective_sample_size), Wikipedia: Kish's design effect for unequal weights, Deff = n Σw² / (Σw)², and the effective sample size as the sample size divided by the design effect. The article treats survey sampling, not particle filters. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.
