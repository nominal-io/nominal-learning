---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# What is a V-n diagram, and how do you read one?

{.lead}
A V-n diagram is a chart of an airplane's airspeed, V, against its load factor, n. It shows how much load factor can be safely achieved at each airspeed.[^wiki-envelope] The closed line on the chart is the flight envelope. The airplane's structure has to be strong enough at every combination of airspeed and load factor on and inside that line.[^cfr-25-333] This page builds a V-n diagram in Python, one edge at a time.

Every chart on this page is interactive: hover to read values, press the buttons, and drag the slider. {download}`Download this page as a notebook <vn-diagram.md>` to run its code in JupyterLab. [Running the notebooks](../notebooks/running.md) explains how to set it up.

```{youtube-short} M7pSwhUkCKc
:title: V-n diagrams, explained
:length: 2:51
:uploaded: 2026-12-21T13:46:54-05:00
:description: How to read a V-n diagram, with the stall line, the limit load factor, an autopilot's limits, a Cessna 172S, an Extra 330SC and the airliner rule as examples.
```

## The short answer

Load factor is the airplane's lift divided by its weight. In straight and level flight it's 1.[^wiki-load-factor] A V-n diagram puts airspeed along the bottom and load factor up the side, and draws a line around the combinations the airplane is designed for.

| Edge of the envelope | What sets it |
| --- | --- |
| Left, curving up | The stall. Below this speed, the wing can't make enough lift to reach that load factor.[^cfr-23-333] |
| Top | The positive limit maneuvering load factor.[^cfr-23-337] |
| Right | The design dive speed, $V_D$.[^cfr-23-333] |
| Bottom | The negative limit maneuvering load factor, and the stall with the wing lifting downward.[^cfr-23-333][^cfr-23-337] |

A point inside the line is a combination the structure is designed for. A point above the stall line can't be held, because the wing stalls first. A point past the other three edges is outside what the structure was shown to carry.

## Load factor

Load factor is a ratio of two forces:[^wiki-load-factor]

$$n = \frac{L}{W}$$

where $L$ is lift and $W$ is weight. It has no units, and people call its units "g". At a load factor of 2, everyone on board feels twice their normal weight.[^wiki-load-factor]

Load factor rises above 1 in a turn and in a pull-up. In a balanced turn at a bank angle $\theta$, it's $1/\cos\theta$, so a turn at 60° of bank is a load factor of 2.[^wiki-load-factor] Pushing the nose down sharply makes the lift act downward, and the load factor goes negative.[^wiki-load-factor]

## The example airplane

The example is a small airplane, about the size of a Cessna 172R. Its weight of 2,450 lb, wing area of 174 square feet and wingspan are a 172R's.[^wiki-172] Its lift coefficients and its lift-curve slope are made up for this page, so don't use its results for a real airplane.

The page works in pounds, feet and knots, because the regulation it uses writes its formulas in those units.[^cfr-23-335][^cfr-23-341]

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from learning.style import COLORS, set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes

KNOT = 1.68781  # feet per second in one knot
RHO = (
    1.225 / 515.379
)  # air density at sea level: kg per cubic metre, to slugs per cubic foot
G = 32.174  # gravity, feet per second squared

WEIGHT = 2450.0  # design maximum takeoff weight, lb
WING_AREA = 174.0  # square feet
SPAN = 36.08  # feet
CL_MAX = 1.6  # the most lift coefficient the wing can make, flaps up (made up)
CL_MIN = -1.0  # the most it can make lifting downward (made up)
LIFT_SLOPE = 5.0  # lift coefficient per radian of angle of attack (made up)

print(f"wing loading: {WEIGHT / WING_AREA:.1f} lb per square foot")
```

The air density is the International Standard Atmosphere's value at sea level, 1.225 kg per cubic metre.[^wiki-isa]

## The left edge: the stall

The lift equation gives a wing's lift from the air density $\rho$, the airspeed $V$, the wing area $S$ and the lift coefficient $C_L$:[^nasa-lift]

$$L = \tfrac{1}{2}\,\rho\,V^2\,S\,C_L$$

A wing has a largest lift coefficient, $C_{L,\max}$. At that value, lift grows only with the square of airspeed. Divide by weight, and the most load factor the wing can make at an airspeed is:

$$n_{\max} = \frac{\rho\,V^2\,S\,C_{L,\max}}{2\,W}$$

The stall speed $V_S$ is the airspeed where this equals 1. Put $V_S$ into the equation and it becomes:

$$n_{\max} = \left(\frac{V}{V_S}\right)^2$$

So the stall speed rises with the square root of the load factor. At a load factor of 2, the airplane stalls at 1.41 times its level-flight stall speed.[^wiki-load-factor]

```{code-cell} ipython3
def stall_speed(weight, cl):
    """The stall speed in knots, at 1 g, for a weight in lb and a largest lift coefficient."""
    return np.sqrt(2 * weight / (RHO * WING_AREA * abs(cl))) / KNOT


vs = stall_speed(WEIGHT, CL_MAX)
print(f"stall speed at 1 g: {vs:.1f} knots")
for n in [1, 2, 3, 3.8]:
    print(f"load factor {n}: stalls below {vs * np.sqrt(n):5.1f} knots")
```

Plotted, this is a curve that starts at zero and climbs with the square of airspeed. Above the curve, the wing has stalled. Hover on the curve to read the most load factor the wing can make at each airspeed.

```{code-cell} ipython3
:tags: [hide-input]

