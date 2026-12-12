---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 2. Stability

{.lead}
Stability describes the long-term behavior of a system $\dot{x} = f(x)$ near an equilibrium: whether solutions approach it, and whether a small disturbance stays small. Attractivity, asymptotic stability and stability are three distinct properties, and a phase portrait shows how they differ.

{download}`This page as a notebook <stability.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses simulated systems and requires no hardware.

## Long-term behavior

[State-space models](state-space-models.md) introduce the model $\dot{x} = f(x)$ and its solutions. The analysis below assumes a well-posed system, in which each initial state has one maximal solution.[^asym] Well-posedness controls solutions on finite time spans only, so the behavior as $t \to +\infty$ needs its own definitions.[^asym]

Simple equations can produce complicated long-term behavior. The solutions of the Lorenz system, three coupled equations, are global, do not converge to a limit and do not blow up. They oscillate forever between two regions of the state space, and the pattern depends so sensitively on the initial state that long-term prediction is practically impossible. The system is chaotic.[^asym] Many systems behave more predictably, and a controller can make an unruly one more acceptable.[^asym]

## Equilibria

An equilibrium of $\dot{x} = f(x)$ is a state $x_e$ whose maximal solution is global and equals $x_e$ at every time. The condition is equivalent to

$$
f(x_e) = 0,
$$

because the constant function $x_e$ solves the equation exactly when the derivative vanishes at $x_e$.[^asym] A system can have several equilibria. Three properties describe the solutions around one, in order of increasing subtlety: attractivity is the simplest and often too weak, asymptotic stability is stronger, and stability is the subtlest.[^asym]

## Attractivity

An equilibrium $x_e$ is globally attractive if, for every initial state, the maximal solution is global and $x(t) \to x_e$ as $t \to +\infty$. It is locally attractive if the same holds for every initial state close enough to $x_e$, which means within some distance $r > 0$.[^asym]

A globally attractive equilibrium is the only equilibrium of its system. If $x_2$ were another one, the solution that starts at $x_2$ would stay there forever, and it could not also converge to $x_e$.[^asym]

The book illustrates the definitions with three systems in the plane, each with an equilibrium at the origin:[^asym]

- $\dot{x} = -2x + y$, $\dot{y} = -2y + x$ is globally attractive. Every path ends at the origin.
- $\dot{x} = -2x + y^3$, $\dot{y} = -2y + x^3$ is locally attractive. Paths that start near the origin end there, and some paths that start farther out do not.
- $\dot{x} = -2x + y$, $\dot{y} = 2y - x$ is not attractive. Some paths leave the neighborhood of the origin and never return.

The second cell draws a stream plot of each system, which shows the direction of motion at every point and follows paths as curves, and checks the equilibria of the middle system. Besides the origin, it has equilibria at $(\sqrt{2}, \sqrt{2})$ and $(-\sqrt{2}, -\sqrt{2})$, where $f$ vanishes. Those two points are calculated for this page and are not in the book. They show why the origin cannot be globally attractive. The same cell then starts the middle system slightly inside and slightly outside the equilibrium at $(\sqrt{2}, \sqrt{2})$, at $(1.3, 1.3)$ and $(1.5, 1.5)$ on the diagonal.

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
def global_(xy):
    x, y = xy
    return np.array([-2 * x + y, -2 * y + x])


def local(xy):
    x, y = xy
    return np.array([-2 * x + y**3, -2 * y + x**3])


def none(xy):
    x, y = xy
    return np.array([-2 * x + y, 2 * y - x])


r = np.sqrt(2)
print("f at (√2, √2):", local((r, r)))  # zero up to rounding

fig, axes = plt.subplots(1, 3, figsize=(9, 3.2))
grid = np.linspace(-3, 3, 41)
gx, gy = np.meshgrid(grid, grid)
for ax, f, title in zip(
    axes,
    (global_, local, none),
    ("Globally attractive", "Locally attractive", "Not attractive"),
    strict=True,
):
    dx, dy = f((gx, gy))
    ax.streamplot(gx, gy, dx, dy, color="0.6", linewidth=0.8, density=1.1)
    ax.plot(0, 0, "o", color="C0")
    if f is local:
        ax.plot([r, -r], [r, -r], "o", color="tab:red")  # the other equilibria
    ax.set(xlim=(-3, 3), ylim=(-3, 3), title=title, aspect="equal")
fig.tight_layout()
plt.show()


def escaped(t, xy):
    return np.hypot(*xy) - 50  # ends a run that has left for good


escaped.terminal = True

for start in ((1.3, 1.3), (1.5, 1.5)):
    sol = solve_ivp(
        lambda t, xy: local(xy), (0, 6), start, events=escaped, rtol=1e-8
    )
    end = "reaches the origin" if np.hypot(*sol.y[:, -1]) < 1e-3 else "runs away"
    print(f"start {start}: {end}")
```

