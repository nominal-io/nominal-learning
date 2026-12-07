---
icon: file-binary
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 2. IQ files and SigMF
{.lead}
A recording of a radio signal is an array of {gloss}`IQ samples` written to a file as raw bytes. The file records neither its data type nor its sample rate, so a second file of metadata, standardized as SigMF, describes both.

{download}`This page as a notebook <iq-files-and-sigmf.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses IQEngine's `synthetic` example recording from `learning.data`, which downloads on first use, and requires no radio.

## Overview

A baseband signal is a sequence of complex numbers, $I + jQ$, as described in [What is a software-defined radio?](sdr-overview.md). The two parts are the [in-phase and quadrature components](https://en.wikipedia.org/wiki/In-phase_and_quadrature_components) of the signal, the outputs of the two branches of a quadrature receiver.[^wiki-iq][^mw101-iq] The sample stream comes from the analog-to-digital converter of a [software-defined radio](https://en.wikipedia.org/wiki/Software-defined_radio).[^wiki-sdr] Saving it to a file allows offline analysis, sharing with a colleague and the assembly of a dataset.[^pysdr-iq] The usual file is binary: a series of bytes with no separators, headers or text. A text or CSV file stores the same numbers in several times the space, and a recording at a high sample rate can reach gigabytes. IQ data from an ADC resembles random numbers, so recordings are not normally compressed.[^pysdr-iq]

```{raw} html
<svg viewBox="0 0 880 300" role="img" aria-label="A SigMF recording: a .sigmf-meta JSON file with global, captures and annotations, which describes a .sigmf-data file of interleaved IQ samples" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="sigmf-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <rect x="20" y="20" width="400" height="250" rx="10"/>
  <text x="40" y="50" fill="currentColor" stroke="none" font-weight="600">recording.sigmf-meta</text>
  <text x="40" y="70" fill="currentColor" stroke="none" opacity=".7" font-size="13">JSON text</text>
  <g fill="currentColor" stroke="none" font-family="monospace" font-size="14">
    <text x="40" y="104">"global": {</text>
    <text x="60" y="126">"core:datatype": "cf32_le",</text>
    <text x="60" y="148">"core:sample_rate": 480000,</text>
    <text x="40" y="170">},</text>
    <text x="40" y="192">"captures": [{</text>
    <text x="60" y="214">"core:sample_start": 0,</text>
    <text x="60" y="236">"core:frequency": 8486285000</text>
    <text x="40" y="258">}], "annotations": []</text>
  </g>
  <rect x="460" y="20" width="400" height="250" rx="10"/>
  <text x="480" y="50" fill="currentColor" stroke="none" font-weight="600">recording.sigmf-data</text>
  <text x="480" y="70" fill="currentColor" stroke="none" opacity=".7" font-size="13">raw bytes, no header</text>
  <g fill="currentColor" stroke="none" text-anchor="middle" font-size="14">
    <rect x="480" y="100" width="76" height="36" rx="5" fill-opacity=".18"/><text x="518" y="124">I[0]</text>
    <rect x="560" y="100" width="76" height="36" rx="5" fill="none" stroke="currentColor" stroke-width="1.5"/><text x="598" y="124">Q[0]</text>
    <rect x="640" y="100" width="76" height="36" rx="5" fill-opacity=".18"/><text x="678" y="124">I[1]</text>
    <rect x="720" y="100" width="76" height="36" rx="5" fill="none" stroke="currentColor" stroke-width="1.5"/><text x="758" y="124">Q[1]</text>
    <text x="826" y="124">...</text>
    <rect x="480" y="150" width="76" height="36" rx="5" fill-opacity=".18"/><text x="518" y="174">I[n]</text>
    <rect x="560" y="150" width="76" height="36" rx="5" fill="none" stroke="currentColor" stroke-width="1.5"/><text x="598" y="174">Q[n]</text>
  </g>
  <text x="480" y="226" fill="currentColor" stroke="none" opacity=".8" font-size="13">read with the data type, sample rate</text>
  <text x="480" y="246" fill="currentColor" stroke="none" opacity=".8" font-size="13">and center frequency from the meta file</text>
  <path d="M420 145H455" marker-end="url(#sigmf-arrow)"/>
  <text x="440" y="136" fill="currentColor" stroke="none" text-anchor="middle" font-size="13" opacity=".8">describes</text>
  <text x="440" y="292" fill="currentColor" stroke="none" text-anchor="middle" opacity=".7" font-size="13">the two files share a base name</text>
