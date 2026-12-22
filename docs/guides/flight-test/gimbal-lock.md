---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# What is gimbal lock?

{.lead}
Gimbal lock is what happens to three rotation angles when two of their axes line up: the angles lose a degree of freedom, and two of them can no longer be told apart.[^scipy-as-euler][^diebel] With yaw, pitch and roll, it happens when the nose points straight up or straight down.[^diebel] This page shows gimbal lock in Python, what it did on Apollo, and how flight software avoids it.

Every chart on this page is interactive: hover to read values, and drag the slider. {download}`Download this page as a notebook <gimbal-lock.md>` to run its code in JupyterLab. [Running the notebooks](../notebooks/running.md) explains how to set it up.

```{youtube-short} 520E4f5DTfg
:title: Gimbal lock, explained
:length: 1:31
:uploaded: 2026-12-17T20:24:24-08:00
:description: Why three angles fail when a vehicle points straight up, what Apollo did about it, and why flight software uses four numbers.
```

## The short answer

Yaw, pitch and roll are three turns, each about its own axis. Yaw turns the nose left or right, pitch tips it up or down, and roll tilts the wings. Applied in that order, each about the aircraft's own axes, they're a set of Euler angles.[^mavlink-common][^diebel]

At a pitch of 90°, the aircraft points straight up, and "roll and yaw are indistinguishable".[^diebel] Both now turn the aircraft about the same vertical line. Two of the three angles do one job, and no angle is left for the third direction.

| | Away from lock | At lock |
| --- | --- | --- |
| Pitch | Anything but ±90° | +90° or −90° |
| Yaw and roll axes | Different lines | The same line |
| Angles for one attitude | One set | Many sets |
| Yaw and roll rates | Close to the aircraft's turn rate | Unbounded |

Gimbal lock is a property of the angles, not of the aircraft. The aircraft can still turn any way it likes. A unit quaternion describes the same attitudes and "completely avoids the problem".[^diebel] [What is a quaternion?](quaternions.md) explains how.

## Two axes line up

Each Euler angle turns the aircraft about an axis. With yaw, pitch and roll, the yaw axis is vertical, the pitch axis runs along the wing after the yaw, and the roll axis runs out of the nose after the yaw and the pitch. Pitch the nose up, and the roll axis tips up with it, toward the yaw axis.

The body axes here are the ones MAVLink and PX4 use: $x$ out of the nose, $y$ out of the right wing, and $z$ down.[^mavlink-common][^px4-attitude] SciPy's `Rotation` class builds a rotation from Euler angles.[^scipy-as-euler] This cell finds the roll axis at five pitch angles, and the angle between it and the yaw axis:

```{code-cell} ipython3
import warnings

import numpy as np
import plotly.graph_objects as go
from learning.style import COLORS, set_plotly_style
from scipy.spatial.transform import Rotation

set_plotly_style()  # plots that suit the page in its light and dark themes
GRID = "rgba(128, 128, 128, 0.35)"
np.set_printoptions(precision=3, suppress=True)

YAW_AXIS = np.array([0.0, 0.0, 1.0])  # z, down
PITCH_AXIS = np.array([0.0, 1.0, 0.0])  # y, along the right wing


def roll_axis(pitch):
    """The roll axis, out of the nose, after pitching up by `pitch` degrees."""
    # "ZYX" is yaw about z, then pitch about y, then roll about x, each about the aircraft's own axes
    return Rotation.from_euler("ZYX", [0, pitch, 0], degrees=True).apply([1, 0, 0])


def between(pitch):
    """The angle in degrees between the yaw axis and the roll axis, as lines."""
    return np.degrees(np.arccos(abs(roll_axis(pitch) @ YAW_AXIS)))


for pitch in [0, 30, 60, 85, 90]:
    print(
        f"pitch {pitch:2d}°: roll axis {roll_axis(pitch)}, {between(pitch):4.1f}° from the yaw axis"
    )
```

At a pitch of 90° the roll axis is the yaw axis, pointing the other way. Drag the slider to pitch the nose up and watch the roll axis swing onto the yaw axis.

