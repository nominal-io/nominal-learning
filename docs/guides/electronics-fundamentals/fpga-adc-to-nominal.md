# Stream an FPGA's ADC readings to Nominal

{.lead}
Read the ULX3S board's analog-to-digital converter from Verilog, send each reading over USB, and stream the readings to a Nominal dataset with a short Python script.

This guide follows ["Hello, world" on an FPGA](fpga-hello-world.md), and uses its board, tools and project folder. There, the board printed fixed text. Here, it measures a voltage 100 times a second on each of eight channels, and the readings show up in Nominal as they arrive.

An ADC, an FPGA that reads it and a link to a computer make a small data acquisition (DAQ) system. Commercial instruments such as NI CompactRIO and Red Pitaya pair an FPGA with converters in the same way, for high-speed logic and precise timing.[^crio][^redpitaya] At 100 readings a second, a microcontroller would also do the job.

```{youtube-short} 6TpBZaHjW_U
:title: FPGA data acquisition, explained
:length: 1:29
:uploaded: 2026-12-21T16:09:08-08:00
:description: A ULX3S FPGA board reads a voltage with its ADC and streams it to a live chart in Nominal, and why data acquisition instruments are built around FPGAs.
```

% PHOTO: hero. The ULX3S with a potentiometer wired to header J2, LEDs lit, and a laptop behind it showing a live line chart in Nominal. Landscape, 16:9, board in focus.

## What you need

