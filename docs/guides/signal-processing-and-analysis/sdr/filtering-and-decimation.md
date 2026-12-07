---
icon: filter
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 3. Filtering and decimation
{.lead}
A filter passes some frequencies of a signal and blocks others. In a software-defined radio (SDR), a low-pass filter isolates one signal in the captured band, and decimation then lowers the sample rate to match the narrower band.

{download}`This page as a notebook <filtering-and-decimation.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses simulated signals and requires no radio.

## What a filter does

A {gloss}`filter` has one input signal and one output signal. It keeps the part of the input in a range of frequencies, the passband, and attenuates the part in another range, the stopband. Four types are named by the shape of the passband: low-pass, high-pass, [band-pass](https://en.wikipedia.org/wiki/Band-pass_filter) and band-stop.[^pysdr-filters] A low-pass filter passes frequencies from 0 Hz up to a cutoff, and a high-pass filter passes those above a cutoff.[^mw101-filters] [Filter response types](https://www.microwaves101.com/encyclopedias/filter-response-types) such as Butterworth and Chebyshev apply to all three of low-pass, band-pass and high-pass.[^mw101-response]

::::{grid} 1 1 3 3
:gutter: 3

:::{grid-item}
```{figure} images/K-L-Microwave-Incorporated.jpg
:alt: A black metal enclosure with a coaxial connector on one side, a tuning knob over a printed dial marked 900 and 1000, and the label TUNABLE BANDPASS FILTER

A tunable band-pass filter in a metal housing, with a dial and knob for setting the center of the passband, for use ahead of a receiver. Photo by Arphotog, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:K_%26_L_Microwave_Incorporated.jpg).
```
:::

:::{grid-item}
```{figure} images/Microstrip-Hairpin-Filter-And-Low-Pass-Stub-Filter.jpg
:alt: A section of printed circuit board with a row of U-shaped copper traces beside a second pattern of a line with short side stubs

A microstrip hairpin band-pass filter, left, followed by a low-pass stub filter, right, etched on a circuit board in a spectrum analyzer. Photo by Binarysequence, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Microstrip_Hairpin_Filter_And_Low_Pass_Stub_Filter.jpg).
```
:::

:::{grid-item}
```{figure} images/Siemens-OFW-G3201.jpg
:alt: Two brown rectangular plastic packages with metal pins, one seen from below with its pins and base visible and one upright with the printed label SIEMENS OFW G 3201

A surface acoustic wave (SAW) filter package, shown from below and from the front. Photo by Mister rf, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Siemens_OFW_G3201.jpg).
```
:::
::::

```{raw} html
<svg viewBox="0 0 880 200" role="img" aria-label="Four sketches of frequency response: low-pass, high-pass, band-pass and band-stop" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2.5">
  <g transform="translate(10 20)">
    <path d="M0 130H190M0 0V130" stroke-width="1.5" opacity=".6"/>
    <path d="M0 20H100Q125 20 135 110H190" stroke-width="3"/>
    <text x="95" y="160" text-anchor="middle" fill="currentColor" stroke="none">Low-pass</text>
  </g>
  <g transform="translate(240 20)">
    <path d="M0 130H190M0 0V130" stroke-width="1.5" opacity=".6"/>
    <path d="M0 110H60Q70 20 95 20H190" stroke-width="3"/>
    <text x="95" y="160" text-anchor="middle" fill="currentColor" stroke="none">High-pass</text>
  </g>
  <g transform="translate(450 20)">
    <path d="M0 130H190M0 0V130" stroke-width="1.5" opacity=".6"/>
    <path d="M0 110H40Q50 20 75 20H115Q140 20 150 110H190" stroke-width="3"/>
    <text x="95" y="160" text-anchor="middle" fill="currentColor" stroke="none">Band-pass</text>
  </g>
  <g transform="translate(680 20)">
    <path d="M0 130H190M0 0V130" stroke-width="1.5" opacity=".6"/>
    <path d="M0 20H50Q60 110 80 110H110Q130 110 140 20H190" stroke-width="3"/>
    <text x="95" y="160" text-anchor="middle" fill="currentColor" stroke="none">Band-stop</text>
  </g>
  <text x="10" y="196" fill="currentColor" stroke="none" opacity=".7" font-size="13">Each axis is gain against frequency, from 0 Hz at left.</text>
