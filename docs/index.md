# Engineering Guides

{.lead}
Learn the fundamentals of test, measurement, control and engineering data analysis. Explore practical tutorials, real-world examples and reproducible Python notebooks.

These guides are for engineers and technicians who build, test and operate hardware, and for the developers who work with their data. Each guide explains one topic from the ground up, with worked examples and cited sources, and many are notebooks you can run. Pick the category closest to your work, or look up a term in the [glossary](reference/glossary.md).

::::::{div} guides-rows

:::::{div} guides-row
::::{div} guides-head
{octicon}`database;1.1em` [Engineering Data Infrastructure](guides/engineering-data-infrastructure/index.md)

[View all →](guides/engineering-data-infrastructure/index.md)
::::

::::{div} guides-desc
Storing, organizing and analyzing engineering data at lab, fleet and manufacturing scale.
::::

::::{div} guides-cards sp-gallery
[![Four files, labeled CSV, TDMS, HDF5 and MCAP](/_static/thumbnails/test-data-file-formats.svg)Test data file formats](guides/test-data-file-formats.md)

[![A dashed legacy lakehouse with one arrow up to a purpose-built lakehouse](/_static/thumbnails/legacy-vs-purpose-built-lakehouse.svg)Legacy or purpose-built lakehouse](guides/legacy-vs-purpose-built-lakehouse.md)

[![A noisy trace with one spike, and the flat line a deadband stores](/_static/thumbnails/replacing-a-historian.svg)Replacing a historian](guides/replacing-a-historian.md)

[![A noisy channel, an arrow through a function, and the smooth channel it makes](/_static/thumbnails/derived-channels.svg)Derived channels](guides/derived-channels.md)

[![A query box above the rows it returns](/_static/thumbnails/self-serve-telemetry-access.svg)Self-serve telemetry access](guides/self-serve-telemetry-access.md)

::::
:::::

:::::{div} guides-row
::::{div} guides-head
{octicon}`graph;1.1em` [Signal Processing & Analysis](guides/signal-processing-and-analysis/index.md)

[View all →](guides/signal-processing-and-analysis/index.md)
::::

::::{div} guides-desc
Analyzing signals in the time and frequency domains, and extracting insight from experimental data.
::::

::::{div} guides-cards sp-gallery
[![A spectrum with one strong peak](/_static/thumbnails/frequency-domain.svg)Introduction to frequency domain](guides/frequency-domain.md)

[![A Smith chart with a curve through its center](/_static/thumbnails/smith-chart.svg)Smith chart](guides/signal-processing-and-analysis/smith-chart.md)

[![An antenna, a receiver chain, and an IQ constellation](/_static/thumbnails/sdr-overview.svg)Software-defined radio](guides/signal-processing-and-analysis/sdr/index.md)

[![Noisy measurements with a smooth Kalman filter estimate and its uncertainty band](/_static/thumbnails/kalman-filter-1d.svg)Kalman filters](guides/signal-processing-and-analysis/kalman/index.md)

[![A waterfall above a spectrum, around a signal](/_static/thumbnails/flight-sdr.svg)Plane with an SDR](guides/signal-processing-and-analysis/flight-sdr.md)

[![A spectrogram with two bright bands](/_static/thumbnails/rf-radio.svg)W-band radios](guides/signal-processing-and-analysis/rf-radio-field-test.md)

[![Streamed I and Q samples above a spectrogram of the signal](/_static/thumbnails/sigmf-stream.svg)SigMF stream](guides/signal-processing-and-analysis/sigmf-stream.md)

::::
:::::

:::::{div} guides-row
::::{div} guides-head
{octicon}`pulse;1.1em` [Test & Measurement](guides/test-and-measurement/index.md)

[View all →](guides/test-and-measurement/index.md)
::::

::::{div} guides-desc
Acquiring, measuring and validating real-world data from physical systems.
::::

::::{div} guides-cards sp-gallery
[![A yellow sine wave on a grid](/_static/thumbnails/introduction-to-measurement.svg)Introduction to measurement](guides/introduction-to-measurement.md)

[![An oscilloscope showing a sine wave, with probe leads](/_static/thumbnails/bench-bringup.png)Bench bring-up](guides/test-and-measurement/bench-bringup.md)

[![Steel piping with a pressure gauge](/_static/thumbnails/leak-check.png)Production leak check](guides/test-and-measurement/leak-test.md)