</svg>
```

The cost of this format is that a binary file holds no description of itself. The reader must know how to cut the bytes into numbers and what the numbers mean physically. The sections below cover the first problem, the byte layout, and then the second, which SigMF addresses.

```{code-cell} ipython3
import json

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import signal

from learning.data.rf import sigmf_synthetic
from learning.style import set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes

recording = (
    sigmf_synthetic.native
)  # IQEngine's "synthetic" example, downloaded on first use
rate = recording.sample_rate  # samples per second
iq = recording.read_samples()  # a one-dimensional complex64 array
print(
    f"{iq.size:,} samples at {rate:,.0f} S/s = {iq.size / rate:.2f} s, dtype {iq.dtype}"
)
```

## Byte layout

A file of complex samples stores the real and imaginary parts alternately: $I_0, Q_0, I_1, Q_1, \dots$. A reader reads a run of numbers and regroups them in pairs. The SigMF specification fixes this order for complex data, with the in-phase component first, and requires that the file contain nothing but samples.[^sigmf-spec]

```{raw} html
<svg viewBox="0 0 880 270" role="img" aria-label="Bytes of a complex file: for cf32_le, each sample is a 4-byte float I followed by a 4-byte float Q; for ci16_le, each component is 2 bytes" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <text x="20" y="22" fill="currentColor" stroke="none" font-weight="600">cf32_le</text>
  <text x="20" y="42" fill="currentColor" stroke="none" opacity=".7" font-size="13">complex64 in NumPy: 8 bytes per sample</text>
  <g transform="translate(20 55)">
    <rect x="0" y="0" width="130" height="46" rx="6" fill="currentColor" fill-opacity=".18"/>
    <rect x="130" y="0" width="130" height="46" rx="6"/>
    <rect x="270" y="0" width="130" height="46" rx="6" fill="currentColor" fill-opacity=".18"/>
    <rect x="400" y="0" width="130" height="46" rx="6"/>
    <rect x="540" y="0" width="130" height="46" rx="6" fill="currentColor" fill-opacity=".18"/>
    <rect x="670" y="0" width="130" height="46" rx="6"/>
    <g fill="currentColor" stroke="none" text-anchor="middle">
      <text x="65" y="22">I[0]</text><text x="65" y="39" font-size="12" opacity=".7">4 bytes</text>
      <text x="195" y="22">Q[0]</text><text x="195" y="39" font-size="12" opacity=".7">4 bytes</text>
      <text x="335" y="22">I[1]</text><text x="335" y="39" font-size="12" opacity=".7">4 bytes</text>
      <text x="465" y="22">Q[1]</text><text x="465" y="39" font-size="12" opacity=".7">4 bytes</text>
      <text x="605" y="22">I[2]</text><text x="605" y="39" font-size="12" opacity=".7">4 bytes</text>
      <text x="735" y="22">Q[2]</text><text x="735" y="39" font-size="12" opacity=".7">4 bytes</text>
      <text x="840" y="30" opacity=".7">...</text>
    </g>
    <path d="M0 58V66H260V58M270 58V66H530V58M540 58V66H800V58" stroke-width="1.5"/>
    <g fill="currentColor" stroke="none" text-anchor="middle" opacity=".8" font-size="13">
      <text x="130" y="84">sample 0 = I[0] + jQ[0]</text>
      <text x="400" y="84">sample 1</text>
      <text x="670" y="84">sample 2</text>
    </g>
  </g>
  <text x="20" y="155" fill="currentColor" stroke="none" font-weight="600">ci16_le</text>
  <text x="20" y="175" fill="currentColor" stroke="none" opacity=".7" font-size="13">interleaved int16: 4 bytes per sample, half the size</text>
  <g transform="translate(20 188)">
    <rect x="0" y="0" width="65" height="46" rx="6" fill="currentColor" fill-opacity=".18"/>
    <rect x="65" y="0" width="65" height="46" rx="6"/>
    <rect x="135" y="0" width="65" height="46" rx="6" fill="currentColor" fill-opacity=".18"/>
    <rect x="200" y="0" width="65" height="46" rx="6"/>
    <rect x="270" y="0" width="65" height="46" rx="6" fill="currentColor" fill-opacity=".18"/>
    <rect x="335" y="0" width="65" height="46" rx="6"/>
    <g fill="currentColor" stroke="none" text-anchor="middle">
      <text x="32" y="22">I[0]</text><text x="32" y="39" font-size="12" opacity=".7">2 B</text>
      <text x="97" y="22">Q[0]</text><text x="97" y="39" font-size="12" opacity=".7">2 B</text>
      <text x="167" y="22">I[1]</text><text x="167" y="39" font-size="12" opacity=".7">2 B</text>
      <text x="232" y="22">Q[1]</text><text x="232" y="39" font-size="12" opacity=".7">2 B</text>
      <text x="302" y="22">I[2]</text><text x="302" y="39" font-size="12" opacity=".7">2 B</text>
      <text x="367" y="22">Q[2]</text><text x="367" y="39" font-size="12" opacity=".7">2 B</text>
      <text x="425" y="30" opacity=".7">...</text>
    </g>
  </g>
