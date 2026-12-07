---
icon: plug
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 7. instro: one maintained library for instruments

{.lead}
instro is an open-source Python library for test and measurement instruments, developed by Nominal. Its scope runs from transports and drivers to publishing, with test sequencing and a user interface being added, and it is under active development. Its documentation states the purpose as a response to a fragmented and redundant Python ecosystem for test and measurement.[^instro-purpose]

{download}`This page as a notebook <instro-overview.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses instro's virtual instruments and small stand-ins written on the page, and requires no hardware, network service or Nominal credentials.

## Overview

instro is licensed under Apache-2.0 and developed by Nominal, Inc.[^instro-license] It is under active development. Its documentation and repository describe the layers in the figure and table below, from transports to publishing. Test sequencing is an open pull request, and a user interface is in development. The earlier pages of this series cover the same layers as separate projects: [pySerial](serial-ports-pyserial.md) and [PyVISA](visa-and-pyvisa.md) as transports, PyMeasure and QCoDeS as [drivers](instrument-drivers.md) and [experiments](experiments-and-datasets.md), and OpenHTF for [test sequencing](test-sequencing-openhtf.md).

```{raw} html
<svg viewBox="0 0 930 450" role="img" aria-label="The layers instro covers, top to bottom: user interface (dashed, in development), test sequencing (dashed, in review), publishers, integrations for PyMeasure and QCoDeS drivers, drivers and category interfaces, transports, above the instruments. A bracket on the right marks the span as instro." style="width:100%;height:auto;color:inherit;font:14px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <text x="425" y="20" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Layers covered by instro</text>
  <rect x="40" y="36" width="770" height="44" rx="8" stroke-dasharray="8 5"/>
  <text x="60" y="63" fill="currentColor" stroke="none">User interface</text>
  <text x="790" y="63" text-anchor="end" fill="currentColor" stroke="none" opacity=".75" font-size="13">in development</text>
  <rect x="40" y="90" width="770" height="44" rx="8" stroke-dasharray="8 5"/>
  <text x="60" y="117" fill="currentColor" stroke="none">Test sequencing</text>
  <text x="790" y="117" text-anchor="end" fill="currentColor" stroke="none" opacity=".75" font-size="13">in review (pull request)</text>
  <rect x="40" y="144" width="770" height="44" rx="8"/>
  <text x="60" y="171" fill="currentColor" stroke="none">Publishers</text>
  <text x="790" y="171" text-anchor="end" fill="currentColor" stroke="none" opacity=".75" font-size="13">file, Nominal, plot</text>
  <rect x="40" y="198" width="770" height="44" rx="8"/>
  <text x="60" y="225" fill="currentColor" stroke="none">Integrations</text>
  <text x="790" y="225" text-anchor="end" fill="currentColor" stroke="none" opacity=".75" font-size="13">PyMeasure and QCoDeS drivers</text>
  <rect x="40" y="252" width="770" height="44" rx="8"/>
  <text x="60" y="279" fill="currentColor" stroke="none">Drivers and category interfaces</text>
  <text x="790" y="279" text-anchor="end" fill="currentColor" stroke="none" opacity=".75" font-size="13">SDR category unstable</text>
  <rect x="40" y="306" width="770" height="44" rx="8"/>
  <text x="60" y="333" fill="currentColor" stroke="none">Transports</text>
  <text x="790" y="333" text-anchor="end" fill="currentColor" stroke="none" opacity=".75" font-size="13">VisaDriver (PyVISA, pySerial), Modbus</text>
  <path d="M830 36H845V316H830" stroke-width="2"/>
  <text x="858" y="180" fill="currentColor" stroke="none" font-weight="600">instro</text>
  <path d="M425 342V362" marker-end="url(#io-arrow)" stroke-width="1.5"/>
  <rect x="40" y="366" width="770" height="36" rx="8" stroke-dasharray="2 4"/>
  <text x="425" y="389" text-anchor="middle" fill="currentColor" stroke="none">Instruments: power supplies, multimeters, scopes, DAQ devices</text>
  <text x="40" y="432" fill="currentColor" stroke="none" font-size="13">Solid: documented and available. Dashed: in review or in development.</text>
  <defs><marker id="io-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
