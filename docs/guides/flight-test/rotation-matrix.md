---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# What is a rotation matrix?

{.lead}
A rotation matrix is a grid of numbers that turns a vector without changing its length.[^diebel] In three dimensions it has nine numbers, in three rows and three columns.[^sola] Flight data uses one to take a vector measured in a vehicle's axes and write it in the world's axes, or the other way.[^diebel] This page builds rotation matrices in Python, checks what makes one valid, and converts them to quaternions and Euler angles.

Every chart on this page is interactive: hover to read values, and drag the slider. {download}`Download this page as a notebook <rotation-matrix.md>` to run its code in JupyterLab. [Running the notebooks](../notebooks/running.md) explains how to set it up.

```{youtube-short} watOruz1B-s
:title: What is a rotation matrix? Nine numbers, three arrows
:length: 1:39
:uploaded: 2026-12-18T11:50:29-05:00
:description: A rotation matrix as three arrows on a plane: nose, right wing and belly. How to turn a vector with it, undo the turn, and combine two turns.
```

## The short answer

Multiply a rotation matrix $R$ by a vector $v$ and you get the turned vector, $Rv$.[^sola] The matrix holds one rotation: an axis to turn about, and an angle to turn by.[^sola]

| Property | For a 3D rotation matrix |
| --- | --- |
| Size | 3 × 3, nine numbers[^sola] |
| Degrees of freedom | Three, because the nine numbers obey six constraints[^sola] |
| Columns | Unit length, and at right angles to each other[^sola] |
| Determinant | +1[^sola] |
| Inverse | The transpose, $R^{-1} = R^\mathsf{T}$[^diebel] |
| Two rotations, one after the other | The product of their matrices, which is also a rotation matrix[^diebel] |

The sections below show each row in code.

## Start in two dimensions

On a flat page, a rotation has one number, the angle $\theta$. The matrix that turns a vector counterclockwise by $\theta$ is

