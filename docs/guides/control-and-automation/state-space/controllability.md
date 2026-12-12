---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 5. Controllability

{.lead}
A system is controllable when some input moves it from any state to any other state in finite time. For a linear system, a rank test on the matrices $A$ and $B$ decides it.

{download}`This page as a notebook <controllability.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses simulated systems and requires no hardware.

## Definition

The system $\dot{x} = f(x, u)$ is controllable if, for every initial time $t_0$, every initial state $x_0 \in \mathbb{R}^n$ and every target state $x_f \in \mathbb{R}^n$, there exist a final time $t_f > t_0$ and an input $u: [t_0, t_f] \to \mathbb{R}^m$ such that the solution starting at $x(t_0) = x_0$ satisfies $x(t_f) = x_f$.[^ctrl] The definition asks only that such an input exists. It does not say how to compute the input, and it allows any finite duration. A system that is not controllable has pairs of states that no input connects.

```{raw} html
<figure style="margin: 1.5rem auto; max-width: 520px; text-align: center;">
<svg viewBox="0 0 520 300" width="100%" role="img" aria-label="A plane with axes x1 and x2. A curve leaves a point x0 and arrives at a point xf, labelled as the solution for a chosen input u.">
  <defs>
    <marker id="ctl-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M1 1 L9 5 L1 9" fill="none" stroke="currentColor" stroke-width="1.8" />
    </marker>
  </defs>
  <g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" opacity="0.6">
    <path d="M50 260 H490" marker-end="url(#ctl-arrow)" />
    <path d="M50 260 V25" marker-end="url(#ctl-arrow)" />
  </g>
  <path d="M130 215 C 190 80, 290 250, 398 107" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" marker-end="url(#ctl-arrow)" />
  <circle cx="130" cy="215" r="7" fill="currentColor" />
  <circle cx="410" cy="95" r="7" fill="currentColor" />
  <g fill="currentColor" font-family="sans-serif" font-size="17">
    <text x="470" y="285" font-style="italic">x₁</text>
    <text x="22" y="40" font-style="italic">x₂</text>
    <text x="98" y="244">x₀ at t₀</text>
    <text x="352" y="76">x<tspan dy="4" font-size="12">f</tspan><tspan dy="-4">&#160;at t</tspan><tspan dy="4" font-size="12">f</tspan></text>
    <text x="70" y="64" font-style="italic">x(t) for a chosen input u</text>
  </g>
</svg>
<figcaption>Controllability: for any start and any target, some input u(t) steers the state along a curve from one to the other.</figcaption>
</figure>
```

## Admissible trajectories

Planning a motion often starts from the state trajectory instead of the input. A reference trajectory $x_r(t)$ on $[t_0, t_f]$ is admissible if some input $u_r(t)$ makes the solution of $\dot{x} = f(x, u_r)$ with $x(t_0) = x_r(t_0)$ equal to $x_r$.[^ctrl] Trajectory planning has two steps. The first picks a reference $x_r$ that meets the boundary conditions. The second checks that $x_r$ is admissible and computes the input $u_r$ that realizes it.[^ctrl] The planner picks $x_r$, and the system dynamics decide whether it can follow.

The book's example is a car of mass $m = 1500$ kg on a straight road. Its position $d$ obeys $m\ddot{d} = u$, where $u$ is the motor force. The car starts at rest at the origin and must cross $d_f = 100$ m at $t_f = 10$ s with a speed of $v_f = 100$ km/h. Any smooth position $d_r$ that starts at rest is admissible. Applying $u = m\ddot{d}_r$ gives $m\,(d - d_r)'' = 0$ with zero initial error in position and velocity, so $d = d_r$ at all times. The conditions at the start remove the constant and linear terms of a cubic, and the two conditions at the end fix the remaining coefficients:[^ctrl]

$$
d_r(t) = \alpha t^3 + \beta t^2, \qquad
\alpha = \frac{v_f}{t_f^2} - \frac{2 d_f}{t_f^3}, \qquad
\beta = \frac{3 d_f}{t_f^2} - \frac{v_f}{t_f}.
$$

The force that follows the cubic is affine in time.[^ctrl] The cell computes it for the numbers above and simulates the car under that force.

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.integrate import solve_ivp
from scipy.linalg import expm

from learning.style import set_plotly_style

set_plotly_style()
```

```{code-cell} ipython3
m, d_f, t_f = 1500.0, 100.0, 10.0  # kg, m, s
v_f = 100.0 * 1000 / 3600  # 100 km/h in m/s
alpha = v_f / t_f**2 - 2 * d_f / t_f**3
beta = 3 * d_f / t_f**2 - v_f / t_f


def force(t):
    """The force m * d_r'' that makes the car follow the cubic."""
    return m * (6 * alpha * t + 2 * beta)


car = solve_ivp(
    lambda t, x: [x[1], force(t) / m],
    (0, t_f),
    [0.0, 0.0],
    dense_output=True,
    rtol=1e-8,
)
t = np.linspace(0, t_f, 200)
d, v = car.sol(t)
print(f"At t = {t_f:.0f} s: {d[-1]:.1f} m at {3.6 * v[-1]:.1f} km/h")
print(f"Force: {force(0):.0f} N at the start, {force(t_f):.0f} N at the end")

fig = make_subplots(rows=1, cols=3, subplot_titles=("Position", "Speed", "Force"))
for col, (y, label) in enumerate(
    [(d, "m"), (3.6 * v, "km/h"), (force(t), "N")], start=1
):
    fig.add_scatter(x=t, y=y, showlegend=False, row=1, col=col)
    fig.update_xaxes(title_text="time (s)", row=1, col=col)
    fig.update_yaxes(title_text=label, row=1, col=col)
fig.update_layout(height=340)
fig
```

The car reaches 100.0 m at 100.0 km/h, and the force grows linearly from 667 N to 7,667 N. These numbers are calculations made for this page.

Not every trajectory is admissible. For the system $\dot{x}_1 = x_2$, $\dot{x}_2 = u$, the first equation ties $x_2$ to the derivative of $x_1$. The constant trajectory $x_r(t) = (0, 1)$ violates it, and no input produces that trajectory.[^ctrl] The first equation fixes the velocity as the derivative of the position, so a planner can choose the position and the velocity follows.

## Swinging up a pendulum

The pendulum of [1. State-space models](state-space-models.md) with a torque $u$ at the pivot obeys $m\ell^2\ddot{\theta} + b\dot{\theta} + mg\ell\sin\theta = u$. The book takes $m = 1$ kg, $\ell = 1$ m, $b = 0.1$ N·m·s/rad and $g = 9.81$ m/s², and asks for a motion from the bottom at rest, $\theta(0) = 0$, to the upright position at rest, $\theta(t_f) = \pi$, with $t_f = 10$ s.[^ctrl]

The four boundary conditions on angle and angular velocity fix the four coefficients of a cubic. The start conditions again remove the constant and linear terms, which leaves $\theta_r(t) = -2\pi (t/t_f)^3 + 3\pi (t/t_f)^2$.[^ctrl] It is admissible, because the torque can be solved for from the equation of motion:

$$
u_r(t) = m\ell^2\ddot{\theta}_r(t) + b\dot{\theta}_r(t) + mg\ell\sin\theta_r(t).
$$

The peak torque of the plan is about 9.9 N·m, a number computed for this page. Simulating the pendulum under $u_r$ then tests the plan. The cell runs it with the default tolerances of `solve_ivp` and with tight ones.

```{code-cell} ipython3
m_p, length, b, g, t_p = 1.0, 1.0, 0.1, 9.81, 10.0


def theta_r(t):
    s = t / t_p
    return -2 * np.pi * s**3 + 3 * np.pi * s**2


def dtheta_r(t):
    s = t / t_p
    return -6 * np.pi / t_p * s**2 + 6 * np.pi / t_p * s


def torque(t):
    s = t / t_p
    d2theta_r = -12 * np.pi / t_p**2 * s + 6 * np.pi / t_p**2
    return (
        m_p * length**2 * d2theta_r
        + b * dtheta_r(t)
        + m_p * g * length * np.sin(theta_r(t))
    )


def pendulum(t, x):
    theta, omega = x
    return [
        omega,
        (-b * omega - m_p * g * length * np.sin(theta) + torque(t))
        / (m_p * length**2),
    ]


t = np.linspace(0, t_p, 400)
fig = go.Figure()
fig.add_scatter(x=t, y=theta_r(t), name="reference", line_dash="dash")
for label, tolerances in {
    "default tolerances": {},
    "rtol = 1e-10, atol = 1e-12": {"rtol": 1e-10, "atol": 1e-12},
}.items():
    run = solve_ivp(pendulum, (0, t_p), [0.0, 0.0], dense_output=True, **tolerances)
    fig.add_scatter(x=t, y=run.sol(t)[0], name=label)
    print(f"{label}: theta(t_f) = {run.y[0, -1]:.5f} rad, target {np.pi:.5f} rad")
fig.update_layout(xaxis_title="time (s)", yaxis_title="angle θ (rad)", height=340)
fig
```

If the torque were set to zero from $t_f$ on, the upright state would persist in theory, because the vector field vanishes at $\theta = \pi$ and $\dot{\theta} = 0$ when $u = 0$. With the default tolerances the pendulum ends near $-1.17$ rad, far from $\pi$. With the tight ones it ends at 3.14159 rad. The book attributes the gap to the unstable upright equilibrium, where small numerical errors grow into large deviations, and it reduces the solver tolerances to mitigate it.[^ctrl] The same growth applies to any error in the state, whatever its origin. [6. State feedback](state-feedback.md) acts on the state instead of following a fixed plan, and [2. Stability](stability.md) explains why the upright equilibrium is unstable.

## The Kalman rank criterion

For a linear system $\dot{x} = Ax + Bu$ with $x \in \mathbb{R}^n$, controllability reduces to a statement about matrices. The system is controllable if and only if every state is reachable from the origin at $t_0 = 0$, and the Kalman criterion tests that with the rank of the controllability matrix:[^ctrl]

$$
\operatorname{rank}\,\bigl[\,B,\; AB,\; \dots,\; A^{n-1}B\,\bigr] = n.
$$

The test is algebraic. It needs only the matrices $A$ and $B$, and one rank computation answers the question for every pair of states at once, with no simulation.

The integrator chain $\dot{x}_n = u$, $\dot{x}_{n-1} = x_n$, $\dots$, $\dot{x}_1 = x_2$ is the simplest case. Its columns $B, AB, \dots, A^{n-1}B$ are the unit vectors in the order $e_n, e_{n-1}, \dots, e_1$, so the matrix is the identity with its columns reordered and has full rank. The car is the case $n = 2$.[^ctrl]

A second case is a fully actuated system, where $\operatorname{rank} B = n$. The controllability matrix contains $B$, so it has full rank, and the system is controllable. Any smooth trajectory is then admissible. The book's argument picks a matrix $S$ with $BS = I$ and sets $u = Sv$, which turns the dynamics into $\dot{x} = Ax + v$. The auxiliary input $v = -Ax_r + \dot{x}_r$ then gives the error $e = x - x_r$ the dynamics $\dot{e} = Ae$ with $e(t_0) = 0$, so $x = x_r$ at all times.[^ctrl]

Controllability also conditions the design methods in the following pages. The pole assignment theorem of [6. State feedback](state-feedback.md) assumes it, and the book's counterexample, a system with a rank-1 controllability matrix, shows pole assignment failing without it.[^pole] Observability, the matching property for measuring states, is controllability of the transposed system $\dot{x} = A^\top x + C^\top u$, which [8. Observers](observers.md) develops.[^dual]

```{code-cell} ipython3
def controllability_matrix(A, B):
    """Return [B, AB, ..., A^(n-1) B], reusing each block for the next."""
    columns = [B]
    for _ in range(A.shape[0] - 1):
        columns.append(A @ columns[-1])
    return np.hstack(columns)


n = 3
A_chain = np.diag(np.ones(n - 1), k=1)  # x1' = x2, x2' = x3, x3' = u
B_chain = np.zeros((n, 1))
B_chain[-1, 0] = 1.0
C_chain = controllability_matrix(A_chain, B_chain)
print(C_chain)
print("rank:", np.linalg.matrix_rank(C_chain), "of", n)
```

The printed matrix is the identity with its columns in reverse order, and the rank is 3. The function builds each block as $A^k B = A\,(A^{k-1}B)$ instead of computing matrix powers, the saving that the book's code leaves as a remark.[^ctrl]

## Heat conduction in four cells

The book's second example is four thermally coupled cells, with a heater that adds the input $u$ to cell 1. Each pair of neighboring cells exchanges heat at a unit rate, so for a row of cells

$$
\dot{T}_1 = u + (T_2 - T_1), \quad
\dot{T}_2 = (T_1 - T_2) + (T_3 - T_2), \quad
\dot{T}_3 = (T_2 - T_3) + (T_4 - T_3), \quad
\dot{T}_4 = T_3 - T_4.
$$

With the heater in cell 1, the controllability matrix is upper triangular with ones on the diagonal. Its rank is 4, so the row is controllable.[^ctrl]

```{raw} html
<figure style="margin: 1.5rem auto; max-width: 640px; text-align: center;">
<svg viewBox="0 0 640 270" width="100%" role="img" aria-label="Two layouts of four heat cells. On the left, a row of cells T1 to T4 with a heater arrow u into T1. On the right, cells arranged in a diamond with T1 at the top, T2 and T3 at the sides and T4 at the bottom, joined in a ring, with a dashed vertical mirror line through T1 and T4 and a heater arrow u into T1.">
  <defs>
    <marker id="heat-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M1 1 L9 5 L1 9" fill="none" stroke="currentColor" stroke-width="1.8" />
    </marker>
  </defs>
  <g fill="currentColor" font-family="sans-serif" font-size="18" text-anchor="middle">
    <text x="150" y="28" font-weight="600">Row</text>
    <text x="470" y="28" font-weight="600">Square</text>
  </g>
  <g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
    <path d="M44 76 V108" marker-end="url(#heat-arrow)" />
    <rect x="20" y="115" width="48" height="48" rx="6" />
    <rect x="90" y="115" width="48" height="48" rx="6" />
    <rect x="160" y="115" width="48" height="48" rx="6" />
    <rect x="230" y="115" width="48" height="48" rx="6" />
    <path d="M68 139 H90 M138 139 H160 M208 139 H230" />
    <path d="M410 60 H440" marker-end="url(#heat-arrow)" />
    <path d="M470 84 V176" stroke-dasharray="6 6" opacity="0.55" />
    <rect x="446" y="36" width="48" height="48" rx="6" />
    <rect x="386" y="126" width="48" height="48" rx="6" />
    <rect x="506" y="126" width="48" height="48" rx="6" />
    <rect x="446" y="216" width="48" height="48" rx="6" />
    <path d="M452 82 L424 126 M488 82 L516 126 M424 174 L452 218 M516 174 L488 218" />
  </g>
  <g fill="currentColor" font-family="sans-serif" font-size="18" text-anchor="middle">
    <text x="44" y="146">T₁</text>
    <text x="114" y="146">T₂</text>
    <text x="184" y="146">T₃</text>
    <text x="254" y="146">T₄</text>
    <text x="30" y="70" font-style="italic">u</text>
    <text x="470" y="66">T₁</text>
    <text x="410" y="156">T₂</text>
    <text x="530" y="156">T₃</text>
    <text x="470" y="246">T₄</text>
    <text x="414" y="48" font-style="italic">u</text>
  </g>
</svg>
<figcaption>Four heat cells in a row, and in a square. In the square, cells 2 and 3 are mirror images across the dashed line, so they play identical roles.</figcaption>
</figure>
```

When the four cells form a square, with cell 1 adjacent to cells 2 and 3 and cell 4 adjacent to the same two, the controllability matrix has equal second and third rows. Its rank is 3, so the system is not controllable. The cause is symmetry. Cells 2 and 3 have the same neighbors and the same coupling, and the heater acts only on cell 1. If their initial temperatures are equal, they stay equal at every later time, whatever the input is, and a state with different temperatures in cells 2 and 3 is out of reach.[^ctrl]

The reachable set shows it. The cell below applies 400 random piecewise-constant heater inputs for three time units, starting at rest, and plots the final temperatures of cells 2 and 3. Random inputs sample the reachable set and illustrate the rank result. They do not prove it.

```{code-cell} ipython3
A_row = np.array([[-1, 1, 0, 0], [1, -2, 1, 0], [0, 1, -2, 1], [0, 0, 1, -1]], float)
A_square = np.array(
    [[-2, 1, 1, 0], [1, -2, 0, 1], [1, 0, -2, 1], [0, 1, 1, -2]], float
)
B_one = np.array([[1.0], [0.0], [0.0], [0.0]])  # one heater in cell 1

for name, A in (("row", A_row), ("square", A_square)):
    rank = np.linalg.matrix_rank(controllability_matrix(A, B_one))
    print(f"{name}: rank {rank} of 4")


def final_states(A, B, horizon=3.0, steps=20, runs=400, seed=0):
    """Final states from rest under random piecewise-constant inputs in [-1, 1]."""
    n_states, n_inputs = B.shape
    dt = horizon / steps
    block = np.zeros((n_states + n_inputs, n_states + n_inputs))
    block[:n_states, :n_states] = A
    block[:n_states, n_states:] = B
    E = expm(block * dt)  # one matrix exponential gives both discrete matrices
    A_d, B_d = E[:n_states, :n_states], E[:n_states, n_states:]
    rng = np.random.default_rng(seed)
    x = np.zeros((runs, n_states))
    for _ in range(steps):
        x = x @ A_d.T + rng.uniform(-1, 1, size=(runs, n_inputs)) @ B_d.T
    return x


fig = make_subplots(
    rows=1, cols=2, subplot_titles=("Row", "Square"), shared_yaxes=True
)
for col, A in enumerate((A_row, A_square), start=1):
    x = final_states(A, B_one)
    fig.add_scatter(
        x=x[:, 1],
        y=x[:, 2],
        mode="markers",
        marker_size=4,
        showlegend=False,
        row=1,
        col=col,
    )
    fig.update_xaxes(title_text="cell 2 temperature", row=1, col=col)
fig.update_yaxes(title_text="cell 3 temperature", row=1, col=1)
fig.update_layout(height=380)
fig
```

For the row, the points fill a region of the plane. For the square, they fall on the diagonal $T_2 = T_3$, and the largest difference between the two temperatures is about $10^{-16}$, the rounding error of the computation. This simulation is a calculation made for this page.

Breaking the symmetry restores controllability. A second independent heat source in cell 2 gives an input matrix with two columns, and the controllability matrix, now $4 \times 8$, has rank 4.[^ctrl]

```{code-cell} ipython3
B_two = np.array(
    [[1.0, 0.0], [0.0, 1.0], [0.0, 0.0], [0.0, 0.0]]
)  # heaters in cells 1 and 2
rank = np.linalg.matrix_rank(controllability_matrix(A_square, B_two))
print(f"square with two heaters: rank {rank} of 4")
for name, B in (("one heater", B_one), ("two heaters", B_two)):
    x = final_states(A_square, B)
    print(f"{name}: largest |T2 - T3| = {np.abs(x[:, 1] - x[:, 2]).max():.3g}")
```

With two heaters, the final temperatures of cells 2 and 3 differ by up to about 0.34, so states off the diagonal are reachable.

## Numerical rank

The rank test is exact for the matrices on paper and approximate on a computer. The book warns that rank computations are subject to catastrophic numerical errors, and it suggests a sensitivity analysis or a symbolic computation to alleviate the problem.[^ctrl]

## In Nominal

A reference trajectory and the input that realizes it are time series, like the position, speed and force of the car above. The channels recorded from a run of the real system can be compared with them. [Time series data](../../time-series-data.md) describes how recorded signals are organized, and [Derived channels](../../derived-channels.md) describes computing new channels, such as a tracking error, from existing ones.

## Further reading

- The book's chapters [Controllability](https://github.com/boisgera/control-engineering-with-python/blob/master/3-1-Controllability.md), with the pendulum and fully actuated exercises and their solutions, and [Stabilization](https://github.com/boisgera/control-engineering-with-python/blob/master/3-2-Stabilization.md), which uses the criterion.
- [Controllability](https://en.wikipedia.org/wiki/Controllability) on Wikipedia, for the controllability Gramian, which this page leaves out.
- [6. State feedback](state-feedback.md), which uses controllability to place the closed-loop poles, and [Feedback control basics](../../introduction-to-control.md) for the classical loop.

## References

[^ctrl]: Sébastien Boisgérault, [Controllability](https://github.com/boisgera/control-engineering-with-python/blob/master/3-1-Controllability.md), *Control Engineering with Python*: the definition, admissible trajectories, the car and pendulum examples, the Kalman criterion, the fully actuated, integrator chain and heat equation exercises with their solutions, and the numerical warnings. Retrieved 2026-12-12. CC BY 4.0.
[^pole]: Sébastien Boisgérault, [Stabilization](https://github.com/boisgera/control-engineering-with-python/blob/master/3-2-Stabilization.md), *Control Engineering with Python*: the assumptions of the pole assignment theorem and the example with a rank-1 controllability matrix. Retrieved 2026-12-12. CC BY 4.0.
[^dual]: Sébastien Boisgérault, [Observers](https://github.com/boisgera/control-engineering-with-python/blob/master/4-1-Observers.md), *Control Engineering with Python*, "Duality". Retrieved 2026-12-12. CC BY 4.0.

The car's force values, the printed numbers of the pendulum run and the random-input reachable-set simulation are calculations made for this page.

Adapted from Sébastien Boisgérault, [Control Engineering with Python](https://github.com/boisgera/control-engineering-with-python), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