</svg>
```

| Layer | What it is | Status | Source |
|---|---|---|---|
| Transport | `VisaDriver` on PyVISA and pySerial; Modbus | Available | [^instro-transports][^instro-install] |
| Drivers and category interfaces | One API per instrument category over vendor drivers | Available; SDR unstable | [^instro-library][^instro-sdr] |
| Integrations | Publish PyMeasure and QCoDeS drivers | Available (extras) | [^instro-pymeasure][^instro-qcodes] |
| Publishers | File, Nominal, plot | Available | [^instro-publishers] |
| Test sequencing | OpenHTF with instro instruments as plugs and publisher output | In review | [^instro-pr] |
| User interface | Not described here | In development | |

The table sets out the scope instro covers or is being extended to cover. The documentation read, the main branch at the cloned commit, has no sequencer. Pull request 815, open on 2026-12-07 and last updated on 2026-12-04, proposes an optional package, installed with `pip install "instro[openhtf]"`. In it, `as_plug` turns an instro instrument class into an OpenHTF plug that builds a fresh instrument on every test run, `InstroPlug` holds several instruments in one plug, and `PublisherOutput` sends each phase measurement, phase outcome and test outcome to an instro publisher. The proposal builds on OpenHTF and does not replace it. Its example runs on `VirtualPSU`, `VirtualDMM` and a JSON Lines publisher.[^instro-pr][^instro-seqguide] A user interface is in development.

## Design

The documentation names three parts: instrument types, category-level classes with "an opinionated and unified usage model"; drivers, which handle vendor- or model-specific communication; and publishers, which record or transmit what the instruments produce.[^instro-library]

**Category interfaces.** `InstroPSU`, `InstroDMM`, `InstroScope`, `InstroAWG`, `InstroDAQ` and `InstroELoad` are each initialized with a vendor-specific driver and expose one vendor-agnostic API. For a power supply it includes `set_voltage`, `get_voltage` and `output_enable`.[^instro-psu] According to the DAQ page, swapping the driver instance passed to `InstroDAQ` leaves the code unchanged.[^instro-daq] Further categories exist for flow controllers, I2C, Modbus and EtherNet/IP devices.[^instro-readme]

**Transports.** A transport owns one connection and has no knowledge of an instrument's command vocabulary. `VisaDriver` is the transport under every shipped SCPI driver, and Modbus transports serve register-mapped devices.[^instro-transports] Installing instro also installs `pyvisa`, `pyvisa-py` and `pyserial`.[^instro-visa][^instro-install]

**Measurements, commands and publishers.** Reading from an {gloss}`instrument` returns a `Measurement` of {gloss}`channel` names, values and integer nanosecond timestamps. Writing creates a `Command`.[^instro-library] Each is passed to the instrument's publishers, which write to a file (Avro, CSV or JSON Lines), to Nominal, or to a plot. A custom publisher implements `publish` and `close`.[^instro-publishers] A background daemon can read an instrument at a fixed interval, and on-demand reads are the alternative.[^instro-using]

Custom drivers subclass a category's driver base class.[^instro-custom] The `instro-contrib` package holds drivers reviewed by Nominal and verified on hardware by their contributors.[^instro-contrib]

## Swapping a driver

The documentation describes virtual drivers (`VirtualDMM`, `VirtualELoad`, `VirtualPSU`, `VirtualScope`) that simulate readings in-process.[^instro-sim] The other simulated drivers use a local SCPI server, so the cell defines a stand-in second driver that always reads a fixed voltage. The function `read_rail` is the same for both. The cells run against the installed instro 1.23.0.

```{code-cell} ipython3
import pandas as pd

from instro import InstroDMM, MeasurementFunction
from instro.dmm import DMMDriverBase
from instro.drivers import VirtualDMM


class FixedDMM(DMMDriverBase):
    """A stand-in for a second vendor's driver: always reads the same DC voltage."""

    def __init__(self, volts):
        self.volts = volts

    def open(self): ...
    def close(self): ...
    def set_measurement_function(self, function): ...
    def measure_dc_voltage(self):
        return self.volts

    def measure_ac_voltage(self):
        raise NotImplementedError

    def measure_dc_current(self):
        raise NotImplementedError

    def measure_ac_current(self):
        raise NotImplementedError

    def measure_resistance(self):
        raise NotImplementedError