```{code-cell} ipython3
:tags: [hide-input]

def to_plot(v):
    """Body axes (forward, right, down) to the plot's axes (right, forward, up)."""
    v = np.atleast_2d(v)
    return v[:, 1], v[:, 0], -v[:, 2]


def axis_line(v, color, name):
    """A line through the origin along the axis `v`."""
    x, y, z = to_plot(np.array([-v, v]))
    return go.Scatter3d(
        x=x, y=y, z=z, mode="lines", name=name, line=dict(color=color, width=8)
    )


def title(pitch):
    return (
        f"Pitch {pitch}°: the roll axis is {between(pitch):.0f}° from the yaw axis"
    )


pitches = list(range(0, 91, 10))
fig = go.Figure(
    data=[
        axis_line(YAW_AXIS, COLORS[0], "Yaw axis"),
        axis_line(PITCH_AXIS, COLORS[1], "Pitch axis"),
        axis_line(roll_axis(0), COLORS[2], "Roll axis"),
    ]
)


def step(pitch):
    """A slider step: move the roll axis, and write the angle in the title."""
    x, y, z = to_plot(np.array([-roll_axis(pitch), roll_axis(pitch)]))
    return dict(
        label=f"{pitch}°",
        method="update",
        args=[dict(x=[x], y=[y], z=[z]), {"title.text": title(pitch)}, [2]],
    )


axis_style = dict(
    range=[-1.1, 1.1],
    showticklabels=False,
    gridcolor=GRID,
    backgroundcolor="rgba(0, 0, 0, 0)",
)
fig.update_layout(
    title_text=title(0),
    title_font_size=14,
    height=520,
    margin=dict(l=0, r=0, t=50, b=0),
    legend=dict(orientation="h", y=1.0),
    scene=dict(
        aspectmode="cube",
        xaxis=dict(title_text="Right", **axis_style),
        yaxis=dict(title_text="Forward", **axis_style),
        zaxis=dict(title_text="Up", **axis_style),
        camera=dict(eye=dict(x=1.5, y=-1.5, z=0.9)),
    ),
    sliders=[
        dict(
            steps=[step(p) for p in pitches],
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

## Many angles, one attitude

Away from lock, one attitude has one set of yaw, pitch and roll. At lock it has many. This cell builds two attitudes with the nose straight up. Their yaw and roll differ, and the attitude is the same:

```{code-cell} ipython3
a = Rotation.from_euler(
    "ZYX", [30, 90, 0], degrees=True
)  # yaw 30°, pitch 90°, roll 0°
b = Rotation.from_euler(
    "ZYX", [0, 90, -30], degrees=True
)  # yaw 0°, pitch 90°, roll -30°

print("same attitude:", a.approx_equal(b))
```

Going the other way, from an attitude to angles, there is no single answer to give. SciPy warns, and sets the third angle to zero. The angles it returns "still represent the correct rotation".[^scipy-as-euler]

```{code-cell} ipython3
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    yaw, pitch, roll = b.as_euler("ZYX", degrees=True)

print(f"yaw {yaw:.0f}°, pitch {pitch:.0f}°, roll {roll:.0f}°")
print("warning:", caught[0].message)
```

Attitude `b` went in as a roll of −30° and came back as a yaw of 30°. Nothing is wrong with the attitude. The names "yaw" and "roll" have stopped meaning different things.

## Near lock, the angles race

Lock is a single pitch angle, and an aircraft rarely hits it exactly. The trouble starts on the way there. The formula that turns the aircraft's turn rate into yaw, pitch and roll rates has $1/\cos\theta$ in front of it, where $\theta$ is the pitch.[^diebel] As the pitch nears 90°, $\cos\theta$ nears zero, and the yaw and roll rates grow without limit.

This cell flies three pull-ups. In each, the aircraft pitches up at a steady 30° a second, about its own wing axis, starting with a small bank. The bank makes the nose pass beside the vertical and not through it: with a bank of 10° the pitch peaks at 80°, and with 2° it peaks at 88°. The chart is the yaw rate, found by differencing the yaw angle.

```{code-cell} ipython3
:tags: [hide-input]

time = np.arange(0, 6, 0.002)  # seconds
RATE = 30  # the aircraft's turn rate, degrees a second

fig = go.Figure()
for k, bank in enumerate([10, 5, 2]):
    start = Rotation.from_euler("ZYX", [0, 0, bank], degrees=True)
    turn = np.outer(np.radians(RATE * time), [0, 1, 0])  # about y, the wing axis
    pull_up = start * Rotation.from_rotvec(turn)
    angles = pull_up.as_euler("ZYX")  # yaw, pitch and roll, in radians
    yaw_rate = np.degrees(np.gradient(np.unwrap(angles[:, 0]), time))
    print(
        f"bank {bank:2d}°: pitch peaks at {np.degrees(angles[:, 1]).max():.0f}°,",
        f"yaw rate peaks at {abs(yaw_rate).max():4.0f}° a second",
    )
    fig.add_scatter(
        x=time,
        y=abs(yaw_rate),
        name=f"Bank {bank}°",
        mode="lines",
        line=dict(color=COLORS[k]),
    )
