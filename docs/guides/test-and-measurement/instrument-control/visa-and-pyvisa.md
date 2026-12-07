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
VISA (Virtual Instrument Software Architecture) is a standard programming interface for communicating with instruments over GPIB, serial, USB and Ethernet, and PyVISA is the Python package that calls it.[^wiki-visa][^pyvisa-index] A program addresses an instrument by a resource name, such as `GPIB0::12::INSTR`, and exchanges text commands with it, such as those of the SCPI language.[^wiki-scpi]

{download}`This page as a notebook <visa-and-pyvisa.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code runs against a simulated instrument defined on the page, so it requires no hardware.

## Overview

Instruments reach a computer over several buses, and each bus has its own libraries. VISA, specified in the mid-1990s, removes that dependence. It is a standard for configuring, programming and troubleshooting instrumentation systems that use GPIB, VXI, PXI, serial, Ethernet or USB interfaces.[^pyvisa-index] Several test and measurement companies implement it, so applications written against VISA are interchangeable between implementations in principle. The IVI Foundation maintains the specification.[^wiki-visa]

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

The cable and connector belong to GPIB, which Hewlett-Packard developed as HP-IB and the IEEE standardized in 1975 as IEEE 488.[^wiki-gpib]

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

PyVISA includes a backend that wraps a vendor's VISA library, which must be installed separately. PyVISA is tested against NI-VISA and the Keysight IO Libraries Suite, and the Python and the VISA library must have the same bitness. `pyvisa-py` is a pure Python implementation of a subset of the standard.[^pyvisa-getting] Without arguments, `ResourceManager()` prefers the vendor library and falls back to `pyvisa-py` when it is installed.[^pyvisa-communication] A string such as `"@py"` selects a backend explicitly.

`pyvisa-sim`, selected with `@sim`, is a third backend. It simulates devices described in a YAML file, so applications run without instruments.[^pyvisa-sim] The examples on this page run on it.

VISA names serial ports with `ASRL` resource names, and the `pyvisa-py` project lists PySerial as an optional dependency for serial instruments.[^pyvisa-py] [Serial ports and pySerial](serial-ports-pyserial.md) covers the library that opens the port directly.

## Resource names

A resource name starts with the bus type, followed by `::` and the numbers that locate the instrument on that bus. Names are case-insensitive, and the board number defaults to 0.[^pyvisa-names] The forms are:

| Bus | Grammar | Example |
|---|---|---|
| Serial | `ASRLboard[::INSTR]` | `ASRL1::INSTR` |
| GPIB | `GPIB[board]::primary address[::INSTR]` | `GPIB0::12::INSTR` |
| USB | `USB[board]::manufacturer ID::model code::serial number[::INSTR]` | `USB0::0x1234::125::A22-5::INSTR` |
| Ethernet, VXI-11 or LXI | `TCPIP[board]::host address[::LAN device name][::INSTR]` | `TCPIP0::192.0.2.10::INSTR` |
| Ethernet, raw socket | `TCPIP[board]::host address::port::SOCKET` | `TCPIP0::192.0.2.10::5025::SOCKET` |

A `SOCKET` name gives raw TCP access to a port at the address, and a serial resource has no `::` part, because only one instrument connects to one serial interface.[^pyvisa-names] The [SCPI commands cheat sheet](../scpi-cheat-sheet.md) lists the same grammar next to its commands. The `192.0.2.x` addresses on this page are in a block reserved for documentation.[^rfc5737]

`ResourceManager.list_resources()` takes a regular-expression-like filter. Its default, `?*::INSTR`, hides `SOCKET` and `USB ... RAW` resources, and `?*` lists everything.[^pyvisa-communication] `open_resource()` returns an object of a class chosen from the name, such as `GPIBInstrument`, a subclass of the general `Resource`.[^pyvisa-communication]

## A simulated instrument

The definition below describes a simulated multimeter. Its `dialogues` are fixed query and response pairs, and its `properties` are dialogues with memory: a getter, a setter and the allowed values. The `resources` section binds three resource names to the one device, and `eom` gives the end-of-message characters for each bus type.[^pyvisa-sim-definitions] The `CURV?` command stands in for a trace such as an oscilloscope returns: an RC charging curve from 0 V toward 5 V, computed in Python and written into the file. `ResourceManager("<path>@sim")` loads a definition file.[^pyvisa-sim]

```{code-cell} ipython3
import math
import pathlib
import tempfile

import pyvisa