[![A stack of eight labeled layers, from instrument at the bottom to data platform at the top, with the projects that occupy each layer.](/_static/thumbnails/instrument-control-landscape.svg)Instrument control in Python](guides/test-and-measurement/instrument-control/index.md)

[![SCPI commands sent to an instrument, and its answers](/_static/thumbnails/scpi-cheat-sheet.svg)SCPI cheat sheet](guides/test-and-measurement/scpi-cheat-sheet.md)

[![A chart where a trace follows a dashed setpoint, above two knobs, a display and a lamp](/_static/thumbnails/live-dashboard-dash.svg)Live dashboard with Dash](guides/test-and-measurement/live-dashboard-dash.md)

::::
:::::

:::::{div} guides-row
::::{div} guides-head
{octicon}`beaker;1.1em` [Process Instrumentation](guides/process-instrumentation/index.md)

[View all →](guides/process-instrumentation/index.md)
::::

::::{div} guides-desc
How sensors and valves measure and manipulate pressure, level, temperature, flow and chemistry in a process.
::::

::::{div} guides-cards sp-gallery
[![Two instrument bubbles, LT 204 and LIC 204, joined by a dashed signal line, with a dashed line to a control valve below](/_static/thumbnails/instrumentation-diagrams.svg)Instrumentation diagrams and tags](guides/process-instrumentation/instrumentation-diagrams.md)

[![A round dial gauge with a yellow needle and a short pipe below it](/_static/thumbnails/pressure-measurement.svg)Pressure measurement](guides/process-instrumentation/pressure-measurement.md)

[![A tank with a wavy liquid surface and an upward arrow marking the level span](/_static/thumbnails/level-measurement.svg)Level measurement](guides/process-instrumentation/level-measurement.md)

[![A thermometer beside a rising curve with three marked points](/_static/thumbnails/temperature-measurement.svg)Temperature measurement](guides/process-instrumentation/temperature-measurement.md)

[![Three RTD circuits with two, three and four lead wires, each ending in a resistor](/_static/thumbnails/rtd-wiring.svg)RTD wiring in Python](guides/process-instrumentation/rtd-wiring.md)