speeds = np.linspace(0, 130, 131)
fig = go.Figure(
    go.Scatter(
        x=speeds,
        y=(speeds / vs) ** 2,
        mode="lines",
        name="Stall line",
        line=dict(color=COLORS[0], width=3),
        hovertemplate="%{x:.0f} knots: at most %{y:.2f} g<extra></extra>",
    )
)
fig.add_hline(y=1, line_dash="dot", line_color="rgba(128, 128, 128, 0.6)")
fig.add_annotation(
    x=118, y=1, text="level flight, n = 1", showarrow=False, yshift=12
)
fig.add_annotation(x=35, y=4.5, text="the wing has stalled", showarrow=False)
fig.add_annotation(x=105, y=2.2, text="the wing can fly here", showarrow=False)
fig.update_layout(
    title_text="The stall line: the most load factor the wing can make",
    title_font_size=14,
    height=420,
    xaxis_title_text="Airspeed (knots)",
    yaxis_title_text="Load factor, n",
    yaxis_range=[0, 6.5],
    showlegend=False,
)
fig
```

## The top edge: the limit load factor

The stall line keeps climbing, and the structure can't. A regulation sets the load factor the structure must be designed for. The numbers below are from Part 23 of the US airworthiness rules as it stood on 3 January 2017, which gave a fixed number for each category of small airplane.[^cfr-23-337]

| Category | What it's for | Positive limit load factor | Negative limit load factor |
| --- | --- | ---: | ---: |
| Normal | Nonacrobatic flying, with turns of up to 60° of bank[^cfr-23-3] | 2.1 + 24,000 ÷ (W + 10,000), and no more than 3.8 is needed | 0.4 times the positive |
| Utility | Limited acrobatics, with turns of up to 90° of bank[^cfr-23-3] | 4.4 | 0.4 times the positive |
| Acrobatic | Use without those restrictions[^cfr-23-3] | 6.0 | 0.5 times the positive |

$W$ is the design maximum takeoff weight in pounds.[^cfr-23-337] For the example airplane, the formula gives more than 3.8, so its limit is 3.8:

```{code-cell} ipython3
formula = 2.1 + 24000 / (WEIGHT + 10000)
n_limit = min(3.8, formula)
print(f"the formula gives {formula:.2f}, so the positive limit is {n_limit}")
print(f"the negative limit is {-0.4 * n_limit:.2f}")
```

Part 23 today doesn't list these numbers. It asks the applicant to determine the structural design envelope, which includes the design maneuvering load factors.[^cfr-23-2200] The rule for large transport airplanes, Part 25, still gives numbers: the positive limit is the same formula, held between 2.5 and 3.8, and the negative limit is −1.0 up to the design cruising speed.[^cfr-25-337]

### Limit load and ultimate load

The number on the diagram is a limit load factor. Limit loads are the maximum loads to be expected in service.[^cfr-25-301] The structure must support limit loads without detrimental permanent deformation.[^cfr-25-305]

Ultimate loads are limit loads multiplied by a factor of safety of 1.5.[^cfr-25-301][^cfr-25-303] The structure must support ultimate loads without failure for at least 3 seconds.[^cfr-25-305] For a limit of 3.8, the ultimate load factor is 5.7.

| | Limit load | Ultimate load |
| --- | --- | --- |
| What it is | The maximum expected in service | Limit load times 1.5 |
| What the structure must do | Carry it with no detrimental permanent deformation | Carry it without failure for at least 3 seconds |
| For the example airplane | 3.8 | 5.7 |

## The corner: maneuvering speed

The stall line meets the top edge at one airspeed. The regulation calls it the design maneuvering speed, $V_A$, and says it may not be less than:[^cfr-23-335]

$$V_A = V_S\,\sqrt{n}$$

where $V_S$ is the stall speed with flaps retracted at the design weight, and $n$ is the limit maneuvering load factor.[^cfr-23-335]

```{code-cell} ipython3
va = vs * np.sqrt(n_limit)
print(f"maneuvering speed: {va:.1f} knots")
```

Below this airspeed, the wing stalls before the load factor reaches the limit. Above it, the wing can make more lift than the structure is designed for.

Maneuvering speed doesn't protect the airplane from every control input. The US rules say that flying at or below it "does not allow a pilot to make multiple large control inputs in one airplane axis or single full control inputs in more than one airplane axis at a time".[^wiki-maneuvering]

## The right edge: the design speeds

Two more airspeeds finish the envelope. The regulation gives the least value each may have, from the wing loading $W/S$ in pounds per square foot:[^cfr-23-335]

| Airspeed | Least value, in knots |
| --- | --- |
| Design cruising speed, $V_C$ | $33\sqrt{W/S}$ for the normal and utility categories, and $36\sqrt{W/S}$ for the acrobatic category |
| Design dive speed, $V_D$ | 1.40 times the least $V_C$ for the normal category, 1.50 times for utility, and 1.55 times for acrobatic |

The regulation lowers these multipliers for wing loadings above 20 pounds per square foot.[^cfr-23-335] The example airplane's is below that. The design airspeeds are equivalent airspeeds.[^cfr-23-335]

The positive limit load factor holds at speeds up to $V_D$. The negative limit holds at $V_C$. From $V_C$ to $V_D$, the negative limit changes in a straight line: to 0 for the normal category, and to −1.0 for the utility and acrobatic categories.[^cfr-23-333]

```{code-cell} ipython3
# For each category: the positive limit (None means the weight formula), the negative limit as a share
# of it, the multipliers for the least design cruising and dive speeds, and the negative limit at the
# dive speed. The speed multipliers are for wing loadings up to 20 lb per square foot.
CATEGORIES = {
    "Normal": dict(n_pos=None, neg_share=0.4, vc=33, vd=1.40, n_vd=0.0),
    "Utility": dict(n_pos=4.4, neg_share=0.4, vc=33, vd=1.50, n_vd=-1.0),
    "Acrobatic": dict(n_pos=6.0, neg_share=0.5, vc=36, vd=1.55, n_vd=-1.0),
}


