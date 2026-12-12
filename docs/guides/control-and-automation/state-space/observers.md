---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 8. Observers

{.lead}
An observer estimates the state variables that no sensor measures. It runs a copy of the system's model and corrects the copy with the measured output.

{download}`This page as a notebook <observers.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses simulated data and requires no hardware.

## Software sensors

[State feedback](state-feedback.md) uses every component of the state $x(t)$, but a plant often has fewer sensors than state variables, and measuring every variable can be impossible or too expensive. A software sensor computes the missing information from the sensors that exist. Control engineers call such a device an {gloss}`observer`.[^obs] Its output $\hat{x}(t)$ is an estimate of the state. The estimate is asymptotically exact when $\hat{x}(t) - x(t) \to 0$ as $t \to +\infty$.[^obs]

An observer is one form of {gloss}`state estimation`. The chapter closes by choosing the observer gain with a cost function, which yields the Kalman filter,[^obs] the subject of the [Kalman filters](../../signal-processing-and-analysis/kalman/index.md) series.

## Observability

Whether an observer can work depends on the system and its sensors. A system $\dot{x} = f(x)$ with output $y = g(x)$ is {gloss}`observable <observability>` when the output $y(t)$ on some finite time span $[0, \tau]$ determines the initial state $x(0)$ uniquely. The dynamics then fix every later state.[^obs]

The definition extends to a known input $u$. For a linear system $\dot{x} = Ax + Bu$, $y = Cx + Du$, the choice of $u$ is irrelevant to observability, because the known contribution of $u$ to the output can be subtracted. What remains is the output of the unforced system, $y_0(t) = Ce^{At}x(0)$.[^obs]

A car on a straight road, $m\ddot{x} = u$, with an unknown initial position and speed and no applied force, shows both outcomes. A position sensor gives $x(0) = y(0)$ and $\dot{x}(0) = \dot{y}(0)$, so the state follows from the output and the system is observable. A speed sensor reads a constant, which is consistent with any initial position, so the position cannot be deduced and the system is not observable.[^obs]

For linear systems a rank test decides the question. The system $\dot{x} = Ax$, $y = Cx$ with $n$ state variables is observable if and only if the Kalman observability matrix

$$
\mathcal{O} = \begin{bmatrix} C \\ CA \\ \vdots \\ CA^{n-1} \end{bmatrix}
$$

has rank $n$.[^obs] Its transpose is $[C^\top, A^\top C^\top, \dots, (A^\top)^{n-1} C^\top]$, which is the controllability matrix of the pair $(A^\top, C^\top)$. Observability of $(A, C)$ is therefore equivalent to [controllability](controllability.md) of $\dot{x} = A^\top x + C^\top u$.[^obs]

The cell below tests the car with unit mass. The state is the position and the velocity, and the input is the acceleration.

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from scipy.linalg import expm, solve_continuous_are
from scipy.signal import place_poles

from learning.style import set_plotly_style

set_plotly_style()

A = np.array([[0.0, 1.0], [0.0, 0.0]])  # state: position and velocity
B = np.array([[0.0], [1.0]])  # the input is the acceleration
C_position = np.array([[1.0, 0.0]])
C_velocity = np.array([[0.0, 1.0]])


def observability_rank(A, C):
    """Rank of the stacked matrix C, CA, ..., CA^(n-1)."""
    n = A.shape[0]
    return np.linalg.matrix_rank(
        np.vstack([C @ np.linalg.matrix_power(A, k) for k in range(n)])
    )


print("position measured: rank", observability_rank(A, C_position), "of 2")
print("velocity measured: rank", observability_rank(A, C_velocity), "of 2")
```

## Where to place the sensors

The book's heat-conduction exercise shows that the position of a sensor matters as much as the number of sensors. Four cells exchange heat with their neighbors at a rate proportional to the temperature difference, so each temperature obeys $\dot{T}_i = \sum_{j \sim i} (T_j - T_i)$ over the neighboring cells $j$. In a row of four cells with a thermometer in the last cell, the observability matrix has rank 4 and the system is observable.[^obs]