</svg>
```

Filters serve three purposes: separating signals that were combined, removing noise outside the band of interest, and restoring a signal that a channel distorted, as an audio equalizer does.[^pysdr-filters] Radio receivers use analog filters, such as the low-pass filter ahead of the analog-to-digital converter, and digital filters, which operate on samples.[^pysdr-filters] The next section shows analog filters, and the rest of the page covers digital filters.

Samples at baseband are centered on the tuned frequency, as described in [Baseband and complex samples](sdr-overview.md#baseband-and-complex-samples), so the wanted signal sits near 0 Hz. A low-pass filter then removes noise and other signals around it, which makes low-pass the most common type in an SDR.[^pysdr-filters]

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import signal

from learning.style import set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes
```

## Analog filters ahead of the converter

An analog filter acts on the continuous signal before the analog-to-digital converter (ADC), so it limits what the converter sees. At microwave frequencies, a circuit's physical length becomes a significant fraction of the wavelength, and filters are built from distributed elements such as transmission-line sections instead of discrete inductors and capacitors.[^wiki-distributed] Three constructions appear in the photographs in the first section.

The first is a band-pass filter in a housing. A band-pass filter passes a band and attenuates frequencies outside it.[^wiki-bpf] Cavity and waveguide band-pass filters are built from resonant cavities and almost always require mechanical tuning, which makes them expensive.[^mw101-cavity] The second is a planar filter: a microstrip hairpin filter is a band-pass design made of folded, coupled lines, and the stub filter that follows removes the spurious passbands that repeat at harmonics of the design frequency, as in any distributed-element filter.[^wiki-distributed][^mw101-filters] The third is a surface acoustic wave (SAW) filter, in which interdigital transducers on a piezoelectric substrate convert the signal to an acoustic wave and back, and which is used in mobile telephones at frequencies below roughly 1.5 to 2.5 GHz.[^wiki-saw] An analog filter is specified by its insertion loss in the passband, the power lost by placing the filter in the signal path, as well as by its stopband rejection.[^mw101-insertion]

## Filter taps and convolution

A finite impulse response (FIR) filter is defined by a list of numbers, the taps, usually written $h$. Each output sample is a weighted sum of the latest input samples, with the taps as weights:

$$y[n] = \sum_{k=0}^{N-1} h[k]\, x[n-k]$$

In the diagram, a chain of delay elements, labeled $z^{-1}$, holds the last $N$ input samples. Each is multiplied by a tap, and the products are added. The taps are connections along the delay line.[^pysdr-filters]

```{raw} html
<svg viewBox="0 0 880 240" role="img" aria-label="An FIR filter: the input passes through a chain of one-sample delays, each stage is multiplied by a tap, and the products are summed to form the output" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="fd-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <text x="12" y="86" fill="currentColor" stroke="none">x[n]</text>
  <path d="M60 80H180M240 80H360M420 80H540M600 80H660"/>
  <rect x="180" y="58" width="60" height="44" rx="6"/><text x="210" y="86" text-anchor="middle" fill="currentColor" stroke="none">z⁻¹</text>
  <rect x="360" y="58" width="60" height="44" rx="6"/><text x="390" y="86" text-anchor="middle" fill="currentColor" stroke="none">z⁻¹</text>
  <rect x="540" y="58" width="60" height="44" rx="6"/><text x="570" y="86" text-anchor="middle" fill="currentColor" stroke="none">z⁻¹</text>
  <circle cx="120" cy="80" r="4" fill="currentColor" stroke="none"/><path d="M120 80V110"/><path d="M100 110H140L120 152z"/><text x="148" y="136" fill="currentColor" stroke="none">h[0]</text><path d="M120 152V200"/>
  <circle cx="300" cy="80" r="4" fill="currentColor" stroke="none"/><path d="M300 80V110"/><path d="M280 110H320L300 152z"/><text x="328" y="136" fill="currentColor" stroke="none">h[1]</text><path d="M300 152V200"/>
  <circle cx="480" cy="80" r="4" fill="currentColor" stroke="none"/><path d="M480 80V110"/><path d="M460 110H500L480 152z"/><text x="508" y="136" fill="currentColor" stroke="none">h[2]</text><path d="M480 152V200"/>
  <circle cx="660" cy="80" r="4" fill="currentColor" stroke="none"/><path d="M660 80V110"/><path d="M640 110H680L660 152z"/><text x="688" y="136" fill="currentColor" stroke="none">h[3]</text><path d="M660 152V200"/>
  <path d="M120 200H766"/><circle cx="790" cy="200" r="24"/><path d="M790 188V212M778 200H802"/>
  <path d="M814 200H850" marker-end="url(#fd-arrow)"/><text x="826" y="188" fill="currentColor" stroke="none">y[n]</text>
  <text x="300" y="232" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">taps multiply the stored samples; the sum is the output</text>
</svg>
```

