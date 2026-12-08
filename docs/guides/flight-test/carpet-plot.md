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
A carpet plot shows how one quantity depends on two others, on a flat page. It draws two families of crossing lines, one for each input, so the plot looks like a woven carpet. You read the result at the place where your two input values cross.[^wiki-carpet]

Every chart on this page is interactive: hover to read values, drag the sliders, and press **Play** on the animations. {download}`Download this page as a notebook <carpet-plot.md>` to run its code in JupyterLab. [Running the notebooks](../notebooks/running.md) explains how to set it up.

## The problem a carpet plot solves

A lot of aircraft performance has two inputs. The drag of an airplane in level flight depends on how fast it flies and on how heavy it is. An ordinary chart has one horizontal axis, so it shows one input well and the other badly.

This page works one example from start to finish: the drag of a small airplane, against its airspeed and its mass. The physics is three equations from NASA's Beginner's Guide to Aeronautics:[^nasa-lift][^nasa-drag][^nasa-induced]

- **Lift.** $L = C_L \, q \, S$, where $q = \rho V^2 / 2$ is the dynamic pressure, $\rho$ is the air's density, $V$ is the airspeed and $S$ is the wing area.[^nasa-lift][^nasa-q]
- **Drag.** $D = C_D \, q \, S$.[^nasa-drag]
- **Drag coefficient.** $C_D = C_{D0} + C_L^2 / (\pi \, AR \, e)$. The second term is the drag that comes with making lift, called induced drag. $AR$ is the wing's aspect ratio and $e$ is its efficiency factor.[^nasa-induced]

In steady, level flight the wing's lift equals the airplane's weight. So for a given speed and mass, the first equation gives $C_L$, the third gives $C_D$, and the second gives the drag.

The air's density comes from NASA's model of the lower atmosphere.[^nasa-atmosphere] The airplane's numbers are made up for this page. They're typical of a light single-engine airplane, and they don't describe a real type.

```{code-cell} ipython3
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from learning.style import COLORS, set_plotly_style
from plotly.subplots import make_subplots

set_plotly_style()  # plots that suit the page in its light and dark themes
TEAL, PURPLE, ORANGE, BLUE, PINK = COLORS[:5]
GRID = "rgba(128, 128, 128, 0.35)"

G = 9.81  # m/s², the acceleration of gravity
S = 16.0  # m², wing area
AR = 7.5  # aspect ratio
E = 0.8  # efficiency factor
CD0 = 0.03  # drag coefficient at zero lift


def density(altitude):
    """Return the air's density in kg/m³ at an altitude in metres, below 11,000 m."""
    temperature = 15.04 - 0.00649 * altitude  # °C
    pressure = 101.29 * ((temperature + 273.1) / 288.08) ** 5.256  # kPa
    return pressure / (0.2869 * (temperature + 273.1))


def drag(airspeed, mass, altitude=0.0):
    """Return the drag in newtons, in level flight at an airspeed in m/s and a mass in kg."""
    q = density(altitude) * airspeed**2 / 2  # dynamic pressure, Pa
    cl = mass * G / (q * S)  # lift equals weight
    cd = CD0 + cl**2 / (np.pi * AR * E)
    return cd * q * S


print(f"Sea-level density: {density(0):.3f} kg/m³")
print(f"Drag at 70 m/s and 1,000 kg: {drag(70, 1000):.0f} N")
```

### One input per axis

The usual way to draw this is drag against airspeed, with one curve for each mass. Hover to read the curves:

```{code-cell} ipython3
speeds = np.arange(50, 91, 5.0)  # m/s
masses = np.arange(800, 1201, 100.0)  # kg
D = drag(speeds[None, :], masses[:, None])  # one row for each mass

fig = go.Figure()
for mass, row in zip(masses, D, strict=True):
    fig.add_scatter(x=speeds, y=row, name=f"{mass:.0f} kg", mode="lines+markers")
fig.update_layout(
    xaxis_title="Airspeed (m/s)",
    yaxis_title="Drag (N)",
    height=380,
    legend_title_text="Mass",
)
fig
```

Airspeed is easy to read here, because it has an axis. Mass is harder. To find the drag at 950 kg, you estimate a point between two curves, and toward 90 m/s the curves are so close together that it's hard to do.

