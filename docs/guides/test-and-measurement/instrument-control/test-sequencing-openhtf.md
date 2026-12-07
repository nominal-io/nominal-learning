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
A test sequencer runs a fixed list of steps on each unit, judges every measurement against its limits, and keeps a record of the result for that unit. OpenHTF is an open-source Python library that does this, with each step written as a function and each instrument wrapped in a shared resource object.

{download}`This page as a notebook <test-sequencing-openhtf.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses a simulated bench and requires no instruments, network or operator input.

## Overview

A production or validation test runs the same steps in the same order on every {gloss}`device under test`, judges each measurement against a pass or fail limit, and keeps a record for every unit so that a failure can be traced. [Automatic test equipment](https://en.wikipedia.org/wiki/Automatic_test_equipment) (ATE) uses automation to perform measurements on the device under test and evaluate the results, and a fixture, or interface adapter, connects the device to the equipment's resources.[^wiki-ate] The software layer that holds the steps, limits and records is a sequencer, which the glossary calls a {gloss}`test executive`.

```{figure} images/Functional-Test-Fixture-for-electroncis.jpg
:alt: An open black cabinet with a white hinged panel, both covered in bundled cables and wiring, with several green circuit boards mounted inside
:width: 70%

A functional test fixture, which connects the device under test to automatic test equipment. Photo by Davidbatet, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Functional_Test_Fixture_for_electroncis.jpg).
```

A [test fixture](https://en.wikipedia.org/wiki/Test_fixture) holds the device under test and subjects it to controlled test signals. A functional fixture, as in the photograph, tests the whole board.[^wiki-fixture] OpenHTF sits above the instrument drivers of [the earlier pages](instrument-drivers.md) and orders their calls. Its documentation targets "the lab bench to the manufacturing floor".[^htf-readme] The [production leak check](../leak-test.md) is a test of this kind with one measurement and one limit, written as a plain script.

## The concepts

OpenHTF defines a **test** as a series of steps performed on a device under test, usually with measurement steps, written as a Python program that creates a `Test` object and calls its `execute` method. OpenHTF manages setup, execution and teardown, tracks what is gathered, and returns a pass or fail result. One execution is a test run; the definition that can be executed repeatedly is a test recipe.[^htf-readme]

A **phase** is a block of the test: a Python callable plus metadata, taking one argument, conventionally named `test`.[^htf-readme][^htf-hello] Through that argument a phase reaches its measurements, a logger whose output goes into the test record, and the unit's DUT ID.[^htf-hello][^htf-api] The list of phases can also hold groups, branches and subtests.[^htf-events]

A **measurement** is declared on a phase with `htf.measures`, and the phase assigns it a value. A declaration carries units, a docstring and validators such as `in_range(minimum, maximum)` or `equals(value)`.[^htf-measurements] A measurement outside its specification fails the run, as does a declared measurement that is never set.[^htf-readme][^htf-tutorial]

A **plug** is code that lets OpenHTF talk to one kind of hardware, either the device under test or a piece of test equipment.[^htf-readme] A phase requests a plug with `htf.plug`. The framework creates each plug once at the start of the test, passes the same instance to every phase that uses it, and calls its `tearDown` method at the end.[^htf-plugs] The resistor tutorial in OpenHTF's repository wraps a multimeter and a power supply over PyVISA in plugs and includes a simulation mode.[^htf-tutorial]

An **output callback** receives the finished test record. `OutputToJSON` writes the record to a file whose name is a pattern filled from the record, such as `{dut_id}.json`.[^htf-json]

```{raw} html
<svg viewBox="0 0 900 210" role="img" aria-label="The order of events in an OpenHTF test: test start gives the unit identifier, plugs are set up, phases run with measurements checked against limits, plugs are torn down, the outcome is computed, and output callbacks write the record" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="htf-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <rect x="5" y="50" width="120" height="70" rx="8"/>
  <text x="65" y="80" text-anchor="middle" fill="currentColor" stroke="none">test_start</text>
  <text x="65" y="101" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">unit serial</text>
  <path d="M125 85H150" marker-end="url(#htf-arrow)"/>
  <rect x="155" y="50" width="120" height="70" rx="8"/>
  <text x="215" y="80" text-anchor="middle" fill="currentColor" stroke="none">Plug setup</text>
  <text x="215" y="101" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">once per run</text>
  <path d="M275 85H300" marker-end="url(#htf-arrow)"/>
  <rect x="305" y="10" width="270" height="150" rx="10" stroke-dasharray="6 6" opacity=".8"/>
  <text x="440" y="32" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">phases, in order</text>
  <rect x="320" y="50" width="70" height="70" rx="8"/>
  <text x="355" y="90" text-anchor="middle" fill="currentColor" stroke="none">connect</text>
  <rect x="405" y="50" width="70" height="70" rx="8"/>
  <text x="440" y="82" text-anchor="middle" fill="currentColor" stroke="none">output</text>
  <text x="440" y="100" text-anchor="middle" fill="currentColor" stroke="none">voltage</text>
  <rect x="490" y="50" width="70" height="70" rx="8"/>
  <text x="525" y="82" text-anchor="middle" fill="currentColor" stroke="none">quies-</text>
  <text x="525" y="100" text-anchor="middle" fill="currentColor" stroke="none">cent</text>
  <text x="440" y="146" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">each measurement checked against its limits</text>
  <path d="M575 85H600" marker-end="url(#htf-arrow)"/>
  <rect x="605" y="50" width="120" height="70" rx="8"/>
  <text x="665" y="80" text-anchor="middle" fill="currentColor" stroke="none">Plug teardown</text>
  <text x="665" y="101" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">then outcome</text>
  <path d="M725 85H750" marker-end="url(#htf-arrow)"/>
  <rect x="755" y="50" width="140" height="70" rx="8" stroke-width="3"/>
  <text x="825" y="80" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Output callbacks</text>
  <text x="825" y="101" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">JSON, console</text>
  <text x="450" y="195" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">PASS or FAIL, or ERROR if a phase raised or returned STOP</text>