def corners(category="Normal", weight=WEIGHT):
    """The airspeeds (knots) and load factors at the corners of the envelope.

    The limits and the design speeds come from the design weight. The stall speeds come from `weight`,
    the airplane's weight on the day.
    """
    c = CATEGORIES[category]
    n_pos = c["n_pos"] or min(3.8, 2.1 + 24000 / (WEIGHT + 10000))
    n_neg = -c["neg_share"] * n_pos
    vs = stall_speed(weight, CL_MAX)
    vs_neg = stall_speed(weight, CL_MIN)
    vc = c["vc"] * np.sqrt(WEIGHT / WING_AREA)
    return dict(
        n_pos=n_pos,
        n_neg=n_neg,
        n_vd=c["n_vd"],
        vs=vs,
        vs_neg=vs_neg,
        va=vs * np.sqrt(n_pos),  # where the stall line meets the top edge
        v_neg=vs_neg
        * np.sqrt(-n_neg),  # where the negative stall line meets the bottom edge
        vc=vc,
        vd=c["vd"] * vc,
    )


k = corners()
print(f"design cruising speed: {k['vc']:.1f} knots")
print(f"design dive speed:     {k['vd']:.1f} knots")
```

## The whole envelope

The envelope is a closed line through those corners. It runs up the stall line, across the top to the dive speed, down, back along the bottom, and down the negative stall line to zero.

```{code-cell} ipython3
def envelope(category="Normal", weight=WEIGHT, points=40):
    """The envelope as a closed line: airspeeds in knots, and load factors."""
    k = corners(category, weight)
    up = np.linspace(0, k["va"], points)  # along the positive stall line
    back = np.linspace(k["v_neg"], 0, points)  # along the negative stall line
    v = np.concatenate([up, [k["vd"], k["vd"], k["vc"]], back])
    n = np.concatenate(
        [
            (up / k["vs"]) ** 2,
            [k["n_pos"], k["n_vd"], k["n_neg"]],
            -((back / k["vs_neg"]) ** 2),
        ]
    )
    return v, n
```

Press a button to switch category. The acrobatic envelope is taller and reaches further to the right. Hover on a dot to read the airspeed at that corner.

```{code-cell} ipython3
:tags: [hide-input]

def marks(category="Normal", weight=WEIGHT):
    """The three named airspeeds, each on the top edge."""
    k = corners(category, weight)
    return [k["va"], k["vc"], k["vd"]], [k["n_pos"]] * 3


def envelope_title(category):
    k = corners(category)
    return f"{category} category: {k['n_neg']:.2f} to {k['n_pos']:.1f} g, up to {k['vd']:.0f} knots"


v, n = envelope()
mx, my = marks()
fig = go.Figure(
    [
        go.Scatter(
            x=v,
            y=n,
            mode="lines",
            fill="toself",
            fillcolor="rgba(0, 204, 150, 0.12)",
            line=dict(color=COLORS[0], width=3),
            name="Envelope",
            hovertemplate="%{x:.0f} knots, %{y:.2f} g<extra></extra>",
        ),
        go.Scatter(
            x=mx,
            y=my,
            mode="markers+text",
            text=["V<sub>A</sub>", "V<sub>C</sub>", "V<sub>D</sub>"],
            textposition="top center",
            marker=dict(color=COLORS[2], size=11),
            name="Design speeds",
            hovertemplate="%{x:.0f} knots<extra></extra>",
        ),
    ]
)


def button(category):
    """A button that redraws the envelope and its dots for one category."""
    v, n = envelope(category)
    mx, my = marks(category)
    return dict(
        label=category,
        method="update",
        args=[
            dict(x=[v, mx], y=[n, my]),
            {"title.text": envelope_title(category)},
            [0, 1],
        ],
    )


fig.add_hline(y=1, line_dash="dot", line_color="rgba(128, 128, 128, 0.6)")
fig.update_layout(
    title_text=envelope_title("Normal"),
    title_font_size=14,
    title_y=0.97,
    title_yanchor="top",
    margin_t=110,
    height=520,
    xaxis_title_text="Equivalent airspeed (knots)",
    yaxis_title_text="Load factor, n",
    xaxis_range=[0, 225],
    yaxis_range=[-3.6, 7.2],
    showlegend=False,
    updatemenus=[
        dict(
            type="buttons",
            direction="right",
            x=0.0,
            xanchor="left",
            y=1.0,
            yanchor="bottom",
            pad=dict(b=8),
            buttons=[button(c) for c in CATEGORIES],
        )
    ],
)
fig
```

## How to read a V-n diagram

1. Find the airspeed along the bottom.
2. Go up to the top line of the envelope, and read the load factor on the left. That's the most positive load factor at that airspeed.
3. Go down to the bottom line, and read the most negative load factor.
4. Look at which line you hit. On the curved part, the wing stalls there. On a straight part, that's a structural limit.

For the example airplane in the normal category, at 80 knots the top line is the stall curve, at about 2.5. At 120 knots it's the limit, 3.8.

```{code-cell} ipython3
for speed in [80, 120]:
    top = min((speed / k["vs"]) ** 2, k["n_pos"])
    print(f"at {speed} knots, the most positive load factor is {top:.2f}")