## How a carpet plot is built

A carpet plot gives the second input room by sliding each curve sideways. Drag the slider. At 0, this is the chart above. Each step moves every curve a little further to the right than the curve before it, and joins the points that share an airspeed:

```{code-cell} ipython3
:tags: [hide-input]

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


def add_slider(fig, labels, titles, static: int, per_step: int, prefix: str = ""):
    """Add a slider that shows `per_step` traces for each step, after `static` traces."""
    steps = []
    for k, (label, title) in enumerate(zip(labels, titles, strict=True)):
        first = static + k * per_step
        visible = [
            i < static or first <= i < first + per_step for i in range(len(fig.data))
        ]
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
                currentvalue=dict(prefix=prefix, visible=bool(prefix)),
                bgcolor="rgba(128, 128, 128, 0.25)",
                bordercolor=GRID,
                tickcolor=GRID,
            )
        ],
        height=fig.layout.height + 70,
    )


slopes = np.linspace(0, SLOPE, 7)
fig = go.Figure([carpet(slope) for slope in slopes])
fig.update_layout(
    height=420,
    yaxis_title="Drag (N)",
    xaxis=dict(
        showticklabels=False, showgrid=False, range=[-0.5, cheater_x(90, 1200) + 0.5]
    ),
)
titles = ["Slide 0: every curve starts at the same place, as in the chart above"]
titles += [
    f"Slide {slope:.2f}: each mass's curve starts {slope:.2f} steps right of the last"
    for slope in slopes[1:]
]
add_slider(fig, [f"{slope:.2f}" for slope in slopes], titles, static=0, per_step=1)
fig
```

The teal lines are lines of constant airspeed, and the orange lines are lines of constant mass. Each input now has its own family of lines, and the two families cross in a grid.

The slide has a cost. Once the curves have moved, a position along the horizontal axis no longer means an airspeed, so the axis has no numbers. That's why this kind of carpet plot is "often called a cheater plot for the use of a phantom 'cheater' axis".[^wiki-carpet] The vertical axis is untouched: it still reads drag in newtons.

The amount of slide is yours to choose. It changes how open the carpet looks, and it doesn't change any value you read from it. Choose it so that "the intersections line up vertically", which puts the grid's corners on evenly spaced vertical lines.[^wiki-carpet]

## How to read a carpet plot

To read the drag at an airspeed and a mass:

1. Find the teal line for the airspeed. If the airspeed is between two lines, picture a line between them, the same share of the way across.
2. Do the same for the mass, with the orange lines.
3. Go to the place where the two cross.
4. Read straight across to the vertical axis.

Drag the slider to try five points. None of them is on a line of the grid:

```{code-cell} ipython3
:tags: [hide-input]

queries = [(72, 950), (57, 1150), (83, 820), (65, 1050), (78, 1180)]  # (m/s, kg)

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
    showlegend=False,
)
titles = []
for airspeed, mass in queries:
    x, y = cheater_x(airspeed, mass), drag(airspeed, mass)
    # The lines of constant airspeed and constant mass through the point
    fig.add_scattercarpet(
        a=[airspeed] * 21,
        b=np.linspace(800, 1200, 21),
        mode="lines",
        line=dict(color=TEAL, width=3),
    )
    fig.add_scattercarpet(
        a=np.linspace(50, 90, 21),
        b=[mass] * 21,
        mode="lines",
        line=dict(color=ORANGE, width=3),
    )
    fig.add_scatter(
        x=[-0.5, x], y=[y, y], mode="lines", line=dict(color=PURPLE, dash="dot")
    )
    fig.add_scattercarpet(
        a=[airspeed], b=[mass], mode="markers", marker=dict(size=13, color=PURPLE)
    )
    titles.append(f"{airspeed} m/s and {mass:,} kg cross at {y:.0f} N")
fig.update_traces(showlegend=False, hoverinfo="skip", selector=dict(mode="lines"))
fig.update_layout(
    height=420,
    hovermode="closest",
    showlegend=False,
    yaxis_title="Drag (N)",
    xaxis=dict(
        showticklabels=False, showgrid=False, range=[-0.5, cheater_x(90, 1200) + 0.5]
    ),
)
add_slider(
    fig, [f"{v} m/s, {m:,} kg" for v, m in queries], titles, static=2, per_step=4
)
fig
```

