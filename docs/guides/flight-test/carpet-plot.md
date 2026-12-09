---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# What is a carpet plot, and how do you read one?

{.lead}
An airplane's drag depends on two things at once: how fast it's flying, and how heavy it is. A carpet plot is a chart that shows both on one page. It's a grid of crossing lines, like the threads of a carpet. One set of lines is for speed, and the other is for weight. Find your speed line and your weight line, and the place where they cross is your answer.[^wiki-carpet]

Every chart on this page moves: hover to read values, drag the sliders, and press **Play** on the animations. {download}`Download this page as a notebook <carpet-plot.md>` to run its code in JupyterLab. [Running the notebooks](../notebooks/running.md) explains how to set it up.

```{figure} images/helios-above-clouds.jpg
:alt: A very long, thin flying wing with a row of small propellers, seen from above against a layer of cloud

NASA's solar-powered Helios, a real airplane whose weight and altitude decided whether it could fly at all. This page draws its carpet plot [further down](#a-real-carpet-nasas-solar-airplane). Photo: NASA/Carla Thomas.[^nasa-helios-photos]
```

## Why airplanes need a chart with two inputs

Ask how much thrust an airplane needs to hold 70 metres per second, and the honest answer is another question: how heavy is it today? A full airplane needs more lift than an empty one, and making more lift costs more drag. So drag has two inputs: speed and weight.

An ordinary chart has room for one input, along the bottom. This page builds the chart that has room for two.

The example is a small airplane, about the size of a Cessna 172. More 172s have been built than any other aircraft.[^wiki-172] The example's wing area, 16.2 square metres, is a 172's, and its masses, 800 to 1,200 kg, sit around a 172's full weight of 1,111 kg.[^wiki-172] The numbers that set the example's drag are made up for this page, so don't use its results for a real airplane.

### The three rules behind the numbers

Three rules from NASA's Beginner's Guide to Aeronautics turn a speed and a weight into a drag:

- **Lift.** $L = C_L \, q \, S$. Here $q = \rho V^2 / 2$ is the dynamic pressure, which grows with the air's density $\rho$ and with the square of the airspeed $V$. $S$ is the wing's area. $C_L$ is the lift coefficient, a number for how much lift the wing is making for its size and speed.[^nasa-lift][^nasa-q]
- **Drag.** $D = C_D \, q \, S$, the same rule with a drag coefficient, $C_D$.[^nasa-drag]
- **Drag coefficient.** $C_D = C_{D0} + C_L^2 / (\pi \, AR \, e)$. The first part, $C_{D0}$, is the drag the airplane has when it makes no lift. The second part is the extra drag that comes with making lift. $AR$ and $e$ are two numbers that describe the wing: its aspect ratio and its efficiency factor.[^nasa-induced]

In steady, level flight the lift equals the airplane's weight. So the recipe is: pick a speed and a mass, use the first rule to find $C_L$, the third to find $C_D$, and the second to find the drag. The air's density comes from NASA's model of the lower atmosphere.[^nasa-atmosphere]

```{code-cell} ipython3
---
mystnb:
  code_prompt_hide: Hide the code
  code_prompt_show: 'Show the code: the airplane''s numbers, the air''s density, and
    a function that turns a speed and a mass into a drag'
tags: [hide-input]
---
import json

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from IPython.display import HTML, display
from learning.style import COLORS, set_plotly_style
from plotly.subplots import make_subplots

set_plotly_style()  # plots that suit the page in its light and dark themes
TEAL, PURPLE, ORANGE, BLUE, PINK = COLORS[:5]
GRID = "rgba(128, 128, 128, 0.35)"

G = 9.81  # m/s², the acceleration of gravity
S = 16.2  # m², wing area
AR = 7.5  # aspect ratio
E = 0.8  # efficiency factor
CD0 = 0.03  # drag coefficient at zero lift


def density(altitude):
    """Return the air's density in kg/m³ at an altitude in metres, from NASA's three-layer model."""
    h = np.asarray(altitude, dtype=float)
    low, high = h < 11_000, h > 25_000
    celsius = np.where(
        low, 15.04 - 0.00649 * h, np.where(high, -131.21 + 0.00299 * h, -56.46)
    )
    kelvin = celsius + 273.1
    pressure = np.where(  # kPa
        low,
        101.29 * (kelvin / 288.08) ** 5.256,
        np.where(
            high,
            2.488 * (kelvin / 216.6) ** -11.388,
            22.65 * np.exp(1.73 - 0.000157 * h),
        ),
    )
    return pressure / (0.2869 * kelvin)


def drag(airspeed, mass, altitude=0.0):
    """Return the drag in newtons, in level flight at an airspeed in m/s and a mass in kg."""
    q = density(altitude) * airspeed**2 / 2  # dynamic pressure, Pa
    cl = mass * G / (q * S)  # lift equals weight
    cd = CD0 + cl**2 / (np.pi * AR * E)
    return cd * q * S


# A small airplane from the side, nose to the left: fuselage, fin and wing
FUSELAGE = [(-1.0, 0.0), (-0.85, 0.09), (-0.45, 0.17), (-0.2, 0.17), (0.2, 0.1), (1.0, 0.05), (1.0, 0.0), (0.2, -0.08), (-0.6, -0.1), (-0.9, -0.06)]  # fmt: skip
FIN = [(0.72, 0.06), (0.95, 0.42), (1.08, 0.42), (1.0, 0.04)]
WING = [(-0.42, -0.03), (0.02, -0.06), (0.02, -0.02), (-0.42, 0.02)]
# What the page's animations need to draw the airplane and to work out its drag
AIRPLANE = dict(
    g=G,
    wing_area=S,
    aspect_ratio=AR,
    efficiency=E,
    cd0=CD0,
    outline=[FUSELAGE, FIN, WING],
)


def plane_shape(x, y, mass, color=ORANGE, xref="x", yref="y"):
    """Return a layout shape: an airplane beside a point, drawn bigger for a bigger mass."""
    scale = 19 * (mass / 1000) ** 1.5
    path = "".join(
        "M"
        + "L".join(f"{scale * (1.5 - px):.1f},{-scale * py:.1f}" for px, py in part)
        + "Z"
        for part in (FUSELAGE, FIN, WING)
    )
    return dict(
        type="path",
        path=path,
        xref=xref,
        yref=yref,
        xsizemode="pixel",
        ysizemode="pixel",
        xanchor=x,
        yanchor=y,
        fillcolor=color,
        opacity=0.85,
        line=dict(color=color, width=1),
    )


def exhibit(kind, data):
    """Show one of this page's animations. The published page's script draws it from this data."""
    display(
        HTML(
            f'<div class="carpet-lab" data-carpet-exhibit="{kind}" hidden>'
            f'<script type="application/json">{json.dumps(data)}</script></div>'
            '<p class="carpet-lab-fallback">This animation runs on the published page.</p>'
        )
    )


def marker(x, y, color):
    """Return a layout shape: a dot on a carpet, which an animation moves."""
    return dict(
        type="circle",
        xref="x",
        yref="y",
        xsizemode="pixel",
        ysizemode="pixel",
        xanchor=x,
        yanchor=y,
        x0=-8,
        x1=8,
        y0=-8,
        y1=8,
        fillcolor=color,
        line=dict(color=color),
    )


print(f"Sea-level density: {density(0):.3f} kg/m³")
print(f"Drag at 70 m/s and 1,000 kg: {drag(70, 1000):.0f} N")
```

### What an ordinary chart can't show

An ordinary chart puts airspeed along the bottom and drag up the side. Mass has no axis of its own, so each mass gets its own curve: one curve for an 800 kg airplane, one for a 900 kg airplane, and so on.

```{code-cell} ipython3
---
mystnb:
  code_prompt_hide: Hide the code
  code_prompt_show: 'Show the code: work out the drag at every speed and mass, and
    draw one curve for each mass'
tags: [hide-input]
---
speeds = np.arange(50, 91, 5.0)  # m/s
masses = np.arange(800, 1201, 100.0)  # kg
D = drag(speeds[None, :], masses[:, None])  # one row for each mass

fig = go.Figure()
# A shaded band from the lightest airplane's curve up to the heaviest's
fig.add_scatter(x=speeds, y=D[0], mode="lines", line=dict(width=0), hoverinfo="skip")
fig.add_scatter(
    x=speeds,
    y=D[-1],
    mode="lines",
    line=dict(width=0),
    fill="tonexty",
    fillcolor="rgba(128, 128, 128, 0.25)",
    hoverinfo="skip",
)
for mass, row, color in zip(masses, D, COLORS, strict=False):
    fig.add_scatter(
        x=speeds,
        y=row,
        name=f"{mass:,.0f} kg",
        mode="lines+markers",
        line=dict(color=color, width=1.5),
        marker=dict(size=5),
    )
fig.update_layout(
    xaxis=dict(title="Airspeed (m/s)", domain=[0, 0.8]),
    yaxis_title="Drag (N)",
    height=500,
    showlegend=False,
    # A key made of airplanes: bigger means heavier
    shapes=[
        plane_shape(0.83, 0.12 + 0.19 * k, mass, color, "paper", "paper")
        for k, (mass, color) in enumerate(zip(masses, COLORS, strict=False))
    ],
    annotations=[
        dict(
            text=f"{mass:,.0f} kg",
            x=0.91,
            y=0.12 + 0.19 * k,
            xref="paper",
            yref="paper",
            yshift=-20,
            showarrow=False,
            font=dict(color=color),
        )
        for k, (mass, color) in enumerate(zip(masses, COLORS, strict=False))
    ]
    # How far apart the lightest and the heaviest airplanes are, at each end of the chart
    + [
        dict(
            x=speeds[column],
            y=D[edge, column],
            text=f"{D[-1, column] - D[0, column]:.0f} N from lightest to heaviest",
            ax=ax,
            ay=ay,
        )
        for column, edge, ax, ay in ((0, 0, 110, 45), (-1, -1, -100, -40))
    ],
)
fig
```

{.carpet-caption}
**Drag against airspeed, with one curve for each mass.** Each curve ends in an airplane: the bigger the airplane, the heavier it is. The grey band runs from the lightest airplane's curve to the heaviest's, and narrows as the airplanes speed up. Hover over a curve to read its drag.

Airspeed is easy to read from that chart, because airspeed has an axis. Mass is hard. To find the drag of a 950 kg airplane, you have to guess a point between the 900 kg curve and the 1,000 kg curve, and near 90 m/s those two curves almost touch.

## How a carpet plot is built

A carpet plot makes room for mass by sliding each mass's curve sideways.

Start with the animation: five airplanes, from 800 kg to 1,200 kg, flying side by side at one airspeed. Each has a purple dot on its own mass curve in the chart underneath. The chart starts as the finished carpet plot.

The slider under the chart sets how far the mass curves are slid apart. Drag it all the way left, and the carpet squashes back into the ordinary chart above, with the five curves on top of each other. Each step back to the right pushes every curve a little further over than the curve before it, until, at the right-hand end, none of them overlap. The teal lines join the points that share an airspeed.