The blue dot marks the origin and the red dots the other two equilibria of the middle system. A path that starts at $(1.3, 1.3)$ reaches the origin, and one that starts at $(1.5, 1.5)$ runs away. The boundary between the two outcomes passes through the equilibrium between them.

Attractivity states only that solutions end up at the equilibrium. For every initial state and every distance $\epsilon > 0$, a time $\tau$ exists after which the solution stays within $\epsilon$ of $x_e$. The time $\tau$ can depend strongly on the initial state, and nearby initial states can converge at very different speeds. That does not contradict well-posedness, because continuity with respect to the initial state holds only on finite time spans.[^asym]

## Asymptotic stability and stability

Asymptotic stability strengthens attractivity by making the convergence robust to the choice of initial state. For a set $X_0$ of initial states, $X(t)$ denotes the set of states that the solutions starting in $X_0$ reach at time $t$. The equilibrium is globally asymptotically stable if every bounded $X_0$ shrinks onto the equilibrium, $X(t) \to \{x_e\}$, where the limit means

$$
\sup_{x \in X(t)} \|x - x_e\| \to 0
$$

as $t \to +\infty$. This is the Hausdorff distance between $X(t)$ and $\{x_e\}$. The equilibrium is locally asymptotically stable if the same holds for every set $X_0$ inside a ball of some radius $r$ around $x_e$.[^asym] The waiting time for convergence is then common to a whole neighborhood of initial states, instead of being attached to one state.[^asym]

Stability concerns the whole path instead of its end. The equilibrium $x_e$ is stable if, for every $r > 0$, a $\rho \le r$ exists such that every solution that starts within $\rho$ of $x_e$ is global and stays within $r$ of $x_e$ at all times.[^asym] A small disturbance of the state stays small.

```{raw} html
<figure style="margin: 1.5rem auto; max-width: 420px; text-align: center;">
<svg viewBox="0 0 420 300" width="100%" role="img" aria-label="Two concentric circles around an equilibrium point. A path starts inside the inner circle of radius rho, wanders, and stays inside the outer circle of radius r.">
  <g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
    <circle cx="210" cy="150" r="125" stroke-dasharray="8 7" opacity="0.7" />
    <circle cx="210" cy="150" r="52" />
    <path d="M232 128 C 220 170, 160 190, 150 140 C 140 90, 220 60, 270 90 C 310 115, 300 190, 250 200 C 220 206, 200 175, 212 152" />
    <path d="M210 150 L 306 230" stroke-width="1.5" opacity="0.7" />
    <path d="M210 150 L 158 150" stroke-width="1.5" opacity="0.7" />
  </g>
  <circle cx="210" cy="150" r="5" fill="currentColor" />
  <circle cx="232" cy="128" r="5" fill="currentColor" fill-opacity="0.45" stroke="currentColor" stroke-width="2" />
  <g fill="currentColor" font-family="sans-serif" font-size="16">
    <text x="184" y="174" font-style="italic">x<tspan dy="4" font-size="12" font-style="normal">e</tspan></text>
    <text x="242" y="126" font-size="14">x(0)</text>
    <text x="316" y="246" font-style="italic">r</text>
    <text x="180" y="144" font-style="italic">ρ</text>
  </g>
</svg>
<figcaption>Stability of an equilibrium $x_e$. For the distance $r$, a starting distance $\rho \le r$ exists such that every path that starts within $\rho$ of $x_e$ stays within $r$. Recreated from the definition in the book.</figcaption>
</figure>
```

For a well-posed system, a locally asymptotically stable equilibrium is stable. After a finite time $\tau$, the image of the ball of radius $r$ lies inside that ball. On $[0, \tau]$, continuity with respect to the initial state keeps paths that start close enough to $x_e$ inside the ball. Together the two facts bound every path that starts close to $x_e$.[^asym] The converse is false, as the Vinograd system below shows.

## A pendulum

A pendulum with mass $m$, rod length $\ell$, gravity $g$ and friction coefficient $b \ge 0$ obeys

$$
m\ell^2\ddot{\theta} + b\dot{\theta} + mg\ell\sin\theta = 0.
$$

With $\omega = \dot{\theta}$, the state $(\theta, \omega)$ follows a first-order system whose equilibria satisfy $\omega = 0$ and $\sin\theta = 0$, that is $\theta = k\pi$ for an integer $k$.[^asym] The pendulum has several equilibria, so none is globally attractive.[^asym]

With friction, the stream plot shows that the equilibria at $\theta = 2k\pi$, where the pendulum hangs down, are asymptotically stable, and that the equilibria at odd multiples of $\pi$, where it stands upright, are not locally attractive.[^asym] Without friction, $b = 0$, the equilibrium at the origin is not locally attractive either.[^asym]