Reading between the lines is interpolation in two inputs at once, and it's what a carpet plot is for: it "can be used to more accurately interpolate data points" than a family of curves.[^wiki-carpet] This cell checks the reading for the first point against the equations. It interpolates between the four corners of the grid cell that the point is in, which is what your eye does:

```{code-cell} ipython3
def read_carpet(airspeed, mass):
    """Interpolate the grid of drag values, first along airspeed and then along mass."""
    along_speed = [np.interp(airspeed, speeds, row) for row in D]
    return np.interp(mass, masses, along_speed)


airspeed, mass = queries[0]
print(f"Read from the grid: {read_carpet(airspeed, mass):.1f} N")
print(f"From the equations: {drag(airspeed, mass):.1f} N")
```

## An airfoil's carpet

The drag example has an airplane's whole wing in two numbers, $C_{D0}$ and $e$. A carpet plot works just as well one level down, on the wing's cross-section: its airfoil.

An airfoil's lift depends on its shape and on how it meets the air. Two numbers stand in for those here:

- **Camber** is "a measure of the curvature of the airfoil".[^nasa-foilsim] In a four-digit NACA airfoil name, the first digit is the most camber, as a percentage of the chord, the airfoil's length from front to back. The second digit says where along the chord that is, in tenths. The last two digits are the thickness, as a percentage of the chord. A NACA 2412 has 2% camber, at 40% of the chord, and is 12% thick.[^wiki-naca]
- **Angle of attack** is "the angle between the chord line of the airfoil and the flight direction".[^nasa-incline]

NeuralFoil, by Peter Sharpe, is "a tool for rapid aerodynamics analysis of airfoils". It uses machine learning to give an airfoil's lift, drag and moment coefficients at an angle of attack and a Reynolds number, and its authors measure it at about 30 times the speed of XFoil, the program it's modeled on, for one analysis.[^neuralfoil] His AeroSandbox library supplies the airfoil shapes.[^aerosandbox] This cell fills a whole grid of angles and cambers:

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

That table is a function of two inputs, so it's a carpet. Drag the slider to change the camber. The airfoil on the left changes shape, and its line lights up on the carpet:

```{code-cell} ipython3
:tags: [hide-input]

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


fig = make_subplots(
    rows=1, cols=2, column_widths=[0.42, 0.58], horizontal_spacing=0.1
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
        f" and at 0° it's {CL[row][2]:.2f}"
    )
fig.update_layout(height=380, hovermode="closest", showlegend=False)
fig.update_xaxes(visible=False, row=1, col=1)
fig.update_yaxes(visible=False, scaleanchor="x", range=[-0.25, 0.25], row=1, col=1)
fig.update_xaxes(showticklabels=False, showgrid=False, row=1, col=2)
fig.update_yaxes(title_text="Lift coefficient", row=1, col=2)
add_slider(fig, [f"NACA {naca(c)}" for c in cambers], titles, static=1, per_step=2)
fig
```

The carpet shows two things at a glance. The teal lines are evenly spaced, because "the lift varies almost linearly for small angles of attack".[^nasa-incline] And the orange lines are the same shape, each higher than the last: camber adds lift at every angle. A symmetric airfoil, the NACA 0012, makes no lift at 0°, and a cambered one does.

### Pitch the airfoil

Press **Play** to tilt a NACA 2412 from −4° to 12°, or drag the slider. The arrows are its lift and its drag, and the dot is the same airfoil on the carpet. The drag arrow is drawn 30 times too long, or you couldn't see it:

```{code-cell} ipython3
:tags: [hide-input]

def pitched(points, alpha, pivot=(0.25, 0.0)):
    """Return points turned nose-up by an angle in degrees, about a pivot. The nose is on the left."""
    angle = np.radians(-alpha)
    turn = np.array(
        [[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]]
    )
    return (np.asarray(points) - pivot) @ turn.T + pivot


def arrow(start, end, color, **kwargs):
    """Return a scatter trace that draws an arrow between two points."""
    return go.Scatter(
        x=[start[0], end[0]],
        y=[start[1], end[1]],
        mode="lines+markers",
        line=dict(color=color, width=4),
        marker=dict(symbol="arrow", size=[0, 14], angleref="previous", color=color),
        hoverinfo="skip",
        **kwargs,
    )


def play_controls(labels, prefix, y=-0.12):
    """Return the layout for Play and Pause buttons and a slider with one step for each frame."""
    # A carpet isn't a trace that Plotly can move between frames, so each frame redraws the figure
    go_to = dict(
        frame=dict(duration=0, redraw=True),
        mode="immediate",
        transition=dict(duration=0),
    )
    play = dict(
        frame=dict(duration=70, redraw=True),
        fromcurrent=True,
        transition=dict(duration=0),
    )
    return dict(
        updatemenus=[
            dict(
                type="buttons",
                direction="left",
                x=0,
                y=y,
                xanchor="left",
                yanchor="top",
                pad=dict(t=8),
                bgcolor="rgba(128, 128, 128, 0.25)",
                bordercolor=GRID,
                buttons=[
                    dict(label="▶ Play", method="animate", args=[None, play]),
                    dict(label="❚❚ Pause", method="animate", args=[[None], go_to]),
                ],
            )
        ],
        sliders=[
            dict(
                steps=[
                    dict(label=label, method="animate", args=[[label], go_to])
                    for label in labels
                ],
                x=0.4,
                len=0.6,
                y=y,
                yanchor="top",
                pad=dict(t=8),
                currentvalue=dict(prefix=prefix, font=dict(size=12)),
                bgcolor="rgba(128, 128, 128, 0.25)",
                bordercolor=GRID,
                tickcolor=GRID,
            )
        ],
    )


sweep = np.arange(-4, 12.1, 0.5)
angle_labels = [f"{alpha:+.1f}°" for alpha in sweep]
swept = nf.get_aero_from_airfoil(airfoils[2], alpha=sweep, Re=REYNOLDS)
outline = airfoils[2].coordinates


def pitch_traces(k):
    """Return the moving traces at step k of the sweep: the airfoil, two arrows and the dot."""
    alpha, cl, cd = sweep[k], swept["CL"][k], swept["CD"][k]
    shape = pitched(outline, alpha)
    return [
        go.Scatter(
            x=shape[:, 0],
            y=shape[:, 1],
            mode="lines",
            fill="toself",
            line=dict(color=ORANGE),
            hoverinfo="skip",
        ),
        arrow((0.25, 0), (0.25, 0.35 * cl), TEAL),  # lift, across the airflow
        arrow(
            (0.25, 0), (0.25 + 0.35 * 30 * cd, 0), PINK
        ),  # drag, along the airflow
        go.Scatter(
            x=[section_x(alpha, 2)],
            y=[cl],
            mode="markers",
            marker=dict(size=14, color=PURPLE),
            hoverinfo="skip",
        ),
    ]


fig = make_subplots(
    rows=1, cols=2, column_widths=[0.42, 0.58], horizontal_spacing=0.1
)
fig.add_trace(section_carpet(), row=1, col=2)
for y in (-0.3, -0.1, 0.1, 0.3, 0.5):  # the oncoming air
    fig.add_trace(arrow((-0.55, y), (-0.3, y), GRID), row=1, col=1)
for trace, column in zip(pitch_traces(0), (1, 1, 1, 2), strict=True):
    fig.add_trace(trace, row=1, col=column)
moving = list(range(len(fig.data) - 4, len(fig.data)))
fig.frames = [
    go.Frame(
        name=angle_labels[k],
        data=pitch_traces(k),
        traces=moving,
        layout=dict(
            title_text=f"NACA 2412 at {sweep[k]:+.1f}°: lift coefficient {swept['CL'][k]:.2f},"
            f" drag coefficient {swept['CD'][k]:.4f}"
        ),
    )
    for k in range(sweep.size)
]
fig.update_layout(
    title=dict(text=fig.frames[0].layout.title.text, font=dict(size=14)),
    height=440,
    hovermode="closest",
    showlegend=False,
    margin=dict(b=90),
    **play_controls(angle_labels, "Angle of attack "),
)
fig.update_xaxes(visible=False, range=[-0.6, 1.15], row=1, col=1)
fig.update_yaxes(visible=False, scaleanchor="x", range=[-0.45, 0.65], row=1, col=1)
fig.update_xaxes(showticklabels=False, showgrid=False, row=1, col=2)
fig.update_yaxes(title_text="Lift coefficient", row=1, col=2)
fig
```

