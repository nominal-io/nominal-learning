---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# Replacing a historian for engineering test data

{.lead}
A plant historian is built to record a running process for years. Engineering test data asks for something different: every raw value, at high rates, organized by test. This guide covers where the two part ways, and how to move test data without losing what the historian does well.

This guide is for engineers whose test data lives in a plant {gloss}`historian`, and who are deciding whether to move it. It assumes you've read [Historians](engineering-data.md#historians) in Engineering data and warehousing.

{download}`Download this page as a notebook <replacing-a-historian.md>` to run its code in JupyterLab. [Running the notebooks](notebooks/running.md) explains how to set it up.

## What a historian is built for

A historian records the time series of a plant's or machine's tags, so operators can look back at them. In SCADA, PLC and historian software, a tag is a named value, which these guides call a {gloss}`channel`.

Ignition's Tag Historian is one example. When history is enabled on a tag, its data "is stored automatically in your SQL database in an efficient format", and the module has options for partitioning and deleting old data.[^ign-historian] Three design choices follow from the job of watching a process for years:

- **Store changes, not samples.** A historian stores a value only when it has changed enough. The threshold is the {gloss}`deadband`.
- **Sample at the process's pace.** A historian checks a tag when its value changes, at a set rate, or at the rate of a tag group.[^ign-history]
- **Organize by tag and time.** The question a historian answers is what a tag did between two times.

## How a deadband decides what's stored

Ignition has two deadband styles:[^ign-history]

- **Discrete** stores a new value only when it differs from the last stored value by at least the deadband.
- **Analog** treats the deadband as a compression threshold. Each time the value changes, it calculates upper and lower slopes, and stores a value only when the value breaks out of them. Ignition calls it "a modified version of the 'Sliding Window' algorithm".

In Ignition's example, an Analog deadband of about 5% of a signal's range made the stored data 54% smaller than the raw data. With **Deadband Mode** set to **Off**, "all values are stored when the timestamp changes".[^ign-history]

The saving is real, and so is the cost: values the historian doesn't store are gone.

## Where engineering test data differs

A process runs for months near one operating point. A test runs for minutes or hours, and exists to move a system through conditions it doesn't normally see. That changes four things:

| | Process data in a historian | Engineering test data |
| --- | --- | --- |
| What matters | The trend, over months | The detail, including short events |
| Compression | A deadband drops small changes | Raw values are kept, and reduced only for display |
| Organized by | Tag and time | The {gloss}`run`, and the unit tested |
| Read by | Operators, looking back | Engineers, comparing runs |

Keeping {gloss}`raw data` is the sharpest difference. A dyno's loaded-test script, for example, logs raw, unfiltered values, because "a filter can always be applied to logged data afterward, but information removed by filtering before logging cannot be recovered". [Downsampling for display](engineering-data.md#downsampling-for-display) covers how to chart long recordings without discarding data.

