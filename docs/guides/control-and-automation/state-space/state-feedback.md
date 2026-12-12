---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 6. State feedback

{.lead}
State feedback computes a system's input from its state through a matrix of gains. When the system is controllable, the choice of that matrix places the poles of the closed loop anywhere, within limits set by the number of inputs.

{download}`This page as a notebook <state-feedback.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses simulated systems and requires no hardware.

## Linear feedback

A linear system $\dot{x} = A x$ that is not asymptotically stable at the origin may become stable when an input $u \in \mathbb{R}^m$ is added, $\dot{x} = A x + B u$. The simplest candidate is a linear feedback, in which the input is a fixed combination of the state:[^stab]

$$
u(t) = -K x(t), \qquad K \in \mathbb{R}^{m \times n}.
$$

The matrix $K$ is the gain. Substituting the law into the system gives the closed loop,

$$
\dot{x} = (A - B K)\, x,
$$

which is asymptotically stable if and only if every eigenvalue of $A - BK$ lies in the open left half-plane.[^stab] These eigenvalues are the poles of the closed loop, and the eigenvalue test is the one in [4. Linear systems](linear-systems.md). Choosing $K$ therefore chooses the poles.

The law needs the whole state $x(t)$ at every instant, so the state must be measured. The measurement is fed back into the system, which closes the loop.[^stab] The loop of [Feedback control basics](../../introduction-to-control.md) differs in what it feeds back: a controller there turns the error between a {gloss}`setpoint` and one measured process variable into the input, while state feedback uses every component of the state.

```{raw} html
<figure style="margin: 1.5rem auto; max-width: 520px; text-align: center;">
<svg viewBox="0 0 520 220" width="100%" role="img" aria-label="A block diagram of state feedback: a plant block with the equation x-dot equals A x plus B u produces the state x, and a gain block with the label minus K feeds the state back to the input u.">
  <defs>
    <marker id="sf-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M1 1 L9 5 L1 9" fill="none" stroke="currentColor" stroke-width="1.8" />
    </marker>
  </defs>
  <g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
    <rect x="140" y="40" width="240" height="80" rx="8" />
    <path d="M380 80 H490" marker-end="url(#sf-arrow)" />
    <path d="M440 80 V175 H330" />
    <path d="M330 150 V200 L270 175 Z" />
    <path d="M270 175 H85 V80 H138" marker-end="url(#sf-arrow)" />
  </g>
  <circle cx="440" cy="80" r="4.5" fill="currentColor" />
  <g fill="currentColor" font-family="sans-serif" font-size="17" text-anchor="middle">
    <text x="112" y="68" font-style="italic">u</text>
    <text x="260" y="76">ẋ = A x + B u</text>
    <text x="260" y="100" font-size="14" opacity="0.7">plant</text>
    <text x="468" y="68" font-style="italic">x</text>
    <text x="312" y="181" font-size="16">−K</text>
  </g>
