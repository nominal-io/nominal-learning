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
Python instrument control is the operation of instruments from Python programs through a stack of layers: the instrument, the bus that connects it, a library that moves bytes over that bus, the commands the instrument understands, drivers that wrap those commands, and software for experiments and test sequences. Six open-source projects cover parts of this stack, and they overlap.

{download}`This page as a notebook <instrument-control-landscape.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code only reads package metadata and requires no instrument.

## Overview

An {gloss}`instrument` such as a multimeter, a power supply or an oscilloscope is a device that a computer controls over a {gloss}`communications bus`. Automatic test equipment (ATE) is any apparatus that uses automation to run measurements on a {gloss}`DUT <device under test>` and evaluate the results, from a computer-controlled multimeter to a system of dozens of instruments.[^wiki-ate] Python programs reach instruments through a stack of layers, and each of the six projects in this series occupies one or more of them.

```{raw} html
<svg viewBox="0 0 1030 486" role="img" aria-label="Eight layers from a data platform at the top to the instrument at the bottom, with the projects that occupy each layer and a bar for the layers instro covers" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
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
    <text x="330" y="87">OpenHTF; instro (in review)</text>
    <text x="330" y="141">PyMeasure, QCoDeS</text>
    <text x="330" y="195">PyMeasure, QCoDeS, instro</text>
    <text x="330" y="249">SCPI, others (Modbus, OPC UA)</text>
    <text x="330" y="303">pySerial, PyVISA (with a VISA backend)</text>
    <text x="330" y="357">RS-232 / serial, USB, GPIB (IEEE-488), Ethernet / LXI</text>
    <text x="330" y="411">multimeter, power supply, oscilloscope, ...</text>
  </g>
  <!-- instro publishers reach the platform -->
  <path d="M760 168V54" stroke-dasharray="6 5" opacity=".7" marker-end="url(#ic-arrow)"/>
  <text x="772" y="118" fill="currentColor" stroke="none" font-size="13" opacity=".8">instro publishers</text>
  <!-- instro scope: solid = available, dashed = in review -->
  <g stroke-width="4">
    <path d="M940 170V208M940 278V316"/>
    <path d="M940 62V100" stroke-dasharray="6 5"/>
  </g>
  <text x="952" y="141" fill="currentColor" stroke="none" font-weight="600">instro</text>
  <text x="30" y="472" fill="currentColor" stroke="none" font-size="13" opacity=".8">instro bar: solid = available, dashed = in review. A user interface is in development.</text>
  <!-- direction -->
  <path d="M14 8V424" opacity=".5" marker-end="url(#ic-arrow)"/>
</svg>
```

The layers run from the Python program at the top to the hardware at the bottom. PyMeasure and QCoDeS each provide drivers and a system for experiments, and PyVISA covers the transport and the start of the message layer. The bar at the right marks the layers that instro's components cover.

## From the instrument to the message

```{figure} images/bench-oscilloscope-dmm-psu.jpg
:alt: A bench with a Keysight InfiniiVision oscilloscope showing several traces, a handheld multimeter at left, and a bench power supply below the oscilloscope, connected by probes and leads
:width: 70%
:align: center

