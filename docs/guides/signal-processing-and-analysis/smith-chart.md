---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# What is a Smith chart, and what is it used for?

{.lead}
A Smith chart is a round map that shows how much of a radio signal bounces back when it reaches the end of a cable. A dot in the middle means none of it bounces back, and a dot on the edge means all of it does. Engineers use it to get as much signal as possible into things like antennas.[^keysight-vna][^mw101-smith]

Every chart on this page is interactive: hover to read values, and drag the sliders. {download}`Download this page as a notebook <smith-chart.md>` to run its code in JupyterLab. [Running the notebooks](../notebooks/running.md) explains how to set it up.

## The problem the Smith chart solves

Shout across a canyon, and part of your voice comes back as an echo. Radio signals in a cable do the same thing. A signal travels along the cable as a wave. When the wave reaches whatever is plugged into the far end, such as an antenna, some of it can bounce back toward where it came from. The part that bounces back never gets into the antenna.[^keysight-vna]

The thing at the end of the cable is called the load. How much bounces back depends on how well the load suits the cable. Three ideas describe that, and the rest of this page uses all three.

**Impedance** is how hard something pushes back against an electrical signal. It's measured in ohms, written Ω. A cable has an impedance of its own, called its {gloss}`characteristic impedance` and written Z0. For radio equipment it's usually 50 Ω, and for television cable 75 Ω. If the load's impedance, written ZL, is the same as the cable's, the load soaks up the whole wave and nothing bounces back. The load is then said to be matched.[^keysight-vna]

**The {gloss}`reflection coefficient`** is the size of the echo. It's the wave that bounces back divided by the wave that was sent, and it's written Γ, the Greek letter gamma. A Γ of 0 means no echo. A Γ of 1 means everything bounces back. You can work it out from the two impedances:[^keysight-vna]

```text
Γ = (ZL − Z0) / (ZL + Z0)
```

Try it with a 50 Ω cable. A 50 Ω load gives (50 − 50) / (50 + 50) = 0, no echo. A 150 Ω load gives (150 − 50) / (150 + 50) = 0.5, so half the wave's voltage bounces back.

**Complex numbers** are numbers with two parts. An impedance needs two parts, because a load can push back in two ways. One part is its resistance, R. The other is its reactance, X, which comes from parts such as coils and capacitors. Engineers write the pair as Z = R + jX. The j marks the second part: it stands for the square root of −1, but here you can read it as a label. A coil gives a positive X, which is called inductive. A capacitor gives a negative X, which is called capacitive.[^caspers]

Two numbers are also what you need to place a dot on a map, and that's the idea behind the Smith chart. Γ has two parts as well: how big the echo is, written |Γ|, and an angle.[^caspers]

Engineers state the size of the echo in three other ways. They all come from |Γ|: the fraction of the power that bounces back, the {gloss}`return loss`, and the {gloss}`voltage standing wave ratio` (VSWR):[^keysight-vna][^uiuc-power]

```text
power reflected:   |Γ|²
return loss (dB):  RL = −20 log10 |Γ|
VSWR:              (1 + |Γ|) / (1 − |Γ|)
```

Python handles complex numbers directly, so the formulas need no special library. The code on this page uses a 50 Ω reference, and a load of 25 + j50 Ω as its first example:

```{code-cell} ipython3
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from learning.style import COLORS, set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes

Z0 = 50.0  # the reference impedance, in ohms


def reflection(z):
    """Return the reflection coefficient of a normalized impedance z = Z / Z0."""
    return (z - 1) / (z + 1)


def impedance(gamma):
    """Return the normalized impedance that has the reflection coefficient gamma."""
    return (1 + gamma) / (1 - gamma)


Z_load = 25 + 50j  # ohms; Python writes j after the number
gamma = reflection(Z_load / Z0)
print(f"Γ = {gamma:.3f}")
print(f"|Γ| = {abs(gamma):.3f} at {np.degrees(np.angle(gamma)):.1f}°")
print(f"Power reflected: {abs(gamma) ** 2:.0%}")
print(f"Return loss: {-20 * np.log10(abs(gamma)):.1f} dB")
print(f"VSWR: {(1 + abs(gamma)) / (1 - abs(gamma)):.2f}")
```

This load reflects 38% of the power that reaches it. Working out what to add to the circuit so that it reflects none is called {gloss}`impedance matching`. In January 1939, Phillip H. Smith of Bell Telephone Laboratories published a "transmission line calculator" in the magazine *Electronics*: a chart that turns this arithmetic into drawing.[^smith-1939][^ethw-smith]

## What a Smith chart plots

Γ has two parts, so you can draw it as a dot on a flat map. For any load with a positive resistance, the echo is never bigger than the signal that was sent, so |Γ| is at most 1 and the dot lands inside a circle of radius 1. That circle is the {gloss}`Smith chart`. The center is Γ = 0, no echo. The rim is |Γ| = 1, where everything bounces back.[^caspers]

