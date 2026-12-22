# The open-source FPGA stack: Yosys and nextpnr

{.lead}
Four open-source tools turn a Verilog file into a running FPGA board: Yosys, nextpnr, Project Trellis and openFPGALoader. This guide follows one design through each of them, and reads the reports they print.

The design is the one from ["Hello, world" on an FPGA](fpga-hello-world.md): a counter on eight LEDs and a serial transmitter, built for a ULX3S board with a Lattice ECP5 85F chip. That guide ran the tools. [Counting on LEDs](fpga-counting-leds.md) explains the design's counter line by line. This guide says what each tool did with the design.

```{youtube-short} LMKKXqlNGug
:title: The open-source FPGA stack, explained
:length: 2:59
:uploaded: 2026-12-21T17:31:55-08:00
:description: What Yosys, nextpnr, Project Trellis and openFPGALoader each do to turn three lines of Verilog into a running FPGA board, and where each tool came from.
```

Each tool reads one file and writes the next:

| Step | Tool | Reads | Writes |
|---|---|---|---|
| Synthesis | Yosys | `top.v`, the Verilog | `top.json`, a netlist |
| Place and route | nextpnr | `top.json` and `ulx3s_v20.lpf`, the pin constraints | `top.config`, the chip's configuration as text |
| Bitstream | `ecppack`, from Project Trellis | `top.config` | `top.bit`, the bitstream |
| Loading | openFPGALoader | `top.bit` | The configured chip |

All output on this page is from one run on macOS on Apple silicon, with OSS CAD Suite 2026-12-18:[^suite]

| Tool | Version |
|---|---|
| Yosys | 0.72+30 |
| nextpnr-ecp5 | 0.11.1-207-gb6726e72 |
| Project Trellis | 1.4-94-g8e1feb3 |
| openFPGALoader | 1.2.0 |
| Icarus Verilog | 14.0 (devel) |
| cocotb | 2.1.0.dev0 |

## What the chip is made of

An FPGA has no processor that runs your code. It has a grid of small building blocks, and a bitstream that sets what each block does and which wires join them.

The ECP5 is a grid of tiles. A logic tile holds four slices, and each slice holds two lookup tables (LUTs), two flip-flops and carry logic.[^trellis-tiles]

- A **LUT** has four inputs and one output on this chip, so the tools call it a LUT4. It stores a 16-bit table: one output value for each of the 16 combinations of its inputs. Whatever the table holds, such as an AND, an XOR or a mix, is the logic the LUT performs.[^lut-model]
- A **flip-flop** stores one bit. It takes a new value on a clock edge and holds it until the next one. Every `reg` updated in an `always @(posedge clk_25mhz)` block becomes flip-flops.
- **Carry logic** passes a carry from one bit to the next, which is what a counter's `+ 1` needs.

Between the tiles runs routing: wires, and switches that connect one wire to another.[^trellis-overview]

A **cell** is one of these blocks in use. When a report says a design uses 133 cells of some type, it means 133 of the chip's blocks of that type have a job in the design.

## Yosys: Verilog to a netlist

Verilog describes behavior: on each clock edge, add one to the counter. Yosys is a synthesis tool.[^yosys-intro] It works out which cells produce that behavior, and writes a netlist: a list of cells and the connections between them.

```bash
yosys -p "synth_ecp5 -top top -json top.json" top.v
```

`synth_ecp5` runs a script of passes for the ECP5. `-top top` names the design's outermost module, and `-json` names the netlist file.[^yosys-lattice] The log runs to 1,410 lines for this design, one section per pass. Three kinds of pass do most of the work:

- `proc` turns each `always` block into multiplexers and flip-flops.
- The `opt` passes remove what the design doesn't need.
- The mapping passes replace generic logic with the cells the chip has. `abc9` works out which LUTs to use and what table each one holds.[^yosys-abc]

The log ends with a count of the cells in the netlist:

```text
=== top ===

        +----------Local Count, excluding submodules.
        | 
      176 wires
      269 wire bits
      176 public wires
      269 public wire bits
        4 ports
       11 port bits
      181 submodules
       29   CCU2C
        6   L6MUX21
       59   LUT4
       18   PFUMX
       69   TRELLIS_FF
```