Lift grows steadily with the angle, and drag grows faster the further the airfoil tilts. The carpet stops at 12° on purpose. Tilt a wing far enough and the flow separates from it, which is why "aircraft wings will abruptly lose lift at high inclination to the flow".[^nasa-incline] Past that point two angles give the same lift, and the carpet's lines would cross.

### A carpet doesn't have to be a table

The grid of a carpet is two families of lines, and nothing says they have to come from a table of test points. Any curved grid works. This is how to draw the air moving around an airfoil.

Lorena Barba's AeroPython course builds up to this picture in Python: "we can generate the flow around some airfoils starting with the flow around 2D cylinders".[^aeropython] The flow around a spinning cylinder has a formula. Joukowski's mapping function, $z + 1/z$, "converts a circular cylinder into a family of airfoil shapes", and it carries the flow along with the shape.[^nasa-foilsim] The spin isn't free to choose. The Kutta condition says the airfoil makes enough circulation "to move the rear stagnation point on the airfoil to the trailing edge".[^nasa-foilsim]

So make a grid of circles and spokes around the cylinder, and send it through the mapping. The circles and spokes become a carpet's two families of lines, wrapped around the airfoil. Plotly's `Contourcarpet` then draws the streamlines on that grid. Drag the slider to change the angle of attack:

```{code-cell} ipython3
:tags: [hide-input]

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


def stream_function(alpha):
    """Return the stream function on the grid, and the lift coefficient, at an angle in degrees."""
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
add_slider(fig, [f"{alpha}°" for alpha in flow_angles], titles, static=0, per_step=3)
fig
```

The faint grey grid is the carpet, and the teal lines are contours on it. The lift follows from the circulation: for a spinning cylinder it's the air's density times its speed times the circulation.[^nasa-foilcyl] Plotly's own carpet tutorial ends with the same kind of picture.[^plotly-carpet-contour]

## What a carpet plot shows

A carpet plot is more than a lookup table. Its shape says how the two inputs trade against each other.

### Fly across the carpet

A point on the carpet is one moment of flight, and a flight is a path across it. Press a button to fly one of three paths. The airplane on the left tilts with its angle of attack and carries its four forces, and the dot on the right is where it is on the drag carpet. The picture exaggerates what's small: the tilt is drawn 5 times too large, and the drag and thrust arrows 4 times too long. The title gives the true numbers:

```{code-cell} ipython3
:tags: [hide-input]

# The airplane from the side, nose to the left: fuselage, fin and wing
FUSELAGE = [(-1.0, 0.0), (-0.85, 0.09), (-0.45, 0.17), (-0.2, 0.17), (0.2, 0.1), (1.0, 0.05), (1.0, 0.0), (0.2, -0.08), (-0.6, -0.1), (-0.9, -0.06), (-1.0, 0.0)]  # fmt: skip
FIN = [(0.72, 0.06), (0.95, 0.42), (1.08, 0.42), (1.0, 0.04), (0.72, 0.06)]
WING = [(-0.42, -0.03), (0.02, -0.06), (0.02, -0.02), (-0.42, 0.02), (-0.42, -0.03)]

fine_alphas = np.linspace(-4, 12, 161)
fine_cl = nf.get_aero_from_airfoil(airfoils[2], alpha=fine_alphas, Re=REYNOLDS)["CL"]

PATHS = {
    "Speed up": (np.linspace(50, 90, 30), np.full(30, 1000.0)),
    "Burn fuel": (np.full(30, 60.0), np.linspace(1200, 800, 30)),
    "Cruise": (np.linspace(60, 90, 30), np.linspace(1200, 900, 30)),
}
NEWTONS = 1 / 12_000  # how long an arrow is drawn for each newton
TILT = 5  # the airplane's tilt is drawn 5 times too large, so you can see it


def flight_traces(airspeeds, path_masses, k):
    """Return the moving traces at step k of a path: the airplane, four arrows, the trail and the dot."""
    airspeed, mass = airspeeds[k], path_masses[k]
    force = drag(airspeed, mass)
    cl = mass * G / (density(0) * airspeed**2 / 2 * S)
    alpha = np.interp(
        cl, fine_cl, fine_alphas
    )  # the angle at which the airfoil gives that lift
    parts = [
        pitched(part, TILT * alpha, pivot=(-0.2, 0.0))
        for part in (FUSELAGE, FIN, WING)
    ]
    x = np.concatenate([np.append(part[:, 0], np.nan) for part in parts])
    y = np.concatenate([np.append(part[:, 1], np.nan) for part in parts])
    weight = mass * G * NEWTONS
    thrust = force * NEWTONS * 4  # drag and thrust are drawn 4 times too long
    return (
        [
            go.Scatter(
                x=x,
                y=y,
                mode="lines",
                fill="toself",
                line=dict(color=ORANGE),
                hoverinfo="skip",
            ),
            arrow((-0.2, 0), (-0.2, weight), TEAL),  # lift
            arrow((-0.2, 0), (-0.2, -weight), BLUE),  # weight
            arrow((-0.2, 0), (-0.2 + thrust, 0), PINK),  # drag
            arrow((-0.2, 0), (-0.2 - thrust, 0), PURPLE),  # thrust
            go.Scatter(
                x=cheater_x(airspeeds[: k + 1], path_masses[: k + 1]),
                y=drag(airspeeds[: k + 1], path_masses[: k + 1]),
                mode="lines",
                line=dict(color=PURPLE, width=3),
                hoverinfo="skip",
            ),
            go.Scatter(
                x=[cheater_x(airspeed, mass)],
                y=[force],
                mode="markers",
                marker=dict(size=14, color=PURPLE),
                hoverinfo="skip",
            ),
        ],
        f"{airspeed:.0f} m/s at {mass:,.0f} kg: {alpha:+.1f}° angle of attack, {force:,.0f} N of drag",
    )


fig = make_subplots(
    rows=1, cols=2, column_widths=[0.42, 0.58], horizontal_spacing=0.1
)
fig.add_trace(carpet(), row=1, col=2)
first, title = flight_traces(*PATHS["Speed up"], 0)
for trace, column in zip(first, (1, 1, 1, 1, 1, 2, 2), strict=True):
    fig.add_trace(trace, row=1, col=column)
moving = list(range(1, len(fig.data)))

frames = []
for name, (airspeeds, path_masses) in PATHS.items():
    for k in range(airspeeds.size):
        data, text = flight_traces(airspeeds, path_masses, k)
        frames.append(
            go.Frame(
                name=f"{name} {k}",
                group=name,
                data=data,
                traces=moving,
                layout=dict(title_text=text),
            )
        )
fig.frames = frames

play = dict(
    frame=dict(duration=90, redraw=True),
    transition=dict(duration=0),
    mode="immediate",
)
fig.update_layout(
    title=dict(text=title, font=dict(size=14)),
    height=470,
    hovermode="closest",
    showlegend=False,
    margin=dict(b=80),
    updatemenus=[
        dict(
            type="buttons",
            direction="left",
            x=0,
            y=-0.08,
            xanchor="left",
            yanchor="top",
            pad=dict(t=8),
            bgcolor="rgba(128, 128, 128, 0.25)",
            bordercolor=GRID,
            buttons=[
                dict(label=f"▶ {name}", method="animate", args=[name, play])
                for name in PATHS
            ]
            + [
                dict(
                    label="❚❚ Pause",
                    method="animate",
                    args=[[None], dict(mode="immediate")],
                )
            ],
        )
    ],
    annotations=[
        dict(
            text=text,
            x=x,
            y=y,
            xref="x",
            yref="y",
            showarrow=False,
            font=dict(color=color, size=12),
        )
        for text, x, y, color in (
            ("Lift", -0.2, 1.08, TEAL),
            ("Weight", -0.2, -1.08, BLUE),
            ("Drag", 0.95, -0.2, PINK),
            ("Thrust", -1.15, -0.2, PURPLE),
        )
    ],
)
fig.update_xaxes(visible=False, range=[-1.5, 1.3], row=1, col=1)
fig.update_yaxes(visible=False, scaleanchor="x", range=[-1.2, 1.2], row=1, col=1)
fig.update_xaxes(
    showticklabels=False,
    showgrid=False,
    range=[-1.2, cheater_x(90, 1200) + 0.5],
    row=1,
    col=2,
)
fig.update_yaxes(title_text="Drag (N)", row=1, col=2)
fig
```

