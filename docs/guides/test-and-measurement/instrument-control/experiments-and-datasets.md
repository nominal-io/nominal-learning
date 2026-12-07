---
icon: database
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 5. Procedures, sweeps and datasets
{.lead}
A script that steps an instrument and prints readings does not record what the run was. [PyMeasure](https://pymeasure.readthedocs.io) and [QCoDeS](https://microsoft.github.io/Qcodes/) both wrap a measurement in a structure that also records its data, and they differ in the structure: PyMeasure writes a CSV file with a header, and QCoDeS writes runs into a SQLite database.

{download}`This page as a notebook <experiments-and-datasets.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code runs a simulated sweep, requires no instrument, and writes only to a temporary folder.

## Overview

An [instrument driver](instrument-drivers.md) reads and sets one value at a time. A measurement is a sequence of such steps in a fixed order, with a record of the settings that produced the data. PyMeasure's tutorial lists what a plain loop omits: the input parameters are not stored with the data, the data is saved only if the loop completes, and a cancelled or failed run leaves the instrument in an undetermined state.[^pm-procedure] PyMeasure addresses this with the classes `Procedure`, `Results` and `Worker`, and QCoDeS with a `Station`, a `Measurement` and a database of runs.[^pm-procedure][^qc-intro]

```{raw} html
<svg viewBox="0 0 900 330" role="img" aria-label="Two pipelines. PyMeasure: a Procedure with Parameters and the startup, execute and shutdown methods emits results to a Worker, whose Recorder writes a CSV file with a commented header; Results.data reads it back as a pandas table. QCoDeS: a Station holds the instruments; a Measurement or dond reads parameters and writes into a SQLite database of experiments and runs; a loaded dataset converts to pandas or xarray." style="width:100%;height:auto;color:inherit;font:14px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="exds-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <text x="10" y="22" fill="currentColor" stroke="none" font-weight="600" font-size="16">PyMeasure</text>
  <rect x="10" y="40" width="200" height="90" rx="8"/>
  <text x="110" y="66" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Procedure</text>
  <text x="110" y="88" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75">Parameters</text>
  <text x="110" y="108" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75">startup, execute, shutdown</text>
  <path d="M210 85H265" marker-end="url(#exds-arrow)"/>
  <text x="237" y="76" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75" font-size="12">emit</text>
  <rect x="270" y="40" width="190" height="90" rx="8"/>
  <text x="365" y="66" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Worker</text>
  <text x="365" y="88" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75">runs the procedure in a thread</text>
  <text x="365" y="108" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75">Recorder writes the rows</text>
  <path d="M460 85H515" marker-end="url(#exds-arrow)"/>
  <rect x="520" y="40" width="200" height="90" rx="8"/>
  <text x="620" y="66" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">CSV file</text>
  <text x="620" y="88" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75">#-commented header</text>
  <text x="620" y="108" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75">then one row per point</text>
  <path d="M720 85H775" marker-end="url(#exds-arrow)"/>
  <rect x="780" y="55" width="110" height="60" rx="8"/>
  <text x="835" y="82" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">pandas</text>
  <text x="835" y="102" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75">Results.data</text>

  <text x="10" y="190" fill="currentColor" stroke="none" font-weight="600" font-size="16">QCoDeS</text>
  <rect x="10" y="208" width="200" height="90" rx="8"/>
  <text x="110" y="234" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Station</text>
  <text x="110" y="256" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75">instruments, parameters</text>
  <text x="110" y="276" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75">snapshot of settings</text>
  <path d="M210 253H265" marker-end="url(#exds-arrow)"/>
  <rect x="270" y="208" width="190" height="90" rx="8"/>
  <text x="365" y="234" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Measurement, dond</text>
  <text x="365" y="256" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75">registered parameters</text>
  <text x="365" y="276" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75">sweeps and setpoints</text>
  <path d="M460 253H515" marker-end="url(#exds-arrow)"/>
  <rect x="520" y="208" width="200" height="90" rx="8"/>
  <text x="620" y="234" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">SQLite database</text>
  <text x="620" y="256" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75">experiments hold runs</text>
  <text x="620" y="276" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75">run-ID, GUID, snapshot</text>
  <path d="M720 253H775" marker-end="url(#exds-arrow)"/>
  <rect x="780" y="223" width="110" height="60" rx="8"/>
  <text x="835" y="250" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">pandas</text>
  <text x="835" y="270" text-anchor="middle" fill="currentColor" stroke="none" opacity=".75">xarray</text>
</svg>
```

Both examples run on a stand-in function that returns the voltage across a slightly nonlinear resistor for a given current, plus noise from a seeded random generator. It plays the part of a {gloss}`source-measure unit <instrument>` stepping a current and reading a voltage, the setup for an [I–V curve](https://en.wikipedia.org/wiki/Current%E2%80%93voltage_characteristic).[^wiki-iv][^wiki-smu] The {gloss}`sweep` has 21 current steps. Files are written to a temporary folder that the last code cell deletes.

```{figure} images/Embedded-World-2014-Oszilloskop-und-Funktionsgenerator.jpg
:alt: A function generator stacked beneath an oscilloscope, with a coaxial cable running from the generator to the oscilloscope input and a falling ramp on the oscilloscope screen
:width: 55%

A function generator under an oscilloscope: a signal source and an instrument that records the response.[^wiki-fg] Photo by Ordercrazy, [CC0](https://creativecommons.org/publicdomain/zero/1.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File%3AEmbedded_World_2014_Oszilloskop_und_Funktionsgenerator.jpg).
```

```{code-cell} ipython3
import tempfile
from pathlib import Path
from time import time

import numpy as np
import plotly.graph_objects as go

from learning.style import set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes

tmp = tempfile.TemporaryDirectory()  # every file below is written here
folder = Path(tmp.name)


def stand_in(current, rng):
    """Voltage across a 1 kOhm resistor with a cubic term and 2 mV of noise."""
    return 1000.0 * current + 2e5 * current**3 + rng.normal(0, 2e-3)
```

## PyMeasure: a procedure and its results

A PyMeasure measurement is a subclass of `Procedure`. Its inputs are class attributes of type `Parameter`, such as `IntegerParameter` and `FloatParameter`, which carry a label, a default and optionally units. `DATA_COLUMNS` fixes the columns of the data file, and a unit in parentheses, such as `(V)`, makes `Results` convert and check the values written to that column.[^pm-procedure]

The `startup` method connects and configures the instruments, `execute` holds the loop, and `shutdown` leaves the instrument in a safe state afterwards. In `execute`, `self.emit('results', {...})` broadcasts one row, and `self.should_stop()` returns true when a user aborts. A `Metadata` attribute, such as a start time, is evaluated after `startup` and stored in the file header.[^pm-procedure]

A `Results` object ties a procedure to a file: constructing it creates the file and writes the parameters in the header. A `Worker` runs the procedure in a separate thread, and its `Recorder` appends each emitted row to the file.[^pm-procedure]

```{code-cell} ipython3
from pymeasure.experiment import (
    FloatParameter,
    IntegerParameter,
    Metadata,
    Procedure,
    Results,
    Worker,
)


class IVProcedure(Procedure):
    points = IntegerParameter("Data points", default=21)
    max_current = FloatParameter("Maximum current", units="A", default=1e-3)
    seed = IntegerParameter("Noise seed", default=1)
    started = Metadata("Start time", fget=time)  # stored in the header after startup

    DATA_COLUMNS = ["Current (A)", "Voltage (V)"]

    def startup(self):
        # A real procedure would open and configure the instrument here
        self.rng = np.random.default_rng(self.seed)

    def execute(self):
        for current in np.linspace(-self.max_current, self.max_current, self.points):
            row = {
                "Current (A)": current,
                "Voltage (V)": stand_in(current, self.rng),
            }
            self.emit("results", row)
            if self.should_stop():
                break


csv_path = folder / "iv.csv"
results = Results(IVProcedure(), str(csv_path))  # creates the file and its header
worker = Worker(results)
worker.start()  # runs the procedure in a thread
worker.join(timeout=60)

print("\n".join(csv_path.read_text().splitlines()[:12]))
```

The header lines start with `#` and name the procedure class and each parameter with its units. `Results.load(filename)` rebuilds the procedure and its parameter values from the header, and `Results.data` returns the rows as a pandas `DataFrame`.[^pm-procedure]

PyMeasure also provides a Qt window, `ManagedWindow`, that builds input fields from the parameters, queues procedures, plots the data live and saves each run to its own file.[^pm-gui]

## QCoDeS: a station, a measurement and a database

QCoDeS separates the instruments, the measurement and the storage. A `Station` is the collection of the instruments and parameters of an experiment, and its `snapshot` method returns their settings as nested dictionaries. A `Parameter` is a value that can be read, set or both, and an instrument driver defines its parameters.[^qc-15min]

The storage is one SQLite database, a single file,[^wiki-sqlite] that holds experiments, each containing runs. A `DataSet` is one run.[^qc-intro] `initialise_or_create_database_at` selects the file, and `load_or_create_experiment` groups runs by an experiment name and a sample name.[^qc-15min] The default database location is `~/experiments.db`,[^qc-rc] so the cell below points the configuration at the temporary folder.[^qc-config]

Data enters through a `Measurement`. A dependent parameter is registered with its setpoints, which records that the voltage depends on the current. In the `with meas.run() as datasaver` block, `add_result` stores points, which a background process writes to the database. The `dond` function ("do n-dimensional") combines the loop, the registration and the saving: it takes sweep objects such as `LinSweep(parameter, start, stop, num_points, delay)` followed by the parameters to read.[^qc-15min]

```{code-cell} ipython3
import qcodes as qc
from qcodes.dataset import (
    LinSweep,
    Measurement,
    dond,
    initialise_or_create_database_at,
    load_by_run_spec,
    load_or_create_experiment,
)
from qcodes.instrument import Instrument
from qcodes.station import Station

qc.config.core.db_location = str(folder / "iv.db")  # not ~/experiments.db
initialise_or_create_database_at(folder / "iv.db")


class StandInSMU(Instrument):
    """A driver for the stand-in: a settable current and a measured voltage."""

    def __init__(self, name):
        super().__init__(name)
        self._rng = np.random.default_rng(1)
        self.add_parameter(
            "current", unit="A", label="Current", set_cmd=None, initial_value=0.0
        )
        self.add_parameter(
            "voltage", unit="V", label="Voltage", get_cmd=self._read_voltage
        )

    def _read_voltage(self):
        return stand_in(self.current(), self._rng)

    def get_idn(self):  # the base class would ask a real instrument for *IDN?
        return {
            "vendor": "stand-in",
            "model": "SMU",
            "serial": None,
            "firmware": None,
        }


smu = StandInSMU("smu")
station = Station(smu)  # the snapshot is taken from the default station
experiment = load_or_create_experiment("iv_demo", sample_name="1 kohm stand-in")

# Run 1: dond sweeps the current and registers the parameters itself
dond(
    LinSweep(smu.current, -1e-3, 1e-3, 21, 0),
    smu.voltage,
    measurement_name="dond_sweep",
    exp=experiment,
    show_progress=False,
)

# Run 2: the Measurement context manager does the same by hand
meas = Measurement(exp=experiment, station=station, name="manual_sweep")
meas.register_parameter(smu.current)
meas.register_parameter(smu.voltage, setpoints=(smu.current,))
with meas.run() as datasaver:
    for current in np.linspace(-1e-3, 1e-3, 21):
        smu.current(current)
        datasaver.add_result((smu.current, current), (smu.voltage, smu.voltage()))
```

## Reading a run back

A run has a run-ID, an increasing integer in the database, and a GUID that identifies it across databases. It also has a name, a start time and, once finished, an end time.[^qc-intro] `load_by_run_spec` finds a run by criteria such as the experiment name and the run-ID. `to_pandas_dataframe` returns a table indexed by the setpoints, and `to_xarray_dataset` returns an xarray dataset with the setpoints as coordinates; both are meant for runs whose dependent parameters share the same setpoints.[^qc-pandas]

```{code-cell} ipython3
dataset = load_by_run_spec(experiment_name="iv_demo", captured_run_id=2)
print(dataset.run_id, dataset.name, dataset.exp_name, dataset.sample_name)
print("guid:", dataset.guid)
print(
    "started:", dataset.run_timestamp(), " finished:", dataset.completed_timestamp()
)

frame = dataset.to_pandas_dataframe()
print(frame.head(3))
print(dataset.to_xarray_dataset().smu_voltage.dims)
print("snapshot keys:", list(dataset.snapshot))
```

## Comparing the data models

| | PyMeasure `Results` | QCoDeS `DataSet` |
|---|---|---|
| Storage | A CSV text file for each run, with a `#`-commented header[^pm-procedure] | One SQLite database of experiments and runs[^qc-intro] |
| Run identity | The file name chosen by the user; the graphical interface appends a sequence number[^pm-gui] | A run-ID in the database and a GUID that is unique across databases[^qc-intro] |
| Metadata | The procedure class, its parameters and `Metadata` values in the header[^pm-procedure] | Experiment and sample name, run name, start and end time, the parameters with units and dependencies, and a JSON snapshot of the station[^qc-intro][^qc-snapshots] |

## What a record holds

A PyMeasure file holds the procedure's parameters, its `Metadata` values and one row per `emit`. It has no timestamp column unless the procedure adds one to `DATA_COLUMNS`. The tutorial stores instrument settings, such as parameters retrieved after `startup`, as `Metadata` attributes.[^pm-procedure]

A QCoDeS run holds the registered parameters and their values. Start and end times are stored for the run as a whole, and a time axis exists only if a time parameter is registered, as in the documentation's `ElapsedTimeParameter` example.[^qc-intro][^qc-time] The station snapshot is stored with the run and is taken when the run starts, so parameters set during the run still carry their earlier values in it.[^qc-snapshots] The `metadata` property for free-form tags is described in the documentation as incomplete.[^qc-walkthrough]

```{code-cell} ipython3
pm_data = Results.load(str(csv_path)).data  # header and rows read back from the file
qc_data = dataset.to_pandas_dataframe().reset_index()

fig = go.Figure()
fig.add_scatter(
    x=pm_data["Current (A)"] * 1e3,
    y=pm_data["Voltage (V)"],
    mode="markers",
    name="PyMeasure (CSV)",
)
fig.add_scatter(
    x=qc_data["smu_current"] * 1e3,
    y=qc_data["smu_voltage"],
    mode="markers",
    marker=dict(symbol="x"),
    name="QCoDeS (SQLite)",
)
fig.add_scatter(
    x=[-1, 1], y=[-1, 1], mode="lines", line=dict(dash="dot"), name="1 kΩ, linear"
)
fig.update_xaxes(title_text="Current (mA)")
fig.update_yaxes(title_text="Voltage (V)")
fig.update_layout(height=340)
fig
```

In the plot, the cubic term bends the curve away from the dotted 1 kΩ line at the ends. The two sets of points differ slightly because each run draws different noise values from its own seeded generator.

```{code-cell} ipython3
smu.close()  # releases the instrument name
tmp.cleanup()  # deletes the CSV file and the database
```

## Procedures and datasets in Nominal

Nominal reads CSV files with one timestamp column, and every other column becomes a channel.[^nominal-csv] A sweep recorded against current has no time column, so one is added, such as through a column in `DATA_COLUMNS`.[^pm-procedure] [Test data file formats](../../test-data-file-formats.md) compares CSV with Parquet, HDF5, TDMS and MCAP, and [Telemetry ingestion](../../telemetry-ingestion.md) covers sending values as they are measured.

[instro](https://instro.nominal.io) is under active development: its documentation marks the Software Defined Radio category as new and available only in the unstable package.[^instro-sdr] Its publishers record or send what instruments produce, and the documentation read describes no experiment or dataset layer comparable to PyMeasure's `Results` or QCoDeS's datasets. It provides `attach()`, which adds publishing to an instrument a script already uses. Its documentation calls it in a PyMeasure `Procedure`'s `startup()` and closes the recorder in `shutdown()`, or calls it in a QCoDeS script before the measurement starts.[^instro-pm][^instro-qc] Each reading is published through an instro publisher, such as one that writes to a Nominal dataset, and the library's own file or database is written as before. Test sequencing is in review: an open pull request proposes an OpenHTF-based sequencer.[^instro-pr] [instro: one maintained library for instruments](instro-overview.md) describes the library, [Test sequencing with OpenHTF](test-sequencing-openhtf.md) covers the sequencing layer, and [Bench bring-up](../bench-bringup.md) connects simulated instruments to Nominal with instro.

## Further reading

- [Making a measurement](https://pymeasure.readthedocs.io/en/latest/tutorial/procedure.html) and [Using a graphical interface](https://pymeasure.readthedocs.io/en/latest/tutorial/graphical.html), the PyMeasure tutorials.
- [DataSet introduction](https://microsoft.github.io/Qcodes/dataset/introduction.html), [15 minutes to QCoDeS](https://microsoft.github.io/Qcodes/examples/basic_examples/15_minutes_to_QCoDeS.html) and [Working with snapshots](https://microsoft.github.io/Qcodes/examples/DataSet/Working%20with%20snapshots.html) in the QCoDeS documentation.
- [Current–voltage characteristic](https://en.wikipedia.org/wiki/Current%E2%80%93voltage_characteristic), [Source measure unit](https://en.wikipedia.org/wiki/Source_measure_unit) and [SQLite](https://en.wikipedia.org/wiki/SQLite) on Wikipedia.
- [Instrument drivers: PyMeasure and QCoDeS](instrument-drivers.md), the previous page, and [Test sequencing with OpenHTF](test-sequencing-openhtf.md), the next.
- [Introduction to measurement](../../introduction-to-measurement.md) and [Test design](../../test-design.md).

## References

[^pm-procedure]: ["Making a measurement"](https://pymeasure.readthedocs.io/en/latest/tutorial/procedure.html), PyMeasure documentation: the problems of a plain script, `Procedure`, `Parameter`, `DATA_COLUMNS`, `emit`, `should_stop`, `Results`, `Worker`, `Recorder`, `Metadata` and units in column names. MIT license. Accessed 2026-12-07.

[^pm-gui]: ["Using a graphical interface"](https://pymeasure.readthedocs.io/en/latest/tutorial/graphical.html), PyMeasure documentation: the managed window, the `Experiment` object, the file-name sequence number and the sequencer. MIT license. Accessed 2026-12-07.

[^qc-intro]: ["Introduction"](https://microsoft.github.io/Qcodes/dataset/introduction.html), QCoDeS DataSet documentation: experiments, runs, the run-ID, the GUID and the start and end times. MIT license. Accessed 2026-12-07.

[^qc-15min]: ["15 minutes to QCoDeS"](https://microsoft.github.io/Qcodes/examples/basic_examples/15_minutes_to_QCoDeS.html), QCoDeS documentation: stations, `initialise_or_create_database_at`, experiments, `Measurement`, `register_parameter`, `dond`, `load_by_run_spec`. MIT license. Accessed 2026-12-07.

[^qc-config]: ["QCoDeS config"](https://microsoft.github.io/Qcodes/examples/basic_examples/Configuring_QCoDeS.html), QCoDeS documentation: the configuration is read from the package defaults, the home directory, the `QCODES_CONFIG` environment variable and the working directory, and values can be changed at runtime. MIT license. Accessed 2026-12-07.

[^qc-rc]: [`qcodesrc.json`](https://github.com/microsoft/Qcodes/blob/b948b75e7691f96649cd2d4604561a6ef1c643b9/src/qcodes/configuration/qcodesrc.json), QCoDeS source at commit b948b75: the default `core.db_location` is `~/experiments.db`. MIT license. Accessed 2026-12-07.

[^qc-pandas]: ["Working with Pandas and XArray"](https://microsoft.github.io/Qcodes/examples/DataSet/Working-With-Pandas-and-XArray.html), QCoDeS documentation: `to_pandas_dataframe` and `to_xarray_dataset` and their one-setpoint limitation. MIT license. Accessed 2026-12-07.

[^qc-snapshots]: ["Working with snapshots"](https://microsoft.github.io/Qcodes/examples/DataSet/Working%20with%20snapshots.html), QCoDeS documentation: the station snapshot stored with each run in JSON, taken when the run starts, and the snapshot diff. MIT license. Accessed 2026-12-07.

[^qc-walkthrough]: ["DataSet class walkthrough"](https://microsoft.github.io/Qcodes/examples/DataSet/DataSet-class-walkthrough.html), QCoDeS documentation: the GUID, the two timestamps and the note that the `metadata` feature is not complete. MIT license. Accessed 2026-12-07.

[^qc-time]: ["Measuring X as a function of time"](https://microsoft.github.io/Qcodes/examples/DataSet/Measuring%20X%20as%20a%20function%20of%20time.html), QCoDeS documentation: elapsed time registered as a parameter with `ElapsedTimeParameter`. MIT license. Accessed 2026-12-07.

[^wiki-sqlite]: ["SQLite"](https://en.wikipedia.org/wiki/SQLite), Wikipedia: a serverless relational database that stores the entire database as a single file. CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-iv]: ["Current–voltage characteristic"](https://en.wikipedia.org/wiki/Current%E2%80%93voltage_characteristic), Wikipedia: the relationship between the current through a device and the voltage across it. The article carries a "more citations needed" banner, so it is cited for the definition only. CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-smu]: ["Source measure unit"](https://en.wikipedia.org/wiki/Source_measure_unit), Wikipedia: an instrument that sources voltage and current and measures them at the same time, used for I–V characterization. CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-fg]: ["Function generator"](https://en.wikipedia.org/wiki/Function_generator), Wikipedia: test equipment that generates waveforms, used as a signal source to test circuits. CC BY-SA 4.0. Accessed 2026-12-07.

[^nominal-csv]: ["CSV and Parquet"](https://dev.nominal.io/file-ingestion/csv-parquet/), Nominal documentation: one timestamp column, with every other column a channel. Accessed 2026-12-07.

[^instro-sdr]: ["Software Defined Radio"](https://instro.nominal.io/sdr/), instro documentation: the category is marked new, available only in the unstable package, with no vendor drivers shipped. Apache-2.0 license. Accessed 2026-12-07.

[^instro-pr]: ["feat(sequencer): run OpenHTF test sequences on instro instruments"](https://github.com/nominal-io/instro/pull/815), pull request 815 in the instro repository: an optional package that runs OpenHTF test sequences on instro instruments. Open and not merged at the access date. Apache-2.0 license. Accessed 2026-12-07.

[^instro-pm]: ["Pymeasure Instruments"](https://instro.nominal.io/library/pymeasure/), instro documentation: `attach()`, with the advice to attach in `startup()` and close the recorder in `shutdown()`. Apache-2.0 license. Accessed 2026-12-07.

[^instro-qc]: ["QCoDeS Instruments"](https://instro.nominal.io/library/qcodes/), instro documentation: `attach()`, with the advice to attach before the measurement starts and close the recorder when it ends. Apache-2.0 license. Accessed 2026-12-07.