# Simulated instrument: a trace of 11 points, 5 V * (1 - exp(-t / 0.5 s)), at 0.2 s steps.
trace = ",".join(f"{5 * (1 - math.exp(-0.2 * i / 0.5)):.4f}" for i in range(11))

DEFINITION = f"""
spec: "1.1"
devices:
  dmm:
    eom:
      GPIB INSTR: {{q: "\\n", r: "\\n"}}
      ASRL INSTR: {{q: "\\n", r: "\\n"}}
      TCPIP SOCKET: {{q: "\\n", r: "\\n"}}
    error: '-113,"Undefined header"'
    dialogues:
      - q: "*IDN?"
        r: "SIMCO,DMM-1000,SN0001,1.0"
      - q: "*RST"
      - q: "READ?"
        r: "{{RANDOM(4.98, 5.02, 1):.5f}}"
      - q: "CURV?"
        r: "{trace}"
      - q: "BLOCK?"
        r: "BYTES(#14\\x10\\x20\\x30\\x40)"
    properties:
      range:
        default: 10
        getter: {{q: "VOLT:DC:RANG?", r: "{{:d}}"}}
        setter: {{q: "VOLT:DC:RANG {{:d}}"}}
        specs: {{valid: [1, 10, 100], type: int}}
resources:
  GPIB0::12::INSTR: {{device: dmm}}
  ASRL1::INSTR: {{device: dmm}}
  TCPIP0::192.0.2.10::5025::SOCKET: {{device: dmm}}
"""

workdir = pathlib.Path(tempfile.mkdtemp())  # keeps the file out of the repository
definition_file = workdir / "dmm.yaml"
definition_file.write_text(DEFINITION)

rm = pyvisa.ResourceManager(f"{definition_file}@sim")
print("default filter:", rm.list_resources())
print("filter '?*':   ", rm.list_resources("?*"))
```

The default filter omits the `SOCKET` resource.

## Write, read and query

`write` sends a message, `read` returns the next message, and `query` is a `write` followed by a `read`.[^pyvisa-communication] The instrument below is a GPIB instrument at primary address 12, so `open_resource` returns a `GPIBInstrument`. `*IDN?` is the IEEE 488.2 identification command. SCPI is a layer on top of IEEE 488.2, and the [SCPI cheat sheet](../scpi-cheat-sheet.md) lists its commands.[^wiki-scpi] The second block sets the range and takes a reading.

```{code-cell} ipython3
dmm = rm.open_resource(
    "GPIB0::12::INSTR", read_termination="\n", write_termination="\n"
)
print(type(dmm).__name__)
print(dmm.query("*IDN?"))  # manufacturer, model, serial number, firmware (simulated)

dmm.write("*RST")  # a command with no reply
print("range before:", dmm.query("VOLT:DC:RANG?"))
dmm.write("VOLT:DC:RANG 100")
print("range after: ", dmm.query("VOLT:DC:RANG?"))
reading = float(dmm.query("READ?"))  # replies are text, so convert them
print(f"reading: {reading:.3f} V")
```

## Termination, timeouts and errors

Messages are text, and an end character marks where one ends. For message-based instruments the `read_termination` and `write_termination` attributes must match the instrument, for example `'\n'` or `'\r'`. A mismatch is likely to show as a timeout error.[^pyvisa-communication] Serial links also need a matching baud rate; the PyVISA default is 9600.[^pyvisa-communication]

The `timeout` attribute is in milliseconds, and `None` removes the limit. An operation that exceeds it raises `VisaIOError`, which carries a code and an abbreviation.[^pyvisa-resources] A longer timeout, or `query_delay` between the write and the read, accommodates slow instruments.[^pyvisa-communication]

```{code-cell} ipython3
dmm.timeout = 200  # ms

try:
    dmm.write("*RST")  # *RST produces no reply, so the read waits and times out
    dmm.read()
except pyvisa.VisaIOError as error:
    print(error.abbreviation, error.error_code)

