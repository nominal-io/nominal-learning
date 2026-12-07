---
icon: cpu
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 4. Instrument drivers: PyMeasure and QCoDeS
{.lead}
An instrument driver is a Python object that stands for one instrument: its attributes and methods hide the command strings, so that a script reads `dmm.voltage_range = 10` instead of formatting and sending `VOLT:RANG 10`. [PyMeasure](https://pymeasure.readthedocs.io) and [QCoDeS](https://microsoft.github.io/Qcodes/) are two open-source Python collections of such drivers, and each defines its own model for writing one.

{download}`This page as a notebook <instrument-drivers.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code runs on simulated transports and requires no instrument.

## Overview

A {gloss}`driver` for an instrument is the software layer that translates between a program's variables and the instrument's commands.[^wiki-driver] Its purpose is hardware abstraction: a standardized interface that makes higher-level code independent of the specific hardware.[^wiki-driver] Below the driver is a transport, such as a [serial port](serial-ports-pyserial.md) or a [VISA](visa-and-pyvisa.md) session, which moves strings and bytes. Above it is the experiment, which uses quantities such as a source voltage or a lock-in time constant. The driver holds the mapping between the two: the command syntax of one model, the units, the allowed values and the quirks, such as an instrument that expects an index where the script holds a physical value.[^pm-properties]

```{figure} images/420-Lock-in-Amplifier.jpg
:alt: A gray bench instrument with a black front panel labelled 420 Dual Phase Lock-in Amplifier, with an input sensitivity switch, output time constant and offset controls, a reference phase shift control, an analog meter and a power switch
:width: 85%

A lock-in amplifier extracts a signal of known frequency from a noisy background.[^wiki-lockin] The pictured Scitec 420 is one model. PyMeasure and QCoDeS both include drivers for lock-in amplifiers such as the Stanford Research Systems SR830.[^instro-db] Photo by Drjohn100, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File%3A420_Lock-in_Amplifier.jpg).
```

PyMeasure models a quantity as a Python property and a connection as an adapter object. QCoDeS models a quantity as a `Parameter` object with its own state and metadata, and gathers the instruments of an experiment into a station.

```{raw} html
<svg viewBox="0 0 900 330" role="img" aria-label="Layers of a driver in each framework. PyMeasure: script, Instrument subclass with control, measurement and setting properties, an adapter (VISA, serial, Prologix or protocol test adapter), the instrument. QCoDeS: script, Instrument subclass with parameters, the connection or custom ask_raw and write_raw (VISA, DLL, dummy), the instrument" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="drv-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <text x="215" y="24" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">PyMeasure</text>
  <text x="675" y="24" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">QCoDeS</text>
  <!-- PyMeasure column -->
  <rect x="55" y="40" width="320" height="44" rx="8"/>
  <text x="215" y="67" text-anchor="middle" fill="currentColor" stroke="none">script: dmm.voltage_range = 10</text>
  <path d="M215 84V104" marker-end="url(#drv-arrow)"/>
  <rect x="55" y="108" width="320" height="64" rx="8" stroke-width="3"/>
  <text x="215" y="134" text-anchor="middle" fill="currentColor" stroke="none">Instrument subclass</text>
  <text x="215" y="155" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">control, measurement, setting properties</text>
  <path d="M215 172V192" marker-end="url(#drv-arrow)"/>
  <rect x="55" y="196" width="320" height="64" rx="8"/>
  <text x="215" y="222" text-anchor="middle" fill="currentColor" stroke="none">Adapter</text>
  <text x="215" y="243" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">VISA, serial, Prologix, protocol (tests)</text>
  <path d="M215 260V280" marker-end="url(#drv-arrow)"/>
  <rect x="55" y="284" width="320" height="38" rx="8" stroke-dasharray="6 5"/>
  <text x="215" y="309" text-anchor="middle" fill="currentColor" stroke="none">instrument: "VOLT:RANG 10"</text>
  <!-- QCoDeS column -->
  <rect x="515" y="40" width="320" height="44" rx="8"/>
  <text x="675" y="67" text-anchor="middle" fill="currentColor" stroke="none">script: dmm.voltage_range(10)</text>
  <path d="M675 84V104" marker-end="url(#drv-arrow)"/>
  <rect x="515" y="108" width="320" height="64" rx="8" stroke-width="3"/>
  <text x="675" y="134" text-anchor="middle" fill="currentColor" stroke="none">Instrument subclass</text>
  <text x="675" y="155" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">Parameters added with add_parameter</text>
  <path d="M675 172V192" marker-end="url(#drv-arrow)"/>
  <rect x="515" y="196" width="320" height="64" rx="8"/>
  <text x="675" y="222" text-anchor="middle" fill="currentColor" stroke="none">write and ask</text>
  <text x="675" y="243" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">VISA session, DLL, in-memory dummy</text>
  <path d="M675 260V280" marker-end="url(#drv-arrow)"/>
  <rect x="515" y="284" width="320" height="38" rx="8" stroke-dasharray="6 5"/>
  <text x="675" y="309" text-anchor="middle" fill="currentColor" stroke="none">instrument: "VOLT:RANG 10"</text>