```{raw} html
<figure style="margin: 1.5rem auto; max-width: 640px; text-align: center;">
<svg viewBox="0 0 640 200" width="100%" role="img" aria-label="Two layouts of four heat-exchanging cells numbered 1 to 4, each with a thermometer in cell 4: a row of four cells on the left and a two-by-two square on the right.">
  <defs>
    <g id="obs-thermometer" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
      <path d="M-5 -24 a5 5 0 0 1 10 0 V 2 a10 10 0 1 1 -10 0 Z" />
      <path d="M0 -16 V 6" stroke-width="3" />
      <circle cx="0" cy="10" r="4" fill="currentColor" />
      <path d="M9 -20 h6 M9 -13 h6 M9 -6 h6" stroke-width="2" />
    </g>
  </defs>
  <g fill="none" stroke="currentColor" stroke-width="3">
    <rect x="20" y="60" width="320" height="80" />
    <rect x="420" y="20" width="160" height="160" />
  </g>
  <g fill="none" stroke="currentColor" stroke-width="2" stroke-dasharray="3 6" stroke-linecap="round" opacity="0.7">
    <path d="M100 60 V140 M180 60 V140 M260 60 V140" />
    <path d="M500 20 V180 M420 100 H580" />
  </g>
  <g fill="currentColor" font-family="sans-serif" font-size="18">
    <text x="78" y="132" text-anchor="end">1</text>
    <text x="158" y="132" text-anchor="end">2</text>
    <text x="238" y="132" text-anchor="end">3</text>
    <text x="318" y="132" text-anchor="end">4</text>
    <text x="478" y="92" text-anchor="end">1</text>
    <text x="558" y="92" text-anchor="end">2</text>
    <text x="478" y="172" text-anchor="end">3</text>
    <text x="558" y="172" text-anchor="end">4</text>
  </g>
  <use href="#obs-thermometer" x="300" y="94" />
  <use href="#obs-thermometer" x="540" y="142" />
</svg>
<figcaption>Four heat-exchanging cells in a row and in a square, each with a thermometer in cell 4. Redrawn from the book's heat-conduction exercise.</figcaption>
</figure>
```

In the square, one thermometer never suffices. The layout is symmetric, so the sensor cannot distinguish some pairs of temperature patterns. For example, the pattern that raises cell 2 and lowers cell 3 by the same amount decays away without ever changing the reading of a thermometer in cell 4. With two thermometers the placement decides: opposite corners leave the symmetry intact and give rank 3, and neighboring cells break it and give rank 4.[^obs][^heat]

```{code-cell} ipython3
chain = np.array([[-1, 1, 0, 0], [1, -2, 1, 0], [0, 1, -2, 1], [0, 0, 1, -1]], float)
square = np.array(
    [[-2, 1, 1, 0], [1, -2, 0, 1], [1, 0, -2, 1], [0, 1, 1, -2]], float
)


def thermometers(*cells):
    """Output matrix that measures the listed cells, numbered from 1."""
    return np.eye(4)[[cell - 1 for cell in cells]]


print(
    "row, thermometer in cell 4:", observability_rank(chain, thermometers(4)), "of 4"
)
for cell in (1, 2, 3, 4):
    rank = observability_rank(square, thermometers(cell))
    print(f"square, thermometer in cell {cell}:", rank, "of 4")
for cells in ((1, 4), (2, 4)):
    rank = observability_rank(square, thermometers(*cells))
    print(f"square, thermometers in cells {cells}:", rank, "of 4")
```

## An observer built from the model alone

The simplest estimator simulates the system from a guessed initial state, with the known input applied:[^obs]

$$
\dot{\hat{x}} = A\hat{x} + Bu, \qquad \hat{x}(0) = 0.
$$

The state estimate error $e = \hat{x} - x$ then obeys $\dot{e} = Ae$. The error tends to zero from every initial value if and only if $\dot{x} = Ax$ is asymptotically stable, which means that every eigenvalue of $A$ lies in the open left half-plane.[^obs] The car is not stable, so its copy never catches up with the real car, and the measurement plays no part in the estimate.

## Correcting the model with the output

The observer adds a term that is proportional to the difference between the estimated output $\hat{y}$ and the measured output $y$. The factor $L \in \mathbb{R}^{n \times p}$ is the observer gain:[^obs]

$$
\dot{\hat{x}} = A\hat{x} + Bu - L(\hat{y} - y), \qquad \hat{y} = C\hat{x} + Du.
$$

