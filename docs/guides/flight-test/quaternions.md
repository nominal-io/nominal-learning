---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# What is a quaternion?

{.lead}
A quaternion is a set of four numbers that describes which way an object points in three dimensions. Flight software such as PX4 reports a vehicle's orientation, called attitude, as a unit quaternion.[^px4-attitude] Unlike three angles, a quaternion has no singularities: no attitude where it stops working.[^skylab] This page builds quaternions in Python from one idea: any orientation is a single turn about a single axis.

Every chart on this page is interactive: hover to read values, and drag the sliders. {download}`Download this page as a notebook <quaternions.md>` to run its code in JupyterLab. [Running the notebooks](../notebooks/running.md) explains how to set it up.

```{youtube-short} j1LXEUCdMFw
:title: Quaternions, explained
:length: 2:56
:uploaded: 2026-12-14T10:16:19-08:00
:description: What a quaternion is, and why flight software uses four numbers to describe which way a vehicle points.
```

## The short answer

A unit quaternion writes a rotation as four numbers, $w$, $x$, $y$ and $z$. For a rotation by an angle $\theta$ about an axis $(n_x, n_y, n_z)$ of length 1:[^sola]

$$
q = \begin{bmatrix} w \\ x \\ y \\ z \end{bmatrix}
  = \begin{bmatrix} \cos(\theta/2) \\ n_x \sin(\theta/2) \\ n_y \sin(\theta/2) \\ n_z \sin(\theta/2) \end{bmatrix}
$$

The three numbers $x$, $y$ and $z$ point along the axis of the turn. The fourth, $w$, says how far to turn. The four numbers always satisfy $w^2 + x^2 + y^2 + z^2 = 1$, which is what "unit" means.[^sola]

| Rotation | $w$ | $x$ | $y$ | $z$ |
| --- | ---: | ---: | ---: | ---: |
| No rotation | 1.000 | 0.000 | 0.000 | 0.000 |
| Quarter turn about $z$ | 0.707 | 0.000 | 0.000 | 0.707 |
| Half turn about $z$ | 0.000 | 0.000 | 0.000 | 1.000 |

This cell is the whole definition in Python. The rest of the page uses it.

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from learning.style import COLORS, set_plotly_style
from plotly.subplots import make_subplots
from scipy.spatial.transform import Rotation, Slerp

set_plotly_style()  # plots that suit the page in its light and dark themes
GRID = "rgba(128, 128, 128, 0.35)"
np.set_printoptions(precision=3, suppress=True)


def quat(axis, degrees):
    """The unit quaternion [w, x, y, z] for a turn of `degrees` about `axis`."""
    axis = np.asarray(axis, dtype=float)
    axis = axis / np.linalg.norm(axis)  # the axis has length 1
    half = np.radians(degrees) / 2
    return np.concatenate([[np.cos(half)], np.sin(half) * axis])


print("no rotation: ", quat([0, 0, 1], 0))
print("quarter turn:", quat([0, 0, 1], 90))
print("half turn:   ", quat([0, 0, 1], 180))
```

This page writes a quaternion with $w$ first. Some software writes it last. [Scalar first or scalar last](#scalar-first-or-scalar-last) lists which software does which.

## Three angles, and where they break

The usual way to describe an aircraft's attitude is three angles. Yaw turns the nose left or right, pitch tips it up or down, and roll tilts the wings. Applied in that order, each about the aircraft's own axes, they're a set of Euler angles.[^mavlink-common][^diebel]

Euler angles have a singularity. With yaw, pitch and roll, it's at a pitch of 90° up or down, where the aircraft points straight up or down and "roll and yaw are indistinguishable".[^diebel] The three angles lose a degree of freedom there.[^scipy-as-euler] This is gimbal lock.[^diebel] [What is gimbal lock?](gimbal-lock.md) covers it in full.

SciPy's `Rotation` class converts between Euler angles and rotations. This cell builds two attitudes with the nose straight up. Their yaw and roll differ, and the attitude is the same:

```{code-cell} ipython3
# "ZYX" is yaw about z, then pitch about y, then roll about x, each about the aircraft's own axes
a = Rotation.from_euler(
    "ZYX", [30, 90, 0], degrees=True
)  # yaw 30°, pitch 90°, roll 0°
b = Rotation.from_euler(
    "ZYX", [0, 90, -30], degrees=True
)  # yaw 0°, pitch 90°, roll -30°