</svg>
```
## PyMeasure: properties and adapters

A PyMeasure driver subclasses `Instrument`, which takes an adapter and a name. The adapter handles the communication and the driver holds the command syntax, so one driver runs over different connections.[^pm-adapters] A resource string such as `"GPIB::4"` builds a `VISAAdapter`, the default, based on [PyVISA](visa-and-pyvisa.md). The other documented adapters are `SerialAdapter`, `PrologixAdapter` (a GPIB controller on a serial port) and the test adapters `ProtocolAdapter` and `FakeAdapter`.[^pm-connecting][^pm-adapters] Leaving a `with` block calls the instrument's `shutdown` method, which puts the system into a safe state.[^pm-connecting]

The documentation names Python properties as the preferred way to handle variables that are read or set. Three factory functions create them:[^pm-properties]

- `Instrument.measurement(get_command, docs)` creates a read-only property that sends a query.
- `Instrument.control(get_command, set_command, docs)` creates a readable and settable property, with the set command written as a format string such as `":VOLT %g"`.
- `Instrument.setting(set_command, docs)` creates a write-only property.

Each property requires a docstring. A `validator` with `values` limits what can be set: `strict_range` and `strict_discrete_set` raise a `ValueError`, and the truncated variants clip to the nearest allowed value. `map_values` translates between physical values and instrument codes, and `get_process` and `set_process` apply a function to a value read back or about to be sent.[^pm-properties]

The cell defines a voltmeter and runs it on a `ProtocolAdapter`, a simulated transport. The adapter receives a list of expected (sent, reply) message pairs and raises an error if the driver sends anything else.[^pm-tests] `SCPIMixin` adds the standard `id` property, which sends `*IDN?`.[^pm-connecting]

```{code-cell} ipython3
from pymeasure.adapters import ProtocolAdapter
from pymeasure.instruments import Instrument, SCPIMixin
from pymeasure.instruments.validators import strict_discrete_set


class Voltmeter(SCPIMixin, Instrument):
    """A simulated voltmeter with three input ranges."""

    def __init__(self, adapter, name="Voltmeter", **kwargs):
        super().__init__(adapter, name, **kwargs)

    voltage = Instrument.measurement(
        "MEAS:VOLT?", "Measure the input voltage in V (float)."
    )
    voltage_range = Instrument.control(
        "VOLT:RANG?",
        "VOLT:RANG %g",
        "Control the input range in V (float, strictly 1, 10 or 100).",
        validator=strict_discrete_set,
        values=[1, 10, 100],
    )


# Scripted exchange: (message sent, reply); None means no reply is read.
adapter = ProtocolAdapter(
    [
        ("*IDN?", "SIM,V100,0,1.0"),
        ("VOLT:RANG 10", None),
        ("VOLT:RANG?", "10"),
        ("MEAS:VOLT?", "1.2345"),
    ]
)
dmm = Voltmeter(adapter)
print(dmm.id)
dmm.voltage_range = 10  # sends "VOLT:RANG 10"
print(dmm.voltage_range, dmm.voltage)
try:
    dmm.voltage_range = 5  # rejected before anything is sent
except ValueError as err:
    print("ValueError:", err)
