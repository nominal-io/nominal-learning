---
icon: checklist
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 6. Test sequencing with OpenHTF
{.lead}
A test sequencer runs a fixed list of steps on each unit, judges each measurement against its limits and records the result, and OpenHTF is an open-source Python library that does this.

{download}`This page as a notebook <test-sequencing-openhtf.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses a simulated bench and requires no instruments, network or operator input.

## Overview

A production or validation test runs the same steps in the same order on every {gloss}`device under test`, judges each measurement against a pass or fail limit, and keeps a record for every unit so that a failure can be traced. The software layer that holds the steps, limits and records is a sequencer, which the glossary calls a {gloss}`test executive`. OpenHTF sits above the instrument drivers of [the earlier pages](instrument-drivers.md) and orders their calls; its README targets "the lab bench to the manufacturing floor".[^htf-readme]

```{figure} images/Functional-Test-Fixture-for-electroncis.jpg
:alt: An open black cabinet with a white hinged panel, both covered in bundled cables and wiring, with several green circuit boards mounted inside
:width: 70%

A functional test fixture, which connects the device under test to automatic test equipment. Photo by Davidbatet, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Functional_Test_Fixture_for_electroncis.jpg).
```

A [test fixture](https://en.wikipedia.org/wiki/Test_fixture) holds the device under test and subjects it to controlled test signals. A functional fixture, as in the photograph, tests the whole board.[^wiki-fixture]

## The concepts

A **test** is a Python program that creates a `Test` object from a list of phases and calls its `execute` method. OpenHTF manages setup, execution and teardown, and returns a pass or fail result.[^htf-readme]

A **phase** is a callable that takes one argument, conventionally named `test`, through which it reaches its measurements and the unit's DUT ID.[^htf-hello][^htf-api] A **measurement** is declared on a phase with `htf.measures` and carries units and validators such as `in_range`. A measurement outside its limits fails the run, as does a declared measurement that is never set.[^htf-measurements][^htf-tutorial]

A **plug** is code that lets OpenHTF talk to one kind of hardware. A phase requests a plug with `htf.plug`; the framework creates it once per test, passes the same instance to every phase that uses it, and calls its `tearDown` method at the end.[^htf-plugs] An **output callback** receives the finished test record. `OutputToJSON` writes it to a file named from a pattern such as `{dut_id}.json`.[^htf-json]

The record holds the unit identifier, the start and end times, the outcome and a record per phase with its measurements. A test outcome is `PASS`, `FAIL`, `ERROR`, `TIMEOUT` or `ABORTED`.[^htf-record] A phase that raises an exception ends the run with `ERROR` rather than `FAIL`.[^htf-events]

## A complete test, run offline

The simulation replaces the bench with a plug that plays a supply and a multimeter connected to a 12 V to 5 V regulator board. A real station would hold a PyVISA or PyMeasure instrument in the plug. The test has three phases: `connect` turns on the supply, `output_voltage` measures the output with no load and with a 100 mA load and calculates the load regulation (the drop between the two), and `quiescent` measures the supply current. The limits are 4.9 V to 5.1 V for both outputs, at most 0.05 V of load regulation and at most 8 mA.

```{code-cell} ipython3
import json
import logging
import tempfile
from pathlib import Path
from unittest import mock

import openhtf as htf
import pandas as pd
from openhtf.core import base_plugs
from openhtf.output.callbacks import json_factory
from openhtf.util import console_output
from openhtf.util import units

logging.getLogger("openhtf").setLevel(
    logging.ERROR
)  # keep the framework's log quiet

# Simulated regulator boards, by serial number: (output error V, droop V per 100 mA, quiescent mA).
BOARDS = {"SN0001": (0.010, 0.020, 5.1), "SN0002": (0.020, 0.090, 5.4)}


class Bench(base_plugs.BasePlug):
    """A simulated supply and multimeter, wired to one regulator board."""

    def __init__(self):  # runs once, at the start of the test
        self.board = None
        self.supply_v = 0.0

    def attach(self, serial):
        self.board = BOARDS[serial]

    def read_vout(self, load_ma):
        error, droop, _ = self.board
        return 5.0 + error - droop * load_ma / 100

    def read_current_ma(self):
        return self.board[2]

    def tearDown(self):  # runs once, at the end of the test
        self.supply_v = 0.0