print("same attitude:", np.allclose(a.as_matrix(), b.as_matrix()))
```

The name comes from mechanical gimbals, which lock in the same way. On Apollo 11, after Mission Control warned that the spacecraft was maneuvering close to gimbal lock, Michael Collins answered: "How about sending me a fourth gimbal for Christmas."[^alsj-gimbals]

The chart below flies a loop: the aircraft pitches up at a steady 30° a second until it's level again, 12 seconds later. The top panel is the attitude as yaw, pitch and roll. The bottom panel is the same attitude as a quaternion.

```{code-cell} ipython3
:tags: [hide-input]

time = np.arange(0.025, 12, 0.05)  # seconds
loop = np.array(
    [quat([0, 1, 0], 30 * t) for t in time]
)  # a turn about y, the axis along the wing
angles = Rotation.from_quat(loop, scalar_first=True).as_euler("ZYX", degrees=True)

fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1)
for k, name in enumerate(["Yaw", "Pitch", "Roll"]):
    fig.add_scatter(
        x=time,
        y=angles[:, k],
        name=name,
        mode="lines",
        line=dict(color=COLORS[k]),
        row=1,
        col=1,
    )
for k, name in enumerate("wxyz"):
    fig.add_scatter(
        x=time,
        y=loop[:, k],
        name=name,
        mode="lines",
        line=dict(color=COLORS[k + 3]),
        legendgroup="q",
        row=2,
        col=1,
    )
fig.update_yaxes(
    title_text="Angle (°)", tickvals=[-180, -90, 0, 90, 180], row=1, col=1
)
fig.update_yaxes(title_text="Quaternion", range=[-1.1, 1.1], row=2, col=1)
fig.update_xaxes(title_text="Time (s)", row=2, col=1)
fig.update_layout(height=480)
fig
```

At 3 seconds the nose passes straight up. Yaw and roll both jump by 180°, so their lines overlap, and pitch turns around and starts to fall, although the aircraft is turning as steadily as before. The same happens at 9 seconds, with the nose straight down. The quaternion's four numbers change smoothly through both.

## One axis, one angle

Euler's rotation theorem says that any change in a rigid body's orientation is one rotation about one axis.[^euler-theorem] However many turns an aircraft makes, about however many axes, one axis and one angle describe where it ends up.

A quaternion stores that axis and that angle. `quat()` above takes them directly. Its vector part, $x$, $y$ and $z$, is the axis scaled by $\sin(\theta/2)$, and $w$ is $\cos(\theta/2)$.[^sola]

The axes here are the ones MAVLink and PX4 use for a vehicle's body: $x$ out of the nose, $y$ out of the right wing, and $z$ down.[^mavlink-common][^px4-attitude] Drag the slider to turn the aircraft about the line drawn through it. The title shows the quaternion at each step, and the gray shape is where the aircraft started.

```{code-cell} ipython3
:tags: [hide-input]

AXIS = np.array([1.0, 1.0, -1.0])  # the axis of the turn: change it and rerun

# A paper airplane in body axes: x forward, y right, z down
VERTICES = np.array(
    [
        [1.6, 0, 0],
        [-0.9, 1.2, 0],
        [-1.0, 0, 0],
        [-0.9, -1.2, 0],
        [-0.2, 0, 0],
        [-1.0, 0, -0.7],
    ],
    dtype=float,
)
FACES = np.array([[0, 1, 2], [0, 2, 3], [4, 2, 5]])  # right wing, left wing, fin


def to_plot(points):
    """Body axes (forward, right, down) to the plot's axes (right, forward, up)."""
    points = np.atleast_2d(points)
    return points[:, 1], points[:, 0], -points[:, 2]


