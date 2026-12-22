---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# Quaternions in Python

{.lead}
SciPy's `Rotation` class creates, converts, multiplies and interpolates quaternions in Python.[^scipy-rotation] Each section of this page is one task, with a cell you can copy: create a quaternion, convert it, rotate a vector, combine rotations, and work with a whole flight's attitude at once.

[What is a quaternion?](quaternions.md) explains what the four numbers mean. This page is about using them. {download}`Download this page as a notebook <quaternions-python.md>` to run its code in JupyterLab. [Running the notebooks](../notebooks/running.md) explains how to set it up.

## Set up

The examples need NumPy, SciPy and pandas. Plotly draws the one chart.

```{code-cell} ipython3
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from learning.style import COLORS, set_plotly_style
from scipy.spatial.transform import Rotation, Slerp

set_plotly_style()  # plots that suit the page in its light and dark themes
np.set_printoptions(precision=3, suppress=True)
```

A `Rotation` object holds one rotation, or an array of them. It reads and writes six representations: quaternions, rotation matrices, rotation vectors, modified Rodrigues parameters, Euler angles and Davenport angles.[^scipy-rotation]

This page writes a quaternion with the scalar part first, $[w, x, y, z]$, as MAVLink does.[^mavlink-common] SciPy's default is scalar last, $[x, y, z, w]$, so every call that reads or writes a quaternion here passes `scalar_first=True`.[^scipy-from-quat]

## Create a quaternion

Each cell in this section builds the same rotation, a quarter turn about $z$, from a different starting point.

### From four numbers

`from_quat` takes the four numbers. It normalizes them to unit length, so the input doesn't have to be exact.[^scipy-from-quat]

```{code-cell} ipython3
q = Rotation.from_quat([0.707, 0, 0, 0.707], scalar_first=True)  # w, x, y, z

q.as_quat(scalar_first=True)  # the stored quaternion has a length of exactly 1
```

### From an axis and an angle

A rotation vector points along the axis of the turn, and its length is the angle.[^scipy-from-rotvec] Multiply a unit axis by the angle to make one.

```{code-cell} ipython3
axis = np.array([0, 0, 1])
from_axis = Rotation.from_rotvec(90 * axis, degrees=True)

from_axis.as_quat(scalar_first=True)
```

### From yaw, pitch and roll

`from_euler` takes the order of the axes and the angles. Uppercase letters turn about the body's own axes, which SciPy calls intrinsic rotations. Lowercase letters turn about fixed axes, which it calls extrinsic.[^scipy-from-euler] `"ZYX"` is yaw, then pitch, then roll, each about the vehicle's own axes.

```{code-cell} ipython3
from_angles = Rotation.from_euler(
    "ZYX", [90, 0, 0], degrees=True
)  # yaw, pitch, roll

from_angles.as_quat(scalar_first=True)
```

### From a rotation matrix

```{code-cell} ipython3
matrix = np.array(
    [
        [0, -1, 0],
        [1, 0, 0],
        [0, 0, 1],
    ]
)
from_matrix = Rotation.from_matrix(matrix)

from_matrix.as_quat(scalar_first=True)
```

`approx_equal` compares two rotations by the angle between them. Its default tolerance is $10^{-8}$ radians, and `atol` sets another.[^scipy-approx-equal] The first quaternion was typed to three decimal places, so it needs a looser one:

```{code-cell} ipython3
print("axis and angle = angles:", from_axis.approx_equal(from_angles))
print("axis and angle = matrix:", from_axis.approx_equal(from_matrix))
print(
    "axis and angle = four numbers, to 0.1°:",
    from_axis.approx_equal(q, atol=0.1, degrees=True),
)
```

## Convert a quaternion

Every representation has an `as_` method. This cell starts from one quaternion and writes it five ways:

```{code-cell} ipython3
attitude = Rotation.from_quat([0.9, 0.1, 0.3, 0.3], scalar_first=True)

print("quaternion, w first:  ", attitude.as_quat(scalar_first=True))
print("quaternion, w last:   ", attitude.as_quat())
print("yaw, pitch, roll (°): ", attitude.as_euler("ZYX", degrees=True))
print("rotation vector (°):  ", attitude.as_rotvec(degrees=True))
print(f"angle of the turn (°): {np.degrees(attitude.magnitude()):.3f}")
print("rotation matrix:")
print(attitude.as_matrix())
```

