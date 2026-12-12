---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 1. State-space models

{.lead}
A state-space model writes the dynamics of a system as first-order differential equations in a vector of variables, the state. An input that acts on the system and an output that is measured complete the model.

{download}`This page as a notebook <state-space-models.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses a simulated pendulum and requires no hardware.

## State and vector field

Control theory models a dynamical system with time-dependent variables that obey equations tying the system's past, present and future together.[^intro] A state-space model collects those variables in one vector, the state $x \in \mathbb{R}^n$, and describes its evolution with a first-order ordinary differential equation (ODE):

$$
\dot{x} = f(x).
$$

The space $\mathbb{R}^n$ is the state space. The function $f: \mathbb{R}^n \to \mathbb{R}^n$ is a vector field that assigns a direction and a speed to every point of the state space. A solution is a differentiable function $x(t)$ whose derivative equals $f(x(t))$ at every time. An initial value problem fixes the state at a starting time, $x(t_0) = x_0$, and asks for the solution that follows. In a plane, the vector field is a field of arrows, and a stream plot draws many solutions at once as curves that follow the arrows.[^models]

## Higher-order equations

Many laws in physics are second order, such as Newton's law for a position. The state-space form requires only first-order equations, and an ODE of order $n$,

$$
y^{(n)} = g\bigl(y, \dot{y}, \dots, y^{(n-1)}\bigr),
$$

converts to an equivalent first-order system without loss. The state collects $y$ and its derivatives, $(y_0, \dots, y_{n-1}) = (y, \dot{y}, \dots, y^{(n-1)})$, and each state variable is the derivative of the previous one:

$$
\dot{y}_0 = y_1,\quad \dot{y}_1 = y_2,\quad \dots,\quad \dot{y}_{n-1} = g(y_0, \dots, y_{n-1}).
$$

The last equation carries the original law.[^models] For Newton's law $m\ddot{p} = F$, the state $(p, v)$ with $v = \dot{p}$ gives $\dot{p} = v$ and $\dot{v} = F/m$.

## A pendulum

The book's example is a pendulum, a mass $m$ on a rod of length $\ell$ that swings about a pivot at angle $\theta$ from the downward vertical. The energy is a kinetic part $\tfrac{1}{2} m \ell^2 \dot{\theta}^2$ plus a potential part $-mg\ell\cos\theta$. A friction torque $-b\dot{\theta}$ removes energy at the rate $b\dot{\theta}^2$, and the energy balance yields a second-order equation:[^models]

$$
m\ell^2 \ddot{\theta} + b\dot{\theta} + mg\ell \sin\theta = 0.
$$

```{raw} html
<figure style="margin: 1.5rem auto; max-width: 340px; text-align: center;">
<svg viewBox="0 0 340 270" width="100%" role="img" aria-label="A pendulum: a rod from a pivot to a mass, at angle theta from the downward vertical, with the gravity force mg pointing down from the mass.">
  <g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
    <path d="M110 24 H230" />
    <path d="M125 24 l-10 -10 M145 24 l-10 -10 M165 24 l-10 -10 M185 24 l-10 -10 M205 24 l-10 -10 M225 24 l-10 -10" stroke-width="1.5" />
    <path d="M170 24 V200" stroke-dasharray="6 6" opacity="0.55" />
    <path d="M170 24 L 94 178" />
    <path d="M170 74 A 50 50 0 0 1 148 69" stroke-width="2" />
    <path d="M94 193 V 238" />
    <path d="M94 238 l-6 -11 M94 238 l6 -11" />
  </g>
  <circle cx="170" cy="24" r="5" fill="currentColor" />
  <circle cx="94" cy="178" r="15" fill="currentColor" fill-opacity="0.2" stroke="currentColor" stroke-width="2.5" />
  <g fill="currentColor" font-family="sans-serif" font-size="16">
    <text x="148" y="102" font-style="italic">θ</text>
    <text x="112" y="108" font-style="italic">ℓ</text>
    <text x="106" y="224" font-style="italic">mg</text>
    <text x="178" y="200" opacity="0.7">vertical</text>
  </g>