# This simulated device answers a malformed command with its configured error string
print(dmm.query("VOLT:DC:RANG 7"))  # 7 is not in the valid list
```

A real SCPI instrument keeps an error queue read with `SYSTem:ERRor?`; the [cheat sheet](../scpi-cheat-sheet.md) lists it with the error codes.

## Arrays: ASCII and binary values

An instrument returns an array, such as an oscilloscope trace, as comma-separated ASCII numbers or as a binary block. `query_ascii_values` splits the reply and converts each number to `float`, and `container=numpy.array` avoids the intermediate list.[^pyvisa-rvalues] `query_binary_values` takes a `datatype` named as in the `struct` module and an endianness (little-endian by default). It expects a block with an IEEE header by default; `header_fmt='hp'` and `'empty'` cover instruments with an HP header or none.[^pyvisa-rvalues]

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go

from learning.style import set_plotly_style

set_plotly_style()

dmm.timeout = 2000
sweep = dmm.query_ascii_values("CURV?", container=np.array)
block = dmm.query_binary_values("BLOCK?", datatype="B")  # block "#14" + 4 bytes
print("binary block:", block)

t = 0.2 * np.arange(len(sweep))
fig = go.Figure()
fig.add_scatter(x=t, y=sweep, mode="lines+markers", name="Simulated trace")
fig.update_xaxes(title_text="Time (s)")
fig.update_yaxes(title_text="Voltage (V)")
fig.update_layout(height=340)
fig.show()
```

For a reply in neither format, `read_raw` returns the bytes for custom parsing.[^pyvisa-rvalues]

## Closing

A resource holds a session handle. After `close()`, using the resource raises an exception.[^pyvisa-resources] The event-handling examples in the PyVISA documentation open resources in a `with` statement.[^pyvisa-events]

```{code-cell} ipython3
dmm.close()
rm.close()
```

## What GPIB adds

GPIB is a shared bus: up to 15 devices connect to one controller, each with a primary address from 0 to 30, and the cable can be up to 20 m in total. A controller assigns the roles on the bus, addressing one device as the talker and others as listeners, and only one controller can be in charge at a time.[^wiki-gpib] In a VISA name the address follows the board number: `GPIB1::10::INSTR` is the device at address 10 on the second interface board.[^pyvisa-names] The backend needs a driver for the interface board or adapter. Vendor VISA libraries may be limited to the vendor's own GPIB hardware, and `pyvisa-py` lists `linux-gpib` and `gpib-ctypes` as optional packages for GPIB.[^pyvisa-getting][^pyvisa-py]

## VISA in Nominal

[Bench bring-up with instro](../bench-bringup.md) connects simulated instruments to Nominal through instro. On a real bench, each instro driver takes the instrument's VISA resource name, such as `TCPIP::192.168.1.20::INSTR`.[^bench] Installing instro also installs PyVISA, `pyvisa-py` and pySerial, and its VISA transport calls PyVISA to open the resource and exchange text and raw bytes.[^instro-install][^instro-visa] Its category interfaces, such as power supplies and multimeters, sit above that transport, so the layers on this page are what its drivers use to reach the instrument. instro is under active development.[^instro-install] [instro: one maintained library for instruments](instro-overview.md) describes the library.

## Further reading