```{raw} html
<figure style="margin: 1.5rem auto; max-width: 560px; text-align: center;">
<svg viewBox="0 0 640 390" width="100%" role="img" aria-label="Block diagram of an observer: the input u and the output y of the system block feed a second block that computes the estimated state, which leaves downward.">
  <defs>
    <marker id="obs-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M1 1 L9 5 L1 9" fill="none" stroke="currentColor" stroke-width="1.8" />
    </marker>
  </defs>
  <g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
    <rect x="170" y="20" width="300" height="90" rx="6" />
    <rect x="20" y="210" width="600" height="95" rx="6" />
    <path d="M20 65 H170" marker-end="url(#obs-arrow)" />
    <path d="M470 65 H610" />
    <path d="M80 65 V210" marker-end="url(#obs-arrow)" />
    <path d="M560 65 V210" marker-end="url(#obs-arrow)" />
    <path d="M320 305 V370" marker-end="url(#obs-arrow)" />
  </g>
  <circle cx="80" cy="65" r="4" fill="currentColor" />
  <circle cx="560" cy="65" r="4" fill="currentColor" />
  <g fill="currentColor" font-family="sans-serif" font-size="18" text-anchor="middle">
    <text x="320" y="58">ẋ = Ax + Bu</text>
    <text x="320" y="92">y = Cx + Du</text>
    <text x="320" y="252">d x̂/dt = A x̂ + Bu − L(ŷ − y)</text>
    <text x="320" y="286">ŷ = C x̂ + Du</text>
    <text x="50" y="52" font-style="italic">u</text>
    <text x="592" y="52" font-style="italic">y</text>
    <text x="342" y="345" font-style="italic">x̂</text>
  </g>
</svg>
<figcaption>An observer. The upper block is the system and the lower block is the model copy, which receives the same input $u$ and the measured output $y$. Redrawn from the book's figure.</figcaption>
</figure>
```

Substituting $y = Cx$ shows that the error obeys

$$
\dot{e} = (A - LC)\,e.
$$

The gain $L$ sets the eigenvalues of $A - LC$ and with them the speed at which the error decays.[^obs] For an observable system, any set of eigenvalues that is closed under complex conjugation can be assigned, by duality. The pair $(A^\top, C^\top)$ is controllable, so a matrix $K$ gives $A^\top - C^\top K$ any such set of eigenvalues, as in [state feedback](state-feedback.md). A matrix and its transpose share eigenvalues, so $L = K^\top$ gives $A - LC$ the same set.[^obs]

For the car with the position measured, SciPy's `place_poles` applied to $(A^\top, C^\top)$ with the eigenvalues $-1$ and $-2$ returns $L = [3, 2]^\top$, the gain in the book's example.[^obs] The cell compares that slow observer with a fast one that places the eigenvalues at $-8$ and $-12$, and with the uncorrected copy from the previous section. The plant starts at 1 m with a velocity of 0.5 m/s and receives the known acceleration $u(t) = \sin(0.8\,t)$, and each observer starts at zero. The simulation is exact for the piecewise-constant inputs: it discretizes the plant and the observer as one linear system with a matrix exponential.

```{code-cell} ipython3
C = C_position
L_slow = place_poles(A.T, C.T, [-1, -2]).gain_matrix.T  # book's example: [3, 2]
L_fast = place_poles(A.T, C.T, [-8, -12]).gain_matrix.T
print("L slow:", L_slow.ravel(), " L fast:", L_fast.ravel())

dt = 0.01
t = np.arange(0.0, 12.0, dt)
u = np.sin(0.8 * t)  # known acceleration command (m/s²)


def simulate(L, noise_std=0.0, seed=0):
    """Plant and observer together; returns the true and the estimated states."""
    # Augmented state (x, x_hat), with inputs u and the measurement noise w:
    # x' = Ax + Bu and x_hat' = A x_hat + Bu + L (Cx + w - C x_hat)
    A_aug = np.block([[A, np.zeros((2, 2))], [L @ C, A - L @ C]])
    B_aug = np.block([[B, np.zeros((2, 1))], [B, L]])
    M = np.zeros((6, 6))
    M[:4, :4], M[:4, 4:] = A_aug, B_aug
    E = expm(M * dt)  # exact over a step with u and w held constant
    Ad, Bd = E[:4, :4], E[:4, 4:]
    w = noise_std * np.random.default_rng(seed).standard_normal(len(t))
    z = np.array([1.0, 0.5, 0.0, 0.0])  # true state, then the observer's estimate
    out = np.empty((len(t), 4))
    for k in range(len(t)):
        out[k] = z
        z = Ad @ z + Bd @ np.array([u[k], w[k]])
    return out[:, :2], out[:, 2:]


observers = {
    "no correction (L = 0)": np.zeros((2, 1)),
    "slow, eigenvalues -1 and -2": L_slow,
    "fast, eigenvalues -8 and -12": L_fast,
}
fig = go.Figure()
for name, L in observers.items():
    x_true, x_hat = simulate(L)
    error = np.linalg.norm(x_hat - x_true, axis=1)
    fig.add_scatter(x=t, y=np.maximum(error, 1e-12), name=name)
    print(
        f"{name:29s} {error[0]:.2f} at 0 s, {error[200]:.1e} at 2 s, {error[-1]:.1e} at 12 s"
    )
fig.update_xaxes(title_text="time (s)")
fig.update_yaxes(type="log", title_text="estimation error norm ‖x̂ − x‖")
fig.update_layout(height=360)
fig
```

