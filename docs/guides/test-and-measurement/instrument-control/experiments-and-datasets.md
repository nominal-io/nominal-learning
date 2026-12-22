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
[PyMeasure](https://pymeasure.readthedocs.io) and [QCoDeS](https://microsoft.github.io/Qcodes/) wrap a measurement in a structure that records its data: PyMeasure writes a CSV file with a header, and QCoDeS writes runs into a SQLite database.

{download}`This page as a notebook <experiments-and-datasets.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code runs a simulated sweep, requires no instrument, and writes only to a temporary folder.

## Overview

An [instrument driver](instrument-drivers.md) reads and sets one value at a time. A measurement is a sequence of such steps with a record of the settings that produced the data. A plain loop stores no input parameters, saves data only if it completes, and leaves the instrument in an undetermined state if cancelled.[^pm-procedure] PyMeasure addresses this with a `Procedure` and a `Results` file, and QCoDeS with a `Measurement` and a database of runs.[^pm-procedure][^qc-intro]

```{figure} images/Embedded-World-2014-Oszilloskop-und-Funktionsgenerator.jpg
:alt: A function generator stacked beneath an oscilloscope, with a coaxial cable running from the generator to the oscilloscope input and a falling ramp on the oscilloscope screen
:width: 55%

A function generator under an oscilloscope: a signal source and an instrument that records the response.[^wiki-fg] Photo by Ordercrazy, [CC0](https://creativecommons.org/publicdomain/zero/1.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File%3AEmbedded_World_2014_Oszilloskop_und_Funktionsgenerator.jpg).
```

Both examples run a 21-step {gloss}`sweep` on a stand-in function that returns the voltage across a slightly nonlinear resistor for a given current, plus seeded noise. It plays the part of a {gloss}`source-measure unit <instrument>` recording an [I–V curve](https://en.wikipedia.org/wiki/Current%E2%80%93voltage_characteristic).[^wiki-iv][^wiki-smu] Files go to a temporary folder that the last cell deletes.

```{code-cell} ipython3
import tempfile
from pathlib import Path

import numpy as np

tmp = tempfile.TemporaryDirectory()  # every file below is written here
folder = Path(tmp.name)


def stand_in(current, rng):
    """Voltage across a 1 kOhm resistor with a cubic term and 2 mV of noise."""
    return 1000.0 * current + 2e5 * current**3 + rng.normal(0, 2e-3)
```

## PyMeasure: a procedure and its results

A measurement is a subclass of `Procedure`. Its inputs are typed class attributes, and `DATA_COLUMNS` fixes the columns of the data file. `startup` configures the instruments, `execute` holds the loop and emits one row per point, and `shutdown` leaves the instrument safe.[^pm-procedure]

A `Results` object creates the file and writes the parameters in a `#`-commented header. A `Worker` runs the procedure in a thread and appends each emitted row. A `Metadata` attribute, such as a start time, is also stored in the header.[^pm-procedure]

```{code-cell} ipython3
from pymeasure.experiment import FloatParameter, Procedure, Results, Worker


class IVProcedure(Procedure):
    max_current = FloatParameter("Maximum current", units="A", default=1e-3)
    DATA_COLUMNS = ["Current (A)", "Voltage (V)"]

    def startup(self):
        self.rng = np.random.default_rng(
            1
        )  # a real procedure configures the instrument here

    def execute(self):
        for current in np.linspace(-self.max_current, self.max_current, 21):
            voltage = stand_in(current, self.rng)
            self.emit("results", {"Current (A)": current, "Voltage (V)": voltage})


csv_path = folder / "iv.csv"
results = Results(IVProcedure(), str(csv_path))
worker = Worker(results)
worker.start()
worker.join(timeout=60)

print("\n".join(csv_path.read_text().splitlines()[:10]))
```

`Results.load` rebuilds the procedure from the header, and `Results.data` returns the rows as a pandas `DataFrame`.[^pm-procedure]

## QCoDeS: a database of runs

QCoDeS stores data in one SQLite database that holds experiments, each containing runs. A `DataSet` is one run.[^qc-intro] The `dond` function ("do n-dimensional") takes a sweep object, `LinSweep(parameter, start, stop, num_points, delay)`, followed by the parameters to read. It registers them, runs the loop and saves the result as a run. A `Parameter` is a value that can be read, set or both.[^qc-15min]

```{code-cell} ipython3
import qcodes as qc
from qcodes.dataset import (
    LinSweep,
    dond,
    initialise_or_create_database_at,
    load_or_create_experiment,
)
from qcodes.parameters import Parameter

qc.config.core.db_location = str(folder / "iv.db")  # the default is ~/experiments.db
initialise_or_create_database_at(folder / "iv.db")
experiment = load_or_create_experiment("iv_demo", sample_name="1 kohm stand-in")

rng = np.random.default_rng(1)
current = Parameter("current", unit="A", set_cmd=None, initial_value=0.0)
voltage = Parameter("voltage", unit="V", get_cmd=lambda: stand_in(current(), rng))

result, _, _ = dond(
    LinSweep(current, -1e-3, 1e-3, 21, 0),
    voltage,
    exp=experiment,
    show_progress=False,
)
dataset = result  # one run in the database
print(dataset.run_id, dataset.guid)
print(dataset.to_pandas_dataframe().head(3))
```

A run has a run-ID, an increasing integer in the database, and a GUID that identifies it across databases.[^qc-intro] `to_pandas_dataframe` returns a table indexed by the setpoints, and `to_xarray_dataset` returns an xarray dataset.[^qc-pandas]

## Comparing the data models

| | PyMeasure `Results` | QCoDeS `DataSet` |
|---|---|---|
| Storage | A CSV file for each run, with a `#`-commented header[^pm-procedure] | One SQLite database of experiments and runs[^qc-intro] |
| Run identity | The file name chosen by the user[^pm-gui] | A run-ID and a GUID that is unique across databases[^qc-intro] |
| Metadata | The procedure class, its parameters and `Metadata` values[^pm-procedure] | Experiment, sample and run names, start and end times, and a JSON snapshot of the station taken when the run starts[^qc-intro][^qc-snapshots] |

```{code-cell} ipython3
tmp.cleanup()  # deletes the CSV file and the database
```

## Procedures and datasets in Nominal

Nominal reads CSV files with one timestamp column, and every other column becomes a channel.[^nominal-csv] A sweep recorded against current has no time column, so one is added, such as through a column in `DATA_COLUMNS`.[^pm-procedure] instro's publishers send what PyMeasure and QCoDeS instruments produce to a Nominal dataset, through `attach()`, without changing the driver.[^instro-pm][^instro-qc] The [instro page](instro-overview.md) describes the library.

## Further reading

- [Making a measurement](https://pymeasure.readthedocs.io/en/latest/tutorial/procedure.html), the PyMeasure tutorial.
- [DataSet introduction](https://microsoft.github.io/Qcodes/dataset/introduction.html) and [15 minutes to QCoDeS](https://microsoft.github.io/Qcodes/examples/basic_examples/15_minutes_to_QCoDeS.html) in the QCoDeS documentation.
- [Current–voltage characteristic](https://en.wikipedia.org/wiki/Current%E2%80%93voltage_characteristic) on Wikipedia.
- [Test sequencing with OpenHTF](test-sequencing-openhtf.md), the next page.

## References

[^pm-procedure]: ["Making a measurement"](https://pymeasure.readthedocs.io/en/latest/tutorial/procedure.html), PyMeasure documentation: the problems of a plain script, `Procedure`, `Parameter`, `DATA_COLUMNS`, `emit`, `should_stop`, `Results`, `Worker`, `Recorder`, `Metadata` and units in column names. MIT license. Accessed 2026-12-07.

[^pm-gui]: ["Using a graphical interface"](https://pymeasure.readthedocs.io/en/latest/tutorial/graphical.html), PyMeasure documentation: the file-name sequence number. MIT license. Accessed 2026-12-07.

[^qc-intro]: ["Introduction"](https://microsoft.github.io/Qcodes/dataset/introduction.html), QCoDeS DataSet documentation: experiments, runs, the run-ID, the GUID and the start and end times. MIT license. Accessed 2026-12-07.

[^qc-15min]: ["15 minutes to QCoDeS"](https://microsoft.github.io/Qcodes/examples/basic_examples/15_minutes_to_QCoDeS.html), QCoDeS documentation: stations, `initialise_or_create_database_at`, experiments, `Measurement`, `register_parameter`, `dond`, `load_by_run_spec`. MIT license. Accessed 2026-12-07.



[^qc-pandas]: ["Working with Pandas and XArray"](https://microsoft.github.io/Qcodes/examples/DataSet/Working-With-Pandas-and-XArray.html), QCoDeS documentation: `to_pandas_dataframe` and `to_xarray_dataset` and their one-setpoint limitation. MIT license. Accessed 2026-12-07.

[^qc-snapshots]: ["Working with snapshots"](https://microsoft.github.io/Qcodes/examples/DataSet/Working%20with%20snapshots.html), QCoDeS documentation: the station snapshot stored with each run in JSON, taken when the run starts, and the snapshot diff. MIT license. Accessed 2026-12-07.




[^wiki-iv]: ["Current–voltage characteristic"](https://en.wikipedia.org/wiki/Current%E2%80%93voltage_characteristic), Wikipedia: the relationship between the current through a device and the voltage across it. The article carries a "more citations needed" banner, so it is cited for the definition only. CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-smu]: ["Source measure unit"](https://en.wikipedia.org/wiki/Source_measure_unit), Wikipedia: an instrument that sources voltage and current and measures them at the same time, used for I–V characterization. CC BY-SA 4.0. Accessed 2026-12-07.

[^wiki-fg]: ["Function generator"](https://en.wikipedia.org/wiki/Function_generator), Wikipedia: test equipment that generates waveforms, used as a signal source to test circuits. CC BY-SA 4.0. Accessed 2026-12-07.

[^nominal-csv]: ["CSV and Parquet"](https://dev.nominal.io/file-ingestion/csv-parquet/), Nominal documentation: one timestamp column, with every other column a channel. Accessed 2026-12-07.



[^instro-pm]: ["Pymeasure Instruments"](https://instro.nominal.io/library/pymeasure/), instro documentation: `attach()`, with the advice to attach in `startup()` and close the recorder in `shutdown()`. Apache-2.0 license. Accessed 2026-12-07.

[^instro-qc]: ["QCoDeS Instruments"](https://instro.nominal.io/library/qcodes/), instro documentation: `attach()`, with the advice to attach before the measurement starts and close the recorder when it ends. Apache-2.0 license. Accessed 2026-12-07.