- [PyVISA documentation](https://pyvisa.readthedocs.io), [PyVISA-py](https://github.com/pyvisa/pyvisa-py) and [PyVISA-sim](https://pyvisa-sim.readthedocs.io).
- [Virtual instrument software architecture](https://en.wikipedia.org/wiki/Virtual_instrument_software_architecture), [GPIB](https://en.wikipedia.org/wiki/GPIB) (IEEE-488) and [Standard Commands for Programmable Instruments](https://en.wikipedia.org/wiki/Standard_Commands_for_Programmable_Instruments) on Wikipedia.
- [IVI Foundation specifications](https://www.ivifoundation.org/specifications/default.html), which host the VISA and SCPI documents.
- [SCPI commands cheat sheet](../scpi-cheat-sheet.md), [Serial ports and pySerial](serial-ports-pyserial.md) and [Instrument drivers: PyMeasure and QCoDeS](instrument-drivers.md).

## References

[^wiki-visa]: [Virtual instrument software architecture](https://en.wikipedia.org/wiki/Virtual_instrument_software_architecture), Wikipedia: VISA as a widely used API for communicating with instruments from a computer, an industry standard implemented by several vendors, interchangeable in principle, maintained by the IVI Foundation. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^pyvisa-index]: [PyVISA documentation, home page](https://pyvisa.readthedocs.io/en/latest/) and [README](https://github.com/pyvisa/pyvisa/blob/a2997728d484764fbd13c0157e4a98a74ceba103/README.rst): VISA as a standard defined in the mid-1990s for GPIB, VXI, PXI, serial, Ethernet and USB; PyVISA as a wrapper for VISA shared libraries and a front end for implementations such as PyVISA-py. MIT license. Accessed 2026-12-07.

[^pyvisa-getting]: [Installation](https://pyvisa.readthedocs.io/en/latest/introduction/getting.html), PyVISA documentation: the vendor-library backend, testing against NI-VISA and Keysight IO Libraries Suite, the bitness rule, and PyVISA-Py as a pure Python implementation of a subset of VISA. MIT license. Accessed 2026-12-07.

[^pyvisa-communication]: [Communicating with your instrument](https://pyvisa.readthedocs.io/en/latest/introduction/communication.html), PyVISA documentation: `ResourceManager`, backend selection and fallback, `list_resources` and its default filter, `query` as `write` plus `read`, termination characters, baud rate, `query_delay` and timeouts. MIT license. Accessed 2026-12-07.

[^pyvisa-names]: [VISA resource names](https://pyvisa.readthedocs.io/en/latest/introduction/names.html), PyVISA documentation: the grammar table adapted from the VISA manual, the default board, case-insensitivity and the example address strings. MIT license. Accessed 2026-12-07.

[^pyvisa-resources]: [Resources](https://pyvisa.readthedocs.io/en/latest/introduction/resources.html), PyVISA documentation: the `session` handle, the exception after `close()`, and the `timeout` attribute in milliseconds. MIT license. Accessed 2026-12-07.

[^pyvisa-rvalues]: [Reading and writing values](https://pyvisa.readthedocs.io/en/latest/introduction/rvalues.html), PyVISA documentation: `query_ascii_values`, `query_binary_values`, `container`, `datatype`, `is_big_endian`, `header_fmt` and `read_raw`. MIT license. Accessed 2026-12-07.

[^pyvisa-events]: [Event handling](https://pyvisa.readthedocs.io/en/latest/introduction/event_handling.html), PyVISA documentation: examples that open a resource in a `with` statement. MIT license. Accessed 2026-12-07.

[^pyvisa-sim]: [PyVISA-sim: Simulator backend for PyVISA](https://pyvisa.readthedocs.io/projects/pyvisa-sim/en/latest/), PyVISA-sim documentation: a backend that simulates devices, selected with `@sim`, and a definition file loaded by prepending its path to `@sim`. MIT license. Accessed 2026-12-07.

[^pyvisa-sim-definitions]: [Building your own simulated instruments](https://pyvisa.readthedocs.io/projects/pyvisa-sim/en/latest/definitions.html), PyVISA-sim documentation: `eom`, `error`, `dialogues`, `properties`, `specs`, the `RANDOM` and `BYTES` directives and the `resources` section. MIT license. Accessed 2026-12-07.

[^pyvisa-py]: [PyVISA-py README](https://github.com/pyvisa/pyvisa-py/blob/main/README.rst): a pure Python backend for serial, USB, GPIB and Ethernet, with PySerial, PyUSB and GPIB packages as optional requirements. MIT license. Accessed 2026-12-07.

[^wiki-gpib]: [GPIB](https://en.wikipedia.org/wiki/GPIB), Wikipedia (the IEEE-488 article redirects here): HP-IB, IEEE 488 in 1975, primary addresses 0 to 30, up to 15 devices on a bus of up to 20 m, talkers, listeners and the controller in charge. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-scpi]: [Standard Commands for Programmable Instruments](https://en.wikipedia.org/wiki/Standard_Commands_for_Programmable_Instruments), Wikipedia: SCPI as a layer on top of IEEE 488.2 that leaves the physical layer undefined. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^rfc5737]: [RFC 5737, IPv4 Address Blocks Reserved for Documentation](https://www.rfc-editor.org/rfc/rfc5737): the block 192.0.2.0/24 (TEST-NET-1) is reserved for documentation. Accessed 2026-12-07.

[^bench]: [Bench bring-up with instro](../bench-bringup.md), Nominal Learning: an instro driver constructed with the instrument's VISA address.

[^instro-install]: [instro installation guide](https://instro.nominal.io/installation/), instro documentation: the VISA section lists the `pyvisa`, `pyvisa-py` and `pyserial` packages that installing instro also installs. The documentation marks its Software Defined Radio category as new and available only in the unstable package ([instro SDR page](https://instro.nominal.io/sdr/)). Accessed 2026-12-07.

[^instro-visa]: [VisaDriver](https://instro.nominal.io/library/transports/visa/), instro documentation: the VISA transport, which uses PyVISA and which instro's built-in SCPI instrument drivers sit on top of. Accessed 2026-12-07.
