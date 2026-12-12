---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 3. Linear systems

{.lead}
A linear time-invariant system is a state-space model with constant matrices. Its response from an initial state is a matrix exponential, and the eigenvalues of the state matrix decide whether each mode decays, grows or oscillates.

{download}`This page as a notebook <linear-systems.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses simulated data and requires no hardware.

## The standard form

A system $\dot{x} = f(x, u)$, $y = g(x, u)$ from [1. State-space models](state-space-models.md) is linear and time-invariant (LTI) when $f$ and $g$ are linear in the state $x \in \mathbb{R}^n$ and the input $u \in \mathbb{R}^m$ and have constant coefficients. The output is $y \in \mathbb{R}^p$. Four constant matrices describe the system:[^lti]

$$
\dot{x} = A x + B u, \qquad y = C x + D u,
$$

with $A \in \mathbb{R}^{n \times n}$, $B \in \mathbb{R}^{n \times m}$, $C \in \mathbb{R}^{p \times n}$ and $D \in \mathbb{R}^{p \times m}$. The state may be unknown, and the output is the part that is measured.[^lti]

With no input, the vector field is $f(x) = A x$, whose derivative with respect to $x$ is the constant matrix $A$. The derivative is continuous, so the existence and uniqueness results of [1. State-space models](state-space-models.md) apply. The origin is always an equilibrium because $A\,0 = 0$, and it is the only one when $A$ is invertible.[^lti]

The book's example is a row of four cells that exchange heat. A cell warms by $T_n - T$ degrees per second when a neighbor at temperature $T_n$ is warmer than the cell at $T$. A heater raises the first cell by $u$ degrees per second, and a sensor reads the fourth cell.[^lti]

```{raw} html
<figure style="margin: 1.5rem auto; max-width: 680px; text-align: center;">
<svg viewBox="0 0 680 190" width="100%" role="img" aria-label="Four heat cells in a row labelled T1 to T4. Neighbouring cells exchange heat. A heater with rate u acts on the first cell, and a sensor reads the fourth.">
  <defs>
    <marker id="ls-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M1 1 L9 5 L1 9" fill="none" stroke="currentColor" stroke-width="1.8" />
    </marker>
  </defs>
  <g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
    <rect x="30" y="70" width="100" height="76" rx="8" />
    <rect x="180" y="70" width="100" height="76" rx="8" />
    <rect x="330" y="70" width="100" height="76" rx="8" />
    <rect x="480" y="70" width="100" height="76" rx="8" />
    <path d="M136 108 H174" marker-start="url(#ls-arrow)" marker-end="url(#ls-arrow)" />
    <path d="M286 108 H324" marker-start="url(#ls-arrow)" marker-end="url(#ls-arrow)" />
    <path d="M436 108 H474" marker-start="url(#ls-arrow)" marker-end="url(#ls-arrow)" />
    <path d="M80 14 V64" marker-end="url(#ls-arrow)" />
    <path d="M586 108 H650" marker-end="url(#ls-arrow)" />
  </g>
  <g fill="currentColor" font-family="sans-serif" font-size="20" text-anchor="middle">
    <text x="80" y="116" font-style="italic">T₁</text>
    <text x="230" y="116" font-style="italic">T₂</text>
    <text x="380" y="116" font-style="italic">T₃</text>
    <text x="530" y="116" font-style="italic">T₄</text>
  </g>
  <g fill="currentColor" font-family="sans-serif" font-size="16">
    <text x="92" y="44"><tspan font-style="italic">u</tspan> (heater)</text>
    <text x="598" y="92"><tspan font-style="italic">y</tspan> = <tspan font-style="italic">T</tspan>₄</text>
    <text x="598" y="134">sensor</text>
    <text x="305" y="172" text-anchor="middle">heat exchange between neighbours</text>
  </g>