Bench instruments: an oscilloscope, a multimeter and a power supply. Photo by Radarvector, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Keysight_InfiniiVision_DSOX_4024A_and_digital_multimeter_and_power_supply_in_laboratory_use.jpg).
```

Several bus types connect an instrument to a computer. RS-232 is a standard for serial transmission that defines signals, connectors and electrical characteristics.[^wiki-rs232] GPIB, the General Purpose Interface Bus, is a short-range, eight-bit parallel bus that Hewlett-Packard developed for test equipment and IEEE 488.1 standardized.[^wiki-gpib] LXI defines how test and measurement applications use Ethernet.[^wiki-lxi]

Above the bus sits the message layer. Standard Commands for Programmable Instruments (SCPI) defines a common syntax, command structure and data formats for programmable test instruments. It does not define the physical link: it was created for GPIB and also runs over RS-232, USB and Ethernet.[^wiki-scpi] Some devices use other protocols; instro's documentation lists clients for Modbus, EtherNet/IP and OPC UA.[^instro-protocols] [VISA, SCPI and PyVISA](visa-and-pyvisa.md) covers SCPI in this series, and the [SCPI commands cheat sheet](../scpi-cheat-sheet.md) lists commands.

Transport libraries move the bytes. pySerial encapsulates access to the serial port, with backends for Windows, macOS, Linux and BSD.[^pyserial-readme] PyVISA is a Python package for the Virtual Instrument Software Architecture (VISA),[^wiki-visa] a specification from the mid-1990s for configuring, programming and troubleshooting instrumentation over GPIB, VXI, PXI, serial, Ethernet and USB.[^pyvisa-home] It wraps a vendor's VISA shared library or another implementation, such as PyVISA-Py, which is written in Python.[^pyvisa-intro] [Serial ports and pySerial](serial-ports-pyserial.md) covers the serial path.

## The six projects

**pySerial** is a module that encapsulates access to the serial port.[^pyserial-readme] It occupies only the transport-library layer.

**PyVISA** is a Python package that controls measurement devices independently of the interface, whether GPIB, RS-232, USB or Ethernet. Its documentation observes that instruments use many protocols over many bus systems, so a programmer otherwise has to find libraries that support both the device and its bus.[^pyvisa-home]

**PyMeasure** is a package for setting up and running scientific measurements. Its two independent parts are a repository of instrument classes and a system for running experiment procedures, with graphical interfaces for live plotting and queues of experiments.[^pymeasure-readme] Its object-oriented approach hides low-level SCPI and GPIB commands, and instruments reached through VISA use PyVISA.[^pymeasure-intro]

**QCoDeS** is a Python-based data acquisition framework developed by the Copenhagen, Delft, Sydney and Microsoft quantum computing consortium for nanoelectronic device experiments, without being limited to them. Its stated goal is a common framework for physics experiments.[^qcodes-readme] Its dataset layer stores runs in an SQLite database.[^qcodes-dataset]

**OpenHTF** is a Python library with abstractions that remove boilerplate from hardware test setup and execution. It is not an official Google product. A test is a series of steps on a DUT: the steps are phases, measurements carry a pass/fail specification, and a plug is code that lets a test interact with a DUT or with test equipment.[^openhtf-readme]

**instro** is an open-source Python library for interfacing with test equipment. Its documentation states that "the python ecosystem for test and measurement is fragmented and redundant," and presents one typed API with vendor-agnostic virtual instruments, whose data streams through publishers to a file, to Nominal or to a destination of the user's own.[^instro-index] Its shipped SCPI drivers use a VISA transport, and it can wrap PyMeasure and QCoDeS instruments so that their commands and readings go through the same publishers.[^instro-transports][^instro-pymeasure] instro is under construction: its documentation marks the Software Defined Radio category as new and available only in the unstable package, with no vendor drivers shipped.[^instro-sdr] An open pull request proposes test sequencing, and a user interface is in development.

## Comparison

| Project | Layer | License | Without hardware |
|---|---|---|---|
| pySerial | Transport library | BSD-style[^pyserial-license] | `loop://` URL handler, a loopback connection for testing[^pyserial-loop] |
| PyVISA | Transport library, message layer | MIT[^pyvisa-license] | `sim` backend in `pyvisa-shell`[^pyvisa-shell] |
| PyMeasure | Instrument drivers, experiments | MIT[^pymeasure-license] | `ProtocolAdapter` simulates the communication and checks the messages sent[^pymeasure-tests] |
| QCoDeS | Instrument drivers, experiments, datasets | MIT[^qcodes-license] | Dummy instruments in `qcodes.instrument_drivers.mock_instruments`[^qcodes-15min] |
| OpenHTF | Test sequencing | Apache-2.0[^openhtf-license] | The README describes no simulator[^openhtf-readme] |
| instro | Transports and drivers (available; software defined radio unstable[^instro-sdr]), publishers (available), test sequencing (in review[^instro-pr]), user interface (in development) | Apache-2.0[^instro-license] | In-process virtual drivers and local SCPI simulators on a TCP socket[^instro-sim] |