</svg>
```

OpenHTF runs `test_start` first, then creates the plugs, runs each phase node, tears down the plugs, computes the outcome and runs the output callbacks.[^htf-events]

## The result of a phase

A phase returns nothing in the normal case, or a `PhaseResult` that tells the framework what to do next.[^htf-phase]

| Result | Effect |
| --- | --- |
| `CONTINUE` | Evaluate the measurements, run the next phase. |
| `FAIL_AND_CONTINUE` | Mark the phase failed, run the next phase. |
| `REPEAT` | Run the phase again; past `repeat_limit` (3 by default) it counts as `STOP`. |
| `SKIP` | Ignore the measurement outcomes, run the next phase. |
| `STOP` | Stop executing, as a failure. |
| `FAIL_SUBTEST` | Stop the current subtest only. |

`REPEAT` suits a transient error.[^htf-repeat] A phase that raises an exception ends the run with the outcome `ERROR` rather than `FAIL`.[^htf-events] The `stop_on_first_failure` option stops at the first failed measurement.[^htf-stop]

## The record and where it goes

The test record holds the unit identifier, start and end times in milliseconds, the outcome, the log records, and a record per phase with its own times, outcome and measurements. A test outcome is `PASS`, `FAIL`, `ERROR`, `TIMEOUT` or `ABORTED`.[^htf-record] The JSON callback writes it as JSON, readable by any tool.[^htf-json]

## A complete test, run offline

The simulation replaces the bench with a plug that plays a supply and a multimeter connected to a 12 V to 5 V regulator board. No instrument or network is involved; in a real station the plug would hold a PyVISA or PyMeasure instrument. Each simulated unit has an output error, a load droop and a quiescent current, keyed by serial number.

The test has three phases. `connect` identifies the unit and turns on the supply. `output_voltage` measures the output with no load and with a 100 mA load, and calculates the load regulation, the drop between the two. `quiescent` measures the supply current. The limits are 4.9 V to 5.1 V for both outputs, at most 0.05 V of load regulation and at most 8 mA.

```{code-cell} ipython3
import json
import logging
import tempfile
from pathlib import Path
from unittest import mock

import numpy as np
import openhtf as htf
import pandas as pd
import plotly.graph_objects as go
from openhtf.core import base_plugs
from openhtf.output.callbacks import json_factory
from openhtf.util import console_output
from openhtf.util import units
from plotly.subplots import make_subplots

