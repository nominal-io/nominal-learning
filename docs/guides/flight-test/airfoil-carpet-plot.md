---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# How do camber and angle of attack change a wing's lift?

{.lead}
A wing's lift depends on two things at once: how curved the wing is, and how steeply it meets the air.[^nasa-foilsim][^nasa-incline] This page draws both on one chart, a carpet plot, and then flies three wings across it.

Every chart on this page moves: hover to read values, drag the sliders, and press **Play** on the animations. {download}`Download this page as a notebook <airfoil-carpet-plot.md>` to run its code in JupyterLab. [Running the notebooks](../notebooks/running.md) explains how to set it up.

This page uses carpet plots without explaining them. [What is a carpet plot?](carpet-plot.md) shows how one is built and how to read it.

```{code-cell} ipython3
---
mystnb:
  code_prompt_hide: Hide the code
  code_prompt_show: 'Show the code: the imports, the air''s density, and the helpers
    that the charts and animations share'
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


# A small airplane from the side, nose to the left: fuselage, fin and wing
FUSELAGE = [(-1.0, 0.0), (-0.85, 0.09), (-0.45, 0.17), (-0.2, 0.17), (0.2, 0.1), (1.0, 0.05), (1.0, 0.0), (0.2, -0.08), (-0.6, -0.1), (-0.9, -0.06)]  # fmt: skip
FIN = [(0.72, 0.06), (0.95, 0.42), (1.08, 0.42), (1.0, 0.04)]
WING = [(-0.42, -0.03), (0.02, -0.06), (0.02, -0.02), (-0.42, 0.02)]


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
```

## Two things that set a wing's lift

Slice a wing from front to back. The cut face has a shape, called an airfoil. How much lift an airfoil makes depends on two things:

- **How curved it is.** The curve is called camber, "a measure of the curvature of the airfoil".[^nasa-foilsim]
- **How steeply it meets the air.** That's the angle of attack, "the angle between the chord line of the airfoil and the flight direction". The chord line is the straight line from the airfoil's front to its back.[^nasa-incline]

The lift itself is given as a lift coefficient, a number for how much lift the wing is making for its size and speed.[^nasa-lift]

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

## The airfoil carpet

That table has two inputs, the airfoil's camber and its angle of attack, and one answer, the lift coefficient. So the table can be drawn as a carpet plot: a grid with one set of lines for each input.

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


# The lift axis of a carpet, with room under the carpet for the label at its lowest corner
LIFT_RANGE = [-0.8, 2.05]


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
            showticklabels="end",  # at the far end, so the two sets of labels don't share a corner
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
fig.update_layout(
    height=380,
    hovermode="closest",
    showlegend=False,
    # On a phone-sized screen, the page's script puts the airfoil above the carpet
    meta=dict(
        narrow={
            "height": 480,
            "xaxis.domain": [0.1, 0.9],
            "yaxis.domain": [0.8, 1],
            "xaxis.range": [-0.03, 1.03],
            "yaxis.range": [-0.25, 0.25],
            "xaxis2.domain": [0, 1],
            "yaxis2.domain": [0, 0.74],
        }
    ),
)
fig.update_layout(margin=dict(l=10))
fig.update_xaxes(visible=False, range=[-0.03, 1.03], row=1, col=1)
fig.update_yaxes(visible=False, scaleanchor="x", range=[-0.25, 0.25], row=1, col=1)
carpet_range = [
    section_x(alphas[0], 0) - 2.5,
    section_x(alphas[-1], cambers[-1]) + 2,
]
fig.update_xaxes(
    showticklabels=False, showgrid=False, range=carpet_range, row=1, col=2
)
fig.update_yaxes(title_text="Lift coefficient", range=LIFT_RANGE, row=1, col=2)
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
**One carpet for four wing shapes.** The orange outline is the airfoil, and the carpet is its lift coefficient. A teal line is one angle of attack, and an orange line is one airfoil. Drag the slider under the chart to change the airfoil, and its orange line lights up. The purple dot is the airfoil in the animation above. Hover on a dot for its numbers.

The airfoil carpet shows two things at a glance. The teal lines are evenly spaced, because "the lift varies almost linearly for small angles of attack".[^nasa-incline] And the four orange lines are the same shape, each one higher than the last: more camber gives more lift at every angle. The airfoil with no camber, the NACA 0012, makes no lift at 0°. The cambered airfoils do.