The copy without correction keeps an error that grows, and it ends at about 7. Both corrected observers recover the unmeasured velocity from the position alone. After 2 s the error is 0.12 for the slow observer and $2.5 \times 10^{-6}$ for the fast one, which follows from the eigenvalues of $A - LC$ lying further to the left.

## Noise limits the gain

A real sensor adds noise. If the measurement is $y = Cx + w$, the error equation becomes $\dot{e} = (A - LC)e + Lw$, so the gain $L$ also multiplies the noise that enters the estimate. This follows from substituting the noisy output into the observer equation. A high gain trusts the measurement over the model, and it tracks the noise.

The cell adds Gaussian noise with a standard deviation of 0.05 m to the position, held constant over each 10 ms step, and compares the velocity estimates of the two observers.

```{code-cell} ipython3
fig = go.Figure()
for i, (name, L) in enumerate(list(observers.items())[1:]):
    x_true, x_hat = simulate(L, noise_std=0.05)
    rms = np.sqrt(np.mean((x_hat[t > 4, 1] - x_true[t > 4, 1]) ** 2))
    fig.add_scatter(x=t, y=x_hat[:, 1], name=f"{name}: {rms:.3f} m/s RMS error")
    print(f"{name}: velocity RMS error after 4 s = {rms:.3f} m/s")
fig.add_scatter(
    x=t, y=x_true[:, 1], name="true velocity", line=dict(color="gray", dash="dash")
)
fig.update_xaxes(title_text="time (s)")
fig.update_yaxes(title_text="velocity (m/s)")
fig.update_layout(height=360)
fig
```

The fast observer settles sooner but follows the noise, and its velocity error after the transient is about ten times that of the slow observer. Pole placement does not say where to put the eigenvalues. Noise pushes toward slow observers, and the demand for fast convergence pushes the other way.

## From pole placement to the Kalman filter

The book resolves the trade-off by describing the unknown deviations from the model explicitly. The system is $\dot{x} = Ax + v$, $y = Cx + w$, with an unknown state disturbance $v(t)$ and output disturbance $w(t)$. Among all trajectories that explain the data, the estimate is the one that requires the smallest deviation, measured by the cost[^obs]

$$
J = \int_0^{+\infty} v(t)^\top Q\, v(t) + w(t)^\top R\, w(t)\; dt,
$$

with $Q$ and $R$ symmetric and positive definite. A large state disturbance with a small output disturbance suggests a small $Q$ relative to $R$, which lowers the weight of the state disturbance in the cost.[^obs]

If the system is observable, the solution is an observer of the form above with the gain $L = \Pi C^\top R$. The matrix $\Pi$ is the unique symmetric positive definite solution of the Riccati equation

$$
\Pi C^\top R\, C\, \Pi - \Pi A^\top - A\,\Pi - Q^{-1} = 0,
$$

and the error dynamics are asymptotically stable. The equation is the one of [optimal control](optimal-control.md) for the quadruple $(A^\top, C^\top, Q^{-1}, R^{-1})$.[^obs] The book names this estimator the Kalman filter, and the [Kalman filters](../../signal-processing-and-analysis/kalman/index.md) series approaches it through the covariance of Gaussian noise.

The cell computes the gain for the car with $Q = I$ and several values of $R$, with SciPy's `solve_continuous_are`, as the book does.[^obs] The velocity error is averaged over 20 noise realizations.