```

## A lighter airplane has a lower maneuvering speed

Stall speed falls as the airplane gets lighter, so the stall line moves to the left. Hold the limit load factor fixed, and the corner moves left with it. The safe speed at a lower weight is the maneuvering speed times the square root of the weight ratio:[^wiki-maneuvering]

$$V_{A,2} = V_A\,\sqrt{\frac{W_2}{W_1}}$$

where $W_1$ is the maximum weight and $W_2$ is the actual weight.[^wiki-maneuvering] Drag the slider to change the airplane's weight on the day.

```{code-cell} ipython3
:tags: [hide-input]

weights = [2450, 2300, 2150, 2000, 1850, 1700]


def weight_title(weight):
    return f"At {weight:,.0f} lb, the corner is at {corners(weight=weight)['va']:.0f} knots"


v, n = envelope()
fig = go.Figure(
    [
        go.Scatter(
            x=v,
            y=n,
            mode="lines",
            line=dict(color="rgba(128, 128, 128, 0.6)", width=2, dash="dot"),
            name="At 2,450 lb",
            hoverinfo="skip",
        ),
        go.Scatter(
            x=v,
            y=n,
            mode="lines",
            fill="toself",
            fillcolor="rgba(0, 204, 150, 0.12)",
            line=dict(color=COLORS[0], width=3),
            name="At this weight",
            hovertemplate="%{x:.0f} knots, %{y:.2f} g<extra></extra>",
        ),
        go.Scatter(
            x=[k["va"]],
            y=[k["n_pos"]],
            mode="markers",
            marker=dict(color=COLORS[2], size=12),
            name="The corner",
            hovertemplate="%{x:.0f} knots<extra></extra>",
        ),
    ]
)


def weight_step(weight):
    """A slider step: redraw the envelope and its corner at one weight."""
    v, n = envelope(weight=weight)
    c = corners(weight=weight)
    return dict(
        label=f"{weight:,} lb",
        method="update",
        args=[
            dict(x=[v, [c["va"]]], y=[n, [c["n_pos"]]]),
            {"title.text": weight_title(weight)},
            [1, 2],
        ],
    )


fig.update_layout(
    title_text=weight_title(WEIGHT),
    title_font_size=14,
    height=500,
    xaxis_title_text="Equivalent airspeed (knots)",
    yaxis_title_text="Load factor, n",
    xaxis_range=[0, 190],
    yaxis_range=[-2.2, 4.6],
    title_y=0.97,
    title_yanchor="top",
    margin_t=90,
    legend=dict(orientation="h", y=1.0, yanchor="bottom"),
    sliders=[
        dict(
            steps=[weight_step(w) for w in weights],
            x=0.08,
            len=0.84,
            currentvalue=dict(visible=False),
            pad=dict(t=50),
            bgcolor="rgba(128, 128, 128, 0.25)",
        )
    ],
)
fig
```

## Gusts

A pilot isn't the only thing that changes the load factor. A gust from below raises the wing's angle of attack, and its lift. The regulation asks for a second envelope for gusts: up and down gusts of 50 feet per second at $V_C$, and of 25 feet per second at $V_D$, at altitudes up to 20,000 feet.[^cfr-23-333]

It also gives a formula for the load factor a gust causes:[^cfr-23-341]

$$n = 1 \pm \frac{K_g\,U_{de}\,V\,a}{498\,(W/S)}$$

| Symbol | Meaning |
| --- | --- |
| $U_{de}$ | The gust's velocity, in feet per second |
| $V$ | The airplane's equivalent airspeed, in knots |
| $a$ | The slope of the lift curve, per radian |
| $W/S$ | The wing loading, in pounds per square foot |
| $K_g$ | The gust alleviation factor, $0.88\,\mu_g / (5.3 + \mu_g)$ |
| $\mu_g$ | The airplane mass ratio, $2\,(W/S) / (\rho\,C\,a\,g)$, where $C$ is the wing's mean chord |

The load factor grows in a straight line with airspeed, and it's larger for a lower wing loading. Between $V_C$ and $V_D$, gust load factors vary in a straight line with speed.[^cfr-23-333]

```{code-cell} ipython3
def gust_load(speed, gust):
    """The change in load factor from a gust (feet per second) at an airspeed (knots)."""
    loading = WEIGHT / WING_AREA
    chord = WING_AREA / SPAN  # the wing's mean chord, feet
    mass_ratio = 2 * loading / (RHO * chord * LIFT_SLOPE * G)
    alleviation = 0.88 * mass_ratio / (5.3 + mass_ratio)
    return alleviation * gust * speed * LIFT_SLOPE / (498 * loading)


at_vc = gust_load(k["vc"], 50)
at_vd = gust_load(k["vd"], 25)
print(f"50 ft/s gust at the cruising speed: {1 + at_vc:.2f} and {1 - at_vc:.2f}")
print(f"25 ft/s gust at the dive speed:     {1 + at_vd:.2f} and {1 - at_vd:.2f}")
```

For this example, the gust at the cruising speed reaches past the maneuvering limits in both directions. The structure has to be strong enough for whichever envelope is larger at each airspeed.[^cfr-23-333]

```{code-cell} ipython3
:tags: [hide-input]