</svg>
```

Each number has a data type, which sets its size. Python's default complex type, `complex128`, uses two 64-bit floats and 16 bytes per sample, more precision than an ADC delivers. Most SDRs have 12-bit ADCs, so 16-bit integers hold the samples exactly, at 4 bytes per sample. A recording then occupies four bytes per sample, or four times the sample rate in bytes per second, a rule of thumb the source calls "Sean's 4x rule". NumPy has no complex integer type. `complex64`, two 32-bit floats and 8 bytes per sample, is the usual in-memory type, and integer files are read as real numbers and regrouped.[^pysdr-iq] 
### Storage rate

The data rate of a recording is the bytes per sample times the sample rate, and the size is that rate times the duration. Arithmetic for the recording used here, 480 kS/s, as `complex64`:

- 8 B/sample x 480,000 S/s = 3.84 MB/s.
- 3.84 MB/s x 3,600 s = 13.8 GB per hour. As 16-bit integers (4 B/sample) the figures are 1.92 MB/s and 6.9 GB per hour.

Arithmetic for a wideband capture at 20 MS/s as `complex64`: 8 B x 20,000,000 S/s = 160 MB/s, or 576 GB per hour. Such rates fill a drive of several terabytes within hours, and a recording must also be written as fast as it arrives. Recordings are kept on [computer data storage](https://en.wikipedia.org/wiki/Computer_data_storage) with persistent contents, such as the magnetic hard disk drive shown below, in contrast to the faster, volatile memory used for processing.[^wiki-storage][^wiki-hdd]

```{figure} images/Laptop-hard-drive-exposed.jpg
:alt: A 2.5-inch hard disk drive with its cover removed, showing a silver circular platter, an actuator arm with a read-and-write head, and a black frame with a connector at one corner.
:width: 60%