def airplane(q, color, opacity=1.0):
    x, y, z = to_plot(Rotation.from_quat(q, scalar_first=True).apply(VERTICES))
    return go.Mesh3d(
        x=x,
        y=y,
        z=z,
        i=FACES[:, 0],
        j=FACES[:, 1],
        k=FACES[:, 2],
        color=color,
        opacity=opacity,
        flatshading=True,
    )


def title(q, degrees):
    w, x, y, z = q
    return f"{degrees:.0f}° about the axis: w = {w:.3f}, x = {x:.3f}, y = {y:.3f}, z = {z:.3f}"


unit = AXIS / np.linalg.norm(AXIS)
ax, ay, az = to_plot(np.array([-2 * unit, 2 * unit]))
turns = np.arange(0, 361, 15)

fig = go.Figure(
    data=[
        airplane(quat(AXIS, 0), COLORS[0]),
        airplane(quat(AXIS, 0), "gray", 0.25),  # where it started
        go.Scatter3d(
            x=ax, y=ay, z=az, mode="lines", line=dict(color=COLORS[2], width=8)
        ),
    ]
)


def step(degrees):
    """A slider step: move the airplane's corners, and write the quaternion in the title."""
    q = quat(AXIS, degrees)
    x, y, z = to_plot(Rotation.from_quat(q, scalar_first=True).apply(VERTICES))
    return dict(
        label=f"{degrees}°",
        method="update",
        args=[dict(x=[x], y=[y], z=[z]), {"title.text": title(q, degrees)}, [0]],
    )


axis_style = dict(
    range=[-1.9, 1.9],
    showticklabels=False,
    gridcolor=GRID,
    backgroundcolor="rgba(0, 0, 0, 0)",
)
fig.update_layout(
    title_text=title(quat(AXIS, 0), 0),
    title_font_size=14,
    height=520,
    showlegend=False,
    margin=dict(l=0, r=0, t=50, b=0),
    scene=dict(
        aspectmode="cube",
        xaxis=dict(title_text="Right", **axis_style),
        yaxis=dict(title_text="Forward", **axis_style),
        zaxis=dict(title_text="Up", **axis_style),
        camera=dict(eye=dict(x=1.5, y=-1.5, z=0.9)),
    ),
    sliders=[
        dict(
            steps=[step(d) for d in turns],
            x=0.08,
            len=0.84,
            currentvalue=dict(visible=False),
            bgcolor="rgba(128, 128, 128, 0.25)",
            bordercolor=GRID,
            tickcolor=GRID,
        )
    ],
)
fig
```

At 360° the aircraft is back where it started, and the quaternion is $(-1, 0, 0, 0)$, not $(1, 0, 0, 0)$. That's the half angle at work: $\cos(360°/2) = -1$. The two quaternions are the same rotation. [A later section](#q-and-its-negative-are-the-same-rotation) comes back to this.

## Rotate a vector

To turn a vector $v$ by a quaternion $q$, write the vector as a quaternion with $w = 0$, and multiply it by $q$ on the left and by $q$'s conjugate, $q^*$, on the right:[^sola]

$$
v' = q \otimes v \otimes q^*
$$

The conjugate keeps $w$ and flips the sign of $x$, $y$ and $z$. For a unit quaternion it's the opposite rotation.[^sola] The product $\otimes$ is Hamilton's rule for multiplying two quaternions, which this cell writes with a dot product and a cross product:[^sola]

```{code-cell} ipython3
def multiply(p, q):
    """The quaternion product p ⊗ q, both [w, x, y, z]."""
    pw, pv, qw, qv = p[0], p[1:], q[0], q[1:]
    return np.concatenate(
        [[pw * qw - pv @ qv], pw * qv + qw * pv + np.cross(pv, qv)]
    )


def conjugate(q):
    return q * np.array([1, -1, -1, -1])


def rotate(q, v):
    """Turn the vector v by the unit quaternion q."""
    return multiply(multiply(q, np.concatenate([[0], v])), conjugate(q))[1:]


q = quat([1, 2, 3], 70)
nose = np.array([1.0, 0.0, 0.0])

