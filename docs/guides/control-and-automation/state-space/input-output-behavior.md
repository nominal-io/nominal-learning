---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 4. Input-output behavior

{.lead}
A linear system that starts at rest maps an input signal to an output signal by convolution with its impulse response. The Laplace transform turns that convolution into a product with the transfer function, and the poles of the transfer function decide whether every bounded input produces a bounded output.

{download}`This page as a notebook <input-output-behavior.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses simulated data and requires no sensor.

## The system as a black box

The [previous page](linear-systems.md) describes a system through its state $x(t)$. An input-output description drops the state. It treats the system as a black box with an input $u(t)$ and an output $y(t)$, and it assumes the system starts at rest, $x(0) = 0$. For a linear system $\dot{x} = Ax + Bu$, $y = Cx + Du$, the method of variation of constants then gives the output as a function of the input alone:[^book-io]

$$
y(t) = \int_0^t C\,e^{A(t-\tau)}B\,u(\tau)\,d\tau + D\,u(t).
$$

The book treats signals as causal: a signal defined only for $t \ge 0$ is extended by zero for $t < 0$. The Heaviside function $e(t)$ equals 1 for $t \ge 0$ and 0 before, and it is also called the unit step. The matrix function $C e^{At} B$ then defines the **impulse response**,

$$
H(t) = C\,e^{At}B\,e(t) + D\,\delta(t),
$$

where $\delta(t)$ is the unit impulse that a later section introduces. The output is the **convolution** of this response with the input, $y = H \ast u$.[^book-io] Each past input value $u(\tau)$ is weighted by $H(t - \tau)$, which depends on how long ago it occurred, and the weighted values add up. The formula holds for systems with several inputs and outputs, where $H(t)$ is a $p \times m$ matrix. For one input and one output, the SISO case, $H(t)$ reduces to a single function $h(t)$.[^book-io]

The first-order system $\dot{x} = ax + u$, $y = x$ shows the formula at work. Its impulse response is $h(t) = e^{at}e(t)$, and convolving that with a unit step gives the step response $y(t) = (e^{at} - 1)/a$.[^book-io] For $a < 0$ the output settles at $-1/a$. For $a > 0$ it grows without bound. The same input-to-output block view underlies the comparison of open loop and closed loop control in [Feedback control basics](../../introduction-to-control.md).

## A model to compute with

A mass on a spring with a damper, driven by a force, supplies the running example. With position $x_1$ and velocity $x_2$, the model is

$$
\dot{x}_1 = x_2,\qquad
\dot{x}_2 = -\omega_0^2 x_1 - 2\zeta\omega_0 x_2 + \omega_0^2 u,\qquad
y = x_1.
$$

The natural frequency $\omega_0$ sets how fast the system oscillates, and the damping ratio $\zeta$ sets how quickly the oscillation dies out. The example values are $\omega_0 = 2$ rad/s and $\zeta = 0.2$ for light damping, $0.7$ for moderate damping and $1.5$ for heavy damping. These values are a choice made for this page, not values from the book.

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import signal
from scipy.integrate import cumulative_trapezoid

from learning.style import set_plotly_style

set_plotly_style()
```

## The unit impulse

The name "impulse response" refers to the input that produces it. The pulse

$$
\delta_\varepsilon(t) = \frac{1}{\varepsilon}\,e^{-t/\varepsilon}\,e(t)
$$

has unit area for every time constant $\varepsilon > 0$, and it becomes taller and shorter as $\varepsilon$ shrinks.[^book-io]

```{code-cell} ipython3
def delta_eps(t, eps):
    """Pulse of unit area: exp(-t/eps)/eps for t >= 0, and 0 before."""
    return np.where(t >= 0, np.exp(-np.clip(t, 0, None) / eps) / eps, 0.0)


t = np.linspace(-1, 4, 1000)
fig = go.Figure()
for eps in (1.0, 0.5, 0.25):
    fig.add_scatter(x=t, y=delta_eps(t, eps), name=f"ε = {eps}", mode="lines")
fig.update_layout(xaxis_title="time (s)", yaxis_title="δ_ε(t)")
fig
```

The limit of these pulses as $\varepsilon \to 0$ is not an ordinary function, because it is undefined at $t = 0$. It is a generalized function, the unit impulse $\delta(t)$. In the Laplace domain the limit is ordinary: the pulse has the transform $1/(1 + \varepsilon s)$, which tends to 1.[^book-io] A system driven by the impulse therefore outputs $H(s) \times 1$, which is its impulse response $h(t)$ itself.[^book-io]

