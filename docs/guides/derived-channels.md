---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# Derived channels

{.lead}
A derived channel is calculated from other channels rather than measured, such as a filtered pressure or a power from voltage and current. This guide covers how to define one once, apply it to every stored run, and keep its results the same for everyone.

This guide is for engineers who calculate values from recorded test data, and for the people who maintain those calculations. It assumes you've read [Time-series data](time-series-data.md).

{download}`Download this page as a notebook <derived-channels.md>` to run its code in JupyterLab. [Running the notebooks](notebooks/running.md) explains how to set it up.

## What a derived channel is

A {gloss}`derived channel` is a {gloss}`channel` calculated from other channels rather than measured. It's also called a calculated channel, a computed channel or a math channel. Three kinds cover most cases:

- **A conversion** of one channel, such as a pressure in psig to kPa.
- **A {gloss}`filter`** on one channel, such as a low-pass filter that removes {gloss}`noise`.
- **A combination** of several channels, such as power from voltage and current.

The {gloss}`raw data` is the record of the test. A derived channel is an opinion about them: which factor, which filter, which inputs. Keep the raw data, and store the definition of each derived channel beside it.

## Why per-engineer scripts drift

When each engineer calculates a value in their own script, the scripts start alike and move apart. Each difference is small:

- One script converts psi to kPa with 6.895, another with 6.894757.
- One smooths with a moving average, another with a low-pass filter.
- One drops the first second of each {gloss}`run`, another doesn't.