[![A thermocouple's two wires from a hot junction to a terminal block, with a small sensor at the block](/_static/thumbnails/cold-junction-compensation.svg)Cold-junction compensation in Python](guides/process-instrumentation/cold-junction-compensation.md)

[![An orifice plate in a pipe, with streamlines narrowing at the plate and taps leading to a transmitter above](/_static/thumbnails/flow-measurement.svg)Flow measurement](guides/process-instrumentation/flow-measurement.md)

[![A valve symbol with a diaphragm actuator on top, a green flow arrow on the pipe and a cyan air-supply arrow](/_static/thumbnails/control-valves.svg)Control valves](guides/process-instrumentation/control-valves.md)

[![A shaft's cross-section with a probe beside it, next to a sine wave around a dashed line](/_static/thumbnails/vibration-measurement.svg)Vibration measurement](guides/process-instrumentation/vibration-measurement.md)

[![A glass pH probe next to a falling line on a chart axis](/_static/thumbnails/conductivity-and-ph.svg)Conductivity and pH measurement](guides/process-instrumentation/conductivity-and-ph.md)

::::
:::::

:::::{div} guides-row
::::{div} guides-head
{octicon}`stack;1.1em` [Communications & Networking](guides/communications-and-networking/index.md)

[View all →](guides/communications-and-networking/index.md)
::::

::::{div} guides-desc
Moving data between instruments, controllers and systems reliably and at scale.
::::

::::{div} guides-cards sp-gallery
[![The Modbus TCP, EtherNet/IP and PROFINET protocols](/_static/thumbnails/communications.svg)Industrial communications](guides/communications.md)

[![A drive, a PLC, an HMI and a SCADA system linked in a chain](/_static/thumbnails/choosing-an-industrial-communication-protocol.svg)Choosing an industrial communication protocol](guides/communications-and-networking/choosing-an-industrial-communication-protocol.md)

[![A green digital square wave on a grid](/_static/thumbnails/can-bus.svg)CAN bus](guides/can-bus.md)

[![A noisy throughput trace](/_static/thumbnails/network-performance.svg)Network performance](guides/network-performance.md)

[![An OPC UA tree of folders and variables](/_static/thumbnails/opc-ua.svg)OPC UA](guides/opc-ua.md)

::::
:::::

:::::{div} guides-row
::::{div} guides-head
{octicon}`workflow;1.1em` [Control & Automation](guides/control-and-automation/index.md)

[View all →](guides/control-and-automation/index.md)
::::

::::{div} guides-desc
Designing, implementing and operating control systems for test and production.
::::

::::{div} guides-cards sp-gallery
[![A trace up to a line marked now, with the part already recorded shaded](/_static/thumbnails/live-monitoring-vs-post-test-review.svg)Live monitoring and post-test review](guides/live-monitoring-vs-post-test-review.md)

[![A feedback loop as a block diagram, with C(s) and G(s)](/_static/thumbnails/introduction-to-control.svg)Feedback control basics](guides/introduction-to-control.md)

[![Step responses for three controllers](/_static/thumbnails/pid-control.svg)PID control](guides/pid-control.md)

[![A step response with its steepest tangent drawn as a dashed line down to the time axis](/_static/thumbnails/pid-tuning.svg)PID tuning in Python](guides/control-and-automation/pid-tuning.md)

[![A laptop connected to three controllers](/_static/thumbnails/distributed-control.svg)Central and distributed control](guides/distributed-control.md)

[![A signal rising past its alarm limit, a steady signal and a digital state, with a warning icon](/_static/thumbnails/alarms.svg)Alarms and safety](guides/alarms.md)

[![A phase portrait of a pendulum: closed cyan orbits around a green origin, between two amber rotation curves above and below.](/_static/thumbnails/state-space-models.svg)State-space control](guides/control-and-automation/state-space/index.md)

::::
:::::

:::::{div} guides-row
::::{div} guides-head
{octicon}`paper-airplane;1.1em` [Flight Test](guides/flight-test/index.md)

[View all →](guides/flight-test/index.md)
::::

::::{div} guides-desc
Reading, decoding and plotting the data that aircraft and drones produce in flight.
::::

::::{div} guides-cards sp-gallery
[![Two families of crossing lines that form a slanted grid, with one point marked on it](/_static/thumbnails/carpet-plot.svg)What is a carpet plot?](guides/flight-test/carpet-plot.md)

[![An airfoil tilted into the air, above a slanted grid of crossing lines with one point marked on it](/_static/thumbnails/airfoil-carpet-plot.svg)A carpet plot for the shape of a wing](guides/flight-test/airfoil-carpet-plot.md)

[![A closed outline with a curved left side and a flat top, crossed by a dashed line, with one point inside](/_static/thumbnails/vn-diagram.svg)What is a V-n diagram?](guides/flight-test/vn-diagram.md)

[![A paper airplane turned about an axis through it, above four boxes labeled w, x, y and z](/_static/thumbnails/quaternions.svg)What is a quaternion?](guides/flight-test/quaternions.md)

[![Four boxes labeled w, x, y and z, an arrow, and a line of Python that reads them with SciPy](/_static/thumbnails/quaternions-python.svg)Quaternions in Python](guides/flight-test/quaternions-python.md)

[![Three nested rings, two of them lying in the same plane, with a line through their shared axis](/_static/thumbnails/gimbal-lock.svg)What is gimbal lock?](guides/flight-test/gimbal-lock.md)

[![A three by three grid of numbers, with an arrow turned to a new direction beside it](/_static/thumbnails/rotation-matrix.svg)What is a rotation matrix?](guides/flight-test/rotation-matrix.md)

[![A drone and a ground station joined by a row of bytes](/_static/thumbnails/mavlink.svg)Introduction to MAVLink for beginners](guides/flight-test/mavlink.md)

[![A file drawn as a row of packets of different sizes, each starting with a header](/_static/thumbnails/chapter-10.svg)What is IRIG 106 Chapter 10?](guides/flight-test/chapter-10.md)

::::
:::::

:::::{div} guides-row
::::{div} guides-head
{octicon}`zap;1.1em` [Electronics Fundamentals](guides/electronics-fundamentals/index.md)

[View all →](guides/electronics-fundamentals/index.md)
::::

::::{div} guides-desc
Voltage, current and resistance, and the circuits, transistors, amplifiers and logic built from them.
::::

::::{div} guides-cards sp-gallery
[![A battery and a resistor joined in a loop, with an arrow showing current along the top wire](/_static/thumbnails/voltage-current-resistance.svg)Voltage, current and resistance](guides/electronics-fundamentals/voltage-current-resistance.md)

[![A battery drives two resistors in series, with a tap between them leading to an output terminal](/_static/thumbnails/series-and-parallel-circuits.svg)Series and parallel circuits](guides/electronics-fundamentals/series-and-parallel-circuits.md)

[![Two batteries and a resistor on a shared circuit, with arrows showing current flowing in each branch](/_static/thumbnails/circuit-analysis.svg)Kirchhoff's laws and circuit analysis](guides/electronics-fundamentals/circuit-analysis.md)

[![A rising capacitor-voltage curve and a falling current curve crossing at a marked point](/_static/thumbnails/capacitors-and-inductors.svg)Capacitors and inductors](guides/electronics-fundamentals/capacitors-and-inductors.md)

[![Two sine waves, one shifted a quarter cycle behind the other](/_static/thumbnails/ac-circuits-and-phasors.svg)AC circuits and phasors](guides/electronics-fundamentals/ac-circuits-and-phasors.md)

[![A yellow low-pass roll-off curve crossing a green band-pass peak on one frequency axis](/_static/thumbnails/impedance-and-resonance.svg)Impedance, resonance and filters](guides/electronics-fundamentals/impedance-and-resonance.md)

[![A sine wave entering a diode, and the pulses of rectified current coming out](/_static/thumbnails/diodes-and-rectifiers.svg)Diodes and rectifiers](guides/electronics-fundamentals/diodes-and-rectifiers.md)

[![An NPN transistor symbol with a lamp on its collector](/_static/thumbnails/transistors.svg)Transistors](guides/electronics-fundamentals/transistors.md)

[![An op-amp triangle with a feedback wire from its output back to the inverting input](/_static/thumbnails/operational-amplifiers.svg)Operational amplifiers](guides/electronics-fundamentals/operational-amplifiers.md)

[![An AND gate with two inputs on the left and one output on the right](/_static/thumbnails/logic-gates.svg)Logic gates and Boolean algebra](guides/electronics-fundamentals/logic-gates.md)

[![A grid of small squares joined by lines, with a few squares lit](/_static/thumbnails/fpga-explained.svg)FPGAs, explained like we're all five](guides/electronics-fundamentals/fpga-explained.md)

[![A chip with a row of eight LEDs, some lit, and a serial waveform leaving it](/_static/thumbnails/fpga-hello-world.svg)"Hello, world" on an FPGA](guides/electronics-fundamentals/fpga-hello-world.md)

[![Eight LEDs in a row showing a binary number, with the count rising below them](/_static/thumbnails/fpga-counting-leds.svg)Counting on LEDs: three lines of Verilog](guides/electronics-fundamentals/fpga-counting-leds.md)

[![A file passing through three tool stages into a grid of logic cells, a few of them lit](/_static/thumbnails/fpga-open-source-stack.svg)The open-source FPGA stack](guides/electronics-fundamentals/fpga-open-source-stack.md)

[![An analog curve entering a chip, and a row of sampled points leaving it](/_static/thumbnails/fpga-adc-to-nominal.svg)FPGA ADC readings in Nominal](guides/electronics-fundamentals/fpga-adc-to-nominal.md)
::::
:::::

::::::

```{toctree}
:hidden:
:caption: Notebooks

guides/notebooks/running
guides/notebooks/notebook-display
```

```{toctree}
:hidden:
:caption: Engineering Data Infrastructure

Overview <guides/engineering-data-infrastructure/index>
guides/engineering-data
guides/test-data-file-formats
guides/legacy-vs-purpose-built-lakehouse
guides/replacing-a-historian
guides/telemetry-ingestion
guides/time-series-data
guides/data-provenance
guides/derived-channels
guides/self-serve-telemetry-access
guides/matlab-lakehouse
guides/labview-lakehouse
guides/mcap-video-lakehouse
```

```{toctree}
:hidden:
:caption: Signal Processing & Analysis

Overview <guides/signal-processing-and-analysis/index>
guides/frequency-domain
Smith chart <guides/signal-processing-and-analysis/smith-chart>
guides/signal-processing-and-analysis/flight-sdr
guides/signal-processing-and-analysis/rf-radio-field-test
guides/signal-processing-and-analysis/sigmf-stream
Software-defined radio <guides/signal-processing-and-analysis/sdr/index>
Kalman filters <guides/signal-processing-and-analysis/kalman/index>
guides/statistical-analysis
```

```{toctree}
:hidden:
:caption: Test & Measurement

Overview <guides/test-and-measurement/index>
guides/introduction-to-measurement
guides/test-and-measurement/bench-bringup
guides/test-and-measurement/leak-test
guides/test-and-measurement/scpi-cheat-sheet
Instrument control in Python <guides/test-and-measurement/instrument-control/index>
guides/test-and-measurement/live-dashboard-dash
guides/measurement-quality
guides/sensors-and-instrumentation
guides/test-design
guides/systems-engineering
```

```{toctree}
:hidden:
:caption: Communications & Networking

Overview <guides/communications-and-networking/index>
guides/communications
guides/communications-and-networking/choosing-an-industrial-communication-protocol
guides/can-bus
guides/communications-and-networking/bus-protocols
guides/network-performance
guides/opc-ua
```

```{toctree}
:hidden:
:caption: Control & Automation

Overview <guides/control-and-automation/index>
guides/live-monitoring-vs-post-test-review
guides/introduction-to-control
guides/pid-control
guides/control-and-automation/pid-tuning
guides/control
guides/distributed-control
guides/control-and-automation/what-is-a-plc
State-space control <guides/control-and-automation/state-space/index>
guides/alarms
guides/safety
```

```{toctree}
:hidden:
:caption: Flight Test

Overview <guides/flight-test/index>
Carpet plot <guides/flight-test/carpet-plot>
Airfoil carpet plot <guides/flight-test/airfoil-carpet-plot>
V-n diagram <guides/flight-test/vn-diagram>
Quaternions <guides/flight-test/quaternions>
Quaternions in Python <guides/flight-test/quaternions-python>
Gimbal lock <guides/flight-test/gimbal-lock>
Rotation matrix <guides/flight-test/rotation-matrix>
MAVLink <guides/flight-test/mavlink>
IRIG 106 Chapter 10 <guides/flight-test/chapter-10>
```

```{toctree}
:hidden:
:caption: Electronics Fundamentals

Overview <guides/electronics-fundamentals/index>
Voltage, current and resistance <guides/electronics-fundamentals/voltage-current-resistance>
Series and parallel circuits <guides/electronics-fundamentals/series-and-parallel-circuits>
Kirchhoff's laws and circuit analysis <guides/electronics-fundamentals/circuit-analysis>
Capacitors and inductors <guides/electronics-fundamentals/capacitors-and-inductors>
AC circuits and phasors <guides/electronics-fundamentals/ac-circuits-and-phasors>
Impedance, resonance and filters <guides/electronics-fundamentals/impedance-and-resonance>
Diodes and rectifiers <guides/electronics-fundamentals/diodes-and-rectifiers>
Transistors <guides/electronics-fundamentals/transistors>
Operational amplifiers <guides/electronics-fundamentals/operational-amplifiers>
Logic gates and Boolean algebra <guides/electronics-fundamentals/logic-gates>
FPGAs, explained like we're all five <guides/electronics-fundamentals/fpga-explained>
"Hello, world" on an FPGA <guides/electronics-fundamentals/fpga-hello-world>
Counting on LEDs <guides/electronics-fundamentals/fpga-counting-leds>
The open-source FPGA stack <guides/electronics-fundamentals/fpga-open-source-stack>
FPGA ADC readings in Nominal <guides/electronics-fundamentals/fpga-adc-to-nominal>
```

```{toctree}
:hidden:
:caption: Process Instrumentation

Overview <guides/process-instrumentation/index>
guides/process-instrumentation/instrumentation-diagrams
guides/process-instrumentation/pressure-measurement
guides/process-instrumentation/level-measurement
guides/process-instrumentation/temperature-measurement
guides/process-instrumentation/rtd-wiring
guides/process-instrumentation/cold-junction-compensation
guides/process-instrumentation/flow-measurement
guides/process-instrumentation/control-valves
guides/process-instrumentation/vibration-measurement
guides/process-instrumentation/conductivity-and-ph
```

```{toctree}
:hidden:
:caption: Reference

reference/glossary
```

```{toctree}
:hidden:
:caption: Sample data

Overview <reference/sample-data/index>
Install <reference/sample-data/install>
Using the paths <reference/sample-data/paths>
Using the loaded data <reference/sample-data/loaded>
Catalog <reference/sample-data/catalog>
Adding a dataset <reference/sample-data/adding>
learning.data API <reference/sample-data/api>
```
