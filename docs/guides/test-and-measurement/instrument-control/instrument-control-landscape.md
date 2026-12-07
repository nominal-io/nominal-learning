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

# 1. The Python instrument control ecosystem
{.lead}
Python instrument control is the operation of instruments from Python programs through a stack of layers, and six open-source projects cover parts of that stack and overlap.

{download}`This page as a notebook <instrument-control-landscape.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md).

## Overview

An {gloss}`instrument` such as a multimeter, a power supply or an oscilloscope is a device that a computer controls over a {gloss}`communications bus`. Automatic test equipment (ATE) is any apparatus that uses automation to run measurements on a {gloss}`DUT <device under test>` and evaluate the results, from a computer-controlled multimeter to a system of dozens of instruments.[^wiki-ate] Python programs reach instruments through a stack of layers, and each of the six projects in this series occupies one or more of them.

```{raw} html
<svg viewBox="0 0 1030 486" role="img" aria-label="Eight layers from a data platform at the top to the instrument at the bottom, with the projects that occupy each layer and a bar for the layers instro covers, solid where it supports a layer and dotted where one is being added" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="ic-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <!-- layer names -->
  <rect x="30" y="4" width="270" height="46" rx="8" stroke-width="3"/>
  <rect x="30" y="58" width="270" height="46" rx="8"/>
  <rect x="30" y="112" width="270" height="46" rx="8"/>
  <rect x="30" y="166" width="270" height="46" rx="8"/>
  <rect x="30" y="220" width="270" height="46" rx="8"/>
  <rect x="30" y="274" width="270" height="46" rx="8"/>
  <rect x="30" y="328" width="270" height="46" rx="8"/>
  <rect x="30" y="382" width="270" height="46" rx="8" stroke-width="3"/>
  <g fill="currentColor" stroke="none">
    <text x="165" y="33" text-anchor="middle" font-weight="600">Data platform</text>
    <text x="165" y="87" text-anchor="middle" font-weight="600">Test sequencing</text>
    <text x="165" y="141" text-anchor="middle" font-weight="600">Experiments and datasets</text>
    <text x="165" y="195" text-anchor="middle" font-weight="600">Instrument drivers</text>
    <text x="165" y="249" text-anchor="middle" font-weight="600">Message layer</text>
    <text x="165" y="303" text-anchor="middle" font-weight="600">Transport libraries</text>
    <text x="165" y="357" text-anchor="middle" font-weight="600">Bus or transport</text>
    <text x="165" y="411" text-anchor="middle" font-weight="600">Instrument</text>
  </g>
  <!-- occupants -->
  <g fill="currentColor" stroke="none">
    <text x="330" y="33">Nominal</text>
    <text x="330" y="87">OpenHTF; instro (being added)</text>
    <text x="330" y="141">PyMeasure, QCoDeS</text>
    <text x="330" y="195">PyMeasure, QCoDeS, instro</text>
    <text x="330" y="249">SCPI, others (Modbus, OPC UA)</text>
    <text x="330" y="303">pySerial, PyVISA (with a VISA backend)</text>
    <text x="330" y="357">RS-232 / serial, USB, GPIB (IEEE-488), Ethernet / LXI</text>
    <text x="330" y="411">multimeter, power supply, oscilloscope, ...</text>
  </g>
  <!-- instro publishers reach the platform -->
  <path d="M760 168V54" opacity=".7" marker-end="url(#ic-arrow)"/>
  <text x="772" y="118" fill="currentColor" stroke="none" font-size="13" opacity=".8">instro publishers</text>
  <!-- instro scope: solid beside the layers it supports, dotted beside the layers being added -->
  <path d="M940 320V166" stroke-width="4"/>
  <path d="M940 166V58" stroke-width="4" stroke-dasharray="1 9" stroke-linecap="round"/>
  <text x="952" y="193" fill="currentColor" stroke="none" font-weight="600">instro</text>
  <text x="30" y="472" fill="currentColor" stroke="none" font-size="13" opacity=".8">Solid bar: layers instro supports. Dotted: layers being added.</text>
  <!-- direction -->
  <path d="M14 8V424" opacity=".5" marker-end="url(#ic-arrow)"/>