A hard disk drive with the cover removed. Data is stored magnetically on the rotating platter, which read-and-write heads on an actuator arm access.[^wiki-hdd] Photo by Evan-Amos, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File%3ALaptop-hard-drive-exposed.jpg).
```

A multi-byte number also has a [byte order](https://en.wikipedia.org/wiki/Endianness). In a little-endian system the least significant byte is stored first, and in a big-endian system the most significant byte is.[^wiki-endian] SigMF encodes both choices in the data type name: `cf32_le` is complex, 32-bit floating point, little-endian, and `ri16_le` would be real, signed 16-bit, little-endian. The letters give the size of each component, not of the pair, unlike NumPy's naming.[^sigmf-spec]

## Reading and writing with NumPy

`ndarray.tofile` writes an array's bytes, and `numpy.fromfile` reads them back. The array must be `complex64` first, because a default `complex128` array writes twice the bytes. The cell below uses `tobytes` and `frombuffer`, which perform the same conversions in memory, on the recording's samples. It also writes the 16-bit form, scaled so that the largest magnitude is 32,767, and reads it back.

```{code-cell} ipython3
raw = (
    iq.tobytes()
)  # what tofile() would write: I0, Q0, I1, Q1, ... as little-endian float32
print(
    f"{len(raw):,} bytes = {iq.size:,} samples x 8; first 8 bytes {raw[:8].hex(' ')}"
)

# Read back: tell NumPy the format. Bytes carry no information about it.
as_c64 = np.frombuffer(raw, dtype=np.complex64)
print("complex64 matches:", np.array_equal(as_c64, iq))

# The wrong dtype is not an error. NumPy's default, float64, reads pairs of samples as one number.
wrong = np.frombuffer(raw, dtype=np.float64)
print(f"as float64: {wrong.size:,} numbers, first {wrong[0]:.3g} (garbage)")

# 16-bit integers, interleaved I, Q: scale to the integer range, write, and read as real numbers.
peak = np.abs(iq.view(np.float32)).max()
ints = np.round(iq.view(np.float32) / peak * 32767).astype(
    "<i2"
)  # "<i2" is little-endian int16
raw16 = ints.tobytes()
flat = np.frombuffer(raw16, dtype="<i2").astype(np.float32) / 32767 * peak
restored = flat[0::2] + 1j * flat[1::2]  # regroup I, Q into complex numbers
print(
    f"int16 file: {len(raw16):,} bytes, largest error {np.abs(restored - iq).max():.1e}"
)
```

The default of `fromfile` is `float64`, and no error results from a wrong choice: the bytes are reinterpreted, the array has the wrong length and the values are meaningless.[^numpy-fromfile] The NumPy documentation states that a file from `tofile` carries no byte order or data type, and is not portable.[^numpy-fromfile] Files from MATLAB `fwrite` are read the same way. A 16-bit file read as `int16` is cut into even and odd elements, `x[0::2] + 1j * x[1::2]`, and a `float32` file is read directly as `complex64`.[^pysdr-iq]

### Saturation

A converter has a fixed range. Many SDRs deliver floats between -1.0 and +1.0, and others deliver 16-bit integers from -32,768 to +32,767. A signal stronger than the range, or a gain set too high, is clipped to the limit. Clipping makes the waveform flat-topped and adds frequency components that are not in the signal.[^pysdr-iq] A reader of a recording therefore needs the format's full-scale value, to detect clipping and to scale integers to floats.

```{code-cell} ipython3
fs = 1e6
n = np.arange(8192)
tone = 1.5 * np.exp(
    2j * np.pi * 50e3 * n / fs
)  # amplitude 1.5 exceeds a full scale of 1.0
clipped = np.clip(tone.real, -1, 1) + 1j * np.clip(
    tone.imag, -1, 1
)  # each of I and Q saturates


def spectrum_db(x):
    power = np.abs(np.fft.fftshift(np.fft.fft(x * np.hanning(x.size)))) ** 2
    return 10 * np.log10(power / power.max() + 1e-12)