print("by hand:", rotate(q, nose))
print("SciPy:  ", Rotation.from_quat(q, scalar_first=True).apply(nose))
```

Both lines print the same vector. In practice, use a library such as SciPy. The functions here are for seeing what the library does. [Quaternions in Python](quaternions-python.md) has the SciPy call for each task.

## Combine two rotations

To apply one rotation and then another, multiply their quaternions. The rotation applied first goes on the right: $q_2 \otimes q_1$ applies $q_1$, then $q_2$.[^sola]

The order matters. Quaternion multiplication isn't commutative, because rotations in three dimensions aren't: $q_2 \otimes q_1$ and $q_1 \otimes q_2$ are different rotations.[^sola] This cell rolls an aircraft 90° and then pitches it 90°, and then does the two in the other order. Both turns are about the fixed axes the aircraft started on.

```{code-cell} ipython3
roll = quat([1, 0, 0], 90)
pitch = quat([0, 1, 0], 90)

roll_then_pitch = multiply(pitch, roll)  # the first rotation is on the right
pitch_then_roll = multiply(roll, pitch)

print(
    "roll, then pitch:",
    roll_then_pitch,
    " nose points along",
    rotate(roll_then_pitch, nose),
)
print(
    "pitch, then roll:",
    pitch_then_roll,
    " nose points along",
    rotate(pitch_then_roll, nose),
)
```

After roll then pitch, the nose points along $-z$, which is straight up. After pitch then roll, it points along $+y$, out to the right.

## q and its negative are the same rotation

Negating all four numbers of a quaternion doesn't change the rotation: "a quaternion and its negative encode the same rotation".[^sola]

```{code-cell} ipython3
print("q: ", q, " turns the nose to", rotate(q, nose))
print("-q:", -q, " turns the nose to", rotate(-q, nose))
```

This matters when you compare or plot quaternions. Two logs of the same flight can show $w$ with opposite signs and both be right. A sign flip partway through a recording is a jump in the numbers and no jump in the attitude.

## From gyro rates to attitude

A rate gyro measures how fast a vehicle is turning about each of its body axes. It doesn't measure attitude. To get attitude, a flight computer adds up the turns. With quaternions, the rule for that is:[^sola]

$$
\dot{q} = \tfrac{1}{2}\, q \otimes \omega
$$

Here $\omega$ is the gyro's reading, in radians per second, written as a quaternion with $w = 0$. Each time a reading arrives, the computer moves $q$ a small step along $\dot{q}$.

Adding a small step to a quaternion can leave it slightly longer than 1. Solà's advice is to watch the quaternion's length over time and re-normalize it, which means dividing it by its length.[^sola] This cell integrates a steady turn for 12 seconds at 100 steps a second, with and without that fix:

```{code-cell} ipython3
rate = np.radians(
    [10, 30, 0]
)  # the gyro's reading: 10°/s of roll and 30°/s of pitch
dt = 0.01  # seconds between readings
steps = np.arange(1, 1201)

raw = np.array([1.0, 0, 0, 0])  # start with no rotation
fixed = raw.copy()
raw_length, fixed_length = [], []
for _ in steps:
    raw = raw + 0.5 * multiply(raw, np.concatenate([[0], rate])) * dt
    fixed = fixed + 0.5 * multiply(fixed, np.concatenate([[0], rate])) * dt
    fixed = fixed / np.linalg.norm(fixed)  # back to unit length
    raw_length.append(np.linalg.norm(raw))
    fixed_length.append(np.linalg.norm(fixed))

# A steady turn has an exact answer: one rotation about the direction of the rate
exact = quat(rate, np.degrees(np.linalg.norm(rate)) * steps[-1] * dt)
error = np.degrees(2 * np.arccos(min(1.0, abs(fixed @ exact))))

print("integrated:", fixed)
print("exact:     ", exact)
print(f"difference: {error:.4f}°")
```

```{code-cell} ipython3
:tags: [hide-input]