```{code-cell} ipython3
---
mystnb:
  code_prompt_hide: Hide the code
  code_prompt_show: 'Show the code: slide each mass''s curve sideways, a little more
    at each step of the slider'
tags: [hide-input]
---
SLOPE = 1.5  # how far each mass's curve slides, in steps of the airspeed grid


def cheater_x(airspeed, mass, slope=SLOPE):
    """Return where a point sits on the carpet's horizontal axis, which has no units."""
    return (airspeed - speeds[0]) / 5 + slope * (mass - masses[0]) / 100


def carpet(slope=SLOPE, values=D, **kwargs):
    """Return a carpet trace of `values`, a grid with a row for each mass."""
    return go.Carpet(
        a=speeds,
        b=masses,
        x=cheater_x(speeds[None, :], masses[:, None], slope),
        y=values,
        aaxis=dict(
            title=dict(text="Airspeed (m/s)"),
            color=TEAL,
            gridcolor=TEAL,
            smoothing=0,
            minorgridcount=0,
        ),
        baxis=dict(
            title=dict(text="Mass (kg)"),
            color=ORANGE,
            gridcolor=ORANGE,
            smoothing=0,
            minorgridcount=0,
        ),
        **kwargs,
    )


def add_slider(
    fig,
    labels,
    titles,
    static: int,
    per_step: int,
    prefix: str,
    layouts=None,
    active=0,
):
    """Add a full-width slider that shows `per_step` traces for each step, after `static` traces.

    `prefix` says what the slider changes. `layouts` can give each step its own layout changes.
    `active` is the step the chart starts on.
    """
    steps = []
    for k, (label, title) in enumerate(zip(labels, titles, strict=True)):
        first = static + k * per_step
        visible = [
            i < static or first <= i < first + per_step for i in range(len(fig.data))
        ]
        layout = {"title.text": title, **(layouts[k] if layouts else {})}
        steps.append(
            dict(label=label, method="update", args=[{"visible": visible}, layout])
        )
        if k == active:
            for trace, shown in zip(fig.data, visible, strict=True):
                trace.visible = shown
            fig.update_layout(
                title=dict(text=title, font=dict(size=14)),
                **(layouts[active] if layouts else {}),
            )
    fig.update_layout(
        sliders=[
            dict(
                steps=steps,
                active=active,
                x=0.04,
                len=0.92,
                pad=dict(t=30),
                currentvalue=dict(prefix=prefix, font=dict(size=13)),
                bgcolor="rgba(128, 128, 128, 0.25)",
                bordercolor=GRID,
                tickcolor=GRID,
            )
        ],
        height=fig.layout.height + 100,
    )


LEFT_EDGE = (
    -1.1
)  # the chart's left side, with room for the labels at the carpet's corner
# The bottom axis of a carpet: it has no numbers, and a title that says why
CHEATER_AXIS = dict(
    showticklabels=False,
    showgrid=False,
    range=[LEFT_EDGE, cheater_x(90, 1200) + 0.5],
    title=dict(text="No scale along the bottom: each mass's curve is slid sideways"),
)

# How the animations turn an airspeed and a mass into a place along the bottom axis
CHEATER = dict(v0=float(speeds[0]), dv=5, m0=float(masses[0]), dm=100, slope=SLOPE)

slopes = np.linspace(0, SLOPE, 7)
exhibit(
    "lineup",
    dict(
        title="Five airplanes, one airspeed",
        caption=(
            "Top: five airplanes flying side by side, each with its drag as an arrow pointing backward. "
            "Bottom: the same five airplanes as purple dots on the chart. Press the button, or drag the airspeed slider."
        ),
        airplane=AIRPLANE,
        density=float(density(0)),
        speeds=[float(speeds[0]), float(speeds[-1])],
        masses=masses.tolist(),
        slopes=slopes.tolist(),
        x=CHEATER,
        colors=dict(plane=ORANGE, body=PINK, lift=TEAL),
    ),
)

fig = go.Figure([carpet(slope) for slope in slopes])
fig.update_layout(
    height=440, yaxis=dict(title="Drag (N)", range=[700, 2850]), xaxis=CHEATER_AXIS
)
spread = [f"{slope / SLOPE:.0%}" for slope in slopes]
titles = [
    "The ordinary chart: all five mass curves start at the same place, and overlap"
]
titles += [
    f"The mass curves, slid {share} of the way apart" for share in spread[1:-1]
]
titles += [
    "The carpet plot. Drag the slider left to squash it back into an ordinary chart"
]
layouts = [
    dict(
        # The five dots that the animation moves
        shapes=[
            marker(cheater_x(50, mass, slope), drag(50, mass), PURPLE)
            for mass in masses
        ],
        **{
            "xaxis.title.text": "Airspeed, from 50 m/s on the left to 90 m/s on the right"
            if slope == 0
            else CHEATER_AXIS["title"]["text"]
        },
    )
    for slope in slopes
]
add_slider(
    fig,
    ["Ordinary chart", *spread[1:-1], "Carpet plot"],
    titles,
    static=0,
    per_step=1,
    prefix="How far the mass curves are slid apart: ",
    layouts=layouts,
    active=len(slopes) - 1,  # start on the finished carpet
)
fig
```

{.carpet-caption}
**A carpet plot, and how it's made.** The orange lines are the five mass curves, and the teal lines join points with the same airspeed. The slider sets how far the mass curves are slid apart: the right-hand end is the carpet plot, and the left-hand end is the ordinary chart, with the curves on top of each other. The five purple dots are the airplanes in the animation above.

With the slider at the right-hand end, the chart is a carpet plot. An orange line is one mass. A teal line is one airspeed. Each input has its own set of lines, and the two sets cross in a grid. The five airplanes in the animation share an airspeed, so their five dots lie along a teal line.

The animation splits each drag arrow in two, after the third rule: the drag the airplane has with no lift, and the extra drag that comes with making lift. The first part is the same for all five airplanes. The second part is bigger for a heavier airplane, and it shrinks as the airplanes speed up. That's why the orange lines are far apart on the left of the carpet and close together on the right.

Sliding the curves has a price. Once a curve has moved, a spot along the bottom of the chart no longer means one airspeed. So the bottom axis has no numbers, and engineers call a carpet plot like this one a cheater plot, "for the use of a phantom 'cheater' axis".[^wiki-carpet] The axis up the side is untouched. It still reads drag in newtons.

### A carpet plot is a surface, seen from the side

There is another way to see what the slide does. Drag has two inputs, so its natural shape is a surface in three dimensions: airspeed along one edge of the floor, mass along the other, and drag as the height.

The chart below draws that surface. Look at it from straight in front, along the mass axis, and the five mass curves line up behind each other: that's the ordinary chart. Turn it a little, and each curve moves sideways by an amount that grows with its mass: that's the carpet plot. Drag the slider to turn the surface, or drag the chart to look from anywhere.

```{code-cell} ipython3
---
mystnb:
  code_prompt_hide: Hide the code
  code_prompt_show: 'Show the code: draw the drag as a surface in three dimensions,
    with a slider that turns it'
tags: [hide-input]
---
fig = go.Figure(
    go.Surface(
        x=speeds,
        y=masses,
        z=D,
        opacity=0.3,
        showscale=False,
        colorscale=[[0, PURPLE], [1, PURPLE]],
        hoverinfo="skip",
    )
)
for mass, row in zip(masses, D, strict=True):  # the mass curves
    fig.add_scatter3d(
        x=speeds,
        y=[mass] * speeds.size,
        z=row,
        mode="lines",
        line=dict(color=ORANGE, width=5),
        hovertemplate="%{x:.0f} m/s, %{y:.0f} kg<br>%{z:.0f} N<extra></extra>",
    )
for column, airspeed in enumerate(speeds):  # the airspeed lines
    fig.add_scatter3d(
        x=[airspeed] * masses.size,
        y=masses,
        z=D[:, column],
        mode="lines",
        line=dict(color=TEAL, width=5),
        hoverinfo="skip",
    )


def view(turn, tilt=0.0):
    """Return a camera that looks along the mass axis, turned and tilted by angles in degrees.

    A few degrees of tilt keep the axis labels readable."""
    turn, tilt = np.radians(turn), np.radians(tilt)
    return dict(
        eye=dict(
            x=2 * np.sin(turn) * np.cos(tilt),
            y=-2 * np.cos(turn) * np.cos(tilt),
            z=2 * np.sin(tilt),
        ),
        up=dict(x=0, y=0, z=1),
        projection=dict(type="orthographic"),
    )


views = [
    (
        "Ordinary chart",
        view(0, 4),
        "From straight in front, the mass curves line up behind each other",
    ),
    (
        "10°",
        view(10, 4),
        "Turned 10°: each mass curve has moved a little to the right",
    ),
    (
        "20°",
        view(20, 4),
        "Turned 20°: the heavier the airplane, the further its curve has moved",
    ),
    (
        "Carpet plot",
        view(32, 4),
        "Turned 32°: the carpet plot. Drag the slider left to turn it back",
    ),
    ("From above", view(38, 28), "From above and to one side: the whole surface"),
]
fig.update_layout(
    height=540,
    showlegend=False,
    margin=dict(l=0, r=0, t=40, b=0),
    title=dict(text=views[3][2], font=dict(size=14)),
    scene=dict(
        # No axis titles: seen from the side they overlap, so the units are on the ticks
        xaxis=dict(
            title="",
            ticksuffix=" m/s",
            dtick=10,
            showbackground=False,
            gridcolor=GRID,
        ),
        yaxis=dict(
            title="",
            ticksuffix=" kg",
            showbackground=False,
            gridcolor=GRID,
            nticks=3,
        ),
        zaxis=dict(title="", ticksuffix=" N", showbackground=False, gridcolor=GRID),
        aspectmode="manual",
        aspectratio=dict(x=1.85, y=1.2, z=1.25),
        camera=views[3][1],
    ),
    sliders=[
        dict(
            active=3,
            x=0.04,
            len=0.92,
            pad=dict(t=20),
            currentvalue=dict(
                prefix="Where you're looking from: ", font=dict(size=13)
            ),
            bgcolor="rgba(128, 128, 128, 0.25)",
            bordercolor=GRID,
            tickcolor=GRID,
            steps=[
                dict(
                    label=label,
                    method="relayout",
                    args=[{"scene.camera": camera, "title.text": title}],
                )
                for label, camera, title in views
            ],
        )
    ],
)
fig
```

{.carpet-caption}
**The drag surface in three dimensions.** Orange lines are the five mass curves, and teal lines join points with the same airspeed, as on the carpet. The slider turns the surface, from the ordinary chart's view to the carpet plot's. Drag the chart itself to look from any direction.

So the slide isn't a trick. A carpet plot is the drag surface, seen from the side and turned just far enough that no curve hides another.

How far to slide the curves is the chart maker's choice. A bigger slide opens the carpet wider. It doesn't change any drag you read from the carpet. The usual choice makes "the intersections line up vertically", so the corners of the grid sit on evenly spaced upright lines.[^wiki-carpet]

## How to read a carpet plot

To find the drag at an airspeed and a mass:

1. Find the teal line for the airspeed. If the airspeed is between two teal lines, picture a line between them.
2. Find the orange line for the mass, the same way.
3. Go to the place where your two lines cross.
4. Read straight across to the drag axis on the left.

Set an airspeed and a mass with the sliders below, and the chart does the four steps for you. Or press the button to watch five airplanes looked up in turn. None of the five is on a line of the grid.

The animation draws the drag as an arrow pointing backward, and the thrust that holds the speed as an equal arrow pointing forward. In cruise, "thrust is equal to drag".[^nasa-ld]

