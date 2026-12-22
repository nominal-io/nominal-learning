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

```{youtube-short} EJou7fMLhts
:title: Smith charts, explained
:length: 1:43
:uploaded: 2026-12-10T11:13:33-08:00
:description: What a Smith chart shows, and how engineers use it to get more of a radio's signal into its antenna.
```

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

The curves drawn on the chart are labels. Each curve is marked with a number, and the numbers tell you which load each dot stands for. With them you can find a load on the chart, or read one off it.

The numbers aren't in ohms. Every impedance is first divided by the cable's impedance, Z0. On a 50 Ω cable, a 50 Ω load becomes 1 and a 25 Ω load becomes 0.5. That way one chart works for any cable. The divided value is called the normalized impedance. It's written in lower case, z, with r for its resistance part and x for its reactance part:[^caspers][^keysight-vna]

```text
z = Z / Z0 = r + jx
Γ = (z − 1) / (z + 1)
z = (1 + Γ) / (1 − Γ)
```

The chart has two kinds of curve:[^keysight-vna][^uiuc-sc]

- **Resistance circles.** Every dot on one of these circles has the same resistance, r. The circles all touch at the right edge. Their numbers run along the horizontal line through the middle.
- **Reactance arcs.** Every dot on one of these arcs has the same reactance, x. The arcs fan out from the right edge. Their numbers run around the outside. Arcs in the top half are positive, which is coil-like. Arcs in the bottom half are negative, which is capacitor-like.

Hover anywhere on this chart to read the load at that spot in ohms, with the size of its echo:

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
| Center | z = 1, so Z = Z0 | A perfect match: no echo |
| Left end of the middle line | z = 0 | A short circuit: everything bounces back, flipped over (Γ = −1) |
| Right end of the middle line | z = ∞ | An open circuit, with nothing connected: everything bounces back (Γ = +1) |
| Middle line | x = 0 | A plain resistance |
| Top half | x > 0 | Coil-like, which engineers call inductive |
| Bottom half | x < 0 | Capacitor-like, which engineers call capacitive |
| Outside edge | r = 0 | No resistance at all: everything bounces back |

## How to read a Smith chart

To place a load on the chart by hand:[^uiuc-sc]

1. Divide it by the cable's impedance. On a 50 Ω cable, 25 + j50 Ω becomes 0.5 + j1.
2. Find the resistance circle for the first number. Here that's the circle that crosses the middle line at 0.5.
3. Find the reactance arc for the second number. Here that's the arc that ends at 1 on the outside edge, in the top half.
4. Put a dot where the circle and the arc cross.

To read a dot, go the other way: read the two numbers off its circle and its arc, then multiply by the cable's impedance. The size of the echo is how far the dot is from the center. Halfway from the center to the edge is |Γ| = 0.5.[^caspers]

Drag the slider to place five loads. Each step lights up the load's resistance circle and its reactance arc:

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

Engineers use the chart for three everyday jobs: judging how good a match is, working out what a length of cable does, and designing a fix for a poor match. Test instruments also draw their measurements on it.[^caspers][^keysight-vna]

### Judging a match

Every dot at the same distance from the center has an echo of the same size. So a rule such as "no more than 11% of the power may bounce back" is a circle around the center, and the dot has to stay inside it. Datasheets usually give that rule as a VSWR or a return loss, which are other ways of stating the echo's size. This table converts between them:[^caspers][^mw101-smith]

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

A VSWR of 2 means 11% of the power bounces back, and a VSWR of 1.5 means 4%. A perfect match has a VSWR of 1. Return loss runs the other way: a bigger number means a smaller echo.

### Following an impedance along a cable

Adding cable in front of a load doesn't change how big the echo is. It changes when the echo arrives. On the chart, the dot keeps its distance from the center and swings around it, clockwise as the cable gets longer. This assumes a cable that loses none of the signal along the way.[^uiuc-sc][^mit-fields]