`magnitude` returns the angle of the turn in radians, from 0 to $\pi$.[^scipy-magnitude]

For a sequence of three different axes, such as `"ZYX"`, `as_euler` returns the first and third angles between −180° and 180°, and the second between −90° and 90°. At gimbal lock it raises a warning and sets the third angle to zero.[^scipy-as-euler]

## Work with an array of quaternions

Pass `from_quat` an array with one quaternion in each row, and the `Rotation` holds all of them. Every method on this page then works on the whole array in one call.[^scipy-rotation]

```{code-cell} ipython3
rows = np.array(
    [
        [1.0, 0.0, 0.0, 0.0],  # no rotation
        [0.707, 0.707, 0.0, 0.0],  # a quarter turn about x
        [0.707, 0.0, 0.707, 0.0],  # a quarter turn about y
    ]
)
many = Rotation.from_quat(rows, scalar_first=True)

print("how many:", len(many))
print("the second:", many[1].as_quat(scalar_first=True))
print("the last two, as rotation vectors (°):")
print(many[1:].as_rotvec(degrees=True))
```

`Rotation.concatenate` joins several `Rotation` objects into one.[^scipy-concatenate]

```{code-cell} ipython3
both = Rotation.concatenate([many, from_axis])

len(both)
```

### Quaternions in a pandas DataFrame

The examples below use a table with a time column and four quaternion columns. The columns have the names of the fields in MAVLink's `ATTITUDE_QUATERNION` message, `q1` to `q4`, with $w$ in `q1`.[^mavlink-common]

This cell makes such a table for the rest of the page to use: 20 seconds of a steady turn, with 30° of bank, 5° of pitch and the heading changing at 9° a second. The samples are unevenly spaced.

```{code-cell} ipython3
rng = np.random.default_rng(1)
time = np.sort(np.concatenate([[0, 20], rng.uniform(0, 20, 118)]))  # seconds, uneven

turn = Rotation.from_euler(
    "ZYX",
    np.column_stack([9 * time, np.full_like(time, 5), np.full_like(time, 30)]),
    degrees=True,
)
log = pd.DataFrame(turn.as_quat(scalar_first=True), columns=["q1", "q2", "q3", "q4"])
log.insert(0, "time", time)

log.head()
```

To work with the table, turn the four columns into one `Rotation`. This cell adds yaw, pitch and roll columns:

```{code-cell} ipython3
flight = Rotation.from_quat(
    log[["q1", "q2", "q3", "q4"]].to_numpy(), scalar_first=True
)
log[["yaw", "pitch", "roll"]] = flight.as_euler("ZYX", degrees=True)

log.head().round(3)
```

## Rotate a vector

`apply` rotates a vector, or one vector for each rotation in an array.[^scipy-apply] If a quaternion is the rotation from a vehicle's body axes to world axes, as MAVLink's is, `apply` takes a vector's body components and returns its world components.[^mavlink-common][^scipy-apply]

`apply(..., inverse=True)` applies the inverse rotation, which goes the other way.[^scipy-apply] This cell banks an aircraft 30° to the right, and finds what its accelerometer axes see of gravity. The axes are $x$ forward, $y$ right and $z$ down:

```{code-cell} ipython3
banked = Rotation.from_euler("ZYX", [0, 0, 30], degrees=True)

right_wing = banked.apply([0, 1, 0])  # body to world
gravity = banked.apply([0, 0, 9.81], inverse=True)  # world to body

print("right wing, in world axes:", right_wing)
print("gravity, in body axes:    ", gravity)
```

The right wing points partly down, and gravity has a component along the right wing.

With an array of rotations, one call rotates a vector by every row. This is the direction of the nose at each row of the log, as north, east and down components:

```{code-cell} ipython3
nose = flight.apply([1, 0, 0])

nose[:3]
```

## Combine and undo rotations

`*` composes two rotations. `p * q` is "q followed by p": the rotation on the right is applied first.[^scipy-mul]

```{code-cell} ipython3
yaw = Rotation.from_euler("Z", 90, degrees=True)
pitch = Rotation.from_euler("Y", 20, degrees=True)

print("yaw * pitch:", (yaw * pitch).as_euler("ZYX", degrees=True))
print("pitch * yaw:", (pitch * yaw).as_euler("ZYX", degrees=True))
```