from learning.style import set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes
logging.getLogger("openhtf").setLevel(
    logging.ERROR
)  # keep the framework's log quiet

# Simulated regulator boards, by serial number: (output error V, droop V per 100 mA, quiescent mA).
BOARDS = {"SN0001": (0.010, 0.020, 5.1), "SN0002": (0.020, 0.090, 5.4)}
EVENTS = []  # the order of plug setup and teardown, to show on the page


class Bench(base_plugs.BasePlug):
    """A simulated supply and multimeter, wired to one regulator board."""

    def __init__(self):  # runs once, at the start of the test
        self.board = None
        self.supply_v = 0.0
        EVENTS.append("setup")

    def attach(self, serial):
        self.board = BOARDS[serial]

    def read_vout(self, load_ma):
        error, droop, _ = self.board
        return 5.0 + error - droop * load_ma / 100

    def read_current_ma(self):
        return self.board[2]

    def tearDown(self):  # runs once, at the end of the test
        self.supply_v = 0.0
        EVENTS.append("teardown")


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

`execute` returns `True` for a pass. `SN0001` is within every limit; `SN0002` has a droop of 0.09 V per 100 mA, which exceeds the load regulation limit. Each record goes to a temporary directory and is read back from its JSON file.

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
        phases = ", ".join(f"{p['name']} {p['outcome']}" for p in rec["phases"])
        print(
            f"{serial}: execute() returned {passed}, record outcome {rec['outcome']}"
        )
        print(f"  phases: {phases}")
        print(table.round(3).to_string(index=False))
print("plug events:", EVENTS)
```

The load regulation of `SN0002` is the only failed row, so `output_voltage` and the test fail. The plug is set up and torn down once per run, as the event list shows.

## A batch of units

The next cell runs the test on 40 simulated boards in build order. From board 21 on, the simulated droop rises with each board, as a slowly worsening process would. The results come from the 40 JSON files.

```{code-cell} ipython3
rng = np.random.default_rng(6)
n = 40
droop = rng.normal(0.025, 0.006, n) + 0.002 * np.clip(np.arange(n) - 20, 0, None)
error = rng.normal(0.01, 0.025, n)
iq = rng.normal(5.2, 0.5, n)
serials = [f"SN{k:04d}" for k in range(1, n + 1)]
BOARDS.update({s: (e, d, i) for s, e, d, i in zip(serials, error, droop, iq)})

frames = []
with tempfile.TemporaryDirectory() as folder:
    for k, serial in enumerate(serials, start=1):
        run_unit(serial, folder)
        rec, table = read_record(Path(folder) / f"{serial}.json")
        frames.append(
            table.assign(unit=k, serial=serial, start_ms=rec["start_time_millis"])
        )
batch = pd.concat(frames)

failed = batch[batch["outcome"] == "FAIL"]
print(f"{n - failed['serial'].nunique()} of {n} units passed")
print(
    failed[["serial", "measurement", "value", "limit"]]
    .round(3)
    .to_string(index=False)
)
```

The plot shows each measurement against its limits, with failures marked. Pass or fail alone flags only the boards beyond a limit; the plot also shows the drift before it. The load regulation averages 0.028 V over boards 1 to 20 and 0.032 V over boards 21 to 30, inside the limit, before the first failure at board 33.

```{code-cell} ipython3
panels = [
    ("vout_load", "Output voltage at 100 mA (V)", 4.9, 5.1),
    ("load_regulation", "Load regulation (V)", None, 0.05),
    ("quiescent_current", "Quiescent current (mA)", None, 8.0),
]
fig = make_subplots(
    rows=3,
    cols=1,
    shared_xaxes=True,
    vertical_spacing=0.08,
    subplot_titles=[p[1] for p in panels],
)
for row, (name, _, low, high) in enumerate(panels, start=1):
    d = batch[batch["measurement"] == name]
    bad = d["outcome"] == "FAIL"
    for flag, label, color, symbol in (
        (~bad, "pass", "#2a9d8f", "circle"),
        (bad, "fail", "#d62828", "x"),
    ):
        fig.add_scatter(
            x=d["unit"][flag], y=d["value"][flag], mode="markers", name=label, legendgroup=label,
            marker=dict(color=color, symbol=symbol, size=8), showlegend=(row == 1), row=row, col=1,
        )  # fmt: skip
    for limit in (low, high):
        if limit is not None:
            fig.add_hline(
                y=limit,
                line=dict(color="#d62828", dash="dash", width=1),
                row=row,
                col=1,
            )