</svg>
<figcaption>State feedback. The gain $-K$ turns the state $x$ into the input $u$. Recreated from the book's closed-loop diagram.</figcaption>
</figure>
```

## Pole assignment

The pole assignment theorem states when $K$ can place the poles. If the system $\dot{x} = A x + B u$ is controllable and $\Lambda$ is a multiset of $n$ complex numbers that contains the conjugate of each of its elements with the same multiplicity, then some $K$ gives $A - BK$ the spectrum $\Lambda$.[^stab] A multiset keeps repeated elements, so the spectrum of a diagonal matrix with entries 1, 1 and 2 is $\{1, 1, 2\}$. [5. Controllability](controllability.md) defines the controllability condition.

In practice, `scipy.signal.place_poles` computes $K$ from $A$, $B$ and the requested poles.[^scipy] It rejects a pole whose multiplicity exceeds the rank of $B$.[^stab] The double integrator $\ddot{p} = u$ has the state $x = (p, \dot{p})$, with

$$
A = \begin{bmatrix} 0 & 1 \\ 0 & 0 \end{bmatrix}, \qquad B = \begin{bmatrix} 0 \\ 1 \end{bmatrix}.
$$

The rank of $B$ is 1, so the poles $\{-1, -1\}$ are rejected and $\{-1, -2\}$ are accepted. The book's gain for $\{-1, -2\}$ is $K = [2, 3]$.[^stab] The matrix $A - BK = \begin{bmatrix} 0 & 1 \\ -2 & -3 \end{bmatrix}$ has the characteristic polynomial $\lambda^2 + 3\lambda + 2 = (\lambda + 1)(\lambda + 2)$, which confirms it. The cell computes the gain and plots the poles before and after feedback.

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.integrate import solve_ivp
from scipy.signal import place_poles

from learning.style import set_plotly_style

set_plotly_style()

A = np.array([[0.0, 1.0], [0.0, 0.0]])  # double integrator
B = np.array([[0.0], [1.0]])

K = place_poles(A, B, [-1, -2]).gain_matrix
closed = np.linalg.eigvals(A - B @ K)
print("K =", K.round(3)[0])

fig = go.Figure()
fig.add_scatter(
    x=[0, 0],
    y=[0, 0],
    mode="markers",
    name="open loop: A",
    marker=dict(symbol="x", size=14),
)
fig.add_scatter(
    x=closed.real,
    y=closed.imag,
    mode="markers",
    name="closed loop: A − BK",
    marker=dict(symbol="x", size=14),
)
fig.update_layout(
    xaxis=dict(title="real part", range=[-3, 1], zeroline=True),
    yaxis=dict(title="imaginary part", range=[-1, 1], zeroline=True),
    height=300,
)
fig
```

The open-loop poles sit together at the origin, where the double integrator is not asymptotically stable. Feedback moves both into the left half-plane.

## Speed against effort

Poles further to the left make the state settle faster, and the gain needed to place them grows. The cell below starts the double integrator at $p = 1$ at rest and compares three pole choices with no feedback. For each choice, it plots the position and the input $u = -Kx$.

```{code-cell} ipython3
pole_sets = {"−1, −2": [-1, -2], "−3, −4": [-3, -4], "−6, −7": [-6, -7]}
x0 = [1.0, 0.0]  # position 1, at rest
t = np.linspace(0, 6, 600)  # s

open_loop = solve_ivp(lambda _, x: A @ x, (0, 6), x0, t_eval=t)

fig = make_subplots(rows=1, cols=2, subplot_titles=("Position", "Input u = −Kx"))
fig.add_scatter(
    x=t, y=open_loop.y[0], name="no feedback", line_dash="dash", row=1, col=1
)
for label, poles in pole_sets.items():
    K = place_poles(A, B, poles).gain_matrix
    sol = solve_ivp(lambda _, x: (A - B @ K) @ x, (0, 6), x0, t_eval=t)
    u = -(K @ sol.y)[0]
    fig.add_scatter(x=t, y=sol.y[0], name=f"poles {label}", row=1, col=1)
    fig.add_scatter(x=t, y=u, name=f"poles {label}", showlegend=False, row=1, col=2)
    print(f"poles {label}: K = {K[0].round(1)}, peak |u| = {np.abs(u).max():.1f}")
fig.update_xaxes(title_text="time (s)")
fig.update_layout(height=340)
fig
```

Without feedback, the position stays at 1. Every closed loop brings it to 0, and the poles at $-6$ and $-7$ do so fastest. They also demand an initial input of 42, against 2 for the poles at $-1$ and $-2$, because the initial input is $-k_1 p(0)$ and the first entry of $K$ is 2, 12 and 42 for the three choices. The simulation puts no limit on $u$, so it does not show what an actuator that saturates would do with such a demand.

The book lists this as a limit of pole assignment. It is not obvious which poles to aim for, and the method gives no explicit control over the trade-off between the speed of convergence and the size of the input, which may be costly or impossible to apply.[^opt] [7. Optimal control](optimal-control.md) selects the gain by weighing the two.

## Two coupled masses

A larger example in the book couples two masses with springs and dampers, with the input force $u$ acting on the second mass:[^stab]

$$
m_1 \ddot{x}_1 = -k_1 x_1 - k_2 (x_1 - x_2) - b_1 \dot{x}_1, \qquad
m_2 \ddot{x}_2 = -k_2 (x_2 - x_1) - b_2 \dot{x}_2 + u,
$$