## Overlap and fragmentation

PyMeasure, QCoDeS and instro each provide instrument drivers, so one instrument can have a driver in more than one of them. The instro documentation keeps a database of drivers by library. Its snapshot at the commit read holds 37 records for instro, 186 for PyMeasure and 138 for QCoDeS.[^instro-snapshot] These count driver records, not distinct instruments.

PyMeasure's procedures and QCoDeS's measurements both run a sweep of settings and record the results, with different data models: PyMeasure's plotter reads the latest data from a results file, and QCoDeS records runs in a database.[^pymeasure-graphical] [Procedures, sweeps and datasets](experiments-and-datasets.md) compares them. PyVISA and pySerial overlap only at RS-232, which PyVISA lists among its interfaces and pySerial handles directly.

The instro documentation gives this fragmentation as its reason for existing.[^instro-index] [instro: one maintained library for instruments](instro-overview.md) describes its approach. OpenHTF sequences a test and judges pass or fail.[^openhtf-readme] An open pull request proposes OpenHTF-based sequencing for instro: `as_plug` turns an instro instrument class into an OpenHTF plug, and `PublisherOutput` sends each phase measurement, phase outcome and test outcome to an instro publisher.[^instro-pr] The sequencer is built on OpenHTF and does not replace it. The main branch documentation read has no sequencer.

The cell below prints the installed version of each project from package metadata. No instrument is opened.

```{code-cell} ipython3
from importlib.metadata import version

for name in ["pyserial", "pyvisa", "pymeasure", "qcodes", "openhtf", "instro"]:
    print(f"{name:10s} {version(name)}")
```

## Reading guide

The other pages of the series cover one layer each.

| Page | Layer covered |
|---|---|
| [2. Serial ports and pySerial](serial-ports-pyserial.md) | RS-232 and the serial transport library |
| [3. VISA, SCPI and PyVISA](visa-and-pyvisa.md) | VISA transport library and the SCPI message layer |
| [4. Instrument drivers: PyMeasure and QCoDeS](instrument-drivers.md) | Instrument drivers |
| [5. Procedures, sweeps and datasets](experiments-and-datasets.md) | Experiments and datasets |
| [6. Test sequencing with OpenHTF](test-sequencing-openhtf.md) | Test sequencing |
| [7. instro: one maintained library for instruments](instro-overview.md) | A single driver library with publishers to a data platform |

The background guides [Sensors and instrumentation](../../sensors-and-instrumentation.md), [Bus protocols](../../communications-and-networking/bus-protocols.md) and [Introduction to measurement](../../introduction-to-measurement.md) cover the hardware side of the stack.

## The ecosystem in Nominal

Nominal is the data platform at the top of the stack. instro's publishers send each reading to a file or to Nominal, and [Bench bring-up with instro](../bench-bringup.md) connects three simulated instruments to Nominal this way.

## Further reading