The proof for $b = 0$ uses the mechanical energy

$$
E(\theta, \omega) = \tfrac{1}{2} m\ell^2\omega^2 - mg\ell\cos\theta.
$$

For $b = 0$ the derivative of $E$ along a solution is zero, so $E$ is constant. The energy has a strict local minimum at the origin, $E(0, 0) = -mg\ell$. If the origin attracted every nearby path, $E$ would have to converge to this minimum, which a constant value above the minimum cannot do. The same computation with friction gives $\dot{E} = -b\omega^2$, so the energy never increases and decreases whenever the pendulum moves.[^asym] A function that never increases along solutions and is smallest at the equilibrium is the idea behind Lyapunov's direct method, a standard way to prove stability. The book's argument uses the same kind of function without naming the method.[^lyap]

The next cell draws the energy as contour lines in the state plane and one path from $\theta = 2$ rad at rest, for $m = \ell = 1$, $g = 9.81$ and two friction values.

```{code-cell} ipython3
g = 9.81


def pendulum(b):
    def f(t, state):
        theta, omega = state
        return [omega, -b * omega - g * np.sin(theta)]

    return f


def energy(theta, omega):
    """Mechanical energy per unit of m·ℓ² (m = ℓ = 1)."""
    return omega**2 / 2 - g * np.cos(theta)


t = np.linspace(0, 15, 1500)
paths = {
    b: solve_ivp(pendulum(b), (0, 15), (2.0, 0.0), t_eval=t, rtol=1e-9, atol=1e-10).y
    for b in (1.0, 0.0)
}

theta = np.linspace(-3.5, 3.5, 200)
omega = np.linspace(-6, 6, 200)
levels = energy(*np.meshgrid(theta, omega))

fig = make_subplots(
    rows=1, cols=2, shared_yaxes=True, subplot_titles=("b = 1", "b = 0")
)
for col, (b, (th, om)) in enumerate(paths.items(), start=1):
    fig.add_contour(
        x=theta,
        y=omega,
        z=levels,
        contours_coloring="none",
        line_color="gray",
        line_width=1,
        ncontours=14,
        showscale=False,
        row=1,
        col=col,
    )
    fig.add_scatter(
        x=th,
        y=om,
        line_color="#2dd4bf",
        name="path from θ = 2 rad",
        showlegend=col == 1,
        row=1,
        col=col,
    )
    fig.add_scatter(
        x=[0],
        y=[0],
        mode="markers",
        marker_color="#ef4444",
        name="equilibrium",
        showlegend=col == 1,
        row=1,
        col=col,
    )
    fig.update_xaxes(title_text="θ (rad)", row=1, col=col)
fig.update_yaxes(title_text="ω (rad/s)", row=1, col=1)
fig.update_layout(height=380)
fig
```

With friction, the path crosses the contour lines inward and ends at the minimum, the hanging position. Without friction, it stays on one contour line forever.

The second cell plots the energy of both paths against time.

```{code-cell} ipython3
fig = go.Figure()
for b, (th, om) in paths.items():
    fig.add_scatter(x=t, y=energy(th, om), name=f"b = {b:g}")
fig.add_hline(y=-g, line_dash="dash", line_color="gray")
fig.update_layout(xaxis_title="time (s)", yaxis_title="E / (mℓ²) (s⁻²)", height=320)
fig
```

The energy of the path with friction falls from $4.08$ to the minimum $-g = -9.81$, shown as the dashed line. The energy of the frictionless path stays at its initial value of $4.08$. Both values are calculated for this page.

## Attractive but not stable

The Vinograd system

$$
\dot{x} = \frac{x^2(y - x) + y^5}{x^2 + y^2\left(1 + (x^2 + y^2)^2\right)},\qquad
\dot{y} = \frac{y^2(y - 2x)}{x^2 + y^2\left(1 + (x^2 + y^2)^2\right)}
$$

has a single equilibrium, the origin. An equilibrium requires $y^2(y - 2x) = 0$ and $x^2(y - x) + y^5 = 0$. If $y = 0$, the second equation gives $x = 0$. If $y \ne 0$, the first equation gives $y = 2x$, and substituting it into the second gives $x^3(1 + 32x^2) = 0$, so $x = 0$ and then $y = 0$, which contradicts $y \ne 0$.[^asym]