with $m_1 = m_2 = 1$, $k_1 = 1$, $k_2 = 100$, $b_1 = 2$ and $b_2 = 20$. The state $(x_1, \dot{x}_1, x_2, \dot{x}_2)$ gives a $4 \times 4$ matrix $A$ and $B = (0, 0, 0, 1/m_2)^\top$. The poles of $A$ are $-15.64$, $-3.16 \pm 11.46j$ and $-0.045$. All have a negative real part, so the origin is asymptotically stable, but the pole at $-0.045$ is slow, with a time constant of about 22 s, and the complex pair oscillates.[^stab]

The book asks for feedback that removes the oscillation and speeds up the dynamics. It moves the slowest pole to $-10$, a time constant of 0.1 s, and the oscillating pair to $-1/0.09$ and $-1/0.08$, which are $-11.1$ and $-12.5$, and it keeps the pole at $-15.64$.[^stab] The controllability matrix of this system has rank 4, so any such set of poles is reachable.[^slip] The cell computes the gain and compares the second mass's motion from a displacement of 1, with and without feedback.

```{code-cell} ipython3
m1 = m2 = 1.0
k1, k2 = 1.0, 100.0
b1, b2 = 2.0, 20.0
A4 = np.array(
    [
        [0, 1, 0, 0],
        [-(k1 + k2) / m1, -b1 / m1, k2 / m1, 0],
        [0, 0, 0, 1],
        [k2 / m2, 0, -k2 / m2, -b2 / m2],
    ]
)
B4 = np.array([[0.0], [0.0], [0.0], [1 / m2]])

poles = np.linalg.eigvals(A4)
print("poles of A:", np.sort_complex(poles).round(3))
ctrb = np.hstack([np.linalg.matrix_power(A4, k) @ B4 for k in range(4)])
print("rank of the controllability matrix:", np.linalg.matrix_rank(ctrb))

targets = [poles.real.min(), -10.0, -1 / 0.09, -1 / 0.08]  # keep the fastest pole
K4 = place_poles(A4, B4, targets).gain_matrix
print("K =", K4.round(1)[0])

x0 = [0.0, 0.0, 1.0, 0.0]  # the second mass displaced by 1
t = np.linspace(0, 20, 800)
open4 = solve_ivp(lambda _, x: A4 @ x, (0, 20), x0, t_eval=t, rtol=1e-9)
closed4 = solve_ivp(
    lambda _, x: (A4 - B4 @ K4) @ x, (0, 20), x0, t_eval=t, rtol=1e-9
)
first = t[np.argmax(np.abs(closed4.y[2]) < 0.05)]
print(f"closed loop: |x2| first below 0.05 at {first:.2f} s")
print(f"open loop: x2 = {open4.y[2, -1]:.2f} at 20 s")
print(f"peak |u| = {np.abs(K4 @ closed4.y).max():.0f}")

fig = go.Figure()
fig.add_scatter(x=t, y=open4.y[2], name="no feedback", line_dash="dash")
fig.add_scatter(x=t, y=closed4.y[2], name="state feedback")
fig.update_layout(xaxis_title="time (s)", yaxis_title="x2", height=320)
fig
```

With feedback, the second mass is back within 0.05 of the origin in under a second, while without it the displacement is still 0.37 at 20 s. The speed again has a price. The input starts at $-Kx(0) \approx -605$, in the units of $m_2 \ddot{x}_2$, set mainly by the third entry of $K$ acting on the unit displacement of the second mass.[^slip]

## When the poles cannot be assigned

The theorem requires controllability, and the requirement matters. The book's exercise is a two-state system with one input:[^stab]

$$
\dot{x}_1 = x_1 - x_2 + u, \qquad \dot{x}_2 = -x_1 + x_2 + u,
$$

under the law $u = -k_1 x_1 - k_2 x_2$. The matrix $[B, AB]$ is $\begin{bmatrix} 1 & 0 \\ 1 & 0 \end{bmatrix}$, with rank 1 instead of the 2 that controllability requires.[^stab] The characteristic polynomial of $A - BK$ is

$$
\lambda^2 + (k_1 + k_2 - 2)\lambda - 2(k_1 + k_2) = (\lambda - 2)(\lambda + k_1 + k_2),
$$

