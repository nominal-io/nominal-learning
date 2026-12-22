{.category-title .category-pulse}
# Test & Measurement

{.lead}
Acquiring, measuring and validating real-world data from physical systems.

This section is for test engineers and technicians, and for anyone who needs a number they can trust from a physical system. The guides cover how a measurement gets from a sensor to stored data, how to judge its accuracy, how to design a test, how to command instruments with SCPI, and how to build a live front panel for them. The bench bring-up, leak check, SCPI and live dashboard guides use simulated instruments, so you can follow them without hardware.

::::{grid} 1 2 4 4
:gutter: 4
:margin: 4 0 0 0

:::{grid-item-card} Introduction to measurement
:link: /guides/introduction-to-measurement
:link-type: doc
:img-top: /_static/thumbnails/introduction-to-measurement.svg
:img-alt: A yellow sine wave on a grid
:class-card: category-card

From a physical quantity to stored data, and what the sampling rate and resolution limit.
:::

:::{grid-item-card} Bench bring-up with instro
:link: bench-bringup
:link-type: doc
:img-top: /_static/thumbnails/bench-bringup.png
:img-alt: An oscilloscope showing a sine wave, with probe leads
:class-card: category-card

Connect three simulated instruments to Nominal through instro, and use their live data to find a wiring mistake.
:::

:::{grid-item-card} Instrument control in Python
:link: instrument-control/index
:link-type: doc
:img-top: /_static/thumbnails/instrument-control-landscape.svg
:img-alt: A stack of eight labeled layers, from instrument at the bottom to data platform at the top, with the projects that occupy each layer.
:class-card: category-card

The Python libraries for talking to instruments, from serial ports and VISA to drivers, experiments, test sequencing and instro, in short notebooks that run on simulated instruments.
:::

:::{grid-item-card} Production leak check
:link: leak-test
:link-type: doc
:img-top: /_static/thumbnails/leak-check.png
:img-alt: Steel piping with a pressure gauge
:class-card: category-card

Simulate leak checks on a batch of vessels, pass or fail each one, and catch a slow rise in pressure drop before vessels start to fail.
:::

:::{grid-item-card} SCPI cheat sheet
:link: scpi-cheat-sheet
:link-type: doc
:img-top: /_static/thumbnails/scpi-cheat-sheet.svg
:img-alt: SCPI commands sent to an instrument, and its answers
:class-card: category-card

Search SCPI commands by instrument, each with its Python line, and try them on a simulated power supply.
:::

:::{grid-item-card} Live dashboard with Dash
:link: live-dashboard-dash
:link-type: doc
:img-top: /_static/thumbnails/live-dashboard-dash.svg
:img-alt: A chart where a trace follows a dashed setpoint, above two knobs, a display and a lamp
:class-card: category-card

Build a front panel for a simulated power supply and DMM in a browser, and watch the supply change between constant voltage and constant current.
:::

:::{grid-item-card} Measurement quality
:link: /guides/measurement-quality
:link-type: doc
:img-top: /_static/thumbnails/measurement-quality.svg
:img-alt: Readings along a straight line
:class-card: category-card

Accuracy, resolution, noise and sampling, with an error budget for a pressure reading.
:::

:::{grid-item-card} Sensors and instrumentation
:link: /guides/sensors-and-instrumentation
:link-type: doc
:img-top: /_static/thumbnails/sensors-and-instrumentation.svg
:img-alt: A 4–20 mA transmitter's output current rising with pressure
:class-card: category-card

Transducers, instruments, DAQ inputs and outputs, and sensors for pressure, temperature, force and flow.
:::

:::{grid-item-card} Test design
:link: /guides/test-design
:link-type: doc
:img-top: /_static/thumbnails/test-design.svg
:img-alt: The V-model, with design levels down the left and test levels up the right
:class-card: category-card

Design testing versus production testing, the V-model, HiL and SiL, and where tests come from.
:::
:::{grid-item-card} Systems engineering
:link: /guides/systems-engineering
:link-type: doc
:img-top: /_static/thumbnails/systems-engineering.svg
:img-alt: Two blocks meeting at an interface control document
:class-card: category-card

Requirements, interface control documents, and failure mode and effects analysis, for parts that have to work together.
:::
::::