An impulse is hard to apply to a physical system, and a step is easier. Convolving $h$ with the unit step adds up $h$ from the start, so the step response is the running integral of the impulse response. This follows from the convolution formula and is not stated in the book. The cell below computes both responses for the three models and checks the relation numerically. A second check confirms the convolution formula itself, by convolving $h$ with a sinusoidal input and comparing the result with a direct simulation of the state-space model.

```{code-cell} ipython3
def second_order(zeta, w0=2.0):
    """Mass-spring-damper with state (position, velocity) and output y = position."""
    A = np.array([[0.0, 1.0], [-(w0**2), -2 * zeta * w0]])
    B = np.array([[0.0], [w0**2]])
    C = np.array([[1.0, 0.0]])
    D = np.array([[0.0]])
    return signal.StateSpace(A, B, C, D)


systems = {zeta: second_order(zeta) for zeta in (0.2, 0.7, 1.5)}
colors = {0.2: "#2dd4bf", 0.7: "#f59e0b", 1.5: "#a78bfa"}
t = np.linspace(0, 8, 801)

fig = make_subplots(
    rows=1, cols=2, subplot_titles=("Impulse response h(t)", "Step response y(t)")
)
for zeta, sys in systems.items():
    _, h = signal.impulse(sys, T=t)
    _, y = signal.step(sys, T=t)
    kw = dict(name=f"ζ = {zeta}", line_color=colors[zeta], legendgroup=str(zeta))
    fig.add_scatter(x=t, y=h, row=1, col=1, **kw)
    fig.add_scatter(x=t, y=y, row=1, col=2, showlegend=False, **kw)
    gap = np.max(np.abs(cumulative_trapezoid(h, t, initial=0) - y))
    print(f"ζ = {zeta}: max |integral of h - step response| = {gap:.5f}")
fig.update_xaxes(title_text="time (s)")
fig.update_layout(height=340)
fig.show()

dt = t[1] - t[0]
u = np.sin(1.5 * t)  # a bounded test input
_, h = signal.impulse(systems[0.2], T=t)
y_conv = np.convolve(h, u)[: len(t)] * dt  # (h * u)(t) by the rectangle rule
_, y_sim, _ = signal.lsim(systems[0.2], u, t)  # direct simulation of the model
print(f"max |h * u - simulation| = {np.max(np.abs(y_conv - y_sim)):.1e}")
print(f"largest output value in the comparison = {np.max(np.abs(y_sim)):.1f}")
```

The lightly damped model overshoots the final value of 1 by 52.7 % and rings. The moderately damped model overshoots by 4.6 % and settles within about three seconds, and the heavily damped model approaches 1 from below without overshoot. The gaps printed by the cell are numerical error, of order $10^{-5}$.

## The transfer function

The Laplace transform of a signal $x(t)$ is $x(s) = \int_{-\infty}^{+\infty} x(t)\,e^{-st}\,dt$, a function of the complex variable $s$. For a causal signal that grows no faster than $k e^{\sigma t}$, it is defined on the half-plane $\Re(s) > \sigma$.[^book-io] The book restricts attention to rational signals, sums of polynomials times exponentials, whose transforms are ratios $n(s)/d(s)$ of polynomials. The exponential $e^{at}e(t)$, for instance, transforms to $1/(s - a)$.[^book-io]

The Laplace transform of the impulse response is the system's **transfer function**. For a linear system in the standard form,

$$
H(s) = C\,(sI - A)^{-1}B + D,
$$

and convolution in time becomes multiplication in the Laplace domain:[^book-io]

$$
y(t) = (H \ast u)(t) \iff y(s) = H(s)\,u(s).
$$

A linear system therefore has three equivalent descriptions: its differential equations, its impulse response and its transfer function. The first-order system $\dot{y} = ay + u$ shows all three, drawn below as the book draws them.[^book-io]

