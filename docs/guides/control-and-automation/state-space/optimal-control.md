---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 7. Optimal control

{.lead}
Optimal control selects a state feedback gain by minimizing a cost that adds up the state error and the input effort. Two weighting matrices, $Q$ for the state and $R$ for the input, set the trade, and one matrix equation yields the gain.

{download}`This page as a notebook <optimal-control.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses a simulated plant and requires no hardware.

## What pole assignment leaves open

[State feedback](state-feedback.md) places the closed-loop poles at chosen locations. The method leaves two things open. For a large system, it is not obvious which set of poles to target. And the poles do not set the trade-off between the speed of convergence and the intensity of the control, although large input values may be costly or impossible.[^ce-optimal] Optimal control replaces the choice of poles with a choice of cost: a number that grows with the state error and with the input, and a gain that makes that number as small as possible.

## The quadratic cost

For a plant $\dot{x} = A x + B u$ that starts at $x(0) = x_0$, the linear-quadratic regulator (LQR) looks for the input $u(t)$ that minimizes

$$
J = \int_0^{\infty} x^\top Q\, x + u^\top R\, u \; dt .
$$

The matrices $Q$ and $R$ are symmetric and positive definite, so $x^\top Q x$ is positive for every nonzero state and $u^\top R u$ is positive for every nonzero input.[^ce-optimal] The integral accumulates both terms over all time. A trajectory that stays far from the origin for a long time pays through the first term, and one that uses large inputs pays through the second.

The weights have a direct reading in the scalar case, $x \in \mathbb{R}$ and $u \in \mathbb{R}$, where the cost is $\int q\,x^2 + r\,u^2\,dt$. Only the relative values of $q$ and $r$ matter. A large $q$ penalizes a nonzero state strongly, which drives it to zero fast. A large $r$ penalizes a nonzero input strongly, which keeps the input small.[^ce-optimal] The vector case with diagonal $Q = \mathrm{diag}(q_1, \dots, q_n)$ and $R = \mathrm{diag}(r_1, \dots, r_m)$ extends this, because each state $x_i$ and each input $u_j$ gets its own weight, $q_i$ or $r_j$, and the cost of every component is set separately.[^ce-optimal]

## The optimal gain

If the plant is [controllable](controllability.md), an optimal input exists, and it is a linear state feedback $u = -K x$. The closed loop is asymptotically stable.[^ce-optimal] The gain is

$$
K = R^{-1} B^\top \Pi ,
$$

where $\Pi$ is the unique symmetric positive definite matrix that satisfies the algebraic Riccati equation

$$
\Pi B R^{-1} B^\top \Pi - \Pi A - A^\top \Pi - Q = 0 .
$$

SciPy's `solve_continuous_are` solves the same equation written with the opposite sign, $X A + A^\top X - X B R^{-1} B^\top X + Q = 0$, and returns $\Pi$.[^scipy-are] The gain then follows from one matrix product.

```{raw} html
<figure style="margin: 1.5rem auto; max-width: 560px; text-align: center;">
<svg viewBox="0 0 640 290" width="100%" role="img" aria-label="A block diagram of an LQR loop: the plant with state x, a feedback block u equals minus K x that returns the state to the plant input, and a dashed design box in which Q, R, A and B enter the Riccati equation to give the gain K.">
  <defs>
    <marker id="oc-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M1 1 L9 5 L1 9" fill="none" stroke="currentColor" stroke-width="1.8" />
    </marker>
  </defs>
  <g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
    <rect x="250" y="40" width="140" height="60" rx="8" />
    <rect x="250" y="130" width="140" height="60" rx="8" />
    <path d="M250 160 H150 V70 H250" marker-end="url(#oc-arrow)" />
    <path d="M390 70 H560" marker-end="url(#oc-arrow)" />
    <path d="M450 70 V160 H390" marker-end="url(#oc-arrow)" />
    <rect x="170" y="225" width="300" height="50" rx="8" stroke-dasharray="7 5" />
    <path d="M320 225 V190" marker-end="url(#oc-arrow)" />
  </g>
  <circle cx="450" cy="70" r="4.5" fill="currentColor" />
  <g fill="currentColor" font-family="sans-serif" font-size="16" text-anchor="middle">
    <text x="320" y="76">ẋ = Ax + Bu</text>
    <text x="320" y="166">u = −Kx</text>
    <text x="196" y="60" font-style="italic">u</text>
    <text x="505" y="60" font-style="italic">x</text>
    <text x="335" y="214" font-style="italic">K</text>
    <text x="320" y="246" font-size="14">Q, R, A, B → Riccati equation</text>
    <text x="320" y="265" font-size="14">gives Π and K = R⁻¹BᵀΠ</text>
  </g>
