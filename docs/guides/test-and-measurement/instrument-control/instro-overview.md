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

# 7. instro: one library to rule them all

{.lead}
instro is an open-source Python library for test and measurement instruments, developed by Nominal, that spans transports, drivers and publishing and is under active development.

{download}`This page as a notebook <instro-overview.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses instro's virtual instruments and small stand-ins written on the page, and requires no hardware, network service or Nominal credentials.

## Overview

instro is Nominal's open-source Python library for controlling test equipment. It puts one interface per instrument category over vendor drivers, so the same code works with different hardware. It was built because the Python ecosystem for test and measurement is fragmented and redundant, as the earlier pages of this series describe.[^instro-purpose] instro is licensed under Apache-2.0.[^instro-license]

```{raw} html
<svg viewBox="0 0 930 450" role="img" aria-label="The layers instro covers, top to bottom: user interface, test sequencing, publishers, integrations for PyMeasure and QCoDeS drivers, drivers and category interfaces, transports, above the instruments. A bracket on the right spans all of them and is labeled instro, solid beside the layers instro supports and dotted beside the layers being added." style="width:100%;height:auto;color:inherit;font:14px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <text x="425" y="20" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Layers covered by instro</text>
  <rect x="40" y="36" width="770" height="44" rx="8"/>
  <text x="60" y="63" fill="currentColor" stroke="none">User interface</text>
  <text x="790" y="63" text-anchor="end" fill="currentColor" stroke="none" opacity=".75" font-size="13">being added</text>
  <rect x="40" y="90" width="770" height="44" rx="8"/>
  <text x="60" y="117" fill="currentColor" stroke="none">Test sequencing</text>
  <text x="790" y="117" text-anchor="end" fill="currentColor" stroke="none" opacity=".75" font-size="13">being added</text>
  <rect x="40" y="144" width="770" height="44" rx="8"/>
  <text x="60" y="171" fill="currentColor" stroke="none">Publishers</text>
  <text x="790" y="171" text-anchor="end" fill="currentColor" stroke="none" opacity=".75" font-size="13">file, Nominal, plot</text>
  <rect x="40" y="198" width="770" height="44" rx="8"/>
  <text x="60" y="225" fill="currentColor" stroke="none">Integrations</text>
  <text x="790" y="225" text-anchor="end" fill="currentColor" stroke="none" opacity=".75" font-size="13">PyMeasure and QCoDeS drivers</text>
  <rect x="40" y="252" width="770" height="44" rx="8"/>
  <text x="60" y="279" fill="currentColor" stroke="none">Drivers and category interfaces</text>
  <text x="790" y="279" text-anchor="end" fill="currentColor" stroke="none" opacity=".75" font-size="13">one API per instrument category</text>
  <rect x="40" y="306" width="770" height="44" rx="8"/>
  <text x="60" y="333" fill="currentColor" stroke="none">Transports</text>
  <text x="790" y="333" text-anchor="end" fill="currentColor" stroke="none" opacity=".75" font-size="13">VisaDriver (PyVISA, pySerial), Modbus</text>
  <path d="M830 350H845V144" stroke-width="3"/>
  <path d="M845 144V36H830" stroke-width="3" stroke-dasharray="1 7" stroke-linecap="round"/>
  <text x="858" y="198" fill="currentColor" stroke="none" font-weight="600">instro</text>
  <path d="M425 342V362" marker-end="url(#io-arrow)" stroke-width="1.5"/>
  <rect x="40" y="366" width="770" height="36" rx="8" stroke-dasharray="2 4"/>
  <text x="425" y="389" text-anchor="middle" fill="currentColor" stroke="none">Instruments: power supplies, multimeters, scopes, DAQ devices</text>
  <text x="40" y="432" fill="currentColor" stroke="none" font-size="13">Solid bracket: layers instro supports. Dotted: layers being added.</text>
  <defs><marker id="io-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