```{raw} html
<figure style="margin: 1.5rem auto; max-width: 640px; text-align: center;">
<svg viewBox="0 0 640 140" width="100%" role="img" aria-label="Three boxes with input u and output y: the differential equation y-dot equals a y plus u, the transfer function 1 over s minus a, and the impulse response e of t times e to the a t.">
  <defs>
    <marker id="iob-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M1 1 L9 5 L1 9" fill="none" stroke="currentColor" stroke-width="1.8" />
    </marker>
  </defs>
  <g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
    <path d="M6 70 H30" marker-end="url(#iob-arrow)" />
    <rect x="30" y="40" width="130" height="60" rx="6" />
    <path d="M160 70 H196" marker-end="url(#iob-arrow)" />
    <path d="M216 70 H240" marker-end="url(#iob-arrow)" />
    <rect x="240" y="40" width="130" height="60" rx="6" />
    <path d="M285 75 H325" stroke-width="1.5" />
    <path d="M370 70 H406" marker-end="url(#iob-arrow)" />
    <path d="M426 70 H450" marker-end="url(#iob-arrow)" />
    <rect x="450" y="40" width="130" height="60" rx="6" />
    <path d="M580 70 H616" marker-end="url(#iob-arrow)" />
  </g>
  <g fill="currentColor" font-family="sans-serif" font-size="16" text-anchor="middle">
    <text x="95" y="76">ẏ = ay + u</text>
    <text x="305" y="68">1</text>
    <text x="305" y="92">s − a</text>
    <text x="515" y="76" font-style="italic">e(t) e<tspan dy="-7" font-size="12">at</tspan></text>
    <text x="206" y="76" font-size="20">≡</text>
    <text x="416" y="76" font-size="20">≡</text>
    <text x="20" y="58" font-style="italic">u</text>
    <text x="178" y="58" font-style="italic">y</text>
    <text x="230" y="58" font-style="italic">u</text>
    <text x="388" y="58" font-style="italic">y</text>
    <text x="440" y="58" font-style="italic">u</text>
    <text x="598" y="58" font-style="italic">y</text>
    <text x="95" y="128" opacity="0.7">equation</text>
    <text x="305" y="128" opacity="0.7">transfer function</text>
    <text x="515" y="128" opacity="0.7">impulse response</text>
  </g>
</svg>
<figcaption>Three descriptions of the same first-order system: its differential equation, its transfer function $1/(s - a)$ and its impulse response $e(t)e^{at}$. Recreated from the book's figure.</figcaption>
</figure>
```

Block diagrams combine systems through this product. A box carries a transfer function, a triangle is a gain and a small square is an adder, with a minus sign on a subtracted signal.[^book-io] The diagram below is the book's feedback example: an integrator $1/s$ whose output $y$ returns through a gain $k$ to the adder, where it is subtracted from the input $u$.

```{raw} html
<figure style="margin: 1.5rem auto; max-width: 560px; text-align: center;">
<svg viewBox="0 0 560 220" width="100%" role="img" aria-label="Feedback block diagram: input u enters an adder, the sum passes through a block 1 over s to give output y, and y returns through a gain k to the adder with a minus sign.">
  <defs>
    <marker id="iof-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M1 1 L9 5 L1 9" fill="none" stroke="currentColor" stroke-width="1.8" />
    </marker>
  </defs>
  <g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
    <path d="M10 70 H84" marker-end="url(#iof-arrow)" />
    <rect x="86" y="58" width="24" height="24" />
    <path d="M110 70 H170" marker-end="url(#iof-arrow)" />
    <rect x="170" y="40" width="200" height="60" rx="6" />
    <path d="M370 70 H530" marker-end="url(#iof-arrow)" />
    <path d="M440 70 V170 H340" />
    <path d="M300 170 H98 V82" marker-end="url(#iof-arrow)" />
    <path d="M340 150 V190 L300 170 Z" />
  </g>
  <g fill="currentColor" font-family="sans-serif" font-size="17" text-anchor="middle">
    <text x="40" y="58" font-style="italic">u</text>
    <text x="72" y="62" font-size="13">+</text>
    <text x="108" y="104" font-size="15">−</text>
    <text x="270" y="78">1/s</text>
    <text x="410" y="58" font-style="italic">y</text>
    <text x="322" y="176" font-style="italic">k</text>
  </g>
</svg>
<figcaption>A feedback loop: an integrator with a gain $k$ from its output to the adder. Recreated from the book's figure.</figcaption>
</figure>
```

Reading the diagram gives $y(s) = \tfrac{1}{s}\bigl(u(s) - k\,y(s)\bigr)$, so $(s + k)\,y(s) = u(s)$ and the loop has the transfer function

$$
h(s) = \frac{1}{s + k}.
$$

This derivation is a calculation made for this page. The book's printed solution for the same diagram reaches $1/(s - k)$, which corresponds to adding the fed-back signal instead of subtracting it.[^book-io] For $k > 0$, the feedback replaces the integrator's pole at $0$ by a pole at $-k$.

For the spring-damper model, the formula $C(sI - A)^{-1}B + D$ gives, by a calculation made for this page,

$$
H(s) = \frac{\omega_0^2}{s^2 + 2\zeta\omega_0 s + \omega_0^2}.
$$