```

## QCoDeS: instruments and parameters

A QCoDeS driver subclasses `Instrument`, or `VisaInstrument` for instruments with a text interface such as Ethernet, GPIB, serial or USB. The driver documentation describes a driver as an object that holds a connection handle and has sub-objects, the `Parameter` objects, that represent the instrument's state.[^qc-drivers] A parameter is a single value of a single feature, such as a frequency or a range, and is created with `add_parameter`. Its attributes include a name, a label, a unit, `get_cmd`, `set_cmd` and a validator in `vals`.[^qc-drivers]

The commands are SCPI strings with a `{}` placeholder, or Python callables. `False` marks a parameter that cannot be read or set, and `None` marks a manual parameter that only stores the last value set.[^qc-drivers] `get_parser` and `set_parser` convert values, and `val_mapping` translates between values and instrument codes. Validators such as `Numbers`, `Ints` and `Enum` come from `qcodes.validators`, and a value outside them raises an error.[^qc-params]

A `Station` collects the instruments of an experiment. Its `snapshot` is a nested dictionary of every instrument and the current value, unit and validators of each parameter. The documentation describes it as a record of the setup that is typically saved with every run.[^qc-15min] The [next page](experiments-and-datasets.md) covers the plots and datasets that read parameters.

The cell implements the same voltmeter. A `VisaInstrument` would open a real connection. The cell instead subclasses `Instrument` and implements `write_raw` and `ask_raw` against `SimDevice`, a stand-in that mimics the firmware's command parser. QCoDeS writes configuration to the home folder, so the cell points the home and user paths at a temporary folder.

```{code-cell} ipython3
import os
import tempfile

# QCoDeS reads a configuration file from the home folder; point it at a temporary one.
os.environ["HOME"] = os.environ["QCODES_USER_PATH"] = tempfile.mkdtemp()

from qcodes.instrument import Instrument as QInstrument
from qcodes.validators import Enum


class SimDevice:
    """A stand-in for the instrument's firmware: parses commands, keeps a log."""

    def __init__(self):
        self.range, self.log = 10.0, []

    def handle(self, cmd):
        self.log.append(cmd)
        if cmd == "*IDN?":
            return "SIM,V100,0,1.0"
        if cmd == "VOLT:RANG?":
            return f"{self.range:g}"
        if cmd.startswith("VOLT:RANG "):
            self.range = float(cmd.split()[1])
            return None
        if cmd == "MEAS:VOLT?":
            return "1.2345"
        raise ValueError(f"unknown command {cmd!r}")


class QVoltmeter(QInstrument):
    """The same simulated voltmeter as a QCoDeS driver."""

    def __init__(self, name, device, **kwargs):
        super().__init__(name, **kwargs)
        self._device = device
        self.voltage = self.add_parameter(
            "voltage",
            unit="V",
            label="Input voltage",
            get_cmd="MEAS:VOLT?",
            get_parser=float,
        )  # no set_cmd: read-only
        self.voltage_range = self.add_parameter(
            "voltage_range",
            unit="V",
            label="Input range",
            get_cmd="VOLT:RANG?",
            get_parser=float,
            set_cmd="VOLT:RANG {}",
            vals=Enum(1, 10, 100),
        )

    # The transport: what a VisaInstrument implements over a VISA session.
    def write_raw(self, cmd):
        self._device.handle(cmd)

    def ask_raw(self, cmd):
        return self._device.handle(cmd)


device = SimDevice()
qdmm = QVoltmeter("dmm", device)
print(qdmm.get_idn())
qdmm.voltage_range(10)  # sends "VOLT:RANG 10"
print(
    qdmm.voltage_range(), qdmm.voltage(), "voltage settable:", qdmm.voltage.settable
)
try:
    qdmm.voltage_range(5)  # rejected before anything is sent
except ValueError as err:
    print("ValueError:", err)
print(device.log)

# A station collects instruments; its snapshot records their parameters.
from qcodes.station import Station

