# Vibe a "Hello, world" FPGA app with open tooling and a sub-\$300 board

{.lead}
Prompt an AI coding agent to write, simulate and build a first FPGA design, then load it onto a ULX3S board. Every tool is open source, and none needs a license.

The design counts on the board's eight LEDs and prints `Hello, world!` to your computer over USB once a second. The agent writes the Verilog and the test. You check its work in a simulator before anything reaches the board, the same way you would review a test script before it runs on a stand.

```{youtube-short} dw2WJOVR5EI
:title: FPGA hello world, explained
:length: 0:40
:uploaded: 2026-12-21T16:00:02-08:00
:description: An AI agent writes a first FPGA design from one prompt, a simulation test checks it, and open-source tools build it for a ULX3S board.
```

% PHOTO: hero. The ULX3S on a bench, LEDs lit mid-count, a laptop behind it showing "Hello, world!" scrolling in a terminal. Landscape, 16:9, board in focus.

## What you need

- **A ULX3S board.** It carries a Lattice ECP5 FPGA, eight user LEDs, seven buttons, 32 MB of SDRAM, an 8-channel 12-bit ADC, a digital video output and a USB serial chip. Radiona lists the price range as \$60 to \$200, depending on the FPGA's size.[^board] This guide uses the 85F, the largest. The smaller boards differ in one build option.
- **A micro-USB cable** that carries data, not only power.
- **A computer** running Linux, macOS on Apple silicon, or Windows 10 or 11.[^suite]
- **An AI coding agent that runs shell commands** in a project folder, such as Claude Code.

% PHOTO: parts. The board, the micro-USB cable and the laptop laid out flat, shot from above. Label nothing; the caption names the parts.

The tools come in one download, [OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build):[^suite]