This shows a radio sending a signal down a cable to an antenna. The top wave is the signal going out. The middle wave is the echo bouncing back. In a real cable the two overlap, so the bottom wave shows them added together. With no echo, that wave slides smoothly toward the antenna. With an echo, it swells and shrinks in place, which is called a standing wave.[^keysight-vna]

Drag the dot around the chart, or choose something to put on the end of the cable, and watch the echo change:

```{raw} html
<div class="smith-lab" data-smith-exhibit="echo" hidden></div>
<noscript><p><em>This interactive drawing needs JavaScript.</em></p></noscript>
```

The dot's distance from the center sets the size of the echo. Its direction from the center sets where along the cable the swells sit. A short circuit and an open circuit both bounce everything back, but their swells are in different places.

The grid is what makes the chart useful. Instead of marking Γ, the grid marks the impedance that produces each Γ, so you can find a load on the chart from its impedance. The impedance is first divided by the cable's Z0, which makes one chart work for any cable. The result is called the normalized impedance, and it's written in lower case, with r for its resistance part and x for its reactance part:[^caspers][^keysight-vna]

```text
z = Z / Z0 = r + jx
Γ = (z − 1) / (z + 1)
z = (1 + Γ) / (1 − Γ)
```

The grid has two families of curves:[^keysight-vna][^uiuc-sc]

- **Resistance circles.** Every point with the same r lies on one circle. The circles all touch at the right edge. The numbers along the horizontal axis label them.
- **Reactance arcs.** Every point with the same x lies on one arc. The arcs fan out from the right edge. The numbers around the rim label them. Arcs in the top half have positive x, and arcs in the bottom half have negative x.

Hover anywhere on this chart to read the impedance at that point, with its reflection coefficient, VSWR and return loss:

```{code-cell} ipython3
:tags: [hide-input]

GRID = "rgba(128, 128, 128, 0.35)"
TEAL, PURPLE, ORANGE = COLORS[:3]


def smith_figure(**layout) -> go.Figure:
    """Return an empty Smith chart in the page's style."""
    axis = dict(gridcolor=GRID, linecolor=GRID, tickfont=dict(size=10))
    fig = go.Figure()
    fig.update_layout(
        smith=dict(bgcolor="rgba(0, 0, 0, 0)", realaxis=axis, imaginaryaxis=axis),
        height=520,
        margin=dict(l=30, r=30, t=60, b=30),
        hovermode="closest",
        showlegend=False,
    )
    return fig.update_layout(**layout)


def readout(z) -> np.ndarray:
    """Return what the hover text shows for each normalized impedance in z."""
    z = np.atleast_1d(np.asarray(z, dtype=complex))
    g = reflection(z)
    mag = np.abs(g)
    with np.errstate(divide="ignore"):
        columns = [
            (z * Z0).real,
            (z * Z0).imag,
            mag,
            np.degrees(np.angle(g)),
            (1 + mag) / (1 - mag),  # VSWR
            -20 * np.log10(mag),  # return loss, dB
        ]
    return np.column_stack(columns)


HOVER = (
    "Z = %{customdata[0]:.1f} %{customdata[1]:+.1f}j Ω<br>"
    "z = %{real:.2f} %{imag:+.2f}j<br>"
    "|Γ| = %{customdata[2]:.2f} at %{customdata[3]:.0f}°<br>"
    "VSWR %{customdata[4]:.2f}<br>"
    "Return loss %{customdata[5]:.1f} dB<extra></extra>"
)


def add_points(fig, z, **trace) -> None:
    """Add normalized impedances to a Smith chart, with the hover readout."""
    z = np.atleast_1d(np.asarray(z, dtype=complex))
    trace = dict(mode="markers", hovertemplate=HOVER) | trace
    fig.add_scattersmith(real=z.real, imag=z.imag, customdata=readout(z), **trace)


fig = smith_figure()
# Invisible points across the chart, so hovering anywhere shows a readout
mag, angle = np.meshgrid(
    np.linspace(0.04, 0.96, 24), np.radians(np.arange(0, 360, 5))
)
add_points(
    fig, impedance(mag * np.exp(1j * angle)).ravel(), marker=dict(size=14, opacity=0)
)
landmarks = {
    "Short circuit<br>Z = 0": 0,
    "Matched<br>Z = 50 Ω": 1,
    "Open circuit<br>Z = ∞": 1e9,
    "25 + j50 Ω<br>inductive": 0.5 + 1j,
    "100 − j50 Ω<br>capacitive": 2 - 1j,
}
add_points(
    fig,
    list(landmarks.values()),
    mode="markers+text",
    text=list(landmarks),
    textposition=[
        "top right",
        "top center",
        "top left",
        "top center",
        "bottom center",
    ],
    marker=dict(size=10, color=TEAL),
    cliponaxis=False,
)
fig
```