v, n = envelope()
gust_v = [0, k["vc"], k["vd"], k["vd"], k["vc"], 0]
gust_n = [1, 1 + at_vc, 1 + at_vd, 1 - at_vd, 1 - at_vc, 1]
fig = go.Figure(
    [
        go.Scatter(
            x=v,
            y=n,
            mode="lines",
            fill="toself",
            fillcolor="rgba(0, 204, 150, 0.12)",
            line=dict(color=COLORS[0], width=3),
            name="Maneuvering envelope",
            hovertemplate="%{x:.0f} knots, %{y:.2f} g<extra></extra>",
        ),
        go.Scatter(
            x=gust_v,
            y=gust_n,
            mode="lines+markers",
            line=dict(color=COLORS[1], width=3, dash="dash"),
            name="Gust envelope",
            hovertemplate="%{x:.0f} knots, %{y:.2f} g<extra></extra>",
        ),
    ]
)
fig.update_layout(
    title_text="Gust lines start at 1 g and spread with airspeed",
    title_font_size=14,
    height=460,
    xaxis_title_text="Equivalent airspeed (knots)",
    yaxis_title_text="Load factor, n",
    xaxis_range=[0, 190],
    yaxis_range=[-2.6, 4.8],
    title_y=0.97,
    title_yanchor="top",
    margin_t=90,
    legend=dict(orientation="h", y=1.0, yanchor="bottom"),
)
fig
```

## A real airplane: the Cessna 172S

A real airplane's manual gives the numbers at the corners of its V-n diagram. For the Cessna 172S in the normal category, with the flaps up and at its maximum takeoff weight of 2,550 lb, the manual gives:[^c172s]

| Limit | Value |
| --- | ---: |
| Stall speed | 53 knots calibrated |
| Positive limit load factor | +3.8 |
| Negative limit load factor | −1.52 |
| Maneuvering speed | 102 knots calibrated |
| Never-exceed speed | 160 knots calibrated |

The manual gives each airspeed as an indicated and a calibrated value. This page uses the calibrated ones.

```{code-cell} ipython3
C172S = dict(vs=53.0, n_pos=3.8, n_neg=-1.52, va=102.0, vne=160.0)


def published(a, points=40):
    """The top and right edges from published limits, as airspeeds in knots and load factors."""
    corner = a["vs"] * np.sqrt(a["n_pos"])  # where the stall line reaches the limit
    up = np.linspace(0, corner, points)
    v = np.concatenate([up, [a["vne"], a["vne"]]])
    n = np.concatenate([(up / a["vs"]) ** 2, [a["n_pos"], a["n_neg"]]])
    return v, n


print(
    f"stall line reaches {C172S['n_pos']} at {C172S['vs'] * np.sqrt(C172S['n_pos']):.0f} knots"
)
print(f"published maneuvering speed: {C172S['va']:.0f} knots")
```

The stall line through 53 knots reaches the limit load factor within about a knot of the published maneuvering speed.

The manual doesn't give the design dive speed, so the chart's right edge is the never-exceed speed. It doesn't give a stall speed for negative lift either, so the chart draws the negative limit as a dashed line and leaves the bottom left corner open.

```{code-cell} ipython3
:tags: [hide-input]

def limits_traces(a, name, color, fill=None):
    """An aircraft's published limits as two traces: the top and right edges, and the negative limit."""
    v, n = published(a)
    return [
        go.Scatter(
            x=v,
            y=n,
            mode="lines",
            line=dict(color=color, width=3),
            fill="tozeroy" if fill else None,
            fillcolor=fill,
            name=name,
            hovertemplate="%{x:.0f} knots, %{y:.2f} g<extra></extra>",
        ),
        go.Scatter(
            x=[0, a["vne"]],
            y=[a["n_neg"], a["n_neg"]],
            mode="lines",
            line=dict(color=color, width=2, dash="dash"),
            showlegend=False,
            hovertemplate="negative limit, %{y:.2f} g<extra></extra>",
        ),
    ]


fig = go.Figure(
    limits_traces(C172S, "Cessna 172S", COLORS[0], "rgba(0, 204, 150, 0.12)")
)
fig.add_trace(
    go.Scatter(
        x=[C172S["vs"], C172S["va"], C172S["vne"]],
        y=[1, C172S["n_pos"], C172S["n_pos"]],
        mode="markers+text",
        marker=dict(color=COLORS[4], size=10),
        text=["stall, 53", "maneuvering, 102", "never exceed, 160"],
        textposition=["bottom right", "top center", "top center"],
        showlegend=False,
        hovertemplate="%{x:.0f} knots, %{y:.1f} g<extra></extra>",
    )
)
fig.update_layout(
    title_text="Cessna 172S, normal category, flaps up, 2,550 lb",
    title_font_size=14,
    height=460,
    xaxis_title_text="Calibrated airspeed (knots)",
    yaxis_title_text="Load factor, n",
    xaxis_range=[0, 190],
    yaxis_range=[-2.6, 4.8],
    showlegend=False,
)
fig
```

## Two aircraft at opposite ends

Limit load factors differ a lot between aircraft. The Extra 330SC is certified for aerobatics. In its aerobatic category its limit load factors are +10 and −10, its design maneuvering speed is 158 knots calibrated and its never-exceed speed is 220 knots calibrated.[^extra-tcds]

A transport category airplane, such as an airliner, is at the other end. The rule sets its positive limit maneuvering load factor from its design maximum takeoff weight $W$ in pounds:[^cfr-25-337]

$$
n = 2.1 + \frac{24{,}000}{W + 10{,}000}
$$

except that $n$ may not be less than 2.5 and need not be greater than 3.8. The negative limit may not be less than −1.0 at speeds up to the design cruising speed.[^cfr-25-337]

```{code-cell} ipython3
def transport_limit(weight):
    """The lowest positive limit maneuvering load factor 14 CFR 25.337 allows, for a weight in lb."""
    return float(np.clip(2.1 + 24_000 / (weight + 10_000), 2.5, 3.8))