</svg>
<figcaption>Four cells in a row, a heater on the first and a sensor on the last. Recreated from the book's figure.</figcaption>
</figure>
```

With the state $x = (T_1, T_2, T_3, T_4)$ and the output $y = T_4$, the model is linear:[^lti]

$$
A = \begin{bmatrix} -1 & 1 & 0 & 0 \\ 1 & -2 & 1 & 0 \\ 0 & 1 & -2 & 1 \\ 0 & 0 & 1 & -1 \end{bmatrix},
\quad B = \begin{bmatrix} 1 \\ 0 \\ 0 \\ 0 \end{bmatrix},
\quad C = \begin{bmatrix} 0 & 0 & 0 & 1 \end{bmatrix},
\quad D = 0.
$$

## Superposition

The system is called linear because trajectories combine. If one input and initial state give one trajectory, and a second input and initial state give another, then any weighted sum of the two inputs and of the two initial states gives the same weighted sum of the trajectories.[^lti]

The solution therefore splits into two parts. The internal dynamics are the response to the initial state $x_0$ with no input, $\dot{x}_1 = A x_1$ and $x_1(0) = x_0$. The external dynamics are the response to the input from rest, $\dot{x}_2 = A x_2 + B u$ and $x_2(0) = 0$. The solution is the sum $x = x_1 + x_2$.[^lti] Time invariance adds that delaying the input by $t_0$ delays the response by $t_0$.[^lti]

The rest of this page treats the internal dynamics. The external dynamics, the map from input to output, are the subject of [4. Input-output behavior](input-output-behavior.md).

## Scalar solutions and the time constant

For one state, $\dot{x} = a x$ with $x(0) = x_0$ has the solution $x(t) = e^{at} x_0$, because $\tfrac{d}{dt} e^{at} x_0 = a e^{at} x_0$.[^internal] The origin is globally asymptotically stable when $a < 0$. The {gloss}`time constant` $\tau = 1/|a|$ then sets the speed of convergence. After $\tau$ the distance to the origin is about one third of $|x_0|$, and after $3\tau$ it is about five hundredths.[^internal] The exact factors are $e^{-1} \approx 0.37$ and $e^{-3} \approx 0.05$, which are calculations for this page.

For a complex $a = \sigma + i\omega$ and $x_0 = |x_0| e^{i \angle x_0}$, the solution has the same form, with magnitude and phase

$$
|x(t)| = |x_0|\, e^{\sigma t}, \qquad \angle x(t) = \angle x_0 + \omega t.
$$

The real part $\sigma$ sets growth or decay, with $\tau = 1/|\sigma|$ when $\sigma < 0$. The imaginary part $\omega$ is the rotational frequency of the oscillation.[^internal] An oscillation at $\omega$ rad/s repeats every $2\pi/\omega$ seconds.

For several uncoupled states, with $\dot{x}_i = a_i x_i$, the rightmost $a_i$ governs the long-term behavior. The origin is globally asymptotically stable if and only if every $a_i$ lies in the open left half of the complex plane.[^internal]

## The matrix exponential

For $n$ states, the same solution holds with a matrix in the exponent. The exponential of a square matrix $M$ is the series

$$
e^{M} = \sum_{k=0}^{\infty} \frac{M^k}{k!},
$$

and differentiating $e^{At}$ term by term gives $\tfrac{d}{dt} e^{At} = A e^{At}$. The solution of $\dot{x} = A x$ with $x(0) = x_0$ is therefore[^internal]

$$
x(t) = e^{At} x_0.
$$

The matrix exponential is not the matrix of elementwise exponentials $e^{M_{ij}}$. In Python, `numpy.exp` is the elementwise function and `scipy.linalg.expm` computes the matrix exponential.[^internal][^scipy] For $M = \begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix}$, the identity $M^2 = I$ gives $e^M = \cosh(1)\, I + \sinh(1)\, M$.[^internal] The cell compares the two functions with that result.

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.integrate import solve_ivp
from scipy.linalg import expm

from learning.style import set_plotly_style

set_plotly_style()

M = np.array([[0.0, 1.0], [1.0, 0.0]])
print("numpy.exp, elementwise:\n", np.exp(M))
print("scipy.linalg.expm, matrix exponential:\n", expm(M))
print("cosh(1) and sinh(1):", round(np.cosh(1), 5), round(np.sinh(1), 5))
```