A few places on the chart are worth knowing by heart:[^caspers][^mw101-smith]

| Place on the chart | Impedance | What it means |
| --- | --- | --- |
| Center | z = 1, so Z = Z0 | A perfect match: nothing reflects |
| Left end of the axis | z = 0 | A short circuit: Γ = −1 |
| Right end of the axis | z = ∞ | An open circuit: Γ = +1 |
| Horizontal axis | x = 0 | Pure resistance |
| Top half | x > 0 | Inductive |
| Bottom half | x < 0 | Capacitive |
| Rim | r = 0 | Pure reactance: everything reflects |

## How to read a Smith chart

To plot an impedance by hand:[^uiuc-sc]

1. Divide it by Z0. With a 50 Ω reference, 25 + j50 Ω becomes z = 0.5 + j1.
2. Find the resistance circle for r. Here that's the circle that crosses the horizontal axis at 0.5.
3. Find the reactance arc for x. Here that's the arc that meets the rim at 1, in the top half.
4. Mark where the circle and the arc cross.

To read a point, do the reverse, then multiply by Z0. The distance from the center to the point, as a fraction of the chart's radius, is |Γ|, and the angle of that line from the horizontal axis is the angle of Γ.[^caspers]

Drag the slider to plot five loads. Each step highlights the load's resistance circle and its reactance arc:

```{code-cell} ipython3
:tags: [hide-input]

def resistance_circle(r: float) -> np.ndarray:
    """Return points around the circle of constant normalized resistance r."""
    return r + 1j * np.tan(np.linspace(-np.pi / 2, np.pi / 2, 181)[1:-1])


def reactance_arc(x: float) -> np.ndarray:
    """Return points along the arc of constant normalized reactance x."""
    return np.concatenate([[0], np.geomspace(1e-3, 1e3, 120)]) + 1j * x


def add_slider(fig, labels, titles, static: int, per_step: int, cumulative=False):
    """Add a slider that shows `per_step` traces for each step, after `static` traces."""
    steps = []
    for k, (label, title) in enumerate(zip(labels, titles, strict=True)):
        last = static + (k + 1) * per_step
        first = static if cumulative else last - per_step
        visible = [i < static or first <= i < last for i in range(len(fig.data))]
        steps.append(
            dict(
                label=label,
                method="update",
                args=[{"visible": visible}, {"title.text": title}],
            )
        )
        if k == 0:
            for trace, shown in zip(fig.data, visible, strict=True):
                trace.visible = shown
            fig.update_layout(title=dict(text=title, font=dict(size=14)))
    fig.update_layout(
        sliders=[
            dict(
                steps=steps,
                active=0,
                x=0.08,
                len=0.84,
                pad=dict(t=10),
                currentvalue=dict(visible=False),
                bgcolor="rgba(128, 128, 128, 0.25)",
                bordercolor=GRID,
                tickcolor=GRID,
            )
        ],
        height=fig.layout.height + 70,
    )


def ohms(Z: complex) -> str:
    """Format an impedance in ohms, such as 25 + j50 Ω."""
    if abs(Z.imag) < 0.05:
        return f"{Z.real:.3g} Ω"
    return f"{Z.real:.3g} {'+' if Z.imag > 0 else '−'} j{abs(Z.imag):.3g} Ω"


loads = [25 + 50j, 100 - 50j, 50 + 0j, 10 + 0j, 50 - 100j]  # ohms
fig = smith_figure()
titles = []
for Z in loads:
    z = Z / Z0
    add_points(fig, resistance_circle(z.real), mode="lines", line=dict(color=TEAL))
    add_points(fig, reactance_arc(z.imag), mode="lines", line=dict(color=ORANGE))
    add_points(fig, z, marker=dict(size=12, color=PURPLE))
    titles.append(
        f"{ohms(Z)} is z = {z.real:g} {'+' if z.imag >= 0 else '−'} j{abs(z.imag):g}:"
        f" the r = {z.real:g} circle and the x = {z.imag:g} arc"
    )
add_slider(fig, [ohms(Z) for Z in loads], titles, static=0, per_step=3)
fig
```

## What a Smith chart is used for

The chart has three everyday jobs: judging a match, following an impedance along a cable, and designing a matching network. Vector network analyzers also draw their measurements on it.[^caspers][^keysight-vna]

### Judging a match

Every point at the same distance from the center has the same |Γ|, so it has the same return loss and the same VSWR. A circle around the center is called a constant-VSWR circle, and a specification such as "VSWR below 2" is a circle that the load has to stay inside.[^caspers][^mw101-smith]