</svg>
<figcaption>The LQR loop is a state feedback loop. The gain $K$ comes from an offline computation on the plant matrices and the weights, not from a choice of poles.</figcaption>
</figure>
```

The scalar case solves in closed form. For $\dot{x} = a x + b u$ with weights $q$ and $r$, the Riccati equation gives $K = \bigl(a + \sqrt{a^2 + b^2 q/r}\,\bigr)/b$, and the closed-loop pole is $a - bK = -\sqrt{a^2 + b^2 q/r}$. The pole depends on the weights only through $q/r$, which is the rule that only their relative values matter, and it moves farther left as $q/r$ grows. This derivation is a calculation made for this page, and a cell below checks it numerically.

The same scaling holds for matrices. Multiplying $Q$ and $R$ by one factor $c$ multiplies every term of the Riccati equation by $c$, so $\Pi$ becomes $c\,\Pi$ and $K = R^{-1} B^\top \Pi$ does not change.

## A double integrator with three weightings

The plant is the double integrator $\ddot{x} = u$, written in standard form with the state $(x_1, x_2) = (x, \dot{x})$. It describes a mass on a frictionless rail, with $x_1$ the position, $x_2$ the velocity and $u$ the force per unit mass. The book computes the optimal gain for three weightings: $Q = I$ and $R = 1$, then $Q = 10\,I$ with $R = 1$, then $Q = I$ with $R = 10$.[^ce-optimal] The cells below use the same weightings, with the mass starting 1 m from its target at rest.

```{code-cell} ipython3
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.integrate import solve_ivp
from scipy.linalg import solve_continuous_are, solve_continuous_lyapunov
from scipy.signal import place_poles

from learning.style import set_plotly_style

set_plotly_style()
```

```{code-cell} ipython3
A = np.array([[0.0, 1.0], [0.0, 0.0]])  # double integrator: x1' = x2, x2' = u
B = np.array([[0.0], [1.0]])
x0 = np.array([1.0, 0.0])  # 1 m from the target, at rest
t = np.linspace(0, 20, 4001)


def lqr(Q, R):
    """Return the optimal gain K and the Riccati solution Pi."""
    Pi = solve_continuous_are(A, B, Q, R)
    return np.linalg.solve(R, B.T @ Pi), Pi


def simulate(K):
    """Simulate x' = (A - B K) x from x0. Return the states and the input u."""
    sol = solve_ivp(
        lambda _, x: (A - B @ K) @ x, (0, t[-1]), x0, t_eval=t, rtol=1e-9, atol=1e-12
    )
    return sol.y, -(K @ sol.y).ravel()


def gain_text(K):
    """Format a gain as text, such as [1.00, 1.73]."""
    return "[" + ", ".join(f"{k:.2f}" for k in K.ravel()) + "]"


def settling_time(x1, band=0.1):
    """Return the time after which |x1| stays within band, in seconds."""
    return t[np.flatnonzero(np.abs(x1) > band)[-1] + 1]


weights = {
    "Q = I, R = 1": (np.eye(2), np.array([[1.0]])),
    "Q = 10 I, R = 1": (10 * np.eye(2), np.array([[1.0]])),
    "Q = I, R = 10": (np.eye(2), np.array([[10.0]])),
}