fig.update_xaxes(title_text="Unit, in build order", row=3, col=1)
fig.update_layout(height=640)
fig
```

## OpenHTF in instro

[instro](instro-overview.md), Nominal's library for instruments, is under active development. An open pull request, in review and unmerged on 2026-12-07, proposes an optional package, installed with `pip install "instro[openhtf]"`, that runs OpenHTF test sequences on instro instruments; the sequencer is OpenHTF with instro instruments as plugs, not a replacement for it.[^instro-pr][^instro-guide] Its `as_plug` turns an instro instrument class into a plug and builds a fresh instrument on each test run, because OpenHTF creates plugs again on every `test.execute`. `InstroPlug` groups several instruments in one plug. `PublisherOutput` sends each phase measurement, phase outcome and test outcome to any instro publisher.[^instro-pr][^instro-guide] A user interface for instro is in development.

## OpenHTF in Nominal

Each OpenHTF record carries the unit's identifier and the start and end times of the test and of each phase.[^htf-record] [Data provenance](../../data-provenance.md#in-nominal) shows a dataset and a run in Nominal created with the unit's serial number as a property and a start and end time, the fields a record holds. [Derived channels](../../derived-channels.md) covers keeping the definition of a calculation such as the load regulation beside the raw data. [Test design](../../test-design.md#where-this-fits-in-nominal) describes Nominal's checks, which evaluate channels against a condition. The pull request describes publishing to any instro publisher, including the one that uploads to Nominal, so a path from OpenHTF results to Nominal is proposed there; it is not part of OpenHTF itself.[^instro-guide]

## Further reading

- [OpenHTF on GitHub](https://github.com/google/openhtf), with its `examples/` folder and the [event sequence](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/docs/event_sequence.md) page.
- [instro](instro-overview.md), the next page, and the [sequencer guide in the pull request](https://github.com/nominal-io/instro/blob/feat-openhtf-sequencer/docs/library/sequencer.md).
- [Automatic test equipment](https://en.wikipedia.org/wiki/Automatic_test_equipment) and [Test fixture](https://en.wikipedia.org/wiki/Test_fixture) on Wikipedia.
- [Production leak check](../leak-test.md), [Test design](../../test-design.md) and [Procedures, sweeps and datasets](experiments-and-datasets.md), which sequences a measurement for research instead of production.

## References

[^htf-readme]: [OpenHTF README](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/README.md), Google, commit ad7263f: the overview (lab bench to manufacturing floor), the nomenclature for the DUT, test, test run, test recipe, station, phase, measurement, attachment and plug. Apache-2.0. Accessed 2026-12-07.

[^htf-hello]: [`examples/hello_world.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/examples/hello_world.py), OpenHTF: a phase is any callable that accepts the single `test` argument; `test.logger` logs to the test record; `test.measurements` sets measurement values; `Test.execute` takes `test_start`; a DUT ID must be set; `OutputToJSON` with a `{dut_id}` filename. Apache-2.0. Accessed 2026-12-07.