</svg>
```

The layers run from the Python program at the top to the hardware at the bottom. The bar at the right marks the layers instro supports, solid, and the layers being added, dotted.

## From the instrument to the message

Several bus types connect an instrument to a computer. RS-232 is a standard for serial transmission that defines signals, connectors and electrical characteristics.[^wiki-rs232] GPIB, the General Purpose Interface Bus, is a short-range parallel bus that Hewlett-Packard developed for test equipment and IEEE 488.1 standardized.[^wiki-gpib]

Above the bus sits the message layer. Standard Commands for Programmable Instruments (SCPI) defines a common syntax and command structure for programmable test instruments. It does not define the physical link and runs over GPIB, RS-232, USB and Ethernet.[^wiki-scpi] Transport libraries move the bytes. pySerial encapsulates access to the serial port.[^pyserial-readme] PyVISA is a Python package for the Virtual Instrument Software Architecture (VISA),[^wiki-visa] a specification for programming instrumentation over GPIB, serial, Ethernet, USB and other interfaces. It wraps a vendor's VISA library or an implementation such as PyVISA-Py.[^pyvisa-home][^pyvisa-intro] [Serial ports and pySerial](serial-ports-pyserial.md) and [VISA, SCPI and PyVISA](visa-and-pyvisa.md) cover these layers.

## The six projects

**pySerial** occupies only the transport-library layer.[^pyserial-readme] **PyVISA** controls measurement devices independently of the interface, whether GPIB, RS-232, USB or Ethernet.[^pyvisa-home]

**PyMeasure** has two independent parts: a repository of instrument classes and a system for running experiment procedures.[^pymeasure-readme] **QCoDeS** is a data acquisition framework from the Copenhagen, Delft, Sydney and Microsoft quantum computing consortium, with the stated goal of a common framework for physics experiments.[^qcodes-readme]

**OpenHTF** is a library that removes boilerplate from hardware test setup and execution. A test is a series of phases on a DUT, and measurements carry a pass/fail specification.[^openhtf-readme]

**instro** is Nominal's open-source Python library for interfacing with test equipment. It presents one typed API with vendor-agnostic virtual instruments, and publishers stream their data to a file, to Nominal or to a destination of the user's own.[^instro-index] Its SCPI drivers use a VISA transport, and it wraps PyMeasure and QCoDeS instruments so that their readings go through the same publishers.[^instro-transports][^instro-pymeasure] Test sequencing and a user interface are being added to instro.[^instro-sequencer]

| Project | Layer | License |
|---|---|---|
| pySerial | Transport library | BSD-style[^pyserial-license] |
| PyVISA | Transport library, message layer | MIT[^pyvisa-license] |
| PyMeasure | Instrument drivers, experiments | MIT[^pymeasure-license] |
| QCoDeS | Instrument drivers, experiments, datasets | MIT[^qcodes-license] |
| OpenHTF | Test sequencing | Apache-2.0[^openhtf-license] |
| instro | Transports, drivers, publishers | Apache-2.0[^instro-license] |

## Overlap

PyMeasure, QCoDeS and instro each provide instrument drivers, so one instrument can have a driver in more than one of them. PyMeasure and QCoDeS also each run sweeps and record results, with different data models; [Procedures, sweeps and datasets](experiments-and-datasets.md) compares them. instro was built in response to this fragmentation, and [instro](instro-overview.md) describes its approach.[^instro-index]

## Reading guide

- [2. Serial ports and pySerial](serial-ports-pyserial.md): RS-232 and serial transport.
- [3. VISA, SCPI and PyVISA](visa-and-pyvisa.md): VISA and the SCPI message layer.
- [4. Instrument drivers](instrument-drivers.md): PyMeasure and QCoDeS drivers.
- [5. Procedures, sweeps and datasets](experiments-and-datasets.md): experiments and datasets.
- [6. Test sequencing with OpenHTF](test-sequencing-openhtf.md): test sequencing.
- [7. instro](instro-overview.md): one driver library with publishers to a data platform.

## The ecosystem in Nominal

Nominal is the data platform at the top of the stack. instro's publishers send each reading to a file or to Nominal, and [Bench bring-up with instro](../bench-bringup.md) connects three simulated instruments to Nominal this way.

## Further reading

- [Python Lab Automation Landscape](https://github.com/pymeasure/python-lab-automation-landscape), a catalog of Python packages for lab automation.
- Wikipedia: [GPIB](https://en.wikipedia.org/wiki/GPIB), [Standard Commands for Programmable Instruments](https://en.wikipedia.org/wiki/Standard_Commands_for_Programmable_Instruments) and [Virtual instrument software architecture](https://en.wikipedia.org/wiki/Virtual_instrument_software_architecture).
- [The SCPI Standard](https://www.ivifoundation.org/About-IVI/scpi.html) on the IVI Foundation site.
- [instro's supported instruments](https://instro.nominal.io/instruments/) and the [SCPI commands cheat sheet](../scpi-cheat-sheet.md).

## References

[^wiki-ate]: [Automatic test equipment](https://en.wikipedia.org/wiki/Automatic_test_equipment), Wikipedia: any apparatus that performs tests on a device under test using automation to perform measurements and evaluate results, from a computer-controlled digital multimeter to a system of many instruments. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-rs232]: [RS-232](https://en.wikipedia.org/wiki/RS-232), Wikipedia: a standard introduced in 1960 for serial transmission of data, defining signals, connectors and electrical characteristics, still used in scientific instruments where a short-range, point-to-point, low-speed link is adequate. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-gpib]: [GPIB](https://en.wikipedia.org/wiki/GPIB), Wikipedia (the IEEE-488 article redirects here): a short-range, eight-bit parallel, multi-master interface bus developed by Hewlett-Packard and standardized as IEEE 488.1; newer standards have largely replaced it for computer use, but test equipment still uses it. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-scpi]: [Standard Commands for Programmable Instruments](https://en.wikipedia.org/wiki/Standard_Commands_for_Programmable_Instruments), Wikipedia: a standard for syntax and commands for programmable test and measurement devices; the physical layer is not defined, and SCPI can be used with GPIB, RS-232, RS-422, RS-485, USB, Ethernet and others. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^pyserial-readme]: [pySerial README](https://github.com/pyserial/pyserial/blob/master/README.rst) and [pySerial documentation](https://pyserial.readthedocs.io): the module encapsulates access to the serial port, with backends for Windows, macOS, Linux and BSD, and the `serial` module selects the appropriate one. Accessed 2026-12-07.

[^wiki-visa]: [Virtual instrument software architecture](https://en.wikipedia.org/wiki/Virtual_instrument_software_architecture), Wikipedia: an industry-standard API for communicating with instruments from a computer, implemented by several companies including Keysight, National Instruments, Rohde & Schwarz and Tektronix. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^pyvisa-home]: [PyVISA: Control your instruments with Python](https://pyvisa.readthedocs.io/en/latest/), PyVISA documentation, general overview: a package for controlling measurement devices independently of the interface (GPIB, RS232, USB, Ethernet); VISA is a standard for configuring, programming and troubleshooting instrumentation systems comprising GPIB, VXI, PXI, serial, Ethernet and USB interfaces. Accessed 2026-12-07. Licensed MIT.

[^pyvisa-intro]: [PyVISA README](https://github.com/pyvisa/pyvisa/blob/main/README.rst): PyVISA is a wrapper for VISA shared libraries and can also front other VISA implementations such as PyVISA-Py; the VISA specification was defined in the middle of the 1990s. Accessed 2026-12-07. Licensed MIT.

[^pymeasure-readme]: [PyMeasure README](https://github.com/pymeasure/pymeasure/blob/master/README.rst): the package contains a repository of instrument classes and a system for running experiment procedures, with graphical interfaces for live data and queues of experiments; both parts are independent. Accessed 2026-12-07. Licensed MIT.

[^qcodes-readme]: [QCoDeS README](https://github.com/QCoDeS/Qcodes/blob/main/README.rst) and the [QCoDeS documentation home](https://microsoft.github.io/Qcodes/): a Python-based data acquisition framework developed by the Copenhagen, Delft, Sydney and Microsoft quantum computing consortium, developed to serve nanoelectronic device experiments without being limited to them; the stated goal is a common framework for physics experiments. Accessed 2026-12-07. Licensed MIT.

[^openhtf-readme]: [OpenHTF README](https://github.com/google/openhtf/blob/master/README.md): "the open-source hardware testing framework"; abstractions that remove boilerplate from hardware test setup and execution; useful from the lab bench to the manufacturing floor; nomenclature of DUT, test, station, phase, measurement, attachment and plug; "not an official Google product". Accessed 2026-12-07. Licensed Apache-2.0.

[^instro-index]: [instro](https://instro.nominal.io), instro documentation, "Purpose" section: "The python ecosystem for test and measurement is fragmented and redundant." instro provides virtual instruments that are vendor-agnostic and uses Publishers to stream data to a file, Nominal or a destination of the user's own. Accessed 2026-12-07. Licensed Apache-2.0.

[^instro-transports]: [Transports](https://instro.nominal.io/library/transports/overview/), instro documentation: `VisaDriver` handles VISA-attached instruments over GPIB, USB-TMC, TCP/IP and RS-232/RS-485 and is "the transport every shipped SCPI driver sits on". Accessed 2026-12-07. Licensed Apache-2.0.

[^instro-pymeasure]: [Pymeasure Instruments](https://instro.nominal.io/library/pymeasure/) and [QCoDeS Instruments](https://instro.nominal.io/library/qcodes/), instro documentation: commands and readings of a PyMeasure or QCoDeS instrument can be published through any instro publisher without changing the drivers. Accessed 2026-12-07. Licensed Apache-2.0.

[^instro-sequencer]: [Test sequences with OpenHTF](https://github.com/nominal-io/instro/blob/feat-openhtf-sequencer/docs/library/sequencer.md), instro guide: the optional package `instro[openhtf]` adds `as_plug`, `InstroPlug` and `PublisherOutput`. Accessed 2026-12-07. Licensed Apache-2.0.

[^pyserial-license]: [pySerial LICENSE.txt](https://github.com/pyserial/pyserial/blob/master/LICENSE.txt): "Copyright (c) 2001-2020 Chris Liechti", with the conditions of a BSD-style license. Accessed 2026-12-07.

[^pyvisa-license]: [PyVISA LICENSE](https://github.com/pyvisa/pyvisa/blob/main/LICENSE), "The MIT License". Accessed 2026-12-07.

[^pymeasure-license]: [PyMeasure LICENSE.txt](https://github.com/pymeasure/pymeasure/blob/master/LICENSE.txt), MIT permission notice, "Copyright (c) 2013-2026 PyMeasure Developers". Accessed 2026-12-07.

[^qcodes-license]: [QCoDeS LICENSE](https://github.com/QCoDeS/Qcodes/blob/main/LICENSE), "MIT License", copyright 2015-2023 by Microsoft Corporation and Københavns Universitet. Accessed 2026-12-07.

[^openhtf-license]: [OpenHTF LICENSE](https://github.com/google/openhtf/blob/master/LICENSE), Apache License 2.0. Accessed 2026-12-07.

[^instro-license]: [instro LICENSE](https://github.com/nominal-io/instro/blob/main/LICENSE), Apache License 2.0. Accessed 2026-12-07.