The off-diagonal entries of `expm(M)` equal $\sinh(1) \approx 1.175$ and the diagonal entries equal $\cosh(1) \approx 1.543$, while `numpy.exp` returns $e^0 = 1$ and $e^1 \approx 2.718$ entry by entry.

## Eigenvalues, modes and poles

A vector $v \neq 0$ with $A v = s v$ is an eigenvector of $A$, and $s$ is the corresponding eigenvalue. The eigenvalues are the roots of $\det(sI - A) = 0$. The book calls an eigenvector of $A$ a mode of the system $\dot{x} = A x$ and an eigenvalue a pole.[^internal]

When $A$ is diagonalizable, there is an invertible matrix $P$ with $P^{-1} A P = \mathrm{diag}(\lambda_1, \dots, \lambda_n)$. In the coordinates $y = P^{-1} x$ the system separates into $n$ scalar equations, $\dot{y}_i = \lambda_i y_i$, and each one follows the scalar solutions above.[^internal] The location of an eigenvalue in the complex plane therefore fixes the behavior of its mode: the real part sets decay or growth, and the imaginary part sets the oscillation rate. A matrix that is not diagonalizable decomposes into blocks of the form $\lambda I + J$, where $J$ has ones on its superdiagonal and zeros elsewhere, and the same criterion follows.[^internal]

The stability test is the result. The origin of $\dot{x} = A x$ is globally asymptotically stable if and only if every eigenvalue of $A$ has a negative real part, that is, $\max \{\mathrm{Re}\, s : s \in \sigma(A)\} < 0$.[^internal] For a linear system a locally attractive origin is also globally attractive and globally asymptotically stable, so no separate local test exists.[^internal] [2. Stability](stability.md) defines these terms for general systems.

```{raw} html
<figure style="margin: 1.5rem auto; max-width: 600px; text-align: center;">
<svg viewBox="0 0 600 340" width="100%" role="img" aria-label="The complex plane. The left half-plane is shaded and marked as decaying, the right half-plane as growing. Four example eigenvalue sets are marked: two real eigenvalues on the negative real axis (a), a conjugate pair just left of the imaginary axis (b), a pair on the imaginary axis (c) and a pair just right of it (d).">
  <rect x="30" y="20" width="310" height="300" fill="currentColor" fill-opacity="0.07" stroke="none" />
  <defs>
    <marker id="ls-axis" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M1 1 L9 5 L1 9" fill="none" stroke="currentColor" stroke-width="1.8" />
    </marker>
  </defs>
  <g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
    <path d="M30 170 H574" marker-end="url(#ls-axis)" />
    <path d="M340 320 V16" marker-end="url(#ls-axis)" />
  </g>
  <g fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round">
    <path d="M248 163 L262 177 M248 177 L262 163" />
    <path d="M68 163 L82 177 M68 177 L82 163" />
    <path d="M308 45 L322 59 M308 59 L322 45" />
    <path d="M308 281 L322 295 M308 295 L322 281" />
    <path d="M333 43 L347 57 M333 57 L347 43" />
    <path d="M333 283 L347 297 M333 297 L347 283" />
    <path d="M358 45 L372 59 M358 59 L372 45" />
    <path d="M358 281 L372 295 M358 295 L372 281" />
  </g>
  <g fill="currentColor" font-family="sans-serif" font-size="16" font-weight="600">
    <text x="255" y="154" text-anchor="middle">a</text>
    <text x="75" y="154" text-anchor="middle">a</text>
    <text x="299" y="57" text-anchor="middle">b</text>
    <text x="299" y="293" text-anchor="middle">b</text>
    <text x="351" y="36" text-anchor="start">c</text>
    <text x="351" y="314" text-anchor="start">c</text>
    <text x="381" y="57" text-anchor="middle">d</text>
    <text x="381" y="293" text-anchor="middle">d</text>
  </g>
  <g fill="currentColor" font-family="sans-serif" font-size="15">
    <text x="570" y="190" text-anchor="end">Re (1/s)</text>
    <text x="330" y="14" text-anchor="end">Im (rad/s)</text>
    <text x="185" y="312" text-anchor="middle">Re &lt; 0: decays</text>
    <text x="457" y="312" text-anchor="middle">Re &gt; 0: grows</text>
  </g>
</svg>
<figcaption>Eigenvalues in the complex plane. Points a to d mark the four spring-mass systems simulated below. Eigenvalues in the shaded left half-plane give decaying modes, and an imaginary part gives oscillation.</figcaption>
</figure>
```