| Tool | Job |
|---|---|
| [Yosys](https://github.com/YosysHQ/yosys) | Synthesis: turns Verilog into a netlist of the FPGA's logic cells |
| [nextpnr](https://github.com/YosysHQ/nextpnr) | Place and route: assigns the netlist to cells and wires on the chip |
| [Project Trellis](https://github.com/YosysHQ/prjtrellis) | Packs the routed design into an ECP5 bitstream |
| [openFPGALoader](https://github.com/trabucayre/openFPGALoader) | Loads the bitstream onto the board |
| [Icarus Verilog](https://github.com/steveicarus/iverilog) | Simulates the Verilog |
| [cocotb](https://www.cocotb.org) | Lets you write the simulation's test in Python |
| [Surfer](https://surfer-project.org) or [GTKWave](https://gtkwave.github.io/gtkwave/) | Shows the simulated waveforms |

Yosys and nextpnr are under the ISC license.[^yosys-license][^nextpnr]

## Step 1: Install the tools

1. Download the archive for your operating system from the suite's [latest release](https://github.com/YosysHQ/oss-cad-suite-build/releases/latest), and extract it.[^suite]
2. On macOS, run `./activate` once in the extracted folder, so macOS lets the tools run.[^suite]
3. In each terminal you build from, add the tools to the path:[^suite]

   ```bash
   source <extracted_location>/oss-cad-suite/environment
   ```

4. Check that the terminal finds them:

   ```bash
   yosys -V
   nextpnr-ecp5 --version
   openFPGALoader --version
   ```

   The output names each tool's version. This guide was run with these:

   ```text
   Yosys 0.72+30
   "nextpnr-ecp5" -- Next Generation Place and Route (Version nextpnr-0.11.1-207-gb6726e72)
   openFPGALoader v1.2.0
   ```

On Linux, a udev rule lets you reach the board without `sudo`. Put these lines in `/etc/udev/rules.d/80-fpga-ulx3s.rules`, add yourself to the `dialout` group, and plug the board in again:[^manual]

```text
SUBSYSTEM=="tty", ATTRS{idVendor}=="0403", ATTRS{idProduct}=="6015", MODE="664", GROUP="dialout"
ATTRS{idVendor}=="0403", ATTRS{idProduct}=="6015", GROUP="dialout", MODE="666"
```

## Step 2: Give the agent the board's pins

An FPGA design names its ports, and a constraints file maps each port to a pin of the chip. Give the agent the board's own constraints file, and tell it to use only the port names in that file, so it has no pin to guess.

Make a project folder, and download the constraints file for ULX3S v2 and v3 boards into it:[^lpf]

```bash
mkdir hello-fpga && cd hello-fpga
curl -LO https://raw.githubusercontent.com/emard/ulx3s/master/doc/constraints/ulx3s_v20.lpf
```

The design uses four of the file's ports:[^lpf]

| Port | Pin | Connects to |
|---|---|---|
| `clk_25mhz` | G2 | The 25 MHz clock |
| `led[0]` to `led[7]` | B2, C2, C1, D2, D1, E2, E1, H3 | The eight user LEDs |
| `ftdi_rxd` | L4 | The USB serial chip's receive line: the FPGA transmits on it |
| `wifi_gpio0` | L2 | The ESP32 Wi-Fi module's GPIO0 |

## Step 3: Prompt the agent

Start the agent in `hello-fpga`, in a terminal where you ran the `source` line from step 1, and give it this prompt:

```text
This folder holds ulx3s_v20.lpf, the pin constraints of a ULX3S 85F board:
a Lattice ECP5 FPGA with a 25 MHz clock on clk_25mhz. OSS CAD Suite is on
the path.

1. Write top.v in Verilog-2005. Count on the eight LEDs, slowly enough to
   see. Send "Hello, world!" and a CR LF over ftdi_rxd once a second, at
   115200 baud, 8 data bits, no parity, 1 stop bit. Drive wifi_gpio0 high.
   Use only port names that are in the LPF file. Never invent a pin.
2. Write a cocotb test in sim/ that decodes the serial line bit by bit and
   checks the text. Run it with Icarus Verilog, with waveforms on, until
   it passes.
3. Write a Makefile that builds top.bit with yosys, nextpnr-ecp5 and
   ecppack. Run it, and report every warning.

Don't load the board. I'll do that.
```

The prompt asks for three things an agent can check on its own: a test that passes, a build that finishes, and warnings reported. It keeps the one step with a physical effect, loading the board, for you.

`wifi_gpio0` is in the prompt because on some board versions the bitstream has to hold the Wi-Fi module's GPIO0 high for the module to boot.[^manual]

% SCREENSHOT: the agent's terminal after it finishes, showing the cocotb PASS line and the files it wrote (top.v, sim/test_top.py, sim/Makefile, Makefile).

## Step 4: Check the agent's work

An agent's design differs from run to run. Compare what you got against this one.

### The design

`top.v` has two parts. A 27-bit counter runs from the clock, and the LEDs show its top eight bits, so `led[7]` completes a cycle every $2^{27}$ / 25 MHz = 5.4 s. The transmitter sends one bit every 217 clock cycles, which is 25 MHz / 115200 rounded. Each character goes out as a low start bit, eight data bits with the least significant first, and a high stop bit.

```verilog
module top (
    input  wire       clk_25mhz,
    output wire [7:0] led,
    output wire       ftdi_rxd,    // the FPGA transmits on this line
    output wire       wifi_gpio0
);
    localparam CLK_HZ = 25_000_000;
    localparam BAUD   = 115_200;
    localparam DIV    = CLK_HZ / BAUD;  // clock cycles per bit: 217
    localparam LEN    = 15;             // characters in MESSAGE
    localparam [8*LEN-1:0] MESSAGE = {"Hello, world!", 8'h0D, 8'h0A};

    assign wifi_gpio0 = 1'b1;

    // LEDs: the top eight bits of a counter that never stops
    reg [26:0] counter = 0;
    always @(posedge clk_25mhz) counter <= counter + 1;
    assign led = counter[26:19];

    // One tick per bit
    reg [7:0] baud_count = 0;
    wire      baud_tick  = (baud_count == DIV - 1);
    always @(posedge clk_25mhz) baud_count <= baud_tick ? 8'd0 : baud_count + 8'd1;

    // Transmitter: shift out {stop, data, start}, least significant bit first
    reg [9:0]  shift     = 10'h3FF;  // the line idles high
    reg [3:0]  bits_left = 0;        // shifts left in this character
    reg [3:0]  index     = 0;        // next character of MESSAGE
    reg [16:0] pause     = 0;        // bit times waited since the last character
    assign ftdi_rxd = shift[0];

    always @(posedge clk_25mhz) begin
        if (baud_tick) begin
            if (bits_left != 0) begin
                shift     <= {1'b1, shift[9:1]};
                bits_left <= bits_left - 4'd1;
            end else if (index < LEN) begin
                shift     <= {1'b1, MESSAGE[8*(LEN-1-index) +: 8], 1'b0};
                bits_left <= 4'd9;
                index     <= index + 4'd1;
            end else if (pause != BAUD - 1) begin
                pause <= pause + 17'd1;
            end else begin  // a second has passed: send the message again
                pause <= 0;
                index <= 0;
            end
        end
    end
endmodule
```

Check two things in your agent's version:

- Every port name in the module is in `ulx3s_v20.lpf`. Search the file for each one.
- The file has no pin numbers of its own. Pins belong in the constraints file.

### The test

The test in `sim/test_top.py` is a serial receiver written in Python. It waits for each start bit, samples the line in the middle of each data bit, and compares the characters it collects with the text.[^cocotb]

```python
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer

CLOCK_NS = 40  # one cycle of the 25 MHz clock
BIT_NS = 217 * CLOCK_NS  # one bit at 115200 baud
EXPECTED = "Hello, world!\r\n"


@cocotb.test()
async def says_hello(dut):
    Clock(dut.clk_25mhz, CLOCK_NS, "ns").start()

    received = ""
    for _ in EXPECTED:
        await FallingEdge(dut.ftdi_rxd)  # the start bit begins
        await Timer(BIT_NS + BIT_NS // 2, "ns")  # the middle of data bit 0
        byte = 0
        for bit in range(8):
            byte |= int(dut.ftdi_rxd.value) << bit
            await Timer(BIT_NS, "ns")
        received += chr(byte)

    assert received == EXPECTED
```

`sim/Makefile` tells cocotb which simulator to use, which file to compile and which test to run:[^cocotb]

```make
SIM = icarus
TOPLEVEL_LANG = verilog
VERILOG_SOURCES = $(CURDIR)/../top.v
COCOTB_TOPLEVEL = top
COCOTB_TEST_MODULES = test_top
WAVES = 1

include $(shell cocotb-config --makefiles)/Makefile.sim
```

Run the test yourself:

```bash
make -C sim
```

The run ends with a table of results:

```text
** TEST                          STATUS  SIM TIME (ns)  REAL TIME (s)  RATIO (ns/s) **
** test_top.says_hello            PASS     1306300.00           0.54    2426545.90  **
** TESTS=1 PASS=1 FAIL=0 SKIP=0            1306300.00           0.54    2418375.94  **
```

Then make the test fail, to confirm that it checks the text. Change one letter of `MESSAGE` in `top.v`, and run the test again. It fails with an `AssertionError` that shows both strings. Then change the letter back.

### The waveform

With `WAVES = 1`, Icarus Verilog writes every signal to `sim/sim_build/top.fst`.[^cocotb] Open it in Surfer:[^surfer]

```bash
surfer sim/sim_build/top.fst
```

The suite's macOS download has no `surfer` command. There, open the file with `gtkwave`, which the suite includes, or drop it on Surfer's [web app](https://app.surfer-project.org).

Add `ftdi_rxd`, `shift` and `index` to the view. The line idles high, drops for a start bit, and carries `H`, which is `0x48`, as the bits 0, 0, 0, 1, 0, 0, 1, 0.

% SCREENSHOT: Surfer with clk_25mhz, ftdi_rxd, shift and index, zoomed to the first character. The start bit, the eight data bits of "H" and the stop bit are visible. Add a cursor at the start bit.

## Step 5: Build the bitstream

The `Makefile` at the top of the project runs the three build steps, and adds two targets that load the board:[^yosys][^blink][^loader]

```make
top.bit: top.config
	ecppack top.config top.bit

top.config: top.json ulx3s_v20.lpf
	nextpnr-ecp5 --85k --package CABGA381 --json top.json --lpf ulx3s_v20.lpf --textcfg top.config

top.json: top.v
	yosys -p "synth_ecp5 -top top -json top.json" top.v

prog: top.bit
	openFPGALoader -b ulx3s top.bit

flash: top.bit
	openFPGALoader -b ulx3s -f top.bit

.PHONY: prog flash
```

`--85k` selects the 85F. For a smaller board, change it to `--12k`, `--25k` or `--45k`.

```bash
make top.bit
```

nextpnr reports how much of the chip the design uses, and the fastest clock it could run at. This design needs 133 of the 85F's 83,640 logic cells:

```text
Info: 	          TRELLIS_FF:      69/  83640     0%
Info: 	        TRELLIS_COMB:     133/  83640     0%
Info: Max frequency for clock '$glbnet$clk_25mhz$TRELLIS_IO_IN': 180.70 MHz (PASS at 25.00 MHz)
```

The build prints two warnings that a clock constraint on `gn[12]` is ignored. The constraints file sets a clock on that pin, and this design doesn't use it.

## Step 6: Load the board

1. Plug the cable into US1, the micro-USB port for power, programming and communication. US2 connects straight to FPGA pins.[^manual]

   % PHOTO: close-up of the board's USB end with the cable in US1. Both port labels, US1 and US2, are readable.

2. Load the bitstream:

   ```bash
   make prog
   ```

   The LEDs start to count.

   % PHOTO: the eight user LEDs mid-count, close enough to tell lit from unlit. A short looping video of the count works better than a still if the page can carry one.

3. Open the board's serial port at 115200 baud. On Linux:

   ```bash
   screen /dev/ttyUSB0 115200
   ```

   On macOS, `ls /dev/cu.usbserial-*` lists the port to pass to `screen`. `Hello, world!` appears once a second.

   % SCREENSHOT: the serial terminal with a column of "Hello, world!" lines.

`make prog` loads the FPGA's volatile memory, so the design is gone when the board loses power. To keep it, write it to the board's flash:[^loader]

```bash
make flash
```

## Next steps

Ask the agent to change the design, and keep the same loop: prompt, test, read the waveform, build, load. Three changes that fit the same board:

- Read `btn[1]` to pause the count. The LPF file lists the seven buttons.[^lpf]
- Receive characters on `ftdi_txd`, and echo them back.[^lpf]
- Sample the on-board ADC, and send the readings over the serial port.[^board] [Stream an FPGA's ADC readings to Nominal](fpga-adc-to-nominal.md) does this.

## Further reading

- [ULX3S manual](https://github.com/emard/ulx3s/blob/master/doc/MANUAL.md): the board's connectors, versions and programming options.
- [Project Trellis examples](https://github.com/YosysHQ/prjtrellis/tree/main/examples): the same build flow for other ECP5 boards.
- [cocotb documentation](https://docs.cocotb.org/en/stable/): triggers, clocks and how to structure larger tests.
- [Logic gates and Boolean algebra](logic-gates.md): the gates that an FPGA's logic cells implement.

## References

[^board]: Radiona, [ULX3S](https://radiona.org/ulx3s/), features list and comparison table.

[^suite]: YosysHQ, [OSS CAD Suite README](https://github.com/YosysHQ/oss-cad-suite-build/blob/main/README.md): supported platforms, installation and included tools.

[^yosys-license]: YosysHQ, [Yosys README](https://github.com/YosysHQ/yosys/blob/main/README.md), license statement.

[^nextpnr]: YosysHQ, [nextpnr](https://github.com/YosysHQ/nextpnr), repository license.

[^manual]: ULX3S project, [ULX3S manual](https://github.com/emard/ulx3s/blob/master/doc/MANUAL.md): connectors, udev rule, programming with openFPGALoader, and ESP32 boot notes for board v3.1.6.

[^lpf]: [ulx3s_v20.lpf](https://github.com/emard/ulx3s/blob/master/doc/constraints/ulx3s_v20.lpf), the pin constraints for ULX3S v2.x.x and v3.0.x.

[^cocotb]: cocotb, [First steps](https://docs.cocotb.org/en/stable/first_steps.html): the Makefile variables, clocks and triggers, and the waveform file that Icarus Verilog writes.

[^surfer]: Surfer, [documentation](https://docs.surfer-project.org/book/): supported waveform formats and opening a file.

[^yosys]: Yosys, [Lattice command reference](https://yosyshq.readthedocs.io/projects/yosys/en/latest/cmd/index_techlibs_lattice.html): `synth_ecp5`, with its `-top` and `-json` options.

[^blink]: ULX3S, [blink example Makefile](https://github.com/ulx3s/blink/blob/master/Makefile): the `nextpnr-ecp5` and `ecppack` commands for the 85F. `nextpnr-ecp5 --help` lists the device and package options.

[^loader]: openFPGALoader, [First steps](https://trabucayre.github.io/openFPGALoader/guide/first-steps.html) and [board compatibility](https://trabucayre.github.io/openFPGALoader/compatibility/board.html): loading volatile memory, writing flash, and the `ulx3s` board name.
