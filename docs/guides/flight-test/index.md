{.category-title .category-paper-airplane}
# Flight Test

{.lead}
Reading, decoding and plotting the data that aircraft and drones produce in flight.

This section is for students and engineers who are new to flight test data. Each guide is a notebook that builds its subject from nothing in Python, with charts you can drag and hover on. Start with the carpet plot if you want to read performance charts, and go on to the airfoil carpet to see what the shape of a wing does. The V-n diagram guide covers the chart of airspeed against load factor that shows what an airplane's structure is designed for. Read the quaternion guide to understand how flight data records which way a vehicle points, and the Python guide after it for the code to work with that data. The gimbal lock guide shows where yaw, pitch and roll fail, and the rotation matrix guide covers the nine numbers that turn a vector from one set of axes to another. Read the MAVLink guide if you fly small drones, and the Chapter 10 guide if you work with the recorders on larger test aircraft.

::::{grid} 1 2 4 4
:gutter: 4
:margin: 4 0 0 0

:::{grid-item-card} What is a carpet plot?
:link: carpet-plot
:link-type: doc
:img-top: /_static/thumbnails/carpet-plot.svg
:img-alt: Two families of crossing lines that form a slanted grid, with one point marked on it
:class-card: category-card

One output against two inputs on a flat page: how a carpet plot is built, how to read one, and how to draw one with Plotly.
:::

:::{grid-item-card} A carpet plot for the shape of a wing
:link: airfoil-carpet-plot
:link-type: doc
:img-top: /_static/thumbnails/airfoil-carpet-plot.svg
:img-alt: An airfoil tilted into the air, above a slanted grid of crossing lines with one point marked on it
:class-card: category-card

How camber and angle of attack set a wing's lift: bend an airfoil, tilt it, and fly three wings across one carpet.
:::

:::{grid-item-card} What is a V-n diagram?
:link: vn-diagram
:link-type: doc
:img-top: /_static/thumbnails/vn-diagram.svg
:img-alt: A closed outline with a curved left side and a flat top, crossed by a dashed line, with one point inside
:class-card: category-card

Airspeed against load factor: build the flight envelope from the stall line, the limit load factors and the design speeds, and plot a flight on it.
:::

:::{grid-item-card} What is a quaternion?
:link: quaternions
:link-type: doc
:img-top: /_static/thumbnails/quaternions.svg
:img-alt: A paper airplane turned about an axis through it, above four boxes labeled w, x, y and z
:class-card: category-card

The four numbers that hold a vehicle's attitude: build them from an axis and an angle, multiply them, and see why three angles lock.
:::

:::{grid-item-card} Quaternions in Python
:link: quaternions-python
:link-type: doc
:img-top: /_static/thumbnails/quaternions-python.svg
:img-alt: Four boxes labeled w, x, y and z, an arrow, and a line of Python that reads them with SciPy
:class-card: category-card

Short SciPy examples to copy: create and convert quaternions, rotate vectors, combine rotations, and resample a flight's attitude.
:::

:::{grid-item-card} What is gimbal lock?
:link: gimbal-lock
:link-type: doc
:img-top: /_static/thumbnails/gimbal-lock.svg
:img-alt: Three nested rings, two of them lying in the same plane, with a line through their shared axis
:class-card: category-card

Why yaw, pitch and roll fail when the nose points straight up: watch two axes line up, see what Apollo did about it, and how quaternions avoid it.
:::

:::{grid-item-card} What is a rotation matrix?
:link: rotation-matrix
:link-type: doc
:img-top: /_static/thumbnails/rotation-matrix.svg
:img-alt: A three by three grid of numbers, with an arrow turned to a new direction beside it
:class-card: category-card

The nine numbers that turn a vector: build one in 2D and 3D, check that it's valid, and convert it to a quaternion or to Euler angles.
:::

:::{grid-item-card} Introduction to MAVLink for beginners
:link: mavlink
:link-type: doc
:img-top: /_static/thumbnails/mavlink.svg
:img-alt: A drone and a ground station joined by a row of bytes
:class-card: category-card

The protocol small drones speak: build a message in Python, take its bytes apart, check its checksum, and decode a flight.
:::

:::{grid-item-card} What is IRIG 106 Chapter 10?
:link: chapter-10
:link-type: doc
:img-top: /_static/thumbnails/chapter-10.svg
:img-alt: A file drawn as a row of packets of different sizes, each starting with a header
:class-card: category-card

The file format of flight data recorders: read the 24-byte packet header by hand, name the channels, and decode a 1553 bus.
:::
::::