for weight in [12_500, 50_000, 150_000]:
    print(f"{weight:>7,} lb: {transport_limit(weight):.2f}")
```

At 50,000 lb and above, the formula gives 2.5 or less, so the rule's lowest value is 2.5.

The chart puts the Extra's limits, the Cessna's and the transport rule's lowest values on one pair of axes. The data sheet doesn't give the Extra's stall speed, so its stall line is drawn through its corner at the maneuvering speed. The transport limits are drawn as lines across the chart, because the rule gives no airspeeds.

```{code-cell} ipython3
:tags: [hide-input]

EXTRA = dict(n_pos=10.0, n_neg=-10.0, va=158.0, vne=220.0)
EXTRA["vs"] = EXTRA["va"] / np.sqrt(
    EXTRA["n_pos"]
)  # from the corner, not a published stall speed

fig = go.Figure(
    limits_traces(
        EXTRA, "Extra 330SC, aerobatic", COLORS[1], "rgba(171, 99, 250, 0.10)"
    )
    + limits_traces(
        C172S, "Cessna 172S, normal", COLORS[0], "rgba(0, 204, 150, 0.18)"
    )
)
for n_limit, label in [
    (2.5, "transport rule, +2.5"),
    (-1.0, "transport rule, −1.0"),
]:
    fig.add_hline(
        y=n_limit,
        line_dash="dot",
        line_color=COLORS[4],
        annotation_text=label,
        annotation_position="top right" if n_limit > 0 else "bottom right",
    )
fig.update_layout(
    title_text="An aerobatic airplane's limits are far outside a transport's",
    title_font_size=14,
    height=560,
    xaxis_title_text="Calibrated airspeed (knots)",
    yaxis_title_text="Load factor, n",
    xaxis_range=[0, 250],
    yaxis_range=[-11.5, 11.5],
    title_y=0.97,
    title_yanchor="top",
    margin_t=90,
    legend=dict(orientation="h", y=1.0, yanchor="bottom"),
)
fig
```

## The envelope in an autopilot

On an uncrewed aircraft, the flight controller keeps the aircraft away from the edges. NATO's airworthiness standard for light uncrewed aircraft, STANAG 4703, calls this flight envelope protection. It also recommends a positive limit maneuvering load factor of at least 3.8 and a negative one of −1.5 or beyond.[^stanag-4703]

The open-source autopilots set these limits with parameters:

| Limit | ArduPilot Plane[^ardupilot] | PX4[^px4] |
| --- | --- | --- |
| Lowest airspeed it commands | `AIRSPEED_MIN` | `FW_AIRSPD_MIN` |
| Highest airspeed it commands | `AIRSPEED_MAX` | `FW_AIRSPD_MAX` |
| Largest bank angle it commands | `ROLL_LIMIT_DEG` | `FW_R_LIM` |

ArduPilot's documentation says to set `AIRSPEED_MIN` 20% above the stall speed in level flight.[^ardupilot]

A bank angle limit is a load factor limit for level turns. In a balanced level turn at a bank angle $\theta$, the load factor is[^wiki-load-factor]

$$
n = \frac{1}{\cos\theta}
$$

```{code-cell} ipython3
def turn_load(bank_deg):
    """Load factor in a balanced level turn at a bank angle in degrees."""
    return 1 / np.cos(np.radians(bank_deg))


for bank in [30, 45, 60]:
    print(f"{bank}° of bank: {turn_load(bank):.2f}")
```

The chart draws three such limits on the example airplane's envelope. The lowest airspeed is 20% above the stall speed. The bank angle limit of 45° and the highest airspeed, the design cruising speed, are made up for this page. Inside the three lines, the airplane in a level turn stays away from the stall line, the top edge and the right edge.

```{code-cell} ipython3
:tags: [hide-input]

v, n = envelope()
v_min, v_max, n_turn = 1.2 * k["vs"], k["vc"], turn_load(45)
fig = go.Figure(
    [
        go.Scatter(
            x=v,
            y=n,
            mode="lines",
            fill="toself",
            fillcolor="rgba(0, 204, 150, 0.12)",
            line=dict(color=COLORS[0], width=3),
            name="Envelope",
            hovertemplate="%{x:.0f} knots, %{y:.2f} g<extra></extra>",
        ),
        go.Scatter(
            x=[v_min, v_min, v_max, v_max, v_min],
            y=[1, n_turn, n_turn, 1, 1],
            mode="lines",
            fill="toself",
            fillcolor="rgba(255, 161, 90, 0.18)",
            line=dict(color=COLORS[4], width=3, dash="dash"),
            name="Level turns inside the autopilot's limits",
            hovertemplate="%{x:.0f} knots, %{y:.2f} g<extra></extra>",
        ),
    ]
)
fig.update_layout(
    title_text=f"{v_min:.0f} to {v_max:.0f} knots, and up to {n_turn:.2f} g at 45° of bank",
    title_font_size=14,
    height=460,
    xaxis_title_text="Equivalent airspeed (knots)",
    yaxis_title_text="Load factor, n",
    xaxis_range=[0, 190],
    yaxis_range=[-2.6, 4.8],
    title_y=0.97,
    title_yanchor="top",
    margin_t=90,
    legend=dict(orientation="h", y=1.0, yanchor="bottom"),
)
fig
```

## Flight test points on a V-n diagram

A flight test records airspeed and load factor together. Each sample is a point on the diagram, and the question is whether it's inside the envelope. This function answers it for an array of points:

```{code-cell} ipython3
def inside(speed, load, category="Normal", weight=WEIGHT):
    """Whether each point (knots, load factor) is on or inside the maneuvering envelope."""
    k = corners(category, weight)
    top = np.minimum((speed / k["vs"]) ** 2, k["n_pos"])
    # the bottom edge: the negative limit up to the cruising speed, then a straight line to the dive speed
    edge = np.interp(speed, [k["vc"], k["vd"]], [k["n_neg"], k["n_vd"]])
    bottom = np.maximum(-((speed / k["vs_neg"]) ** 2), edge)
    return (speed <= k["vd"]) & (load <= top) & (load >= bottom)