fig = go.Figure()
fig.add_scatter(
    x=steps * dt,
    y=raw_length,
    name="Without normalizing",
    mode="lines",
    line=dict(color=COLORS[1]),
)
fig.add_scatter(
    x=steps * dt,
    y=fixed_length,
    name="Normalized each step",
    mode="lines",
    line=dict(color=COLORS[0]),
)
fig.update_xaxes(title_text="Time (s)")
fig.update_yaxes(title_text="Length of the quaternion", tickformat=".3f")
fig
```

Without normalizing, the quaternion's length grows with every step. Normalized, it stays at 1, and after 1,200 steps the integrated attitude is within a thousandth of a degree of the exact one.

The Skylab space station, launched in 1973, kept its attitude this way. Its computer integrated rate gyros into four parameters, and sun sensors and a star tracker provided updates to the result. NASA's report on the system says the quaternion algorithm met the mission's requirements "because the algorithm used rate inputs and had no singularities".[^skylab] Solà's text builds a Kalman filter that corrects an attitude integrated from gyros.[^sola] [Kalman filters](../signal-processing-and-analysis/kalman/index.md) introduces those filters.

## Blend between two attitudes

To move smoothly from one attitude to another, interpolate between their quaternions with spherical linear interpolation, or slerp. It's "a rotation around a fixed axis with a constant angular velocity".[^scipy-slerp] Ken Shoemake's 1985 paper brought it to computer animation.[^shoemake][^sola]

Interpolating three Euler angles one by one doesn't. This cell goes from level flight to a yaw of 120°, a pitch of 60° and a roll of 40°, both ways, and measures how far the aircraft has turned from its start at each point:

```{code-cell} ipython3
:tags: [hide-input]

end = Rotation.from_euler("ZYX", [120, 60, 40], degrees=True)
slerp = Slerp([0, 1], Rotation.concatenate([Rotation.identity(), end]))

fraction = np.linspace(0, 1, 101)
by_slerp = np.degrees(slerp(fraction).magnitude())  # degrees turned from the start
by_angles = np.degrees(
    [
        Rotation.from_euler(
            "ZYX", f * np.array([120, 60, 40]), degrees=True
        ).magnitude()
        for f in fraction
    ]
)

fig = go.Figure()
fig.add_scatter(
    x=fraction, y=by_slerp, name="Slerp between quaternions", mode="lines"
)
fig.add_scatter(
    x=fraction, y=by_angles, name="Scaling yaw, pitch and roll", mode="lines"
)
fig.update_xaxes(title_text="Fraction of the way")
fig.update_yaxes(title_text="Turned from the start (°)")
fig
```

The slerp line is straight: equal steps turn the aircraft by equal amounts. The Euler angle line is curved, so the aircraft turns faster at the start than at the end.

## Scalar first or scalar last

$w$ is the quaternion's scalar part, and $x$, $y$ and $z$ are its vector part. Software stores the four numbers in one of two orders, and both are in wide use:

| Software | Order | Where it's defined |
| --- | --- | --- |
| MAVLink `ATTITUDE_QUATERNION` | $w, x, y, z$ | Fields `q1` to `q4`[^mavlink-common] |
| PX4 `VehicleAttitude` | $w, x, y, z$ | Field `q`[^px4-attitude] |
| MATLAB `quaternion` and Aerospace Toolbox | $w, x, y, z$ | Parts `a`, `b`, `c`, `d`[^matlab-quaternion][^matlab-aero] |
| MuJoCo | $w, x, y, z$ | Its data layout[^mujoco] |
| SciPy `Rotation` | $x, y, z, w$ | The default of `from_quat` and `as_quat`[^scipy-from-quat] |
| ROS `geometry_msgs/Quaternion` | $x, y, z, w$ | Fields `x`, `y`, `z`, `w`[^ros-quaternion] |
| Unity `Quaternion` | $x, y, z, w$ | Components `x`, `y`, `z`, `w`[^unity-quaternion] |
| Bevy and glam `Quat` | $x, y, z, w$ | `Quat::from_xyzw`[^glam] |

Eigen does both: its constructor takes $w$ first, and it stores the coefficients with $w$ last.[^eigen]

A quaternion read in the wrong order is still four numbers of unit length, so it's still a rotation, but a different one. SciPy takes either order, with `scalar_first`:[^scipy-from-quat]

```{code-cell} ipython3
turn = Rotation.from_euler("ZYX", [90, 0, 0], degrees=True)  # a quarter turn of yaw