```{code-cell} ipython3
vswr = np.array([1.0, 1.2, 1.5, 2.0, 3.0, 5.0, 10.0])
mag = (vswr - 1) / (vswr + 1)  # the VSWR formula, solved for |Γ|
with np.errstate(divide="ignore"):
    return_loss = -20 * np.log10(mag)
pd.DataFrame(
    {
        "VSWR": vswr,
        "|Γ|": mag.round(3),
        "Return loss (dB)": return_loss.round(1),
        "Power reflected (%)": (100 * mag**2).round(1),
        "Power delivered (%)": (100 * (1 - mag**2)).round(1),
    }
).set_index("VSWR")
```

A VSWR of 2 reflects 11% of the power, and a VSWR of 1.5 reflects 4%. A perfect match has a VSWR of 1 and a return loss of infinity, which is why a higher return loss is better.

### Following an impedance along a cable

The impedance you measure at the near end of a cable isn't the impedance of the load at the far end, unless the load is matched. Along a lossless line, |Γ| stays the same and its angle turns, so the point moves around a circle centered on the chart. Moving away from the load, toward the source, turns it clockwise. Half a wavelength of line is one full turn, which brings the impedance back to where it started.[^uiuc-sc][^mit-fields]

A quarter wavelength is half a turn, which lands on the opposite side of the center. The point there is 1/z, so a quarter-wave line turns a low impedance into a high one, and a capacitive load into an inductive one.[^caspers][^mit-fields]

Drag the slider to add 50 Ω line in front of a 20 − j10 Ω load:

```{code-cell} ipython3
:tags: [hide-input]

z_load = (20 - 10j) / Z0
g_load = reflection(z_load)
lengths = np.arange(0, 0.5001, 0.025)  # in wavelengths

fig = smith_figure()
turn = np.exp(1j * np.linspace(0, 2 * np.pi, 181))
add_points(  # the circle of constant |Γ| that the point moves around
    fig,
    impedance(abs(g_load) * turn),
    mode="lines",
    line=dict(color=GRID, dash="dot"),
)
add_points(
    fig,
    z_load,
    mode="markers+text",
    text=["Load"],
    textposition="bottom center",
    marker=dict(size=10, color=TEAL),
)
titles = []
for length in lengths:
    # Toward the source, Γ turns clockwise by 4π radians per wavelength
    path = g_load * np.exp(-4j * np.pi * np.linspace(0, length, 91))
    add_points(fig, impedance(path), mode="lines", line=dict(color=PURPLE, width=3))
    add_points(fig, impedance(path[-1]), marker=dict(size=12, color=PURPLE))
    Z_in = impedance(path[-1]) * Z0
    titles.append(f"{length:.3f} wavelengths of line: the input reads {ohms(Z_in)}")
add_slider(
    fig, [f"{length:.3f}" for length in lengths], titles, static=2, per_step=2
)
fig
```

At 0.25 wavelengths, the input reads 100 + j50 Ω. That's 1/z for this load: 1/(0.4 − j0.2) = 2 + j1.

### Designing a matching network

A matching network is a few inductors and capacitors between the line and the load, chosen to move the load's point to the center of the chart. Each part moves the point along a known curve:[^caspers][^steer-smith]

- A part **in series** adds reactance and leaves resistance alone, so the point slides along its resistance circle. An inductor moves it clockwise, toward the top. A capacitor moves it counterclockwise, toward the bottom.
- A part **in parallel**, also called shunt, adds susceptance and leaves conductance alone. Admittance, y = 1/z = g + jb, is what adds for parts in parallel. Its real part g is the conductance, and its imaginary part b is the susceptance. The point slides along a circle of constant conductance, which is a resistance circle turned half a turn about the center. A shunt capacitor moves it clockwise, and a shunt inductor counterclockwise.

Two parts can match a load at one frequency. The two-part network is called an L network. It has more than one layout, and which one works depends on the load.[^steer-l][^ti-antenna]

Take a 2.45 GHz antenna that measures 20 − j10 Ω, so z = 0.4 − j0.2. The plan is to slide along the r = 0.4 circle until the point reaches the conductance circle that passes through the center, g = 1, then follow that circle to the center.

Try it by hand first. This is the same antenna, with a coil and a capacitor between it and the cable. Move the sliders to bring the dot to the center of the chart, and watch the echo shrink. The dotted circle is g = 1:

```{raw} html
<div class="smith-lab" data-smith-exhibit="match" hidden></div>
<noscript><p><em>This interactive drawing needs JavaScript.</em></p></noscript>
```

The coil alone can't reach the center, and neither can the capacitor. The coil has to bring the dot onto the dotted circle first, and then the capacitor carries it along that circle to the center.