```{code-cell} ipython3
---
mystnb:
  code_prompt_hide: Hide the code
  code_prompt_show: 'Show the code: hand the airplane to the animation, and draw the
    carpet with its moving lines'
tags: [hide-input]
---
queries = [(72, 950), (57, 1150), (83, 820), (65, 1050), (78, 1180)]  # (m/s, kg)
airspeed, mass = queries[0]
x, y = cheater_x(airspeed, mass), drag(airspeed, mass)

exhibit(
    "cruise",
    dict(
        title="Look up an airplane's drag",
        caption=(
            "Top: one airplane in level flight, with its drag and the thrust it needs. "
            "Bottom: the same airplane on the carpet, where its airspeed line and its mass line cross."
        ),
        airplane=AIRPLANE,
        density=float(density(0)),
        speeds=[float(speeds[0]), float(speeds[-1])],
        masses=[float(masses[0]), float(masses[-1])],
        queries=queries,
        x=CHEATER,
        colors=dict(plane=ORANGE, drag=PINK, thrust=TEAL),
    ),
)


def carpet_line(airspeeds, line_masses, color):
    """Return a layout shape: a thick line across the carpet, which the animation moves."""
    airspeeds, line_masses = np.broadcast_arrays(airspeeds, line_masses)
    path = "M" + "L".join(
        f"{cheater_x(v, m):.3f},{drag(v, m):.1f}"
        for v, m in zip(airspeeds, line_masses, strict=True)
    )
    return dict(
        type="path", path=path, xref="x", yref="y", line=dict(color=color, width=3)
    )


fig = go.Figure(carpet())
# Invisible points across the carpet, so hovering anywhere shows a readout
fine_v, fine_m = np.meshgrid(np.linspace(50, 90, 41), np.linspace(800, 1200, 41))
fig.add_scattercarpet(
    a=fine_v.ravel(),
    b=fine_m.ravel(),
    mode="markers",
    marker=dict(size=9, opacity=0),
    customdata=drag(fine_v, fine_m).ravel(),
    hovertemplate="%{a:.0f} m/s, %{b:.0f} kg<br>%{customdata:.0f} N<extra></extra>",
)
fig.update_layout(
    height=420,
    hovermode="closest",
    showlegend=False,
    margin=dict(t=20),
    yaxis_title="Drag (N)",
    xaxis=CHEATER_AXIS,
    # The animation moves all of these: the two thick lines, the dotted line and the dot
    shapes=[
        carpet_line(airspeed, np.linspace(800, 1200, 21), TEAL),
        carpet_line(np.linspace(50, 90, 21), mass, ORANGE),
        dict(
            type="line",
            x0=LEFT_EDGE,
            x1=x,
            y0=y,
            y1=y,
            line=dict(color=PURPLE, dash="dot"),
        ),
        marker(x, y, PURPLE),
    ],
    annotations=[
        dict(
            x=LEFT_EDGE + 0.1,
            y=y,
            text=f"Read the drag here: {y:,.0f} N",
            xanchor="left",
            yshift=12,
            showarrow=False,
            font=dict(color=PURPLE),
        ),
        dict(
            x=x,
            y=y,
            text=f"{airspeed} m/s meets {mass:,} kg",
            ax=90,
            ay=55,
            arrowcolor=PURPLE,
            font=dict(color=PURPLE),
        ),
    ],
)
fig
```

{.carpet-caption}
**Reading a carpet plot.** The thick teal line is the airplane's airspeed, and the thick orange line is its mass. The purple dot is where the two cross, and the dotted line carries the answer across to the drag axis. The sliders above the chart move both lines. Hover anywhere on the carpet for a reading.

Reading between the lines of a chart is called interpolation, and it's the job a carpet plot is made for: a carpet plot "can be used to more accurately interpolate data points" than separate curves can.[^wiki-carpet] The code below checks the first of the five airplanes, at 72 m/s and 950 kg, against the three rules. It does with numbers what your eye does on the chart: it takes the four corners of the grid square around the point, and works inward from them.

```{code-cell} ipython3
def read_carpet(airspeed, mass):
    """Interpolate the grid of drag values, first along airspeed and then along mass."""
    along_speed = [np.interp(airspeed, speeds, row) for row in D]
    return np.interp(mass, masses, along_speed)


airspeed, mass = queries[0]
print(f"Read from the grid: {read_carpet(airspeed, mass):.1f} N")
print(f"From the equations: {drag(airspeed, mass):.1f} N")
```

## A real carpet: NASA's solar airplane

Helios was a flying wing with no fuel on board. Solar cells on top of its wing made the electricity for its 14 motors. AeroVironment built it under a NASA program, and on August 13, 2001 it climbed to 96,863 feet (29,524 m), "a world record for sustained horizontal flight by a winged aircraft".[^wiki-helios]

```{figure} images/helios-takeoff.jpg
:alt: A long, thin flying wing with fourteen small propellers, just above a runway beside the sea

Helios moments after takeoff from Kauai, Hawaii, on July 14, 2001, at the start of its first test flight on solar power. Photo: NASA/Nick Galante.[^nasa-helios-photos]
```

Its numbers are unlike an ordinary airplane's:[^wiki-helios]

| | Helios | This page's small airplane |
| --- | --- | --- |
| Wingspan | 75 m, with a wing 2.4 m from front to back | |
| Wing area | 183.6 m² | 16.2 m² |
| Mass | 600 kg empty, up to 929 kg | 800 to 1,200 kg |

Helios had more than eleven times the small airplane's wing, to carry less weight.

An airplane that lives on sunlight has one question to answer: how much power does it take to stay up? The answer depends on two things: how heavy the airplane is, and how high it is flying. That makes it a carpet plot.

Two facts set the power. Power is a force times a speed, so the power for level flight is the drag times the airspeed.[^nasa-power] And the lift rule says that in thinner air, a wing has to move faster to make the same lift. So the higher Helios climbed, the faster it had to fly, and the more power that took.

The code below works the power out. NASA's atmosphere model gives the air's density at each altitude.[^nasa-atmosphere] Two numbers are assumptions made for this page, so treat the results as estimates and not as NASA's figures: a lift coefficient of 1.0, and a lift-to-drag ratio of 20, which is close to the 21 to 1 glide ratio of Pathfinder-Plus, the aircraft that came before Helios.[^wiki-pathfinder]

```{code-cell} ipython3
HELIOS_WING = 183.6  # m², wing area
HELIOS_LIFT_COEFFICIENT = 1.0  # assumed
HELIOS_LIFT_TO_DRAG = (
    20  # assumed: close to the 21 of Pathfinder-Plus, the aircraft before Helios
)
RECORD = 29_524  # m, the altitude Helios reached on August 13, 2001


def helios_airspeed(mass, altitude):
    """Return the airspeed in m/s at which the wing's lift equals the weight."""
    return np.sqrt(
        2 * mass * G / (density(altitude) * HELIOS_WING * HELIOS_LIFT_COEFFICIENT)
    )


def helios_power(mass, altitude):
    """Return the power in kW that level flight takes: drag times airspeed."""
    return mass * G / HELIOS_LIFT_TO_DRAG * helios_airspeed(mass, altitude) / 1000


helios_altitudes = np.arange(0, 30_001, 5_000.0)  # m
helios_masses = np.array(
    [600.0, 710.0, 820.0, 929.0]
)  # kg, from empty to the heaviest it flew
helios_kw = helios_power(helios_masses[:, None], helios_altitudes[None, :])

pd.DataFrame(
    helios_kw,
    index=[f"{mass:.0f} kg" for mass in helios_masses],
    columns=[f"{altitude / 1000:.0f} km" for altitude in helios_altitudes],
).round(1)
```

Each row of that table is one mass, and each column is one altitude: two inputs and one answer. Below, the same table is a carpet, with Helios climbing through it.