fig_time = make_subplots(rows=1, cols=2, subplot_titles=("Position x₁", "Input u"))
fig_poles = go.Figure()
rows = {}
shown = t <= 12
for label, (Q, R) in weights.items():
    K, _ = lqr(Q, R)
    x, u = simulate(K)
    fig_time.add_scatter(x=t[shown], y=x[0][shown], name=label, row=1, col=1)
    fig_time.add_scatter(
        x=t[shown], y=u[shown], name=label, showlegend=False, row=1, col=2
    )
    poles = np.linalg.eigvals(A - B @ K)
    fig_poles.add_scatter(
        x=poles.real,
        y=poles.imag,
        name=label,
        mode="markers",
        marker=dict(symbol="x", size=12, line_width=3),
    )
    rows[label] = {
        "K": gain_text(K),
        "Peak |u|": round(np.abs(u).max(), 2),
        "Time to 10 % (s)": round(settling_time(x[0]), 2),
    }
fig_time.update_xaxes(title_text="Time (s)")
fig_time.update_layout(height=360)
fig_poles.add_vline(x=0, line_dash="dash")
fig_poles.update_layout(
    xaxis_title="Real part",
    yaxis_title="Imaginary part",
    title="Closed-loop poles",
    height=340,
)
fig_time.show()
fig_poles.show()
pd.DataFrame(rows).T
```

With $Q = I$ and $R = 1$, the gain is $K = [1, \sqrt{3}]$ and the closed-loop poles are $-0.87 \pm 0.5j$. Multiplying $Q$ by 10 gives $K = [3.16, 4.04]$ and moves the poles to $-1.06$ and $-2.98$, farther from the imaginary axis. The mass then reaches within 10 % of the target in 2.58 s instead of 3.26 s, and the peak input rises from 1.00 to 3.16. Multiplying $R$ by 10 does the reverse. The poles move to $-0.43 \pm 0.37j$, the peak input drops to 0.32 and the mass needs 5.04 s. The weights therefore set the trade the book describes, speed of convergence against intensity of the control. Because only the ratio of the weights matters, multiplying $Q$ by 10 has the same effect as dividing $R$ by 10, and the check in the next section confirms that the two gains are equal. All three loops are asymptotically stable, as the theorem states.[^ce-optimal]

The peak input equals the first entry of $K$ in each case. The mass starts at rest, so the input at $t = 0$ is $-K x_0 = -K_1$, and the input then decays. This observation is a calculation made for this page.

## The value of the optimum

The optimal cost has a closed form. Since $R$ is symmetric, $\Pi B R^{-1} B^\top \Pi = K^\top R K$, and the Riccati equation reads $\Pi A + A^\top \Pi = K^\top R K - Q$. Along the closed loop $\dot{x} = (A - BK)x$, the derivative of $x^\top \Pi x$ is

$$
\frac{d}{dt}\, x^\top \Pi x = x^\top \bigl(\Pi A + A^\top \Pi - \Pi B K - K^\top B^\top \Pi\bigr) x = -x^\top Q x - u^\top R u ,
$$

so the running cost $x^\top Q x + u^\top R u$ equals $-\tfrac{d}{dt}\, x^\top \Pi x$. The loop is asymptotically stable, so the state goes to zero, and integrating from 0 to infinity gives

$$
J = x_0^\top \Pi\, x_0 .
$$

The book poses this result as an exercise and gives the same derivation in its solution.[^ce-optimal] The matrix $\Pi$ therefore carries a second meaning: it prices every initial state, and the optimal cost of a start $x_0$ is a quadratic form in $x_0$.

The next cell checks the formula against a numerical integral of the running cost. It also checks the scaling rule and the scalar closed form from above. Its function `cost_parts` returns the value of $J$ for any stabilizing gain, split into a state part and an input part, by solving a Lyapunov equation. This function is not in the book. It computes $x_0^\top P\, x_0$, where $P$ solves $(A - BK)^\top P + P (A - BK) = -(Q + K^\top R K)$, which follows from the same argument as the book's derivation.

```{code-cell} ipython3
def cost_parts(K, Q, R):
    """Return the state part and the input part of J for u = -K x from x0."""
    A_cl = A - B @ K
    P_x = solve_continuous_lyapunov(A_cl.T, -Q)
    P_u = solve_continuous_lyapunov(A_cl.T, -(K.T @ R @ K))
    return x0 @ P_x @ x0, x0 @ P_u @ x0