Organization is the other. A historian can tell you what a pressure did last Tuesday. A test engineer asks what it did during run 12 on unit 4, and how that compares with run 11. That question needs the run and the unit stored with the data. See [Finding data later](engineering-data.md#finding-data-later).

## Worked example: what a deadband does to a brake trace

This example uses `auto.fsae_endurance_laps`, from this site's [sample data](../reference/sample-data/index.md): three consecutive laps of a Formula SAE car in an endurance event, recorded by the car's data logger at 100 Hz.[^fsae-data] It takes the front brake pressure from the first lap, and applies a Discrete-style deadband: a value is stored only when it differs from the last stored value by at least the deadband.

```{code-cell} ipython3
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from learning.data.auto import fsae_endurance_laps
from learning.style import set_matplotlib_style

set_matplotlib_style()  # plots that suit the page in its light and dark themes

lap = fsae_endurance_laps.df  # the first lap; the file downloads on first use
t = lap["Lap_Time_s"].to_numpy()
pressure = lap["Front_brake_psi"].to_numpy()


def stored_with_deadband(values, deadband):
    """Return the indexes a historian keeps: each value that moved by at least the deadband."""
    kept = [0]
    for i in range(1, len(values)):
        if abs(values[i] - values[kept[-1]]) >= deadband:
            kept.append(i)
    return np.array(kept)


def brake_applications(values, threshold=50):
    """Count the times the pressure rises through the threshold, in psi."""
    above = values > threshold
    return int((above[1:] & ~above[:-1]).sum())
```

A reader of the historian sees each stored value held until the next one. Count what each deadband stores, the highest pressure it keeps, and how many brake applications that held trace shows:

```{code-cell} ipython3
rows = []
for deadband in (0, 5, 25, 100):
    kept = stored_with_deadband(pressure, deadband)
    # The stored value in force at each raw sample
    held = pressure[kept][
        np.searchsorted(kept, np.arange(len(pressure)), side="right") - 1
    ]
    rows.append(
        {
            "Deadband (psi)": deadband,
            "Values stored": len(kept),
            "Stored (%)": 100 * len(kept) / len(pressure),
            "Highest stored value (psi)": pressure[kept].max(),
            "Brake applications seen": brake_applications(held),
        }
    )
# No index column: each row is identified by its deadband
pd.DataFrame(rows).style.hide(axis="index").format(precision=1)
```

The count treats each rise through 50 psi as one brake application. A 5 psi deadband stores 16% of the values, and its held trace shows 20 of the lap's 22 brake applications. A 25 psi deadband stores 4% and shows 17. Both keep the lap's highest pressure. A 100 psi deadband stores under 1% of the values. It shows 9 brake applications, and its highest stored value is 70 psi below the real peak. Plot the raw values against what that deadband kept:

```{code-cell} ipython3
kept = stored_with_deadband(pressure, 100)
fig, ax = plt.subplots()
ax.plot(t, pressure, linewidth=0.8, label="Raw, 100 Hz")
ax.step(t[kept], pressure[kept], where="post", label="Stored, 100 psi deadband")
ax.set(xlabel="Lap time (s)", ylabel="Front brake pressure (psi)")
ax.legend()
plt.show()
```

Nothing in the stored trace shows what was dropped. If the test is about the events a deadband removes, the deadband has to be smaller than the smallest one that matters, and you have to know that size before you record.

The same word means something else in alarm software, where a deadband stops an alarm from chattering. See [Fixing nuisance alarms](alarms.md#fixing-nuisance-alarms).

## Moving test data out of a historian

Work through these steps in order:

1. **List what the tests need.** For each test, write down the channels, their {gloss}`sample rates <sample rate>`, and the shortest event you need to see.
2. **Check what the historian stores now.** Compare each tag's deadband and sample mode with that list. The example above shows the check.
3. **Record raw values at the source.** Send test channels to the new store from the instrument, the {gloss}`DAQ <data acquisition>` or the control software, not from the historian's compressed copy. [Telemetry ingestion](telemetry-ingestion.md) covers the path.
4. **Carry the context.** Bring each channel's {gloss}`engineering units` and description, and mark each test as a run on the unit it tested.
5. **Run both for a while.** Compare the two stores on the same test before you rely on the new one.
6. **Decide what to do with history.** Export old test data if you'll compare against it. It keeps whatever the deadband kept.

## What to keep

Replacing a historian for test data doesn't mean removing it from the plant. Keep it for what it's built for:

- **The process record.** Utilities, facility conditions and long-running equipment suit change-based storage.
- **Operator displays and alarms.** The SCADA system's trends and alarm history often read from the historian. [Alarms](alarms.md) covers what alarm software does with them.
- **Regulated records.** Check what your industry requires before you move or delete anything. See [Retention](engineering-data.md#retention).

A test can still use the historian's data. Facility channels, such as supply pressure or cell temperature, are context for a run. Copy the ones a test needs into the test's store, with their timestamps, and align them as [Time-series data](time-series-data.md#aligning-channels) describes.

## Where this fits in Nominal

A Nominal dataset takes time-series data streamed from the system as it runs, or uploaded from files.[^nominal-data-model] Runs mark time ranges on an asset, which represents a physical piece of equipment, such as a unit under test.[^nominal-data-model] To chart a long recording, Nominal's decimation reads a fixed number of time buckets, each with the minimum, maximum and mean of its points, "while keeping spikes visible".[^nominal-decimate]

- [Data model core concepts](https://docs.nominal.io/platform/data-model/), on datasets, assets, runs and events.
- [Python client quickstart](https://docs.nominal.io/python/guides/quickstart/), for a first upload.
- [Direct file ingestion](https://docs.nominal.io/file-ingestion/), for files exported from another system.
- [The Nominal stack](https://docs.nominal.io/platform/stack/), on the client libraries and connectors.
- [nominal.io](https://nominal.io), the product site.

## Further reading

- Inductive Automation, [Configuring Tag History](https://docs.inductiveautomation.com/docs/8.1/ignition-modules/tag-historian/configuring-tag-history), on deadband styles and sample modes in one historian.
- Inductive Automation, [Tag Historian](https://docs.inductiveautomation.com/docs/8.1/ignition-modules/tag-historian), an overview of the module.

## Related guides

- [Engineering data and warehousing](engineering-data.md), on historians, time-series databases and retention.
- [Alarms](alarms.md), on the other job a deadband does.
- [Time-series data](time-series-data.md), on aligning channels from two sources.

## References

[^ign-history]: Inductive Automation, ["Configuring Tag History"](https://docs.inductiveautomation.com/docs/8.1/ignition-modules/tag-historian/configuring-tag-history), Ignition 8.1 documentation, updated 2026-01-23. Retrieved 2026-12-03.
[^ign-historian]: Inductive Automation, ["Tag Historian"](https://docs.inductiveautomation.com/docs/8.1/ignition-modules/tag-historian), Ignition 8.1 documentation, updated 2024-05-23. Retrieved 2026-12-03.
[^nominal-data-model]: Nominal, ["Data model core concepts"](https://docs.nominal.io/platform/data-model/). Retrieved 2026-12-03.
[^nominal-decimate]: Nominal, ["Decimate data"](https://docs.nominal.io/python/guides/datasets/decimating-data/), Python client guide. Retrieved 2026-12-03.
[^fsae-data]: Nominal, ["UCONN_FSAE_2016_Endurance"](https://huggingface.co/datasets/nominal-io/UCONN_FSAE_2016_Endurance), Hugging Face dataset. Data from the University of Connecticut's 2016 Formula SAE car at FSAE Michigan, recorded on an AIM data logger. MIT license. Retrieved 2026-12-04.
