# Live instrument dashboard with Plotly Dash and instro

{.lead}
Plot a power supply and a DMM live in a browser

Set a power supply's voltage from a slider and plot its readings, and a DMM's, with Plotly Dash. instro's virtual drivers simulate both instruments, so the dashboard needs no hardware, and the same app runs on instro's SCPI simulators or on real instruments.

This guide is for test engineers who run bench scripts and want to see the data while a script runs. It builds on [Bench bring-up with instro](bench-bringup.md) and [Live monitoring and post-test review](../live-monitoring-vs-post-test-review.md).

Download {download}`instruments.py <live-dashboard-dash/instruments.py>` and {download}`app.py <live-dashboard-dash/app.py>` into one folder to run the dashboard.

**Requirements:** Python 3.11 or later, [Dash](https://dash.plotly.com) and [instro](https://instro.nominal.io):

```bash
pip install dash instro
```

```{figure} ../../assets/live-dashboard-dash/dashboard.png
:alt: A web page titled Bench dashboard, with a voltage slider above a chart of three traces. The power supply trace follows the dashed setpoint through steps to 8 V, 3 V and 6 V, but stays at 10 V while the setpoint is 12 V. The DMM trace is flat at 5 V.

The dashboard on the virtual instruments, after the setpoint steps through 8 V, 12 V, 3 V and 6 V.
```

## The bench

The bench is a power supply and a DMM. The power supply's output 1 drives a 10 Ω load, with a current limit of 1 A. The DMM measures a 5 V rail that a different supply holds, so its trace is a reference that doesn't move with the slider.

The dashboard plots three traces: the setpoint from the slider, the voltage the power supply measures at its output, and the DMM's reading. The setpoint and the measured voltage are separate traces because they can differ. At 1 A, the 10 Ω load drops 10 V, so above a 10 V setpoint the current limit holds the output at 10 V.

A Dash app is a Python script that serves a web page.[^dash-minimal] A callback is a function that Dash calls whenever an input component's property changes.[^dash-callbacks] A `dcc.Interval` component fires a callback periodically, so the page updates without anyone clicking.[^dash-interval]

instro's virtual drivers, such as `VirtualPSU` and `VirtualDMM`, simulate readings in your Python process, with no hardware and no server.[^instro-sim] The virtual instruments aren't wired together, so you set what each one measures, as in [Bench bring-up with instro](bench-bringup.md#the-bench).

## Connect the instruments

Keep the instrument code in its own module. The dashboard then doesn't depend on which kind of instrument it talks to, and `build_instruments()` is the one function that changes between a desk and a bench.

```{literalinclude} live-dashboard-dash/instruments.py
:language: python
:caption: instruments.py
```

An instro instrument wraps a driver, and `open()` connects to the instrument.[^instro-psu]

## Build the dashboard

The app connects the instruments once, when it starts. Its one callback runs every 500 ms. It applies the slider's setpoint, reads both instruments, and draws the chart from a buffer of the last 300 samples.

```{literalinclude} live-dashboard-dash/app.py
:language: python
:caption: app.py
```

`get_voltage()` and `read_dc_voltage()` each return a measurement, and `.latest` is its current value.[^instro-quickstart]

Three details matter:

- **`debug=False`.** Dash's debug mode reloads the app when its code changes. To do that, it runs the app's code twice when starting, once in a parent process and once in a child process.[^dash-devtools] Each process would connect to the instruments.
- **`State`, not `Input`, for the slider.** `State` passes a value to the callback without firing it.[^dash-callbacks] The interval fires the callback, so moving the slider doesn't cause an extra read.
- **`uirevision="live"`.** While `uirevision` keeps the same value, the chart keeps your zoom and pan when the callback returns a new figure.[^plotly-uirevision]

Run the app:

```bash
python app.py
```

Dash prints the address it serves on, `http://127.0.0.1:8050` unless you change it.[^dash-minimal] Open the address and move the slider. The power supply trace follows the setpoint up to 10 V, and the DMM trace stays at 5 V. Stop the app with Ctrl+C, which turns the output off and closes both instruments.

## Read the instruments in the background

The callback above waits for each instrument to answer, so the interval has to be longer than both reads together.

To keep slow reads out of the callback, use an instrument's background daemon. `start()` starts a daemon that reads the instrument at a fixed interval, and `get_channel()` returns the latest values it read.[^instro-using] Change `build_instruments()` to give each instrument an interval and start it:

```python
from instro.lib import BackgroundDaemonConfig

psu = InstroPSU(
    name="bench_psu",
    driver=psu_driver,
    num_channels=1,
    background_config=BackgroundDaemonConfig(interval=0.1),  # read every 100 ms
)
dmm = InstroDMM(
    name="bench_dmm",
    driver=dmm_driver,
    background_config=BackgroundDaemonConfig(interval=0.1),
)
psu.open()
dmm.open()
# A DMM's daemon needs to know what to measure before it starts.
dmm.set_measurement_function(MeasurementFunction.DC_VOLTAGE)
psu.start()
dmm.start()
```

In the callback, read the daemons' latest values. instro names each channel `<instrument name>.<channel>`:

```python
"psu": psu.get_channel("bench_psu.ch1.voltage").latest,
"dmm": dmm.get_channel("bench_dmm.dc_voltage").latest,
```

`close()` stops the daemon, so `shutdown()` doesn't change.[^instro-quickstart]

## Switch to simulated or real instruments

The Dash code doesn't change. Only `build_instruments()` does.

| Mode | Command | What it needs |
|---|---|---|
| Virtual | `python app.py` | Nothing else. |
| Simulated | `INSTRO_MODE=simulated python app.py` | instro's two SCPI simulators, each started in its own terminal. |
| Real instruments | Edit `build_instruments()` | The driver for each model, and each instrument's VISA address. |

instro's SCPI simulators are TCP servers, which the `SimulatedPSU` and `SimulatedDMM` drivers connect to. The simulated power supply listens on port 5025 and the simulated DMM on port 5026.[^instro-sim] Start them with the commands in `instruments.py`. The simulated power supply has its own loads, which you edit in its terminal, so the voltage where its current limit takes over differs from the virtual bench's. [SCPI commands cheat sheet, with Python examples](scpi-cheat-sheet.md) covers the commands.

For real instruments, replace the two drivers with the drivers for your models, as [Bench bring-up with instro](bench-bringup.md#the-bench) shows for a Keysight 34461A. instro's [supported instruments](https://instro.nominal.io/instruments/) lists the drivers.

## Record the same data

The dashboard keeps only its last 300 samples. To keep every reading for review, give each instrument a publisher. instro sends every command and measurement to the instrument's publishers.[^instro-quickstart] A `FilePublisher` writes them to a local file:[^instro-publishers]

```python
from instro.lib import FilePublisher

psu = InstroPSU(
    name="bench_psu",
    driver=psu_driver,
    num_channels=1,
    publishers=[FilePublisher(format="csv", directory="instro-data")],
)
```

A `NominalCorePublisher` streams them to a Nominal dataset instead.[^instro-publishers] [Bench bring-up with instro](bench-bringup.md#connect-the-bench-to-nominal) sets one up, with an asset, a dataset and a run. The dashboard and the publisher then get the same readings, so you watch the test live and review the recording afterward. [Live monitoring and post-test review](../live-monitoring-vs-post-test-review.md) explains how the two jobs differ.

A dashboard is for watching. It isn't an alarm system or a safety function, as [What needs a rated safety function](../live-monitoring-vs-post-test-review.md#what-needs-a-rated-safety-function) explains. Don't rely on it to protect a unit or a person.

## Questions

### How do I plot live instrument data in Python?

Read the instrument at a fixed interval, keep the last few hundred readings in a buffer, and redraw a chart from the buffer. With Plotly Dash, a `dcc.Interval` component fires a callback periodically.[^dash-interval] The callback reads the instruments and returns a new figure, which the browser draws.

### How do I run a Dash app without lab hardware?

Use instro's virtual drivers. `VirtualPSU` and `VirtualDMM` simulate readings in your Python process, with no hardware and no server.[^instro-sim] The same app runs on real instruments when you replace the drivers.

### Should I read instruments inside a Dash callback?

You can, when both reads together take less time than the interval. For slower instruments or a shorter interval, start each instrument's background daemon with `start()`, and read the latest values in the callback with `get_channel()`.[^instro-using]

### Why does my Dash app open the instruments twice?

Dash's debug mode runs the app's code twice when starting, once in a parent process and once in a child process that it reloads when the code changes.[^dash-devtools] Both run the module's code, so both connect to the instruments. Run the app with `debug=False`.

### How do I update a Dash chart without redrawing every point?

The callback in this guide returns the whole figure on every update, which suits a buffer of a few hundred points. To send only the new points, write to the graph's `extendData` property, which appends data to the traces the chart already has.[^dash-graph]

### Which instro instruments does the dashboard work with?

Any power supply and DMM that instro has a driver for. The dashboard uses instro's vendor-agnostic calls, such as `set_voltage`, `get_voltage` and `read_dc_voltage`, which are the same for every driver.[^instro-psu][^instro-dmm] instro's [supported instruments](https://instro.nominal.io/instruments/) lists the drivers.

## Further reading

- [Bench bring-up with instro](bench-bringup.md), which connects a power supply, a DMM and an electronic load to Nominal.
- [Live monitoring and post-test review](../live-monitoring-vs-post-test-review.md), on what a live display is for.
- [SCPI commands cheat sheet, with Python examples](scpi-cheat-sheet.md), on the commands behind the drivers.
- instro, [Quickstart](https://instro.nominal.io/quickstart/) and [Simulated instruments](https://instro.nominal.io/library/simulated-instruments/).
- Plotly, [Live updates](https://dash.plotly.com/live-updates), on `dcc.Interval` in a Dash app.

## References

[^dash-minimal]: Plotly, ["A Minimal Dash App"](https://dash.plotly.com/minimal-app). Retrieved 2026-12-10.
[^dash-callbacks]: Plotly, ["Part 2. Adding Interactivity"](https://dash.plotly.com/basic-callbacks), "Dash App With State". Retrieved 2026-12-10.
[^dash-interval]: Plotly, ["Interval"](https://dash.plotly.com/dash-core-components/interval). Retrieved 2026-12-10.
[^dash-devtools]: Plotly, ["Dash Dev Tools"](https://dash.plotly.com/devtools). Retrieved 2026-12-10.
[^dash-graph]: Plotly, ["Graph"](https://dash.plotly.com/dash-core-components/graph), "Graph Properties". Retrieved 2026-12-10.
[^plotly-uirevision]: Plotly, ["plotly.graph_objects.Layout"](https://plotly.com/python-api-reference/generated/plotly.graph_objects.Layout.html), `uirevision`. Retrieved 2026-12-10.
[^instro-quickstart]: Nominal, instro documentation, ["Quickstart"](https://instro.nominal.io/quickstart/). Retrieved 2026-12-10.
[^instro-using]: Nominal, instro documentation, ["Using instro"](https://instro.nominal.io/using-instro/), "Two ways to get data". Retrieved 2026-12-10.
[^instro-sim]: Nominal, instro documentation, ["Simulated Instruments"](https://instro.nominal.io/library/simulated-instruments/). Retrieved 2026-12-10.
[^instro-psu]: Nominal, instro documentation, ["Control a Power Supply with Python"](https://instro.nominal.io/psu/). Retrieved 2026-12-10.
[^instro-dmm]: Nominal, instro documentation, ["Control a Digital Multimeter with Python"](https://instro.nominal.io/dmm/). Retrieved 2026-12-10.
[^instro-publishers]: Nominal, instro documentation, ["Publishers"](https://instro.nominal.io/library/publishers/). Retrieved 2026-12-10.