The animation draws Helios in three dimensions, with [three.js](https://threejs.org/). Drag the airplane to look at it from any side. The model follows the real airplane: a wing in six sections, an underwing pod at each of the five joints between them, 14 motors, and solar cells "installed on the upper wing surface". In flight the wing bent upward into "a shallow crescent" when seen from the front.[^wiki-helios]

The white streaks are the air going past, at the airplane's true airspeed. Three things in the model are drawn to show an idea, and aren't measured. The wing bows further as you add payload, the propellers turn faster as the airspeed rises, and the sky darkens as the airplane climbs. The sea and the two layers of cloud are scenery. The horizon is to scale: at the record altitude it sits about 5.5° below level, and you can see the Earth's curve.

```{code-cell} ipython3
---
mystnb:
  code_prompt_hide: Hide the code
  code_prompt_show: 'Show the code: hand Helios''s numbers to the animation, and draw
    its power carpet below'
tags: [hide-input]
---
def helios_x(altitude, mass, slope=1.8):
    """Return where a point sits on the Helios carpet's cheater axis."""
    return altitude / 5000 + slope * (mass - helios_masses[0]) / 110


exhibit(
    "climb",
    dict(
        title="Climb with Helios to 96,863 feet",
        caption=(
            "Top: Helios in three dimensions, climbing into thinner air. Drag it to look from any side. "
            "Bottom: the same airplane as a purple dot on its power carpet. Press the button, or drag the sliders."
        ),
        record=RECORD,
        record_label="The record: 96,863 feet, August 13, 2001",
        motors=14,
        pods=5,
        span=75,  # m
        chord=2.4,  # m
        hint="Drag to turn the view",
        masses=[float(helios_masses[0]), float(helios_masses[-1])],
        payload_label="Payload",
        altitudes=np.arange(0, 30_001, 500).tolist(),
        density=density(np.arange(0, 30_001, 500)).round(5).tolist(),
        sea_level_speed=float(helios_airspeed(helios_masses[0], 0)),
        g=G,
        wing_area=HELIOS_WING,
        lift_coefficient=HELIOS_LIFT_COEFFICIENT,
        lift_to_drag=HELIOS_LIFT_TO_DRAG,
        x=dict(da=5000, slope=1.8, b0=float(helios_masses[0]), db=110),
    ),
)

fig = go.Figure(
    go.Carpet(
        a=helios_altitudes / 1000,
        b=helios_masses,
        x=helios_x(helios_altitudes[None, :], helios_masses[:, None]),
        y=helios_kw,
        aaxis=dict(
            title=dict(text="Altitude"),
            ticksuffix=" km",
            color=TEAL,
            gridcolor=TEAL,
            smoothing=0,
            minorgridcount=0,
        ),
        baxis=dict(
            title=dict(text="Mass"),
            ticksuffix=" kg",
            color=ORANGE,
            gridcolor=ORANGE,
            smoothing=0,
            minorgridcount=0,
        ),
    )
)
fig.add_scattercarpet(
    a=[RECORD / 1000] * 2,
    b=helios_masses[[0, -1]],
    mode="lines+text",
    line=dict(color=PINK, dash="dash"),
    text=["", "The record altitude"],
    textposition="top left",
    textfont=dict(color=PINK),
    hoverinfo="skip",
)
fig.update_layout(
    height=500,
    showlegend=False,
    hovermode=False,
    margin=dict(t=20),
    xaxis=dict(
        showticklabels=False,
        showgrid=False,
        title=dict(
            text="No scale along the bottom: each mass's line is slid sideways"
        ),
    ),
    yaxis_title="Power needed (kW)",
    shapes=[
        marker(
            helios_x(0, helios_masses[0]), helios_power(helios_masses[0], 0), PURPLE
        )
    ],
)
fig
```

{.carpet-caption}
**The power Helios needs to fly level.** A teal line is one altitude, and an orange line is one mass, from empty at 600 kg to 929 kg with its full payload. The purple dot is the airplane in the animation above. The dashed pink line is the altitude of its record flight. Power is this page's estimate, not a NASA figure.

The carpet shows the two things that ruled this airplane's life. Climbing costs power: the dot rises steeply along its orange line as the air thins, and near the record altitude the air is less than 2% as dense as at sea level. And weight costs power at every altitude: each orange line is higher than the last. An airplane with a fixed supply of sunlight has to stay light to reach the top of its carpet.

## A carpet for the shape of the wing

The drag carpet sums up the whole wing in two numbers. Look closer at a wing, and you find another quantity with two inputs.

Slice a wing from front to back. The cut face has a shape, called an airfoil. How much lift an airfoil makes depends on two things:

- **How curved it is.** The curve is called camber, "a measure of the curvature of the airfoil".[^nasa-foilsim]
- **How steeply it meets the air.** That's the angle of attack, "the angle between the chord line of the airfoil and the flight direction". The chord line is the straight line from the airfoil's front to its back.[^nasa-incline]

Many airfoils have a four-digit NACA name that says what shape they are. The first digit is the most camber, as a percentage of the airfoil's length. The second digit says how far back that point is, in tenths of the length. The last two digits are the thickness, as a percentage of the length. So a NACA 2412 has 2% camber, at 40% of the way back, and is 12% thick.[^wiki-naca] The NACA 2412 is the Cessna 172's wing airfoil.[^lednicer]

Working out an airfoil's lift takes a computer program. NeuralFoil, by Peter Sharpe, is "a tool for rapid aerodynamics analysis of airfoils". It uses machine learning to give an airfoil's lift, drag and moment coefficients at an angle of attack and a Reynolds number, and its authors measure it at about 30 times the speed of XFoil, the program it's modeled on, for one analysis.[^neuralfoil] His AeroSandbox library supplies the airfoil shapes.[^aerosandbox] The code below asks NeuralFoil for the lift of four airfoils at nine angles:

```{code-cell} ipython3
import aerosandbox as asb
import neuralfoil as nf

alphas = np.arange(-4, 13, 2.0)  # angle of attack, degrees
cambers = np.array([0, 2, 4, 6])  # most camber, percent of chord
REYNOLDS = 3e6


def naca(camber):
    """Return the four-digit name of the 12% thick airfoil with a camber in percent."""
    return (
        f"{camber}412" if camber else "0012"
    )  # with no camber, there's no position to give


airfoils = {camber: asb.Airfoil(f"naca{naca(camber)}") for camber in cambers}
aero = {
    camber: nf.get_aero_from_airfoil(airfoil, alpha=alphas, Re=REYNOLDS)
    for camber, airfoil in airfoils.items()
}
CL = np.array([aero[camber]["CL"] for camber in cambers])  # one row for each camber
CD = np.array([aero[camber]["CD"] for camber in cambers])

pd.DataFrame(
    CL,
    index=[f"NACA {naca(c)}" for c in cambers],
    columns=[f"{a:+.0f}°" for a in alphas],
).round(2)
```

That table has two inputs, the airfoil's camber and its angle of attack, and one answer, the lift coefficient. So the table can be drawn as a carpet.

The animation above the carpet bends one airfoil from no camber to 6%, and tilts it. Its lift coefficient is read from the carpet, between the lines. The last readout turns that number into a weight with the lift rule: the weight that a wing of 16.2 m², the Cessna 172's wing area, would hold up at 100 knots at sea level.[^nasa-lift][^wiki-172] It treats the whole wing as its airfoil, which is a simplification.

```{code-cell} ipython3
---
mystnb:
  code_prompt_hide: Hide the code
  code_prompt_show: 'Show the code: hand the airfoils to the animation, and draw the
    table as a carpet, next to each airfoil''s shape'
tags: [hide-input]
---
def section_x(alpha, camber, slope=4.0):
    """Return where a point sits on the airfoil carpet's cheater axis."""
    return (alpha - alphas[0]) / 2 + slope * camber / 2


def section_carpet(**kwargs):
    """Return a carpet trace of lift coefficient against angle of attack and camber."""
    return go.Carpet(
        a=alphas,
        b=cambers,
        x=section_x(alphas[None, :], cambers[:, None]),
        y=CL,
        aaxis=dict(
            title=dict(text="Angle of attack"),
            ticksuffix="°",
            color=TEAL,
            gridcolor=TEAL,
            smoothing=0,
            minorgridcount=0,
        ),
        baxis=dict(
            title=dict(text="Camber"),
            ticksuffix="%",
            color=ORANGE,
            gridcolor=ORANGE,
            smoothing=0,
            minorgridcount=0,
        ),
        **kwargs,
    )


KNOTS_100 = 100 * 1852 / 3600  # m/s
exhibit(
    "bend",
    dict(
        title="Bend a wing, and watch its lift grow",
        caption=(
            "Top: an airfoil in moving air. Add camber to curve it, or tilt it into the air. "
            "Bottom right: the same airfoil as a purple dot on the airfoil carpet."
        ),
        note="Dashed outline: the same airfoil with no camber. Dashed teal line: the camber line, halfway between top and bottom",
        carry_label="At 100 knots, a wing the size of a Cessna 172's holds up",
        cambers=cambers.tolist(),
        alphas=alphas.tolist(),
        cl=CL.round(4).tolist(),
        outlines=[airfoils[c].coordinates[::6].round(4).tolist() for c in cambers],
        pressure=float(density(0) * KNOTS_100**2 / 2),  # dynamic pressure, Pa
        wing_area=S,
        g=G,
        x=dict(a0=float(alphas[0]), da=2, slope=4.0, db=2),
        colors=dict(lift=TEAL),
    ),
)

fig = make_subplots(
    rows=1, cols=2, column_widths=[0.36, 0.64], horizontal_spacing=0.14
)
fig.add_trace(section_carpet(), row=1, col=2)
titles = []
for row, camber in enumerate(cambers):
    outline = airfoils[camber].coordinates
    fig.add_scatter(
        x=outline[:, 0],
        y=outline[:, 1],
        mode="lines",
        fill="toself",
        line=dict(color=ORANGE),
        hoverinfo="skip",
        row=1,
        col=1,
    )
    fig.add_scattercarpet(
        a=alphas,
        b=[camber] * alphas.size,
        mode="lines+markers",
        line=dict(color=ORANGE, width=4),
        customdata=np.stack([CL[row], CD[row], CL[row] / CD[row]], axis=-1),
        hovertemplate=(
            "%{a}° angle of attack<br>Lift coefficient %{customdata[0]:.2f}<br>"
            "Drag coefficient %{customdata[1]:.4f}<br>Lift ÷ drag %{customdata[2]:.0f}<extra></extra>"
        ),
        row=1,
        col=2,
    )
    titles.append(
        f"NACA {naca(camber)}: {camber}% camber. At 4° its lift coefficient is {CL[row][4]:.2f},"
        f" and at 0° it's {abs(CL[row][2]):.2f}"
    )
fig.update_layout(height=380, hovermode="closest", showlegend=False)
fig.update_layout(margin=dict(l=10))
fig.update_xaxes(visible=False, range=[-0.03, 1.03], row=1, col=1)
fig.update_yaxes(visible=False, scaleanchor="x", range=[-0.25, 0.25], row=1, col=1)
carpet_range = [
    section_x(alphas[0], 0) - 2.5,
    section_x(alphas[-1], cambers[-1]) + 1,
]
fig.update_xaxes(
    showticklabels=False, showgrid=False, range=carpet_range, row=1, col=2
)
fig.update_yaxes(title_text="Lift coefficient", row=1, col=2)
dot = marker(section_x(2, 2), np.interp(2, alphas, CL[1]), PURPLE)
fig.add_shape(dot, xref="x2", yref="y2")  # the animation moves this dot
add_slider(
    fig,
    [f"NACA {naca(c)}" for c in cambers],
    titles,
    static=1,
    per_step=2,
    prefix="Airfoil: ",
)
fig
```

{.carpet-caption}
**One carpet for four wing shapes.** Left: the airfoil. Right: its lift coefficient. A teal line is one angle of attack, and an orange line is one airfoil. Drag the slider under the chart to change the airfoil, and its orange line lights up. The purple dot is the airfoil in the animation above. Hover on a dot for its numbers.

The airfoil carpet shows two things at a glance. The teal lines are evenly spaced, because "the lift varies almost linearly for small angles of attack".[^nasa-incline] And the four orange lines are the same shape, each one higher than the last: more camber gives more lift at every angle. The airfoil with no camber, the NACA 0012, makes no lift at 0°. The cambered airfoils do.

### Tilt a wing

The animation below tilts one airfoil in moving air, from −4° to 12°. Press **Play**, or drag the slider yourself.

The moving dashes are the paths the air follows around the airfoil. They bend up ahead of the wing and down behind it, more and more as the wing tilts. The paths come from a panel method, the calculation that Lorena Barba's AeroPython course builds up to: it covers the airfoil's surface in small vortices, and "the addition of vortex singularities to satisfy a Kutta condition allows treating lifting bodies (like airfoils)".[^aeropython]

```{code-cell} ipython3
---
mystnb:
  code_prompt_hide: Hide the code
  code_prompt_show: 'Show the code: hand the airfoil''s shape, lift and drag to the
    animation, and draw the carpet below it'
tags: [hide-input]
---
def airflow(outline, alpha, x, y, pivot=(0.25, 0.0)):
    """Return the paths air follows around an airfoil at an angle of attack in degrees.

    A vortex panel method: the airfoil's surface is covered in small whirls of air, called vortices,
    and their strengths are chosen so that no air crosses the surface, and so that the air leaves the
    sharp trailing edge smoothly. The stream function is then constant along each path.
    """
    from contourpy import contour_generator
    from matplotlib.path import Path as Outline

    angle = np.radians(
        -alpha
    )  # tilt the airfoil nose-up, and keep the oncoming air level
    turn = np.array(
        [[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]]
    )
    points = (outline - pivot) @ turn.T + pivot
    middle = (points[:-1] + points[1:]) / 2  # one panel between each pair of points
    length = np.linalg.norm(points[1:] - points[:-1], axis=1)
    n = len(middle)

    # Each row says: the stream function at this panel's middle equals its value on the surface
    apart = np.linalg.norm(middle[:, None] - middle[None, :], axis=2)
    np.fill_diagonal(apart, 1.0)
    system = np.zeros((n + 1, n + 1))
    system[:n, :n] = -length[None, :] * np.log(apart) / (2 * np.pi)
    system[np.arange(n), np.arange(n)] = (
        -length * (np.log(length / 2) - 1) / (2 * np.pi)
    )
    system[:n, n] = -1
    system[n, 0] = system[n, n - 1] = 1  # the Kutta condition, at the trailing edge
    strength = np.linalg.solve(system, np.append(-middle[:, 1], 0))[:n]

    grid_x, grid_y = np.meshgrid(x, y)
    stream = grid_y.copy()
    for (mx, my), panel, vortex in zip(middle, length, strength, strict=True):
        stream -= (
            vortex * panel * np.log(np.hypot(grid_x - mx, grid_y - my)) / (2 * np.pi)
        )
    inside = Outline(points).contains_points(np.c_[grid_x.ravel(), grid_y.ravel()])
    stream[inside.reshape(stream.shape)] = np.nan
    contours = contour_generator(x, y, stream)
    return [line for level in stream[::7, 0] for line in contours.lines(level)]


CARPET_RANGE = [
    section_x(alphas[0], 0) - 2.5,
    section_x(alphas[-1], cambers[-1]) + 1,
]
SECTION_AXIS = dict(
    showticklabels=False,
    showgrid=False,
    range=CARPET_RANGE,
    title=dict(
        text="No scale along the bottom: each airfoil's line is slid sideways"
    ),
)
sweep = np.arange(-4, 12.1, 0.5)
swept = nf.get_aero_from_airfoil(airfoils[2], alpha=sweep, Re=REYNOLDS)
panels = airfoils[2].repanel(n_points_per_side=80).coordinates
grid = np.linspace(-0.6, 1.45, 206), np.linspace(-0.3, 0.52, 83)

exhibit(
    "pitch",
    dict(
        title="Tilt a wing, and watch its lift grow",
        caption=(
            "Top: the airfoil of the Cessna 172's wing, a NACA 2412, in moving air. "
            "Bottom: the same airfoil as a purple dot on the airfoil carpet."
        ),
        outline=airfoils[2].coordinates[::4].round(4).tolist(),
        alphas=sweep.tolist(),
        cl=swept["CL"].round(4).tolist(),
        cd=swept["CD"].round(5).tolist(),
        flow=[
            [line[::6].round(3).tolist() for line in airflow(panels, alpha, *grid)]
            for alpha in sweep
        ],
        flow_step=0.5,
        x=dict(a0=float(alphas[0]), da=2, offset=float(section_x(alphas[0], 2))),
        colors=dict(lift=TEAL, drag=PINK),
    ),
)

fig = go.Figure(section_carpet())
fig.update_layout(
    height=400,
    showlegend=False,
    hovermode=False,
    margin=dict(t=20),
    xaxis=SECTION_AXIS,
    yaxis_title="Lift coefficient",
    shapes=[marker(section_x(4, 2), np.interp(4, sweep, swept["CL"]), PURPLE)],
)
fig
```

{.carpet-caption}
**The airfoil carpet, with the tilting airfoil on it.** The purple dot is the airfoil in the animation above. As the airfoil tilts, the dot climbs the orange line for 2% camber, and crosses a teal line every 2°.

Two things happen as the airfoil tilts up. Its lift grows steadily, which is the dot climbing its line at an even pace. Its drag grows slowly at first and then quickly. Somewhere in between, the airfoil makes the most lift for its drag, and the animation says where.

The carpet stops at 12° on purpose. Tilt a wing far enough and the air stops following its top surface. That's why "aircraft wings will abruptly lose lift at high inclination to the flow", which is called a stall.[^nasa-incline] Past that point two different angles give the same lift, and the carpet's lines would cross each other.

### Fly three wings

An airplane in level flight has to make lift equal to its weight. So its speed and its mass decide the lift coefficient its wing has to make. The wing's airfoil then decides how far the wing has to tilt to make it.

The three airplanes below are the same, except for the airfoil of their wings. Pick a flight, and all three fly it together.

```{code-cell} ipython3
---
mystnb:
  code_prompt_hide: Hide the code
  code_prompt_show: 'Show the code: hand three airfoils and three flights to the animation,
    and draw the carpet below it'
tags: [hide-input]
---
fine_alphas = np.linspace(-4, 12, 161)
flown = {
    0: (PURPLE, "No camber: the same shape on top and underneath"),
    2: (PINK, "The Cessna 172's wing airfoil"),
    4: (BLUE, "The Citabria's wing airfoil"),
}
fine_cl = {
    camber: nf.get_aero_from_airfoil(
        airfoils[camber], alpha=fine_alphas, Re=REYNOLDS
    )["CL"]
    for camber in flown
}
FLIGHTS = {
    "Speed up": dict(
        airspeed=[32, 90],
        mass=[1100, 1100],
        seconds=7,
        about="After takeoff: accelerate from 62 to 175 knots.",
        during="Faster air gives more lift for the same tilt. So each airplane lowers its nose as it speeds up, and all three dots slide down the carpet.",
        after="At 175 knots each wing needs about an eighth of the lift coefficient it needed at 62 knots, so all three fly almost level.",
    ),
    "Slow down": dict(
        airspeed=[45, 22],
        mass=[1100, 1100],
        seconds=9,
        about="Coming in to land: slow down from 87 knots until the wings run out of carpet.",
        during="Slower air gives less lift, so each airplane raises its nose to make up for it. A wing that needs more than 12° runs off the top of the carpet. Tilt a wing much further and it stalls.",
        after="The wing with no camber ran out first, and the most cambered wing last. Camber lets a wing fly slower, which is what landing flaps add. A real Cessna 172 stalls at 47 knots with its flaps down.",
    ),
    "Burn fuel": dict(
        airspeed=[45, 45],
        mass=[1150, 1000],
        seconds=6,
        about="A long cruise at 87 knots, while 150 kg of fuel burns off.",
        during="A lighter airplane needs less lift at the same speed, so each nose comes down a little as the fuel burns.",
        after="The change is small, because the fuel is a small part of the airplane's weight.",
    ),
}

exhibit(
    "fly",
    dict(
        title="Three airplanes, one difference: the shape of the wing",
        caption=(
            "Top: each airplane, and how far it tilts its wing into the air. "
            "Bottom: the same three airplanes as dots on the airfoil carpet. Pick a flight."
        ),
        idle="Pick a flight above. All three airplanes fly it together, at the same speed and weight.",
        airfoils=[
            dict(
                name=f"NACA {naca(camber)}",
                note=note,
                camber=int(camber),
                color=color,
                outline=airfoils[camber].coordinates[::6].round(4).tolist(),
                alphas=fine_alphas.round(2).tolist(),
                cl=fine_cl[camber].round(4).tolist(),
            )
            for camber, (color, note) in flown.items()
        ],
        airplane=[FUSELAGE, FIN, WING],
        paths=FLIGHTS,
        g=G,
        density=float(density(0)),
        wing_area=S,
        tilt=2,  # the airplanes' tilt is drawn twice too large, so you can see it
        x=dict(a0=float(alphas[0]), da=2, slope=4.0, db=2),
    ),
)

start_cl = 1100 * G / (density(0) * 32**2 / 2 * S)
fig = go.Figure(section_carpet())
fig.update_layout(
    height=400,
    showlegend=False,
    hovermode=False,
    margin=dict(t=20),
    xaxis=SECTION_AXIS,
    yaxis_title="Lift coefficient",
    shapes=[
        marker(
            section_x(np.interp(start_cl, fine_cl[camber], fine_alphas), camber),
            start_cl,
            color,
        )
        for camber, (color, _) in flown.items()
    ]
    + [
        dict(
            type="line",
            xref="paper",
            x0=0,
            x1=1,
            yref="y",
            y0=start_cl,
            y1=start_cl,
            line=dict(color=GRID, dash="dot"),
        )
    ],
)
fig
```

{.carpet-caption}
**The airfoil carpet, with three airplanes on it.** Each dot is the airplane of the same colour in the animation above. The dotted line is the lift coefficient that all three wings have to make. Each dot sits where that line crosses its own airfoil's orange line, and the teal lines there give its angle of attack.

The three dots are always level with each other, because the three airplanes weigh the same and fly at the same speed, so they need the same lift coefficient. What differs is the angle. The wing with no camber has to fly nose-high to make the lift that the most cambered wing makes almost level. The drawing shows each airplane tilted twice as far as it really is, so you can see the difference, and it treats the whole wing as its airfoil, which is a simplification.

The three flights are everyday ones:

- **Speed up.** Faster air gives more lift for the same tilt, so each airplane lowers its nose as it accelerates. All three dots slide down the carpet together.
- **Slow down.** Slower air gives less lift, so each airplane raises its nose to make up for it. A wing that needs more than 12° runs off the top of the carpet, and the wing with no camber gets there first. The cambered wings keep flying at lower speeds. That's what landing flaps are for: lowering a flap "increases the effective camber of the airfoil, which increases the lift", and "helps the airplane slow down for landing".[^nasa-flaps] A real Cessna 172 stalls at 47 knots with its flaps down.[^wiki-172]
- **Burn fuel.** At a steady speed, a lighter airplane needs less lift, so the nose comes down as the fuel burns. The change is small, because the fuel is a small part of the weight.

The two cambered airfoils are real wings. The NACA 2412 is the wing airfoil of the Cessna 172, and the NACA 4412 is the wing airfoil of the Citabria, a two-seat trainer.[^lednicer]

### A carpet can wrap around a wing

The grid of a carpet is two sets of crossing lines. The lines don't have to come from a table. Any net of curved lines will do, and one such net shows how air moves around an airfoil.

Lorena Barba's AeroPython course builds up to that picture in Python: "we can generate the flow around some airfoils starting with the flow around 2D cylinders".[^aeropython] The steps are:

1. Start with the air flowing around a spinning cylinder, which has a known formula.
2. Draw a net around the cylinder: rings around it, and spokes out from it.
3. Reshape the cylinder into an airfoil with Joukowski's mapping function, $z + 1/z$, which "converts a circular cylinder into a family of airfoil shapes".[^nasa-foilsim] The net and the flow are reshaped along with the cylinder.
4. Choose the spin with the Kutta condition: the airfoil makes just enough circulation "to move the rear stagnation point on the airfoil to the trailing edge".[^nasa-foilsim]

The animation below does step 3 slowly. Press the button, or drag its slider, to reshape the cylinder into the airfoil, along with its net and the air's paths.

The rings and spokes, once reshaped, are the two sets of lines of a carpet that wraps around the airfoil. In the chart under the animation, Plotly's `Contourcarpet` draws the air's paths on that carpet.

```{code-cell} ipython3
---
mystnb:
  code_prompt_hide: Hide the code
  code_prompt_show: 'Show the code: reshape a cylinder and its net into an airfoil,
    and draw the air''s paths on the net'
tags: [hide-input]
---
CENTER = (
    -0.1 + 0.1j
)  # the cylinder's centre; moving it changes the airfoil's thickness and camber
RADIUS = abs(
    1 - CENTER
)  # the cylinder passes through 1, which maps to the sharp trailing edge
rings = RADIUS * np.geomspace(1, 4, 28)
spokes = np.linspace(0, 2 * np.pi, 121)
zeta = CENTER + rings[None, :] * np.exp(
    1j * spokes[:, None]
)  # one row for each spoke
mapped = zeta + 1 / zeta  # Joukowski's mapping
chord = np.ptp(mapped[:, 0].real)


def stream_function(alpha, zeta=zeta):
    """Return the stream function on a grid, and the lift coefficient, at an angle in degrees."""
    a = np.radians(alpha)
    circulation = (
        4 * np.pi * RADIUS * np.sin(a + np.arcsin(CENTER.imag / RADIUS))
    )  # the Kutta condition
    local = (zeta - CENTER) * np.exp(-1j * a)
    potential = (
        local
        + RADIUS**2 / local
        + 1j * circulation / (2 * np.pi) * np.log(local / RADIUS)
    )
    return (
        potential.imag,
        2 * circulation / chord,
    )  # lift is density × speed × circulation


def flow_paths(alpha, levels):
    """Return the air's paths around the cylinder, before the mapping, as lists of [real, imaginary]."""
    from contourpy import contour_generator

    wide = CENTER + RADIUS * np.geomspace(1, 4.6, 40)[None, :] * np.exp(
        1j * spokes[:, None]
    )
    contours = contour_generator(
        wide.real, wide.imag, stream_function(alpha, wide)[0]
    )
    paths = []
    for level in levels:
        for line in contours.lines(level):
            along = line @ [np.cos(np.radians(alpha)), np.sin(np.radians(alpha))]
            if along[0] > along[-1]:
                line = line[::-1]  # every path runs the way the air does
            paths.append(line[::2].round(3).tolist())
    return paths


exhibit(
    "morph",
    dict(
        title="Reshape a spinning cylinder into a wing",
        caption=(
            "Air flowing around a cylinder, and the net of rings and spokes around it. "
            "Press the button to reshape all three with Joukowski's mapping."
        ),
        note="The moving dashes are the air, coming from the left at 8° to the airfoil",
        centre=[CENTER.real, CENTER.imag],
        radius=float(RADIUS),
        alpha=8,
        flow=flow_paths(8, np.arange(-3, 3.01, 0.2)),
    ),
)

fig = go.Figure()
titles = []
flow_angles = [0, 4, 8, 12]
for alpha in flow_angles:
    psi, cl = stream_function(alpha)
    name = f"flow-{alpha}"
    turned = mapped * np.exp(
        -1j * np.radians(alpha)
    )  # draw the oncoming air as level
    fig.add_carpet(
        a=rings,
        b=spokes,
        x=turned.real,
        y=turned.imag,
        carpet=name,
        aaxis=dict(
            showticklabels="none",
            gridcolor=GRID,
            startline=False,
            endline=False,
            smoothing=0,
        ),
        baxis=dict(
            showticklabels="none",
            gridcolor=GRID,
            startline=False,
            endline=False,
            smoothing=0,
        ),
    )
    fig.add_contourcarpet(
        a=rings,
        b=spokes,
        z=psi,
        carpet=name,
        contours=dict(start=-3, end=3, size=0.2, coloring="none"),
        line=dict(color=TEAL, width=1.5),
        showscale=False,
    )
    fig.add_scatter(
        x=turned[:, 0].real,
        y=turned[:, 0].imag,
        mode="lines",
        fill="toself",
        line=dict(color=ORANGE),
        hoverinfo="skip",
    )
    titles.append(f"{alpha}° angle of attack: lift coefficient {cl:.2f}")
fig.update_layout(
    height=420,
    showlegend=False,
    hovermode=False,
    xaxis=dict(visible=False, range=[-4.2, 4.2]),
    yaxis=dict(visible=False, scaleanchor="x", range=[-2.1, 2.1]),
)
add_slider(
    fig,
    [f"{alpha}°" for alpha in flow_angles],
    titles,
    static=0,
    per_step=3,
    prefix="Angle of attack: ",
)
fig
```

{.carpet-caption}
**Air flowing around an airfoil, as a chart.** The teal lines are the paths the air follows, from left to right. The faint grey net is the carpet they're drawn on. Drag the slider to tilt the airfoil into the air, and watch the paths bend further.

The lift comes from the circulation. For the spinning cylinder, the lift is the air's density, times its speed, times the circulation.[^nasa-foilcyl] Plotly's own carpet tutorial ends with a picture of the same kind.[^plotly-carpet-contour]

## What else a carpet plot can show

Back to the airplane's drag carpet. A carpet plot is more than a table to look numbers up in. Other things that depend on speed and mass can be drawn on the same grid.

### Limits and contours

The chart below adds two things to the drag carpet:

- **The purple lines** join points with the same lift-to-drag ratio. In level flight that ratio is the airplane's weight divided by its drag.[^nasa-ld] The number on each purple line is its ratio.
- **The dashed pink line** is a limit: an engine that can give 2,000 N of thrust. The drag axis is a real axis, so a limit on drag is a level line across the chart. The airplane can hold level flight only where the carpet is below the pink line.

Press **Full throttle** to see the limit at work. The engine pushes with 2,000 N. While the drag is less than that, the airplane speeds up, and its dot climbs its orange line. When the drag reaches 2,000 N the dot is on the pink line, and the airplane is as fast as it can go.

Drag the slider under the chart to climb. Higher up, the air is thinner, so the same airspeed gives less dynamic pressure, and the whole carpet changes shape.

```{code-cell} ipython3
---
mystnb:
  code_prompt_hide: Hide the code
  code_prompt_show: 'Show the code: redraw the drag carpet at four altitudes, with
    lift-to-drag contours and a thrust limit'
tags: [hide-input]
---
THRUST = 2000  # N, taken as the same at every altitude to keep the example short
altitudes = [0, 1000, 2000, 3000]  # m

exhibit(
    "throttle",
    dict(
        title="Full throttle: how fast can it go?",
        caption=(
            "Top: an airplane speeding up, with its engine's thrust and its growing drag. "
            "Bottom: the same airplane as a purple dot, climbing its mass line toward the thrust limit."
        ),
        idle="Flying at 50 m/s. Pick a mass, pick an altitude with the slider under the chart, and press the button.",
        during="The thrust is bigger than the drag, so the airplane speeds up. The drag grows as it does. The animation runs 12 times faster than life.",
        airplane=AIRPLANE,
        altitudes=altitudes,
        density=[float(density(h)) for h in altitudes],
        thrust=THRUST,
        speeds=[float(speeds[0]), float(speeds[-1])],
        masses=[float(masses[0]), float(masses[-1])],
        time_scale=12,
        x=CHEATER,
        colors=dict(plane=ORANGE, drag=PINK, thrust=TEAL),
    ),
)

fig = go.Figure()
fig.add_scatter(
    x=[LEFT_EDGE, cheater_x(90, 1200) + 0.5],
    y=[THRUST, THRUST],
    mode="lines",
    line=dict(color=PINK, dash="dash"),
    hoverinfo="skip",
)
titles = []
for altitude in altitudes:
    name = f"carpet-{altitude}"  # ties the contours to their own carpet
    at_altitude = drag(speeds[None, :], masses[:, None], altitude)
    fig.add_trace(carpet(values=at_altitude, carpet=name))
    fig.add_contourcarpet(
        a=speeds,
        b=masses,
        z=masses[:, None] * G / at_altitude,
        carpet=name,
        contours=dict(start=6, end=16, size=2, coloring="none", showlabels=True),
        line=dict(color=PURPLE, width=2),
        showscale=False,
    )
    at_1000_kg = drag(speeds, 1000, altitude)
    holds = (
        f"{np.interp(THRUST, at_1000_kg, speeds):.1f}"
        if at_1000_kg[-1] > THRUST
        else "more than 90"  # the carpet stops before the drag reaches the thrust
    )
    titles.append(
        f"{altitude:,} m: density {density(altitude):.3f} kg/m³,"
        f" and 2,000 N holds {holds} m/s at 1,000 kg"
    )
fig.update_layout(
    height=420,
    hovermode="closest",
    showlegend=False,
    yaxis=dict(title="Drag (N)", range=[700, 2900]),
    xaxis=CHEATER_AXIS,
    shapes=[marker(cheater_x(50, 1000), drag(50, 1000), PURPLE)],
)
add_slider(
    fig,
    [f"{h:,} m" for h in altitudes],
    titles,
    static=1,
    per_step=2,
    prefix="Altitude: ",
)
fig
```

{.carpet-caption}
**The drag carpet with a limit on it.** Teal lines are airspeeds and orange lines are masses, as before. Purple lines join points with the same lift-to-drag ratio. The airplane can fly level only below the dashed pink line, the engine's thrust. The purple dot is the airplane in the animation above. Drag the slider to change the altitude.

The speeds on this page are true airspeeds: how fast the airplane moves through the air. In thinner air, the same true airspeed takes less thrust at these speeds. So the fastest speed below the pink line goes up as the airplane climbs.

### Two answers at once

A cheater plot gives one answer, read off the axis up the side. If you want two answers, put the second one along the bottom, where the cheater axis was. That makes a four-variable carpet plot: two inputs, drawn as the two sets of lines, and two answers, one on each axis.[^wiki-carpet]

The chart below gives the lift-to-drag ratio up the side, and the power needed to fly along the bottom. The power is the drag times the airspeed.[^nasa-ld]

Both answers mean something to a pilot. The power is what the engine has to give to hold the speed. The lift-to-drag ratio is how far the airplane glides with the engine off: it's the distance flown along the ground, divided by the height lost, so "the higher the L/D, the lower the glide angle".[^nasa-ld] The animation glides the airplane down from 1 km up.

```{code-cell} ipython3
---
mystnb:
  code_prompt_hide: Hide the code
  code_prompt_show: 'Show the code: draw a carpet with a real axis along the bottom
    as well'
tags: [hide-input]
---
exhibit(
    "glide",
    dict(
        title="Engine off: how far does it glide?",
        caption=(
            "Top: the airplane gliding down from 1 km up, at the airspeed and mass you set. "
            "Bottom: the same airplane as a purple dot. Its height on the chart is how far it glides, and its place along the bottom is the power it needs with the engine on."
        ),
        airplane=AIRPLANE,
        density=float(density(0)),
        speeds=[float(speeds[0]), float(speeds[-1])],
        masses=[float(masses[0]), float(masses[-1])],
        reach=12,  # km of ground in the drawing
        colors=dict(plane=ORANGE),
    ),
)

V, M = np.meshgrid(speeds, masses)
power = D * V / 1000  # kW
lift_to_drag = M * G / D

fig = go.Figure(
    go.Carpet(
        a=speeds,
        b=masses,
        x=power,
        y=lift_to_drag,
        aaxis=dict(
            title=dict(text="Airspeed (m/s)"),
            color=TEAL,
            gridcolor=TEAL,
            smoothing=0,
            minorgridcount=0,
        ),
        baxis=dict(
            title=dict(text="Mass (kg)"),
            color=ORANGE,
            gridcolor=ORANGE,
            smoothing=0,
            minorgridcount=0,
        ),
    )
)
fig.add_scattercarpet(
    a=fine_v.ravel(),
    b=fine_m.ravel(),
    mode="markers",
    marker=dict(size=9, opacity=0),
    customdata=np.stack(
        [drag(fine_v, fine_m) * fine_v / 1000, fine_m * G / drag(fine_v, fine_m)],
        axis=-1,
    ).reshape(-1, 2),
    hovertemplate=(
        "%{a:.0f} m/s, %{b:.0f} kg<br>%{customdata[0]:.1f} kW, L/D %{customdata[1]:.1f}<extra></extra>"
    ),
)
fig.update_layout(
    height=440,
    hovermode="closest",
    showlegend=False,
    xaxis_title="Power needed (kW)",
    yaxis_title="Lift-to-drag ratio",
    shapes=[marker(drag(70, 1000) * 70 / 1000, 1000 * G / drag(70, 1000), PURPLE)],
)
fig
```

{.carpet-caption}
**Two answers from one carpet.** Pick an airspeed (teal) and a mass (orange). Where they cross, read the power needed along the bottom and the lift-to-drag ratio up the side. The purple dot is the airplane in the animation above. Hover for exact values.

Both axes have numbers on this chart, so you can read either answer for any airspeed and mass. On this carpet, slowing down helps twice: the dot moves left, to less power, and up, to a longer glide.

## Flight test points on a carpet

The carpets above come from formulas. A flight test measures the real thing, at a set of test points: steady runs at one speed and one weight. A carpet is a good place to compare the two. Draw the prediction as the carpet, and draw each measurement as a dot.

The code below makes up one flight's test points. Each is a steady, level run at one airspeed and one mass. Its "measured" drag is the predicted drag, pushed up by 5% and shaken by a small random error. The mass falls through the flight as fuel burns.

```{code-cell} ipython3
rng = np.random.default_rng(7)
start = pd.Timestamp("2026-01-01T12:00:00Z")  # the first test point

target_speeds = np.tile([55, 65, 75, 85], 4)  # m/s
point_masses = np.linspace(
    1160, 880, target_speeds.size
)  # kg, falling as fuel burns
points = pd.DataFrame(
    {
        "airspeed": target_speeds + rng.normal(0, 0.6, target_speeds.size),  # m/s
        "mass": point_masses,  # kg
    },
    index=pd.Index(
        start + pd.Timedelta(minutes=4) * np.arange(target_speeds.size), name="time"
    ),
)
points["predicted_drag"] = drag(points["airspeed"], points["mass"])  # N
points["drag"] = points["predicted_drag"] * (
    1.05 + rng.normal(0, 0.012, len(points))
)  # N
points["error"] = points["drag"] - points["predicted_drag"]
points.round(1).head()
```

```{code-cell} ipython3
---
mystnb:
  code_prompt_hide: Hide the code
  code_prompt_show: 'Show the code: hand the test points to the animation, and put
    them on the predicted carpet'
tags: [hide-input]
---
exhibit(
    "survey",
    dict(
        title="Fly the test flight again",
        caption=(
            "Top: the flight, one test point every four minutes. Each test point leaves a bar: how far its measured drag is above the prediction. "
            "Bottom: the same test point, ringed in pink on the carpet."
        ),
        airplane=AIRPLANE,
        points=[
            dict(
                time=f"{time:%H:%M}",
                airspeed=round(point["airspeed"], 2),
                mass=round(point["mass"], 1),
                predicted=round(point["predicted_drag"], 1),
                drag=round(point["drag"], 1),
                error=round(point["error"], 1),
                x=round(cheater_x(point["airspeed"], point["mass"]), 4),
            )
            for time, point in points.iterrows()
        ],
        colors=dict(plane=ORANGE, point=PURPLE),
    ),
)

fig = go.Figure(carpet())
for _, point in points.iterrows():
    x = cheater_x(point["airspeed"], point["mass"])
    fig.add_scatter(
        x=[x, x],
        y=[point["predicted_drag"], point["drag"]],
        mode="lines",
        line=dict(color=PURPLE, width=2),
        hoverinfo="skip",
    )
fig.add_scatter(
    x=cheater_x(points["airspeed"], points["mass"]),
    y=points["drag"],
    mode="markers",
    marker=dict(size=10, color=PURPLE),
    customdata=points[["airspeed", "mass", "predicted_drag", "error"]],
    hovertemplate=(
        "%{customdata[0]:.1f} m/s, %{customdata[1]:.0f} kg<br>"
        "Measured %{y:.0f} N, predicted %{customdata[2]:.0f} N<br>"
        "Error %{customdata[3]:+.0f} N<extra></extra>"
    ),
)
fig.update_layout(
    height=440,
    hovermode="closest",
    showlegend=False,
    yaxis_title="Drag (N)",
    xaxis=CHEATER_AXIS,
)
flight_carpet = go.Figure(fig)  # a copy, kept for the last section
ring = marker(
    cheater_x(points["airspeed"].iloc[0], points["mass"].iloc[0]),
    points["drag"].iloc[0],
    PINK,
)
ring.update(x0=-13, x1=13, y0=-13, y1=13, fillcolor="rgba(0, 0, 0, 0)")
ring["line"]["width"] = 3
fig.add_shape(ring)  # the animation moves this ring from one test point to the next
fig
```

{.carpet-caption}
**Flight test against prediction.** The carpet is the predicted drag. Each purple dot is one test point, drawn at its airspeed, its mass and its measured drag. The stem under a dot reaches down to the prediction, so the stem's length is the error. The pink ring is the test point in the animation above. Hover on a dot for its numbers.

Press the button to fly the flight again. The mass falls from one test point to the next, so the ring works its way down the carpet, from the heavy orange lines to the light ones.

Every dot is above the carpet, and by about the same share of the drag. When every test point misses in the same direction, the measurements probably aren't the problem. The prediction is: this airplane has more drag than the three rules say.

```{code-cell} ipython3
ratio = (points["drag"] / points["predicted_drag"]).mean()
print(f"Measured drag is {ratio - 1:.1%} above the prediction, on average")
```

## Plot a carpet plot in Python

Plotly, a charting library for Python, draws carpet plots with three kinds of trace:[^plotly-carpet][^plotly-scattercarpet][^plotly-contourcarpet]

- `Carpet` draws the grid. `a` and `b` are the values of the two inputs, and `y` is the answer for each pair. Leave `x` out, and "the plot is a cheater plot and the xaxis is hidden by default".[^plotly-carpet-ref]
- `Scattercarpet` draws dots and lines on a carpet. You give it `a` and `b`, the two inputs, and it works out where on the page they are.
- `Contourcarpet` draws contours of another quantity on a carpet.

Here is the drag carpet again, in the fewest lines. With `x` left out, Plotly makes the cheater axis itself. `cheaterslope` sets how far each row slides, and which way:

```{code-cell} ipython3
fig = go.Figure(
    go.Carpet(
        a=speeds,  # the first input: one value for each column of y
        b=masses,  # the second input: one value for each row of y
        y=D,  # the output, on the real vertical axis
        cheaterslope=-1.5,
        aaxis=dict(title=dict(text="Airspeed (m/s)"), cheatertype="index"),
        baxis=dict(title=dict(text="Mass (kg)"), cheatertype="index"),
    )
)
fig.add_scattercarpet(a=[72], b=[950], marker=dict(size=12, color=PURPLE))
fig.update_layout(
    yaxis_title="Drag (N)", height=400, showlegend=False, margin=dict(b=70)
)
fig
```

{.carpet-caption}
**The shortest carpet plot.** The same drag carpet, drawn by Plotly's own cheater axis, with one point marked at 72 m/s and 950 kg.

The other charts on this page pass `x` as well. That lets ordinary lines, such as the dotted line to the drag axis, share the carpet's page.

### A flight is a path across the carpet

An airplane doesn't stay at one point of its carpet. Its speed changes, and its mass falls as it burns fuel. The animation below flies a three-hour flight, made up for this page, across the carpet you just drew: slow after takeoff, 80 m/s in the cruise, and slow again to land, with 200 kg of fuel burned on the way.

```{code-cell} ipython3
---
mystnb:
  code_prompt_hide: Hide the code
  code_prompt_show: 'Show the code: make up a three-hour flight, and hand it to the
    animation'
tags: [hide-input]
---
minutes = np.arange(0, 181, 2)
flight_speed = np.interp(
    minutes, [0, 10, 30, 150, 170, 180], [55, 55, 80, 80, 55, 55]
)
flight_mass = np.interp(minutes, [0, 180], [1200, 1000])  # kg, falling as fuel burns


def own_x(airspeed, mass):
    """Return where a point sits on Plotly's own cheater axis, which runs from 0 to 1 here."""
    return cheater_x(airspeed, mass) / cheater_x(90, 1200)


exhibit(
    "flight",
    dict(
        title="One flight, drawn on the carpet",
        caption=(
            "Top: a three-hour flight, with the fuel gauge emptying. "
            "Bottom: the same flight as a purple path across the drag carpet."
        ),
        airplane=AIRPLANE,
        density=float(density(0)),
        minutes=minutes.tolist(),
        airspeed=flight_speed.round(2).tolist(),
        mass=flight_mass.round(1).tolist(),
        phases=[
            dict(
                until=10,
                text="Just after takeoff: slow and heavy. The dot starts low on the line for 1,200 kg.",
            ),
            dict(
                until=30,
                text="Speeding up to cruise: the dot climbs across the airspeed lines, and the drag nearly doubles.",
            ),
            dict(
                until=150,
                text="Cruising at 80 m/s: the speed holds, so the dot stays on the line for 80 m/s. It drifts toward the lines for lighter masses as the fuel burns, and the drag falls a little.",
            ),
            dict(
                until=170,
                text="Slowing down to land: the dot drops back across the airspeed lines.",
            ),
            dict(
                until=180,
                text="Landing 200 kg lighter than at takeoff. The path doesn't close: the dot ends on the line for 1,000 kg, not the one it started on.",
            ),
        ],
        x=dict(
            v0=float(speeds[0]),
            dv=5 * cheater_x(90, 1200),
            m0=float(masses[0]),
            dm=100 * cheater_x(90, 1200),
            slope=SLOPE,
        ),
        colors=dict(plane=ORANGE, fuel=TEAL),
    ),
)

fig.data = fig.data[:1]  # the carpet alone
start_x, start_drag = (
    own_x(flight_speed[0], flight_mass[0]),
    drag(flight_speed[0], flight_mass[0]),
)
fig.update_layout(
    margin=dict(t=20),
    shapes=[
        dict(  # the path flown so far, which the animation extends
            type="path",
            path=f"M{start_x:.4f},{start_drag:.1f}L{start_x:.4f},{start_drag:.1f}",
            xref="x",
            yref="y",
            line=dict(color=PURPLE, width=3),
        ),
        marker(start_x, start_drag, PURPLE),
    ],
)
fig
```

{.carpet-caption}
**A flight across the drag carpet.** The purple dot is the airplane in the animation above, and the purple line is the path it has flown so far. The flight is made up for this page.

## Put a carpet plot in a Nominal workbook

A carpet in a notebook shows one flight. In Nominal, the same carpet sits in a workbook, next to the rest of the flight's data. For now you add a carpet to a workbook by hand, from the chart's JSON.

Plotly can write any chart as JSON, with everything needed to draw it again:[^plotly-json]

```{code-cell} ipython3
import tempfile
from pathlib import Path

carpet_file = Path(tempfile.mkdtemp()) / "trainer-001-drag-carpet.json"
flight_carpet.write_json(
    carpet_file
)  # the carpet with the flight's test points on it

text = carpet_file.read_text()
print(f"{len(text):,} characters, starting {text[:70]} ...")
```

The mock-up below shows the idea. It isn't a screenshot of Nominal: this page draws it, to show a carpet next to the channels it came from. Drag its time cursor, or hover on a test point, and all three panels move to the same moment of the flight.

```{code-cell} ipython3
---
mystnb:
  code_prompt_hide: Hide the code
  code_prompt_show: 'Show the code: draw the mock-up, with the carpet in one panel
    and two channels against time in the others'
tags: [hide-input]
---
exhibit(
    "workbook",
    dict(
        badge="Mock-up",
        title="Trainer 001 drag carpet",
        caption=(
            "A workbook with three panels: the carpet, and the airspeed and error channels against time. "
            "The pink ring and the two pink lines mark the same test point."
        ),
        points=[
            dict(
                time=f"{time:%Y-%m-%d %H:%M:%S}",
                airspeed=round(point["airspeed"], 2),
                drag=round(point["drag"], 1),
                error=round(point["error"], 1),
                x=round(cheater_x(point["airspeed"], point["mass"]), 4),
            )
            for time, point in points.iterrows()
        ],
    ),
)

fig = make_subplots(
    rows=2,
    cols=2,
    specs=[[dict(rowspan=2), {}], [None, {}]],
    column_widths=[0.5, 0.5],
    horizontal_spacing=0.12,
    vertical_spacing=0.16,
    subplot_titles=(
        "Plotly panel: drag (N)",
        "Time series: airspeed (m/s)",
        "Time series: error (N)",
    ),
)
fig.add_trace(carpet(), row=1, col=1)
fig.add_scatter(
    x=cheater_x(points["airspeed"], points["mass"]),
    y=points["drag"],
    mode="markers",
    marker=dict(size=9, color=PURPLE),
    hovertemplate="%{y:.0f} N<extra></extra>",
    row=1,
    col=1,
)
for row, channel in enumerate(["airspeed", "error"], start=1):
    fig.add_scatter(
        x=points.index,
        y=points[channel],
        mode="lines+markers",
        line=dict(color=BLUE if row == 1 else ORANGE),
        hovertemplate="%{x|%H:%M}: %{y:.1f}<extra></extra>",
        row=row,
        col=2,
    )
first = points.index[0]
ring = marker(
    cheater_x(points["airspeed"].iloc[0], points["mass"].iloc[0]),
    points["drag"].iloc[0],
    PINK,
)
ring.update(x0=-12, x1=12, y0=-12, y1=12, fillcolor="rgba(0, 0, 0, 0)")
ring["line"]["width"] = 3
fig.add_shape(ring)
for axis in (2, 3):  # the time cursor, in both time series panels
    fig.add_shape(
        type="line",
        xref=f"x{axis}",
        yref=f"y{axis} domain",
        x0=first,
        x1=first,
        y0=0,
        y1=1,
        line=dict(color=PINK, width=2),
    )
fig.update_xaxes(showticklabels=False, showgrid=False, row=1, col=1)
fig.update_xaxes(tickformat="%H:%M")
fig.update_layout(
    height=480, showlegend=False, hovermode="closest", margin=dict(t=50, b=30, l=10)
)
fig
```

{.carpet-caption}
**A mock-up of a carpet in a workbook, not a screenshot.** Left: the carpet with the flight's test points, as a Plotly panel. Right: the same flight's airspeed and error channels against time. The pink ring and lines are the time cursor.

In the workbook, add a panel, select **Plotly**, and give the panel that JSON. Nominal's documentation has the panel's settings, and says where Plotly panels are available.[^nominal-plotly] A carpet added by hand is a picture of the flight you exported. It doesn't change when new data arrives, so export it again after the next flight.

The test points themselves belong in Nominal as channels, so the workbook can plot them against time next to the carpet. Nominal stores each channel against time, and each test point already has the time it was flown. The code below uploads the points to the airplane's asset with the [Nominal Python Client](https://dev.nominal.io/python/), and creates the workbook. It needs a `default` profile, which [Running the notebooks](../notebooks/running.md) covers:

```python
from nominal.core import NominalClient
from nominal.thirdparty.pandas import upload_dataframe_to_dataset

client = NominalClient.from_profile("default")

# The asset is the airplane, and the dataset holds its performance test points
asset = client.create_asset(
    "Trainer 001",
    description="Light airplane, level-flight drag survey",
    labels=["flight-test"],
)
dataset = asset.get_or_create_dataset("performance", name="Trainer 001 performance points")
upload_dataframe_to_dataset(dataset, points, "time", "iso_8601")

# A workbook on the asset, ready for its first panel
workbook = asset.create_workbook(title="Trainer 001 drag carpet")
print(workbook.nominal_url)
```

Open the URL that the code prints. With the carpet in one panel, plot `airspeed` and `error` against time in another. Then each dot on the carpet has the minutes of flight it came from.[^nominal-workbooks]

## Questions

### What is a carpet plot?

A carpet plot is a chart for a quantity that depends on two inputs, such as an airplane's drag, which depends on its speed and its weight. It draws a set of lines for each input, and the two sets cross to form a grid. You read the answer where your two lines cross.[^wiki-carpet]

### What is a cheater plot?

A cheater plot is a carpet plot with one answer. The axis up the side is real. The axis along the bottom is a phantom "cheater" axis with no units: each line is slid sideways along it, so the two sets of lines open into a grid.[^wiki-carpet][^plotly-carpet-ref]

### How do you read a carpet plot?

Find the line for your value of the first input, and the line for your value of the second. Where the two cross, read across to the axis on the left. For a value between two lines, picture a line between them. A carpet plot makes reading between the lines easier than separate curves do.[^wiki-carpet]

### What is a four-variable carpet plot?

It's a carpet plot with two answers, one on each axis, and no cheater axis. The two sets of lines are still the two inputs. You read both answers at the place where your lines cross.[^wiki-carpet]

### What are carpet plots used for?

They're common in aeronautics and in materials science, for quantities that depend on two inputs. In materials science they show a laminate's elastic modulus and Poisson's ratio against the share of its plies at each angle.[^wiki-carpet]

### How do you make a carpet plot in Python?

Use Plotly's `Carpet` trace. Give it the two inputs as `a` and `b` and the answer as `y`. Leave `x` out for a cheater plot. Add dots and lines with `Scattercarpet`, and contours with `Contourcarpet`.[^plotly-carpet][^plotly-carpet-ref][^plotly-scattercarpet][^plotly-contourcarpet]

## Further reading

- NASA Glenn Research Center, [Beginner's Guide to Aeronautics](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/), for the lift and drag rules this page uses.
- L. A. Barba and O. Mesnard, [AeroPython](https://github.com/barbagroup/AeroPython), a course of Jupyter notebooks that builds the flow around an airfoil from sources, vortices and panels.
- P. Sharpe, [NeuralFoil](https://github.com/peterdsharpe/NeuralFoil) and [AeroSandbox](https://github.com/peterdsharpe/AeroSandbox), for airfoil and aircraft analysis in Python.
- D. P. Raymer, *Aircraft Design: A Conceptual Approach*, AIAA, a standard textbook that uses carpet plots to size an aircraft.
- Plotly, [Carpet Plots in Python](https://plotly.com/python/carpet-plot/), for the trace's other options.
- [What is a Smith chart?](../signal-processing-and-analysis/smith-chart.md), for another chart that turns two numbers into a place on a page.

## References

[^wiki-carpet]: Wikipedia, ["Carpet plot"](https://en.wikipedia.org/wiki/Carpet_plot), last edited 2026-01-20. Retrieved 2026-12-08.
[^nasa-lift]: NASA Glenn Research Center, ["Lift Equation"](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/lift-equation/), Beginner's Guide to Aeronautics, updated 2024-07-10. Retrieved 2026-12-08.
[^nasa-drag]: NASA Glenn Research Center, ["Drag Equation"](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/drag-equation/), Beginner's Guide to Aeronautics, updated 2025-07-01. Retrieved 2026-12-08.
[^nasa-q]: NASA Glenn Research Center, ["Dynamic Pressure"](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/dynamic-pressure/), Beginner's Guide to Aeronautics, updated 2024-06-28. Retrieved 2026-12-08.
[^nasa-induced]: NASA Glenn Research Center, ["Induced Drag Coefficient"](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/induced-drag-coefficient/), Beginner's Guide to Aeronautics, updated 2023-07-27. Retrieved 2026-12-08.
[^nasa-ld]: NASA Glenn Research Center, ["Lift to Drag Ratio"](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/lift-to-drag-ratio/), Beginner's Guide to Aeronautics, updated 2024-07-19. Retrieved 2026-12-08.
[^nasa-atmosphere]: NASA Glenn Research Center, ["Earth Atmosphere Model - Metric Units"](https://www.grc.nasa.gov/www/k-12/airplane/atmosmet.html), updated 2021-05-13. Retrieved 2026-12-08.
[^wiki-naca]: Wikipedia, ["NACA airfoil"](https://en.wikipedia.org/wiki/NACA_airfoil), "Four-digit series", last edited 2026-10-31. Retrieved 2026-12-08.
[^nasa-foilsim]: NASA Glenn Research Center, ["Conformal Mapping"](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/foilsim/), Beginner's Guide to Aeronautics, updated 2024-07-17. Retrieved 2026-12-08.
[^nasa-foilcyl]: NASA Glenn Research Center, ["Lift of Rotating Cylinder Interactive"](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/foilcyl/), Beginner's Guide to Aeronautics, updated 2024-07-17. Retrieved 2026-12-08.
[^nasa-incline]: NASA Glenn Research Center, ["Effects of Inclination on Lift Interactive"](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/incline/), Beginner's Guide to Aeronautics, updated 2024-07-17. Retrieved 2026-12-08.
[^neuralfoil]: P. Sharpe and R. J. Hansman, ["NeuralFoil: An Airfoil Aerodynamics Analysis Tool Using Physics-Informed Machine Learning"](https://arxiv.org/abs/2503.16323), arXiv:2503.16323, 2025, and the [NeuralFoil README](https://github.com/peterdsharpe/NeuralFoil). Retrieved 2026-12-08.
[^aerosandbox]: P. D. Sharpe, [AeroSandbox](https://github.com/peterdsharpe/AeroSandbox), README. Described in "AeroSandbox: A Differentiable Framework for Aircraft Design Optimization", master's thesis, MIT, 2021. Retrieved 2026-12-08.
[^aeropython]: L. A. Barba and O. Mesnard, ["Aero Python: classical aerodynamics of potential flow using Python"](https://doi.org/10.21105/jose.00045), Journal of Open Source Education, 2(15), 45, 2019. The quotation is from the lesson ["Joukowski Transformation"](https://github.com/barbagroup/AeroPython/blob/master/lessons/06_Lesson06_Assignment.ipynb). Retrieved 2026-12-08.
[^plotly-carpet-contour]: Plotly, ["Carpet Contour Plot in Python"](https://plotly.com/python/carpet-contour/), "Add Multiple Traces". Retrieved 2026-12-08.
[^plotly-carpet]: Plotly, ["Carpet Plots in Python"](https://plotly.com/python/carpet-plot/). Retrieved 2026-12-08.
[^plotly-carpet-ref]: Plotly, ["Carpet traces in Python"](https://plotly.com/python/reference/carpet/), figure reference, attribute `x`. Retrieved 2026-12-08.
[^plotly-scattercarpet]: Plotly, ["Scattercarpet traces in Python"](https://plotly.com/python/reference/scattercarpet/), figure reference. Retrieved 2026-12-08.
[^plotly-contourcarpet]: Plotly, ["Contourcarpet traces in Python"](https://plotly.com/python/reference/contourcarpet/), figure reference. Retrieved 2026-12-08.
[^plotly-json]: Plotly, ["plotly.graph_objects.Figure"](https://plotly.com/python-api-reference/generated/plotly.graph_objects.Figure.html), Python API reference, methods `to_json` and `write_json`. Retrieved 2026-12-08.
[^nominal-plotly]: Nominal, ["Plotly panels"](https://docs.nominal.io/core/documentation/platform/workbooks/plotly-panels), Nominal documentation, which needs a sign-in. Retrieved 2026-12-08.
[^nominal-workbooks]: Nominal, ["Workbooks"](https://dev.nominal.io/platform/workbooks/). Retrieved 2026-12-08.
[^wiki-172]: Wikipedia, ["Cessna 172"](https://en.wikipedia.org/wiki/Cessna_172), introduction and "Specifications (172R)". Retrieved 2026-12-08.
[^lednicer]: D. Lednicer, ["The Incomplete Guide to Airfoil Usage"](https://m-selig.ae.illinois.edu/ads/aircraft.html), UIUC Applied Aerodynamics Group, last updated 2026-04-04, rows for the Cessna 172 Skyhawk and the Bellanca 7ECA Citabria. Retrieved 2026-12-08.
[^nasa-flaps]: NASA Glenn Research Center, ["Flaps and Slats Interactive"](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/flaps-and-slats/), Beginner's Guide to Aeronautics, updated 2024-07-17. Retrieved 2026-12-08.
[^nasa-power]: NASA Glenn Research Center, ["What is Power?"](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/power/), Beginner's Guide to Aeronautics, updated 2023-01-21. Retrieved 2026-12-08.
[^wiki-helios]: Wikipedia, ["AeroVironment Helios Prototype"](https://en.wikipedia.org/wiki/AeroVironment_Helios_Prototype), text and specifications of the HP01 configuration. Retrieved 2026-12-08.
[^wiki-pathfinder]: Wikipedia, ["NASA Pathfinder"](https://en.wikipedia.org/wiki/NASA_Pathfinder), specifications. Retrieved 2026-12-08.
[^nasa-helios-photos]: NASA Image and Video Library, photographs [ED01-0230-4](https://images.nasa.gov/details/ED01-0230-4), by Carla Thomas, 2001-08-13, and [ED01-0209-1](https://images.nasa.gov/details/ED01-0209-1), by Nick Galante, 2001-07-14, with NASA's captions. Retrieved 2026-12-08.