This sum is a discrete convolution of the input with the taps, written $y = h * x$. Convolution slides one sequence across the other, multiplying and adding at each position, and it equals a cross-correlation when one sequence is symmetric. The output of a convolution of lengths $M$ and $N$ has $M + N - 1$ samples, so the first and last $N - 1$ outputs are transients, in which the delay line is only partly filled.[^pysdr-filters] Filtering is therefore a convolution of the signal with the filter's impulse response, and for an FIR filter the impulse response is the list of taps.[^wiki-fir]

The two views of a filter are the impulse response, in time, and the frequency response, in frequency. The frequency response is the Fourier transform of the impulse response. It is not a signal: it gives the gain the filter applies at each frequency. Taps that are symmetric about the middle, as in the designs below, give a linear phase response,[^scipy-firwin] so the filter delays all frequencies by the same amount, $(N-1)/2$ samples for $N$ taps.[^wiki-fir] Real taps give a frequency response symmetric about 0 Hz, and complex taps allow an asymmetric one.[^pysdr-filters]

An infinite impulse response (IIR) filter feeds its own past outputs back into the sum, so its impulse response never fully ends. Such a filter needs fewer operations than an FIR filter of similar sharpness, and it can be unstable.[^wiki-iir] The update `x = 0.99 * x + 0.01 * new` is an IIR low-pass filter, and a moving average is an FIR low-pass filter with equal taps.[^pysdr-filters] A bare list of taps is assumed to be FIR, and the rest of this page uses FIR filters.

## Designing a low-pass FIR filter