so one pole stays at $+2$ for every $K$, and the closed loop is never stable.[^slip] The cause is visible in the equations. Subtracting the second from the first gives $\dot{x}_1 - \dot{x}_2 = 2(x_1 - x_2)$, in which the input has cancelled, so the difference $x_1 - x_2$ grows as $e^{2t}$ whatever the feedback does. The input cannot reach that part of the state, and feedback moves only the poles the input reaches. The cell checks the rank and the poles for random gains.

```{code-cell} ipython3
A2 = np.array([[1.0, -1.0], [-1.0, 1.0]])
B2 = np.array([[1.0], [1.0]])
print("rank [B, AB] =", np.linalg.matrix_rank(np.hstack([B2, A2 @ B2])))

rng = np.random.default_rng(0)
for k1, k2 in rng.uniform(-10, 10, size=(4, 2)):
    poles = np.sort(np.linalg.eigvals(A2 - B2 @ np.array([[k1, k2]])).real)
    print(f"K = [{k1:6.2f}, {k2:6.2f}]  poles of A − BK: {poles.round(3)}")
```

## Holding a pendulum upright

Another exercise in the book stabilizes the pendulum of [1. State-space models](state-space-models.md) at its upright equilibrium $\theta = \pi$, with the dynamics $m\ell^2 \ddot{\theta} + b\dot{\theta} + mg\ell\sin\theta = u$ and the values $m = \ell = 1$, $b = 0.1$ and $g = 9.81$.[^stab] Near the upright position, with $\Delta\theta = \theta - \pi$ and $\sin(\pi + \Delta\theta) = -\sin\Delta\theta \approx -\Delta\theta$, the dynamics linearize to

$$
\frac{d}{dt}\begin{bmatrix} \Delta\theta \\ \omega \end{bmatrix}
= \begin{bmatrix} 0 & 1 \\ g/\ell & -b/(m\ell^2) \end{bmatrix}
\begin{bmatrix} \Delta\theta \\ \omega \end{bmatrix}
+ \begin{bmatrix} 0 \\ 1/(m\ell^2) \end{bmatrix} u.
$$