| Cell | Count | What it is |
|---|---:|---|
| `TRELLIS_FF` | 69 | A flip-flop |
| `LUT4` | 59 | A lookup table |
| `CCU2C` | 29 | A carry cell. Each one adds two bits and passes the carry on. nextpnr counts it as two LUTs. |
| `PFUMX`, `L6MUX21` | 24 | Multiplexers that join LUT outputs, for logic with more than four inputs |

The Verilog declares 70 register bits: 27 in `counter`, 8 in `baud_count`, 10 in `shift`, 4 in `bits_left`, 4 in `index` and 17 in `pause`. The netlist has 69 flip-flops. `shift[9]` starts at 1 and every assignment writes 1 to it, so it needs no storage, and the log has a line for the removal:

```text
Setting constant 1-bit at position 0 on $auto$ff.cc:337:slice$299 ($sdffce) from module top.
```

`top.json` lists every cell. This is one of the 59 LUTs, with its attributes left out:

```json
"baud_count_TRELLIS_FF_Q_1_DI_LUT4_Z": {
  "type": "LUT4",
  "parameters": {
    "INIT": "0000000011111111"
  },
  "connections": {
    "A": [ "0" ],
    "B": [ "0" ],
    "C": [ "0" ],
    "D": [ 16 ],
    "Z": [ 15 ]
  }
}
```

