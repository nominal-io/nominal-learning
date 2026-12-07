{.category-title .category-pulse}
# Instrument control in Python

{.lead}
What exists for controlling instruments from Python, how the libraries fit together, and how instro combines them. Read in order; each page takes about ten minutes and runs on simulated instruments. Condensed from the documentation of pySerial, PyVISA, PyMeasure, QCoDeS, OpenHTF and instro.

::::{grid} 1 2 4 4
:gutter: 4
:margin: 4 0 0 0

:::{grid-item-card} 1. The Python instrument control ecosystem
:link: instrument-control-landscape
:link-type: doc
:img-top: /_static/thumbnails/instrument-control-landscape.svg
:img-alt: A stack of eight labeled layers, from instrument at the bottom to data platform at the top, with the projects that occupy each layer.
:class-card: category-card series-card
:::

:::{grid-item-card} 2. Serial ports and pySerial
:link: serial-ports-pyserial
:link-type: doc
:img-top: /_static/thumbnails/serial-ports-pyserial.svg
:img-alt: A UART frame drawn as a green digital waveform with a start bit, eight data bits and a stop bit
:class-card: category-card series-card
:::

:::{grid-item-card} 3. VISA, SCPI and PyVISA
:link: visa-and-pyvisa
:link-type: doc
:img-top: /_static/thumbnails/visa-and-pyvisa.svg
:img-alt: A resource name, GPIB0::12::INSTR, in the center, with a Python box on the left and an instrument on the right, and GPIB, serial, USB and Ethernet buses below.
:class-card: category-card series-card
:::

:::{grid-item-card} 4. Instrument drivers: PyMeasure and QCoDeS
:link: instrument-drivers
:link-type: doc
:img-top: /_static/thumbnails/instrument-drivers.svg
:img-alt: Two driver boxes, one for PyMeasure and one for QCoDeS, each sending the same command string VOLT:RANG 10 down to an instrument box.
:class-card: category-card series-card
:::

:::{grid-item-card} 5. Procedures, sweeps and datasets
:link: experiments-and-datasets
:link-type: doc
:img-top: /_static/thumbnails/experiments-and-datasets.svg
:img-alt: A swept current-voltage curve in the middle with arrows to a file with header and data lines on the left and to a database cylinder with stacked runs on the right.
:class-card: category-card series-card
:::

:::{grid-item-card} 6. Test sequencing with OpenHTF
:link: test-sequencing-openhtf
:link-type: doc
:img-top: /_static/thumbnails/test-sequencing-openhtf.svg
:img-alt: A checklist of four test steps; three show a bar with a measured value inside its limits, and one has a red cross where the value reaches the limit, while the others have green checks.
:class-card: category-card series-card
:::

:::{grid-item-card} 7. instro: one maintained library for instruments
:link: instro-overview
:link-type: doc
:img-top: /_static/thumbnails/instro-overview.svg
:img-alt: Two stacks of three boxes: dim boxes for separate projects on the left, bright boxes for instro on the right, joined by a dashed arrow, with an arrow from the instro stack to a publishers box.
:class-card: category-card series-card
:::
::::

```{toctree}
:hidden:

instrument-control-landscape
serial-ports-pyserial
visa-and-pyvisa
instrument-drivers
experiments-and-datasets
test-sequencing-openhtf
instro-overview
```