Q, R = np.eye(2), np.array([[1.0]])
K, Pi = lqr(Q, R)

# x0' Pi x0 against the integral of the running cost along a simulation.
x, u = simulate(K)
running = np.einsum("it,ij,jt->t", x, Q, x) + R[0, 0] * u**2
print(f"Integral of the running cost: {np.trapezoid(running, t):.4f}")
print(f"x0' Pi x0:                    {x0 @ Pi @ x0:.4f}")

# Scaling Q and R by the same factor leaves K unchanged.
print("Same K for 10 Q, 10 R:", np.allclose(K, lqr(10 * Q, 10 * R)[0]))
print(
    "Same K for 10 Q, R and Q, R / 10:",
    np.allclose(lqr(10 * Q, R)[0], lqr(Q, R / 10)[0]),
)

# The scalar closed-loop pole against -sqrt(a² + b² q / r).
a, b, q, r = 0.5, 2.0, 3.0, 0.7
Pi_s = solve_continuous_are([[a]], [[b]], [[q]], [[r]])[0, 0]
pole = a - b * b * Pi_s / r
print(f"Scalar pole: {pole:.4f}, formula: {-np.hypot(a, b * np.sqrt(q / r)):.4f}")
```

Both values of $J$ come to 1.7321, which is $\sqrt{3}$. The two weight scalings give the same gain, and the scalar pole matches the formula at $-4.1705$.

## Optimal against pole placement

Any stabilizing gain has a cost under the same $Q$ and $R$, so an LQR gain can be compared with any gain from pole placement. The cost splits into the state part $\int x^\top x\,dt$ and the input part $\int u^2\,dt$. For each value of $R$ in a sweep, the LQR gain minimizes the state part plus $R$ times the input part, so no other stabilizing gain has a lower weighted sum of the two parts. The cell below plots the sweep and three pole-placement gains. The book's pole-assignment example places the poles of this plant at $-1$ and $-2$, which gives $K = [2, 3]$.[^ce-stab]

```{code-cell} ipython3
Q, R = np.eye(2), np.array([[1.0]])
r_values = np.logspace(-2, 2, 41)
sweep = np.array([cost_parts(lqr(Q, np.array([[r]]))[0], Q, R) for r in r_values])

pole_sets = ([-1, -2], [-3, -4], [-8, -9])
gains = {
    f"Poles at {p[0]}, {p[1]}": place_poles(A, B, p).gain_matrix for p in pole_sets
}

fig = go.Figure()
fig.add_scatter(
    x=sweep[:, 0], y=sweep[:, 1], mode="lines", name="LQR, R from 0.01 to 100"
)
jx_lqr, ju_lqr = cost_parts(lqr(Q, R)[0], Q, R)
fig.add_scatter(
    x=[jx_lqr],
    y=[ju_lqr],
    mode="markers",
    marker=dict(size=10),
    name="LQR, R = 1",
)
for label, K_poles in gains.items():
    jx, ju = cost_parts(K_poles, Q, R)
    fig.add_scatter(
        x=[jx], y=[ju], mode="markers", marker=dict(symbol="x", size=11), name=label
    )
fig.update_layout(
    xaxis_title="State part, ∫ xᵀx dt",
    yaxis_title="Input part, ∫ u² dt",
    yaxis_type="log",
    height=380,
)
fig
```

```{code-cell} ipython3
def summary(K):
    """Return a table row for the gain K, with the cost measured with Q = I, R = 1."""
    x, u = simulate(K)
    return {
        "K": gain_text(K),
        "J": round(sum(cost_parts(K, Q, R)), 2),
        "Peak |u|": round(np.abs(u).max(), 2),
        "Time to 10 % (s)": round(settling_time(x[0]), 2),
    }