</svg>
```

| Layer | What it is | Source |
|---|---|---|
| Transport | `VisaDriver` on PyVISA and pySerial; Modbus | [^instro-transports][^instro-install] |
| Drivers and category interfaces | One API per instrument category over vendor drivers | [^instro-library] |
| Integrations | Publish PyMeasure and QCoDeS drivers | [^instro-pymeasure][^instro-qcodes] |
| Publishers | File, Nominal, plot | [^instro-publishers] |
| Test sequencing | Built on OpenHTF; being added | [^instro-pr] |
| User interface | Being added | |

Solid layers are supported today. Test sequencing and a user interface are being added, to cover the stack from the transport layer up.[^instro-pr]

## How it works

- **Category interfaces.** `InstroPSU`, `InstroDMM`, `InstroScope`, `InstroAWG`, `InstroDAQ` and `InstroELoad` each take a vendor driver and expose one API for that kind of instrument. Swapping the driver leaves the application code unchanged.[^instro-psu][^instro-daq]
- **Transports.** A driver reaches its instrument through a transport: `VisaDriver`, which uses PyVISA and pySerial, or Modbus.[^instro-transports][^instro-install]
- **Publishers.** Every reading becomes a `Measurement` and every setting a `Command`. Both go to publishers, which write to a file, to Nominal or to a plot.[^instro-library][^instro-publishers]
- **Virtual drivers.** `VirtualDMM`, `VirtualPSU` and others simulate instruments, so code runs with no hardware.[^instro-sim]

## Swapping a driver

The function below reads a DC voltage through two drivers: instro's virtual multimeter and a small stand-in written here. The function does not change between them, which is the purpose of the category interface.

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

Both rows have the same channel name, because it comes from the instrument's name and category, not from the driver.[^instro-library]

## Relationship to other libraries

instro installs and calls PyVISA and pySerial for communication. It does not replace them.[^instro-install][^instro-visa]

For PyMeasure and QCoDeS, `attach()` publishes an existing driver's commands and readings to instro's publishers without changing the driver.[^instro-pymeasure][^instro-qcodes] The experiment machinery stays with those libraries, and the documentation read has no instro counterpart to their sweeps and datasets.

As of the commit read, instro's supported-instruments list has 361 drivers: 37 from instro, 186 from PyMeasure and 138 from QCoDeS.[^instro-instruments]

The PyMeasure example below needs an extra that this environment does not install, so it is not run.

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

## instro in Nominal

`NominalCorePublisher` sends measurements and commands to a Nominal dataset.[^instro-publishers] [Bench bring-up with instro](../bench-bringup.md) connects three virtual instruments to Nominal.

## Further reading

- [instro documentation](https://instro.nominal.io) and the [instro repository](https://github.com/nominal-io/instro).
- [Bench bring-up with instro](../bench-bringup.md).
- The earlier pages: [the landscape](instrument-control-landscape.md), [pySerial](serial-ports-pyserial.md), [PyVISA](visa-and-pyvisa.md), [drivers](instrument-drivers.md), [experiments](experiments-and-datasets.md) and [OpenHTF](test-sequencing-openhtf.md).

## References

[^instro-purpose]: instro, "instro", [docs home, section Purpose](https://instro.nominal.io), accessed 2026-12-07. Apache-2.0. Read in the clone at commit 6dcce2d (`docs/index.md`).
[^instro-license]: instro, `NOTICE` and `LICENSE`, [github.com/nominal-io/instro](https://github.com/nominal-io/instro), accessed 2026-12-07. Copyright 2025-2026 Nominal, Inc.; Apache-2.0.
[^instro-install]: instro, ["Installation"](https://instro.nominal.io/installation), accessed 2026-12-07. Apache-2.0. The section on VISA lists `pyvisa`, `pyvisa-py` and `pyserial` as installed with instro, and `pyproject.toml` lists them as dependencies.
[^instro-library]: instro, ["Instrument, Measurement, and Command Classes"](https://instro.nominal.io/library/library), accessed 2026-12-07. Apache-2.0.
[^instro-psu]: instro, ["Power Supply (PSU)"](https://instro.nominal.io/psu), accessed 2026-12-07. Apache-2.0. The pages for the [multimeter](https://instro.nominal.io/dmm), [oscilloscope](https://instro.nominal.io/scope), [function generator](https://instro.nominal.io/awg) and [electronic load](https://instro.nominal.io/eload) use the same pattern.
[^instro-daq]: instro, ["Data Acquisition (DAQ)"](https://instro.nominal.io/daq), accessed 2026-12-07. Apache-2.0.
[^instro-transports]: instro, ["Transports"](https://instro.nominal.io/library/transports/overview), accessed 2026-12-07. Apache-2.0.
[^instro-visa]: instro, ["VisaDriver"](https://instro.nominal.io/library/transports/visa), accessed 2026-12-07. Apache-2.0. The page says `VisaDriver` uses pyvisa and leaves the command strings to the caller.
[^instro-publishers]: instro, ["Publishers"](https://instro.nominal.io/library/publishers), accessed 2026-12-07. Apache-2.0.
[^instro-sim]: instro, ["Simulated Instruments"](https://instro.nominal.io/library/simulated-instruments), accessed 2026-12-07. Apache-2.0.
[^instro-pymeasure]: instro, ["Pymeasure Instruments"](https://instro.nominal.io/library/pymeasure), accessed 2026-12-07. Apache-2.0.
[^instro-qcodes]: instro, ["QCoDeS Instruments"](https://instro.nominal.io/library/qcodes), accessed 2026-12-07. Apache-2.0.
[^instro-pr]: instro, ["feat(sequencer): run OpenHTF test sequences on instro instruments"](https://github.com/nominal-io/instro/pull/815), accessed 2026-12-07. Apache-2.0 (the repository's license).
[^instro-instruments]: instro, ["Supported instruments"](https://instro.nominal.io/instruments), accessed 2026-12-07. Apache-2.0. Counts computed from `docs/_data/instrument_snapshot.json`, the data the page is built from, at commit 6dcce2d; the live page may show other numbers.
