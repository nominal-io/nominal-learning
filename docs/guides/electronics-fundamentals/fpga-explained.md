# FPGAs, explained like we're all five

{.lead}
A field-programmable gate array (FPGA) is a chip whose circuit you choose after the chip is made. You load a file into it, and its parts connect into the circuit that the file describes.

This guide needs no hardware background. It uses one picture throughout, a hall full of desks, and its numbers come from one chip: the Lattice ECP5-85F on the ULX3S board that [the hands-on guide](fpga-hello-world.md) uses.

```{youtube-short} 9wT_5MEK8IA
:title: FPGAs, explained
:length: 0:43
:uploaded: 2026-12-21T13:05:10-08:00
:description: What an FPGA is: a chip of small logic cells, and a bitstream file that sets what each cell does and how the cells connect.
```

% PHOTO: close-up of the ECP5 chip on the ULX3S board, with a fingertip or a coin at the edge of the frame for scale. The chip's printed part number is readable.

## A hall of desks

Picture a hall with 83,640 desks.[^hello] At each desk sits a clerk who does one small job. The clerk has two things:

- **A card with 16 answers.** Four wires arrive at the desk, and each carries a yes or a no. The card lists every combination of four yeses and noes, and gives the answer for each. The clerk reads the wires, finds the row, and sends that answer out.
- **A notepad that holds one answer.** When a bell rings, the clerk copies the current answer onto the notepad. The notepad keeps showing that answer until the bell rings again.

Strings run between the desks, so one desk's answer becomes another desk's input. Some strings reach the doors of the hall, where they meet the outside world.

An empty hall does nothing. Someone has to hand out the cards and tie the strings. That plan, which card goes on which desk and which string connects where, is what you load into an FPGA.

Each part of the picture has a name on the real chip:

| In the hall | On the chip |
|---|---|
| A yes or a no | A *bit*: a voltage that stands for 1 or 0[^levels] |
| The card | A *lookup table* |
| The notepad | A *flip-flop* |
| A desk | A *logic cell*: one lookup table and one flip-flop |
| The bell | The *clock* |
| The strings | *Routing* |
| The doors | *Pins* |
| The plan | A *bitstream* |