The three paths cross the carpet in three ways:

- **Speed up** holds the mass and runs up a line of constant mass. The drag climbs steeply, and the nose comes down, because a faster wing needs a smaller angle of attack to make the same lift.
- **Burn fuel** holds the airspeed and runs back along a line of constant airspeed. The drag falls a little as the weight comes off.
- **Cruise** does both at once and cuts across the grid. No single line of the carpet describes it, which is the reason to draw both families.

The angle of attack comes from the airfoil carpet above: the airplane needs a lift coefficient, and the NACA 2412's line gives the angle that makes it. That treats the whole wing as its airfoil, which is a simplification.

### Lines and limits on the carpet

Anything that depends on the same two inputs can be drawn on the carpet. This chart adds two things:

- The purple lines are contours of the lift-to-drag ratio, which in level flight is the weight divided by the drag.[^nasa-ld] Along each one the ratio has the value on its label.
- The dashed line is a limit: an engine that gives 2,000 N of thrust. The vertical axis is a real axis, so a limit on drag is a horizontal line. The airplane can hold level flight only at the parts of the carpet under it.

Drag the slider to climb. The density falls with altitude, so the same airspeed gives less dynamic pressure, and the carpet changes shape:

```{code-cell} ipython3
:tags: [hide-input]

THRUST = 2000  # N, taken as the same at every altitude to keep the example short
altitudes = [0, 1000, 2000, 3000]  # m

fig = go.Figure()
fig.add_scatter(
    x=[-0.5, cheater_x(90, 1200) + 0.5],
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
    fastest = np.interp(THRUST, drag(speeds, 1000, altitude), speeds)
    titles.append(
        f"{altitude:,} m: density {density(altitude):.3f} kg/m³,"
        f" and 2,000 N holds {fastest:.1f} m/s at 1,000 kg"
    )
fig.update_layout(
    height=420,
    hovermode="closest",
    showlegend=False,
    yaxis=dict(title="Drag (N)", range=[700, 2900]),
    xaxis=dict(
        showticklabels=False, showgrid=False, range=[-0.5, cheater_x(90, 1200) + 0.5]
    ),
)
add_slider(fig, [f"{h:,} m" for h in altitudes], titles, static=1, per_step=2)
fig
```

The speeds on this page are true airspeeds, the speed of the airplane through the air. In thinner air the same true airspeed takes less thrust at these speeds, so the fastest speed under the limit rises with altitude.

### Two real axes

A cheater plot has one output, on the vertical axis. If you care about two outputs, put the second on the horizontal axis in place of the cheater axis. This is a four-variable carpet plot: two inputs, drawn as the two families of lines, and two outputs, one on each axis.[^wiki-carpet]

This one plots the lift-to-drag ratio against the power needed to fly, which is the drag times the airspeed.[^nasa-ld]

```{code-cell} ipython3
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
)
fig
```

Both axes have numbers now, so you can read either output for any airspeed and mass.

## Flight test points on a carpet

The carpets above come from equations. A flight test measures the same quantity at a set of test points, and a carpet is a way to compare the two: draw the prediction as the carpet, and the measurements as dots on it.

This cell makes up a flight's worth of test points. Each is a steady, level run at one airspeed and one mass, with the drag taken from the equations plus a random error. The masses fall through the flight as fuel burns.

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

Each dot is at its point's airspeed and mass, and at the height of the measured drag. Its stem runs down to the carpet, which is the prediction for that point, so the stem's length is the error. Hover on a dot to read it:

```{code-cell} ipython3
:tags: [hide-input]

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
    xaxis=dict(
        showticklabels=False, showgrid=False, range=[-0.5, cheater_x(90, 1200) + 0.5]
    ),
)
flight_carpet = fig  # kept for the last section
fig
```

Every dot is above the carpet, by about the same share of the drag. An error with that pattern points at the model, not at the measurements: the airplane has more drag than the equations say.

```{code-cell} ipython3
ratio = (points["drag"] / points["predicted_drag"]).mean()
print(f"Measured drag is {ratio - 1:.1%} above the prediction, on average")
```

## Plot a carpet plot in Python