The values can also be calculated. A point r + jx is on the g = 1 circle when x² = r(1 − r):

```{code-cell} ipython3
f0 = 2.45e9  # Hz
w0 = 2 * np.pi * f0
z_load = (20 - 10j) / Z0

r = z_load.real
x_target = np.sqrt(r * (1 - r))  # where the r circle crosses the g = 1 circle
x_series = x_target - z_load.imag  # reactance the series part has to add
b_shunt = x_target / r  # susceptance the shunt part has to add

L = x_series * Z0 / w0  # an inductor's reactance is ωL
C = b_shunt / Z0 / w0  # a capacitor's susceptance is ωC
print(f"Series inductor: {L * 1e9:.2f} nH ({x_series * Z0:.1f} Ω)")
print(f"Shunt capacitor: {C * 1e12:.2f} pF")

z_after_series = z_load + 1j * x_series
z_matched = 1 / (1 / z_after_series + 1j * b_shunt)
print(f"After the inductor: {ohms(z_after_series * Z0)}")
print(f"After the capacitor: {ohms(z_matched * Z0)}")
```

The same path, one part at a time, with the values read off the chart:

```{code-cell} ipython3
:tags: [hide-input]

fig = smith_figure()
add_points(  # the g = 1 circle: every admittance 1 + jb
    fig,
    1 / resistance_circle(1),
    mode="lines",
    line=dict(color=GRID, dash="dot"),
)
series_path = z_load.real + 1j * np.linspace(z_load.imag, x_target, 60)
shunt_path = 1 / (1 / z_after_series + 1j * np.linspace(0, b_shunt, 60))
stages = [
    ("Antenna", np.array([z_load]), TEAL, "bottom center"),
    (f"Series {L * 1e9:.2f} nH", series_path, PURPLE, "top center"),
    (f"Shunt {C * 1e12:.2f} pF", shunt_path, ORANGE, "top right"),
]
titles = []
for name, path, color, position in stages:
    add_points(fig, path, mode="lines", line=dict(color=color, width=3))
    add_points(
        fig,
        path[-1],
        mode="markers+text",
        text=[name],
        textposition=position,
        marker=dict(size=12, color=color),
    )
    titles.append(f"{name}: the line sees {ohms(path[-1] * Z0)}")
add_slider(
    fig,
    ["Antenna alone", "Add the inductor", "Add the capacitor"],
    titles,
    static=1,
    per_step=2,
    cumulative=True,
)
fig
```

A 2.24 nH inductor in series, then a 1.59 pF capacitor in parallel, bring the antenna to 50 Ω.

### Reading a frequency sweep

An inductor's reactance rises with frequency, and a capacitor's falls, so a load's impedance is a different point at each frequency. The match above holds at 2.45 GHz, and gets worse on either side. A {gloss}`vector network analyzer` (VNA) measures this. It sends a sine wave into the device, compares the reflected wave with the incident one, and repeats across a {gloss}`sweep` of frequencies. For a device with one port, the result is called S11, and it's the reflection coefficient at each frequency. A VNA can draw S11 on a Smith chart, where the sweep is a curve.[^keysight-vna]

A [spectrum](../frequency-domain.md) and a Smith chart both describe frequency, but they answer different questions. A spectrum shows how much of a signal is at each frequency. A Smith chart shows how a device responds at each frequency.

This simulates the antenna as a resistor, an inductor and a capacitor in series, chosen to give 20 − j10 Ω at 2.45 GHz, and sweeps it from 2.0 GHz to 2.9 GHz with and without the matching network:

```{code-cell} ipython3
f = np.linspace(2.0e9, 2.9e9, 181)  # Hz, in 5 MHz steps
w = 2 * np.pi * f

# The antenna: 20 Ω, 5 nH and a capacitor in series, which give 20 − j10 Ω at f0
L_ant = 5e-9
C_ant = 1 / (w0 * (w0 * L_ant + 10))
z_antenna = (20 + 1j * w * L_ant + 1 / (1j * w * C_ant)) / Z0

# The matching network at each frequency: the series inductor, then the shunt capacitor
z_matched = 1 / (1 / (z_antenna + 1j * w * L / Z0) + 1j * w * C * Z0)


def return_loss_db(z):
    """Return the return loss, in dB, of a normalized impedance."""
    return -20 * np.log10(np.abs(reflection(z)))


good = f[return_loss_db(z_matched) > 10]  # a VSWR below about 2
print(f"Antenna alone at 2.45 GHz: {return_loss_db(z_antenna[f == f0])[0]:.1f} dB")
print(
    f"Matched, return loss above 10 dB: {good[0] / 1e9:.3f} to {good[-1] / 1e9:.3f} GHz"
)
```