`INIT` is the LUT's table. Inputs A, B and C are tied to 0, and D is net 16, which is `baud_count[0]`. The eight table entries for D = 0 are 1 and the eight for D = 1 are 0, so this LUT is an inverter.[^lut-model] The line of Verilog it comes from is `baud_count + 8'd1`: adding one to a number flips its lowest bit.

At this point nothing has a location. The netlist says the design needs 59 LUTs, and not which 59 of the chip's.

## nextpnr: place and route

nextpnr picks a physical block for every cell in the netlist, and a path of wires for every connection.[^nextpnr-faq] It reads the constraints file to learn which pin each port is on, and how fast each clock runs.

```bash
nextpnr-ecp5 --85k --package CABGA381 --json top.json --lpf ulx3s_v20.lpf --textcfg top.config
```

`--85k` and `--package CABGA381` name the chip and its package, and `--textcfg` names the output file. nextpnr works in three stages:[^nextpnr-faq]

1. **Packing** groups the netlist's cells into the larger cells the chip has. A LUT and the flip-flop it feeds go into one slice.
2. **Placing** assigns each packed cell to a location.
3. **Routing** assigns each connection to wires.

The log first shows the pins it read from the constraints file. `led[0]` is on a block at column 0, row 35 of the grid:

```text
Info: pin 'led[0]$tr_io' constrained to Bel 'X0/Y35/PIOC'.
```

A bel, short for basic element, is nextpnr's word for one of the chip's blocks.[^nextpnr-faq]

### Reading the utilisation report

After packing, nextpnr prints how many of each type of block the design uses, out of how many the chip has. These are the lines for the blocks this design uses, out of 29 types in the full table:

```text
Info: Device utilisation:
Info: 	          TRELLIS_IO:      11/    205     5%
Info: 	                DCCA:       1/     56     1%
Info: 	          TRELLIS_FF:      69/  83640     0%
Info: 	        TRELLIS_COMB:     133/  83640     0%
```

Each line reads as used / available, then the share of that type in use.

| Line | Used | Of | What it counts |
|---|---:|---:|---|
| `TRELLIS_IO` | 11 | 205 | Pins: the clock, eight LEDs, the serial line and `wifi_gpio0` |
| `DCCA` | 1 | 56 | The design's one clock. The log says nextpnr promotes it to the chip's global network. |
| `TRELLIS_FF` | 69 | 83,640 | Flip-flops |
| `TRELLIS_COMB` | 133 | 83,640 | LUTs, whether they do logic or carry |

The 85F has 83,640 LUTs, which Lattice rounds to 84K.[^ecp5] This design uses 133 of them, 0.16% of the chip, so the report's whole-number percentage shows 0%.

`TRELLIS_COMB` is nextpnr's name for a LUT after packing. The 133 are the 59 LUTs that Yosys counted, and 74 in carry mode. Yosys's 29 carry cells account for 58 of the 74, two each, and the other 16 appear during packing. The mode counts come from the packed netlist, which `--write packed.json` saves.

### Reading the timing report

The board's clock ticks 25 million times a second, so one tick follows the last after 40 ns. On each tick, every flip-flop takes a new value. Between two ticks, each signal has to leave one flip-flop, pass through LUTs and wires, and arrive at the next flip-flop. A design works only if the slowest of those trips fits inside one tick.

nextpnr adds up the delay of every such path and reports the slowest, which it calls the critical path. Here it is with the source-location lines left out:

```text
Info: Critical path report for clock '$glbnet$clk_25mhz$TRELLIS_IO_IN' (posedge -> posedge):
Info:       type curr  total name
Info:   clk-to-q  0.52  0.52 Source baud_count_TRELLIS_FF_Q_6.Q
Info:    routing  0.95  1.48 Net baud_count[5] (3,50) -> (4,50)
Info:      logic  0.40  1.88 Source baud_tick_LUT4_Z_D_PFUMX_Z_BLUT_LUT4_Z.OFX
Info:    routing  0.60  2.47 Net baud_tick_LUT4_Z_D[3] (4,50) -> (5,50)
Info:      logic  0.24  2.71 Source baud_tick_LUT4_Z.F
Info:    routing  0.44  3.16 Net baud_tick (5,50) -> (5,50)
Info:      logic  0.24  3.39 Source baud_tick_LUT4_A_1.F
Info:    routing  0.00  3.39 Net baud_tick_LUT4_A_1_Z (5,50) -> (5,50)
Info:      logic  0.17  3.56 Source baud_tick_LUT4_A_1_Z_PFUMX_ALUT_BLUT_LUT4_Z.OFX
Info:    routing  0.00  3.56 Net baud_tick_LUT4_A_1_Z_PFUMX_ALUT_Z (5,50) -> (5,50)
Info:      logic  0.24  3.80 Source baud_tick_LUT4_A_1.OFX
Info:    routing  0.40  4.20 Net baud_tick_LUT4_A_1_Z_PFUMX_ALUT_Z_L6MUX21_D1_Z[3] (5,50) -> (5,50)
Info:      logic  0.24  4.44 Source baud_tick_LUT4_A_Z_PFUMX_BLUT_Z_LUT4_C.F
Info:    routing  0.67  5.11 Net baud_tick_LUT4_A_Z_PFUMX_BLUT_Z_LUT4_C_Z (5,50) -> (4,49)
Info:      setup  0.42  5.53 Source pause_TRELLIS_FF_Q_8.LSR
Info: 2.46 ns logic, 3.07 ns routing
```

The `curr` column is each step's delay in nanoseconds, and `total` is the running sum. The path starts at a flip-flop of `baud_count`, passes through the logic that makes `baud_tick`, and ends at a flip-flop of `pause`. The pairs in parentheses are grid locations: the whole path stays within columns 3 to 5 and rows 49 and 50. It takes 5.53 ns, and more of that is wire than logic.

The summary line turns the delay into a frequency:

```text
Info: Max frequency for clock '$glbnet$clk_25mhz$TRELLIS_IO_IN': 180.70 MHz (PASS at 25.00 MHz)
```

The line compares two numbers:

- **25.00 MHz** is the clock the board supplies. nextpnr read it from the constraints file's line `FREQUENCY PORT "clk_25mhz" 25 MHZ;`.[^lpf]
- **180.70 MHz** is the fastest clock at which the slowest path would still arrive in time: one tick every 5.53 ns.

`PASS` means the second number is at least the first. The slowest path uses 5.53 ns of the 40 ns it has, about 14%. The rest, 34.47 ns, is called slack. The log's slack histogram shows the slack of every path's end, and its lowest bin starts at 34,466 ps.

nextpnr computes these delays from its timing data for the chip. It measures nothing on the board.

The figure also depends on the placement, which starts from a random arrangement. Running nextpnr again with `--seed 2` and `--seed 3` gave 181.55 MHz and 182.35 MHz for the same netlist.

### The two warnings

```text
Info: constraining clock net 'clk_25mhz' to 25.00 MHz
Warning: net 'gn[12]' does not exist in design, ignoring clock constraint
Warning: net 'gn12' does not exist in design, ignoring clock constraint
```

The constraints file describes every pin on the board, not only the four ports this design uses. It sets a 50 MHz clock on a header pin under two names, `gn[12]` and `gn12`.[^lpf] The design has no port with either name, so nextpnr has nothing to apply those two lines to. The first line shows the clock constraint that the design does use.

## Project Trellis and `ecppack`: the bitstream

Project Trellis documents the ECP5's bitstream format, and provides the database and tools that create a bitstream.[^trellis] nextpnr supports the ECP5 devices that Project Trellis does.[^nextpnr]

`top.config`, which nextpnr wrote, is the placed and routed design as text, tile by tile. This is one logic tile from it. `...` marks where most of the tile's 119 lines are left out:

```text
.tile R38C2:PLC2
arc: W1_H02W0701 E1_H02W0701
...
word: SLICEB.K0.INIT 0110011001101010
word: SLICEA.K1.INIT 1111111111111111
word: SLICEA.K0.INIT 0000000000001010
enum: SLICED.MODE CCU2
...
```

| Entry | What it sets |
|---|---|
| `.tile R38C2:PLC2` | The tile at row 38, column 2. `PLC2` is the type of every logic tile.[^trellis-tiles] |
| `arc:` | One routing connection in the tile, from the second wire named to the first[^trellis-textconfig] |
| `word:` | A multi-bit value, here the table of one LUT[^trellis-textconfig] |
| `enum:` | A setting with named choices, here a slice in carry mode[^trellis-textconfig] |

`ecppack` turns that text into the binary file the chip loads:

```bash
ecppack top.config top.bit
```

It prints nothing when it succeeds. `top.bit` is 281,850 bytes for this design, and its first bytes name the chip it was built for:

```text
00000000: ff00 5061 7274 3a20 4c46 4535 552d 3835  ..Part: LFE5U-85
00000010: 462d 3643 4142 4741 3338 3100 ffff ffbd  F-6CABGA381.....
```

## openFPGALoader: onto the board

openFPGALoader sends a bitstream to an FPGA over a programming cable.[^loader] On the ULX3S the cable is the board's own USB serial chip, so the micro-USB cable is all it needs.

```bash
openFPGALoader -b ulx3s top.bit
```

`-b ulx3s` picks the board from openFPGALoader's list, which tells it which cable to use. `openFPGALoader --list-boards` prints the list:

```text
board name                 cable_name         fpga_part                
ulx3s                      ft231X             Undefined                
```

By default, openFPGALoader loads the FPGA's volatile memory, which is faster and is lost when the board loses power. With `-f`, it writes the board's flash, which is slower and persists.[^loader]

% SCREENSHOT: the terminal after `openFPGALoader -b ulx3s top.bit` finishes on a connected ULX3S, showing the detected chip and the progress bar at 100%.

## The simulation side

Simulation runs the same Verilog on your computer, with no chip involved. It answers a different question from the build. The build checks that the design fits the chip and meets its clock. Simulation checks that the design does what you meant.

- **[Icarus Verilog](https://steveicarus.github.io/iverilog/)** is the simulator. `iverilog` compiles the Verilog, and `vvp` runs the result.[^iverilog]
- **[cocotb](https://www.cocotb.org)** lets you write the test in Python. It runs inside the simulator, where the test drives the design's inputs and reads its outputs.[^cocotb]
- **[GTKWave](https://gtkwave.github.io/gtkwave/)** or **[Surfer](https://surfer-project.org)** shows the waveform file that the simulator writes: every signal's value over time.[^gtkwave][^surfer]

`make -C sim` runs two commands. The paths are shortened here:

```text
iverilog -o sim_build/sim.vvp -s top -g2012 -f sim_build/cmds.f -s cocotb_iverilog_dump top.v sim_build/cocotb_iverilog_dump.v
vvp -M <suite>/cocotb/libs -m libcocotbvpi_icarus sim_build/sim.vvp -fst
```

The first compiles `top.v` into `sim.vvp`. The second runs it with cocotb loaded as a module of `vvp`, and `-fst` writes the waveform file. The run ends with the test's result:

```text
** TEST                          STATUS  SIM TIME (ns)  REAL TIME (s)  RATIO (ns/s) **
** test_top.says_hello            PASS     1306300.00           0.55    2362865.37  **
** TESTS=1 PASS=1 FAIL=0 SKIP=0            1306300.00           0.55    2355361.91  **
```

`SIM TIME` is how much of the design's time the test covered: 1.3 ms, enough for the 15 characters at 115200 baud. `REAL TIME` is how long the computer took.

% SCREENSHOT: GTKWave or Surfer with sim/sim_build/top.fst open, showing clk_25mhz, baud_tick, shift and ftdi_rxd across the first character. A cursor sits on the start bit.

## What the open flow covers

These lists are from each project's own documentation, read on December 19, 2026. They change as the projects do.

nextpnr lists these chip families as supported, each through a project that documents its bitstream:[^nextpnr]

| Family | Bitstream project |
|---|---|
| Lattice iCE40 | Project IceStorm |
| Lattice ECP5 | Project Trellis |
| Lattice Nexus | Project Oxide |
| Gowin LittleBee and Aurora V | Project Apicula |
| NanoXplore NG-Ultra | Project Beyond |
| Cologne Chip GateMate | Project Peppercorn |

It lists three more as experimental: Cyclone V through Mistral, Lattice MachXO2, MachXO3 and MachXO3D through Project Trellis, and Xilinx 7-series through Project X-Ray.[^nextpnr]

A vendor's own tools are still needed in these cases:

- **Chips that nextpnr doesn't list.** Yosys has synthesis commands for more vendors than nextpnr places and routes, among them Microchip, Efinix and Achronix.[^yosys-techlibs] `synth_xilinx` accepts Xilinx families up to UltraScale+, and nextpnr lists only the 7-series.[^yosys-xilinx][^nextpnr] nextpnr's list has no entry for those chips, so this flow stops at the netlist for them.
- **Some features of a supported chip.** Project Trellis supports every ECP5 device, with logic, I/O, block RAM, PLLs and transceivers. Its status list says that inferring DSP blocks, and their more advanced features, aren't supported yet.[^trellis]
- **VHDL, and SystemVerilog beyond a subset.** Yosys reads Verilog-2005 and a synthesizable subset of SystemVerilog.[^yosys-readme] The Verific frontend, which reads VHDL and more of SystemVerilog, is part of YosysHQ's commercial Tabby CAD Suite.[^yosys-intro]

openFPGALoader's compatibility table covers more vendors than nextpnr does: Anlogic, Cologne Chip, Efinix, Gowin, Altera, Lattice and Xilinx.[^loader-fpga]

## Further reading

- ["Hello, world" on an FPGA](fpga-hello-world.md): the project this guide builds, from installing the tools to loading the board.
- [Counting on LEDs](fpga-counting-leds.md): the design's counter, explained one line at a time.
- [Logic gates and Boolean algebra](logic-gates.md): the gates and truth tables that a LUT stores, and the latch that a flip-flop builds on.
- [Yosys documentation](https://yosyshq.readthedocs.io/projects/yosys/en/latest/): a walkthrough of a synthesis script, pass by pass.
- [nextpnr FAQ](https://github.com/YosysHQ/nextpnr/blob/master/docs/faq.md): its terms for the chip and the flow.
- [Project Trellis documentation](https://prjtrellis.readthedocs.io/en/latest/): the ECP5's tiles, routing and bitstream format.

## References

[^suite]: YosysHQ, [OSS CAD Suite README](https://github.com/YosysHQ/oss-cad-suite-build/blob/main/README.md): the tools the suite includes.

[^trellis-tiles]: Project Trellis, [Tiles](https://prjtrellis.readthedocs.io/en/latest/architecture/tiles.html): logic tiles are of type PLC2 and contain four slices, each with two LUTs, two flip-flops and carry logic.

[^trellis-overview]: Project Trellis, [Architecture overview](https://prjtrellis.readthedocs.io/en/latest/architecture/overview.html) and [General routing](https://prjtrellis.readthedocs.io/en/latest/architecture/general_routing.html): the grid of tiles and the routing between them.

[^lut-model]: Yosys, [techlibs/lattice/common_sim.vh](https://github.com/YosysHQ/yosys/blob/main/techlibs/lattice/common_sim.vh): the simulation model of `LUT4`, with inputs A to D, output Z and a 16-bit `INIT`.

[^yosys-intro]: Yosys, [What is Yosys](https://yosyshq.readthedocs.io/projects/yosys/en/latest/introduction.html): Yosys as a Verilog synthesis tool, and the Verific frontend in Tabby CAD Suite.

[^yosys-lattice]: Yosys, [Lattice command reference](https://yosyshq.readthedocs.io/projects/yosys/en/latest/cmd/index_techlibs_lattice.html): `synth_ecp5` as a wrapper for `synth_lattice`, with its options and the script it runs.

[^yosys-abc]: Yosys, [The ABC toolbox](https://yosyshq.readthedocs.io/projects/yosys/en/latest/using_yosys/synthesis/abc.html) and [Technology mapping](https://yosyshq.readthedocs.io/projects/yosys/en/latest/using_yosys/synthesis/techmap_synth.html): LUT mapping with `abc` and `abc9`, and cell substitution with `techmap`.

[^nextpnr-faq]: nextpnr, [FAQ](https://github.com/YosysHQ/nextpnr/blob/master/docs/faq.md): the terms bel, wire and pip, and packing, placing and routing.

[^nextpnr]: YosysHQ, [nextpnr README](https://github.com/YosysHQ/nextpnr/blob/master/README.md): the supported and experimental architectures, and the project each one relies on.

[^ecp5]: Lattice Semiconductor, [ECP5 and ECP5-5G](https://www.latticesemi.com/Products/FPGAandCPLD/ECP5), device selection guide: 84K LUTs for the LFE5U-85.

[^lpf]: [ulx3s_v20.lpf](https://github.com/emard/ulx3s/blob/master/doc/constraints/ulx3s_v20.lpf): the `FREQUENCY` lines for `clk_25mhz`, `gn[12]` and `gn12`.

[^trellis]: YosysHQ, [Project Trellis README](https://github.com/YosysHQ/prjtrellis/blob/main/README.md): what the project documents and provides, the devices it supports, and its current status list.

[^trellis-textconfig]: Project Trellis, [Textual configuration format](https://prjtrellis.readthedocs.io/en/latest/libtrellis/textconfig.html): the `arc`, `word` and `enum` entries of a tile.

[^loader]: openFPGALoader, [documentation](https://trabucayre.github.io/openFPGALoader/) and [First steps](https://trabucayre.github.io/openFPGALoader/guide/first-steps.html): what the tool does, the `-b` option, and loading volatile memory or flash.

[^loader-fpga]: openFPGALoader, [FPGA compatibility](https://trabucayre.github.io/openFPGALoader/compatibility/fpga.html): the vendors in the table.

[^iverilog]: Icarus Verilog, [Getting started](https://steveicarus.github.io/iverilog/usage/getting_started.html): `iverilog` as the compiler and `vvp` as the simulation runtime.

[^cocotb]: cocotb, [documentation](https://docs.cocotb.org/en/stable/) and [Simulator support](https://docs.cocotb.org/en/stable/simulator_support.html): tests in Python that run as a cosimulation, and Icarus Verilog among the simulators.

[^gtkwave]: GTKWave, [documentation](https://gtkwave.github.io/gtkwave/): a wave viewer that reads FST and VCD files.

[^surfer]: Surfer, [documentation](https://docs.surfer-project.org/book/): supported waveform formats and opening a file.

[^yosys-techlibs]: Yosys, [command reference for FPGA targets](https://yosyshq.readthedocs.io/projects/yosys/en/latest/cmd/index_techlibs.html): the `synth_` command for each vendor.

[^yosys-xilinx]: Yosys, [Xilinx command reference](https://yosyshq.readthedocs.io/projects/yosys/en/latest/cmd/index_techlibs_xilinx.html): the families `synth_xilinx` accepts.

[^yosys-readme]: YosysHQ, [Yosys README](https://github.com/YosysHQ/yosys/blob/main/README.md): Verilog-2005 support and the synthesizable subset of SystemVerilog.