The cell below confirms this with `ss2tf`: the numerator is 4 and the denominators are $s^2 + 0.8s + 4$, $s^2 + 2.8s + 4$ and $s^2 + 6s + 4$.

```{code-cell} ipython3
for zeta, sys in systems.items():
    num, den = signal.ss2tf(sys.A, sys.B, sys.C, sys.D)
    print(f"ζ = {zeta}: numerator {num[0, -1]:.0f}, denominator {den.round(2)}")
```

## Frequency response

Substituting $s = j\omega$ into $H(s)$ gives the frequency response, the magnitude and phase of the output as a function of the input frequency.[^wiki-fr] A sinusoidal input at angular frequency $\omega$ produces, in steady state, a sinusoidal output at the same frequency. The output is scaled by the gain $|H(j\omega)|$ and shifted by the phase $\arg H(j\omega)$.[^wiki-tf][^wiki-bode] A Bode plot draws the gain in decibels, $20\log_{10}|H(j\omega)|$, and the phase against a logarithmic frequency axis.[^wiki-bode] [Introduction to frequency domain](../../frequency-domain.md) covers the spectra of recorded signals. The frequency response describes the system that acts on them.

The cell evaluates $C(j\omega I - A)^{-1}B + D$ directly at each frequency.

```{code-cell} ipython3
w = np.logspace(-1, 1.5, 400)  # rad/s


def frequency_response(sys, w):
    """Evaluate H(jw) = C (jwI - A)^-1 B + D at each frequency."""
    I = np.eye(len(sys.A))
    return np.array(
        [
            (sys.C @ np.linalg.solve(1j * wi * I - sys.A, sys.B) + sys.D)[0, 0]
            for wi in w
        ]
    )


fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08)
for zeta, sys in systems.items():
    H = frequency_response(sys, w)
    gain = np.abs(H)
    kw = dict(name=f"ζ = {zeta}", line_color=colors[zeta], legendgroup=str(zeta))
    fig.add_scatter(x=w, y=20 * np.log10(gain), row=1, col=1, **kw)
    fig.add_scatter(
        x=w,
        y=np.degrees(np.unwrap(np.angle(H))),
        row=2,
        col=1,
        showlegend=False,
        **kw,
    )
    print(f"ζ = {zeta}: peak gain {gain.max():.2f} at {w[gain.argmax()]:.2f} rad/s")
fig.update_xaxes(type="log")
fig.update_xaxes(title_text="frequency (rad/s)", row=2, col=1)
fig.update_yaxes(title_text="gain (dB)", range=[-50, 15], row=1, col=1)
fig.update_yaxes(title_text="phase (°)", row=2, col=1)
fig.update_layout(height=480)
fig
```

At low frequency every model has a gain of 1, which is 0 dB, so a slow input passes through unchanged. Near $\omega_0$ the lightly damped model amplifies the input by a factor of about 2.5, which is 8 dB, the resonance. The other two models show no peak. Well above $\omega_0$ all three attenuate the input, and the phase falls toward $-180°$, with $-90°$ at $\omega_0$. These values are read from the computed curves.

## Poles and stability

A **pole** of the transfer function is a complex number $s$ at which $|H_{ij}(s)|$ is infinite for at least one entry.[^book-io] A system is **I/O stable**, or BIBO stable for bounded input and bounded output, if a constant $K \ge 0$ exists such that every input bounded by $M$ produces an output bounded by $KM$. The criterion from the book is that a system is I/O stable exactly when all of its poles lie in the open left half-plane, $\Re(s) < 0$.[^book-io]

Internal stability is the stronger property. If $\dot{x} = Ax$ is asymptotically stable, the system is I/O stable for every choice of $B$, $C$ and $D$. In the fully actuated and measured case $B = I$, $C = I$, $D = 0$, the transfer function is $H(s) = (sI - A)^{-1}$, and its poles are exactly the eigenvalues of $A$, so the two kinds of stability coincide. The book notes that the equivalence holds under much weaker conditions.[^book-io]

The plot below shows the poles of the three models and the step response of a fourth model with negative damping, $\zeta = -0.2$.