## Four responses

The book's spring-mass system $\ddot{x} + b\dot{x} + kx = 0$, with a spring constant $k > 0$ per unit mass and a damping coefficient $b$, has the first-order form

$$
\frac{d}{dt}\begin{bmatrix} x \\ \dot{x} \end{bmatrix}
= \begin{bmatrix} 0 & 1 \\ -k & -b \end{bmatrix}\begin{bmatrix} x \\ \dot{x} \end{bmatrix},
\qquad \det(sI - A) = s^2 + b s + k.
$$

Its poles are $\tfrac{1}{2}\bigl(-b \pm \sqrt{b^2 - 4k}\bigr)$.[^internal] For $b \ge 2\sqrt{k}$ both poles are real and the solution does not oscillate. For $0 < b < 2\sqrt{k}$ the poles are complex, with real part $-b/2$ and oscillation at $\omega = \sqrt{k - (b/2)^2}$. For $b = 0$ the poles are $\pm i\sqrt{k}$, with real part zero, so the system oscillates at $\sqrt{k}$ and is not asymptotically stable.[^internal] A negative $b$ has no source in the book. The same formulas give a real part $-b/2 > 0$, which is growth, and the case is included here as a calculation for this page.

The cell simulates $k = 9\ \mathrm{s^{-2}}$ with four damping values. Each run starts from position 1 at rest, and $x(t) = e^{At} x_0$ gives the position.

```{code-cell} ipython3
k = 9.0  # spring constant per unit mass, 1/s²
cases = {"a": 7.0, "b": 1.0, "c": 0.0, "d": -1.0}  # damping coefficient, 1/s
t = np.linspace(0, 8, 400)  # s
x0 = np.array([1.0, 0.0])  # position 1, at rest


def fmt(p):
    """Format a pole: real part, plus ± the imaginary part for a complex one."""
    re = p.real + 0.0  # turns -0.0 into 0.0
    return f"{re:.2f}" if abs(p.imag) < 1e-9 else f"{re:.2f} ± {abs(p.imag):.2f}i"


titles = []
for name, b in cases.items():
    poles = np.linalg.eigvals(np.array([[0.0, 1.0], [-k, -b]]))
    titles.append(
        f"({name}) b = {b:g}, poles {', '.join(sorted({fmt(p) for p in poles}))}"
    )
    print(f"({name}) largest real part of a pole: {poles.real.max():+.2f}")

fig = make_subplots(rows=2, cols=2, subplot_titles=titles)
for i, b in enumerate(cases.values()):
    A = np.array([[0.0, 1.0], [-k, -b]])
    position = [(expm(A * ti) @ x0)[0] for ti in t]
    fig.add_scatter(x=t, y=position, showlegend=False, row=i // 2 + 1, col=i % 2 + 1)
fig.update_xaxes(title_text="time (s)", row=2)
fig.update_yaxes(title_text="position", col=1)
fig.update_layout(height=520)
fig
```