The two orders give different attitudes. `yaw * pitch` matches `from_euler("ZYX", [90, 20, 0])`.

`inv` returns the inverse rotation. `**` raises a rotation to a power: it scales the angle of the turn and keeps the axis, so `r ** 0.5` is half the turn and `r ** -1` is the inverse.[^scipy-inv][^scipy-pow]

```{code-cell} ipython3
r = Rotation.from_rotvec([0, 0, 80], degrees=True)

print("r:         ", r.as_rotvec(degrees=True))
print("r.inv():   ", r.inv().as_rotvec(degrees=True))
print("r ** 0.5:  ", (r**0.5).as_rotvec(degrees=True))
print("r * r.inv():", (r * r.inv()).as_rotvec(degrees=True))
```

## Measure the angle between two attitudes

The rotation from attitude `a` to attitude `b` is `a.inv() * b`, and its `magnitude` is the angle between them.[^scipy-mul][^scipy-magnitude] One number says how far apart two attitudes are, whichever axis the difference is about.

```{code-cell} ipython3
commanded = Rotation.from_euler("ZYX", [45, 10, 0], degrees=True)
measured = Rotation.from_euler("ZYX", [47, 9, 1.5], degrees=True)

error = commanded.inv() * measured

print(f"attitude error: {np.degrees(error.magnitude()):.2f}°")
```

With arrays, the same line gives one angle for each row. This is how far the aircraft turns between one row of the log and the next:

```{code-cell} ipython3
between_rows = flight[:-1].inv() * flight[1:]

np.degrees(between_rows.magnitude())[:5]
```

## Get angular rate from quaternions

The rotation between two rows, as a rotation vector, divided by the time between them, is the average angular rate over that interval, about the body axes.[^sola] It's what a rate gyro on the vehicle measures.

```{code-cell} ipython3
dt = np.diff(log["time"].to_numpy())
rate = between_rows.as_rotvec(degrees=True) / dt[:, None]  # degrees per second

rates = pd.DataFrame(rate, columns=["roll rate", "pitch rate", "yaw rate"])
rates.describe().loc[["mean", "min", "max"]].round(3)
```

The turn is steady, so the three body rates are constant. The heading changes at 9° a second. The aircraft is banked, so that rate shows up on both the pitch and the yaw axes of the body.

## Pick one sign

A quaternion and its negative are the same rotation.[^sola] Two tools can write the same attitude with opposite signs. `as_quat(canonical=True)` picks the one whose $w$ is positive.[^scipy-as-quat]

```{code-cell} ipython3
flipped = Rotation.from_quat([-0.9, -0.1, -0.3, -0.3], scalar_first=True)

print("as given: ", flipped.as_quat(scalar_first=True))
print("canonical:", flipped.as_quat(canonical=True, scalar_first=True))
print("same rotation as before:", flipped.approx_equal(attitude))
```

## Resample with slerp

To put attitude on a different set of times, interpolate it with `Slerp`. Between each pair of samples it turns about a fixed axis at a constant angular velocity.[^scipy-slerp] This cell resamples the uneven log to 50 samples a second:

```{code-cell} ipython3
slerp = Slerp(log["time"].to_numpy(), flight)

even_time = np.arange(0, 20, 0.02)  # inside the log's own time range
even = slerp(even_time)

print(len(flight), "rows in,", len(even), "rows out")
```

```{code-cell} ipython3
:tags: [hide-input]

fig = go.Figure()
for k, name in enumerate("wxyz"):
    fig.add_scatter(
        x=even_time,
        y=even.as_quat(scalar_first=True)[:, k],
        name=f"{name}, resampled",
        mode="lines",
        line=dict(color=COLORS[k]),
        legendgroup=name,
    )
    fig.add_scatter(
        x=log["time"],
        y=log[f"q{k + 1}"],
        name=f"{name}, logged",
        mode="markers",
        marker=dict(color=COLORS[k], size=5),
        legendgroup=name,
    )
fig.update_xaxes(title_text="Time (s)")
fig.update_yaxes(title_text="Quaternion")
fig.update_layout(height=420)
fig
```

The dots are the logged rows, and the lines are the resampled attitude.

Don't interpolate the four columns one at a time. Halfway along a straight line between two unit quaternions, the result is shorter than 1:

```{code-cell} ipython3
start = np.array([1.0, 0, 0, 0])
quarter_turn = np.array([0.7071, 0, 0, 0.7071])

halfway = (start + quarter_turn) / 2

print("halfway:", halfway, " length:", round(np.linalg.norm(halfway), 3))
```