```{code-cell} ipython3
:tags: [hide-input]

# A Smith chart on the left, and return loss against frequency on the right
fig = smith_figure(
    smith_domain=dict(x=[0, 0.46]),
    xaxis=dict(domain=[0.58, 1], title="Frequency (GHz)"),
    yaxis=dict(title="Return loss (dB)", range=[40, 0]),  # a deeper dip is better
    height=440,
    showlegend=True,
)
sweep_hover = "%{text:.3f} GHz<br>" + HOVER
for name, z, color in [
    ("Antenna alone", z_antenna, TEAL),
    ("With the matching network", z_matched, ORANGE),
]:
    fig.add_scattersmith(
        real=z.real,
        imag=z.imag,
        customdata=readout(z),
        text=f / 1e9,
        hovertemplate=sweep_hover,
        mode="lines",
        line=dict(color=color),
        name=name,
        legendgroup=name,
    )
    at_f0 = z[f == f0]
    fig.add_scattersmith(  # a dot at 2.45 GHz
        real=at_f0.real,
        imag=at_f0.imag,
        customdata=readout(at_f0),
        text=[f0 / 1e9],
        hovertemplate=sweep_hover,
        mode="markers",
        marker=dict(size=10, color=color),
        legendgroup=name,
        showlegend=False,
    )
    fig.add_scatter(
        x=f / 1e9,
        y=return_loss_db(z),
        mode="lines",
        line=dict(color=color),
        legendgroup=name,
        showlegend=False,
        hovertemplate="%{x:.3f} GHz<br>Return loss %{y:.1f} dB<extra></extra>",
    )
fig
```

On the Smith chart, the antenna alone follows its r = 0.4 circle, from capacitive to inductive, because only its reactance changes with frequency. It never comes near the center. With the matching network, the curve passes through the center at 2.45 GHz. On the right, the same data as return loss against frequency shows the band where the match holds: return loss stays above 10 dB from 2.29 GHz to 2.605 GHz.

The Smith chart has other uses in RF design. Amplifier designers plot stability circles on it, for example.[^steer-stability]

## Plot a Smith chart in Python

Plotly draws Smith charts with its `Scattersmith` trace, which takes the real and imaginary parts of the normalized impedance:[^plotly-smith]

```{code-cell} ipython3
fig = go.Figure(
    go.Scattersmith(real=[0.5, 1, 2], imag=[1, 0, -1], mode="markers+lines")
)
fig.update_layout(smith_bgcolor="rgba(0, 0, 0, 0)", height=400)
fig
```