def read_rail(driver):
    """Application code: the same for every driver."""
    with InstroDMM(name="rail_dmm", driver=driver) as dmm:
        return dmm.read_dc_voltage()


rows = []
for driver in (VirtualDMM({MeasurementFunction.DC_VOLTAGE: 5.0}), FixedDMM(4.98)):
    measurement = read_rail(driver)
    rows.append(
        {
            "driver": type(driver).__name__,
            "channel": next(iter(measurement.channel_data)),
            "value (V)": round(measurement.latest, 3),
            "time (UTC)": pd.to_datetime(
                measurement.timestamps[0], unit="ns", utc=True
            ),
        }
    )
pd.DataFrame(rows)
```

Both rows have the channel `rail_dmm.dc_voltage`, because the channel name comes from the instrument's name and the category. The virtual driver adds noise to its stimulus, so its readings vary between runs. A new DMM driver implements the eight abstract methods of the category's base class.

## Publishing

The cell attaches two publishers to an `InstroPSU` on `VirtualPSU`: a stand-in that keeps what it receives, and a `FilePublisher` that writes JSON Lines to a temporary directory. `apply()` sets the current limit, voltage and output state in one call, and each setting is published as a command on a `.cmd` channel.[^instro-quickstart]

```{code-cell} ipython3
import tempfile

from instro import InstroPSU
from instro.drivers import VirtualPSU
from instro.lib import Command, FilePublisher


class ListPublisher:
    """A stand-in publisher: keeps everything it is given."""

    def __init__(self):
        self.items = []

    def publish(self, data, **kwargs):
        self.items.append(data)

    def close(self):
        pass


kept = ListPublisher()
with tempfile.TemporaryDirectory() as directory:
    file_publisher = FilePublisher(directory=directory, format="jsonl")
    with InstroPSU(
        name="bench_psu",
        # A 10 ohm load on output 1: about 0.5 A at 5 V.
        driver=VirtualPSU(num_channels=1, load_resistance={1: 10.0}),
        num_channels=1,
        publishers=[kept, file_publisher],
    ) as psu:
        psu.apply(current_limit=1.0, voltage=5.0, enable=True, channel=1)
        psu.get_voltage(channel=1)
        psu.get_current(channel=1)
    lines = file_publisher.file_path.read_text().splitlines()

records = []
for item in kept.items:
    if isinstance(item, Command):
        ((channel, value),) = item.channel_data.items()
        records.append(("command", channel, value, item.timestamp))
    else:
        ((channel, values),) = item.channel_data.items()
        records.append(("measurement", channel, values[0], item.timestamps[0]))

table = pd.DataFrame(records, columns=["kind", "channel", "value", "ns"])
table["time (UTC)"] = pd.to_datetime(
    table.pop("ns"), unit="ns", utc=True
).dt.strftime("%H:%M:%S.%f")
print(f"{len(lines)} lines in the JSON Lines file, one per published record")
table.round(3)
```

Five records reach both publishers: three commands and two measurements, each with a nanosecond timestamp.[^instro-library] A `NominalCorePublisher` can sit in the same list, as described in [instro in Nominal](#instro-in-nominal).

## Relationship to other libraries

instro installs and calls PyVISA and pySerial and does not replace them.[^instro-install][^instro-visa] In the PyMeasure integration, the recorder is attached in a `Procedure`'s `startup()` and closed in `shutdown()`, so the procedure remains.[^instro-pymeasure] In the QCoDeS integration, commands and readings go to publishers, and the experiment machinery stays with QCoDeS.[^instro-qcodes] The sweeps, procedures and datasets of the two frameworks have no instro counterpart in the documentation read. The proposed sequencer is built on OpenHTF, which keeps the phase and test model.[^instro-seqguide]

### Wrapping existing drivers

In both integrations, setting a property or parameter publishes a `Command` on `<name>.<channel>.cmd`, and reading one publishes a `Measurement` on `<name>.<channel>`. The driver is unchanged. `attach()` adds this to existing code. `PymeasureInstrument` and `QcodesInstrument` wrap an instrument in a new instro `Instrument`, which adds tags, the background daemon and `get_channel()`.[^instro-pymeasure][^instro-qcodes] The instro category API does not control the instrument in either case, and the code stays in the driver framework's API.

The `instro.pymeasure` and `instro.qcodes` modules belong to optional extras that this environment does not install, so the cell shows the documented code and is not executed.

```{code-cell} ipython3
:tags: [skip-execution]