- **The board, tools and `hello-fpga` folder** from the [first guide](fpga-hello-world.md).
- **A 10 kΩ potentiometer and three jumper wires.** One jumper wire alone is enough to see a reading change.
- **Python 3.11 or later**, for the Nominal Python client.[^install]
- **A Nominal account**, with an API key stored in a profile named `default`. [API keys setup](https://docs.nominal.io/quickstart/api-keys-setup/) has the steps.[^keys]

## Step 1: Find the ADC in the board's documents

The ADC is U8 on the schematic's "analog" sheet, a MAX11125: 8 channels, 12 bits, up to 1 million samples a second.[^schematic][^datasheet] The FPGA reaches it over SPI, on four ports that `ulx3s_v20.lpf` already names:[^lpf][^schematic]

| Port | Pin | ADC pin |
|---|---|---|
| `adc_csn` | R17 | CS, chip select, active low |
| `adc_sclk` | P17 | SCLK, the serial clock |
| `adc_mosi` | R16 | DIN, data into the ADC |
| `adc_miso` | U16 | DOUT, data out of the ADC |

The comment above those lines in the LPF file names the MAX11123, the 8-bit part of the same family. The schematic, the bill of materials and the board's README name the MAX11125.[^schematic][^bom][^readme] An 8-bit part answers in the same format with its last four bits at zero, so this guide's design reads either one.[^datasheet]

The ADC's eight inputs go to header J2, where they share pins with the FPGA: AIN0 is `gn[14]`, AIN1 is `gp[14]`, and so on up to AIN7 on `gp[17]`.[^schematic][^lpf] Leave `gp` and `gn` 14 to 17 out of the design, so the FPGA doesn't drive the inputs. The ADC's reference is the board's 3.3 V supply, so a reading of 0 is 0 V and a reading of 4095 is one step below 3.3 V.[^schematic][^datasheet]

The design needs five facts from the datasheet:[^datasheet]

- SCLK idles high. The ADC reads DIN on SCLK's rising edge, and changes DOUT on its falling edge.
- A frame starts when CS falls, and has 16 bits. SCLK runs between 0.16 MHz and 16 MHz.
- The 16 bits on DIN write the ADC Mode Control register when the first bit is 0. `SCAN` = `0001` selects manual mode, where each frame names the next channel to convert in `CHSEL`.
- With `CHAN_ID` = 1, DOUT carries a 4-bit channel number, then the 12-bit result.
- A conversion's result comes out in the next frame.

## Step 2: Wire a voltage to channel 0

J2 has 3.3 V, GND and row 14 next to each other, at the end away from its 5 V pins.[^schematic] Wire the potentiometer's two outer pins to 3.3 V and GND, and its middle pin to GN14.

With only a jumper wire, connect GN14 to GND, and later move it to 3.3 V.

```{warning}
Keep every ADC input between 0 V and 3.3 V. J2 also has 5 V pins, and the board's GPIO pins aren't 5 V tolerant.[^manual]
```

% PHOTO: wiring. Close-up of J2 with three jumper wires to the potentiometer: 3.3 V, GND and GN14. The header's pin labels are readable.

## Step 3: Prompt the agent

Start the agent in `hello-fpga`, as in the first guide. Keep `top.v` from that guide somewhere else if you want it, because this prompt replaces it.

```text
This folder holds ulx3s_v20.lpf, the pin constraints of a ULX3S 85F board:
a Lattice ECP5 FPGA with a 25 MHz clock on clk_25mhz. OSS CAD Suite is on
the path. The board has a MAX11125 ADC on adc_csn, adc_sclk, adc_mosi and
adc_miso. Read its datasheet's serial interface and ADC Mode Control
register sections before you write anything:
https://github.com/emard/ulx3s/raw/master/doc/MAX11123.pdf

1. Rewrite top.v in Verilog-2005. Run one 16-bit SPI frame 800 times a
   second, with SCLK idle high and between 0.16 and 16 MHz. Each frame
   writes ADC Mode Control: manual mode, CHAN_ID on, and the next of
   channels 0 to 7 in turn. Drop the first frame's reply. Send every
   later reply over ftdi_rxd as four uppercase hex digits and a CR LF,
   at 115200 baud, 8 data bits, no parity, 1 stop bit. Show the top eight
   bits of channel 0 on the LEDs. Drive wifi_gpio0 high. Use only port
   names that are in the LPF file. Never invent a pin. Don't use gp or
   gn 14 to 17.
2. Write a cocotb test in sim/ with a model of the ADC that answers each
   frame the way the datasheet describes. Check the commands that the
   design sends, and that each serial line matches the model's reply.
   Run it with Icarus Verilog, with waveforms on, until it passes.
3. Keep the Makefile that builds top.bit. Run it, and report every
   warning.

Don't load the board. I'll do that.
```

Each line is the ADC's 16-bit reply as text, so the first digit is the channel and the last three are the reading. `1800` is channel 1 at `0x800`, half of full scale. At 800 lines a second, each of the eight channels gets 100 readings a second.

## Step 4: Check the agent's work

Compare what the agent wrote against this design and test.

### The design

`top.v` starts a frame every 31,250 clock cycles. A frame takes 128 of them: 16 SCLK cycles of 8 clock cycles each, which makes SCLK 3.125 MHz. The design changes `adc_mosi` when SCLK falls and reads `adc_miso` when SCLK rises, the opposite edges to the ADC's. The serial transmitter is the first guide's, sending a six-character line for each reply.

```verilog
module top (
    input  wire       clk_25mhz,
    output reg  [7:0] led = 0,
    output wire       ftdi_rxd,    // the FPGA transmits on this line
    output wire       wifi_gpio0,
    output reg        adc_csn  = 1'b1,
    output reg        adc_sclk = 1'b1,  // idles high
    output reg        adc_mosi = 1'b0,
    input  wire       adc_miso
);
    localparam CLK_HZ   = 25_000_000;
    localparam BAUD     = 115_200;
    localparam DIV      = CLK_HZ / BAUD;      // clock cycles per serial bit: 217
    localparam FRAME_HZ = 800;                // ADC frames a second: 100 a channel
    localparam PERIOD   = CLK_HZ / FRAME_HZ;  // clock cycles per frame: 31250

    assign wifi_gpio0 = 1'b1;

    // Start one frame every PERIOD clock cycles
    reg [14:0] timer = 0;
    wire       start = (timer == PERIOD - 1);
    always @(posedge clk_25mhz) timer <= start ? 15'd0 : timer + 15'd1;

    // ADC Mode Control: manual scan, the channel to convert, channel number in reply
    reg  [2:0]  channel = 0;
    wire [15:0] command = {1'b0, 4'b0001, 1'b0, channel, 2'b00, 2'b00, 1'b1, 2'b00};

    // SPI frame: 16 SCLK cycles of 8 clock cycles each, which is 3.125 MHz
    reg        busy  = 0;
    reg [6:0]  step  = 0;      // {bit number, half of SCLK cycle, clock cycle in half}
    reg [15:0] send  = 0;
    reg [15:0] reply = 0;
    reg        first = 1;      // the first reply holds no conversion
    reg        done  = 0;      // high for one clock cycle when reply is complete

    always @(posedge clk_25mhz) begin
        done <= 0;
        if (!busy) begin
            adc_csn <= 1;
            if (start) begin
                adc_csn <= 0;
                busy    <= 1;
                step    <= 0;
                send    <= command;
            end
        end else begin
            step <= step + 7'd1;
            if (step[2:0] == 3'd0) begin          // SCLK falls: next bit onto MOSI
                adc_sclk <= 0;
                adc_mosi <= send[15];
                send     <= {send[14:0], 1'b0};
            end
            if (step[2:0] == 3'd4) begin          // SCLK rises: read MISO
                adc_sclk <= 1;
                reply    <= {reply[14:0], adc_miso};
            end
            if (step == 7'd127) begin
                busy    <= 0;
                channel <= channel + 3'd1;
                first   <= 0;
                done    <= !first;
            end
        end
    end

    // LEDs: the top eight bits of channel 0
    always @(posedge clk_25mhz)
        if (done && reply[15:12] == 4'd0) led <= reply[11:4];

    function [7:0] hex(input [3:0] n);
        hex = (n < 10) ? "0" + n : "A" + (n - 10);
    endfunction

    // One tick per serial bit
    reg [7:0] baud_count = 0;
    wire      baud_tick  = (baud_count == DIV - 1);
    always @(posedge clk_25mhz) baud_count <= baud_tick ? 8'd0 : baud_count + 8'd1;

    // Transmitter: each reply goes out as four hex digits, CR and LF
    reg [47:0] line       = 0;
    reg [2:0]  chars_left = 0;
    reg [9:0]  shift      = 10'h3FF;  // {stop, data, start}; the line idles high
    reg [3:0]  bits_left  = 0;
    assign ftdi_rxd = shift[0];

    always @(posedge clk_25mhz) begin
        if (baud_tick) begin
            if (bits_left != 0) begin
                shift     <= {1'b1, shift[9:1]};
                bits_left <= bits_left - 4'd1;
            end else if (chars_left != 0) begin
                shift      <= {1'b1, line[47:40], 1'b0};
                line       <= {line[39:0], 8'h00};
                bits_left  <= 4'd9;
                chars_left <= chars_left - 3'd1;
            end
        end
        if (done) begin  // the previous line has finished: it takes 13020 cycles
            line       <= {hex(reply[15:12]), hex(reply[11:8]), hex(reply[7:4]),
                           hex(reply[3:0]), 8'h0D, 8'h0A};
            chars_left <= 3'd6;
        end
    end
endmodule
```

Check three things in your agent's version:

- Every port name is in `ulx3s_v20.lpf`, and none of them is `gp` or `gn` 14 to 17.
- The command's bits match the datasheet's ADC Mode Control table: bit 15 is 0, bits 14 to 11 are `0001`, bits 10 to 7 are the channel, and bit 2 is 1.[^datasheet] For channel 0, that is `0x0804`.
- A line finishes before the next reply arrives. Here a line takes 6 characters × 10 bits × 217 clock cycles = 13,020 clock cycles, and replies are 31,250 apart.

### The test

The simulation has no ADC, so `sim/test_top.py` has a model of one. `adc_model` answers each frame with the channel that the previous frame selected and a fixed code for that channel, and records what the design sent. The test then reads nine serial lines with the first guide's receiver, and compares both directions.[^cocotb]

```python
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer

CLOCK_NS = 40  # one cycle of the 25 MHz clock
BIT_NS = 217 * CLOCK_NS  # one bit at 115200 baud
# The model's code for each channel
CODES = [0x5A7, 0x123, 0x456, 0x789, 0xABC, 0xDEF, 0x800, 0xFFF]


async def adc_model(dut, commands, replies):
    """Answer SPI frames as the MAX11125 does in manual mode with CHAN_ID on."""
    selected = None  # the channel that the last command selected
    while True:
        await FallingEdge(dut.adc_csn)
        reply = 0 if selected is None else selected << 12 | CODES[selected]
        command = 0
        for bit in range(15, -1, -1):
            await FallingEdge(dut.adc_sclk)  # the ADC updates its output
            dut.adc_miso.value = reply >> bit & 1
            await RisingEdge(dut.adc_sclk)  # the ADC reads its input
            command = command << 1 | int(dut.adc_mosi.value)
        commands.append(command)
        replies.append(reply)
        selected = command >> 7 & 0xF


async def read_line(dut):
    """Decode the serial line bit by bit, up to a line feed."""
    text = ""
    while not text.endswith("\n"):
        await FallingEdge(dut.ftdi_rxd)  # the start bit begins
        await Timer(BIT_NS + BIT_NS // 2, "ns")  # the middle of data bit 0
        byte = 0
        for bit in range(8):
            byte |= int(dut.ftdi_rxd.value) << bit
            await Timer(BIT_NS, "ns")
        text += chr(byte)
    return text


@cocotb.test()
async def sends_each_reply(dut):
    dut.adc_miso.value = 0
    Clock(dut.clk_25mhz, CLOCK_NS, "ns").start()
    commands, replies = [], []
    cocotb.start_soon(adc_model(dut, commands, replies))

    lines = [await read_line(dut) for _ in range(9)]

    # Each command selects manual scan and CHAN_ID, for channels 0 to 7 in turn.
    assert commands[:10] == [0x0804 | channel % 8 << 7 for channel in range(10)]
    # The design drops the first reply, then sends every reply as four hex digits.
    assert lines == [f"{reply:04X}\r\n" for reply in replies[1:10]]
    assert lines[:3] == ["05A7\r\n", "1123\r\n", "2456\r\n"]
    assert int(dut.led.value) == 0x5A
```

`sim/Makefile` is the first guide's. Run the test:

```bash
make -C sim
```

```text
** TEST                          STATUS  SIM TIME (ns)  REAL TIME (s)  RATIO (ns/s) **
** test_top.sends_each_reply      PASS    13024300.00           5.44    2393326.29  **
** TESTS=1 PASS=1 FAIL=0 SKIP=0           13024300.00           5.44    2392471.71  **
```

Then make the test fail. Change `"A"` to `"a"` in the design's `hex` function, and run the test again. It fails with an `AssertionError` that shows `4abc` against `4ABC`. Then change the letter back.

The model is the test's weak point: it's the agent's reading of the datasheet, the same reading that the design came from. Compare `adc_model` with the datasheet's external clock timing diagram yourself.[^datasheet]

### The waveform

Open `sim/sim_build/top.fst` as in the first guide, and add `adc_csn`, `adc_sclk`, `adc_mosi`, `adc_miso` and `reply`. In the second frame, `adc_mosi` carries `0x0884`, the command for channel 1, while `adc_miso` carries `0x05A7`, the model's reply for channel 0.

% SCREENSHOT: Surfer with adc_csn, adc_sclk, adc_mosi, adc_miso and reply, zoomed to the second SPI frame. All 16 SCLK cycles are visible, with reply ending at 05A7.

## Step 5: Build and load

Build the bitstream and load the board, with the cable in US1:

```bash
make prog
```

The design uses 195 of the 85F's 83,640 logic cells:

```text
Info: 	          TRELLIS_FF:     128/  83640     0%
Info: 	        TRELLIS_COMB:     195/  83640     0%
Info: Max frequency for clock '$glbnet$clk_25mhz$TRELLIS_IO_IN': 124.55 MHz (PASS at 25.00 MHz)
```

Turn the potentiometer. The LEDs show channel 0's top eight bits: all off at 0 V, all on at 3.3 V.

% PHOTO: the LEDs with the potentiometer near mid-travel, so some are lit. A short looping video of the LEDs following the potentiometer works better than a still.

Then open the serial port as in the first guide. Four-digit lines scroll past, one for each channel in turn. The lines that start with `0` are channel 0, and their last three digits follow the potentiometer. Nothing is wired to channels 1 to 7, so ignore their readings.

% SCREENSHOT: the serial terminal with a column of four-digit hex lines, taken from the real board.

Close the serial terminal before the next step, so the port is free.

## Step 6: Stream the readings to Nominal

The board sends a line whenever it has one, so the script's job is to read lines and forward them. The Nominal Python client's write stream fits that: the script calls `enqueue` for each reading, and the stream sends them in batches in the background.[^stream]

[instro](https://docs.nominal.io/instro/), Nominal's open-source library for test equipment, also publishes to a Nominal dataset. It's built around an instrument that the computer commands and reads, such as a DMM or a power supply, with a background daemon that reads at a fixed interval.[^instro][^instro-custom] Use it when the board joins a bench of such instruments, by wrapping the board in a custom `Instrument`.[^instro-custom] For one board that streams on its own, the client alone is less code.

Install the client and [pySerial](https://pyserial.readthedocs.io/):[^install]

```bash
pip install nominal pyserial
```

Save this as `stream_adc.py`. It creates a dataset, and a run that stays open so that a workbook can show the data live.[^quickstart] It converts each reading to volts with 1 LSB = 3.3 V / 4096, and writes it to a channel named `ain0` to `ain7`.[^datasheet]

```python
"""Stream the ULX3S's ADC readings to a Nominal dataset."""

import sys
from datetime import datetime, timezone

import serial
from nominal.core import NominalClient

VREF = 3.3  # volts: the ADC's reference is the board's 3.3 V supply


def readings(port):
    """Yield a channel number and a voltage for each line that the board sends."""
    with serial.Serial(port, 115200, timeout=1) as board:
        board.readline()  # the first line can be a partial one
        while True:
            line = board.readline().strip()
            if len(line) == 4:  # four hex digits: the channel, then the 12-bit code
                word = int(line, 16)
                yield word >> 12, (word & 0xFFF) * VREF / 4096


client = NominalClient.from_profile("default")
dataset = client.create_dataset("ULX3S ADC")
# A run with no end stays open, so its workbook can go live.
run = client.create_run("ULX3S ADC", start=datetime.now(timezone.utc), end=None)
run.add_dataset("default", dataset)
print(run.nominal_url)

try:
    with dataset.get_write_stream() as stream:
        for channel, volts in readings(sys.argv[1]):
            stream.enqueue(f"ain{channel}", datetime.now(timezone.utc), volts)
# Ctrl+C, or the board unplugged: leaving the with block sends what's left
except (KeyboardInterrupt, serial.SerialException):
    run.update(end=datetime.now(timezone.utc))
```

Run it with the board's serial port, such as `/dev/ttyUSB0` on Linux:

```bash
python3 stream_adc.py /dev/ttyUSB0
```

The script prints the run's URL. Open it, and click **NEW WORKBOOK**. Right-click the canvas and choose **Time series chart**. Click **+** in the chart's toolbar, select `ain0`, and click **ADD CHANNELS**. Then click **GO LIVE**.[^stream] Turn the potentiometer, and the line follows it.

% SCREENSHOT: a Nominal workbook, live, with a line chart of ain0 swinging between 0 V and 3.3 V as the potentiometer turns.

Press Ctrl+C to stop. The script sends what's left, and ends the run. It does the same if you unplug the board.

Each reading's timestamp is the time the computer read its line, which is later than the time the ADC sampled it, by the serial link's delay.

## Next steps

- Wire a sensor with a 0 V to 3.3 V output to another channel, and convert volts to the sensor's unit in the script.
- Have the board send a sample counter with each scan, and compute timestamps from the counter and the 100 Hz scan rate.
- Send readings faster. At 800 lines a second, the design sends 4,800 of the 11,520 bytes a second that a 115,200 baud line carries. Start frames more often, then raise the baud rate or send each reading as two bytes instead of six. The ADC converts up to a million samples a second.[^datasheet]
- Run a [checklist on the live data](https://docs.nominal.io/python/guides/checklists/streaming-checklists/), to alert when a reading leaves its limits.

## Further reading

- [MAX11120 to MAX11128 datasheet](https://github.com/emard/ulx3s/blob/master/doc/MAX11123.pdf): the scan modes, the internal clock modes and averaging.
- [Stream data](https://docs.nominal.io/python/guides/streaming/overview/) in the Nominal Python client's guides: batching, tags and delivery.
- [Telemetry ingestion](../telemetry-ingestion.md): how streamed and uploaded data reach a data store.
- [Bench bring-up](../test-and-measurement/bench-bringup.md): instro instruments that stream to Nominal.

## References

[^schematic]: ULX3S project, [schematics v3.1.7](https://github.com/emard/ulx3s/blob/master/doc/schematics_v317.pdf): sheet "analog" for U8, its reference and its inputs, and sheet "gpio" for header J2.

[^datasheet]: Maxim Integrated, [MAX11120 to MAX11128 datasheet](https://github.com/emard/ulx3s/blob/master/doc/MAX11123.pdf), the copy in the ULX3S repository: "3-Wire Serial Interface", figure 2a, "ADC Transfer Function", "Manual Mode", tables 1 to 3, the electrical characteristics for the SCLK range, and the ordering information for each part's resolution and channel count.

[^lpf]: [ulx3s_v20.lpf](https://github.com/emard/ulx3s/blob/master/doc/constraints/ulx3s_v20.lpf), the pin constraints for ULX3S v2.x.x and v3.0.x: the "ADC SPI" section, and the `gp` and `gn` 14 to 17 lines.

[^bom]: ULX3S project, [bill of materials](https://github.com/emard/ulx3s/blob/master/doc/ulx3s_bom.csv), U8.

[^readme]: ULX3S project, [README](https://github.com/emard/ulx3s/blob/master/README.md), features list.

[^manual]: ULX3S project, [ULX3S manual](https://github.com/emard/ulx3s/blob/master/doc/MANUAL.md): the GPIO connectors J1 and J2.

[^crio]: NI, [CompactRIO systems](https://www.ni.com/en/shop/compactrio.html): a real-time processor, an FPGA and I/O modules. Retrieved 2026-12-21.

[^redpitaya]: Red Pitaya, [board comparison table](https://redpitaya.readthedocs.io/en/latest/developerGuide/hardware/ORIG_GEN/compares/vs.html): each board's Zynq FPGA and its ADC. Retrieved 2026-12-21.

[^cocotb]: cocotb, [First steps](https://docs.cocotb.org/en/stable/first_steps.html): clocks, triggers and starting a coroutine alongside a test.

[^install]: Nominal, [Install](https://docs.nominal.io/python/guides/install/) in the Python client's guides. Retrieved 2026-12-18.

[^keys]: Nominal, [API keys setup](https://docs.nominal.io/quickstart/api-keys-setup/). Retrieved 2026-12-18.

[^stream]: Nominal, [Stream data](https://docs.nominal.io/python/guides/streaming/overview/) in the Python client's guides: `get_write_stream`, `enqueue`, batching, and viewing streamed data. Retrieved 2026-12-18.

[^quickstart]: Nominal, [Stream data to Nominal](https://docs.nominal.io/quickstart/stream-data/): a run with no end, added to a dataset under the ref name `default`. Retrieved 2026-12-18.

[^instro]: Nominal, [instro reference](https://docs.nominal.io/instro/ref/), and `NominalCorePublisher` in [instro](https://github.com/nominal-io/instro), version 1.23.0. Retrieved 2026-12-18.

[^instro-custom]: Nominal, [A custom Instrument](https://docs.nominal.io/instro/examples/custom/simple_temp_controller/) in instro's examples. Retrieved 2026-12-18.