```

The flight below is made up for this page. At each of five airspeeds the pilot tightens a turn, so the load factor climbs, and then pushes the nose over, so it falls below 1. One sample at 150 knots goes past the limit.

```{code-cell} ipython3
rng = np.random.default_rng(7)
speed, load = [], []
for target in [70, 90, 110, 130, 150]:
    most = 0.9 * min((target / k["vs"]) ** 2, k["n_pos"])
    turn = np.linspace(1, most, 8)  # a turn that tightens
    push = np.linspace(0.8, 0.1, 4)  # a push-over
    for value in np.concatenate([turn, push]):
        speed.append(target + rng.normal(0, 1.5))
        load.append(value + rng.normal(0, 0.03))
speed, load = np.array(speed), np.array(load)
speed = np.append(speed, 150.0)  # the sample that goes too far
load = np.append(load, 4.05)

ok = inside(speed, load)
print(f"{ok.sum()} of {len(ok)} samples are inside the envelope")
for s, n_value in zip(speed[~ok], load[~ok]):
    print(f"outside: {s:.0f} knots, {n_value:.2f} g")
```

```{code-cell} ipython3
:tags: [hide-input]

v, n = envelope()
fig = go.Figure(
    [
        go.Scatter(
            x=v,
            y=n,
            mode="lines",
            fill="toself",
            fillcolor="rgba(0, 204, 150, 0.12)",
            line=dict(color=COLORS[0], width=3),
            name="Envelope",
            hoverinfo="skip",
        ),
        go.Scatter(
            x=speed[ok],
            y=load[ok],
            mode="markers",
            marker=dict(color=COLORS[3], size=8),
            name="Inside",
            hovertemplate="%{x:.0f} knots, %{y:.2f} g<extra></extra>",
        ),
        go.Scatter(
            x=speed[~ok],
            y=load[~ok],
            mode="markers",
            marker=dict(color=COLORS[9], size=13, symbol="x"),
            name="Outside",
            hovertemplate="%{x:.0f} knots, %{y:.2f} g<extra></extra>",
        ),
    ]
)
fig.update_layout(
    title_text="A flight's samples on the envelope",
    title_font_size=14,
    height=460,
    xaxis_title_text="Equivalent airspeed (knots)",
    yaxis_title_text="Load factor, n",
    xaxis_range=[0, 190],
    yaxis_range=[-2.2, 4.8],
    title_y=0.97,
    title_yanchor="top",
    margin_t=90,
    legend=dict(orientation="h", y=1.0, yanchor="bottom"),
)
fig
```

## Questions

### What is a V-n diagram?

A V-n diagram is a chart of an airplane's airspeed against its load factor. It shows how much load factor can be safely achieved at each airspeed.[^wiki-envelope] The structure must be strong enough at every combination of airspeed and load factor on and inside the envelope drawn on it.[^cfr-25-333]

### What does V-n stand for?

V is airspeed, and n is load factor, the airplane's lift divided by its weight.[^wiki-envelope][^wiki-load-factor]

### What is load factor?

Load factor is lift divided by weight. It's 1 in straight and level flight, and 2 in a balanced turn at 60° of bank.[^wiki-load-factor]

### What is maneuvering speed?

The design maneuvering speed, $V_A$, is the stall speed times the square root of the limit maneuvering load factor.[^cfr-23-335] On a V-n diagram it's the corner where the stall line meets the top edge.

### Why is maneuvering speed lower at a lighter weight?

A lighter airplane stalls at a lower airspeed, so it reaches the limit load factor at a lower airspeed. The safe speed at a lower weight is the maneuvering speed times the square root of the actual weight divided by the maximum weight.[^wiki-maneuvering]

### What is the difference between limit load and ultimate load?

Limit loads are the maximum loads to be expected in service. Ultimate loads are limit loads multiplied by a factor of safety, which is 1.5 unless a rule says otherwise.[^cfr-25-301][^cfr-25-303] The structure must carry limit loads without detrimental permanent deformation, and ultimate loads without failure for at least 3 seconds.[^cfr-25-305]

### What load factors are small airplanes designed for?

Under Part 23 as it stood on 3 January 2017, the positive limit was up to 3.8 for the normal category, 4.4 for the utility category and 6.0 for the acrobatic category. The negative limit was 0.4 times the positive, or 0.5 times for the acrobatic category.[^cfr-23-337]

### What are the limit load factors of a Cessna 172?

With the flaps up, the Cessna 172S is limited to +3.8 and −1.52 in the normal category, and to +4.4 and −1.76 in the utility category.[^c172s]

## Further reading

- [What is a carpet plot?](carpet-plot.md), for another chart that flight test engineers plot test points on.
- NASA Glenn Research Center, [Beginner's Guide to Aeronautics](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/), for the lift equation this page uses.
- US Federal Aviation Administration, *Pilot's Handbook of Aeronautical Knowledge*, FAA-H-8083-25, for load factors and maneuvering speed from a pilot's point of view.
- D. P. Raymer, *Aircraft Design: A Conceptual Approach*, AIAA, a standard textbook with a chapter on structural loads.

## References

[^wiki-envelope]: Wikipedia, ["Flight envelope"](https://en.wikipedia.org/wiki/Flight_envelope), section "Velocity vs. load factor chart", last edited 2026-11-29. Retrieved 2026-12-18.
[^wiki-load-factor]: Wikipedia, ["Load factor (aeronautics)"](https://en.wikipedia.org/wiki/Load_factor_(aeronautics)), last edited 2026-05-25. Retrieved 2026-12-18.
[^wiki-maneuvering]: Wikipedia, ["Maneuvering speed"](https://en.wikipedia.org/wiki/Maneuvering_speed), last edited 2025-08-15. Retrieved 2026-12-18.
[^wiki-172]: Wikipedia, ["Cessna 172"](https://en.wikipedia.org/wiki/Cessna_172), "Specifications (172R)", last edited 2026-12-02. Retrieved 2026-12-18.
[^wiki-isa]: Wikipedia, ["International Standard Atmosphere"](https://en.wikipedia.org/wiki/International_Standard_Atmosphere). Retrieved 2026-12-18.
[^nasa-lift]: NASA Glenn Research Center, ["Lift Equation"](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/lift-equation/), Beginner's Guide to Aeronautics. Retrieved 2026-12-18.
[^cfr-23-3]: US Code of Federal Regulations, [14 CFR 23.3, "Airplane categories"](https://www.ecfr.gov/on/2017-01-03/title-14/section-23.3), as in effect on 2017-01-03. Retrieved 2026-12-18.
[^cfr-23-333]: US Code of Federal Regulations, [14 CFR 23.333, "Flight envelope"](https://www.ecfr.gov/on/2017-01-03/title-14/section-23.333), as in effect on 2017-01-03. Retrieved 2026-12-18.
[^cfr-23-335]: US Code of Federal Regulations, [14 CFR 23.335, "Design airspeeds"](https://www.ecfr.gov/on/2017-01-03/title-14/section-23.335), as in effect on 2017-01-03. Retrieved 2026-12-18.
[^cfr-23-337]: US Code of Federal Regulations, [14 CFR 23.337, "Limit maneuvering load factors"](https://www.ecfr.gov/on/2017-01-03/title-14/section-23.337), as in effect on 2017-01-03. Retrieved 2026-12-18.
[^cfr-23-341]: US Code of Federal Regulations, [14 CFR 23.341, "Gust loads factors"](https://www.ecfr.gov/on/2017-01-03/title-14/section-23.341), as in effect on 2017-01-03. Retrieved 2026-12-18.
[^cfr-23-2200]: US Code of Federal Regulations, [14 CFR 23.2200, "Structural design envelope"](https://www.ecfr.gov/current/title-14/section-23.2200). Retrieved 2026-12-18.
[^cfr-25-301]: US Code of Federal Regulations, [14 CFR 25.301, "Loads"](https://www.ecfr.gov/current/title-14/section-25.301). Retrieved 2026-12-18.
[^cfr-25-303]: US Code of Federal Regulations, [14 CFR 25.303, "Factor of safety"](https://www.ecfr.gov/current/title-14/section-25.303). Retrieved 2026-12-18.
[^cfr-25-305]: US Code of Federal Regulations, [14 CFR 25.305, "Strength and deformation"](https://www.ecfr.gov/current/title-14/section-25.305). Retrieved 2026-12-18.
[^cfr-25-333]: US Code of Federal Regulations, [14 CFR 25.333, "Flight maneuvering envelope"](https://www.ecfr.gov/current/title-14/section-25.333). Retrieved 2026-12-18.
[^cfr-25-337]: US Code of Federal Regulations, [14 CFR 25.337, "Limit maneuvering load factors"](https://www.ecfr.gov/current/title-14/section-25.337). Retrieved 2026-12-18.
[^c172s]: Cessna Aircraft Company, [*Information Manual, Skyhawk SP, Model 172S NAV III*](https://sanfernando35.cap.gov/media/documents/c172gfc700poh_F8505EA32059C.pdf), 172SPHBUS-00, 20 December 2007, section 2, "Limitations", and figure 5-3, "Stall speeds". Retrieved 2026-12-19.
[^extra-tcds]: European Union Aviation Safety Agency, [Type-Certificate Data Sheet EASA.A.362](https://www.easa.europa.eu/mt/downloads/7174/en), issue 09, 5 August 2026, section E, "EA 300/SC (Sales designation: EXTRA 330SC)". Retrieved 2026-12-19.
[^stanag-4703]: NATO Standardization Agency, [*Light Unmanned Aircraft Systems Airworthiness Requirements*](https://assets.publishing.service.gov.uk/media/5a7ec5c940f0b62305b83155/20140916-STANAG-4703_AEP-83_A__1_.pdf), AEP-83 edition A version 1, the standard that STANAG 4703 covers, September 2014, UL5.2 and UL.58. Retrieved 2026-12-19.
[^ardupilot]: ArduPilot, ["Complete Parameter List"](https://ardupilot.org/plane/docs/parameters.html), Plane documentation. Retrieved 2026-12-19.
[^px4]: PX4 Autopilot, version 1.15.4, [`performance_model_params.c`](https://github.com/PX4/PX4-Autopilot/blob/v1.15.4/src/lib/fw_performance_model/performance_model_params.c) and [`fw_path_navigation_params.c`](https://github.com/PX4/PX4-Autopilot/blob/v1.15.4/src/modules/fw_pos_control/fw_path_navigation_params.c). Retrieved 2026-12-19.
