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

# 3. VISA, SCPI and PyVISA
{.lead}
VISA (Virtual Instrument Software Architecture) is a standard programming interface for communicating with instruments over GPIB, serial, USB and Ethernet, and PyVISA is the Python package that calls it.[^wiki-visa][^pyvisa-index]

{download}`This page as a notebook <visa-and-pyvisa.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code runs against a simulated instrument defined on the page, so it requires no hardware.

## Overview

Instruments reach a computer over several buses, and each bus has its own libraries. VISA, specified in the mid-1990s, removes that dependence: applications written against it are interchangeable between implementations in principle, and the IVI Foundation maintains it.[^pyvisa-index][^wiki-visa]

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item}
```{figure} images/GPIB-Kabel.jpg
:alt: A coiled blue GPIB cable with a stacking metal connector at each end

A GPIB cable with a connector at each end. Public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:GPIB_Kabel.jpg).
```
:::

:::{grid-item}
```{figure} images/IEEE-488-port-with-listed-capabilities-on-a-laboratory-temperature-controller.jpg
:alt: A rear-panel connector labeled IEEE-488 interface, with a row of capability codes printed below it

The rear-panel IEEE-488 connector of a laboratory temperature controller. Photo by Smiksky, [CC0](https://creativecommons.org/publicdomain/zero/1.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:IEEE-488_port_with_listed_capabilities_on_a_laboratory_temperature_controller.jpg).
```
:::
::::

The cable and connector belong to GPIB, which Hewlett-Packard developed as HP-IB and the IEEE standardized in 1975 as IEEE 488. GPIB is a shared bus: up to 15 devices connect to one controller, each with a primary address from 0 to 30.[^wiki-gpib]

## The software stack

Three layers sit between a Python program and an instrument. PyVISA is the front end. Below it is a VISA implementation, the backend, which talks to the bus. A backend either calls the functions of a VISA shared library (`.dll`, `.so` or `.dylib`) or implements the standard directly in Python.[^pyvisa-index]

```{raw} html
<svg viewBox="0 0 880 250" role="img" aria-label="Stack: a Python program calls PyVISA, which uses a backend (a vendor VISA library, pyvisa-py or pyvisa-sim), which reaches the instrument over GPIB, serial, USB or Ethernet" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="visa-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <rect x="10" y="85" width="140" height="70" rx="8"/>
  <text x="80" y="115" text-anchor="middle" fill="currentColor" stroke="none">Python program</text>
  <text x="80" y="137" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">query("*IDN?")</text>
  <path d="M150 120H195" marker-end="url(#visa-arrow)"/>
  <rect x="200" y="85" width="130" height="70" rx="8" stroke-width="3"/>
  <text x="265" y="115" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">PyVISA</text>
  <text x="265" y="137" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">front end</text>
  <path d="M330 120H375" marker-end="url(#visa-arrow)"/>
  <rect x="380" y="15" width="220" height="60" rx="8"/>
  <text x="490" y="40" text-anchor="middle" fill="currentColor" stroke="none">NI-VISA, Keysight IO</text>
  <text x="490" y="60" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">vendor VISA library</text>
  <rect x="380" y="95" width="220" height="60" rx="8"/>
  <text x="490" y="120" text-anchor="middle" fill="currentColor" stroke="none">pyvisa-py</text>
  <text x="490" y="140" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">pure Python backend</text>
  <rect x="380" y="175" width="220" height="60" rx="8" stroke-dasharray="6 6"/>
  <text x="490" y="200" text-anchor="middle" fill="currentColor" stroke="none">pyvisa-sim</text>
  <text x="490" y="220" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">simulated, no bus</text>
  <path d="M600 45H650M600 125H650" marker-end="url(#visa-arrow)"/>
  <rect x="655" y="85" width="100" height="70" rx="8"/>
  <text x="705" y="115" text-anchor="middle" fill="currentColor" stroke="none">Bus</text>
  <text x="705" y="137" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="12">GPIB, serial, USB, LAN</text>
  <path d="M755 120H795" marker-end="url(#visa-arrow)"/>
  <rect x="800" y="85" width="70" height="70" rx="8"/>
  <text x="835" y="125" text-anchor="middle" fill="currentColor" stroke="none">Instrument</text>
</svg>
```

PyVISA is the front end, and below it a backend talks to the bus. The backend is either a vendor's VISA library, installed separately, or `pyvisa-py`, a pure Python implementation of a subset of the standard.[^pyvisa-getting] Without arguments, `ResourceManager()` prefers the vendor library and falls back to `pyvisa-py`.[^pyvisa-communication] A third backend, `pyvisa-sim`, simulates instruments from a YAML file, so the examples on this page run without hardware.[^pyvisa-sim] [Serial ports and pySerial](serial-ports-pyserial.md) covers opening a serial port directly.

## Resource names

A resource name starts with the bus type, followed by `::` and the numbers that locate the instrument on that bus.[^pyvisa-names]

| Bus | Grammar | Example |
|---|---|---|
| Serial | `ASRLboard[::INSTR]` | `ASRL1::INSTR` |
| GPIB | `GPIB[board]::primary address[::INSTR]` | `GPIB0::12::INSTR` |
| USB | `USB[board]::manufacturer ID::model code::serial number[::INSTR]` | `USB0::0x1234::125::A22-5::INSTR` |
| Ethernet | `TCPIP[board]::host address[::LAN device name][::INSTR]` | `TCPIP0::192.0.2.10::INSTR` |

Names are case-insensitive, and the board number defaults to 0.[^pyvisa-names] The [SCPI commands cheat sheet](../scpi-cheat-sheet.md) lists the same grammar next to its commands.

## Write, read and query

`write` sends a message, `read` returns the next message, and `query` is a `write` followed by a `read`.[^pyvisa-communication] `*IDN?` is the IEEE 488.2 identification command, which asks an instrument to report its manufacturer, model, serial number and firmware version. SCPI is a layer on top of IEEE 488.2.[^wiki-scpi] The definition below describes a simulated multimeter that answers `*IDN?` and `READ?`.[^pyvisa-sim-definitions]

```{code-cell} ipython3
import pathlib
import tempfile

import pyvisa

DEFINITION = """
spec: "1.1"
devices:
  dmm:
    eom:
      GPIB INSTR: {q: "\\n", r: "\\n"}
    dialogues:
      - q: "*IDN?"
        r: "SIMCO,DMM-1000,SN0001,1.0"
      - q: "READ?"
        r: "{RANDOM(4.98, 5.02, 1):.5f}"
resources:
  GPIB0::12::INSTR: {device: dmm}
"""

workdir = pathlib.Path(tempfile.mkdtemp())  # keeps the file out of the repository
definition_file = workdir / "dmm.yaml"
definition_file.write_text(DEFINITION)

rm = pyvisa.ResourceManager(f"{definition_file}@sim")
dmm = rm.open_resource(
    "GPIB0::12::INSTR", read_termination="\n", write_termination="\n"
)
print(dmm.query("*IDN?"))  # manufacturer, model, serial number, firmware (simulated)
reading = float(dmm.query("READ?"))  # replies are text, so convert them
print(f"reading: {reading:.3f} V")

dmm.close()
rm.close()
```

The termination characters must match the instrument, and a mismatch is likely to show as a timeout.[^pyvisa-communication] An operation that exceeds `timeout` raises `VisaIOError`.[^pyvisa-resources] The `timeout` attribute is in milliseconds, and a longer timeout accommodates slow instruments.[^pyvisa-communication] `query_binary_values` reads a binary block into a list, and `query_ascii_values` reads comma-separated numbers.[^pyvisa-rvalues]

## VISA in Nominal

[Bench bring-up with instro](../bench-bringup.md) connects simulated instruments to Nominal. instro, Nominal's library, installs PyVISA and calls it to open the resource and exchange text and raw bytes, so the layers on this page are what its drivers use to reach the instrument.[^instro-install][^instro-visa] instro is being extended up the stack, as the [instro page](instro-overview.md) describes.

## Further reading

- [PyVISA documentation](https://pyvisa.readthedocs.io) and [PyVISA-sim](https://pyvisa-sim.readthedocs.io).
- [Virtual instrument software architecture](https://en.wikipedia.org/wiki/Virtual_instrument_software_architecture) and [GPIB](https://en.wikipedia.org/wiki/GPIB) on Wikipedia.
- [SCPI commands cheat sheet](../scpi-cheat-sheet.md) and [Serial ports and pySerial](serial-ports-pyserial.md).

## References

[^wiki-visa]: [Virtual instrument software architecture](https://en.wikipedia.org/wiki/Virtual_instrument_software_architecture), Wikipedia: VISA as a widely used API for communicating with instruments from a computer, an industry standard implemented by several vendors, interchangeable in principle, maintained by the IVI Foundation. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^pyvisa-index]: [PyVISA documentation, home page](https://pyvisa.readthedocs.io/en/latest/) and [README](https://github.com/pyvisa/pyvisa/blob/a2997728d484764fbd13c0157e4a98a74ceba103/README.rst): VISA as a standard defined in the mid-1990s for GPIB, VXI, PXI, serial, Ethernet and USB; PyVISA as a wrapper for VISA shared libraries and a front end for implementations such as PyVISA-py. MIT license. Accessed 2026-12-07.

[^pyvisa-getting]: [Installation](https://pyvisa.readthedocs.io/en/latest/introduction/getting.html), PyVISA documentation: the vendor-library backend, testing against NI-VISA and Keysight IO Libraries Suite, the bitness rule, and PyVISA-Py as a pure Python implementation of a subset of VISA. MIT license. Accessed 2026-12-07.

[^pyvisa-communication]: [Communicating with your instrument](https://pyvisa.readthedocs.io/en/latest/introduction/communication.html), PyVISA documentation: `ResourceManager`, backend selection and fallback, `list_resources` and its default filter, `query` as `write` plus `read`, termination characters, baud rate, `query_delay` and timeouts. MIT license. Accessed 2026-12-07.

[^pyvisa-names]: [VISA resource names](https://pyvisa.readthedocs.io/en/latest/introduction/names.html), PyVISA documentation: the grammar table adapted from the VISA manual, the default board, case-insensitivity and the example address strings. MIT license. Accessed 2026-12-07.

[^pyvisa-resources]: [Resources](https://pyvisa.readthedocs.io/en/latest/introduction/resources.html), PyVISA documentation: the `session` handle, the exception after `close()`, and the `timeout` attribute in milliseconds. MIT license. Accessed 2026-12-07.

[^pyvisa-rvalues]: [Reading and writing values](https://pyvisa.readthedocs.io/en/latest/introduction/rvalues.html), PyVISA documentation: `query_ascii_values`, `query_binary_values`, `container`, `datatype`, `is_big_endian`, `header_fmt` and `read_raw`. MIT license. Accessed 2026-12-07.

[^pyvisa-sim]: [PyVISA-sim: Simulator backend for PyVISA](https://pyvisa.readthedocs.io/projects/pyvisa-sim/en/latest/), PyVISA-sim documentation: a backend that simulates devices, selected with `@sim`, and a definition file loaded by prepending its path to `@sim`. MIT license. Accessed 2026-12-07.

[^pyvisa-sim-definitions]: [Building your own simulated instruments](https://pyvisa.readthedocs.io/projects/pyvisa-sim/en/latest/definitions.html), PyVISA-sim documentation: `eom`, `error`, `dialogues`, `properties`, `specs`, the `RANDOM` and `BYTES` directives and the `resources` section. MIT license. Accessed 2026-12-07.

[^wiki-gpib]: [GPIB](https://en.wikipedia.org/wiki/GPIB), Wikipedia (the IEEE-488 article redirects here): HP-IB, IEEE 488 in 1975, primary addresses 0 to 30, up to 15 devices on a bus of up to 20 m, talkers, listeners and the controller in charge. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-scpi]: [Standard Commands for Programmable Instruments](https://en.wikipedia.org/wiki/Standard_Commands_for_Programmable_Instruments), Wikipedia: SCPI as a layer on top of IEEE 488.2 that leaves the physical layer undefined. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^instro-install]: [instro installation guide](https://instro.nominal.io/installation/), instro documentation: the VISA section lists the `pyvisa`, `pyvisa-py` and `pyserial` packages that installing instro also installs. Accessed 2026-12-07.

[^instro-visa]: [VisaDriver](https://instro.nominal.io/library/transports/visa/), instro documentation: the VISA transport, which uses PyVISA and which instro's built-in SCPI instrument drivers sit on top of. Accessed 2026-12-07.