The phase portrait suggests that the origin is globally attractive, because every path appears to end there. The origin is nevertheless not stable. A path that starts at $(0, \varepsilon)$, however small $\varepsilon$ is, first travels a long way from the origin before it returns.[^asym] The book reports a distance above $1$ for $\varepsilon = 10^{-10}$. The cell below repeats the experiment with tight solver tolerances for three values of $\varepsilon$ and finds a peak distance of about $0.94$, the same for all three. The exact threshold does not change the conclusion. For any $r < 0.94$, no starting distance $\rho$ keeps these paths within $r$, because the peak does not shrink with $\varepsilon$. The peak value and the path times are calculations for this page.

```{code-cell} ipython3
def vinograd(t, xy):
    x, y = xy
    q = x**2 + y**2 * (1 + (x**2 + y**2) ** 2)
    return [(x**2 * (y - x) + y**5) / q, y**2 * (y - 2 * x) / q]


t = np.linspace(0, 100, 4000)
fig = go.Figure()
for eps in (1e-1, 1e-3, 1e-10):
    sol = solve_ivp(vinograd, (0, 100), (0, eps), t_eval=t, rtol=1e-9, atol=1e-12)
    dist = np.hypot(*sol.y)
    print(f"eps = {eps:g}: peak distance {dist.max():.3f}, final {dist[-1]:.1e}")
    fig.add_scatter(x=t, y=dist, name=f"ε = {eps:g}")
fig.update_layout(
    xaxis_title="time (s)",
    yaxis_title="distance from the origin",
    xaxis_range=[0, 40],
    height=340,
)
fig
```

All three paths end at the origin, which makes it attractive. Each climbs to the same peak first, which makes it unstable. An equilibrium can therefore attract every path without being stable, and asymptotic stability excludes this case because it requires stability as well as convergence.[^asym]

## Stability and control

A feedback loop holds a system at a chosen equilibrium. The question for design is whether inputs $u$ can make a system $\dot{x} = Ax$ that is not asymptotically stable at the origin so, in $\dot{x} = Ax + Bu$.[^stab] [State feedback](state-feedback.md) takes up that question. For a linear system, the answer to the stability question is short. The origin of $\dot{x} = Ax$ is globally asymptotically stable exactly when every eigenvalue of $A$ has a negative real part, and for linear systems global asymptotic stability is equivalent to local attractivity.[^lti] [Linear systems](linear-systems.md) develops this result. The loops in [feedback control basics](../../introduction-to-control.md) and [PID control](../../pid-control.md) hold a heater at a setpoint with the same goal.

## Further reading

- [Asymptotic Behavior](https://github.com/boisgera/control-engineering-with-python/blob/master/1-4-Asymptotic-Behavior.md), the book chapter this page condenses, with the Lorenz and Hadley systems, the exercises and their solutions.
- [Lyapunov stability](https://en.wikipedia.org/wiki/Lyapunov_stability) on Wikipedia, for Lyapunov functions and the direct method.
- [Internal Dynamics](https://github.com/boisgera/control-engineering-with-python/blob/master/2-2-Internal-Dynamics.md), the book chapter on the stability of linear systems.

## References

[^asym]: Sébastien Boisgérault, [Asymptotic Behavior](https://github.com/boisgera/control-engineering-with-python/blob/master/1-4-Asymptotic-Behavior.md), *Control Engineering with Python*: the Lorenz system, the definitions of equilibrium, global and local attractivity, asymptotic stability and stability, the three attractivity examples, the pendulum exercise and its solution, and the Vinograd system. Retrieved 2026-12-12. CC BY 4.0.
[^stab]: Sébastien Boisgérault, [Asymptotic Stabilization](https://github.com/boisgera/control-engineering-with-python/blob/master/3-2-Stabilization.md), *Control Engineering with Python*: the question whether inputs $u$ in $\dot{x} = Ax + Bu$ stabilize a system that is not asymptotically stable at the origin. Retrieved 2026-12-12. CC BY 4.0.
[^lti]: Sébastien Boisgérault, [Internal Dynamics](https://github.com/boisgera/control-engineering-with-python/blob/master/2-2-Internal-Dynamics.md), *Control Engineering with Python*: the section "G.A.S. ⇔ L.A." on global asymptotic stability and local attractivity, and the section "Eigenvalue & Eigenvector" on the eigenvalue criterion. Retrieved 2026-12-12. CC BY 4.0.
[^lyap]: [Lyapunov stability](https://en.wikipedia.org/wiki/Lyapunov_stability), Wikipedia: Lyapunov's second, or direct, method uses a function $V(x)$ that is zero at the equilibrium and positive elsewhere, with $\dot{V} \le 0$ along solutions. Retrieved 2026-12-12. CC BY-SA 4.0.

The coordinates of the extra equilibria, the two runs from the diagonal, the energy values, the friction result $\dot{E} = -b\omega^2$ and the Vinograd peak distance are calculations made for this page.

Adapted from Sébastien Boisgérault, [Control Engineering with Python](https://github.com/boisgera/control-engineering-with-python), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