@htf.plug(bench=Bench)
def connect(test, bench):
    bench.attach(test.dut_id)
    bench.supply_v = 12.0


@htf.measures(
    htf.Measurement("vout_noload").with_units(units.VOLT).in_range(4.9, 5.1),
    htf.Measurement("vout_load").with_units(units.VOLT).in_range(4.9, 5.1),
    htf.Measurement("load_regulation").with_units(units.VOLT).in_range(maximum=0.05),
)
@htf.plug(bench=Bench)
def output_voltage(test, bench):
    no_load, loaded = bench.read_vout(0), bench.read_vout(100)
    test.measurements.vout_noload = no_load
    test.measurements.vout_load = loaded
    test.measurements.load_regulation = no_load - loaded


@htf.measures(
    htf.Measurement("quiescent_current").with_units("mA").in_range(maximum=8)
)
@htf.plug(bench=Bench)
def quiescent(test, bench):
    test.measurements.quiescent_current = bench.read_current_ma()


def run_unit(serial, folder):
    """Run the test on one unit and write its JSON record to `folder`."""
    test = htf.Test(connect, output_voltage, quiescent)
    test.add_output_callbacks(
        json_factory.OutputToJSON(str(Path(folder) / "{dut_id}.json"), indent=2)
    )
    # execute() prints an outcome banner to the console; the page prints each outcome itself
    with mock.patch.object(console_output, "banner_print"):
        return test.execute(
            test_start=lambda: serial
        )  # the lambda supplies the serial, with no prompt
```

`execute` prints an outcome banner to the console, so `mock.patch` silences it and the page prints each outcome itself. `execute` returns `True` for a pass. `SN0001` is within every limit. `SN0002` droops 0.09 V per 100 mA, which exceeds the load regulation limit, so `output_voltage` and the test fail. Each record goes to a temporary directory and is read back from its JSON file.

```{code-cell} ipython3
def read_record(path):
    """Return a record's outcome and a table of its measurements."""
    rec = json.loads(Path(path).read_text())
    rows = [
        {
            "phase": phase["name"],
            "measurement": name,
            "value": m["measured_value"],
            "units": m["units"]["suffix"],
            "limit": m["validators"][0],
            "outcome": m["outcome"],
        }
        for phase in rec["phases"]
        for name, m in phase["measurements"].items()
    ]
    return rec, pd.DataFrame(rows)


with tempfile.TemporaryDirectory() as folder:
    for serial in BOARDS:
        passed = run_unit(serial, folder)
        rec, table = read_record(Path(folder) / f"{serial}.json")
        print(
            f"{serial}: execute() returned {passed}, record outcome {rec['outcome']}"
        )
        print(table.round(3).to_string(index=False))
```

## OpenHTF in instro

[instro](instro-overview.md), Nominal's library for instruments, is adding test sequencing built on OpenHTF. An instro instrument is used as an OpenHTF plug, and test results go to instro's publishers, including the one that uploads to Nominal.[^instro-pr][^instro-guide][^instro-publishers] A user interface is being added to instro.

## OpenHTF in Nominal

Each OpenHTF record carries the unit's identifier and the start and end times of the test, the fields that [Data provenance](../../data-provenance.md#in-nominal) shows as properties and times of a dataset and a run in Nominal.[^htf-record] [Test design](../../test-design.md#where-this-fits-in-nominal) describes Nominal's checks, which evaluate channels against a condition such as the limits above.

## Further reading

- [OpenHTF on GitHub](https://github.com/google/openhtf), with its `examples/` folder and the [event sequence](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/docs/event_sequence.md) page.
- [instro](instro-overview.md), the next page.
- [Test fixture](https://en.wikipedia.org/wiki/Test_fixture) on Wikipedia.
- [Production leak check](../leak-test.md) and [Test design](../../test-design.md).

## References

[^htf-readme]: [OpenHTF README](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/README.md), Google, commit ad7263f: the overview (lab bench to manufacturing floor), the nomenclature for the DUT, test, test run, test recipe, station, phase, measurement, attachment and plug. Apache-2.0. Accessed 2026-12-07.

[^htf-hello]: [`examples/hello_world.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/examples/hello_world.py), OpenHTF: a phase is any callable that accepts the single `test` argument; `test.logger` logs to the test record; `test.measurements` sets measurement values; `Test.execute` takes `test_start`; a DUT ID must be set; `OutputToJSON` with a `{dut_id}` filename. Apache-2.0. Accessed 2026-12-07.