System (a) decays without oscillating, and its slower pole, $-1.70$, sets the decay with a time constant of about 0.59 s. System (b) oscillates at 2.96 rad/s inside an envelope that decays as $e^{-0.5t}$, a time constant of 2 s. System (c) oscillates at 3 rad/s with a constant amplitude. System (d) oscillates at the same rate inside an envelope that grows as $e^{0.5t}$. The signs of the real parts match the half-planes in the figure above. The time constants and the frequency of (b) are calculations for this page.

## The heat chain

The matrix $A$ of the heat chain is real and symmetric, so its eigenvalues are real. The cell below places all the heat in the first cell, $x_0 = (4, 0, 0, 0)$, switches the heater off and follows the four temperatures through $x(t) = e^{At} x_0$.

```{code-cell} ipython3
A = np.array(
    [
        [-1.0, 1.0, 0.0, 0.0],
        [1.0, -2.0, 1.0, 0.0],
        [0.0, 1.0, -2.0, 1.0],
        [0.0, 0.0, 1.0, -1.0],
    ]
)
B = np.array([1.0, 0.0, 0.0, 0.0])
t = np.linspace(0, 10, 300)  # s
x0 = np.array([4.0, 0.0, 0.0, 0.0])  # all the heat starts in cell 1
T = np.array([expm(A * ti) @ x0 for ti in t])

poles = np.sort(np.linalg.eigvals(A).real)
print("eigenvalues:", np.round(poles, 3))
print("temperatures at t = 10 s:", np.round(T[-1], 3))
print("slowest time constant:", round(1 / abs(poles[-2]), 2), "s")

fig = go.Figure()
for i in range(4):
    fig.add_scatter(x=t, y=T[:, i], name=f"cell {i + 1}")
fig.update_layout(
    xaxis_title="time (s)", yaxis_title="temperature rise (°C)", height=340
)
fig
```

The eigenvalues are $-2-\sqrt{2}$, $-2$, $-2+\sqrt{2}$ and $0$, and the four temperatures converge to 1 °C, the average of the initial values. The zero eigenvalue explains the limit. Every column of $A$ sums to zero, so the total heat is conserved and the temperatures settle at the average instead of at zero. The origin is not asymptotically stable, as the stability test predicts for an eigenvalue with real part zero. The slowest decaying mode, $-2+\sqrt{2} \approx -0.59$, gives a time constant of $1/0.59 \approx 1.7$ s. The eigenvalues, the final temperatures and the time constant are calculations for this page from the book's matrices.

The same model checks superposition. The next cell starts from $x_0 = (1, 0, 0, 0)$ and switches the heater on at rate $u = 1$ for the first two seconds. It computes the full response with an ODE solver, the internal response with the matrix exponential, and the external response with the solver from rest.

```{code-cell} ipython3
def heater(t):
    return 1.0 if t < 2.0 else 0.0  # heater on for the first 2 s


def rhs(t, x):
    return A @ x + B * heater(t)


x0 = np.array([1.0, 0.0, 0.0, 0.0])
options = dict(t_eval=t, rtol=1e-10, atol=1e-12, max_step=0.05)
total = solve_ivp(rhs, (0, 10), x0, **options).y
external = solve_ivp(rhs, (0, 10), np.zeros(4), **options).y
internal = np.array([expm(A * ti) @ x0 for ti in t]).T
error = np.abs(total - internal - external).max()
print(f"largest |total - (internal + external)|: {error:.1e}")
print(f"total heat at t = 10 s: {total[:, -1].sum():.3f}")

fig = go.Figure()
for name, y in (("total", total), ("internal", internal), ("external", external)):
    fig.add_scatter(x=t, y=y[3], name=name)
fig.update_layout(
    xaxis_title="time (s)", yaxis_title="sensor temperature y = T₄ (°C)", height=340
)
fig
```