freq = np.fft.fftshift(np.fft.fftfreq(n.size, 1 / fs)) / 1e3  # kHz
fig = make_subplots(
    rows=1, cols=2, subplot_titles=("I component over time", "Spectrum")
)
fig.add_scatter(x=n[:100] / fs * 1e6, y=tone.real[:100], name="Ideal", row=1, col=1)
fig.add_scatter(
    x=n[:100] / fs * 1e6, y=clipped.real[:100], name="Clipped", row=1, col=1
)
fig.add_scatter(
    x=freq, y=spectrum_db(tone), name="Ideal", showlegend=False, row=1, col=2
)
fig.add_scatter(
    x=freq, y=spectrum_db(clipped), name="Clipped", showlegend=False, row=1, col=2
)
fig.update_xaxes(title_text="Time (µs)", row=1, col=1)
fig.update_xaxes(title_text="Frequency (kHz)", row=1, col=2)
fig.update_yaxes(title_text="Amplitude", row=1, col=1)
fig.update_yaxes(title_text="Power (dB)", range=[-100, 5], row=1, col=2)
fig.update_layout(height=320)
fig
```

The ideal tone has one spectral line at 50 kHz. The clipped tone has the same line, plus a series of spurs at other frequencies that are artifacts of the truncation, which an analyst can mistake for real signals.

## Metadata

A recording without context is hard to use. The sample rate sets the time between samples and the span of the spectrum, the center frequency (the radio's tuned frequency) turns baseband frequencies into radio frequencies, and the data type sets how to read the bytes. A text file beside the data, with the same base name, is the common remedy. It needs at least the sample rate and center frequency, and may later list the sample ranges of interesting events, such as bursts. A sample index is an integer from 0, so events at samples 492,342 to 528,492 are the slice `samples[492342:528493]`.[^pysdr-iq]

Ad hoc files have a cost: each lab invents its own format, and the details of a capture are lost when the data is separated from its description. SigMF, the Signal Metadata Format, is an open standard for this description. Its aim is that different parties exchange recordings and use different tools on the same files, and its authors list the loss of capture details over time among the problems it addresses.[^pysdr-iq] The specification covers the metadata for any stream of digital samples, though RF recordings are the main use.[^sigmf-spec]

A SigMF recording is two files with the same base name, shown in the diagram in the Overview. The `.sigmf-data` file is the samples, in the layout above. The `.sigmf-meta` file is JSON in three parts: a `global` object with the data type, sample rate and general information, a `captures` array that describes segments of the samples, and an `annotations` array for labeled sample ranges.[^sigmf-spec]

Required and common fields are few. `core:datatype` is the only required one in `global`. Others include `core:sample_rate`, `core:version` (the specification version), `core:hw` for the hardware and antenna, `core:author`, `core:description` and `core:recorder`. Each capture segment requires `core:sample_start` and usually gives `core:frequency`, the center frequency, and `core:datetime`, the time of that sample in UTC.[^sigmf-schema] A reader that has the metadata reads the recording with no further input. The cell prints the metadata of the example recording, and `read_samples` applies its data type.

```{code-cell} ipython3
print(json.dumps(recording.global_info | {"core:sha512": "..."}, indent=2))
print("captures:", json.dumps(recording.captures[:2]))
print(f"center frequency {recording.captures[0]['core:frequency'] / 1e9:.4f} GHz")
```

The example's three capture segments start at samples 0, 100,000 and 200,000 and repeat the same frequency. A new segment is how a recorder notes a change of center frequency or a gap in the data.[^sigmf-spec]

### Related formats

SigMF defines two more containers. A **Collection**, a `.sigmf-collection` JSON file, groups recordings that belong together, such as the synchronized channels of a phased array. An **Archive**, a tar file with the extension `.sigmf`, bundles the files of one or more recordings into a single uncompressed file, which readers can open without extracting.[^sigmf-spec][^pysdr-iq] A **Non-Conforming Dataset** points the metadata at an existing file in another format, with `core:dataset` for its name and `core:header_bytes` and `core:trailing_bytes` for the bytes at its ends to skip.[^sigmf-schema] Formats with a header, such as the Midas Blue file, which has a 512-byte header, the samples, and an optional footer, are read this way, and the source describes the fields of its header.[^pysdr-iq]

## Viewing a recording

A recording is checked visually before analysis, with a {gloss}`spectrogram`, a [visual representation of the spectrum](https://en.wikipedia.org/wiki/Spectrogram) of a signal as it varies with time:[^wiki-spectrogram] spectra of short consecutive segments, stacked in time. [Frequency domain](../../frequency-domain.md) covers how the transform is computed and the trade-off between time and frequency resolution. The plot uses the recording's sample rate and center frequency from the metadata, so its axes are in seconds and in radio frequency.

```{code-cell} ipython3
center = recording.captures[0]["core:frequency"]
f, t, power = signal.spectrogram(
    iq, fs=rate, nperseg=1024, noverlap=512, return_onesided=False, mode="psd"
)
f = np.fft.fftshift(f)  # negative frequencies first
power_db = 10 * np.log10(np.fft.fftshift(power, axes=0) + 1e-20)