[^htf-api]: [`openhtf/core/test_descriptor.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/openhtf/core/test_descriptor.py), OpenHTF: `TestApi`, the class passed to phases as the first argument, with the `dut_id`, `logger` and `measurements` attributes; the DUT ID can come from a callable `test_start`. Apache-2.0. Accessed 2026-12-07.

[^htf-measurements]: [`examples/measurements.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/examples/measurements.py) and [`openhtf/core/measurements.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/openhtf/core/measurements.py), OpenHTF: `htf.measures`, `with_units`, `doc`, `in_range` with marginal limits, and `equals`; a measurement is attached to a specific phase in the output; outcomes PASS, FAIL and UNSET. Apache-2.0. Accessed 2026-12-07.

[^htf-tutorial]: [Resistor tutorial](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/examples/resistor_tutorial/resistor_tutorial.md), OpenHTF: a declared measurement never set fails the test; a multimeter and a power supply as plugs over PyVISA; a simulation mode; `in_range` and `with_units`. Apache-2.0. Accessed 2026-12-07.

[^htf-plugs]: [`openhtf/core/base_plugs.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/openhtf/core/base_plugs.py) and [`examples/example_plugs.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/examples/example_plugs.py), OpenHTF: `BasePlug`, automatic setup and teardown, the optional `tearDown`, and one instance shared by every phase that uses the plug. Apache-2.0. Accessed 2026-12-07.

[^htf-events]: [OpenHTF Event Sequences](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/docs/event_sequence.md), OpenHTF: the order of events from `test_start` to the output callbacks; phase nodes (descriptors, sequences, branches, groups, subtests); a phase that raises an exception or returns `STOP` is terminal and gives the outcome ERROR. Apache-2.0. Accessed 2026-12-07.

[^htf-record]: [`openhtf/core/test_record.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/openhtf/core/test_record.py), OpenHTF: the `TestRecord` fields (DUT ID, start and end times in milliseconds, outcome, log records, phases) and `PhaseRecord` fields (name, times, measurements, outcome); the `Outcome` values. Apache-2.0. Accessed 2026-12-07.

[^htf-json]: [`openhtf/output/callbacks/json_factory.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/openhtf/output/callbacks/json_factory.py), OpenHTF: `OutputToJSON`, whose filename pattern is formatted with the test record, and the conversion of the record to base types. Apache-2.0. Accessed 2026-12-07.

[^wiki-fixture]: [Test fixture](https://en.wikipedia.org/wiki/Test_fixture), Wikipedia: a test fixture for electronics holds the device under test and subjects it to controlled test signals; in-circuit fixtures test each component on a board, functional fixtures test the whole board's function; the Commons gallery caption describes the photograph's fixture as interfacing the DUT to ATE. The article carries a "more citations needed" banner, so it is cited for definitions only. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^instro-pr]: instro, ["feat(sequencer): run OpenHTF test sequences on instro instruments"](https://github.com/nominal-io/instro/pull/815), accessed 2026-12-07. Apache-2.0 (the repository's license).

[^instro-guide]: instro, ["Test sequences with OpenHTF"](https://github.com/nominal-io/instro/blob/feat-openhtf-sequencer/docs/library/sequencer.md), accessed 2026-12-07. Apache-2.0. instro instruments as OpenHTF plugs; measurements and outcomes published to instro publishers.

[^instro-publishers]: instro, ["Publishers"](https://instro.nominal.io/library/publishers), accessed 2026-12-07. Apache-2.0. The publishers include file, Nominal and plot.