</svg>
<figcaption>A pendulum with a mass $m$ on a rod of length $\ell$, at angle $\theta$ from the downward vertical. Recreated from the book's figure.</figcaption>
</figure>
```

Taking the angular velocity $\omega = \dot{\theta}$ as a second variable gives the state $x = (\theta, \omega)$, and the model becomes a first-order system:[^models]

$$
\dot{\theta} = \omega,\qquad
\dot{\omega} = -\frac{b}{m\ell^2}\,\omega - \frac{g}{\ell}\sin\theta.
$$

The first cells define the vector field for $m = 1$ kg, $\ell = 1$ m and $g = 9.81$ m/s², with an input torque $u$ that a later section explains, and draw its stream plot for $b = 0$.

```{code-cell} ipython3
import matplotlib.pyplot as plt
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.integrate import solve_ivp

from learning.style import set_matplotlib_style, set_plotly_style

set_matplotlib_style()
set_plotly_style()
```

```{code-cell} ipython3
m, length, g = 1.0, 1.0, 9.81  # kg, m, m/s²
J = m * length**2  # moment of inertia about the pivot, kg·m²


def f(x, u=0.0, b=0.0):
    """State derivative: x = (angle in rad, angular velocity in rad/s)."""
    theta, omega = x
    return np.array([omega, (u - b * omega) / J - (g / length) * np.sin(theta)])


theta_grid = np.linspace(-1.5 * np.pi, 1.5 * np.pi, 40)
omega_grid = np.linspace(-8, 8, 40)
TH, OM = np.meshgrid(theta_grid, omega_grid)
dTH, dOM = f([TH, OM])  # the vector field on the grid

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.streamplot(TH, OM, dTH, dOM, color="0.5", linewidth=0.8, density=1.4)
ax.set_xticks([-np.pi, 0, np.pi], ["−π", "0", "π"])
ax.set_xlabel("angle θ (rad)")
ax.set_ylabel("angular velocity ω (rad/s)")
ax.set_title("Frictionless pendulum in the state space")
plt.show()
```

The closed curves around $(0, 0)$ are swings back and forth. The wavy curves at the top and bottom are full rotations, where the pendulum keeps going over the top. The vector field vanishes where $\omega = 0$ and $\sin\theta = 0$, which is $\theta = 0$ for the pendulum hanging at rest and $\theta = \pm\pi$ for the pendulum balanced upright. [2. Stability](stability.md) studies such points.

Without friction the energy stays constant, which fixes the boundary between the two kinds of motion. Starting from the bottom, the pendulum reaches the top only if the kinetic energy at the bottom covers the potential energy difference, which gives $|\omega_0| \ge 2\sqrt{g/\ell}$.[^models] For $\ell = 1$ m the threshold is $2\sqrt{9.81} \approx 6.26$ rad/s.

## Inputs and outputs

A system that is acted on has an input $u \in \mathbb{R}^m$ in the dynamics, $\dot{x} = f(x, u)$. A system that is observed has an output $y = g(x, u) \in \mathbb{R}^p$, which is generally the quantities that can be measured. The state itself may not be measured.[^lti]

```{raw} html
<figure style="margin: 1.5rem auto; max-width: 560px; text-align: center;">
<svg viewBox="0 0 560 150" width="100%" role="img" aria-label="A block diagram: input u enters a block labelled system with state x, and output y leaves it.">
  <defs>
    <marker id="ssm-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M1 1 L9 5 L1 9" fill="none" stroke="currentColor" stroke-width="1.8" />
    </marker>
  </defs>
  <g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
    <path d="M40 75 H150" marker-end="url(#ssm-arrow)" />
    <rect x="150" y="30" width="260" height="90" rx="8" />
    <path d="M410 75 H520" marker-end="url(#ssm-arrow)" />
  </g>
  <g fill="currentColor" font-family="sans-serif" font-size="17" text-anchor="middle">
    <text x="95" y="62" font-style="italic">u</text>
    <text x="280" y="62">ẋ = f(x, u)</text>
    <text x="280" y="92">y = g(x, u)</text>
    <text x="465" y="62" font-style="italic">y</text>
  </g>