A VNA saves a sweep as a Touchstone file, a text format for S-parameters against frequency. A one-port file ends in `.s1p`.[^touchstone] [scikit-rf](https://scikit-rf.org) reads Touchstone files into a `Network`, whose `s` attribute holds the S-parameters and `z0` the reference impedance.[^skrf-network] This writes the matched antenna's sweep to a Touchstone file, as a VNA would, and reads it back:

```{code-cell} ipython3
import tempfile
from pathlib import Path

import skrf as rf

folder = Path(tempfile.mkdtemp())
measured = rf.Network(
    frequency=rf.Frequency.from_f(f, unit="hz"),
    s=reflection(z_matched).reshape(-1, 1, 1),  # one port: S11 only
    z0=Z0,
)
measured.write_touchstone("antenna", dir=folder)  # writes antenna.s1p

antenna = rf.Network(str(folder / "antenna.s1p"))
s11 = antenna.s[:, 0, 0]
z = impedance(s11)  # normalized to the file's reference impedance
print(f"{antenna.f.size} points, {antenna.f[0] / 1e9} to {antenna.f[-1] / 1e9} GHz")
print(f"Reference impedance: {antenna.z0[0, 0].real:g} Ω")
```

The [W-band radios](rf-radio-field-test.md) notebook goes further with scikit-rf: it builds the Touchstone files for a radio's filters, amplifier, antenna and coupler.

## Put a Smith chart in a Nominal workbook

To keep a sweep with the antenna it came from, upload it to Nominal as channels on the antenna's asset. Nominal stores each channel against time, so give each point of the sweep the time the VNA measured it. Nominal's Smith chart reads normalized impedance, so store its real and imaginary parts as two channels:[^nominal-plotly]

```{code-cell} ipython3
start = pd.Timestamp("2026-01-01T12:00:00Z")  # when the sweep started
dwell = pd.Timedelta(milliseconds=1)  # the time the VNA spent on each point
sweep = pd.DataFrame(
    {
        "frequency": antenna.f,  # Hz
        "z_real": z.real,
        "z_imag": z.imag,
        "return_loss": return_loss_db(z),  # dB
    },
    index=pd.Index(start + dwell * np.arange(antenna.f.size), name="time"),
)
sweep.head(3)
```

This uploads the sweep with the [Nominal Python Client](https://dev.nominal.io/python/), and creates a workbook for it. It needs a `default` profile, which [Running the notebooks](../notebooks/running.md) covers:

```python
from nominal.core import NominalClient
from nominal.thirdparty.pandas import upload_dataframe_to_dataset

client = NominalClient.from_profile("default")

# The asset is the antenna, and the dataset holds its VNA sweeps
asset = client.create_asset(
    "Wi-Fi antenna 001",
    description="2.45 GHz antenna with its matching network",
    labels=["antenna"],
)
dataset = asset.get_or_create_dataset("vna", name="Wi-Fi antenna 001 VNA sweep")
upload_dataframe_to_dataset(dataset, sweep, "time", "iso_8601")

# A workbook on the asset, ready for its first panel
workbook = asset.create_workbook(title="Wi-Fi antenna 001 match")
print(workbook.nominal_url)
```

The workbook opens with no panels. To add the Smith chart:

1. Open the URL that the code prints.
2. Add a panel, and select **Plotly**.
3. Choose the **Smith** chart type, and set **Variant** to **From channels**.
4. Set **Real channel** to `z_real`, and **Imaginary channel** to `z_imag`.

Nominal's documentation has the panel's other settings, and says where Plotly panels are available.[^nominal-plotly] You can also ask Nominal's Analyst to add the panel:

```text
add a Plotly Smith chart of z_real and z_imag, and a time series plot of return_loss
```

To make the same workbook for the next antenna, upload its sweep to a `vna` dataset on its own asset, then clone the workbook onto that asset. The clone keeps the panels:

```python
other = client.create_asset("Wi-Fi antenna 002", labels=["antenna"])
# ... upload its sweep to a "vna" dataset, as above ...
copy = workbook.clone(title="Wi-Fi antenna 002 match", assets=[other])
```

## Common questions

**Why is a Smith chart round?** It's a plot of the reflection coefficient. Every impedance with a positive resistance maps to a point inside a circle of radius 1, where |Γ| is at most 1.[^caspers]

**Does a Smith chart only work for 50 Ω?** No. The grid is in normalized impedance, Z/Z0, so one chart serves any reference impedance. Multiply what you read by Z0 to get ohms.[^caspers][^keysight-vna]

**What's the difference between an impedance and an admittance Smith chart?** They're the same chart turned half a turn. The point opposite z, across the center, is y = 1/z, so the admittance grid is the impedance grid rotated by 180°.[^caspers]

**Can a point fall outside the chart?** Yes. An impedance with a negative resistance, such as an active device, falls outside it.[^caspers]

**Who invented the Smith chart?** Phillip H. Smith, an engineer at Bell Telephone Laboratories, published it in *Electronics* in January 1939, and an improved version in January 1944. Mizuhashi Tosaku published a similar chart in Japan in December 1937.[^smith-1939][^smith-1944][^ethw-chart]

**Why is 50 Ω the standard?** For coaxial cable with air between its conductors, 30 Ω carries the most peak power and about 77 Ω has the lowest loss. 50 Ω is a compromise between the two.[^mw101-fifty]

**Is the Smith chart still used?** Yes. Software does the arithmetic now, but most modern VNAs can show impedance on a Smith chart.[^ti-antenna][^keysight-format]

## Further reading

- D. M. Pozar, *Microwave Engineering*, 4th edition, Wiley, 2011, a standard textbook. Section 2.4 covers the Smith chart, and section 5.1 matching with L networks.
- F. Caspers, [RF engineering basic concepts: the Smith chart](https://arxiv.org/abs/1201.4068), a free 22-page introduction from CERN.
- Keysight, [Understanding the Fundamental Principles of Vector Network Analysis](https://www.keysight.com/us/en/assets/7018-06841/application-notes/5965-7707.pdf), on how a VNA measures reflection.
- [Frequency domain](../frequency-domain.md), for spectra, filters and what a frequency sweep can show.
- [W-band radios](rf-radio-field-test.md) and [Plane with an SDR](flight-sdr.md), for RF data in Nominal.

## References

[^caspers]: F. Caspers, ["RF engineering basic concepts: the Smith chart"](https://arxiv.org/abs/1201.4068), CERN, arXiv:1201.4068, 2012, sections 2 to 4 and appendix A. Retrieved 2026-12-02.
[^keysight-vna]: Keysight Technologies, ["Understanding the Fundamental Principles of Vector Network Analysis"](https://www.keysight.com/us/en/assets/7018-06841/application-notes/5965-7707.pdf), application note 5965-7707E, 2020, pages 6 to 15. Retrieved 2026-12-02.
[^keysight-format]: Keysight Technologies, ["Data Format and Scale"](https://helpfiles.keysight.com/csg/e5080b/S1_Settings/Data_Format.htm), E5080B network analyzer help. Retrieved 2026-12-02.
[^uiuc-sc]: L. Waldrop, ["SC intro"](https://courses.grainger.illinois.edu/ECE329/SCintro.pdf), ECE 329 lecture slides, University of Illinois Urbana-Champaign. Retrieved 2026-12-02.
[^uiuc-power]: University of Illinois Urbana-Champaign, ["Smith Chart and impedance matching"](https://courses.grainger.illinois.edu/ece329/sp2021/Lecture_notes/329lect37-L39.pdf), ECE 329 lecture notes, lecture 37, spring 2021, page 1. Retrieved 2026-12-02.
[^mit-fields]: Massachusetts Institute of Technology, ["Reflection coefficient representation of transmission lines"](https://web.mit.edu/6.013_book/www/chapter14/14.6.html), section 14.6 of *Electromagnetic Fields and Energy*. Retrieved 2026-12-02.
[^mw101-smith]: Microwaves101, ["Smith Chart Basics"](https://www.microwaves101.com/encyclopedias/smith-chart-basics). Retrieved 2026-12-02.
[^mw101-fifty]: Microwaves101, ["Why Fifty Ohms?"](https://www.microwaves101.com/encyclopedias/why-fifty-ohms). Retrieved 2026-12-02.
[^steer-smith]: M. Steer, ["Smith Chart"](https://eng.libretexts.org/Bookshelves/Electrical_Engineering/Electronics/Microwave_and_RF_Design_III_-_Networks_(Steer)/03%3A_Chapter_3/3.04%3A_Section_4-), section 3.4 of *Microwave and RF Design III: Networks*, LibreTexts. Retrieved 2026-12-02.
[^steer-l]: M. Steer, ["The L Matching Network"](https://eng.libretexts.org/Bookshelves/Electrical_Engineering/Electronics/Microwave_and_RF_Design_III_-_Networks_(Steer)/06%3A_Chapter_6/6.4%3A_The_L_Matching_Network), section 6.4 of *Microwave and RF Design III: Networks*, LibreTexts. Retrieved 2026-12-02.
[^steer-stability]: M. Steer, ["Amplifier Stability"](https://eng.libretexts.org/Bookshelves/Electrical_Engineering/Electronics/Microwave_and_RF_Design_V:_Amplifiers_and_Oscillators_(Steer)/02:_Linear_Amplifiers/2.06:_Amplifier_Stability), section 2.6 of *Microwave and RF Design V: Amplifiers and Oscillators*, LibreTexts. Retrieved 2026-12-02.
[^ti-antenna]: M. Salov, ["Antenna Impedance Measurement and Matching"](https://www.ti.com/lit/an/swra726/swra726.pdf), Texas Instruments application note SWRA726, March 2022, section 4. Retrieved 2026-12-02.
[^smith-1939]: P. H. Smith, ["Transmission Line Calculator"](https://www.worldradiohistory.com/Archive-Electronics/30s/Electronics-1939-01.pdf), *Electronics*, January 1939, pages 29 to 31. Retrieved 2026-12-02.
[^smith-1944]: P. H. Smith, ["An Improved Transmission Line Calculator"](https://www.worldradiohistory.com/Archive-Electronics/40s/Electronics-1944-01.pdf), *Electronics*, January 1944, page 130. Retrieved 2026-12-02.
[^ethw-smith]: Engineering and Technology History Wiki, ["Oral-History: Philip H. Smith"](https://ethw.org/Oral-History:Philip_H._Smith), interviewed by F. A. Polkinghorn, 1973. Retrieved 2026-12-02.
[^ethw-chart]: Engineering and Technology History Wiki, ["Smith Chart"](https://ethw.org/Smith_Chart). Retrieved 2026-12-02.
[^plotly-smith]: Plotly, ["Smith Charts in Python"](https://plotly.com/python/smith-charts/) and ["Scattersmith traces in Python"](https://plotly.com/python/reference/scattersmith/), Plotly Python documentation. Retrieved 2026-12-02.
[^touchstone]: IBIS Open Forum, [*Touchstone File Format Specification*](https://www.ibis.org/touchstone_ver2.1/touchstone_ver2_1.pdf), version 2.1, ratified 2024-01-26. Retrieved 2026-12-02.
[^skrf-network]: scikit-rf, ["skrf.network.Network"](https://scikit-rf.readthedocs.io/en/latest/skrf/generated/skrf.network.Network.html) and ["Networks"](https://scikit-rf.readthedocs.io/en/latest/tutorials/Networks.html), scikit-rf documentation. Retrieved 2026-12-02.
[^nominal-plotly]: Nominal, ["Plotly panels"](https://docs.nominal.io/core/documentation/platform/workbooks/plotly-panels), Nominal documentation, which needs a Nominal sign-in. Retrieved 2026-12-02.