The picture is wrong in places. [Where the picture breaks](#where-the-picture-breaks) lists them.

## The logic cell

The ECP5's logic cells come in pairs called slices. Each slice holds two lookup tables that feed two flip-flops.[^datasheet-slice]

```{figure} figures/fpga-explained-logic-cell.svg
:figclass: fig-dark
:alt: Four inputs, A to D, enter a lookup table that stores 16 answers. Its answer goes to a flip-flop, which stores one bit and updates on each tick of the clock.
:width: 90%

A logic cell. The lookup table works out an answer, and the flip-flop remembers it.
```

```{figure} figures/fpga-explained-logic-cell-light.svg
:figclass: fig-light
:alt: Four inputs, A to D, enter a lookup table that stores 16 answers. Its answer goes to a flip-flop, which stores one bit and updates on each tick of the clock.
:width: 90%

A logic cell. The lookup table works out an answer, and the flip-flop remembers it.
```

### The lookup table

A lookup table is a small memory. Its inputs select one stored bit, and that bit is the output.[^lut] The table computes nothing. It looks the answer up.

The stored bits decide what the table does. Here are two tables with two inputs each, so four rows:

| A | B | Card 1 | Card 2 |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 1 | 0 | 1 |
| 1 | 0 | 0 | 1 |
| 1 | 1 | 1 | 0 |

Card 1 outputs 1 only when both inputs are 1. Card 2 outputs 1 when the inputs differ. Engineers call these an AND gate and an XOR gate, and [Logic gates and Boolean algebra](logic-gates.md) covers them. The hardware is the same in both columns. Only the four stored bits differ.

An ECP5 lookup table has four inputs, so it has 16 rows, and it can produce any function of four inputs.[^datasheet-lut] With 16 stored bits there are $2^{16}$ = 65,536 different cards.

### The flip-flop

A lookup table forgets. Its output follows its inputs, and when they change, the old answer is gone. A circuit that counts, or waits, or sends one letter after another has to remember where it is.

A flip-flop stores one bit. It looks at its input only at the moment the clock ticks, and holds that value until the next tick.[^flipflop]

The clock is a signal that switches between 0 and 1 at a steady rate. One switch from 0 to 1 is a tick. On the ULX3S, the clock ticks 25 million times a second, written 25 MHz.[^hello] Every flip-flop that shares a clock updates on the same tick.

## Routing and pins

Between the logic cells run metal wires, joined by switches. Each switch is set to connect or not, and a signal's path from one cell to another is a chain of wires and closed switches.[^datasheet-routing] The switches are what the strings stand for.

Around the logic cells sit the input and output cells, which connect signals to the chip's pins.[^datasheet-overview] The pins are the metal contacts that join the chip to the board. On the ULX3S, pins lead to the LEDs, the buttons and the USB port.

## The bitstream

A bitstream is the file that sets every lookup table's stored bits and every routing switch.[^trellis-tiles] Loading it turns the blank chip into your circuit.

For the ECP5-85F, the settings come to about 15.1 million bits: 13,294 groups of 1,136 bits each.[^trellis-bits]

The ECP5 keeps its settings in memory that needs power.[^datasheet-sram] Turn the board off, and the chip is blank again. To keep a design, the ULX3S stores a copy of the bitstream in flash memory, a second chip that holds its contents without power. The FPGA loads the copy when the power comes back.[^hello][^datasheet-config]

You can load a different bitstream as often as you like. This is the "field-programmable" in the name: the chip can change after it leaves the factory, even once it is built into a product.[^lattice-fpga]

## An FPGA is not a CPU

A CPU is the chip that runs programs in a laptop or a phone. It works through a list of instructions. It fetches one instruction from memory, carries it out, and fetches the next.[^cpu]

In the hall picture, a CPU is one fast clerk with a long to-do list. The clerk does one thing at a time. To do two jobs, the clerk switches between them.

An FPGA has no list and no single clerk. Every logic cell works all the time, and every flip-flop updates on the same clock tick. Two jobs are two circuits, side by side, and neither waits for the other.

The design in the hands-on guide shows this. One circuit counts on the LEDs. Another sends `Hello, world!` to a computer, one bit every 217 clock ticks.[^hello] Both run on every tick, and nothing in the design switches between them.

## An FPGA is not a custom chip

A custom chip, called an application-specific integrated circuit (ASIC), has its circuit fixed when it is made.[^lattice-fpga] In the hall picture, an ASIC is a hall where the cards are printed onto the desks and the strings are glued down. It does one job for the rest of its life.

The FPGA's cards and switches take room, and a signal has to pass through them. One study built the same circuits both ways, with chips of the same generation. For circuits made only of lookup tables and flip-flops, the FPGA version needed about 35 times the silicon area, ran three to four times slower, and used about 14 times the power while switching.[^gap]

## Why people use FPGAs

The numbers above make an FPGA sound like the worse choice. Two properties are what it offers in return.

**The circuit can change.** A mistake in an ASIC is in the silicon. A mistake in an FPGA design is in a file, and you load a corrected one.[^lattice-fpga]

**Timing comes from the clock, not from a to-do list.** The hands-on design sends each bit of its message exactly 217 ticks after the one before.[^hello] No other job in the design can delay it, because no job waits for another.

There is a limit. A signal takes time to cross lookup tables and wires, so a design has a fastest clock it can keep up with. For the hands-on design, the tools report that limit as 180.70 MHz, about seven times the board's 25 MHz clock.[^hello]

## What "writing code" for an FPGA means

Code for an FPGA is written in a hardware description language (HDL). Verilog is one. HDL code looks like a program, but it is a description of a circuit.[^yosys]

This line is from the hands-on design:[^hello]

```verilog
always @(posedge clk_25mhz) counter <= counter + 1;
```

A programmer might read it as a loop that runs again and again. It says something else: "there is a set of flip-flops called `counter`, and on every clock tick they take the value `counter + 1`." Nothing runs it. It describes wiring that stays in place: lookup tables that add 1, and flip-flops that hold the result.

Three tools turn the description into a bitstream:

```{figure} figures/fpga-explained-build-flow.svg
:figclass: fig-dark
:alt: Yosys turns Verilog into a netlist of lookup tables, flip-flops and connections. nextpnr chooses the cells and wires. ecppack writes the bitstream.
:width: 100%

From Verilog to a bitstream, with the open source tools that the hands-on guide uses.
```

```{figure} figures/fpga-explained-build-flow-light.svg
:figclass: fig-light
:alt: Yosys turns Verilog into a netlist of lookup tables, flip-flops and connections. nextpnr chooses the cells and wires. ecppack writes the bitstream.
:width: 100%

From Verilog to a bitstream, with the open source tools that the hands-on guide uses.
```

1. **Synthesis.** Yosys reads the Verilog and writes a *netlist*: a list of the lookup tables and flip-flops the circuit needs, and what connects to what.[^yosys]
2. **Place and route.** nextpnr decides which of the chip's logic cells each item in the netlist uses, and which wires and switches join them.[^nextpnr]
3. **Packing.** `ecppack`, from Project Trellis, writes those choices as a bitstream.[^trellis-readme]

The hands-on design, the LED counter and the serial message together, came out as 133 lookup tables and 69 flip-flops. The chip has 83,640 of each. That is 0.16% of its lookup tables and 0.08% of its flip-flops.[^hello]

## Where the picture breaks

- **Nobody is reading anything.** A lookup table is a few bits of memory and a selector. The answer appears at its output as a voltage, a short time after the inputs change.
- **The strings can't go anywhere you like.** The wires are fixed in the chip, and only the switches change.[^datasheet-routing] nextpnr has to find a path through them for every connection.
- **The plan is forgotten.** Cards on desks would stay put overnight. The ECP5's settings are gone when the power is.[^datasheet-sram]
- **The hall has other rooms.** Between its rows of logic cells, the ECP5 also has blocks of memory and blocks that multiply numbers.[^datasheet-overview]

## Next: build one

[Vibe a "Hello, world" FPGA app](fpga-hello-world.md) builds the design this guide quotes. An AI coding agent writes the Verilog, a simulator checks it, and the three tools above turn it into a bitstream for the ULX3S.

## Further reading

- [Logic gates and Boolean algebra](logic-gates.md): the gates that lookup tables stand in for, and how a latch stores a bit.
- Kuphaldt, [Principles of digital computing](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_16.html), *Lessons In Electric Circuits*, Volume IV: lookup tables, state machines and microprocessors.
- [Project Trellis documentation](https://prjtrellis.readthedocs.io/en/latest/): how the ECP5 is laid out inside, and what each bit of its bitstream does.

## References

[^hello]: [Vibe a "Hello, world" FPGA app](fpga-hello-world.md): the 25 MHz clock, the design's Verilog, writing the bitstream to flash, and the report from nextpnr with the cell counts and the maximum clock frequency.

[^levels]: Kuphaldt, *Lessons In Electric Circuits*, Vol. IV, ["Logic gates"](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_3.html), the inverter and truth table discussion. Retrieved 2026-12-19.

[^lut]: Kuphaldt, *Lessons In Electric Circuits*, Vol. IV, ["Principles of digital computing"](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_16.html), "Look-up tables". Retrieved 2026-12-19.

[^flipflop]: Kuphaldt, *Lessons In Electric Circuits*, Vol. IV, ["Multivibrators"](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_10.html), "Edge-triggered latches: Flip-Flops". Retrieved 2026-12-19.

[^cpu]: Kuphaldt, *Lessons In Electric Circuits*, Vol. IV, ["Principles of digital computing"](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_16.html), "Microprocessors". Retrieved 2026-12-19.

[^datasheet-overview]: Lattice Semiconductor, [ECP5 and ECP5-5G Family Data Sheet](https://www.latticesemi.com/view_document?document_id=50461), FPGA-DS-02012-3.4, September 2025, section 2.1, "Overview".

[^datasheet-slice]: Lattice Semiconductor, [ECP5 and ECP5-5G Family Data Sheet](https://www.latticesemi.com/view_document?document_id=50461), FPGA-DS-02012-3.4, September 2025, section 2.2.1, "Slice".

[^datasheet-lut]: Lattice Semiconductor, [ECP5 and ECP5-5G Family Data Sheet](https://www.latticesemi.com/view_document?document_id=50461), FPGA-DS-02012-3.4, September 2025, section 2.2.2, "Modes of Operation", "Logic Mode".

[^datasheet-routing]: Lattice Semiconductor, [ECP5 and ECP5-5G Family Data Sheet](https://www.latticesemi.com/view_document?document_id=50461), FPGA-DS-02012-3.4, September 2025, section 2.3, "Routing".

[^datasheet-sram]: Lattice Semiconductor, [ECP5 and ECP5-5G Family Data Sheet](https://www.latticesemi.com/view_document?document_id=50461), FPGA-DS-02012-3.4, September 2025, section 1, "General Description": the devices use reconfigurable SRAM logic technology.

[^datasheet-config]: Lattice Semiconductor, [ECP5 and ECP5-5G Family Data Sheet](https://www.latticesemi.com/view_document?document_id=50461), FPGA-DS-02012-3.4, September 2025, section 2.18, "Device Configuration".

[^trellis-tiles]: Project Trellis, [Overview](https://prjtrellis.readthedocs.io/en/latest/architecture/overview.html) and [Tiles](https://prjtrellis.readthedocs.io/en/latest/architecture/tiles.html): the configuration bits in each tile, and each tile's place in the bitstream.

[^trellis-bits]: Project Trellis, [Bitstream format](https://prjtrellis.readthedocs.io/en/latest/architecture/bitstream_format.html), "Device-Specific Information": the LFE5U-85 has 13,294 frames of 1,136 configuration bits.

[^trellis-readme]: YosysHQ, [Project Trellis README](https://github.com/YosysHQ/prjtrellis): the device database and tools for bitstream creation.

[^lattice-fpga]: Lattice Semiconductor, [What is an FPGA?](https://www.latticesemi.com/en/What-is-an-FPGA), "Why use an FPGA instead of other types of ICs?".

[^gap]: I. Kuon and J. Rose, ["Measuring the Gap Between FPGAs and ASICs"](https://doi.org/10.1109/TCAD.2006.884574), *IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems*, vol. 26, no. 2, pp. 203–215, February 2007. The chips compared were made on 90 nm processes.

[^yosys]: Yosys, [What is Yosys](https://yosyshq.readthedocs.io/projects/yosys/en/latest/introduction.html): an HDL synthesis tool takes a description of a circuit and generates a netlist.

[^nextpnr]: YosysHQ, [nextpnr README](https://github.com/YosysHQ/nextpnr): a place and route tool, with ECP5 support through Project Trellis.