[^htf-api]: [`openhtf/core/test_descriptor.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/openhtf/core/test_descriptor.py), OpenHTF: `TestApi`, the class passed to phases as the first argument, with the `dut_id`, `logger` and `measurements` attributes; the DUT ID can come from a callable `test_start`. Apache-2.0. Accessed 2026-12-07.

[^htf-measurements]: [`examples/measurements.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/examples/measurements.py) and [`openhtf/core/measurements.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/openhtf/core/measurements.py), OpenHTF: `htf.measures`, `with_units`, `doc`, `in_range` with marginal limits, and `equals`; a measurement is attached to a specific phase in the output; outcomes PASS, FAIL and UNSET. Apache-2.0. Accessed 2026-12-07.

[^htf-tutorial]: [Resistor tutorial](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/examples/resistor_tutorial/resistor_tutorial.md), OpenHTF: a declared measurement never set fails the test; a multimeter and a power supply as plugs over PyVISA; a simulation mode; `in_range` and `with_units`. Apache-2.0. Accessed 2026-12-07.

[^htf-plugs]: [`openhtf/core/base_plugs.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/openhtf/core/base_plugs.py) and [`examples/example_plugs.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/examples/example_plugs.py), OpenHTF: `BasePlug`, automatic setup and teardown, the optional `tearDown`, and one instance shared by every phase that uses the plug. Apache-2.0. Accessed 2026-12-07.

[^htf-events]: [OpenHTF Event Sequences](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/docs/event_sequence.md), OpenHTF: the order of events from `test_start` to the output callbacks; phase nodes (descriptors, sequences, branches, groups, subtests); a phase that raises an exception or returns `STOP` is terminal and gives the outcome ERROR. Apache-2.0. Accessed 2026-12-07.

[^htf-phase]: [`openhtf/core/phase_descriptor.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/openhtf/core/phase_descriptor.py), OpenHTF: `PhaseResult` values and their effects, `DEFAULT_REPEAT_LIMIT = 3`, and `PhaseOptions`. Apache-2.0. Accessed 2026-12-07.

[^htf-repeat]: [`examples/repeat.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/examples/repeat.py), OpenHTF: returning `PhaseResult.REPEAT` to retry a phase after a temporary error, limited by `PhaseOptions.repeat_limit`. Apache-2.0. Accessed 2026-12-07.

[^htf-stop]: [`examples/stop_on_first_failure.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/examples/stop_on_first_failure.py), OpenHTF: the `stop_on_first_failure` option, set with `Test.configure` or the configuration. Apache-2.0. Accessed 2026-12-07.

[^htf-record]: [`openhtf/core/test_record.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/openhtf/core/test_record.py), OpenHTF: the `TestRecord` fields (DUT ID, start and end times in milliseconds, outcome, log records, phases) and `PhaseRecord` fields (name, times, measurements, outcome); the `Outcome` values. Apache-2.0. Accessed 2026-12-07.

[^htf-json]: [`openhtf/output/callbacks/json_factory.py`](https://github.com/google/openhtf/blob/ad7263f4e0decbc13cc2a7b4ee688c05eea37d7e/openhtf/output/callbacks/json_factory.py), OpenHTF: `OutputToJSON`, whose filename pattern is formatted with the test record, and the conversion of the record to base types. Apache-2.0. Accessed 2026-12-07.



[^wiki-ate]: [Automatic test equipment](https://en.wikipedia.org/wiki/Automatic_test_equipment), Wikipedia: ATE as apparatus that tests a device under test using automation to perform measurements and evaluate results, from a computer-controlled multimeter to a system of many instruments; the computer controller, and the fixture or interface adapter that connects the DUT to the ATE's resources. The article carries a "needs rewrite" banner, so it is cited for definitions only. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-fixture]: [Test fixture](https://en.wikipedia.org/wiki/Test_fixture), Wikipedia: a test fixture for electronics holds the device under test and subjects it to controlled test signals; in-circuit fixtures test each component on a board, functional fixtures test the whole board's function; the Commons gallery caption describes the photograph's fixture as interfacing the DUT to ATE. The article carries a "more citations needed" banner, so it is cited for definitions only. Licensed CC BY-SA 4.0. Accessed 2026-12-07.

[^instro-pr]: [feat(sequencer): run OpenHTF test sequences on instro instruments](https://github.com/nominal-io/instro/pull/815), pull request 815, instro: the optional `instro[openhtf]` package; `as_plug`, `InstroPlug`, `PublisherOutput`; a hardware-free example; open and unmerged at the access date, last updated 2026-12-04. Apache-2.0. Accessed 2026-12-07.

[^instro-guide]: [Test sequences with OpenHTF](https://github.com/nominal-io/instro/blob/feat-openhtf-sequencer/docs/library/sequencer.md), instro, branch `feat-openhtf-sequencer`: OpenHTF creates plugs again for every `test.execute`, so `as_plug` takes the class and its arguments; `PublisherOutput` publishes measurements and outcomes to instro publishers, and a Nominal publisher can be added. Apache-2.0. Accessed 2026-12-07.
