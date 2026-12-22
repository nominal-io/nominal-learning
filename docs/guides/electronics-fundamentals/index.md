{.category-title .category-stack}
# Electronics Fundamentals

{.lead}
Voltage, current, resistance, and the circuits built from them, from a single resistor to logic gates.

This section is for engineers and technicians who work with hardware but didn't start in electronics. Ten short guides condense the open textbook [Lessons In Electric Circuits](https://ibiblio.org/kuphaldt/electricCircuits/index.htm) by Tony R. Kuphaldt, which is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Each guide links to the chapters it summarizes. Two hands-on guides then build logic on an FPGA board.

::::{grid} 1 2 4 4
:gutter: 4
:margin: 4 0 0 0

:::{grid-item-card} Voltage, current and resistance
:link: /guides/electronics-fundamentals/voltage-current-resistance
:link-type: doc
:img-top: /_static/thumbnails/voltage-current-resistance.svg
:img-alt: A battery and a resistor joined in a loop, with an arrow showing current along the top wire
:class-card: category-card

Voltage pushes current, resistance limits it, and Ohm's law and power link them, worked through one 24 V example.
:::

:::{grid-item-card} Series and parallel circuits
:link: /guides/electronics-fundamentals/series-and-parallel-circuits
:link-type: doc
:img-top: /_static/thumbnails/series-and-parallel-circuits.svg
:img-alt: A battery drives two resistors in series, with a tap between them leading to an output terminal
:class-card: category-card

Current, voltage and resistance rules for series and parallel resistors, with voltage and current dividers.
:::

:::{grid-item-card} Kirchhoff's laws and circuit analysis
:link: /guides/electronics-fundamentals/circuit-analysis
:link-type: doc
:img-top: /_static/thumbnails/circuit-analysis.svg
:img-alt: Two batteries and a resistor on a shared circuit, with arrows showing current flowing in each branch
:class-card: category-card

Solve circuits with more than one source using Kirchhoff's laws, superposition and Thevenin equivalents.
:::

:::{grid-item-card} Capacitors and inductors
:link: /guides/electronics-fundamentals/capacitors-and-inductors
:link-type: doc
:img-top: /_static/thumbnails/capacitors-and-inductors.svg
:img-alt: A rising capacitor-voltage curve and a falling current curve crossing at a marked point
:class-card: category-card

How capacitors and inductors store energy, combine, and charge through a resistor with time constant τ.
:::

:::{grid-item-card} AC circuits and phasors
:link: /guides/electronics-fundamentals/ac-circuits-and-phasors
:link-type: doc
:img-top: /_static/thumbnails/ac-circuits-and-phasors.svg
:img-alt: Two sine waves, one shifted a quarter cycle behind the other
:class-card: category-card

Frequency, RMS, phase and reactance, and how complex numbers combine resistance and reactance into impedance.
:::

:::{grid-item-card} Impedance, resonance and filters
:link: /guides/electronics-fundamentals/impedance-and-resonance
:link-type: doc
:img-top: /_static/thumbnails/impedance-and-resonance.svg
:img-alt: A yellow low-pass roll-off curve crossing a green band-pass peak on one frequency axis
:class-card: category-card

Impedance, resonance and Q, and how an RC filter passes low frequencies and blocks high ones.
:::

:::{grid-item-card} Diodes and rectifiers
:link: /guides/electronics-fundamentals/diodes-and-rectifiers
:link-type: doc
:img-top: /_static/thumbnails/diodes-and-rectifiers.svg
:img-alt: A sine wave entering a diode, and the pulses of rectified current coming out
:class-card: category-card

How diodes pass current one way, and how rectifiers, zener regulators and kickback diodes use that.
:::

:::{grid-item-card} Transistors
:link: /guides/electronics-fundamentals/transistors
:link-type: doc
:img-top: /_static/thumbnails/transistors.svg
:img-alt: An NPN transistor symbol with a lamp on its collector
:class-card: category-card

How a small current or voltage switches or amplifies a larger one: BJTs, JFETs, MOSFETs and a worked switch.
:::

:::{grid-item-card} Operational amplifiers
:link: /guides/electronics-fundamentals/operational-amplifiers
:link-type: doc
:img-top: /_static/thumbnails/operational-amplifiers.svg
:img-alt: An op-amp triangle with a feedback wire from its output back to the inverting input
:class-card: category-card

How op-amps set gain with two resistors, from voltage followers to sensor signal conditioning.
:::

:::{grid-item-card} Logic gates and Boolean algebra
:link: /guides/electronics-fundamentals/logic-gates
:link-type: doc
:img-top: /_static/thumbnails/logic-gates.svg
:img-alt: An AND gate with two inputs on the left and one output on the right
:class-card: category-card

How NOT, AND, OR, NAND, NOR and XOR gates work, how Boolean algebra simplifies them, and how a latch stores a bit.
:::

:::{grid-item-card} FPGAs, explained like we're all five
:link: /guides/electronics-fundamentals/fpga-explained
:link-type: doc
:img-top: /_static/thumbnails/fpga-explained.svg
:img-alt: A grid of small squares joined by lines, with a few squares lit
:class-card: category-card

What an FPGA is, what its logic cells and bitstream do, and how it differs from a CPU and a custom chip, with no hardware background needed.
:::

:::{grid-item-card} "Hello, world" on an FPGA
:link: /guides/electronics-fundamentals/fpga-hello-world
:link-type: doc
:img-top: /_static/thumbnails/fpga-hello-world.svg
:img-alt: A chip with a row of eight LEDs, some lit, and a serial waveform leaving it
:class-card: category-card

Prompt an AI coding agent to write, simulate and build a first FPGA design with open source tools, and load it onto a ULX3S board.
:::

:::{grid-item-card} Counting on LEDs
:link: /guides/electronics-fundamentals/fpga-counting-leds
:link-type: doc
:img-top: /_static/thumbnails/fpga-counting-leds.svg
:img-alt: Eight LEDs in a row showing a binary number, with the count rising below them
:class-card: category-card

Three lines of Verilog that count in binary on a board's eight LEDs, explained one line at a time, then tested and built.
:::

:::{grid-item-card} The open-source FPGA stack
:link: /guides/electronics-fundamentals/fpga-open-source-stack
:link-type: doc
:img-top: /_static/thumbnails/fpga-open-source-stack.svg
:img-alt: A file passing through three tool stages into a grid of logic cells, a few of them lit
:class-card: category-card

What Yosys, nextpnr, Project Trellis and openFPGALoader each do to a Verilog file, and how to read the reports they print.
:::

:::{grid-item-card} FPGA ADC readings in Nominal
:link: /guides/electronics-fundamentals/fpga-adc-to-nominal
:link-type: doc
:img-top: /_static/thumbnails/fpga-adc-to-nominal.svg
:img-alt: An analog curve entering a chip, and a row of sampled points leaving it
:class-card: category-card

Read the ULX3S board's ADC from Verilog, send each reading over USB, and stream the readings to a Nominal dataset from Python.
:::

::::
