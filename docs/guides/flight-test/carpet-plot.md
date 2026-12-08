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

Every chart on this page is interactive: hover to read values, and drag the sliders. {download}`Download this page as a notebook <carpet-plot.md>` to run its code in JupyterLab. [Running the notebooks](../notebooks/running.md) explains how to set it up.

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

## What a carpet plot shows

A carpet plot is more than a lookup table. Its shape says how the two inputs trade against each other.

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
[^plotly-carpet]: Plotly, ["Carpet Plots in Python"](https://plotly.com/python/carpet-plot/). Retrieved 2026-12-08.
[^plotly-carpet-ref]: Plotly, ["Carpet traces in Python"](https://plotly.com/python/reference/carpet/), figure reference, attribute `x`. Retrieved 2026-12-08.
[^plotly-scattercarpet]: Plotly, ["Scattercarpet traces in Python"](https://plotly.com/python/reference/scattercarpet/), figure reference. Retrieved 2026-12-08.
[^plotly-contourcarpet]: Plotly, ["Contourcarpet traces in Python"](https://plotly.com/python/reference/contourcarpet/), figure reference. Retrieved 2026-12-08.
[^plotly-json]: Plotly, ["plotly.graph_objects.Figure"](https://plotly.com/python-api-reference/generated/plotly.graph_objects.Figure.html), Python API reference, methods `to_json` and `write_json`. Retrieved 2026-12-08.
[^nominal-plotly]: Nominal, ["Plotly panels"](https://docs.nominal.io/core/documentation/platform/workbooks/plotly-panels), Nominal documentation, which needs a sign-in. Retrieved 2026-12-08.
[^nominal-workbooks]: Nominal, ["Workbooks"](https://dev.nominal.io/platform/workbooks/). Retrieved 2026-12-08.