print("scalar last (SciPy's default):", turn.as_quat())
print("scalar first:                 ", turn.as_quat(scalar_first=True))
```

The order of the numbers isn't the only convention. There are also two rules for the multiplication itself, known as Hamilton and JPL, and a quaternion can describe the rotation from body axes to world axes or the other way.[^sola][^sommer] This page uses Hamilton's rule, as MAVLink and PX4 do.[^mavlink-common][^px4-attitude] When you receive quaternions from another system, find all three in its documentation: the order, the multiplication rule, and the two frames.

## Convert to yaw, pitch and roll

To show an attitude as angles, convert it. For a scalar-first unit quaternion, with yaw, pitch and roll applied in that order:[^diebel]

$$
\begin{aligned}
\text{roll} &= \operatorname{atan2}\bigl(2(wx + yz),\ 1 - 2(x^2 + y^2)\bigr) \\
\text{pitch} &= \arcsin\bigl(2(wy - zx)\bigr) \\
\text{yaw} &= \operatorname{atan2}\bigl(2(wz + xy),\ 1 - 2(y^2 + z^2)\bigr)
\end{aligned}
$$

```{code-cell} ipython3
def to_yaw_pitch_roll(q):
    """Yaw, pitch and roll in degrees, from a unit quaternion [w, x, y, z]."""
    w, x, y, z = q
    roll = np.arctan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y))
    pitch = np.arcsin(
        np.clip(2 * (w * y - z * x), -1, 1)
    )  # clip guards against rounding just past 1
    yaw = np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))
    return np.degrees([yaw, pitch, roll])


attitude = Rotation.from_euler("ZYX", [40, 25, -10], degrees=True)