Each choice is defensible. Together they mean two engineers report different numbers from the same recording, and nobody can say which is the result. A script on a laptop also leaves no record of which version made a number. [Data provenance](data-provenance.md#what-to-record) lists what to record so a result can be traced.

The fix is to write the definition once, give it a name and a version, and apply that to every run.

## What a definition has to pin down

### Units

A definition names the unit of each input and of its output. For a conversion, take the factor from a standard. NIST gives 1 psi as 6.894757 kPa.[^nist-sp811] Store the output's {gloss}`engineering units` with the derived channel, as [Engineering data and warehousing](engineering-data.md#finding-data-later) describes.

### Time alignment

Channels don't share timestamps, so a definition with two inputs has to say how their values pair up. That's {gloss}`time alignment`. [Aligning channels](time-series-data.md#aligning-channels) shows one way: put both on one list of timestamps, and carry each channel's last value forward.

In pandas, `merge_asof` does this, matching "on nearest key rather than equal keys". Its `tolerance` sets how far apart two matched timestamps may be.[^pandas-asof] Without a limit, a value can be paired with one from long before.

### Gaps

A gap in an input is a gap in the output. Don't let a definition fill it silently:

- A filter run across a gap blends values from either side of it. Filter each unbroken stretch separately.
- A carried-forward value shouldn't outlive the tolerance above.
- A missing input makes the output missing, not zero. [What test data is made of](engineering-data.md#what-test-data-is-made-of) explains why a gap must stay a gap.

### Filters

A filter is defined by more than its name. Write down its type, order, cutoff frequency, and whether it runs forward only or forward and backward. A forward-only filter delays the signal. SciPy's `sosfiltfilt` is "a forward-backward digital filter", and in its documentation's example the phase of its output matches the input, where the forward-only output has "a significant phase delay".[^scipy-sosfiltfilt]

A filter's cutoff also depends on the {gloss}`sample rate`, so a definition has to read each run's rate rather than assume one. [Measurement quality](measurement-quality.md#sample-rate-and-aliasing) covers what the sample rate limits.

## Versioning a definition

Treat a definition like code, because it is code:

1. **Give it a name and a version.** `chamber_pressure_filtered`, version 2.
2. **Change the version when the result changes.** A new cutoff is a new version. A comment isn't.
3. **Record the version with each result.** A number in a report then points to the definition that made it.
4. **Keep old versions.** A result from last year should be reproducible with last year's definition.

## Recomputing when raw data changes

Raw data changes more often than it seems: a late upload fills a gap, a {gloss}`calibration` correction is applied, or a run's time range is fixed. A derived channel made before the change is then stale.

There are two ways to handle it:

- **Calculate when read.** Store only the definition, and compute the derived channel each time someone asks for it. It can't go stale, and it costs compute on every read.
- **Calculate and store.** Store the result as a channel, with the definition's version and the time it was made. Reads are fast, and you need a rule for recomputing when an input changes.

Whichever you choose, the raw channels and the definition are the source. A stored result is a copy.

## Worked example: one definition, three laps

This example uses `auto.fsae_endurance_laps`, from this site's [sample data](../reference/sample-data/index.md): three consecutive laps of a Formula SAE car in an endurance event, recorded by the car's data logger at 100 Hz.[^fsae-data] Each lap stands in for a {gloss}`run`. The derived channel is the front brake pressure, converted from psi to kPa and low-pass filtered.

```{code-cell} ipython3
import numpy as np
import pandas as pd
from scipy import signal

from learning.data.auto import fsae_endurance_laps

# One file for each lap; the files download on first use
runs = {}
for path in fsae_endurance_laps.paths.values():
    lap = pd.read_csv(path)
    name = f"lap {path.stem.rpartition('_')[2]}"
    runs[name] = lap.set_index("Lap_Time_s")["Front_brake_psi"]

# The recording has no gaps, so remove two seconds from one lap to stand in for a dropout
runs["lap 5"] = runs["lap 5"].drop(runs["lap 5"].loc[30:32].index)
```

The definition is one function, with its name, version, units and filter written down. It converts with NIST's factor, and filters each unbroken stretch on its own, so the filter never runs across a gap:

```{code-cell} ipython3
DEFINITION = {
    "name": "front_brake_filtered",
    "version": 1,
    "input": "Front_brake, psi",
    "output unit": "kPa",
    "filter": "Butterworth low-pass, 4th order, 10 Hz, forward-backward",
}
KPA_PER_PSI = 6.894757


def front_brake_filtered(psi):
    """Apply version 1 of the definition to one run's raw pressure."""
    step = np.median(np.diff(psi.index))  # the run's own sample interval
    sos = signal.butter(4, 10, "lowpass", fs=1 / step, output="sos")
    kpa = psi * KPA_PER_PSI
    # A new stretch starts wherever the gap between samples is more than 1.5 steps
    stretch = (np.diff(kpa.index, prepend=kpa.index[0]) > 1.5 * step).cumsum()
    filtered = [signal.sosfiltfilt(sos, part) for _, part in kpa.groupby(stretch)]
    return pd.Series(
        np.concatenate(filtered), index=kpa.index, name=DEFINITION["name"]
    )


derived = {name: front_brake_filtered(raw) for name, raw in runs.items()}
```

Compare it with two scripts that each make a reasonable, different choice. Script A rounds the factor to 6.895 and uses a 0.5 s moving average. Script B uses the same factor and filter as the definition, but runs the filter forward only:

```{code-cell} ipython3
def script_a(psi):
    return (psi * 6.895).rolling(50, min_periods=1).mean()


def script_b(psi):
    sos = signal.butter(4, 10, "lowpass", fs=100, output="sos")
    return pd.Series(signal.sosfilt(sos, psi * KPA_PER_PSI), index=psi.index)


rows = []
for name, raw in runs.items():
    results = {
        "Definition v1": derived[name],
        "Script A": script_a(raw),
        "Script B": script_b(raw),
    }
    row = {"Run": name}
    for label, result in results.items():
        row[f"{label}: peak (kPa)"] = result.max()
        row[f"{label}: at (s)"] = result.idxmax()
    rows.append(row)
pd.DataFrame(rows).set_index("Run").round(2)
```

Each pair of columns is the highest filtered pressure in the lap, and the lap time it occurs at. Script A's moving average reports peaks 6% to 21% below the definition's, and on laps 3 and 5 it picks a different stop as the hardest one. Script B's forward-only filter puts each peak 10 to 40 ms later, and on lap 5 reports about 30 kPa more. None of the scripts is wrong. They're three definitions that share a name.

Applied twice, the definition gives the same values, so anyone who runs version 1 on a run gets the same derived channel:

```{code-cell} ipython3
again = {name: front_brake_filtered(raw) for name, raw in runs.items()}
matches = {name: bool(np.array_equal(derived[name], again[name])) for name in runs}
times = derived["lap 5"].index
print(f"Same result each time: {matches}")
print(
    f"Lap 5 has no values between {times[times < 30][-1]:.2f} s and {times[times > 32][0]:.2f} s"
)
```

Lap 5's gap is still a gap in the derived channel.

## Where this fits in Nominal

In a Nominal workbook, a chart plots variables, each a channel plus any transformation of its data, such as a unit conversion or a time derivative. A formula is a variable built from other variables.[^nominal-on-console] A formula's inputs don't need the same rate: its output takes its timing from the first variable, and each other input contributes its most recent point from up to 1 second before.[^nominal-on-console] Variables refer to a channel by ref name and channel name rather than by dataset, so one workbook, saved as a template, opens the same analysis on each new run or asset.[^nominal-on-console][^nominal-template]

- [Live monitoring during a test](https://docs.nominal.io/platform/data-model/paradigms/stories/on-console/), on variables, transformations and formulas.
- [Using workbook templates](https://docs.nominal.io/quickstart/quick/quick-template/), on opening one analysis on any asset or run.
- [Data model core concepts](https://docs.nominal.io/platform/data-model/), on channels, units and runs.
- [Python client quickstart](https://docs.nominal.io/python/guides/quickstart/), for a first upload.
- [nominal.io](https://nominal.io), the product site.

## Further reading

- NIST, [Guide for the Use of the International System of Units (SI)](https://www.nist.gov/pml/special-publication-811), Special Publication 811, for conversion factors.
- SciPy, [Signal processing (scipy.signal)](https://docs.scipy.org/doc/scipy/reference/signal.html), for filter design and filtering functions.
- [Frequency domain](frequency-domain.md#filters-in-the-frequency-domain), on what a filter passes and what it costs in the time domain.

## Related guides

- [Time-series data](time-series-data.md), on aligning channels before combining them.
- [Measurement quality](measurement-quality.md), on the accuracy and noise of the inputs.
- [Engineering data and warehousing](engineering-data.md), on storing units and context with the data.

## References

[^nist-sp811]: NIST, ["NIST Guide to the SI, Appendix B.9: Factors for units listed by kind of quantity or field of science"](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b9), Special Publication 811, Pressure or stress. Retrieved 2026-12-03.
[^pandas-asof]: pandas, [`pandas.merge_asof`](https://pandas.pydata.org/docs/reference/api/pandas.merge_asof.html), pandas documentation. Retrieved 2026-12-03.
[^scipy-sosfiltfilt]: SciPy, [`scipy.signal.sosfiltfilt`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.sosfiltfilt.html), SciPy 1.18.0 manual. Retrieved 2026-12-03.
[^nominal-on-console]: Nominal, ["Live monitoring during a test"](https://docs.nominal.io/platform/data-model/paradigms/stories/on-console/), "How does analysis work in Nominal?". Retrieved 2026-12-03.
[^nominal-template]: Nominal, ["Using workbook templates"](https://docs.nominal.io/quickstart/quick/quick-template/). Retrieved 2026-12-03.
[^fsae-data]: Nominal, ["UCONN_FSAE_2016_Endurance"](https://huggingface.co/datasets/nominal-io/UCONN_FSAE_2016_Endurance), Hugging Face dataset. Data from the University of Connecticut's 2016 Formula SAE car at FSAE Michigan, recorded on an AIM data logger. MIT license. Retrieved 2026-12-04.