fig = go.Figure(
    go.Heatmap(
        x=t,
        y=(center + f) / 1e6,
        z=power_db,
        zmin=np.percentile(power_db, 5),
        zmax=np.percentile(power_db, 99.9),
        colorbar=dict(title="dB"),
    )
)
fig.update_xaxes(title_text="Time (s)")
fig.update_yaxes(title_text="Frequency (MHz)")
fig.update_layout(height=420)
fig
```

The vertical axis spans the sample rate, 480 kHz centered on 8,486.285 MHz. A signal that persists appears as a horizontal line, as at about 144 kHz above the center in this recording, and a burst appears as a short bright patch. Graphical tools such as [IQEngine](https://iqengine.org), a web toolkit for analyzing, processing and sharing recordings that reads SigMF, and inspectrum, a desktop application, add scrolling, zoom, cursors to measure the time between bursts and export of a slice into a new file.[^pysdr-iq][^inspectrum]

## IQ files in Nominal

A recording needs the sample rate from its metadata to be placed on a time axis in Nominal, which is why SigMF is the entry point. [SigMF stream](../sigmf-stream.md) loads this recording, reads its sample rate and replays it to a Nominal dataset at that rate. [Plane with an SDR](../flight-sdr.md) places the IQ samples of a radio on the same asset as flight telemetry. Other file formats for test data are in [Test data file formats](../../test-data-file-formats.md).

The next page, [Filtering and decimation](filtering-and-decimation.md), processes recorded samples to isolate a signal and reduce their rate.

A live capture is the other source of recordings. In [instro](https://instro.nominal.io)'s [SDR interface](https://instro.nominal.io/sdr/), `measure_iq` returns one block as paired `.i` and `.q` channels that share a timestamp vector, spaced by the sample rate the device reports. The radio is idle between calls, so the samples between two blocks are lost and appear as a gap in the timestamps.[^instro-sdr]

## Further reading

- [IQ Files and SigMF](https://pysdr.org/content/iq_files.html), the PySDR chapter this page condenses, which also has the Midas Blue file reader and array-recording examples.
- [SigMF](https://sigmf.org), the specification, and the [SigMF repository](https://github.com/sigmf/SigMF) with its JSON schemas and the SigMF logo, itself a recording.
- [IQEngine](https://iqengine.org), for viewing and sharing recordings, and [inspectrum](https://github.com/miek/inspectrum), for desktop analysis.
- Wikipedia: [In-phase and quadrature components](https://en.wikipedia.org/wiki/In-phase_and_quadrature_components), [Software-defined radio](https://en.wikipedia.org/wiki/Software-defined_radio), [Endianness](https://en.wikipedia.org/wiki/Endianness), [Spectrogram](https://en.wikipedia.org/wiki/Spectrogram), [Computer data storage](https://en.wikipedia.org/wiki/Computer_data_storage) and [Hard disk drive](https://en.wikipedia.org/wiki/Hard_disk_drive).
- Microwaves101: [I-Q mixers](https://www.microwaves101.com/encyclopedias/i-q-mixers) and [Vector modulator](https://www.microwaves101.com/encyclopedias/vector-modulator), on the RF hardware that produces I and Q.
- [Time series data](../../time-series-data.md) and [Test data file formats](../../test-data-file-formats.md), on the structure of recorded data in general.
- [instro SDR interface](https://instro.nominal.io/sdr/), for capturing IQ blocks from a radio into Nominal.

## References

[^pysdr-iq]: Marc Lichtman, "IQ Files and SigMF," in [PySDR: A Guide to SDR and DSP using Python](https://pysdr.org/content/iq_files.html), covering binary files, data types and the 4x rule, `fromfile` and the int16 trick, saturation, the role of metadata, IQEngine and inspectrum, Collections, Archives and Blue files. Licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Accessed 2026-12-07.

[^sigmf-spec]: [SigMF Specification](https://sigmf.org), SigMF project: datatype names and endianness suffixes, interleaved I-then-Q order, no extra characters in the dataset file, the `.sigmf-meta` and `.sigmf-data` pair, Collections and Archives (tar files with the `.sigmf` extension). Source on [GitHub](https://github.com/sigmf/SigMF). Accessed 2026-12-07.

[^sigmf-schema]: [sigmf-schema.json](https://github.com/sigmf/SigMF/blob/main/sigmf-schema.json), SigMF repository: the definitions of `core:datatype`, `core:sample_rate`, `core:version`, `core:hw`, `core:sample_start`, `core:frequency`, `core:datetime`, `core:dataset`, `core:header_bytes` and `core:trailing_bytes`. Accessed 2026-12-07.

[^numpy-fromfile]: [numpy.fromfile](https://numpy.org/doc/stable/reference/generated/numpy.fromfile.html), NumPy documentation: `float64` is the default `dtype`, and files written with `tofile` store no byte order or data type, so are not platform independent. Accessed 2026-12-07.

[^wiki-endian]: [Endianness](https://en.wikipedia.org/wiki/Endianness), Wikipedia: big-endian systems store the most significant byte at the smallest address, little-endian systems the least significant. Accessed 2026-12-07.

[^inspectrum]: [inspectrum](https://github.com/miek/inspectrum), GitHub: a tool for analyzing captured signals, with a spectrogram with zoom and pan, cursors for measuring the period and export of a selected time period. Accessed 2026-12-07.

[^wiki-iq]: [In-phase and quadrature components](https://en.wikipedia.org/wiki/In-phase_and_quadrature_components), Wikipedia: a modulated sinusoid can be decomposed into two amplitude-modulated sinusoids a quarter cycle apart, the in-phase (I) and quadrature (Q) components. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^mw101-iq]: [I-Q Mixers](https://www.microwaves101.com/encyclopedias/i-q-mixers), Microwaves101: I-Q (in-phase and quadrature) mixers are four-port devices formed from two identical mixers, with two IF ports. See also [Vector modulator](https://www.microwaves101.com/encyclopedias/vector-modulator), which sets the magnitude of the I and Q vectors to give any amplitude and phase. Accessed 2026-12-07. Site terms apply; no open license stated.

[^wiki-sdr]: [Software-defined radio](https://en.wikipedia.org/wiki/Software-defined_radio), Wikipedia: a radio system whose components traditionally in analog hardware are implemented in software; a basic system is a computer with an analog-to-digital converter preceded by an RF front end. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-storage]: [Computer data storage](https://en.wikipedia.org/wiki/Computer_data_storage), Wikipedia: faster, volatile components are called memory, and slower persistent components storage. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-hdd]: [Hard disk drive](https://en.wikipedia.org/wiki/Hard_disk_drive), Wikipedia: a hard disk drive stores data magnetically on rapidly rotating platters, accessed by read-and-write heads on a moving actuator arm, and retains data when powered off. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-spectrogram]: [Spectrogram](https://en.wikipedia.org/wiki/Spectrogram), Wikipedia: a visual representation of the spectrum of frequencies of a signal as it varies with time. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^instro-sdr]: [Software Defined Radio (SDR)](https://instro.nominal.io/sdr/), instro documentation: `InstroSDR` provides a vendor-agnostic interface (`set_center_freq`, `set_sample_rate`, `set_gain`, `measure_iq`, `measure_spectrum`); `measure_iq` returns one block on paired `.i` and `.q` channels that share a timestamp vector, spaced by the sample rate the device reports, with samples between calls lost as a gap; tuners quantize frequency and sample rate, so the setting is read back; the category is new, in the unstable package, and no vendor drivers ship yet. Accessed 2026-12-07.