## Tilt a wing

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
    section_x(alphas[-1], cambers[-1]) + 2,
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
    yaxis=dict(title="Lift coefficient", range=LIFT_RANGE),
    shapes=[marker(section_x(4, 2), np.interp(4, sweep, swept["CL"]), PURPLE)],
)
fig
```

{.carpet-caption}
**The airfoil carpet, with the tilting airfoil on it.** The purple dot is the airfoil in the animation above. As the airfoil tilts, the dot climbs the orange line for 2% camber, and crosses a teal line every 2°.

Two things happen as the airfoil tilts up. Its lift grows steadily, which is the dot climbing its line at an even pace. Its drag grows slowly at first and then quickly. Somewhere in between, the airfoil makes the most lift for its drag, and the animation says where.

The carpet stops at 12° on purpose. Tilt a wing far enough and the air stops following its top surface. That's why "aircraft wings will abruptly lose lift at high inclination to the flow", which is called a stall.[^nasa-incline] Past that point two different angles give the same lift, and the carpet's lines would cross each other.

## Fly three wings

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
    yaxis=dict(title="Lift coefficient", range=LIFT_RANGE),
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

## A carpet can wrap around a wing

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

## Questions

### What is camber?

Camber is how curved an airfoil is: "a measure of the curvature of the airfoil".[^nasa-foilsim] More camber gives more lift. Lowering a landing flap "increases the effective camber of the airfoil, which increases the lift".[^nasa-flaps]

### What is the angle of attack?

It's how steeply a wing meets the air: "the angle between the chord line of the airfoil and the flight direction". The chord line is the straight line from the airfoil's front to its back.[^nasa-incline]

### What does a NACA four-digit airfoil name mean?

The first digit is the most camber, as a percentage of the airfoil's length. The second digit says how far back that point is, in tenths of the length. The last two digits are the thickness, as a percentage of the length. A NACA 2412 has 2% camber, at 40% of the way back, and is 12% thick.[^wiki-naca]

### What is a stall?

Tilt a wing far enough and it stops making more lift: "aircraft wings will abruptly lose lift at high inclination to the flow".[^nasa-incline]

## Further reading

- [What is a carpet plot?](carpet-plot.md), for how a carpet plot is built and read.
- NASA Glenn Research Center, [Beginner's Guide to Aeronautics](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/), for lift, camber and angle of attack.
- L. A. Barba and O. Mesnard, [AeroPython](https://github.com/barbagroup/AeroPython), a course of Jupyter notebooks that builds the flow around an airfoil from sources, vortices and panels.
- P. Sharpe, [NeuralFoil](https://github.com/peterdsharpe/NeuralFoil) and [AeroSandbox](https://github.com/peterdsharpe/AeroSandbox), for airfoil and aircraft analysis in Python.

## References

[^nasa-lift]: NASA Glenn Research Center, ["Lift Equation"](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/lift-equation/), Beginner's Guide to Aeronautics, updated 2024-07-10. Retrieved 2026-12-08.
[^wiki-naca]: Wikipedia, ["NACA airfoil"](https://en.wikipedia.org/wiki/NACA_airfoil), "Four-digit series", last edited 2026-10-31. Retrieved 2026-12-08.
[^nasa-foilsim]: NASA Glenn Research Center, ["Conformal Mapping"](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/foilsim/), Beginner's Guide to Aeronautics, updated 2024-07-17. Retrieved 2026-12-08.
[^nasa-foilcyl]: NASA Glenn Research Center, ["Lift of Rotating Cylinder Interactive"](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/foilcyl/), Beginner's Guide to Aeronautics, updated 2024-07-17. Retrieved 2026-12-08.
[^nasa-incline]: NASA Glenn Research Center, ["Effects of Inclination on Lift Interactive"](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/incline/), Beginner's Guide to Aeronautics, updated 2024-07-17. Retrieved 2026-12-08.
[^neuralfoil]: P. Sharpe and R. J. Hansman, ["NeuralFoil: An Airfoil Aerodynamics Analysis Tool Using Physics-Informed Machine Learning"](https://arxiv.org/abs/2503.16323), arXiv:2503.16323, 2025, and the [NeuralFoil README](https://github.com/peterdsharpe/NeuralFoil). Retrieved 2026-12-08.
[^aerosandbox]: P. D. Sharpe, [AeroSandbox](https://github.com/peterdsharpe/AeroSandbox), README. Described in "AeroSandbox: A Differentiable Framework for Aircraft Design Optimization", master's thesis, MIT, 2021. Retrieved 2026-12-08.
[^aeropython]: L. A. Barba and O. Mesnard, ["Aero Python: classical aerodynamics of potential flow using Python"](https://doi.org/10.21105/jose.00045), Journal of Open Source Education, 2(15), 45, 2019. The quotation is from the lesson ["Joukowski Transformation"](https://github.com/barbagroup/AeroPython/blob/master/lessons/06_Lesson06_Assignment.ipynb). Retrieved 2026-12-08.
[^plotly-carpet-contour]: Plotly, ["Carpet Contour Plot in Python"](https://plotly.com/python/carpet-contour/), "Add Multiple Traces". Retrieved 2026-12-08.
[^wiki-172]: Wikipedia, ["Cessna 172"](https://en.wikipedia.org/wiki/Cessna_172), introduction and "Specifications (172R)". Retrieved 2026-12-08.
[^lednicer]: D. Lednicer, ["The Incomplete Guide to Airfoil Usage"](https://m-selig.ae.illinois.edu/ads/aircraft.html), UIUC Applied Aerodynamics Group, last updated 2026-04-04, rows for the Cessna 172 Skyhawk and the Bellanca 7ECA Citabria. Retrieved 2026-12-08.
[^nasa-flaps]: NASA Glenn Research Center, ["Flaps and Slats Interactive"](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/flaps-and-slats/), Beginner's Guide to Aeronautics, updated 2024-07-17. Retrieved 2026-12-08.