Plotly, a charting library for Python, draws carpet plots with three kinds of trace:[^plotly-carpet][^plotly-scattercarpet][^plotly-contourcarpet]

- `Carpet` draws the grid. `a` and `b` are the values of the two inputs, and `y` is the output at each pair. If you leave `x` out, "the plot is a cheater plot and the xaxis is hidden by default".[^plotly-carpet-ref]
- `Scattercarpet` draws points and lines on a carpet. You give it `a` and `b`, not `x` and `y`, and it finds the place.
- `Contourcarpet` draws contours of another quantity on a carpet.

This is the drag carpet again, in the fewest lines. With `x` left out, Plotly makes the cheater axis itself. `cheaterslope` sets how far each row slides, and which way:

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

The earlier charts on this page pass `x` as well, so that ordinary traces, such as the dotted line to the axis, can share the carpet's coordinates.

## Put a carpet plot in a Nominal workbook

A carpet in a notebook shows one flight. In Nominal, the same figure sits in a workbook beside the flight's channels. For now you add a carpet to a workbook by hand, from the figure's JSON.

Plotly writes any figure as JSON, with its traces and its layout:[^plotly-json]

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

In the workbook, add a panel, select **Plotly**, and give the panel that JSON. Nominal's documentation has the panel's settings, and says where Plotly panels are available.[^nominal-plotly] A carpet added this way is a picture of the flight you exported. It doesn't update when new data arrives, so export it again after the next flight.

The test points themselves belong in Nominal as channels, so the workbook can plot them against time next to the carpet. Nominal stores each channel against time, and each test point already has the time it was flown. This uploads the points to the airplane's asset with the [Nominal Python Client](https://dev.nominal.io/python/), and creates the workbook. It needs a `default` profile, which [Running the notebooks](../notebooks/running.md) covers:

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

Open the URL that the code prints. With the carpet in one panel, plot `airspeed` and `error` against time in another, and each dot on the carpet has the minutes of flight it came from.[^nominal-workbooks]

## Questions

### What is a carpet plot?

A carpet plot shows how two or more independent variables affect one or more dependent variables, in a two-dimensional plot. It draws a family of lines for each independent variable, and the two families cross to form a grid.[^wiki-carpet]

### What is a cheater plot?

A cheater plot is a carpet plot with one dependent variable. Its vertical axis is real. Its horizontal axis is a phantom "cheater" axis with no units: each line is shifted sideways along it so that the two families of lines open into a grid.[^wiki-carpet][^plotly-carpet-ref]

### How do you read a carpet plot?

Find the line for your value of the first variable, and the line for your value of the second. Where the two cross, read across to the vertical axis. For a value between two lines, picture a line between them. A carpet plot makes this kind of interpolation easier than a family of curves does.[^wiki-carpet]

### What is a four-variable carpet plot?

It's a carpet plot with two dependent variables, one on each axis, in place of a cheater axis. The two families of lines are still the two independent variables. You read both dependent variables at the place where the lines cross.[^wiki-carpet]

### What are carpet plots used for?

They're common in aeronautics and in materials science, for quantities that depend on two inputs. In materials science they show a laminate's elastic modulus and Poisson's ratio against the share of its plies at each angle.[^wiki-carpet]

### How do you make a carpet plot in Python?

Use Plotly's `Carpet` trace. Give it the two inputs as `a` and `b` and the output as `y`. Leave `x` out for a cheater plot. Add points and lines with `Scattercarpet`, and contours with `Contourcarpet`.[^plotly-carpet][^plotly-carpet-ref][^plotly-scattercarpet][^plotly-contourcarpet]

## Further reading

- NASA Glenn Research Center, [Beginner's Guide to Aeronautics](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/), for the lift and drag equations this page uses.
- D. P. Raymer, *Aircraft Design: A Conceptual Approach*, AIAA, a standard textbook that uses carpet plots to size an aircraft.
- L. A. Barba and O. Mesnard, [AeroPython](https://github.com/barbagroup/AeroPython), a course of Jupyter notebooks that builds the flow around an airfoil from sources, vortices and panels.
- P. Sharpe, [NeuralFoil](https://github.com/peterdsharpe/NeuralFoil) and [AeroSandbox](https://github.com/peterdsharpe/AeroSandbox), for airfoil and aircraft analysis in Python.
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