table = {"LQR, Q = I, R = 1": summary(lqr(Q, R)[0])}
table.update({label: summary(K_poles) for label, K_poles in gains.items()})
pd.DataFrame(table).T
```

Along the curve, raising $R$ from 0.01 to 100 raises the state part from 1.05 to 3.49 and lowers the input part from 4.56 to 0.01, so the curve lists the best trade between the two costs for each weighting. The poles at $-3$ and $-4$ give a state part of 1.22, close to the 1.15 of the LQR gain for $R = 0.1$, but an input part of 10.29 against 1.24. The poles at $-1$ and $-2$ cost 1.92 against the optimum of 1.73, with a peak input of 2.00. Faster poles settle sooner and cost far more: $-3$ and $-4$ reach 10 % in 1.14 s with a peak input of 12 and a cost of 11.51, and the poles at $-8$ and $-9$ need a peak input of 72 and cost 154.74. The cost $J$ counts effort with one fixed weight, so it cannot say which row suits a given actuator. The choice of $R$ expresses that limit.

Placing the poles at those of the LQR loop, $-0.87 \pm 0.5j$, returns $K = [1, \sqrt{3}]$ again for this plant, a calculation made for this page. LQR is therefore another way to choose the poles, steered by weights on the state and the input instead of by locations in the complex plane.

## Estimation with a quadratic cost

State feedback needs the state, and a sensor often measures only part of it. The book's Kalman-filter section poses state estimation as a cost minimization of the same quadratic form, with the weights acting on the disturbances of the dynamics and of the output instead of on the state and the input.[^ce-obs] [8. Observers](observers.md) covers that half of a controller, and the [Kalman filters](../../signal-processing-and-analysis/kalman/index.md) series develops the noisy case.

## In Nominal

The running cost $x^\top Q x + u^\top R u$ is a function of the state and input at each sample. Recorded state and input channels therefore give the cost of a test run, and a {gloss}`derived channel` can compute it per sample; [Derived channels](../../derived-channels.md) describes how such a channel is defined and applied to stored runs. A comparison between two controllers on the same plant is then a comparison between two cost channels.

## Further reading

- Boisgérault, [Optimal Control](https://github.com/boisgera/control-engineering-with-python/blob/master/3-3-Optimal-Control.md), the chapter this page condenses, with the exercise on the optimal value.
- [6. State feedback](state-feedback.md), [5. Controllability](controllability.md) and [8. Observers](observers.md) in this series.
- [Feedback control basics](../../introduction-to-control.md) and [PID control](../../pid-control.md), for single-loop control of one measured variable.
- SciPy's [solve_continuous_are](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.solve_continuous_are.html), [solve_continuous_lyapunov](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.solve_continuous_lyapunov.html) and [place_poles](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.place_poles.html).

## References

[^ce-optimal]: Sébastien Boisgérault, [Optimal Control](https://github.com/boisgera/control-engineering-with-python/blob/master/3-3-Optimal-Control.md), *Control Engineering with Python*: the limits of pole assignment, the cost $J$, the requirements on $Q$ and $R$, the heuristics for the scalar and diagonal cases, the optimal feedback and the Riccati equation, the double integrator example with its three weightings, and the optimal value $J = x_0^\top \Pi x_0$ (exercise and solution). Retrieved 2026-12-12. CC BY 4.0.
[^ce-stab]: Sébastien Boisgérault, [Asymptotic Stabilization](https://github.com/boisgera/control-engineering-with-python/blob/master/3-2-Stabilization.md), *Control Engineering with Python*: the pole assignment theorem and its example on the double integrator with poles at $-1$ and $-2$. Retrieved 2026-12-12. CC BY 4.0.
[^ce-obs]: Sébastien Boisgérault, [Observers](https://github.com/boisgera/control-engineering-with-python/blob/master/4-1-Observers.md), *Control Engineering with Python*, "Kalman Filter": the estimate that minimizes $\int v^\top Q v + w^\top R w\,dt$ over the disturbances $v$ and $w$. Retrieved 2026-12-12. CC BY 4.0.
[^scipy-are]: SciPy, [scipy.linalg.solve_continuous_are](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.solve_continuous_are.html): the equation it solves and its sign convention. Retrieved 2026-12-12. BSD 3-Clause.

The scalar closed form, the scaling argument for matrices, the Lyapunov-equation cost, the observation on the peak input, the cost sweep and the pole-placement comparison on the LQR poles are calculations made for this page.

Adapted from Sébastien Boisgérault, [Control Engineering with Python](https://github.com/boisgera/control-engineering-with-python), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