</svg>
<figcaption>A state-space model with input $u$ and output $y$. The state $x$ stays inside the block.</figcaption>
</figure>
```

For the pendulum, a torque $u$ at the pivot adds $u/(m\ell^2)$ to $\dot{\omega}$. The output is the angle $y = \theta$, as an {gloss}`encoder` at the pivot measures it. The torque input is an extension of the book's pendulum made for this page. The cell below simulates two runs with friction $b = 0.5$ N·m·s/rad. In the first, the pendulum is released from 135° with no torque. In the second, a constant 2 N·m torque acts from rest at the bottom.

```{code-cell} ipython3
b = 0.5  # friction coefficient, N·m·s/rad
t = np.linspace(0, 10, 500)
runs = {
    "released from 135°, no torque": (3 * np.pi / 4, 0.0),
    "constant torque from the bottom": (0.0, 2.0),
}

fig = make_subplots(
    rows=1, cols=2, subplot_titles=("State trajectory", "Output seen by the encoder")
)
for i, (label, (theta0, u)) in enumerate(runs.items()):
    sol = solve_ivp(lambda t, x: f(x, u=u, b=b), (0, 10), [theta0, 0.0], t_eval=t)
    color = ("#2dd4bf", "#f59e0b")[i]
    fig.add_scatter(
        x=sol.y[0], y=sol.y[1], name=label, line_color=color, row=1, col=1
    )
    fig.add_scatter(
        x=t, y=sol.y[0], name=label, line_color=color, showlegend=False, row=1, col=2
    )
fig.update_xaxes(title_text="θ (rad)", row=1, col=1)
fig.update_yaxes(title_text="ω (rad/s)", row=1, col=1)
fig.update_xaxes(title_text="time (s)", row=1, col=2)
fig.update_yaxes(title_text="y = θ (rad)", row=1, col=2)
fig.update_layout(height=380)
fig
```

Both trajectories spiral into a rest point, because friction removes energy. With no torque, the rest point is the bottom, $(0, 0)$. With the constant torque, it is where the torque balances gravity, $\sin\theta = u/(mg\ell)$, which gives about 0.21 rad for the values here. Setting $f(x, u) = 0$ yields that rest point.

The input and the output are the connections to a feedback loop. A controller sets $u$ and reads $y$, as in [feedback control basics](../../introduction-to-control.md) and [PID control](../../pid-control.md). When the output carries only part of the state, such as the angle without the angular velocity, the rest of the state can be reconstructed by an [observer](observers.md), and the [Kalman filters](../../signal-processing-and-analysis/kalman/index.md) series covers the noisy case.

## From a model to a trajectory

Most models have no closed-form solution. A simulation approximates the solution $x(t)$ of the initial value problem on a finite time span $[t_0, t_f]$.[^sim] The simplest method, the Euler scheme, takes a small fixed time step $\Delta t$ and adds $\Delta t$ times the current rate of change to the state:[^sim]

$$
x(t + \Delta t) \simeq x(t) + \Delta t \, f(x(t)).
$$

For the rotation system $\dot{x}_1 = -x_2$, $\dot{x}_2 = x_1$ from $x(0) = (1, 0)$, the exact solution is $x_1 = \cos t$, $x_2 = \sin t$, a point that circles the origin at radius 1.[^sim] The Euler step multiplies the radius by $\sqrt{1 + \Delta t^2}$, because $\|x + \Delta t\,Jx\|^2 = (1 + \Delta t^2)\|x\|^2$ for the rotation matrix $J$. The trajectory therefore spirals outward, and a smaller step reduces the drift at the cost of more steps. The SciPy function `solve_ivp` is the solver the book uses in place of a hand-written loop.[^sim]

`solve_ivp` varies its step size. It takes large steps where the solution changes slowly and small ones where it changes fast, and it keeps the local error $e(t)$ within $\mathrm{atol} + \mathrm{rtol} \cdot |x(t)|$, where the absolute tolerance `atol` and the relative tolerance `rtol` default to $10^{-6}$ and $10^{-3}$.[^sim][^scipy] Its default method is the Runge-Kutta scheme `RK45`.[^scipy] The cell compares the two approaches on the rotation system over five seconds.

```{code-cell} ipython3
def rotation(t, x):
    """The rotation system: x1' = -x2 and x2' = x1."""
    return np.array([-x[1], x[0]])