$$
R(\theta) = \begin{bmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{bmatrix}.
$$

This is the top left of the matrix for a turn about the $z$ axis in three dimensions.[^diebel] Diebel prints that matrix with the signs of the two sines swapped, because his matrix goes the other way. [Two conventions](#two-conventions) covers the difference.

This cell builds the matrix for 30° and turns three vectors with it:

```{code-cell} ipython3
import warnings

import numpy as np
import plotly.graph_objects as go
from learning.style import COLORS, set_plotly_style
from scipy.spatial.transform import Rotation

set_plotly_style()  # plots that suit the page in its light and dark themes
GRID = "rgba(128, 128, 128, 0.35)"
np.set_printoptions(precision=3, suppress=True)


def rotation_2d(degrees):
    """The 2 × 2 matrix that turns a vector counterclockwise by `degrees`."""
    theta = np.radians(degrees)
    return np.array(
        [
            [np.cos(theta), -np.sin(theta)],
            [np.sin(theta), np.cos(theta)],
        ]
    )


R = rotation_2d(30)
print(R)
print("the x axis, [1, 0], turns to", R @ [1, 0])  # @ is matrix multiplication
print("the y axis, [0, 1], turns to", R @ [0, 1])

v = np.array([2, 1])
print(f"[2, 1] turns to {R @ v}")
print(f"length before {np.linalg.norm(v):.3f}, after {np.linalg.norm(R @ v):.3f}")
```

The turned $x$ axis is the matrix's first column, and the turned $y$ axis is its second. That's the quickest way to read any rotation matrix: each column is where one axis ends up.

Drag the slider to turn the axes and the outline of an aircraft, and watch the columns change.

```{code-cell} ipython3
:tags: [hide-input]

# the outline of an aircraft seen from above, with its nose along x
OUTLINE = np.array(
    [
        [0.9, 0.0],
        [0.1, 0.12],
        [-0.15, 0.6],
        [-0.3, 0.6],
        [-0.25, 0.1],
        [-0.6, 0.08],
        [-0.7, 0.28],
        [-0.8, 0.28],
        [-0.75, 0.0],
        [-0.8, -0.28],
        [-0.7, -0.28],
        [-0.6, -0.08],
        [-0.25, -0.1],
        [-0.3, -0.6],
        [-0.15, -0.6],
        [0.1, -0.12],
        [0.9, 0.0],
    ]
)


def frame(degrees):
    """The outline and the two turned axes, as x and y lists for the three traces."""
    R = rotation_2d(degrees)
    shape = OUTLINE @ R.T  # turn every point of the outline
    xs = [shape[:, 0], [0, R[0, 0]], [0, R[0, 1]]]
    ys = [shape[:, 1], [0, R[1, 0]], [0, R[1, 1]]]
    return xs, ys


def title(degrees):
    R = rotation_2d(degrees)
    return (
        f"{degrees}°: first column [{R[0, 0]:.2f}, {R[1, 0]:.2f}], "
        f"second column [{R[0, 1]:.2f}, {R[1, 1]:.2f}]"
    )


xs, ys = frame(30)
fig = go.Figure(
    data=[
        go.Scatter(
            x=xs[0],
            y=ys[0],
            mode="lines",
            name="Aircraft",
            line=dict(color="gray"),
            fill="toself",
            fillcolor="rgba(128, 128, 128, 0.2)",
        ),
        go.Scatter(
            x=xs[1],
            y=ys[1],
            mode="lines+markers",
            name="First column",
            line=dict(color=COLORS[0], width=5),
            marker=dict(size=[0, 14], symbol="arrow", angleref="previous"),
        ),
        go.Scatter(
            x=xs[2],
            y=ys[2],
            mode="lines+markers",
            name="Second column",
            line=dict(color=COLORS[1], width=5),
            marker=dict(size=[0, 14], symbol="arrow", angleref="previous"),
        ),
    ]
)


def step(degrees):
    """A slider step: move all three traces, and write the columns in the title."""
    xs, ys = frame(degrees)
    return dict(
        label=f"{degrees}°",
        method="update",
        args=[dict(x=xs, y=ys), {"title.text": title(degrees)}],
    )


angles = list(range(0, 361, 15))
fig.update_xaxes(range=[-1.25, 1.25], title_text="x", gridcolor=GRID)
fig.update_yaxes(
    range=[-1.25, 1.25], title_text="y", gridcolor=GRID, scaleanchor="x"
)  # equal scales, so that a turn looks like a turn
fig.update_layout(
    title_text=title(30),
    title_font_size=14,
    title_y=0.97,
    height=600,
    margin=dict(t=90),
    legend=dict(orientation="h", y=1.02, yanchor="bottom"),
    sliders=[
        dict(
            active=2,
            steps=[step(a) for a in angles],
            x=0.08,
            len=0.84,
            pad=dict(t=50),  # clear of the x axis's title
            currentvalue=dict(visible=False),
            bgcolor="rgba(128, 128, 128, 0.25)",
            bordercolor=GRID,
            tickcolor=GRID,
        )
    ],
)
fig
```

## Three dimensions, three axes

In three dimensions, the simplest rotations turn about one coordinate axis.[^diebel] SciPy's `Rotation` class builds them, and `as_matrix` returns the matrix.[^scipy-as-matrix] This cell prints a 30° turn about each axis:

```{code-cell} ipython3
for axis in "xyz":
    print(f"30° about {axis}:")
    print(Rotation.from_euler(axis, 30, degrees=True).as_matrix())
```

Each matrix leaves its own axis alone, which is the row and column with a single 1. The other two rows and columns hold the two-dimensional matrix from above.

A vehicle's attitude is one rotation, from the world's axes to the vehicle's. The examples on this page use the axes MAVLink and PX4 use: for the aircraft, $x$ out of the nose, $y$ out of the right wing and $z$ down, and for the world, north, east and down.[^mavlink-common][^px4-attitude] This cell builds the attitude with a yaw of 40°, a pitch of 10° and a roll of 30°:

```{code-cell} ipython3
attitude = Rotation.from_euler("ZYX", [40, 10, 30], degrees=True)  # yaw, pitch, roll
R = attitude.as_matrix()
print(R)
print("the nose points along", R[:, 0], "(north, east, down)")
```

The columns are the aircraft's three axes, written in the world's axes.[^diebel] The first column is the nose. It points mostly north and east, and a little up, because down is positive.

## See the columns in 3D

This chart draws the three columns on a 3D model. The model is NASA's mesh of the Space Shuttle orbiter, thinned to 1,648 triangles and stored as an STL file.[^nasa-3d] A binary STL file is an 80-byte header, a count, and then 50 bytes for each triangle: a normal, three corners and a 2-byte attribute.[^stl] NumPy reads it with one structured type:

```{code-cell} ipython3
from learning.data.aero import space_shuttle

STL = np.dtype(
    [("normal", "<f4", 3), ("corners", "<f4", (3, 3)), ("attribute", "<u2")]
)
triangles = np.fromfile(space_shuttle.path, dtype=STL, offset=84)["corners"]

# Mesh3d wants each vertex once, and three vertex numbers for each triangle
vertices, faces = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
faces = faces.reshape(-1, 3)
print(f"{len(triangles)} triangles, {len(vertices)} vertices")
```

The mesh is in body axes, with the nose along $x$. To turn the whole orbiter, multiply every vertex by the matrix: `vertices @ R.T` does that for all of them at once.

Drag the slider. It yaws the orbiter to 40°, then pitches it to 10°, then rolls it to 30°, and ends at the attitude above. The three lines are the matrix's columns, and the numbers beside the chart are the matrix.

```{code-cell} ipython3
:tags: [hide-input]

def to_plot(points):
    """North, east, down to the plot's axes: east, north, up."""
    points = np.atleast_2d(points)
    return points[:, 1], points[:, 0], -points[:, 2]


# yaw first, then pitch, then roll, in steps of 5°
steps = (
    [(yaw, 0, 0) for yaw in range(0, 41, 5)]
    + [(40, pitch, 0) for pitch in (5, 10)]
    + [(40, 10, roll) for roll in range(5, 31, 5)]
)
NAMES = ["Column 1: nose", "Column 2: right wing", "Column 3: belly"]


def frame(yaw, pitch, roll):
    """The turned mesh and the three columns, as x, y and z lists for the four traces."""
    R = Rotation.from_euler("ZYX", [yaw, pitch, roll], degrees=True).as_matrix()
    parts = [vertices @ R.T] + [
        np.array([[0, 0, 0], 1.5 * R[:, k]]) for k in range(3)
    ]
    xs, ys, zs = zip(*(to_plot(np.round(part, 3)) for part in parts))
    rows = "<br>".join(
        "  ".join(f"{value:5.2f}" for value in row + 0.0) for row in np.round(R, 2)
    )
    return (
        list(xs),
        list(ys),
        list(zs),
        f"yaw {yaw}°, pitch {pitch}°, roll {roll}°<br><br>{rows}",
    )


xs, ys, zs, text = frame(0, 0, 0)
fig = go.Figure(
    data=[
        go.Mesh3d(
            x=xs[0],
            y=ys[0],
            z=zs[0],
            i=faces[:, 0],
            j=faces[:, 1],
            k=faces[:, 2],
            color="#b8bcc4",
            flatshading=True,
            lighting=dict(ambient=0.45, diffuse=0.8, specular=0.15),
            hoverinfo="skip",
            name="Orbiter",
        )
    ]
    + [
        go.Scatter3d(
            x=xs[k + 1],
            y=ys[k + 1],
            z=zs[k + 1],
            mode="lines",
            name=NAMES[k],
            line=dict(color=COLORS[k], width=8),
        )
        for k in range(3)
    ]
)


def step(yaw, pitch, roll):
    """A slider step: move the mesh and the columns, and write the matrix."""
    xs, ys, zs, text = frame(yaw, pitch, roll)
    return dict(
        label=f"{yaw}, {pitch}, {roll}",
        method="update",
        args=[dict(x=xs, y=ys, z=zs), {"annotations[0].text": text}],
    )


axis_style = dict(
    range=[-1.6, 1.6],
    showticklabels=False,
    gridcolor=GRID,
    backgroundcolor="rgba(0, 0, 0, 0)",
)
fig.update_layout(
    height=620,
    margin=dict(l=0, r=0, t=110, b=0),
    legend=dict(x=1.0, xanchor="right", y=1.0, yanchor="bottom"),
    annotations=[
        dict(
            text=text,
            x=0,
            y=1.0,
            xref="paper",
            yref="paper",
            xanchor="left",
            yanchor="bottom",
            align="left",
            showarrow=False,
            font=dict(family="monospace", size=14),
        )
    ],
    scene=dict(
        aspectmode="cube",
        xaxis=dict(title_text="East", **axis_style),
        yaxis=dict(title_text="North", **axis_style),
        zaxis=dict(title_text="Up", **axis_style),
        camera=dict(eye=dict(x=1.3, y=-1.3, z=0.8)),
    ),
    sliders=[
        dict(
            steps=[step(*angles) for angles in steps],
            x=0.08,
            len=0.84,
            currentvalue=dict(prefix="Yaw, pitch, roll (°): "),
            bgcolor="rgba(128, 128, 128, 0.25)",
            bordercolor=GRID,
            tickcolor=GRID,
        )
    ],
)
fig
```

At the start, the matrix is the identity: each of the orbiter's axes lies along one of the world's. As the orbiter yaws, the first two columns change and the third stays put, because a yaw turns about the down axis.

## What makes a matrix a rotation matrix

Most 3 × 3 matrices aren't rotations. A rotation has to keep the length of every vector and the angle between every pair of vectors. That forces the columns to have unit length and to be at right angles to each other, which is written $R^\mathsf{T}R = I$. A matrix that passes this test is called orthogonal.[^sola]

Orthogonal matrices include reflections, which turn a right hand into a left hand. A rotation matrix has a second condition that rules them out: its determinant is +1. A reflection's determinant is −1.[^sola]

```{code-cell} ipython3
def is_rotation(M):
    """True if `M` is orthogonal with a determinant of +1."""
    orthogonal = np.allclose(M.T @ M, np.eye(3))
    return bool(orthogonal and np.isclose(np.linalg.det(M), 1))


mirror = np.diag([1.0, 1.0, -1.0])  # flips z, a reflection
stretch = np.diag([2.0, 1.0, 1.0])  # doubles x

for name, M in [("attitude", R), ("mirror", mirror), ("stretch", stretch)]:
    print(
        f"{name:9s} determinant {np.linalg.det(M):+.0f}, rotation matrix: {is_rotation(M)}"
    )
```

The nine numbers obey six constraints: three columns of unit length, and three pairs at right angles. That leaves three degrees of freedom, the same number as yaw, pitch and roll.[^sola]

## The inverse is the transpose

To undo a rotation, swap the matrix's rows and columns. The inverse of a rotation matrix is its transpose.[^diebel][^sola] No matrix inversion is needed.

```{code-cell} ipython3
print("transpose equals inverse:", np.allclose(R.T, np.linalg.inv(R)))

nose_in_world = R @ [1, 0, 0]
print("and back again:", np.round(R.T @ nose_in_world, 3) + 0)  # + 0 turns -0 into 0
```

## Order matters

To apply one rotation and then another, multiply their matrices. The product is one rotation matrix that does both.[^diebel] The matrix next to the vector is applied first, so the rotations read from right to left.[^diebel]

Swap the order and you get a different rotation. This cell turns the aircraft's nose by 90° of pitch and 90° of yaw, each about the world's axes, in both orders:

```{code-cell} ipython3
yaw = Rotation.from_euler("z", 90, degrees=True).as_matrix()
pitch = Rotation.from_euler("y", 90, degrees=True).as_matrix()
nose = [1, 0, 0]  # pointing north

print(
    "pitch, then yaw:", np.round((yaw @ pitch) @ nose, 3) + 0
)  # + 0 turns -0 into 0
print("yaw, then pitch:", np.round((pitch @ yaw) @ nose, 3) + 0)
print("same matrix:", np.allclose(yaw @ pitch, pitch @ yaw))
```

Pitch first, and the nose ends up pointing straight up, which is −1 on the down axis. Yaw first, and it ends up pointing east. Scalars multiply in any order, and rotation matrices don't.

(two-conventions)=
## Two conventions

A rotation matrix for an attitude comes in two forms, and "both are in current use".[^diebel]

- **Body to world.** Multiply by a vector written in the vehicle's axes, and get the same vector written in the world's axes. This is the matrix above, and the one SciPy's `as_matrix` returns for an attitude built from yaw, pitch and roll.
- **World to body.** Multiply by a vector in the world's axes, and get it in the vehicle's axes. Diebel's report uses this form.[^diebel]

Each is the transpose of the other.[^diebel] A formula copied from a source that uses the other form gives a wrong answer that still looks like a rotation. Before combining two sources, check which form each one uses.[^diebel]

The same choice goes by other names. A matrix that moves a vector is called active, and a matrix that keeps the vector and changes the axes it's written in is called passive. The two are transposes of each other.[^sola] SciPy's `apply` says that one rotation can be read either way.[^scipy-apply]

This cell uses both forms. Gravity points straight down in the world's axes. An aircraft with its nose up and its right wing down sees gravity partly behind it and partly to its right:

```{code-cell} ipython3
gravity_world = np.array([0, 0, 9.81])  # north, east, down, in m/s²

# world to body: the transpose
gravity_body = R.T @ gravity_world
print("gravity in the aircraft's axes:", gravity_body)

# the same with SciPy, which takes the transpose when inverse=True
print("with SciPy:                    ", attitude.apply(gravity_world, inverse=True))
```

### Direction cosine matrix

A direction cosine matrix (DCM) is another name for a rotation matrix. Each of its numbers is the cosine of the angle between one of the vehicle's axes and one of the world's.[^diebel] SciPy's `from_matrix` and `as_matrix` were called `from_dcm` and `as_dcm` in earlier versions.[^scipy-from-matrix][^scipy-as-matrix]

## Convert a rotation matrix

A rotation matrix, a unit quaternion and a set of Euler angles can all hold the same attitude. SciPy reads a matrix with `from_matrix` and writes any of the others.[^scipy-from-matrix]

```{code-cell} ipython3
r = Rotation.from_matrix(R)

print("quaternion (w, x, y, z):", r.as_quat(scalar_first=True))
print("yaw, pitch, roll (°):   ", r.as_euler("ZYX", degrees=True))
print("rotation vector (°):    ", r.as_rotvec(degrees=True))
```

The rotation vector points along the axis of the rotation, and its length is the angle. The angle also comes straight from the matrix, as $\arccos((\operatorname{tr} R - 1)/2)$, where $\operatorname{tr} R$ is the sum of the three numbers on the diagonal.[^sola]

```{code-cell} ipython3
angle = np.degrees(np.arccos((np.trace(R) - 1) / 2))
print(f"angle from the trace:      {angle:.2f}°")
print(f"length of rotation vector: {np.degrees(r.magnitude()):.2f}°")
```

### From an axis and an angle

Going the other way, Rodrigues' rotation formula builds the matrix from a unit axis $u$ and an angle $\phi$:

$$
R = I + \sin\phi\,[u]_\times + (1 - \cos\phi)\,[u]_\times^2,
$$

where $[u]_\times$ is the matrix that takes a cross product with $u$.[^sola]

```{code-cell} ipython3
def rodrigues(axis, degrees):
    """The matrix for a turn of `degrees` about `axis`, by Rodrigues' formula."""
    u = np.asarray(axis, dtype=float)
    u /= np.linalg.norm(u)
    phi = np.radians(degrees)
    cross = np.array(
        [
            [0, -u[2], u[1]],
            [u[2], 0, -u[0]],
            [-u[1], u[0], 0],
        ]
    )
    return np.eye(3) + np.sin(phi) * cross + (1 - np.cos(phi)) * cross @ cross


M = rodrigues([1, 1, 0], 60)
print(M)

rotvec = np.radians(60) * np.array([1, 1, 0]) / np.sqrt(2)
print("matches SciPy:", np.allclose(M, Rotation.from_rotvec(rotvec).as_matrix()))
```

### To Euler angles, and gimbal lock

The conversion to Euler angles fails at one attitude. With yaw, pitch and roll, it's a pitch of ±90°, where yaw and roll can't be told apart.[^diebel] The "pitch, then yaw" matrix from above has its nose straight up. SciPy warns, and sets the third angle to zero:[^scipy-as-euler]

```{code-cell} ipython3
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    angles = Rotation.from_matrix(yaw @ pitch).as_euler("ZYX", degrees=True)

print("yaw, pitch, roll (°):", angles)
print("warning:", caught[0].message)
```

The matrix itself has no such trouble. [What is gimbal lock?](gimbal-lock.md) covers why the angles do.

## Repair a matrix that isn't quite a rotation

A matrix read from a file may be rounded, and a rounded rotation matrix no longer passes the test. `from_matrix` handles this. If its input isn't orthogonal, it stores an orthogonal approximation of it.[^scipy-from-matrix]

```{code-cell} ipython3
rounded = np.round(R, 2)  # as if read from a file with two decimal places
print(
    f"rounded:  determinant {np.linalg.det(rounded):.4f}, rotation matrix: {is_rotation(rounded)}"
)

repaired = Rotation.from_matrix(rounded)
fixed = repaired.as_matrix()
print(
    f"repaired: determinant {np.linalg.det(fixed):.4f}, rotation matrix: {is_rotation(fixed)}"
)

error = np.degrees((repaired * attitude.inv()).magnitude())
print(f"angle between the repaired attitude and the original: {error:.2f}°")
```

## Rotation matrix or quaternion?

Both hold the same rotations. They differ in size and in how they're kept valid.[^sola]

| | Rotation matrix | Unit quaternion |
| --- | --- | --- |
| Numbers stored | 9 | 4 |
| Constraints to keep | 6 | 1 |
| Rotate a vector $x$ | $Rx$ | $q \otimes x \otimes q^*$ |
| Combine two rotations | $R_1 R_2$ | $q_1 \otimes q_2$ |
| Inverse | $R^\mathsf{T}$ | $q^*$ |
| Values for one rotation | One matrix | Two, $q$ and $-q$ |

PX4 reports attitude as a quaternion, and MAVLink has an `ATTITUDE_QUATERNION` message.[^px4-attitude][^mavlink-common] Convert the quaternion to a matrix to read where each axis points. [What is a quaternion?](quaternions.md) explains the four numbers, and [Quaternions in Python](quaternions-python.md) has the code to work with a log of them.

## Questions

### What is a rotation matrix in simple terms?

A rotation matrix is a grid of numbers that turns a vector when you multiply the two, without changing the vector's length.[^diebel] In three dimensions it's 3 × 3, and its columns are where the three axes end up.[^sola][^diebel]

### Is a rotation matrix orthogonal?

Yes. Its columns have unit length and are at right angles to each other, so $R^\mathsf{T}R = I$. Not every orthogonal matrix is a rotation: reflections are orthogonal too.[^sola]

### What is the determinant of a rotation matrix?

It's +1. An orthogonal matrix with a determinant of −1 is a reflection.[^sola]

### What is the inverse of a rotation matrix?

Its transpose, $R^{-1} = R^\mathsf{T}$.[^diebel][^sola]

### Does the order of rotation matrices matter?

Yes. The product of two rotation matrices applies the one nearest the vector first, and swapping them gives a different rotation.[^diebel] The page's example ends with the nose pointing up in one order and east in the other.

### How many degrees of freedom does a rotation matrix have?

Three. A 3 × 3 rotation matrix has nine numbers and six constraints.[^sola]

### Is a direction cosine matrix the same as a rotation matrix?

Yes. A direction cosine matrix is a rotation matrix, named for what its numbers are: the cosines of the angles between the vehicle's axes and the world's.[^diebel] Check whether it goes from body to world or from world to body.

### What is the difference between an active and a passive rotation matrix?

An active matrix moves a vector. A passive matrix leaves the vector alone and changes the axes it's written in. Each is the transpose of the other.[^sola]

### How do I convert a rotation matrix to Euler angles in Python?

Use SciPy: `Rotation.from_matrix(R).as_euler("ZYX", degrees=True)` returns yaw, pitch and roll.[^scipy-from-matrix][^scipy-as-euler] Name the axis sequence your data uses, and expect a warning at gimbal lock.

### How do I convert a rotation matrix to a quaternion in Python?

Use SciPy: `Rotation.from_matrix(R).as_quat()` returns the quaternion as x, y, z, w.[^scipy-from-matrix][^scipy-as-quat] Pass `scalar_first=True` for w, x, y, z.

## Further reading

- [What is a quaternion?](quaternions.md), for the four numbers that hold the same rotations.
- [What is gimbal lock?](gimbal-lock.md), for where the conversion to Euler angles fails.
- [Quaternions in Python](quaternions-python.md), for more of SciPy's `Rotation` class.
- James Diebel, [Representing Attitude: Euler Angles, Unit Quaternions, and Rotation Vectors](https://www.astro.rug.nl/software/kapteyn-beta/_downloads/attitude.pdf), for the matrix of every Euler angle sequence.
- Joan Solà, [Quaternion kinematics for the error-state Kalman filter](https://arxiv.org/abs/1711.02508), for rotation matrices and quaternions side by side.

## References

[^diebel]: James Diebel, ["Representing Attitude: Euler Angles, Unit Quaternions, and Rotation Vectors"](https://www.astro.rug.nl/software/kapteyn-beta/_downloads/attitude.pdf), Stanford University, 2006. Sections 2, 2.1, 2.4 to 2.7 and 5.6.6. Retrieved 2026-12-17.
[^sola]: Joan Solà, ["Quaternion kinematics for the error-state Kalman filter"](https://arxiv.org/abs/1711.02508), arXiv:1711.02508, 2017. Sections 2.2, 2.3 and 3.1.3, and Table 1. Retrieved 2026-12-14.
[^scipy-from-matrix]: SciPy, [`scipy.spatial.transform.Rotation.from_matrix`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.from_matrix.html). Retrieved 2026-12-18.
[^scipy-as-matrix]: SciPy, [`scipy.spatial.transform.Rotation.as_matrix`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.as_matrix.html). Retrieved 2026-12-18.
[^scipy-apply]: SciPy, [`scipy.spatial.transform.Rotation.apply`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.apply.html). Retrieved 2026-12-18.
[^scipy-as-euler]: SciPy, [`scipy.spatial.transform.Rotation.as_euler`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.as_euler.html). Retrieved 2026-12-17.
[^scipy-as-quat]: SciPy, [`scipy.spatial.transform.Rotation.as_quat`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.as_quat.html). Retrieved 2026-12-18.
[^nasa-3d]: NASA, ["Space Shuttle (C)"](https://github.com/nasa/NASA-3D-Resources/tree/master/3D%20Models/Space%20Shuttle%20(C)), NASA 3D Resources. Retrieved 2026-12-18.
[^stl]: Library of Congress, ["STL (STereoLithography) File Format, Binary"](https://www.loc.gov/preservation/digital/formats/fdd/fdd000505.shtml), Sustainability of Digital Formats. Retrieved 2026-12-18.
[^mavlink-common]: MAVLink, ["MAVLINK Common Message Set (common.xml)"](https://mavlink.io/en/messages/common.html), MAVLink Developer Guide. Messages `ATTITUDE` and `ATTITUDE_QUATERNION`. Retrieved 2026-12-14.
[^px4-attitude]: PX4, ["VehicleAttitude (UORB message)"](https://docs.px4.io/main/en/msg_docs/VehicleAttitude.html), PX4 Guide. Retrieved 2026-12-14.