For an interpolation with a continuous angular rate and acceleration, SciPy has `RotationSpline`.[^scipy-spline]

## Average several attitudes

`mean` returns the average of an array of rotations, with optional weights. It's the chordal L2 mean, which minimizes the weighted sum of squared distances between rotation matrices.[^scipy-mean]

This cell makes 200 noisy readings of one attitude and averages them. `Rotation.random` makes uniformly distributed random rotations, and takes a generator as `rng`.[^scipy-random] Raising each to a small power turns it into a small disturbance.

```{code-cell} ipython3
truth = Rotation.from_euler("ZYX", [40, 25, -10], degrees=True)
noise = Rotation.random(200, rng=np.random.default_rng(2)) ** 0.03
readings = truth * noise

one_reading = np.degrees((truth.inv() * readings[0]).magnitude())
average = np.degrees((truth.inv() * readings.mean()).magnitude())

print(f"one reading is off by  {one_reading:.2f}°")
print(f"the average is off by  {average:.2f}°")
```

## If you know MATLAB

MATLAB's `quaternion` object covers the same tasks, with $w$ first.[^matlab-quaternion] These are its functions next to the SciPy calls this page uses:

| Task | MATLAB | SciPy |
| --- | --- | --- |
| Create from four parts | `quaternion(A,B,C,D)`, `quaternion(matrix)` | `Rotation.from_quat(rows, scalar_first=True)` |
| Create from rotation vectors | `quaternion(RV,"rotvec")` | `Rotation.from_rotvec(rv)` |
| Create from Euler angles | `quaternion(E,"eulerd",RS,PF)` | `Rotation.from_euler(seq, angles, degrees=True)` |
| Create from rotation matrices | `quaternion(RM,"rotmat",PF)` | `Rotation.from_matrix(rm)` |
| Get the four parts | `compact`, `parts` | `as_quat(scalar_first=True)` |
| Convert | `eulerd`, `rotvec`, `rotmat` | `as_euler`, `as_rotvec`, `as_matrix` |
| Rotate a vector | `rotatepoint` | `apply(v)` |
| Rotate a frame | `rotateframe` | `apply(v, inverse=True)` |
| Normalize | `normalize` | `from_quat` does it |
| Multiply | `*` | `*` |
| Conjugate | `conj` | `inv()` |
| Power | `power` | `**` |
| Angular distance | `dist` | `(a.inv() * b).magnitude()` |
| Interpolate | `slerp`, `interp1` | `Slerp` |
| Mean rotation | `meanrot` | `mean()` |
| Random rotations | `randrot` | `Rotation.random` |
| Angular velocity | `angvel` | [Get angular rate from quaternions](#get-angular-rate-from-quaternions) |

MATLAB's Euler angle and rotation matrix functions take a `"point"` or `"frame"` argument, and SciPy's take the case of the axis letters.[^matlab-quaternion][^scipy-from-euler] Check a known attitude in both before you move numbers between them.

A `Rotation` is always a unit quaternion, because `from_quat` normalizes its input.[^scipy-from-quat] MATLAB's object also adds and subtracts quaternions, and takes their exponential and logarithm.[^matlab-quaternion] In Python, the [numpy-quaternion](https://quaternion.readthedocs.io/) package adds a quaternion data type to NumPy for that kind of arithmetic.[^numpy-quaternion]

## Questions

### How do you create a quaternion in Python?

Use SciPy: `Rotation.from_quat([w, x, y, z], scalar_first=True)`. Without `scalar_first=True`, SciPy reads the four numbers as x, y, z, w. It normalizes them to unit length.[^scipy-from-quat]

### Is a SciPy quaternion w first or w last?

Last, by default: `from_quat` and `as_quat` use x, y, z, w. Pass `scalar_first=True` to either for w, x, y, z.[^scipy-from-quat][^scipy-as-quat]

### How do you multiply two quaternions in Python?

Make each a SciPy `Rotation` and use `*`. `p * q` applies q first, then p.[^scipy-mul]

### How do you rotate a vector by a quaternion in Python?

Call `Rotation.from_quat(q).apply(vector)`. Add `inverse=True` to apply the inverse rotation.[^scipy-apply]

### How do you convert a quaternion to Euler angles in Python?

Call `as_euler("ZYX", degrees=True)` on the `Rotation` for yaw, pitch and roll about the vehicle's own axes. Uppercase letters are intrinsic rotations, and lowercase are extrinsic.[^scipy-as-euler][^scipy-from-euler]

### How do you interpolate between quaternions in Python?

Use `scipy.spatial.transform.Slerp`. Build it from the sample times and a `Rotation` that holds the samples, then call it with the times you want.[^scipy-slerp]

### How do you find the angle between two quaternions in Python?

With two SciPy rotations `a` and `b`, `(a.inv() * b).magnitude()` is the angle between them in radians.[^scipy-mul][^scipy-magnitude]

## Further reading

- [What is a quaternion?](quaternions.md), for what the four numbers mean and why attitude uses them.
- SciPy, [`scipy.spatial.transform.Rotation`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.html), for every method of the class.
- Joan Solà, [Quaternion kinematics for the error-state Kalman filter](https://arxiv.org/abs/1711.02508), for the maths behind each operation.
- [Introduction to MAVLink for beginners](mavlink.md), for the messages that carry a drone's attitude.

## References

[^scipy-rotation]: SciPy, [`scipy.spatial.transform.Rotation`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.html). Retrieved 2026-12-14.
[^scipy-from-quat]: SciPy, [`Rotation.from_quat`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.from_quat.html). Retrieved 2026-12-14.
[^scipy-as-quat]: SciPy, [`Rotation.as_quat`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.as_quat.html). Retrieved 2026-12-14.
[^scipy-from-rotvec]: SciPy, [`Rotation.from_rotvec`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.from_rotvec.html). Retrieved 2026-12-14.
[^scipy-from-euler]: SciPy, [`Rotation.from_euler`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.from_euler.html). Retrieved 2026-12-14.
[^scipy-as-euler]: SciPy, [`Rotation.as_euler`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.as_euler.html). Retrieved 2026-12-14.
[^scipy-approx-equal]: SciPy, [`Rotation.approx_equal`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.approx_equal.html). Retrieved 2026-12-14.
[^scipy-magnitude]: SciPy, [`Rotation.magnitude`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.magnitude.html). Retrieved 2026-12-14.
[^scipy-concatenate]: SciPy, [`Rotation.concatenate`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.concatenate.html). Retrieved 2026-12-14.
[^scipy-apply]: SciPy, [`Rotation.apply`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.apply.html). Retrieved 2026-12-14.
[^scipy-mul]: SciPy, [`Rotation.__mul__`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.__mul__.html). Retrieved 2026-12-14.
[^scipy-inv]: SciPy, [`Rotation.inv`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.inv.html). Retrieved 2026-12-14.
[^scipy-pow]: SciPy, [`Rotation.__pow__`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.__pow__.html). Retrieved 2026-12-14.
[^scipy-slerp]: SciPy, [`scipy.spatial.transform.Slerp`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Slerp.html). Retrieved 2026-12-14.
[^scipy-spline]: SciPy, [`scipy.spatial.transform.RotationSpline`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.RotationSpline.html). Retrieved 2026-12-14.
[^scipy-mean]: SciPy, [`Rotation.mean`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.mean.html). Retrieved 2026-12-14.
[^scipy-random]: SciPy, [`Rotation.random`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.random.html). Retrieved 2026-12-14.
[^sola]: Joan Solà, ["Quaternion kinematics for the error-state Kalman filter"](https://arxiv.org/abs/1711.02508), arXiv:1711.02508, 2017. Sections 2.4 and 4.5. Retrieved 2026-12-14.
[^mavlink-common]: MAVLink, ["MAVLINK Common Message Set (common.xml)"](https://mavlink.io/en/messages/common.html), MAVLink Developer Guide. Message `ATTITUDE_QUATERNION`. Retrieved 2026-12-14.
[^matlab-quaternion]: MathWorks, ["quaternion"](https://www.mathworks.com/help/nav/ref/quaternion.html), and its function pages ["rotatepoint"](https://www.mathworks.com/help/nav/ref/quaternion.rotatepoint.html) and ["rotateframe"](https://www.mathworks.com/help/nav/ref/quaternion.rotateframe.html). Retrieved 2026-12-14.
[^numpy-quaternion]: Mike Boyle, [numpy-quaternion](https://quaternion.readthedocs.io/). Retrieved 2026-12-14.