def euler(fun, t_span, x0, dt):
    """Fixed-step Euler scheme: x(t + dt) = x(t) + dt * fun(t, x(t))."""
    t = np.arange(t_span[0], t_span[1] + dt / 2, dt)
    x = np.empty((len(x0), len(t)))
    x[:, 0] = x0
    for k in range(len(t) - 1):
        x[:, k + 1] = x[:, k] + dt * fun(t[k], x[:, k])
    return t, x


t_span, x0 = (0.0, 5.0), [1.0, 0.0]
runs = {f"Euler, dt = {dt}": euler(rotation, t_span, x0, dt) for dt in (0.1, 0.01)}
r = solve_ivp(rotation, t_span, x0)  # default method and tolerances
runs["solve_ivp, defaults"] = (r.t, r.y)

fig = go.Figure()
for name, (t, x) in runs.items():
    fig.add_scatter(x=t, y=np.hypot(*x), name=name, mode="lines")
    print(
        f"{name:22s} steps = {len(t) - 1:4d}, final radius = {np.hypot(*x[:, -1]):.4f}"
    )
fig.add_hline(y=1.0, line_dash="dash", line_color="gray")
fig.update_layout(xaxis_title="time (s)", yaxis_title="radius ‖x‖", height=340)
fig
```

The radius of the exact solution stays at 1. Euler with $\Delta t = 0.1$ takes 50 steps and ends at a radius of $(1 + 0.1^2)^{25} \approx 1.28$. The smaller step stays closer at the cost of ten times the steps. The adaptive solver uses 9 steps and ends within $10^{-3}$ of the circle. More points for a plot come from `dense_output=True`, which returns the solution as a function of time that interpolates between steps with little extra computation.[^sim]

## When a solution stops existing

A simulation assumes that a solution exists on the whole time span, and it does not always. The system $\dot{x} = x^2$ with $x(0) = 1$ has the solution $x(t) = 1/(1 - t)$, which grows without bound as $t$ approaches 1. No solution is defined for $t \ge 1$. The solution is local, defined on $[0, 1[$, and it cannot be extended, so it is maximal. A solution defined for all $t \ge 0$ is global.[^wellposed]

If $f$ is continuous, every initial state has at least one local solution that extends to a maximal one. A maximal solution is either global or blows up, with $\|x(t)\| \to \infty$ as $t$ approaches a finite end time. Proving that $\|x(t)\|$ stays finite on every finite time span shows that a solution is global.[^wellposed]

Existence is not the only requirement. The system $\dot{x} = \sqrt{x}$ with $x(0) = 0$ has a solution that stays at 0. It also has a solution that stays at 0 until any time $\tau$ and then follows $(t - \tau)^2/4$, so each $\tau \ge 0$ gives another maximal solution. Uniqueness of the maximal solution holds when the Jacobian matrix $\partial f/\partial x$ exists and is continuous, and the solution then depends continuously on the initial state.[^wellposed]

The cell reproduces both failures. The default run on $\dot{x} = x^2$ stops near $t = 1$ with a failure status, and an event that ends the run when the state passes $10^6$ makes the stop deliberate. The runs of $\dot{x} = \sqrt{|x|}$ from two initial states $10^{-12}$ apart return one trajectory each, with no sign that others exist.

```{code-cell} ipython3
def blow_up(t, x):
    return x**2


def too_big(t, x):
    return x[0] - 1e6


too_big.terminal = True  # stop the run when the event occurs

failed = solve_ivp(blow_up, (0.0, 3.0), [1.0])
print(f"default run: status {failed.status}, stopped at t = {failed.t[-1]:.4f}")
stopped = solve_ivp(blow_up, (0.0, 3.0), [1.0], events=too_big, rtol=1e-8)
print(f"event run: stopped at t = {stopped.t[-1]:.6f}, x = {stopped.y[0, -1]:.0f}")