A wave repeats along the cable, and the distance from one repeat to the next is its wavelength. Half a wavelength of cable takes the dot once around the chart, back to where it started.[^uiuc-sc][^mit-fields]

A quarter of a wavelength takes the dot halfway around, to the opposite side of the center. That flips the load: a low impedance looks like a high one, and a capacitor-like load looks coil-like. So what you measure at your end of a cable isn't the load at the far end, unless the load is matched.[^caspers][^mit-fields]

Drag the slider to add 50 Ω cable in front of a 20 − j10 Ω load:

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

At a quarter of a wavelength, 0.25 on the slider, the 20 − j10 Ω load reads as 100 + j50 Ω. In normalized numbers, that's 1 divided by the load: 1/(0.4 − j0.2) = 2 + j1.

### Designing a matching network

To fix a poor match, engineers add a few small parts between the cable and the load: coils, which they call inductors, and capacitors. Together the parts are called a matching network. The goal is to move the dot to the center of the chart. Each part moves the dot along a known curve:[^caspers][^steer-smith]

- A part **in line** with the signal, which is called in series, slides the dot along its resistance circle. A coil moves it clockwise, toward the top. A capacitor moves it counterclockwise, toward the bottom.
- A part **across** the signal, from the wire to ground, is called in parallel, or shunt. It slides the dot along a second set of circles: the resistance circles, turned half a turn around the center. A capacitor moves it clockwise, and a coil counterclockwise.

Two parts can match a load at one frequency. A two-part network is called an L network. It has more than one layout, and which one works depends on the load.[^steer-l][^ti-antenna]

Take an antenna that measures 20 − j10 Ω at 2.45 GHz. On a 50 Ω cable, that's 0.4 − j0.2. One of the turned circles passes through the center of the chart. The plan is to slide the dot along its resistance circle with a coil until it reaches that circle, then follow that circle to the center with a capacitor.

Try it by hand first. This is the same antenna, with a coil and a capacitor between it and the cable. Move the sliders to bring the dot to the center of the chart, and watch the echo shrink. The dotted circle is the one that passes through the center:

```{raw} html
<div class="smith-lab" data-smith-exhibit="match" hidden></div>
<noscript><p><em>This interactive drawing needs JavaScript.</em></p></noscript>
```

The coil alone can't reach the center, and neither can the capacitor. The coil has to bring the dot onto the dotted circle first, and then the capacitor carries it along that circle to the center.

The values can also be calculated. Coils are measured in nanohenries (nH), and capacitors in picofarads (pF). Engineers call the dotted circle g = 1, and a dot at r + jx is on it when x² = r(1 − r):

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

The same path on a Plotly chart, one part at a time:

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

A 2.24 nH coil in line, then a 1.59 pF capacitor to ground, bring the antenna to 50 Ω.

### Reading a frequency sweep

Coils and capacitors behave differently at different frequencies. A coil pushes back harder as the frequency rises, and a capacitor pushes back less. So a load is a different dot at each frequency, and the match above only holds near 2.45 GHz.

An instrument called a {gloss}`vector network analyzer` (VNA) measures this. It sends a pure tone into the device, compares the echo with what it sent, and repeats at one frequency after another. Stepping through frequencies like this is called a {gloss}`sweep`. The echoes it records are called S11: the reflection coefficient at each frequency. On a Smith chart, a sweep is a curve.[^keysight-vna]

A [spectrum](../frequency-domain.md) and a Smith chart both have to do with frequency, but they answer different questions. A spectrum shows how much of a signal is at each frequency. A Smith chart shows how a device responds at each frequency.

This simulates the antenna as a resistor, a coil and a capacitor in a row, chosen to give 20 − j10 Ω at 2.45 GHz. It sweeps from 2.0 GHz to 2.9 GHz, with and without the matching parts:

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