The matrix has an eigenvalue near $+3.08$, so the upright position is unstable. [Linearization](linear-systems.md#linearization) explains why the linear model describes the pendulum near the equilibrium. The book asks for time constants of 10 s and 5 s, which put the poles at $-1/10$ and $-1/5$. The characteristic polynomial of $A - BK$ is $\lambda^2 + (b + k_2)\lambda + (k_1 - g)$, so $k_2 = 0.2$ and $k_1 = g + 0.02 = 9.83$.

The cell applies $u = -k_1(\theta - \pi) - k_2\omega$ to the nonlinear pendulum from $\theta(0) = 0.9\pi$ at rest, and compares the result with the prediction of the linear closed loop.

```{code-cell} ipython3
m, length, b, g = 1.0, 1.0, 0.1, 9.81
J = m * length**2
Ap = np.array([[0.0, 1.0], [g / length, -b / J]])  # linearized at the top
Bp = np.array([[0.0], [1 / J]])
Kp = place_poles(Ap, Bp, [-1 / 10, -1 / 5]).gain_matrix
print("K =", Kp.round(3)[0])


def nonlinear(t, x):
    """The pendulum with the feedback u = −K (θ − π, ω)."""
    theta, omega = x
    u = -(Kp @ [theta - np.pi, omega])[0]
    return [omega, (u - b * omega) / J - (g / length) * np.sin(theta)]


t = np.linspace(0, 60, 600)
full = solve_ivp(nonlinear, (0, 60), [0.9 * np.pi, 0.0], t_eval=t, rtol=1e-8)
linear = solve_ivp(
    lambda _, x: (Ap - Bp @ Kp) @ x, (0, 60), [-0.1 * np.pi, 0.0], t_eval=t
)
for tt in (10, 60):
    i = np.argmin(abs(t - tt))
    print(
        f"t = {tt:2d} s: nonlinear θ/π = {full.y[0, i] / np.pi:.4f}, "
        f"linear θ/π = {1 + linear.y[0, i] / np.pi:.4f}"
    )

fig = go.Figure()
fig.add_scatter(x=t, y=full.y[0] / np.pi, name="nonlinear pendulum")
fig.add_scatter(
    x=t, y=1 + linear.y[0] / np.pi, name="linearized closed loop", line_dash="dash"
)
fig.add_hline(y=1.0, line_dash="dot", line_color="gray")
fig.update_layout(xaxis_title="time (s)", yaxis_title="angle θ / π", height=340)
fig
```

Both curves approach $\theta = \pi$. The linearized loop, a sum of two decaying exponentials, approaches without crossing $\pi$. The nonlinear pendulum crosses it at about 7 s, peaks near $1.018\pi$ at about 13.5 s, and then settles. The comparison is a calculation made for this page, and its reading is as follows. The linearization replaces $\sin\Delta\theta$ with $\Delta\theta$, an error of about 1.6 % at $\Delta\theta = 0.1\pi$. The feedback cancels most of gravity's torque and leaves a net stiffness of only $k_1 - g = 0.02$ N·m/rad, so the same model error has a far larger effect than it would with faster poles.

## When the state is not measured

Measuring every component of the state may be impossible or too costly. The book asks whether fewer physical sensors can be combined with software or "virtual" sensors that compute the rest of the state.[^obs] [8. Observers](observers.md) builds such an estimate, and the [Kalman filters](../../signal-processing-and-analysis/kalman/index.md) series treats the case of noisy measurements.

## Further reading

- [Asymptotic stabilization](https://github.com/boisgera/control-engineering-with-python/blob/master/3-2-Stabilization.md), the chapter of *Control Engineering with Python* that this page condenses, with the book's own exercises.
- [`scipy.signal.place_poles`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.place_poles.html) in the SciPy manual, for the algorithms and the limits on repeated poles.
- [5. Controllability](controllability.md), [7. Optimal control](optimal-control.md) and [8. Observers](observers.md), the neighboring pages of this series.
- [Feedback control basics](../../introduction-to-control.md) and [PID control](../../pid-control.md), the classical single-variable loop.

## References

[^stab]: Sébastien Boisgérault, [Asymptotic Stabilization](https://github.com/boisgera/control-engineering-with-python/blob/master/3-2-Stabilization.md), *Control Engineering with Python*, commit `ec251a2`: the linear feedback $u = -Kx$, the closed-loop dynamics $\dot{x} = (A - BK)x$ and the eigenvalue test, the requirement that the state be measured, the spectrum as a multiset, the pole assignment theorem, the `place_poles` limit on repeated poles, the double integrator with $K = [2, 3]$, the two-state exercise and the pendulum exercise with its linearization and time constants. Retrieved 2026-12-12. CC BY 4.0.
[^opt]: Sébastien Boisgérault, [Optimal Control](https://github.com/boisgera/control-engineering-with-python/blob/master/3-3-Optimal-Control.md), *Control Engineering with Python*, commit `ec251a2`: "Limitations of Pole Assignment". Retrieved 2026-12-12. CC BY 4.0.
[^obs]: Sébastien Boisgérault, [Observers](https://github.com/boisgera/control-engineering-with-python/blob/master/4-1-Observers.md), *Control Engineering with Python*, commit `ec251a2`: the motivation for "virtual" or "software" sensors. Retrieved 2026-12-12. CC BY 4.0.
[^scipy]: SciPy, [`scipy.signal.place_poles`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.place_poles.html), SciPy manual: computes $K$ so that the eigenvalues of $A - BK$ are as close as possible to the requested poles. Retrieved 2026-12-12. BSD 3-Clause.
[^slip]: The rank, gain and response of the two-mass system, the factored polynomial, the cancellation of the input in $\dot{x}_1 - \dot{x}_2$, the choice $k_1 = g + 0.02$, $k_2 = 0.2$, the printed gains and angles, and the comparison of the nonlinear and linear closed loops are calculations made for this page. The book's solution to the two-state exercise writes the polynomial as $s^2 + (k_1 + k_2)s - 2(k_1 + k_2)$, which omits the $-2s$ term of the expansion. Its conclusion that the poles cannot be assigned freely is unchanged, and the cell checks the poles numerically.

Adapted from Sébastien Boisgérault, [Control Engineering with Python](https://github.com/boisgera/control-engineering-with-python), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