```{code-cell} ipython3
fig = make_subplots(
    rows=1, cols=2, subplot_titles=("Poles in the complex plane", "Step response")
)
for zeta, sys in systems.items():
    poles = np.linalg.eigvals(sys.A)
    fig.add_scatter(
        x=poles.real,
        y=poles.imag,
        mode="markers",
        marker=dict(symbol="x", size=11, color=colors[zeta]),
        name=f"ζ = {zeta}",
        row=1,
        col=1,
    )
unstable = second_order(-0.2)
print("poles for ζ = -0.2:", np.linalg.eigvals(unstable.A).round(2))
for sys, label, color in (
    (systems[0.2], "ζ = 0.2", colors[0.2]),
    (unstable, "ζ = -0.2", "#ef4444"),
):
    _, y = signal.step(sys, T=t)
    fig.add_scatter(x=t, y=y, name=label, line_color=color, row=1, col=2)
print(f"step response of the ζ = -0.2 model at t = 8 s: {y[-1]:.1f}")
fig.add_vline(x=0, line_color="gray", line_width=1, row=1, col=1)
fig.update_xaxes(title_text="real part (1/s)", row=1, col=1)
fig.update_yaxes(title_text="imaginary part (rad/s)", row=1, col=1)
fig.update_xaxes(title_text="time (s)", row=1, col=2)
fig.update_layout(height=360)
fig
```

The pole locations account for the earlier plots. A pole $\lambda = \sigma + j\omega$ contributes a term $e^{\lambda t}$, whose envelope $e^{\sigma t}$ decays or grows with the real part and whose oscillation frequency is the imaginary part. The lightly damped pair at $-0.4 \pm 1.96j$ gives a slow decay of an oscillation near 1.96 rad/s. The heavily damped model has two real poles, at $-0.76$ and $-5.24$, so it does not oscillate, and the slower pole sets how long it takes to approach 1. For $\zeta = -0.2$ the poles move to $+0.4 \pm 1.96j$ and the step response reaches about 26 at 8 s, while the input is still 1.

[5. Controllability](controllability.md) asks which states an input can reach, and [6. State feedback](state-feedback.md) uses that answer to move the poles.

## In Nominal

The inputs and outputs on this page are time series. [Time series data](../../time-series-data.md) describes how recorded channels are organized, and [Derived channels](../../derived-channels.md) describes computing a new channel from existing ones.

## Further reading

- The book's chapter [I/O behavior](https://github.com/boisgera/control-engineering-with-python/blob/master/2-3-IO-Behavior.md), with exercises on impulse responses and the feedback diagram.
- [Transfer function](https://en.wikipedia.org/wiki/Transfer_function), [Frequency response](https://en.wikipedia.org/wiki/Frequency_response) and [Bode plot](https://en.wikipedia.org/wiki/Bode_plot) on Wikipedia.
- The SciPy reference for [`scipy.signal`](https://docs.scipy.org/doc/scipy/reference/signal.html), which provides `StateSpace`, `impulse`, `step`, `lsim` and `ss2tf`.
- [Introduction to frequency domain](../../frequency-domain.md) and [Feedback control basics](../../introduction-to-control.md).

## References

[^book-io]: Sébastien Boisgérault, [I/O Behavior](https://github.com/boisgera/control-engineering-with-python/blob/master/2-3-IO-Behavior.md), *Control Engineering with Python*: signals and causality, the Heaviside function, the impulse response and its MIMO and SISO forms, the convolution theorem, the first-order example, the Laplace transform and rational signals, the transfer function $C(sI-A)^{-1}B+D$, operational calculus, block diagrams, the impulse as a limit of pulses, I/O stability, the pole criterion and the link to internal stability. The book's printed solution for the feedback diagram gives $1/(s-k)$ although its first line subtracts the feedback. Retrieved 2026-12-12. CC BY 4.0.
[^wiki-fr]: Wikipedia, [Frequency response](https://en.wikipedia.org/wiki/Frequency_response): the quantitative measure of the magnitude and phase of the output as a function of input frequency. Retrieved 2026-12-12. CC BY-SA 4.0.
[^wiki-tf]: Wikipedia, [Transfer function](https://en.wikipedia.org/wiki/Transfer_function), section "Steady state behavior for sinusoidal excitation": the response of a linear time-invariant system to a sinusoid. Retrieved 2026-12-12. CC BY-SA 4.0.
[^wiki-bode]: Wikipedia, [Bode plot](https://en.wikipedia.org/wiki/Bode_plot): the magnitude plot of $|H(j\omega)|$ on a logarithmic frequency axis in decibels, $20\log_{10}|H|$, and the phase plot. Retrieved 2026-12-12. CC BY-SA 4.0.

The spring-damper example and its transfer function, the printed overshoots, gains and phases, the feedback loop's transfer function $1/(s + k)$, the relation between the step response and the integral of the impulse response, the reading of a pole's real and imaginary parts as a growth rate and a frequency, and the numerical checks are calculations made for this page.

Adapted from Sébastien Boisgérault, [Control Engineering with Python](https://github.com/boisgera/control-engineering-with-python), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