fig.add_hline(y=RATE, line=dict(color="gray", dash="dash"))
fig.add_annotation(
    x=0.6,
    y=np.log10(RATE),  # on a log axis, an annotation's y is the exponent
    yshift=12,
    text="The aircraft's turn rate",
    showarrow=False,
)
fig.update_xaxes(title_text="Time (s)")
fig.update_yaxes(
    title_text="Yaw rate (° a second)", type="log", range=[1, 3.1]
)  # a log axis, from 10 to about 1,250
fig.update_layout(height=420)
fig
```

The aircraft turns at 30° a second throughout. Three seconds in, as the nose passes the vertical, the yaw angle swings through most of a half turn, and the closer the pass, the faster the swing. A filter or controller that works in yaw, pitch and roll sees that swing as real motion.

The same three pull-ups as quaternions have no such spike. Each number of a unit quaternion stays between −1 and 1, and changes at a rate set by the aircraft's turn rate.[^sola]

```{code-cell} ipython3
q = pull_up.as_quat(
    scalar_first=True
)  # the pull-up with a bank of 2°, as w, x, y, z
q_rate = np.gradient(q, time, axis=0)

print(
    "fastest change in any of the four numbers:", f"{abs(q_rate).max():.3f} a second"
)
print("half the turn rate, in radians a second:  ", f"{np.radians(RATE) / 2:.3f}")
```

## Where the name comes from

The singularities of Euler angles "are said to arise from gimbal lock", a name borrowed from hardware.[^diebel] The Apollo inertial measurement unit (IMU) held its platform inside three nested gimbals, which let the spacecraft turn around the platform.[^hoag]

The Apollo IMU had outer, middle and inner gimbals.[^alsj-gimbals] David Hoag of the MIT Instrumentation Laboratory defined the problem in 1963: "Gimbal lock occurs when the outer gimbal axis is carried around by vehicle motion to be parallel to the inner gimbal axis." At that point "the three gimbal axes lie in a single plane", and no gimbal can take up a turn about the line square to that plane.[^hoag]

On Apollo, this happened when the middle gimbal reached 90°.[^alsj-gimbals] Hoag put the safe range for the middle gimbal at within 80° of zero.[^hoag] Paul Fjeld, in the Apollo Lunar Surface Journal, describes what the computer did about it: it "flashed a 'gimbal lock' warning at 70 degrees and froze the IMU at 85 degrees", and then "waited for a realignment".[^alsj-gimbals]

Gemini's platform had a fourth gimbal.[^alsj-gimbals] Hoag's memo weighs one for Apollo. A fourth gimbal would add 15 pounds and 725 cubic inches to the IMU, with another servo and more power. He concluded that its advantages "seem to be outweighed by the equipment simplicity, size advantages, and corresponding implied reliability" of three.[^hoag]

So crews flew around it. On Apollo 11, about two hours after the landing, Mission Control told Michael Collins in the command module: "We noticed you are maneuvering very close to gimbal lock. I suggest you move back away." Collins answered: "How about sending me a fourth gimbal for Christmas."[^alsj-gimbals]

## How to avoid gimbal lock

Every set of three Euler angles has a singularity somewhere. Sequences that use three different axes, such as yaw, pitch and roll, have it where the second angle is ±90°. Sequences that repeat an axis have it where the second angle is zero or 180°.[^diebel] Choosing a different sequence moves the lock, and doesn't remove it. Yaw, pitch and roll suit vehicles "that do not perform vertical or inverted maneuvers, such as land vehicles, boats and ships, and transport aircraft".[^diebel]

There are three ways around it.

1. **Store attitude as a quaternion.** A unit quaternion has no singularity.[^diebel] NASA's report on Skylab says its quaternion algorithm "had no singularities".[^skylab] PX4 reports attitude as a quaternion.[^px4-attitude]
2. **Convert to angles only to show them.** People read yaw, pitch and roll more easily than four numbers. Compute, filter and store the quaternion, and convert at the end. Near a pitch of 90°, expect the yaw and roll on the display to swing.
3. **Switch angle sets near the singularity.** Software that must work in Euler angles can change to another sequence when the attitude nears lock.[^diebel]

This cell shows the first two. It takes the two attitudes from above, which have different angles, and writes them as quaternions:

```{code-cell} ipython3
print("a:", a.as_quat(scalar_first=True))  # w, x, y, z
print("b:", b.as_quat(scalar_first=True))
```

The two quaternions are the same four numbers, because the two attitudes are the same attitude.

In flight data, MAVLink's `ATTITUDE` message carries roll, pitch and yaw, and its `ATTITUDE_QUATERNION` message carries the same attitude as a quaternion.[^mavlink-common] If a log has both and the vehicle flies near vertical, analyze the quaternion. [Quaternions in Python](quaternions-python.md) has the code to work with a log of them.

## Questions

### What is gimbal lock in simple terms?

Gimbal lock is when two of the three axes used to describe an orientation line up. The two angles about those axes then do the same job, and one direction of turning has no angle left to describe it.[^diebel][^hoag]

### At what angle does gimbal lock happen?

With yaw, pitch and roll, at a pitch of 90° up or down, where the vehicle points straight up or straight down.[^diebel] On the Apollo IMU it was at a middle gimbal angle of 90°.[^alsj-gimbals]

### Does gimbal lock stop the vehicle from turning?

No. It's a property of the three angles, or of the three gimbals that measure them. The angles lose a degree of freedom, and the first and third can't be found uniquely.[^scipy-as-euler] On Apollo, the computer froze the IMU near lock, and the platform then had to be realigned.[^alsj-gimbals]

### Do quaternions have gimbal lock?

No. Using unit quaternions for attitude "completely avoids the problem of gimbal lock".[^diebel]

### Why do yaw and roll jump near a pitch of 90°?

The formula for the yaw and roll rates divides by the cosine of the pitch, which is zero at 90°.[^diebel] Close to 90°, a small turn of the vehicle is a large change in yaw and roll.

### Does changing the order of the Euler angles fix gimbal lock?

No. It moves the singularity to a different attitude. Sequences with three different axes have it where the second angle is ±90°, and sequences that repeat an axis have it where the second angle is zero or 180°.[^diebel]

### Why does SciPy warn about gimbal lock?

`Rotation.as_euler` warns when the attitude is at the singularity, where the first and third angles can't be found uniquely. It sets the third angle to zero. The angles it returns still give the correct rotation.[^scipy-as-euler]

### Why did Apollo have three gimbals and not four?

A fourth gimbal would have added 15 pounds, 725 cubic inches and more parts to the IMU. The MIT Instrumentation Laboratory's memo on the choice judged that three gimbals were simpler, smaller and more reliable.[^hoag]

## Further reading

- [What is a quaternion?](quaternions.md), for the four numbers that replace three angles.
- [Quaternions in Python](quaternions-python.md), for SciPy examples of each operation.
- [What is a rotation matrix?](rotation-matrix.md), for the nine numbers that hold the same attitude.
- James Diebel, [Representing Attitude: Euler Angles, Unit Quaternions, and Rotation Vectors](https://www.astro.rug.nl/software/kapteyn-beta/_downloads/attitude.pdf), for the formulas of each Euler angle sequence and its singularities.
- David Hoag, [Considerations of Apollo IMU Gimbal Lock](https://apollojournals.org/alsj/e-1344.htm), for the engineering trade between three gimbals and four.
- Eric M. Jones and Paul Fjeld, [Gimbal Angles, Gimbal Lock, and a Fourth Gimbal for Christmas](https://apollojournals.org/alsj/gimbals.html), for how Apollo crews flew around it.

## References

[^diebel]: James Diebel, ["Representing Attitude: Euler Angles, Unit Quaternions, and Rotation Vectors"](https://www.astro.rug.nl/software/kapteyn-beta/_downloads/attitude.pdf), Stanford University, 2006. Sections 5.5.6, 5.6.1, 5.6.4, 5.6.6, 5.8 and 5.9. Retrieved 2026-12-17.
[^hoag]: David Hoag, ["Apollo Guidance and Navigation: Considerations of Apollo IMU Gimbal Lock"](https://apollojournals.org/alsj/e-1344.htm), MIT Instrumentation Laboratory Document E-1344, April 1963. Retrieved 2026-12-17.
[^alsj-gimbals]: Eric M. Jones and Paul Fjeld, ["Gimbal Angles, Gimbal Lock, and a Fourth Gimbal for Christmas"](https://apollojournals.org/alsj/gimbals.html), Apollo Lunar Surface Journal, 2000, revised 2011. Retrieved 2026-12-17.
[^scipy-as-euler]: SciPy, [`scipy.spatial.transform.Rotation.as_euler`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.as_euler.html). Retrieved 2026-12-17.
[^sola]: Joan Solà, ["Quaternion kinematics for the error-state Kalman filter"](https://arxiv.org/abs/1711.02508), arXiv:1711.02508, 2017. Section 4.5. Retrieved 2026-12-14.
[^skylab]: W. B. Chubb, H. F. Kennel, C. C. Rupp and S. M. Seltzer, ["Flight Performance of Skylab Attitude and Pointing Control System"](https://ntrs.nasa.gov/citations/19750016749), NASA TN D-8003, 1975. Retrieved 2026-12-14.
[^mavlink-common]: MAVLink, ["MAVLINK Common Message Set (common.xml)"](https://mavlink.io/en/messages/common.html), MAVLink Developer Guide. Messages `ATTITUDE` and `ATTITUDE_QUATERNION`. Retrieved 2026-12-14.
[^px4-attitude]: PX4, ["VehicleAttitude (UORB message)"](https://docs.px4.io/main/en/msg_docs/VehicleAttitude.html), PX4 Guide. Retrieved 2026-12-14.