t_exact = np.linspace(0.0, 0.99, 400)
fig = go.Figure()
fig.add_scatter(
    x=t_exact, y=1 / (1 - t_exact), name="exact 1/(1 − t)", line_dash="dash"
)
fig.add_scatter(x=stopped.t, y=stopped.y[0], name="solve_ivp", mode="markers")
fig.update_layout(
    xaxis=dict(title="time (s)", range=[0, 1.1]),
    yaxis=dict(title="x", range=[0, 50]),
    height=340,
)
fig.show()


def sqrt_rate(t, x):
    return np.sqrt(np.abs(x))


for x0 in (0.0, 1e-12):
    r = solve_ivp(sqrt_rate, (0.0, 4.0), [x0])
    print(f"x(0) = {x0:g} gives x(4) = {r.y[0, -1]:.4f}")
```

The first run stays at 0 because $f(0) = 0$. The second follows $(\sqrt{x_0} + t/2)^2$ and reaches about 4. The two runs start $10^{-12}$ apart and end about 4 apart, because $\sqrt{|x|}$ has no continuous derivative at 0.

## In Nominal

The output $y(t)$ of a simulated model is a time series, comparable with a recorded channel. [Time series data](../../time-series-data.md) describes how recorded signals are organized, and [Derived channels](../../derived-channels.md) describes computing new channels from existing ones.

## Further reading

- The book's chapters [Models](https://github.com/boisgera/control-engineering-with-python/blob/master/1-1-Models.md), [Simulation](https://github.com/boisgera/control-engineering-with-python/blob/master/1-2-Simulation.md) and [Well-posedness](https://github.com/boisgera/control-engineering-with-python/blob/master/1-3-Well-Posedness.md), with the exercises and proofs this page omits.
- [`solve_ivp`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html) in the SciPy manual, for the other methods, events and stiff solvers.
- [2. Stability](stability.md), on where trajectories go as time grows.

## References

[^intro]: Sébastien Boisgérault, [Introduction](https://github.com/boisgera/control-engineering-with-python/blob/master/0-1-Introduction.md), *Control Engineering with Python*, "Dynamical Systems (Abstract)". Retrieved 2026-12-12. CC BY 4.0.
[^models]: Sébastien Boisgérault, [Models](https://github.com/boisgera/control-engineering-with-python/blob/master/1-1-Models.md), *Control Engineering with Python*: the ODE $\dot{x} = f(x)$, the state, state space and vector field, solutions and initial value problems, stream plots, the equivalence of higher-order ODEs to first-order systems, and the pendulum exercise with its state-space form and the $2\sqrt{g/\ell}$ threshold. The book writes the friction torque as $-b\dot{\theta}$ in the exercise and $-b\theta$ once in its solution. This page uses $-b\dot{\theta}$. Retrieved 2026-12-12. CC BY 4.0.
[^lti]: Sébastien Boisgérault, [LTI models](https://github.com/boisgera/control-engineering-with-python/blob/master/2-1-LTI-Models.md), *Control Engineering with Python*, "Non-autonomous Systems": $\dot{x} = f(x, u)$ and $y = g(x, u)$. Retrieved 2026-12-12. CC BY 4.0.
[^sim]: Sébastien Boisgérault, [Simulation](https://github.com/boisgera/control-engineering-with-python/blob/master/1-2-Simulation.md), *Control Engineering with Python*: initial value problems on a finite span, the Euler scheme, the rotation example, `solve_ivp`, its tolerances and dense output. Retrieved 2026-12-12. CC BY 4.0.
[^wellposed]: Sébastien Boisgérault, [Well-posedness](https://github.com/boisgera/control-engineering-with-python/blob/master/1-3-Well-Posedness.md), *Control Engineering with Python*: the blow-up example $\dot{x} = x^2$, local, global and maximal solutions, the existence and uniqueness theorems and the non-uniqueness example $\dot{x} = \sqrt{x}$. Retrieved 2026-12-12. CC BY 4.0.
[^scipy]: SciPy, [`solve_ivp`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html), SciPy manual: the default method `RK45`, the default tolerances and the event options. Retrieved 2026-12-12. BSD 3-Clause.

The Euler radius factor, the printed step counts and radii, the $\sqrt{|x|}$ run, the torque input and its rest point are calculations made for this page.

Adapted from Sébastien Boisgérault, [Control Engineering with Python](https://github.com/boisgera/control-engineering-with-python), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