```{code-cell} ipython3
def velocity_rms(L, realizations=20):
    """Velocity RMS error after the transient, averaged over noise realizations."""
    errors = []
    for seed in range(realizations):
        x_true, x_hat = simulate(L, noise_std=0.05, seed=seed)
        errors.append(np.sqrt(np.mean((x_hat[t > 4, 1] - x_true[t > 4, 1]) ** 2)))
    return np.mean(errors)


print(f"pole placement, slow: velocity RMS error {velocity_rms(L_slow):.4f} m/s")
print(f"pole placement, fast: velocity RMS error {velocity_rms(L_fast):.4f} m/s")
for R in (0.1, 1, 10, 100, 1000):
    Pi = solve_continuous_are(A.T, C.T, np.eye(2), np.array([[1.0 / R]]))
    L = Pi @ C.T * R
    poles = np.round(np.linalg.eigvals(A - L @ C), 2)
    print(
        f"Q = I, R = {R:6g}: L = {L.ravel().round(2)}, eigenvalues {poles}, "
        f"velocity RMS error {velocity_rms(L):.4f} m/s"
    )
```

The gain rises with $R$: a larger $R$ makes a disturbance on the output costlier, so the estimate follows the measurement more closely. The velocity error is lowest near $R = 10$, at about 0.006 m/s, which matches the slow observer, and it is higher at both ends of the range. The heuristic above ties the weights to what is known about the model error and the sensor noise.

## Observer and feedback together

An estimate $\hat{x}$ can replace $x$ in a [state feedback](state-feedback.md) law $u = -K\hat{x}$. For a linear time-invariant system, a stable observer and a stable state feedback designed separately give a stable combination, and this separation principle does not hold in general for nonlinear systems.[^sep] The closed loop in the coordinates $(x, e)$ has a block triangular matrix with diagonal blocks $A - BK$ and $A - LC$, so its eigenvalues are those of the two blocks, and the observer gain and the feedback gain can be designed independently.[^sep] When the noise is Gaussian, the optimal solution of the stochastic problem separates into a Kalman filter and a linear-quadratic regulator.[^sep]

## In Nominal

The estimate $\hat{x}(t)$ is a time series computed from recorded channels, such as the position of the car. [Derived channels](../../derived-channels.md) covers calculating channels from stored data, and [Time series data](../../time-series-data.md) covers how such signals are organized.

## Further reading

- The book's chapter, [Observers](https://github.com/boisgera/control-engineering-with-python/blob/master/4-1-Observers.md), has the integrator-chain exercise, the fully measured system and the Kalman filter section.
- [Kalman filters](../../signal-processing-and-analysis/kalman/index.md) covers estimators for noisy systems and nonlinear models.
- [6. Controllability](controllability.md) is the dual of observability, and [7. State feedback](state-feedback.md) covers the same pole placement for the controller.
- [Feedback control basics](../../introduction-to-control.md) and [PID control](../../pid-control.md) cover control that uses the measured output directly.

## References

[^obs]: Sébastien Boisgérault, ["Observers"](https://github.com/boisgera/control-engineering-with-python/blob/master/4-1-Observers.md), in *Control Engineering with Python*, commit ec251a2. Retrieved 2026-12-12. CC BY 4.0. The page follows the chapter's observability definition, the car example, the Kalman criterion and duality, the model-only observer, the observer with gain $L$, pole assignment by duality, the heat-conduction exercise, and the Kalman filter section with its cost, heuristic and Riccati equation.
[^heat]: The symmetry explanation, the rank of every single-sensor placement and the matrix used for the square are calculations made for this page. The book's printed matrix for the square has $-1$ in the first entry of its third row, which breaks the symmetry between cells 1 and 3. With the symmetric matrix on this page, every single-sensor placement has rank 3, where the book reports rank 2 or 3. The book's conclusions for one sensor and for the two placements are the same.
[^sep]: Wikipedia, ["Separation principle"](https://en.wikipedia.org/wiki/Separation_principle). Retrieved 2026-12-12. CC BY-SA 4.0. The deterministic LTI statement and its failure for nonlinear systems, the block triangular closed-loop matrix in the proof, and the Kalman filter with a linear-quadratic regulator for Gaussian noise.

The simulations, the noise equation $\dot{e} = (A - LC)e + Lw$, the trade-off between noise and convergence speed, the $R$ sweep with its reading of $R$, and the printed errors are calculations and interpretations made for this page.

Adapted from Sébastien Boisgérault, [Control Engineering with Python](https://github.com/boisgera/control-engineering-with-python), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