The internal and external responses add up to the full response within the solver tolerance, and the total heat at the end is 3, the one unit in the initial state plus the two units the heater adds. Both results are calculations for this page.

## Linearization

Most systems are not linear, but near an equilibrium they behave like one. If $f(x_e, u_e) = 0$ and $y_e = g(x_e, u_e)$, the deviations $\Delta x = x - x_e$, $\Delta u = u - u_e$ and $\Delta y = y - y_e$ satisfy, while they stay small,

$$
\Delta\dot{x} \approx A\,\Delta x + B\,\Delta u, \qquad \Delta y \approx C\,\Delta x + D\,\Delta u,
$$

where $A$, $B$, $C$ and $D$ are the partial derivatives of $f$ and $g$ with respect to $x$ and $u$ at $(x_e, u_e)$.[^lti] For $\dot{x} = -x^2 + u$ and $y = xu$ at $u_e = 1$, the equilibrium is $x_e = 1$ with $y_e = 1$, and the derivatives give $A = -2$, $B = 1$, $C = 1$ and $D = 1$.[^lti]

If the origin is locally asymptotically stable for the linearized system, then $x_e$ is locally asymptotically stable for the nonlinear system with the input held at $u_e$. The converse does not hold: $\dot{x} = -x^3$ is asymptotically stable, but its linearization $\Delta\dot{x} = 0$ is not. The converse holds when local exponential stability replaces local asymptotic stability.[^lti] [2. Stability](stability.md) develops the nonlinear picture.

## In Nominal

The step response of a first-order system is a recorded channel that approaches its final value. The time constant is the time in which the channel covers about 63% of the change, because $1 - e^{-1} \approx 0.63$, which is a calculation for this page. [Time series data](../../time-series-data.md) describes how such channels are organized, and [Derived channels](../../derived-channels.md) describes computing new channels from recorded ones.

## Further reading

- The book's chapters [LTI models](https://github.com/boisgera/control-engineering-with-python/blob/master/2-1-LTI-Models.md) and [Internal dynamics](https://github.com/boisgera/control-engineering-with-python/blob/master/2-2-Internal-Dynamics.md), which include the exercises and proofs omitted here.
- [Matrix exponential](https://en.wikipedia.org/wiki/Matrix_exponential) on Wikipedia, for the series, its properties and computation methods.
- [4. Input-output behavior](input-output-behavior.md), on the external dynamics, and [Feedback control basics](../../introduction-to-control.md), for the closed loop in the classical form.

## References

[^lti]: Sébastien Boisgérault, [LTI models](https://github.com/boisgera/control-engineering-with-python/blob/master/2-1-LTI-Models.md), *Control Engineering with Python*: the standard form and matrix shapes, well-posedness and the equilibrium at the origin, superposition, the internal and external dynamics, time invariance, the heat-chain example and linearization. Retrieved 2026-12-12. CC BY 4.0.
[^internal]: Sébastien Boisgérault, [Internal dynamics](https://github.com/boisgera/control-engineering-with-python/blob/master/2-2-Internal-Dynamics.md), *Control Engineering with Python*: scalar real and complex solutions, the time constant, the matrix exponential, eigenvalues, modes and poles, the stability criterion, the spring-mass exercise and the block decomposition for non-diagonalizable matrices. Retrieved 2026-12-12. CC BY 4.0.
[^scipy]: SciPy, [`scipy.linalg.expm`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.expm.html), SciPy manual: "Compute the matrix exponential of an array." Retrieved 2026-12-12. BSD 3-Clause.

The spring-mass poles for $b < 0$, the time constants and frequencies of the four responses, the eigenvalues and time constant of the heat chain, the conservation of heat in the chain, the superposition check, the linearization of $\dot{x} = -x^3$ and the exact decay factors are calculations made for this page.

Adapted from Sébastien Boisgérault, [Control Engineering with Python](https://github.com/boisgera/control-engineering-with-python), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