print("by hand:", to_yaw_pitch_roll(attitude.as_quat(scalar_first=True)))
print("SciPy:  ", attitude.as_euler("ZYX", degrees=True))
```

The conversion brings the singularity back. Near a pitch of 90°, yaw and roll aren't separately defined, and SciPy warns about gimbal lock when it converts such an attitude.[^scipy-as-euler] Compute, filter and store attitude as a quaternion, and convert to angles only to show them.

## Where quaternions came from

William Rowan Hamilton found the rule for multiplying quaternions on 16 October 1843, on a walk along the Royal Canal with his wife, on his way to a meeting of the Royal Irish Academy. He wrote to his son years later that he couldn't resist the impulse "to cut with a knife on a stone of Brougham Bridge, as we passed it, the fundamental formula":[^hamilton-letter]

$$
i^2 = j^2 = k^2 = ijk = -1
$$

Here $i$, $j$ and $k$ are the three directions that $x$, $y$ and $z$ multiply. `multiply()` above is this rule, written out for two quaternions.

## Quaternions in flight data

MAVLink's `ATTITUDE` message carries roll, pitch and yaw. Its `ATTITUDE_QUATERNION` message carries the attitude as `q1` to `q4`, with $w$ first, as the rotation from the vehicle's body axes to north-east-down axes.[^mavlink-common] [Introduction to MAVLink for beginners](mavlink.md) decodes a flight's `ATTITUDE` messages. PX4's `VehicleAttitude` message holds a quaternion with the same meaning.[^px4-attitude]

When Nominal reads a MAVLink telemetry log, each message field becomes a channel, such as `ATTITUDE.roll`, with the time the ground station received it.[^nominal-tlog] From a PX4 ULog flight log, each topic field becomes a channel.[^nominal-ulog] Nominal also stores a flight's video as a channel, and plays it back in step with the other data.[^nominal-video]

## Questions

### What is a quaternion in simple terms?

A quaternion is four numbers that describe a rotation in three dimensions. Three of them, x, y and z, point along the axis of the rotation, and the fourth, w, says how far to turn about it. [^sola]

### Why do quaternions have four numbers when a rotation has three degrees of freedom?

Yaw, pitch and roll have singularities at a pitch of 90° up or down, where roll and yaw can't be told apart.[^diebel] A unit quaternion has none: NASA's report on Skylab says its quaternion algorithm "had no singularities".[^skylab] The four numbers are held to unit length, which leaves three that are free.[^sola]

### What is gimbal lock?

Gimbal lock is the singularity of Euler angles. With yaw, pitch and roll, it happens at a pitch of 90° up or down, where the vehicle points straight up or down, roll and yaw can't be told apart, and the angles lose a degree of freedom.[^diebel][^scipy-as-euler]

### What does w mean in a quaternion?

w is the scalar part of the quaternion. For a rotation by an angle θ, w is the cosine of half of θ. It's 1 for no rotation, about 0.707 for a quarter turn, 0 for a half turn, and −1 for a full turn, which is the same rotation as 1.[^sola]

### Is a quaternion written w, x, y, z or x, y, z, w?

Both orders are in use. MAVLink, PX4, MATLAB and MuJoCo put w first. SciPy by default, ROS, Unity and Bevy put w last.[^mavlink-common][^px4-attitude][^matlab-quaternion][^mujoco][^scipy-from-quat][^ros-quaternion][^unity-quaternion][^glam]

### Are q and −q the same rotation?

Yes. Negating all four numbers of a unit quaternion gives the same rotation.[^sola]

### Does the order matter when you multiply quaternions?

Yes. Quaternion multiplication isn't commutative. With Hamilton's rule, the product of q2 and q1, in that order, applies q1 first and q2 second, and swapping them gives a different rotation.[^sola]

### Why does a quaternion have to be normalized?

A rotation is a quaternion of length 1. Depending on how software integrates it, the length can move away from 1 over time, so the software checks the length and divides the quaternion by it to bring it back.[^sola]

### How do you convert a quaternion to Euler angles in Python?

Use SciPy. Build a rotation with `Rotation.from_quat(q)`, passing `scalar_first=True` if w is first, and call `as_euler("ZYX", degrees=True)` for yaw, pitch and roll.[^scipy-from-quat][^scipy-as-euler]

### Who invented quaternions?

William Rowan Hamilton, on 16 October 1843. He cut the formula i² = j² = k² = ijk = −1 into a stone of a bridge on the Royal Canal as he passed it.[^hamilton-letter]

## Further reading

- Joan Solà, [Quaternion kinematics for the error-state Kalman filter](https://arxiv.org/abs/1711.02508), for the algebra, the conventions and the kinematics in one place.
- James Diebel, [Representing Attitude: Euler Angles, Unit Quaternions, and Rotation Vectors](https://www.astro.rug.nl/software/kapteyn-beta/_downloads/attitude.pdf), for the formulas that convert between them.
- [Quaternions in Python](quaternions-python.md), for short SciPy examples of each operation, on single quaternions and on a whole log.
- SciPy, [`scipy.spatial.transform.Rotation`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.html), for rotations in Python.
- [Introduction to MAVLink for beginners](mavlink.md), for the messages that carry a drone's attitude.
- [Kalman filters](../signal-processing-and-analysis/kalman/index.md), for how an attitude estimate combines gyros with other sensors.

## References

[^sola]: Joan Solà, ["Quaternion kinematics for the error-state Kalman filter"](https://arxiv.org/abs/1711.02508), arXiv:1711.02508, 2017. Sections 1.2.2, 2.4, 2.6, 2.7, 3.1 and 4.5 to 4.6. Retrieved 2026-12-14.
[^diebel]: James Diebel, ["Representing Attitude: Euler Angles, Unit Quaternions, and Rotation Vectors"](https://www.astro.rug.nl/software/kapteyn-beta/_downloads/attitude.pdf), Stanford University, 2006. Sections 5.6, 5.8 and 8.2. Retrieved 2026-12-14.
[^euler-theorem]: Toby Joseph, ["An alternative proof for Euler rotation theorem"](https://arxiv.org/abs/2008.05378), arXiv:2008.05378, 2020. Retrieved 2026-12-14.
[^alsj-gimbals]: Eric M. Jones and Paul Fjeld, ["Gimbal Angles, Gimbal Lock, and a Fourth Gimbal for Christmas"](https://apollojournals.org/alsj/gimbals.html), Apollo Lunar Surface Journal, 2000, revised 2011. Retrieved 2026-12-14.
[^skylab]: W. B. Chubb, H. F. Kennel, C. C. Rupp and S. M. Seltzer, ["Flight Performance of Skylab Attitude and Pointing Control System"](https://ntrs.nasa.gov/citations/19750016749), NASA TN D-8003, 1975. Retrieved 2026-12-14.
[^shoemake]: Ken Shoemake, ["Animating rotation with quaternion curves"](https://doi.org/10.1145/325165.325242), ACM SIGGRAPH Computer Graphics 19(3), 1985.
[^sommer]: Hannes Sommer, Igor Gilitschenski, Michael Bloesch, Stephan Weiss, Roland Siegwart and Juan Nieto, ["Why and How to Avoid the Flipped Quaternion Multiplication"](https://arxiv.org/abs/1801.07478), arXiv:1801.07478, 2018. Retrieved 2026-12-14.
[^hamilton-letter]: William Rowan Hamilton, letter to his son Archibald, 1865, reproduced in Amy Buchmann, ["A Brief History of Quaternions and of the Theory of Holomorphic Functions of Quaternionic Variables"](https://arxiv.org/abs/1111.6088), arXiv:1111.6088, 2011. Retrieved 2026-12-14.
[^scipy-from-quat]: SciPy, [`scipy.spatial.transform.Rotation.from_quat`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.from_quat.html). Retrieved 2026-12-14.
[^scipy-as-euler]: SciPy, [`scipy.spatial.transform.Rotation.as_euler`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.as_euler.html). Retrieved 2026-12-14.
[^scipy-slerp]: SciPy, [`scipy.spatial.transform.Slerp`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Slerp.html). Retrieved 2026-12-14.
[^mavlink-common]: MAVLink, ["MAVLINK Common Message Set (common.xml)"](https://mavlink.io/en/messages/common.html), MAVLink Developer Guide. Messages `ATTITUDE` and `ATTITUDE_QUATERNION`. Retrieved 2026-12-14.
[^px4-attitude]: PX4, ["VehicleAttitude (UORB message)"](https://docs.px4.io/main/en/msg_docs/VehicleAttitude.html), PX4 Guide. Retrieved 2026-12-14.
[^matlab-quaternion]: MathWorks, ["quaternion"](https://www.mathworks.com/help/nav/ref/quaternion.html). Retrieved 2026-12-14.
[^matlab-aero]: MathWorks, ["quatmultiply"](https://www.mathworks.com/help/aerotbx/ug/quatmultiply.html), Aerospace Toolbox. Retrieved 2026-12-14.
[^mujoco]: MuJoCo, ["Simulation"](https://mujoco.readthedocs.io/en/stable/programming/simulation.html), MuJoCo Documentation. Retrieved 2026-12-14.
[^ros-quaternion]: ROS 2, [`geometry_msgs/msg/Quaternion.msg`](https://github.com/ros2/common_interfaces/blob/rolling/geometry_msgs/msg/Quaternion.msg), common_interfaces. Retrieved 2026-12-14.
[^unity-quaternion]: Unity, ["Quaternion"](https://docs.unity.com/en-us/engine/current/script-reference/unityengine/quaternion), Unity Scripting API. Retrieved 2026-12-14.
[^glam]: glam, [`Quat`](https://docs.rs/glam/latest/glam/f32/struct.Quat.html), and Bevy, [`bevy::math::Quat`](https://docs.rs/bevy/latest/bevy/math/struct.Quat.html). Retrieved 2026-12-14.
[^eigen]: Eigen, [`Eigen::Quaternion`](https://libeigen.gitlab.io/eigen/docs-nightly/classEigen_1_1Quaternion.html). Retrieved 2026-12-14.
[^nominal-tlog]: Nominal, ["MAVLink telemetry logs"](https://docs.nominal.io/file-ingestion/mavlink-tlog/). Retrieved 2026-12-14.
[^nominal-ulog]: Nominal, ["PX4 ULog"](https://docs.nominal.io/file-ingestion/px4-ulog/). Retrieved 2026-12-14.
[^nominal-video]: Nominal, ["Video"](https://docs.nominal.io/file-ingestion/video/). Retrieved 2026-12-14.
