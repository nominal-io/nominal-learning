# Live instrument dashboard with Plotly Dash and instro

{.lead}
Build a front panel for a power supply and a DMM in a browser

Set a power supply's voltage, its current limit and its load with knobs, and watch the supply's readings and a DMM's on displays and a live chart, with Plotly Dash and Dash DAQ. instro's virtual drivers simulate both instruments, so the panel needs no hardware, and the same app runs on instro's SCPI simulators or on real instruments.

Try the panel here. Turn the voltage knob up past 10 V, and watch the supply stop following its setpoint:

<iframe src="panel/" title="The bench panel: a chart, three displays, an output button, and knobs for voltage, current limit and load" loading="lazy" style="width: 100%; height: 640px; border: 0; border-radius: 10px;"></iframe>

The panel above runs in your browser, without a server, and you can [open it in its own tab](panel/){.external}. [Run the panel without a server](#run-the-panel-without-a-server) explains how it differs from the Dash app that this guide builds.

This guide is for test engineers who run bench scripts and want to see the data while a script runs. It builds on [Bench bring-up with instro](bench-bringup.md) and [Live monitoring and post-test review](../live-monitoring-vs-post-test-review.md).

To run the panel, download {download}`instruments.py <live-dashboard-dash/instruments.py>` and {download}`app.py <live-dashboard-dash/app.py>` into one folder, and {download}`panel.css <live-dashboard-dash/assets/panel.css>` and {download}`panel.js <live-dashboard-dash/assets/panel.js>` into a folder named `assets` inside it.

**Requirements:** Python 3.11 or later, [Dash](https://dash.plotly.com), [Dash DAQ](https://dash.plotly.com/dash-daq) and [instro](https://instro.nominal.io):

```bash
pip install dash dash_daq instro
```

## The bench

The bench is a power supply and a DMM. The power supply's output 1 drives a load, which starts at 10 Ω, and its current limit starts at 1 A. The DMM measures a 5 V rail that a different supply holds, so its reading doesn't move with the knobs.

A bench supply holds its setpoint voltage as long as the load draws less than the current limit. That is constant voltage (CV). When the load would draw more, the supply holds the current at the limit and lowers its voltage to do so. That is constant current (CC).[^bk-cvcc] By Ohm's law, the voltage is then the limit times the load's resistance. With a 1 A limit, the 10 Ω load drops 10 V, so above a 10 V setpoint the output stays at 10 V.

The chart has two plots, so that both sides of that rule show. The upper one plots the setpoint, the voltage the supply measures at its output, and the DMM's reading. The lower one plots the supply's current and its limit. The lamps show which of the two the supply is holding.

A Dash app is a Python script that serves a web page.[^dash-minimal] A callback is a function that Dash calls whenever an input component's property changes.[^dash-callbacks] A `dcc.Interval` component fires a callback periodically, so the page updates without anyone clicking.[^dash-interval] Dash DAQ adds the controls of an instrument's front panel, such as knobs, seven-segment displays and indicator lamps.[^dash-daq]

instro's virtual drivers, such as `VirtualPSU` and `VirtualDMM`, simulate readings in your Python process, with no hardware and no server.[^instro-sim] The virtual instruments aren't wired together, so you set what each one measures, as in [Bench bring-up with instro](bench-bringup.md#the-bench).

## Connect the instruments

Keep the instrument code in its own module. The panel then doesn't depend on which kind of instrument it talks to, and `build_instruments()` is the one function that changes between a desk and a bench.

```{literalinclude} live-dashboard-dash/instruments.py
:language: python
:caption: instruments.py
```

An instro instrument wraps a driver, and `open()` connects to the instrument.[^instro-psu] The third value that `build_instruments()` returns sets the virtual supply's load. A real load isn't the supply's to set, so in the other modes it's `None`, and the panel disables its load knob.

## Build the panel

The app connects the instruments once, when it starts. Its main callback, `update()`, runs every 500 ms. It sends the settings that changed on the panel, reads both instruments, and updates the displays, the lamps and the chart. The chart draws a buffer of the last 120 samples, which is one minute.

```{literalinclude} live-dashboard-dash/app.py
:language: python
:caption: app.py
```

`get_voltage()`, `get_current()` and `read_dc_voltage()` each return a measurement, and `.latest` is its current value.[^instro-quickstart]

Three details matter:

- **`debug=False`.** Dash's debug mode reloads the app when its code changes. To do that, it runs the app's code twice when starting, once in a parent process and once in a child process.[^dash-devtools] Each process would connect to the instruments.
- **`State`, not `Input`, for the controls.** `State` passes a value to the callback without firing it.[^dash-callbacks] The interval fires the callback, so turning a knob doesn't cause an extra read, and one callback at a time talks to the instruments.
- **`uirevision="live"`.** While `uirevision` keeps the same value, the chart keeps your zoom and pan when the callback returns a new figure.[^plotly-uirevision]

Run the app:

```bash
python app.py
```

Dash prints the address it serves on, `http://127.0.0.1:8050` unless you change it.[^dash-minimal] Open the address.

```{figure} ../../assets/live-dashboard-dash/dashboard.png
:alt: An off-white panel in a browser. Its chart has two plots. In the upper one, the supply's voltage follows a dotted setpoint, except while the setpoint is 12 V, where the supply stays lower. In the lower one, the supply's current runs along a dotted limit during the same time. Beside the chart, three displays show the supply's volts and amps and the DMM's volts. Below are an orange output button, knobs for voltage, current limit and load, each above a display, and three lamps, of which CV is lit.

The Dash app on the virtual instruments. While the setpoint is 12 V, the supply's current runs along its limit, and its voltage follows the limit and the load, not the setpoint.
```

Try each control:

1. Turn the voltage knob up past 10 V. The supply's voltage follows the setpoint to 10 V and stops there. In the lower plot, its current reaches the 1 A limit, and the CC lamp lights.
2. Leave the voltage there, and turn the current limit down to 0.5 A. The voltage falls to 5 V: the limit times the 10 Ω load.
3. Turn the load up to 20 Ω. The voltage rises to 10 V, because the same 0.5 A now drops more across the load.
4. Turn the voltage down to 6 V. The load draws 0.3 A, which is under the limit, so the supply holds its setpoint again and the CV lamp lights.
5. Press the output button. The off lamp lights, and the chart and the meters go dark.

Stop the app with Ctrl+C, which turns the output off and closes both instruments.

## Style the panel

Dash serves every file in a folder named `assets` in the app's folder, and loads its CSS and JavaScript files into the page.[^dash-assets] The panel's look is in {download}`panel.css <live-dashboard-dash/assets/panel.css>`. `app.py` only gives each part a class name, and sets the colors of the chart and the displays, which Plotly and Dash DAQ draw.

The stylesheet lays the panel out as a CSS grid: the chart beside the meters, above one row of controls. Below 980 px wide, the meters move under the chart, and the output button and the lamps move under the knobs.

Dash DAQ 0.6.0 gives its widgets class names such as `daq-knob--light`, and draws a knob as an SVG whose parts have the classes `base`, `indent`, `track` and `tick`. A stylesheet can restyle the widgets through those names. These rules turn the knobs into flat caps with a dot:

```{literalinclude} live-dashboard-dash/assets/panel.css
:language: css
:start-at: /* Knobs
:end-before: /* The output button
```

### Show that the output is off

With the output off, the supply reads 0 V and 0 A, which looks the same as a fault. So the panel shows the state three ways: the off lamp lights, the output button turns gray, and the chart and the three meters go dark.

A second callback, `show_output()`, does this. It runs when the button changes, and only sets a class on the panel, so it never talks to the instruments. The stylesheet does the rest with transitions:

```{literalinclude} live-dashboard-dash/assets/panel.css
:language: css
:start-at: .screen {
:end-before: .meters [class*="daq-leddisplay"] svg {
```

### Add sound

{download}`panel.js <live-dashboard-dash/assets/panel.js>` gives the controls sounds: a tick for each step of a knob, and a click for the output button. It makes them with the Web Audio API from short bursts of filtered noise, so the app has no sound files.[^mdn-webaudio] **sound on** in the panel's header turns them off.

## Run the panel without a server

A Dash app needs its Python server, because its callbacks are Python functions.[^dash-callbacks] That suits a bench, where the server is also what talks to the instruments. It is more than a demo needs. The panel at the top of this page is a second version, which is only a web page: {download}`index.html <live-dashboard-dash/browser/index.html>`, {download}`bench.js <live-dashboard-dash/browser/bench.js>` and {download}`widgets.css <live-dashboard-dash/browser/widgets.css>`, beside the Dash app's `panel.css` and `panel.js`. Any static site can host it.

The two versions share what the reader sees and hears, and differ in where the readings come from:

| | Dash app | Web page |
|---|---|---|
| Instruments | instro's drivers, in Python | A simulation, in `bench.js` |
| Every 500 ms | The `update()` callback | A timer that calls `update()` in `bench.js` |
| Widgets | Dash DAQ | `bench.js`, with Dash DAQ's markup and class names |
| Chart | A Plotly figure, from `draw_chart()` | [Plotly.js](https://plotly.com/javascript/), with the same traces and layout |
| Look and sounds | `panel.css` and `panel.js` | The same two files |

`bench.js` simulates the supply with the rule from [The bench](#the-bench), which is the rule that instro's virtual supply follows:

```{literalinclude} live-dashboard-dash/browser/bench.js
:language: javascript
:start-at: function operatingPoint
:end-before: // A reading with
```

Because `bench.js` draws its widgets with the markup and the class names that Dash DAQ 0.6.0 renders, the stylesheet and the sound script work on both versions unchanged. `widgets.css` adds only the shapes that Dash DAQ's own styles give its widgets.

The web page can't become a real bench's panel: a page in a browser can't open a VISA connection to an instrument. To move from the demo to hardware, use the Dash app, and replace its drivers as [Switch to simulated or real instruments](#switch-to-simulated-or-real-instruments) describes.

## Read the instruments in the background

The callback above waits for each instrument to answer, so the interval has to be longer than all its reads together.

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
psu_volts = psu.get_channel("bench_psu.ch1.voltage").latest
psu_amps = psu.get_channel("bench_psu.ch1.current").latest
dmm_volts = dmm.get_channel("bench_dmm.dc_voltage").latest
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

The panel keeps only its last 120 samples. To keep every reading for review, give each instrument a publisher. instro sends every command and measurement to the instrument's publishers.[^instro-quickstart] A `FilePublisher` writes them to a local file:[^instro-publishers]

```python
from instro.lib import FilePublisher

psu = InstroPSU(
    name="bench_psu",
    driver=psu_driver,
    num_channels=1,
    publishers=[FilePublisher(format="csv", directory="instro-data")],
)
```

A `NominalCorePublisher` streams them to a Nominal dataset instead.[^instro-publishers] [Bench bring-up with instro](bench-bringup.md#connect-the-bench-to-nominal) sets one up, with an asset, a dataset and a run. The panel and the publisher then get the same readings, so you watch the test live and review the recording afterward. [Live monitoring and post-test review](../live-monitoring-vs-post-test-review.md) explains how the two jobs differ.

A panel like this one is for watching. It isn't an alarm system or a safety function, as [What needs a rated safety function](../live-monitoring-vs-post-test-review.md#what-needs-a-rated-safety-function) explains. Don't rely on it to protect a unit or a person.

## Questions

### How do I plot live instrument data in Python?

Read the instrument at a fixed interval, keep the last few hundred readings in a buffer, and redraw a chart from the buffer. With Plotly Dash, a `dcc.Interval` component fires a callback periodically.[^dash-interval] The callback reads the instruments and returns a new figure, which the browser draws.

### How do I make a Dash app look like an instrument's front panel?

Use Dash DAQ for the controls: it has knobs, seven-segment displays, indicator lamps and a power button.[^dash-daq] Then style the page with a CSS file in the app's `assets` folder, which Dash loads into the page.[^dash-assets]

### Can I host a Dash app on a static site?

No. A Dash app's callbacks are Python functions, so it needs a server that runs Python.[^dash-callbacks] For a demo that reads no real instruments, you can rebuild the page in JavaScript, as [Run the panel without a server](#run-the-panel-without-a-server) does, and host that.

### What do CV and CC mean on a power supply?

Constant voltage (CV) and constant current (CC). In CV, the supply holds its setpoint voltage and the load sets the current. When the load would draw more than the current limit, the supply changes to CC: it holds the current at the limit, and the voltage falls below the setpoint.[^bk-cvcc]

### How do I run a Dash app without lab hardware?

Use instro's virtual drivers. `VirtualPSU` and `VirtualDMM` simulate readings in your Python process, with no hardware and no server.[^instro-sim] The same app runs on real instruments when you replace the drivers.

### Should I read instruments inside a Dash callback?

You can, when the reads together take less time than the interval. For slower instruments or a shorter interval, start each instrument's background daemon with `start()`, and read the latest values in the callback with `get_channel()`.[^instro-using]

### Why does my Dash app open the instruments twice?

Dash's debug mode runs the app's code twice when starting, once in a parent process and once in a child process that it reloads when the code changes.[^dash-devtools] Both run the module's code, so both connect to the instruments. Run the app with `debug=False`.

### How do I update a Dash chart without redrawing every point?

The callback in this guide returns the whole figure on every update, which suits a buffer of about a hundred points. To send only the new points, write to the graph's `extendData` property, which appends data to the traces the chart already has.[^dash-graph]

### Which instro instruments does the panel work with?

Any power supply and DMM that instro has a driver for. The panel uses instro's vendor-agnostic calls, such as `set_voltage`, `get_voltage` and `read_dc_voltage`, which are the same for every driver.[^instro-psu][^instro-dmm] instro's [supported instruments](https://instro.nominal.io/instruments/) lists the drivers.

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
[^dash-daq]: Plotly, ["Dash DAQ"](https://dash.plotly.com/dash-daq), and its pages for ["Knob"](https://dash.plotly.com/dash-daq/knob), ["LEDDisplay"](https://dash.plotly.com/dash-daq/leddisplay), ["Indicator"](https://dash.plotly.com/dash-daq/indicator) and ["PowerButton"](https://dash.plotly.com/dash-daq/powerbutton). Retrieved 2026-12-10.
[^dash-assets]: Plotly, ["Adding CSS & JS and Overriding the Page-Load Template"](https://dash.plotly.com/external-resources). Retrieved 2026-12-10.
[^dash-graph]: Plotly, ["Graph"](https://dash.plotly.com/dash-core-components/graph), "Graph Properties". Retrieved 2026-12-10.
[^plotly-uirevision]: Plotly, ["plotly.graph_objects.Layout"](https://plotly.com/python-api-reference/generated/plotly.graph_objects.Layout.html), `uirevision`. Retrieved 2026-12-10.
[^bk-cvcc]: B&K Precision, ["Understanding Constant Voltage (CV) and Constant Current (CC) Modes in Regulated Power Supplies"](https://www.bkprecision.com/knowledge/technical-notes/163/understanding-constant-voltage-cv-and-constant-current-cc-modes-in-regulated-power-supplies), 2025-06-05. Retrieved 2026-12-10.
[^mdn-webaudio]: MDN Web Docs, ["Web Audio API"](https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API). Retrieved 2026-12-10.
[^instro-quickstart]: Nominal, instro documentation, ["Quickstart"](https://instro.nominal.io/quickstart/). Retrieved 2026-12-10.
[^instro-using]: Nominal, instro documentation, ["Using instro"](https://instro.nominal.io/using-instro/), "Two ways to get data". Retrieved 2026-12-10.
[^instro-sim]: Nominal, instro documentation, ["Simulated Instruments"](https://instro.nominal.io/library/simulated-instruments/). Retrieved 2026-12-10.
[^instro-psu]: Nominal, instro documentation, ["Control a Power Supply with Python"](https://instro.nominal.io/psu/). Retrieved 2026-12-10.
[^instro-dmm]: Nominal, instro documentation, ["Control a Digital Multimeter with Python"](https://instro.nominal.io/dmm/). Retrieved 2026-12-10.
[^instro-publishers]: Nominal, instro documentation, ["Publishers"](https://instro.nominal.io/library/publishers/). Retrieved 2026-12-10.