# Needs: pip install "instro[pymeasure]" and a Keithley 2400 at GPIB::24.
from pymeasure.instruments.keithley import Keithley2400

from instro.lib import FilePublisher
from instro.pymeasure import attach

keithley = Keithley2400("GPIB::24")
recorder = attach(
    keithley, "smu", [FilePublisher(directory="./captures", format="jsonl")]
)

keithley.source_voltage = (
    1.0  # existing PyMeasure code; publishes smu.source_voltage.cmd
)
print(keithley.current)  # publishes smu.current

recorder.close()  # flushes the publishers; the instrument stays connected
```

The QCoDeS version imports `attach` from `instro.qcodes` and takes a QCoDeS instrument such as `Keithley2450`. Channel names follow each property's or parameter's path, and a generated channel map, edited by hand, renames or drops channels.[^instro-qcodes]

## Supported instruments

The supported-instruments database of the documentation, as of the commit read, lists 361 drivers: 37 from instro, 186 from PyMeasure and 138 from QCoDeS.[^instro-instruments] The instro count includes 6 simulated drivers, 9 marked unstable and 1 from `instro-contrib`. The QCoDeS count includes 12 simulated or mock drivers. The two older libraries cover categories that instro has no interface for, such as spectrum analyzers (16 PyMeasure and 2 QCoDeS drivers).[^instro-instruments]

## Under development

- The Software Defined Radio category is new, available only in the unstable package, ships no vendor drivers, and has an API that "is not settled".[^instro-sdr]
- The `pymeasure` and `qcodes` extras are optional and not installed in this environment, so the PyMeasure example on this page is documented code and is not executed.
- The sequencer is an open pull request and is not merged.[^instro-pr]
- A user interface is in development.
- The cells run against the installed instro 1.23.0, and the documentation read is from version 1.26.0, so features can differ between them.

## instro in Nominal

The publishers include `NominalCorePublisher`, which sends measurements and commands to a dataset and can keep an Avro file as a fallback if the network drops, and `NominalConnectPublisher`, which streams to Nominal Connect. The `FilePublisher`'s Avro format uses the same schema as Nominal Core ingest.[^instro-publishers] The guide in the open sequencer pull request states that uploading test results to Nominal is done by adding a `NominalCorePublisher` to the publishers of `PublisherOutput`, so the proposed sequencer would reach Nominal through the same publishers.[^instro-seqguide] [Bench bring-up with instro](../bench-bringup.md) connects three virtual instruments to Nominal.

## Further reading

- [instro documentation](https://instro.nominal.io), including [supported instruments](https://instro.nominal.io/instruments), [publishers](https://instro.nominal.io/library/publishers) and [simulated instruments](https://instro.nominal.io/library/simulated-instruments).
- The [instro repository](https://github.com/nominal-io/instro) and its [changelog](https://github.com/nominal-io/instro/blob/main/CHANGELOG.md).
- [Bench bring-up with instro](../bench-bringup.md), on connecting instro instruments to Nominal.
- [Hardware abstraction](https://en.wikipedia.org/wiki/Hardware_abstraction) and [Virtual instrumentation](https://en.wikipedia.org/wiki/Virtual_instrumentation) on Wikipedia.
- [Pull request 815](https://github.com/nominal-io/instro/pull/815), the proposed OpenHTF sequencer.
- The earlier pages: [the landscape](instrument-control-landscape.md), [pySerial](serial-ports-pyserial.md), [PyVISA](visa-and-pyvisa.md), [drivers](instrument-drivers.md), [experiments](experiments-and-datasets.md) and [OpenHTF](test-sequencing-openhtf.md).

## References

[^instro-purpose]: instro, "instro", [docs home, section Purpose](https://instro.nominal.io), accessed 2026-12-07. Apache-2.0. Read in the clone at commit 6dcce2d (`docs/index.md`).
[^instro-license]: instro, `NOTICE` and `LICENSE`, [github.com/nominal-io/instro](https://github.com/nominal-io/instro), accessed 2026-12-07. Copyright 2025-2026 Nominal, Inc.; Apache-2.0.
[^instro-install]: instro, ["Installation"](https://instro.nominal.io/installation), accessed 2026-12-07. Apache-2.0. The section on VISA lists `pyvisa`, `pyvisa-py` and `pyserial` as installed with instro, and `pyproject.toml` lists them as dependencies.
[^instro-library]: instro, ["Instrument, Measurement, and Command Classes"](https://instro.nominal.io/library/library), accessed 2026-12-07. Apache-2.0.
[^instro-psu]: instro, ["Power Supply (PSU)"](https://instro.nominal.io/psu), accessed 2026-12-07. Apache-2.0. The pages for the [multimeter](https://instro.nominal.io/dmm), [oscilloscope](https://instro.nominal.io/scope), [function generator](https://instro.nominal.io/awg) and [electronic load](https://instro.nominal.io/eload) use the same pattern.
[^instro-daq]: instro, ["Data Acquisition (DAQ)"](https://instro.nominal.io/daq), accessed 2026-12-07. Apache-2.0.
[^instro-readme]: instro, `README.md`, "Supported devices", [github.com/nominal-io/instro](https://github.com/nominal-io/instro), accessed 2026-12-07. Apache-2.0.
[^instro-sdr]: instro, ["Software Defined Radio (SDR)"](https://instro.nominal.io/sdr), accessed 2026-12-07. Apache-2.0.
[^instro-transports]: instro, ["Transports"](https://instro.nominal.io/library/transports/overview), accessed 2026-12-07. Apache-2.0.
[^instro-visa]: instro, ["VisaDriver"](https://instro.nominal.io/library/transports/visa), accessed 2026-12-07. Apache-2.0. The page says `VisaDriver` uses pyvisa and leaves the command strings to the caller.
[^instro-publishers]: instro, ["Publishers"](https://instro.nominal.io/library/publishers), accessed 2026-12-07. Apache-2.0.
[^instro-using]: instro, "Using instro", `docs/using-instro.md` in the [repository](https://github.com/nominal-io/instro), accessed 2026-12-07. Apache-2.0. Compares background and on-demand acquisition.
[^instro-custom]: instro, ["Custom Instruments"](https://instro.nominal.io/library/custom-instruments), accessed 2026-12-07. Apache-2.0.
[^instro-contrib]: instro, ["Contrib drivers"](https://instro.nominal.io/library/contrib), accessed 2026-12-07. Apache-2.0.
[^instro-sim]: instro, ["Simulated Instruments"](https://instro.nominal.io/library/simulated-instruments), accessed 2026-12-07. Apache-2.0.
[^instro-quickstart]: instro, ["Quickstart"](https://instro.nominal.io/quickstart), accessed 2026-12-07. Apache-2.0.
[^instro-pymeasure]: instro, ["Pymeasure Instruments"](https://instro.nominal.io/library/pymeasure), accessed 2026-12-07. Apache-2.0.
[^instro-qcodes]: instro, ["QCoDeS Instruments"](https://instro.nominal.io/library/qcodes), accessed 2026-12-07. Apache-2.0.
[^instro-pr]: instro, ["feat(sequencer): run OpenHTF test sequences on instro instruments"](https://github.com/nominal-io/instro/pull/815), pull request 815, accessed 2026-12-07. Apache-2.0 (the repository's license). Open at that date; last updated 2026-12-04.
[^instro-seqguide]: instro, ["Test sequences with OpenHTF"](https://github.com/nominal-io/instro/blob/feat-openhtf-sequencer/docs/library/sequencer.md), guide in the branch of pull request 815, accessed 2026-12-07. Apache-2.0 (the repository's license). Not part of the main branch at the date.
[^instro-instruments]: instro, ["Supported instruments"](https://instro.nominal.io/instruments), accessed 2026-12-07. Apache-2.0. Counts computed from `docs/_data/instrument_snapshot.json`, the data the page is built from, at commit 6dcce2d (version 1.26.0); the live page may show other numbers.
