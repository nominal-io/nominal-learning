# Counting on LEDs: three lines of Verilog

{.lead}
Three lines of Verilog make an FPGA board count in binary on its eight LEDs. This guide takes them one line at a time, then tests and builds them.

The lines come from the design in ["Hello, world" on an FPGA](fpga-hello-world.md), for a ULX3S board with a 25 MHz clock. That guide had an AI agent write them. This one explains what they say.

```verilog
reg [26:0] counter = 0;
always @(posedge clk_25mhz) counter <= counter + 1;
assign led = counter[26:19];
```

Verilog doesn't describe steps for a processor to run. It describes a circuit, and the FPGA becomes that circuit.

```{youtube-short} 8ymCoQ12Mxg
:title: Counting LEDs with an FPGA, explained
:length: 2:04
:uploaded: 2026-12-21T16:58:49-08:00
:description: Three lines of Verilog make the eight LEDs on a ULX3S board count in binary, read one line at a time.
```

## Line 1: a row of 27 switches

```verilog
reg [26:0] counter = 0;
```

This line makes a counter. Picture a row of 27 light switches. Each one is off or on, written 0 or 1, and together they hold one number.

Each switch is one bit. `[26:0]` numbers the bits from 26 on the left down to 0 on the right, which makes 27. `= 0` starts them all at off.

On the chip, each bit is stored in a flip-flop, a part that holds one bit and changes it only on a clock edge.[^flipflop] The build at the end of this guide reports 27 of them.

The row is a number in binary. The switch on the far right is worth 1, and each switch to the left is worth twice the one before it: 2, 4, 8 and so on.[^numeration] The number is the sum of the switches that are on.

| Switches | Sum | Number |
|---|---|---|
| `0001` | 1 | 1 |
| `0010` | 2 | 2 |
| `0011` | 2 + 1 | 3 |
| `0100` | 4 | 4 |
| `1000` | 8 | 8 |

## Line 2: add one on every tick

```verilog
always @(posedge clk_25mhz) counter <= counter + 1;
```

This line says when the number changes. `clk_25mhz` is the board's clock. It doesn't tell the time. It is a wire that switches between off and on 25 million times a second, so one tick follows the last after 40 billionths of a second.

`always @(posedge clk_25mhz)` means "every time the clock goes from off to on".[^always] `counter <= counter + 1` means "replace the number with the number plus one". `<=` is the assignment to use in a block that runs on a clock.[^always]

Adding one works like the mileage counter in a car, with two digits in place of ten. The right-hand switch flips on every tick. When it goes from on back to off, it carries into the next switch, which flips too.

| Tick | Bit 2 | Bit 1 | Bit 0 |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 1 | 0 | 0 | 1 |
| 2 | 0 | 1 | 0 |
| 3 | 0 | 1 | 1 |
| 4 | 1 | 0 | 0 |
| 5 | 1 | 0 | 1 |
| 6 | 1 | 1 | 0 |
| 7 | 1 | 1 | 1 |

Read down each column. Bit 0 flips on every tick, bit 1 on every second tick, and bit 2 on every fourth. Each bit flips half as often as the one to its right.[^counters]

After the last row, all three bits are on. One more tick turns them all off, and the count starts again. The 27-bit counter does the same after 2<sup>27</sup> ticks, which is 134,217,728 ticks or 5.4 seconds.

## Line 3: eight switches, eight lights

```verilog
assign led = counter[26:19];
```

This line connects eight of the switches to the board's eight LEDs. `counter[26:19]` picks bits 26 down to 19, the eight on the left. `assign` is a permanent connection: whenever those bits change, the LEDs follow.[^assign]

The eight on the left are the eight slowest. Bit 0 flips 25 million times a second, and each bit to its left flips half as often, so bit 19 flips about 48 times a second and bit 26 once every 2.7 seconds.

| LED | Counter bit | Flips every | Off and on again every |
|---|---|---:|---:|
| `led[0]` | 19 | 0.021 s | 0.042 s |
| `led[1]` | 20 | 0.042 s | 0.084 s |
| `led[2]` | 21 | 0.084 s | 0.168 s |
| `led[3]` | 22 | 0.168 s | 0.336 s |
| `led[4]` | 23 | 0.336 s | 0.671 s |
| `led[5]` | 24 | 0.671 s | 1.342 s |
| `led[6]` | 25 | 1.342 s | 2.684 s |
| `led[7]` | 26 | 2.684 s | 5.369 s |

Each time is a power of two, divided by the clock's 25 million ticks a second. `led[0]` flips every 2<sup>19</sup> ticks.

The faster bits would be no use on a light. A light that flickers fast enough appears steady, and that point is usually taken as between 48 and 60 times a second.[^flicker] Bit 17 goes off and on 95 times a second, and every bit to its right is faster. `led[0]`, at 24 times a second, is below that range and shows as a flicker. `led[4]` to `led[7]` are slow enough to read as a count.

## Test it

The three lines need a module around them, which names the wires that enter and leave. Save this as `top.v` in a new folder:

```verilog
module top (
    input  wire       clk_25mhz,
    output wire [7:0] led
);
    reg [26:0] counter = 0;
    always @(posedge clk_25mhz) counter <= counter + 1;
    assign led = counter[26:19];
endmodule
```

A test checks the table above in a simulator, before anything reaches the board. This one, in `sim/test_top.py`, runs the clock and checks that the number on the LEDs goes up by one every 2<sup>19</sup> ticks, and not a tick sooner:

```python
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge

TICKS_PER_STEP = 2**19  # clock ticks between changes of the LED number


@cocotb.test()
async def leds_count(dut):
    Clock(dut.clk_25mhz, 40, "ns").start()  # the 25 MHz clock: one tick every 40 ns
    await FallingEdge(dut.clk_25mhz)

    for expected in range(4):
        assert int(dut.led.value) == expected
        await ClockCycles(dut.clk_25mhz, TICKS_PER_STEP - 1)
        assert int(dut.led.value) == expected  # one tick before the step
        await ClockCycles(dut.clk_25mhz, 1)
```

`sim/Makefile` is the one from ["Hello, world" on an FPGA](fpga-hello-world.md#the-test), without its `WAVES = 1` line. Run the test with the tools from that guide's step 1 on the path:

```bash
make -C sim
```

The test simulates 2,097,152 ticks, which took 41 seconds on a laptop:

```text
** TEST                          STATUS  SIM TIME (ns)  REAL TIME (s)  RATIO (ns/s) **
** test_top.leds_count            PASS    83886080.00          41.26    2032918.82  **
** TESTS=1 PASS=1 FAIL=0 SKIP=0           83886080.00          41.27    2032818.28  **
```

`SIM TIME` is 83.9 ms of the design's time: four steps of `led[0]`, 21 ms each.

## Build it

Download the board's pin file into the folder, then run the three build tools:

```bash
curl -LO https://raw.githubusercontent.com/emard/ulx3s/master/doc/constraints/ulx3s_v20.lpf
yosys -p "synth_ecp5 -top top -json top.json" top.v
nextpnr-ecp5 --85k --package CABGA381 --json top.json --lpf ulx3s_v20.lpf --textcfg top.config
ecppack top.config top.bit
```

The pin file says which pin of the chip each name is on: `clk_25mhz` is the clock, and `led[0]` to `led[7]` are the LEDs.[^lpf] The second tool reports what the design uses, out of what the chip has:

```text
Info: 	          TRELLIS_IO:       9/    205     4%
Info: 	          TRELLIS_FF:      27/  83640     0%
Info: 	        TRELLIS_COMB:      33/  83640     0%
Info: Max frequency for clock '$glbnet$clk_25mhz$TRELLIS_IO_IN': 286.04 MHz (PASS at 25.00 MHz)
```

| Line | Used | What it is |
|---|---:|---|
| `TRELLIS_IO` | 9 | Pins: the clock and eight LEDs |
| `TRELLIS_FF` | 27 | Flip-flops: the 27 switches of line 1 |
| `TRELLIS_COMB` | 33 | Logic blocks: the adding of line 2 |

Line 3 adds no flip-flops or logic blocks. It is only wires.

[The open-source FPGA stack](fpga-open-source-stack.md) explains each tool and the rest of this report. To load `top.bit` onto the board, follow [step 6 of "Hello, world" on an FPGA](fpga-hello-world.md#step-6-load-the-board) with `openFPGALoader -b ulx3s top.bit`.

% PHOTO: the eight user LEDs mid-count, close enough to tell lit from unlit. A short looping video shows the count better than a still.

## Change it

Each of these changes one number. Predict what the LEDs do, then test and build.

- `counter[23:16]` picks bits that are eight times faster. `led[7]` goes off and on every 0.67 seconds.
- `counter + 2` skips every other number, so every LED runs twice as fast.
- `reg [29:0] counter` with `counter[29:22]` makes the count eight times slower. `led[7]` takes 43 seconds.

## Further reading

- ["Hello, world" on an FPGA](fpga-hello-world.md): the whole design these lines come from, and how to install the tools and load the board.
- [The open-source FPGA stack](fpga-open-source-stack.md): what Yosys, nextpnr and the other tools do with these lines.
- [Logic gates and Boolean algebra](logic-gates.md): the gates behind the adding, and the latch behind a flip-flop.
- Kuphaldt, [Numeration systems](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_1.html) and [Sequential circuits](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_11.html), *Lessons In Electric Circuits*, Volume IV: binary numbers and counters.

## References

[^flipflop]: Kuphaldt, *Lessons In Electric Circuits*, Vol. IV, ["Multivibrators"](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_10.html), "Edge-triggered latches: Flip-Flops". Retrieved 2026-12-12.

[^numeration]: Kuphaldt, *Lessons In Electric Circuits*, Vol. IV, ["Numeration systems"](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_1.html), "Systems of numeration": each place's weight is twice the one before it. Retrieved 2026-12-21.

[^always]: ChipVerify, [Verilog always block](https://www.chipverify.com/verilog/verilog-always-block): statements run at every positive edge of the clock, and nonblocking assignments belong in clocked blocks. Retrieved 2026-12-21.

[^counters]: Kuphaldt, *Lessons In Electric Circuits*, Vol. IV, ["Sequential circuits"](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_11.html), "Binary count sequence": each bit toggles at half the frequency of the one before it. Retrieved 2026-12-21.

[^assign]: ChipVerify, [Verilog assign statement](https://www.chipverify.com/verilog/verilog-assign-statement): continuous assignments are always active, and update when the right-hand side changes. Retrieved 2026-12-21.

[^flicker]: Wikipedia, [Flicker fusion threshold](https://en.wikipedia.org/wiki/Flicker_fusion_threshold): the lowest frequency at which a flickering light appears steady, usually taken as between 48 and 60 Hz. Retrieved 2026-12-21.

[^lpf]: [ulx3s_v20.lpf](https://github.com/emard/ulx3s/blob/master/doc/constraints/ulx3s_v20.lpf), the pin constraints for ULX3S v2.x.x and v3.0.x.