station = Station(qdmm)
print(list(station.snapshot()["instruments"]["dmm"]["parameters"]))
qdmm.close()
```

## Comparison

| Concept | PyMeasure | QCoDeS |
|---|---|---|
| One quantity | A property made by `Instrument.control`, `.measurement` or `.setting` | A `Parameter` created by `add_parameter`; read with `p()`, set with `p(value)` |
| Allowed values | `validator` with `values` | `vals` with a validator such as `Numbers` or `Enum` |
| Value translation | `map_values`, `get_process`, `set_process` | `val_mapping`, `get_parser`, `set_parser` |
| Transport | `Adapter` object: VISA, serial, Prologix, protocol, fake | The instrument's `write_raw` and `ask_raw`: a VISA session, a vendor DLL or in-memory |
| Test without hardware | `ProtocolAdapter`, `expected_protocol` | `DummyInstrument` and other mock instruments |
| Record of the setup | Not part of the driver model | `Station` and `snapshot` |

A PyMeasure property is declared with the command that reads or sets the value on the instrument.[^pm-properties] A QCoDeS parameter keeps its last value, timestamp, validators and unit, so it can be snapshotted and passed to a plotting or dataset layer.[^qc-params][^qc-15min]

## Testing without hardware

Both projects document simulation as part of writing a driver. PyMeasure's protocol tests use the `expected_protocol` context manager, which builds the driver on a `ProtocolAdapter` and fails if the sent or received messages differ from the listed pairs. The listed messages omit termination characters, which belong to the real adapter.[^pm-tests]

QCoDeS provides mock instruments in `qcodes.instrument_drivers.mock_instruments`. `DummyInstrument` has manual parameters (`get_cmd=None`, `set_cmd=None`) that store a value, and the 15-minute tutorial runs a measurement on a dummy digital-to-analog converter and a dummy multimeter.[^qc-15min][^qc-src] For a `VisaInstrument` driver, the driver guide advises a simulated PyVISA instrument and a test.[^qc-drivers] [VISA, SCPI and PyVISA](visa-and-pyvisa.md) covers simulated VISA backends.

## What each ships

The instro documentation lists 186 PyMeasure instruments from 64 manufacturers and 138 QCoDeS instruments from 22 manufacturers, including 12 simulated QCoDeS entries, as of the instro commit read for this series. Both lists include the Keithley 2400 and the SR830 and SR860 lock-in amplifiers.[^instro-db]

PyMeasure describes itself as a repository of instrument classes together with a system for running experiment procedures, with graphical interfaces for plotting live data and queueing experiments. The two parts are independent, so a driver runs on its own, in a script, or inside a PyMeasure `Procedure`.[^pm-home]

QCoDeS describes itself as a data acquisition framework developed by a quantum-computing research consortium for nanoelectronic device experiments, usable wherever a system with many degrees of freedom is computer-controlled. It is primarily intended for use from Jupyter notebooks.[^qc-readme]

[instro](instro-overview.md) is a third collection of drivers and is under active development. Its category classes, such as `InstroPSU`, take a vendor-specific driver and expose a vendor-agnostic API, so they sit above the vendor drivers.[^instro-psu] Its integrations publish the commands and readings of PyMeasure and QCoDeS instruments through instro publishers without rewriting the drivers.[^instro-pm] An open pull request, in review on 2026-12-07, proposes test sequencing on these category interfaces.[^instro-pr]

## Drivers in Nominal

A driver reads values from an instrument. Nominal receives them as {gloss}`channel` data in a dataset, which is a separate step from driving the instrument. [instro: one maintained library for instruments](instro-overview.md) wraps instruments, including PyMeasure and QCoDeS ones, and sends their commands and measurements to Nominal. The [bench bring-up guide](../bench-bringup.md) connects three simulated instruments to Nominal through instro.

## Further reading

- [PyMeasure documentation](https://pymeasure.readthedocs.io): connecting to an instrument, adding instruments, writing properties and tests.
- [QCoDeS documentation](https://microsoft.github.io/Qcodes/): the 15-minute tutorial, the driver-writing notebooks, the parameter notebooks and the driver API.
- [PyMeasure's list of instruments](https://pymeasure.readthedocs.io/en/latest/api/instruments/index.html) and [QCoDeS's driver API](https://microsoft.github.io/Qcodes/drivers_api/index.html).
- [Device driver](https://en.wikipedia.org/wiki/Device_driver) and [lock-in amplifier](https://en.wikipedia.org/wiki/Lock-in_amplifier) on Wikipedia.
- [SCPI cheat sheet](../scpi-cheat-sheet.md) for the command syntax that most of these drivers wrap.

## References

[^wiki-driver]: Wikipedia, ["Device driver"](https://en.wikipedia.org/wiki/Device_driver), accessed 2026-12-07. CC BY-SA 4.0. States that a device driver's main purpose is hardware abstraction, a standardized interface so that higher-level code is independent of the specific hardware.
[^wiki-lockin]: Wikipedia, ["Lock-in amplifier"](https://en.wikipedia.org/wiki/Lock-in_amplifier), accessed 2026-12-07. CC BY-SA 4.0. Describes it as an amplifier that can extract a signal with a known carrier wave from an extremely noisy environment; the article carries a banner about missing inline citations, so it is cited for the definition only.
[^pm-home]: PyMeasure, ["PyMeasure scientific package"](https://pymeasure.readthedocs.io/en/latest/), documentation home page, read at commit b4d3e0cf8de98496aadf8e519c83ee69363678ec, accessed 2026-12-07. MIT license.
[^pm-connecting]: PyMeasure, ["Connecting to an instrument"](https://pymeasure.readthedocs.io/en/latest/tutorial/connecting.html), accessed 2026-12-07. MIT license. Resource strings, the default `VISAAdapter`, `Prologix` adapter, the `id` property and the `with` statement calling `shutdown`.
[^pm-adapters]: PyMeasure, ["pymeasure.adapters"](https://pymeasure.readthedocs.io/en/latest/api/adapters.html), accessed 2026-12-07. MIT license. Adapter classes and the statement that they make instruments independent of the communication method. Source: [`instrument.py`](https://github.com/pymeasure/pymeasure/blob/b4d3e0cf8de98496aadf8e519c83ee69363678ec/pymeasure/instruments/instrument.py).
[^pm-properties]: PyMeasure, ["Writing properties"](https://pymeasure.readthedocs.io/en/latest/dev/adding_instruments/properties.html), accessed 2026-12-07. MIT license. The `control`, `measurement` and `setting` factories, validators, `map_values`, `get_process` and `set_process`, and channels.
[^pm-tests]: PyMeasure, ["Writing tests"](https://pymeasure.readthedocs.io/en/latest/dev/adding_instruments/tests.html), accessed 2026-12-07. MIT license. Protocol tests with `expected_protocol` and `ProtocolAdapter`.
[^qc-drivers]: QCoDeS, ["Creating QCoDeS instrument drivers"](https://microsoft.github.io/Qcodes/examples/writing_drivers/Creating-Instrument-Drivers.html), accessed 2026-12-07. MIT license. Base classes, parameters, `get_cmd` and `set_cmd`, custom parameter classes and simulation.
[^qc-params]: QCoDeS, ["Parameters in QCoDeS"](https://microsoft.github.io/Qcodes/examples/Parameters/Parameters.html), accessed 2026-12-07. MIT license. Parameter subclasses with `get_raw` and `set_raw`, delegate parameters, validators.
[^qc-15min]: QCoDeS, ["15 minutes to QCoDeS"](https://microsoft.github.io/Qcodes/examples/basic_examples/15_minutes_to_QCoDeS.html), accessed 2026-12-07. MIT license. Dummy instruments, the station, the snapshot and the database.
[^qc-readme]: QCoDeS, [repository README](https://github.com/QCoDeS/Qcodes), read at commit b948b75e7691f96649cd2d4604561a6ef1c643b9, accessed 2026-12-07. MIT license.
[^qc-src]: QCoDeS, [`mock_instruments/__init__.py`](https://github.com/microsoft/Qcodes/blob/b948b75e7691f96649cd2d4604561a6ef1c643b9/src/qcodes/instrument_drivers/mock_instruments/__init__.py), accessed 2026-12-07. MIT license. `DummyInstrument` and related mock classes.
[^instro-db]: instro, ["Supported instruments"](https://instro.nominal.io/instruments), generated from `docs/_data/instrument_snapshot.json` at commit 6dcce2d0d4ae13ed83356185ebc3e6a72ac64c65, accessed 2026-12-07. Apache-2.0 license. The counts and categories in the text are from the snapshot at that commit; the live page changes as drivers are added.
[^instro-pm]: instro, ["Pymeasure Instruments"](https://instro.nominal.io/library/pymeasure) and its QCoDeS counterpart, accessed 2026-12-07. Apache-2.0 license.
[^instro-psu]: instro, ["Power Supply (PSU)"](https://instro.nominal.io/psu), accessed 2026-12-07. Apache-2.0 license. `InstroPSU` is initialized with a vendor-specific driver and provides a vendor-agnostic API.
[^instro-pr]: instro, pull request 815, ["feat(sequencer): run OpenHTF test sequences on instro instruments"](https://github.com/nominal-io/instro/pull/815), open and not merged, accessed 2026-12-07. Apache-2.0 license.