A low-pass design has two parameters: the cutoff frequency, and the transition width, the span between passband and stopband. An ideal low-pass filter, with zero transition width, has an impulse response that is a sinc function extending forever. The windowed-sinc method truncates the sinc to a finite number of taps and multiplies it by a window, which tapers the ends to zero and reduces the ripple that truncation causes. The windows are those of [Frequency domain](../../frequency-domain.md#leakage-and-windows).[^dspguide-windowed-sinc]

A narrower transition needs more taps, and more taps mean more multiplications per output sample. SciPy's `signal.kaiserord` estimates the taps required for a given stopband attenuation and transition width, and `signal.firwin` then returns the taps for that length, cutoff and Kaiser window.[^scipy-firwin] The code designs two 3 kHz low-pass filters for a 32 kHz sample rate, differing in transition width.

```{code-cell} ipython3
fs = 32_000  # sample rate, in samples per second
cutoff = 3_000  # Hz, the middle of the transition band


def design_lowpass(cutoff, width, atten_db=60):
    """Return taps for a Kaiser-window low-pass with a transition `width` wide, in Hz."""
    numtaps, beta = signal.kaiserord(atten_db, width / (fs / 2))
    numtaps |= 1  # an odd count gives a whole-sample delay
    return signal.firwin(numtaps, cutoff, window=("kaiser", beta), fs=fs)


fig = make_subplots(
    rows=1, cols=2, subplot_titles=("Taps (impulse response)", "Frequency response")
)
for width in (2000, 500):
    h = design_lowpass(cutoff, width)
    label = f"{width} Hz wide, {h.size} taps"
    fig.add_scatter(
        x=np.arange(h.size) - h.size // 2,
        y=h,
        name=label,
        legendgroup=label,
        row=1,
        col=1,
    )
    f, H = signal.freqz(h, worN=4096, fs=fs)
    fig.add_scatter(
        x=f / 1e3,
        y=20 * np.log10(np.abs(H) + 1e-9),
        name=label,
        legendgroup=label,
        showlegend=False,
        row=1,
        col=2,
    )
fig.update_xaxes(title_text="Tap, from the center", row=1, col=1)
fig.update_xaxes(title_text="Frequency (kHz)", row=1, col=2)
fig.update_yaxes(title_text="Gain", row=1, col=1)
fig.update_yaxes(title_text="Gain (dB)", range=[-90, 5], row=1, col=2)
fig.update_layout(height=340)
fig
```

The filter with the narrower transition has about four times as many taps, and so four times the multiplications per sample. A designer picks the widest transition the application tolerates, which keeps the tap count low.[^pysdr-filters] Band-pass and high-pass filters come from the same function, by giving `firwin` two cutoffs or setting `pass_zero=False`. For an arbitrary shape, `signal.firwin2` takes a list of frequencies and gains.[^scipy-firwin]

## Applying a filter to IQ samples

Complex samples are filtered with the same taps. Real taps act on the real and imaginary parts separately, so one convolution filters an IQ signal.[^pysdr-filters] The code simulates the use case below: a wanted signal, a band of noise 2 kHz wide, at the tuned frequency of 0 Hz, an interferer of the same shape at 10 kHz, and a noise floor. The filter has a 3 kHz cutoff and a 1 kHz transition. `fftconvolve` computes the convolution through the FFT, and `mode="same"` returns an output as long as the input.[^scipy-fftconvolve]

```{code-cell} ipython3
rng = np.random.default_rng(1)
count = 2**17
t = np.arange(count) / fs


def noise(count):
    return (rng.normal(size=count) + 1j * rng.normal(size=count)) / np.sqrt(2)


narrow = signal.firwin(401, 1_000, fs=fs)  # shapes a band of noise, 2 kHz wide
wanted = signal.fftconvolve(noise(count), narrow, mode="same") * 6
interferer = (
    signal.fftconvolve(noise(count), narrow, mode="same")
    * 6
    * np.exp(2j * np.pi * 10e3 * t)
)  # the same band, moved to 10 kHz
received = wanted + interferer + 0.1 * noise(count)


def psd_db(x, rate):
    """Return the frequency axis in kHz and the spectral density in dB, 0 Hz at the center."""
    f, p = signal.welch(x, fs=rate, nperseg=2048, return_onesided=False)
    return np.fft.fftshift(f) / 1e3, 10 * np.log10(np.fft.fftshift(p))


h = design_lowpass(cutoff, 1_000)
filtered = signal.fftconvolve(received, h, mode="same")

fig = go.Figure()
for name, x in (("Received", received), ("After the low-pass filter", filtered)):
    f, p = psd_db(x, fs)
    fig.add_scatter(x=f, y=p, name=name)
fig.update_xaxes(title_text="Frequency from the tuned frequency (kHz)")
fig.update_yaxes(title_text="Power spectral density (dB)")
fig.update_layout(height=320)
fig
```

The interferer at 10 kHz drops to the level of the filter's stopband, and the noise outside the passband disappears with it. The band at 0 Hz keeps its shape.

## Shifting a signal to baseband before filtering

To receive the interferer instead, without retuning the radio, either the filter or the signal moves. Multiplying a signal by $e^{-j2\pi f_0 t}$ shifts its spectrum down by $f_0$.[^pysdr-filters] Shifting by 10 kHz puts the interferer at 0 Hz, where the same low-pass filter isolates it.

```{code-cell} ipython3
shifted = received * np.exp(-2j * np.pi * 10e3 * t)  # the 10 kHz band is now at 0 Hz
isolated = signal.fftconvolve(shifted, h, mode="same")

fig = go.Figure()
for name, x in (
    ("Received", received),
    ("Shifted down 10 kHz, then filtered", isolated),
):
    f, p = psd_db(x, fs)
    fig.add_scatter(x=f, y=p, name=name)
fig.update_xaxes(title_text="Frequency from the tuned frequency (kHz)")
fig.update_yaxes(title_text="Power spectral density (dB)")
fig.update_layout(height=320)
fig
```

Multiplying the taps by the same complex exponential instead shifts the filter up by $f_0$, which gives a band-pass filter with complex taps and a response only at positive frequencies. Shifting the signal keeps the filter real, and it is the approach this page takes.[^pysdr-filters]

## Decimation

Once a signal is filtered to 3 kHz, a 32 kHz sample rate is more than the signal requires. Decimation by a factor $M$ keeps every $M$th sample and discards the rest, which divides the sample rate by $M$. A signal band-limited to below half the new rate loses no information, by the Nyquist criterion in [Sample rate and bandwidth](sdr-overview.md#sample-rate-and-bandwidth).[^pysdr-rds]

The discarded samples are the reason a filter must come first. Keeping every $M$th sample is sampling at the lower rate, so any energy outside the new span folds into it as {gloss}`aliasing`. The low-pass filter before the downsampler plays the role of the anti-aliasing filter ahead of an ADC.[^wiki-downsampling]

```{raw} html
<svg viewBox="0 0 880 170" role="img" aria-label="Decimation by M: the input at sample rate fs passes through a low-pass filter, then a downsampler that keeps every Mth sample, giving the output at fs over M" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="dec-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <text x="20" y="70" fill="currentColor" stroke="none">x[n]</text>
  <text x="20" y="92" fill="currentColor" stroke="none" opacity=".7" font-size="13">rate fs</text>
  <path d="M75 80H200" marker-end="url(#dec-arrow)"/>
  <rect x="205" y="45" width="190" height="70" rx="8"/>
  <text x="300" y="75" text-anchor="middle" fill="currentColor" stroke="none">Low-pass filter</text>
  <text x="300" y="97" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">cutoff below fs / 2M</text>
  <path d="M395 80H500" marker-end="url(#dec-arrow)"/>
  <rect x="505" y="45" width="150" height="70" rx="8"/>
  <text x="580" y="75" text-anchor="middle" fill="currentColor" stroke="none">Keep every Mth</text>
  <text x="580" y="97" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">↓M</text>
  <path d="M655 80H760" marker-end="url(#dec-arrow)"/>
  <text x="770" y="70" fill="currentColor" stroke="none">y[m]</text>
  <text x="770" y="92" fill="currentColor" stroke="none" opacity=".7" font-size="13">rate fs / M</text>
  <path d="M205 140H655" stroke-dasharray="6 6" opacity=".6"/>
  <text x="430" y="162" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">the order cannot be reversed</text>
</svg>
```

The simulation decimates the received signal by 4, from 32 kHz to 8 kHz, so the span is -4 to +4 kHz. The interferer at 10 kHz lies outside it, and 10 kHz minus 8 kHz places it at 2 kHz after folding. Without the filter it lands in the span; with the filter it is already gone.

```{code-cell} ipython3
factor = 4
rate = fs / factor  # 8 kHz, so the span is -4 to +4 kHz

naive = received[::factor]  # keep every 4th sample, with no filter first
proper = signal.fftconvolve(received, h, mode="same")[::factor]  # filter, then keep

fig = go.Figure()
for name, x in (
    ("Every 4th sample, no filter", naive),
    ("Filtered, then every 4th sample", proper),
):
    f, p = psd_db(x, rate)
    fig.add_scatter(x=f, y=p, name=name)
fig.update_xaxes(title_text="Frequency from the tuned frequency (kHz)")
fig.update_yaxes(title_text="Power spectral density (dB)")
fig.update_layout(height=320)
fig
```

Without the filter, a copy of the interferer appears at 2 kHz, on top of the empty part of the span, and the noise from the whole 32 kHz band folds into 8 kHz, which raises the noise floor. With the filter first, the span holds the wanted signal and low noise. The filter's stopband must begin before the first frequency that folds onto the wanted signal. With the cutoff and transition above, the stopband begins at 3.5 kHz, inside the 4 kHz edge of the new span.

Filtering and decimating can be combined, because the filter's output samples that are discarded need not be computed. The `signal.decimate` function applies an anti-aliasing filter and downsamples in one call.[^scipy-decimate] GNU Radio's decimating FIR filter block computes only every $M$th output, which saves a factor of $M$ in multiplications over filtering all samples and discarding most.[^pysdr-frameworks] A radio receiving a signal of a few kilohertz out of a multi-megahertz capture applies this many times, tuning, filtering and decimating, as the RDS decoder in PySDR does: it shifts the subcarrier to 0 Hz, applies a 7.5 kHz low-pass filter and decimates 250 kHz to 25 kHz.[^pysdr-rds]

A stream processed in blocks must carry the filter's delay line from one block to the next, or each block starts with a transient. `signal.lfilter` returns its final state `zi`, which is passed to the next call.[^pysdr-filters]

## Filtering a recorded channel in Nominal

A recording of IQ samples is high-rate data, and a decimated copy of the band of interest is often the one that is analyzed or stored beside slower telemetry. A filter defined for a stored channel needs its type, order, cutoff and direction written down, and its cutoff reads each run's sample rate, as covered in [Derived channels](../../derived-channels.md#filters). The same applies to an FIR filter on an IQ channel: the taps, the cutoff and the decimation factor belong in the definition. [Plane with an SDR](../flight-sdr.md) and [SigMF stream](../sigmf-stream.md) place IQ samples next to other channels in Nominal.

## Further reading

- [Filters](https://pysdr.org/content/filters.html) and the [RDS chapter](https://pysdr.org/content/rds.html) of PySDR, the source of this page.
- [Windowed-sinc filters](https://www.dspguide.com/ch16.htm), chapter 16 of Steven W. Smith's *The Scientist and Engineer's Guide to Digital Signal Processing*.
- [Finite impulse response](https://en.wikipedia.org/wiki/Finite_impulse_response), [Infinite impulse response](https://en.wikipedia.org/wiki/Infinite_impulse_response) and [Downsampling (signal processing)](https://en.wikipedia.org/wiki/Decimation_(signal_processing)) on Wikipedia.
- On Microwaves101: [Filters](https://www.microwaves101.com/encyclopedias/filters), [Filter response types](https://www.microwaves101.com/encyclopedias/filter-response-types), [Waveguide cavity filters](https://www.microwaves101.com/encyclopedias/waveguide-cavity-filters) and [Insertion loss](https://www.microwaves101.com/encyclopedias/insertion-loss).
- [Distributed-element filter](https://en.wikipedia.org/wiki/Distributed-element_filter), [Band-pass filter](https://en.wikipedia.org/wiki/Band-pass_filter) and [Surface acoustic wave](https://en.wikipedia.org/wiki/Surface_acoustic_wave) on Wikipedia, on the analog filters pictured above.
- [`scipy.signal.firwin`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.firwin.html) and [`scipy.signal.decimate`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.decimate.html).
- [Frequency domain](../../frequency-domain.md), on spectra and windows, and [Noise, SNR and link budgets](noise-snr-and-link-budgets.md) in this series, on what the filter's bandwidth does to noise power.

## References

[^pysdr-filters]: Marc Lichtman, "Filters," in [PySDR: A Guide to SDR and DSP using Python](https://pysdr.org/content/filters.html). Licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Accessed 2026-12-07. The sections on filter basics, representation, convolution, implementation, FIR design and stateful filtering.

[^pysdr-rds]: Marc Lichtman, "RDS," in [PySDR](https://pysdr.org/content/rds.html): the frequency shift, low-pass filter and decimate-by-10 steps. Licensed CC BY-NC-SA 4.0. Accessed 2026-12-07.

[^pysdr-frameworks]: Marc Lichtman, "SDR Frameworks," in [PySDR](https://pysdr.org/content/sdr_frameworks.html): a decimating FIR filter computes only every fifth output. Licensed CC BY-NC-SA 4.0. Accessed 2026-12-07.

[^mw101-filters]: [Filters](https://www.microwaves101.com/encyclopedias/filters), Microwaves101: definitions of low-pass, high-pass and band-pass filters, and band-pass filters followed by a low-pass filter to remove reentrant modes. Accessed 2026-12-07.

[^mw101-response]: [Filter response types](https://www.microwaves101.com/encyclopedias/filter-response-types), Microwaves101: Chebyshev, Bessel, Butterworth, Gaussian and elliptical responses apply to low-pass, band-pass and high-pass filters. Accessed 2026-12-07. No license is stated; all rights reserved.

[^mw101-cavity]: [Waveguide cavity filters](https://www.microwaves101.com/encyclopedias/waveguide-cavity-filters), Microwaves101: cavity filters almost always require mechanical tuning. Accessed 2026-12-07. No license is stated; all rights reserved.

[^mw101-insertion]: [Insertion loss](https://www.microwaves101.com/encyclopedias/insertion-loss), Microwaves101: the loss of a two-port network placed between a generator and a load, in decibels. Accessed 2026-12-07. No license is stated; all rights reserved.

[^wiki-distributed]: [Distributed-element filter](https://en.wikipedia.org/wiki/Distributed-element_filter), Wikipedia (the Hairpin filter page redirects here): distributed-element filters are mostly used above the VHF band, have spurious repeated passbands, and include microstrip hairpin band-pass and stub low-pass designs. Accessed 2026-12-07. Licensed CC BY-SA 4.0.

[^wiki-saw]: [Surface acoustic wave](https://en.wikipedia.org/wiki/Surface_acoustic_wave), Wikipedia: SAW filters use interdigital transducers on piezoelectric materials, and serve mobile telephones below about 1.5 to 2.5 GHz. Accessed 2026-12-07. Licensed CC BY-SA 4.0.

[^wiki-bpf]: [Band-pass filter](https://en.wikipedia.org/wiki/Band-pass_filter), Wikipedia: a device that passes frequencies within a range and attenuates those outside it. Accessed 2026-12-07. Licensed CC BY-SA 4.0.

[^wiki-fir]: [Finite impulse response](https://en.wikipedia.org/wiki/Finite_impulse_response), Wikipedia: a filter whose impulse response is of finite duration; symmetric coefficients give linear phase and a constant group delay. Accessed 2026-12-07. Licensed CC BY-SA 4.0.

[^wiki-iir]: [Infinite impulse response](https://en.wikipedia.org/wiki/Infinite_impulse_response), Wikipedia: IIR filters have feedback and an impulse response that does not settle to zero in finite time. Accessed 2026-12-07. Licensed CC BY-SA 4.0.

[^wiki-downsampling]: [Downsampling (signal processing)](https://en.wikipedia.org/wiki/Decimation_(signal_processing)), Wikipedia: downsampling by an integer factor, and the anti-aliasing filter that precedes it. Accessed 2026-12-07. Licensed CC BY-SA 4.0.

[^dspguide-windowed-sinc]: Steven W. Smith, [Windowed-Sinc Filters](https://www.dspguide.com/ch16.htm), chapter 16 of *The Scientist and Engineer's Guide to Digital Signal Processing*: truncating and windowing the sinc to design a low-pass FIR filter. Accessed 2026-12-07.

[^scipy-firwin]: [`scipy.signal.firwin`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.firwin.html), SciPy documentation: FIR design by the window method with linear phase, and [`scipy.signal.firwin2`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.firwin2.html) for arbitrary responses. Accessed 2026-12-07. `scipy.signal.kaiserord` estimates the length and Kaiser parameter for a given attenuation and transition width.

[^scipy-fftconvolve]: [`scipy.signal.fftconvolve`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.fftconvolve.html), SciPy documentation: convolution by the FFT, with a `mode` that selects the output size. Accessed 2026-12-07.

[^scipy-decimate]: [`scipy.signal.decimate`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.decimate.html), SciPy documentation: downsamples a signal after applying an anti-aliasing filter. Accessed 2026-12-07.