- [Python Lab Automation Landscape](https://github.com/pymeasure/python-lab-automation-landscape), a catalog of Python packages for lab automation that PyMeasure's documentation lists among its related projects.
- Wikipedia: [GPIB](https://en.wikipedia.org/wiki/GPIB) (also reached as IEEE-488), [Standard Commands for Programmable Instruments](https://en.wikipedia.org/wiki/Standard_Commands_for_Programmable_Instruments), [Virtual instrument software architecture](https://en.wikipedia.org/wiki/Virtual_instrument_software_architecture), [RS-232](https://en.wikipedia.org/wiki/RS-232), [Universal asynchronous receiver-transmitter](https://en.wikipedia.org/wiki/Universal_asynchronous_receiver-transmitter), [LAN eXtensions for Instrumentation](https://en.wikipedia.org/wiki/LAN_eXtensions_for_Instrumentation) and [Automatic test equipment](https://en.wikipedia.org/wiki/Automatic_test_equipment).
- [The SCPI Standard](https://www.ivifoundation.org/About-IVI/scpi.html) on the IVI Foundation site.
- Project documentation: [pySerial](https://pyserial.readthedocs.io), [PyVISA](https://pyvisa.readthedocs.io), [PyMeasure](https://pymeasure.readthedocs.io), [QCoDeS](https://microsoft.github.io/Qcodes/), [OpenHTF](https://github.com/google/openhtf) and [instro](https://instro.nominal.io).
- [instro's supported instruments](https://instro.nominal.io/instruments/) and [SCPI commands cheat sheet](../scpi-cheat-sheet.md).

## References

[^wiki-ate]: [Automatic test equipment](https://en.wikipedia.org/wiki/Automatic_test_equipment), Wikipedia: any apparatus that performs tests on a device under test using automation to perform measurements and evaluate results, from a computer-controlled digital multimeter to a system of many instruments. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-rs232]: [RS-232](https://en.wikipedia.org/wiki/RS-232), Wikipedia: a standard introduced in 1960 for serial transmission of data, defining signals, connectors and electrical characteristics, still used in scientific instruments where a short-range, point-to-point, low-speed link is adequate. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).


[^wiki-gpib]: [GPIB](https://en.wikipedia.org/wiki/GPIB), Wikipedia (the IEEE-488 article redirects here): a short-range, eight-bit parallel, multi-master interface bus developed by Hewlett-Packard and standardized as IEEE 488.1; newer standards have largely replaced it for computer use, but test equipment still uses it. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-lxi]: [LAN eXtensions for Instrumentation](https://en.wikipedia.org/wiki/LAN_eXtensions_for_Instrumentation), Wikipedia: a standard defining communication protocols for instrumentation and data acquisition systems using Ethernet. The article carries banners asking for more citations, so it is cited for the definition only. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-scpi]: [Standard Commands for Programmable Instruments](https://en.wikipedia.org/wiki/Standard_Commands_for_Programmable_Instruments), Wikipedia: a standard for syntax and commands for programmable test and measurement devices; the physical layer is not defined, and SCPI can be used with GPIB, RS-232, RS-422, RS-485, USB, Ethernet and others. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-visa]: [Virtual instrument software architecture](https://en.wikipedia.org/wiki/Virtual_instrument_software_architecture), Wikipedia: an industry-standard API for communicating with instruments from a computer, implemented by several companies including Keysight, National Instruments, Rohde & Schwarz and Tektronix. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^pyvisa-home]: [PyVISA: Control your instruments with Python](https://pyvisa.readthedocs.io/en/latest/), PyVISA documentation, general overview: a package for controlling measurement devices independently of the interface (GPIB, RS232, USB, Ethernet); VISA is a standard for configuring, programming and troubleshooting instrumentation systems comprising GPIB, VXI, PXI, serial, Ethernet and USB interfaces. Accessed 2026-12-07. Licensed MIT.

[^pyvisa-intro]: [PyVISA README](https://github.com/pyvisa/pyvisa/blob/main/README.rst): PyVISA is a wrapper for VISA shared libraries and can also front other VISA implementations such as PyVISA-Py; the VISA specification was defined in the middle of the 1990s. Accessed 2026-12-07. Licensed MIT.

[^pyvisa-license]: [PyVISA LICENSE](https://github.com/pyvisa/pyvisa/blob/main/LICENSE), "The MIT License". Accessed 2026-12-07.

[^pyvisa-shell]: [PyVISA shell](https://pyvisa.readthedocs.io/en/latest/introduction/shell.html), PyVISA documentation: `pyvisa-shell -b sim` uses the simulated backend, for example to test its configuration. Accessed 2026-12-07. Licensed MIT.

[^pyserial-readme]: [pySerial README](https://github.com/pyserial/pyserial/blob/master/README.rst) and [pySerial documentation](https://pyserial.readthedocs.io): the module encapsulates access to the serial port, with backends for Windows, macOS, Linux and BSD, and the `serial` module selects the appropriate one. Accessed 2026-12-07.

[^pyserial-license]: [pySerial LICENSE.txt](https://github.com/pyserial/pyserial/blob/master/LICENSE.txt): "Copyright (c) 2001-2020 Chris Liechti", with the conditions of a BSD-style license. Accessed 2026-12-07.

[^pyserial-loop]: [URL Handlers](https://pyserial.readthedocs.io/en/latest/url_handlers.html), pySerial documentation: `loop://` simulates a loop-back connection (RX to TX, RTS to CTS, DTR to DSR) that can be used to test applications. Accessed 2026-12-07. BSD-style license.

[^pymeasure-readme]: [PyMeasure README](https://github.com/pymeasure/pymeasure/blob/master/README.rst): the package contains a repository of instrument classes and a system for running experiment procedures, with graphical interfaces for live data and queues of experiments; both parts are independent. Accessed 2026-12-07. Licensed MIT.

[^pymeasure-intro]: [Introduction](https://pymeasure.readthedocs.io/en/latest/introduction.html), PyMeasure documentation: an object-oriented approach that hides low-level SCPI and GPIB commands; instruments with VISA are supported through the PyVISA package, and Prologix GPIB adapters are also supported. Accessed 2026-12-07. Licensed MIT.

[^pymeasure-license]: [PyMeasure LICENSE.txt](https://github.com/pymeasure/pymeasure/blob/master/LICENSE.txt), MIT permission notice, "Copyright (c) 2013-2026 PyMeasure Developers". Accessed 2026-12-07.

[^pymeasure-tests]: [Testing](https://pymeasure.readthedocs.io/en/latest/dev/adding_instruments/tests.html), PyMeasure documentation: the `expected_protocol` context manager, using a `ProtocolAdapter` internally, simulates the communication with a device and verifies the sent and received messages. Accessed 2026-12-07. Licensed MIT.

[^qcodes-readme]: [QCoDeS README](https://github.com/QCoDeS/Qcodes/blob/main/README.rst) and the [QCoDeS documentation home](https://microsoft.github.io/Qcodes/): a Python-based data acquisition framework developed by the Copenhagen, Delft, Sydney and Microsoft quantum computing consortium, developed to serve nanoelectronic device experiments without being limited to them; the stated goal is a common framework for physics experiments. Accessed 2026-12-07. Licensed MIT.

[^qcodes-dataset]: [DataSet introduction](https://microsoft.github.io/Qcodes/dataset/introduction.html), QCoDeS documentation: the DataSet is linked to an SQLite database; the database holds experiments that hold datasets, each of which is one run. Accessed 2026-12-07. Licensed MIT.

[^qcodes-license]: [QCoDeS LICENSE](https://github.com/QCoDeS/Qcodes/blob/main/LICENSE), "MIT License", copyright 2015-2023 by Microsoft Corporation and Københavns Universitet. Accessed 2026-12-07.

[^qcodes-15min]: [15 minutes to QCoDeS](https://microsoft.github.io/Qcodes/examples/basic_examples/15_minutes_to_QCoDeS.html), QCoDeS documentation: a notebook that runs simple measurements with dummy instruments, imported from `qcodes.instrument_drivers.mock_instruments`. Accessed 2026-12-07. Licensed MIT.

[^openhtf-readme]: [OpenHTF README](https://github.com/google/openhtf/blob/master/README.md): "the open-source hardware testing framework"; abstractions that remove boilerplate from hardware test setup and execution; useful from the lab bench to the manufacturing floor; nomenclature of DUT, test, station, phase, measurement, attachment and plug; "not an official Google product". Accessed 2026-12-07. Licensed Apache-2.0.

[^openhtf-license]: [OpenHTF LICENSE](https://github.com/google/openhtf/blob/master/LICENSE), Apache License 2.0. Accessed 2026-12-07.

[^instro-index]: [instro](https://instro.nominal.io), instro documentation, "Purpose" section: "The python ecosystem for test and measurement is fragmented and redundant." instro provides virtual instruments that are vendor-agnostic and uses Publishers to stream data to a file, Nominal or a destination of the user's own. Accessed 2026-12-07. Licensed Apache-2.0.

[^instro-transports]: [Transports](https://instro.nominal.io/library/transports/overview/), instro documentation: `VisaDriver` handles VISA-attached instruments over GPIB, USB-TMC, TCP/IP and RS-232/RS-485 and is "the transport every shipped SCPI driver sits on". Accessed 2026-12-07. Licensed Apache-2.0.

[^instro-pymeasure]: [Pymeasure Instruments](https://instro.nominal.io/library/pymeasure/) and [QCoDeS Instruments](https://instro.nominal.io/library/qcodes/), instro documentation: commands and readings of a PyMeasure or QCoDeS instrument can be published through any instro publisher without changing the drivers. Accessed 2026-12-07. Licensed Apache-2.0.

[^instro-protocols]: [Protocols](https://instro.nominal.io/protocols/), instro documentation: connects to Modbus, EtherNet/IP and OPC UA devices. Accessed 2026-12-07. Licensed Apache-2.0.

[^pymeasure-graphical]: [Using a graphical interface](https://pymeasure.readthedocs.io/en/latest/tutorial/graphical.html), PyMeasure documentation: the Plotter takes a Results object and plots the latest data from the file at a regular interval. Accessed 2026-12-07. Licensed MIT.

[^instro-sim]: [Simulated Instruments](https://instro.nominal.io/library/simulated-instruments/), instro documentation: virtual drivers (`VirtualDMM`, `VirtualELoad`, `VirtualPSU`, `VirtualScope`) simulate readings in-process, and local SCPI simulators run as TCP servers paired with `Simulated<Category>` drivers. Accessed 2026-12-07. Licensed Apache-2.0.

[^instro-snapshot]: instro documentation source at commit [6dcce2d](https://github.com/nominal-io/instro/tree/6dcce2d0d4ae13ed83356185ebc3e6a72ac64c65), file `docs/_data/instrument_snapshot.json`, the data behind the [supported instruments](https://instro.nominal.io/instruments/) pages: 37 records with driver type instro, 186 pymeasure and 138 qcodes. Counted as of the commit read, 2026-12-07. Licensed Apache-2.0.

[^instro-license]: [instro LICENSE](https://github.com/nominal-io/instro/blob/main/LICENSE), Apache License 2.0. Accessed 2026-12-07.

[^instro-sdr]: [Software Defined Radio](https://instro.nominal.io/sdr/), instro documentation: the category is new and available only in the unstable package, and ships no vendor drivers. Accessed 2026-12-07. Licensed Apache-2.0.

[^instro-pr]: ["feat(sequencer): run OpenHTF test sequences on instro instruments"](https://github.com/nominal-io/instro/pull/815), pull request 815 in the instro repository, open and last updated 2026-12-04, and its guide [Test sequences with OpenHTF](https://github.com/nominal-io/instro/blob/feat-openhtf-sequencer/docs/library/sequencer.md): the optional package `instro[openhtf]` adds `as_plug`, `InstroPlug` and `PublisherOutput`. Accessed 2026-12-07. Licensed Apache-2.0.