On the Smith chart, the antenna on its own stays on one resistance circle. It moves from capacitor-like to coil-like as the frequency rises, and never comes near the center. With the matching parts, the curve passes through the center at 2.45 GHz.

The plot on the right shows the same sweep as return loss, where a deeper dip is a smaller echo. From 2.29 GHz to 2.605 GHz the return loss is above 10 dB, which means less than a tenth of the power bounces back.

The chart has other uses too. Amplifier designers draw stability circles on it, for example.[^steer-stability]

## Plot a Smith chart in Python

Plotly, a charting library for Python, draws Smith charts with its `Scattersmith` trace. Give it the two parts of each normalized impedance:[^plotly-smith]

```{code-cell} ipython3
fig = go.Figure(
    go.Scattersmith(real=[0.5, 1, 2], imag=[1, 0, -1], mode="markers+lines")
)
fig.update_layout(smith_bgcolor="rgba(0, 0, 0, 0)", height=400)
fig
```

A VNA saves a sweep as a Touchstone file, a text file that lists the measurement at each frequency. A file for a device with one connector ends in `.s1p`.[^touchstone] The Python library [scikit-rf](https://scikit-rf.org) reads Touchstone files into a `Network`. Its `s` holds the measurements, and its `z0` holds the impedance they were measured against.[^skrf-network] This writes the matched antenna's sweep to a Touchstone file, as a VNA would, and reads it back:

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

This uploads the sweep with the [Nominal Python Client](https://docs.nominal.io/python/), and creates a workbook for it. It needs a `default` profile, which [Running the notebooks](../notebooks/running.md) covers:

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

## Questions

### Why is a Smith chart round?

It's a map of the echo. For any load with a positive resistance, the echo is never bigger than the signal that was sent, so every dot falls inside a circle.[^caspers]

### Does a Smith chart only work for 50 Ω?

No. The numbers on the chart are impedance divided by the cable's impedance, so one chart serves any cable. Multiply what you read by the cable's impedance to get ohms.[^caspers][^keysight-vna]

### What's the difference between an impedance and an admittance Smith chart?

Admittance is 1 divided by impedance. The dot opposite a load, across the center, is 1 divided by that load, so an admittance chart is the same chart turned half a turn.[^caspers]

### Can a dot fall outside the chart?

Yes. A load with a negative resistance, such as an amplifier circuit, falls outside it.[^caspers]

### Who invented the Smith chart?

Phillip H. Smith, an engineer at Bell Telephone Laboratories, published it in *Electronics* in January 1939, and an improved version in January 1944. Mizuhashi Tosaku published a similar chart in Japan in December 1937.[^smith-1939][^smith-1944][^ethw-chart]

### Why is 50 Ω the standard?

For coaxial cable with air between its conductors, 30 Ω carries the most peak power and about 77 Ω has the lowest loss. 50 Ω is a compromise between the two.[^mw101-fifty]

### Is the Smith chart still used?

Yes. Software does the arithmetic now, but most modern VNAs can show impedance on a Smith chart.[^ti-antenna][^keysight-format]

## Further reading

- D. M. Pozar, *Microwave Engineering*, 4th edition, Wiley, 2011, a standard textbook. Section 2.4 covers the Smith chart, and section 5.1 matching with L networks.
- F. Caspers, [RF engineering basic concepts: the Smith chart](https://arxiv.org/abs/1201.4068), a free 22-page introduction from CERN.
- Keysight, [Understanding the Fundamental Principles of Vector Network Analysis](https://www.keysight.com/us/en/assets/7018-06841/application-notes/5965-7707.pdf), on how a VNA measures reflection.
- [Frequency domain](../frequency-domain.md), for spectra, filters and what a frequency sweep can show.
- [W-band radios](rf-radio-field-test.md) and [Plane with an SDR](flight-sdr.md), for RF data in Nominal.
- [What is a carpet plot?](../flight-test/carpet-plot.md), for another chart that turns two numbers into a place on a page.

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
