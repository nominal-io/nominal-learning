{.category-title .category-pulse}
# Process Instrumentation

{.lead}
How sensors and final control elements measure and manipulate pressure, level, temperature, flow, vibration and chemistry in a process.

This section is for engineers and technicians who read process data and need to know where it comes from. Eight short guides condense chapters of the open textbook [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/index.html) by Tony R. Kuphaldt, which is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Each guide links to the chapter it condenses. Two notebooks work through RTD wiring and cold-junction compensation in Python. [Sensors and instrumentation](../sensors-and-instrumentation.md) covers wiring sensors to a DAQ and 4–20 mA loops, and [Measurement quality](../measurement-quality.md) covers error and calibration.

::::{grid} 1 2 4 4
:gutter: 4
:margin: 4 0 0 0

:::{grid-item-card} Instrumentation diagrams and tags
:link: /guides/process-instrumentation/instrumentation-diagrams
:link-type: doc
:img-top: /_static/thumbnails/instrumentation-diagrams.svg
:img-alt: Two instrument bubbles, LT 204 and LIC 204, joined by a dashed signal line, with a dashed line to a control valve below
:class-card: category-card

How to read a P&ID, an instrument tag such as LIC-204, and a loop diagram, with a worked level loop.
:::

:::{grid-item-card} Pressure measurement
:link: /guides/process-instrumentation/pressure-measurement
:link-type: doc
:img-top: /_static/thumbnails/pressure-measurement.svg
:img-alt: A round dial gauge with a yellow needle and a short pipe below it
:class-card: category-card

How manometers, Bourdon tubes and electrical sensors measure pressure, and how DP transmitters connect to a process.
:::

:::{grid-item-card} Level measurement
:link: /guides/process-instrumentation/level-measurement
:link-type: doc
:img-top: /_static/thumbnails/level-measurement.svg
:img-alt: A tank with a wavy liquid surface and an upward arrow marking the level span
:class-card: category-card

Choose a level method by what it depends on: hydrostatic pressure, displacers, echo, weight, capacitance or radiation.
:::

:::{grid-item-card} Temperature measurement
:link: /guides/process-instrumentation/temperature-measurement
:link-type: doc
:img-top: /_static/thumbnails/temperature-measurement.svg
:img-alt: A thermometer beside a rising curve with three marked points
:class-card: category-card

How RTDs, thermocouples, infrared sensors and thermowells measure temperature, and how to wire and read them.
:::

:::{grid-item-card} RTD wiring in Python
:link: /guides/process-instrumentation/rtd-wiring
:link-type: doc
:img-top: /_static/thumbnails/rtd-wiring.svg
:img-alt: Three RTD circuits with two, three and four lead wires, each ending in a resistor
:class-card: category-card

A notebook that computes the lead-wire error of 2-wire, 3-wire and 4-wire RTD connections, and of two wiring mistakes.
:::

:::{grid-item-card} Cold-junction compensation in Python
:link: /guides/process-instrumentation/cold-junction-compensation
:link-type: doc
:img-top: /_static/thumbnails/cold-junction-compensation.svg
:img-alt: A thermocouple's two wires from a hot junction to a terminal block, with a small sensor at the block
:class-card: category-card

A notebook that compensates a type K thermocouple reading with the NIST reference functions, step by step.
:::

:::{grid-item-card} Flow measurement
:link: /guides/process-instrumentation/flow-measurement
:link-type: doc
:img-top: /_static/thumbnails/flow-measurement.svg
:img-alt: An orifice plate in a pipe, with streamlines narrowing at the plate and taps leading to a transmitter above
:class-card: category-card

How to read a differential pressure signal as flow, and how to choose between the main flowmeter families.
:::

:::{grid-item-card} Control valves
:link: /guides/process-instrumentation/control-valves
:link-type: doc
:img-top: /_static/thumbnails/control-valves.svg
:img-alt: A valve symbol with a diaphragm actuator on top, a green flow arrow on the pipe and a cyan air-supply arrow
:class-card: category-card

How a valve body, actuator and positioner throttle a flow, and how to size and diagnose one.
:::

:::{grid-item-card} Vibration measurement
:link: /guides/process-instrumentation/vibration-measurement
:link-type: doc
:img-top: /_static/thumbnails/vibration-measurement.svg
:img-alt: A shaft's cross-section with a probe beside it, next to a sine wave around a dashed line
:class-card: category-card

How displacement, velocity and acceleration relate, how shaft probes measure them, and how monitors trip a machine.
:::

:::{grid-item-card} Conductivity and pH measurement
:link: /guides/process-instrumentation/conductivity-and-ph
:link-type: doc
:img-top: /_static/thumbnails/conductivity-and-ph.svg
:img-alt: A glass pH probe next to a falling line on a chart axis
:class-card: category-card

How conductivity cells and glass pH electrodes turn dissolved ions into a signal, and what the readings need.
:::

::::

```{toctree}
:hidden:

instrumentation-diagrams
pressure-measurement
level-measurement
temperature-measurement
rtd-wiring
cold-junction-compensation
flow-measurement
control-valves
vibration-measurement
conductivity-and-ph
```
