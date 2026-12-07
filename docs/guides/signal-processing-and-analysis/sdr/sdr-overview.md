---
icon: pulse
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 1. What is a software-defined radio?
{.lead}
A software-defined radio (SDR) is a radio in which filtering, demodulation and other signal processing are done in software, on digitized samples of the received signal. The samples are IQ samples: complex numbers that represent the signal's amplitude and phase.

{download}`This page as a notebook <sdr-overview.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses simulated signals and requires no radio.

## Overview

"Software-defined radio" ({gloss}`SDR <software-defined radio>`) refers to both a concept and a device. As a concept, it is the use of software to perform signal processing that was traditionally done in hardware, on a CPU, FPGA or GPU, for live or recorded signals. As a device, it is a receiver, often also a transmitter, with an antenna connector, which sends digitized samples to a computer, for example over USB or Ethernet.[^pysdr-intro] In the broader definition, components conventionally implemented in analog hardware, such as mixers, filters and demodulators, are implemented in software, and a basic system is an analog-to-digital converter preceded by an RF front end.[^wiki-sdr]

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item}
```{figure} images/Rtl-sdr.jpg
:alt: An RTL-SDR receiver, a small metal USB stick with an antenna connector on one end

An RTL-SDR receiver in a USB stick, with an antenna adapter. Photo by Joeceads, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Rtl-sdr.jpg).
```
:::

:::{grid-item}
```{figure} images/Ettusb210.png
:alt: A USRP B210 circuit board with gold antenna connectors and a USB cable

An Ettus Research USRP B210 board, with a USB cable. Photo by Ettus Research, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Ettusb210.png).
```
:::
::::

The two devices in the photographs both deliver a stream of samples to the computer. The user sets the center frequency to tune to and the sample rate; the device performs the conversion from radio signal to samples.[^pysdr-sampling] The sections below follow a signal from the antenna to those samples.

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from learning.style import set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes
```

## Inside the receiver

A receiver has four stages between the antenna and the software, shown in the diagram. The stages left of the dashed line are in the device's hardware.

The antenna converts the radio wave into an electrical signal and sets the frequency range and direction of reception. A Yagi–Uda antenna, shown in the photo, is a directional antenna: one driven element connects to the receiver or transmitter through a transmission line, and passive elements, usually a reflector and one or more directors, concentrate reception along one direction.[^wiki-yagi]

```{figure} images/Yagi-antenna-BIRA.jpg
:alt: A thin metal antenna with parallel horizontal rods on a vertical boom, standing in a grass lawn in front of bare trees
:width: 40%
:align: center

A Yagi antenna, a directional antenna that feeds a receiver's RF front end. Photo by OliCol11, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Yagi_antenna_BIRA.jpg).
```

```{raw} html
<svg viewBox="0 0 880 250" role="img" aria-label="A signal path: antenna, RF front end, mixer with local oscillator, anti-aliasing filter, two ADCs, then software" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="sdr-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <!-- antenna -->
  <path d="M40 150V70M40 70L18 36M40 70L62 36"/>
  <path d="M25 22q15-14 30 0M17 12q23-22 46 0" opacity=".55"/>
  <text x="40" y="190" text-anchor="middle" fill="currentColor" stroke="none">Antenna</text>
  <text x="40" y="210" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">any frequency</text>
  <path d="M70 100H110" marker-end="url(#sdr-arrow)"/>
  <!-- front end -->
  <rect x="115" y="65" width="130" height="70" rx="8"/>
  <text x="180" y="95" text-anchor="middle" fill="currentColor" stroke="none">RF front end</text>
  <text x="180" y="116" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">filter, amplify</text>
  <path d="M245 100H290" marker-end="url(#sdr-arrow)"/>
  <!-- mixer -->
  <circle cx="320" cy="100" r="28"/>
  <path d="M302 82L338 118M338 82L302 118"/>
  <text x="320" y="160" text-anchor="middle" fill="currentColor" stroke="none">Mixer</text>
  <text x="320" y="180" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">shift to 0 Hz</text>
  <path d="M320 20v52" marker-end="url(#sdr-arrow)"/>
  <rect x="270" y="0" width="100" height="24" rx="6" stroke-width="1.5"/>
  <text x="320" y="17" text-anchor="middle" fill="currentColor" stroke="none" font-size="13">local oscillator</text>
  <path d="M348 100H400" marker-end="url(#sdr-arrow)"/>
  <!-- filter -->
  <rect x="405" y="65" width="115" height="70" rx="8"/>
  <text x="462" y="95" text-anchor="middle" fill="currentColor" stroke="none">Low-pass</text>
  <text x="462" y="116" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">anti-aliasing</text>
  <path d="M520 100H565" marker-end="url(#sdr-arrow)"/>
  <!-- ADCs -->
  <rect x="570" y="45" width="95" height="50" rx="8"/>
  <text x="617" y="76" text-anchor="middle" fill="currentColor" stroke="none">ADC  I</text>
  <rect x="570" y="105" width="95" height="50" rx="8"/>
  <text x="617" y="136" text-anchor="middle" fill="currentColor" stroke="none">ADC  Q</text>
  <text x="617" y="190" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">samples</text>
  <path d="M665 70H715M665 130H715" marker-end="url(#sdr-arrow)"/>
  <!-- boundary -->
  <path d="M690 0V240" stroke-dasharray="6 6" opacity=".6" transform="translate(5 0)"/>
  <!-- software -->
  <rect x="725" y="65" width="145" height="70" rx="8" stroke-width="3"/>
  <text x="797" y="95" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Software</text>
  <text x="797" y="116" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">Python, GNU Radio</text>
  <text x="400" y="240" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">inside the device: hardware</text>
  <text x="797" y="240" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">on the computer</text>
</svg>
```

The **RF front end** filters the antenna's signal and amplifies it, typically with a low-noise amplifier, which sits near the receiver input and whose noise figure sets how much it degrades the signal-to-noise ratio.[^mw101-lna] The **mixer** shifts the signal of interest to 0 Hz, a step called downconversion. A mixer multiplies the incoming signal by a sine wave from a local oscillator. The product contains one component at the sum of the two frequencies and one at their difference.[^mw101-mixers]

$$\cos(2\pi f_1 t)\cos(2\pi f_2 t) = \tfrac{1}{2}\cos\big(2\pi (f_1 - f_2)t\big) + \tfrac{1}{2}\cos\big(2\pi (f_1 + f_2)t\big)$$

When the local oscillator frequency $f_2$ equals the tuned frequency, a signal at $f_1$ near the tuned frequency yields a difference near 0 Hz and a sum near twice the carrier frequency. A low-pass filter removes the sum. A receiver in which the oscillator is at the frequency of the received signal is a direct-conversion receiver, also called a zero-IF receiver.[^wiki-dcr] It differs from the superheterodyne receiver, which converts the signal to a fixed intermediate frequency (IF) and does most of its amplification and filtering there.[^wiki-superhet][^mw101-superhet] Direct conversion is the architecture of several common SDRs, including the PlutoSDR, RTL-SDR, LimeSDR and many Ettus USRPs.[^pysdr-sampling]

A low-pass filter ahead of the analog-to-digital converter (ADC) prevents higher frequencies from appearing in the sampled band as false signals.[^rfcafe-undersampling] Two **ADCs** then digitize the two mixer outputs, the in-phase and quadrature components described in [IQ samples](#iq-samples), producing numbers for the software.

## IQ samples

A radio signal at one frequency $f$ is a wave with an amplitude $A$ and a phase $\phi$. Any such wave equals a weighted sum of a cosine and a sine of the same frequency, which are 90 degrees apart.[^pysdr-sampling]

$$A\cos(2\pi f t - \phi) = I\cos(2\pi f t) + Q\sin(2\pi f t)$$

$I$, the weight of the cosine, is the in-phase component. $Q$, the weight of the sine, is the quadrature component, named for the 90-degree offset. Together they form the complex number $I + jQ$, whose magnitude is $A = \sqrt{I^2 + Q^2}$ and whose phase is $\phi = \tan^{-1}(Q/I)$. An IQ sample is one such number. A receiver with a 2 MHz sample rate produces two million per second, so a recording is an array of complex numbers.[^pysdr-sampling]

The plot shows the point $0.7 - 0.4j$ in both forms. At left, the cosine and sine, scaled by $I$ and $Q$, sum to one wave. At right, the same point is a vector on the complex plane, whose length is the amplitude and whose angle is the phase.

```{code-cell} ipython3
i, q = 0.7, -0.4
t = np.linspace(0, 2, 400)  # two cycles of a 1 Hz wave
cos_part, sin_part = i * np.cos(2 * np.pi * t), q * np.sin(2 * np.pi * t)
z = complex(i, q)

fig = make_subplots(
    rows=1,
    cols=2,
    column_widths=[0.62, 0.38],
    subplot_titles=("I cos + Q sin is one wave", "The same point on the IQ plane"),
)
fig.add_scatter(x=t, y=cos_part, name="I cos", line=dict(dash="dot"), row=1, col=1)
fig.add_scatter(x=t, y=sin_part, name="Q sin", line=dict(dash="dot"), row=1, col=1)
fig.add_scatter(
    x=t, y=cos_part + sin_part, name="Sum", line=dict(width=3), row=1, col=1
)
fig.add_scatter(
    x=[0, i],
    y=[0, q],
    mode="lines+markers",
    name=f"{abs(z):.2f} at {np.degrees(np.angle(z)):.0f}°",
    row=1,
    col=2,
)
fig.update_xaxes(title_text="Time (cycles)", row=1, col=1)
fig.update_xaxes(title_text="I", range=[-1, 1], row=1, col=2)
fig.update_yaxes(title_text="Q", range=[-1, 1], scaleanchor="x2", row=1, col=2)
fig.update_layout(height=340)
fig
```

The sum has an amplitude of 0.81 and a phase of -30 degrees relative to a cosine. The IQ form is used in transmitters because setting two amplitudes is easier in a circuit than setting an amplitude and a phase.[^pysdr-sampling]

## Baseband and complex samples

IQ samples are normally at baseband, a signal centered near 0 Hz, which requires a much lower sample rate than the radio frequency would. Most signals are between 100 kHz and 40 MHz wide, and the radio-frequency integrated circuits of the PlutoSDR and USRP B2X0 sample at up to 56 MHz.[^pysdr-sampling]

A baseband signal is complex. The spectrum of a real signal, such as a cosine, is symmetric about 0 Hz, with an equal component at each negative frequency. The spectrum of a complex signal need not be symmetric: a signal above the tuned frequency appears at positive frequencies only, and one below it at negative frequencies only.[^pysdr-sampling] Negative frequencies therefore correspond to the part of the band below the tuned frequency.

```{code-cell} ipython3
fs = 1e6  # sample rate, in samples per second
n = np.arange(4096)
real = np.cos(2 * np.pi * 100e3 * n / fs)  # a real tone at 100 kHz
cplx = np.exp(2j * np.pi * 100e3 * n / fs)  # a complex tone at 100 kHz

freq = np.fft.fftshift(np.fft.fftfreq(n.size, 1 / fs)) / 1e3  # kHz


def spectrum_db(x):
    power = np.abs(np.fft.fftshift(np.fft.fft(x * np.hanning(x.size)))) ** 2
    return 10 * np.log10(power / power.max() + 1e-12)


fig = make_subplots(
    rows=1, cols=2, shared_yaxes=True, subplot_titles=("Real tone", "Complex tone")
)
fig.add_scatter(x=freq, y=spectrum_db(real), showlegend=False, row=1, col=1)
fig.add_scatter(x=freq, y=spectrum_db(cplx), showlegend=False, row=1, col=2)
fig.update_xaxes(title_text="Frequency from center (kHz)")
fig.update_yaxes(title_text="Power (dB)", range=[-100, 5], row=1, col=1)
fig.update_layout(height=300)
fig
```

The real tone has a peak at both +100 kHz and -100 kHz, and the complex tone only at +100 kHz. Spectra and windowing are covered in [Frequency domain](../../frequency-domain.md).

## Sample rate and bandwidth

For IQ samples, a sample rate $f_s$ gives a spectrum from $-f_s/2$ to $+f_s/2$ around the tuned frequency, so a higher rate covers more of the band. To retain the signal's information, the sample rate must be at least twice the highest frequency in the signal, the Nyquist rate. Energy outside the span is not discarded; it folds back into it as {gloss}`aliasing`, appearing at a frequency where no signal exists.[^rfcafe-undersampling]

In the plot, two tones are sampled at 1 MS/s, so the span is -500 to +500 kHz. The tone at 300 kHz is inside the span. The tone at 700 kHz is outside it and appears at -300 kHz.

```{code-cell} ipython3
tone_in = np.exp(2j * np.pi * 300e3 * n / fs)  # inside the span
tone_out = np.exp(2j * np.pi * 700e3 * n / fs)  # outside the span: it aliases

fig = go.Figure()
fig.add_scatter(x=freq, y=spectrum_db(tone_in), name="Tone at 300 kHz")
fig.add_scatter(
    x=freq, y=spectrum_db(tone_out), name="Tone at 700 kHz, shown at −300 kHz"
)
fig.update_xaxes(title_text="Frequency from center (kHz)")
fig.update_yaxes(title_text="Power (dB)", range=[-100, 5])
fig.update_layout(height=300)
fig
```

The low-pass filter before the ADCs limits aliasing. Because a real filter does not cut off sharply, the edges of the span are attenuated, and a rule of thumb treats only the center four fifths of the span as usable.[^pysdr-sampling]

## DC spike

Spectra from an SDR often show a large spike at the center, which corresponds to the tuned frequency. The spike, called a DC offset, DC spike or LO leakage, is an artifact of direct-conversion receivers, in which leakage from the local oscillator appears at the center of the observed band. A spike with noise elsewhere in the spectrum does not indicate a signal at the center frequency.[^pysdr-sampling]

The plot simulates the effect. The tuned frequency is 0 kHz, the signal of interest is a 100 kHz-wide band of noise centered 250 kHz above it, and a constant offset added to the samples produces the spike at 0 kHz.

```{code-cell} ipython3
rng = np.random.default_rng(0)
count = 2**15
white = rng.normal(size=count) + 1j * rng.normal(size=count)
f_axis = np.fft.fftfreq(count, 1 / fs)
band = (
    np.abs(f_axis - 250e3) < 50e3
)  # a band 100 kHz wide, centered 250 kHz above the tuned frequency
signal = np.fft.ifft(np.fft.fft(white) * band) * 4
samples = signal + 0.3  # a constant offset in the samples is the DC spike


def welch_db(x, segment=1024):
    """Average the spectra of segments, to show the noise's level and not its jitter."""
    parts = x[: x.size // segment * segment].reshape(-1, segment) * np.hanning(
        segment
    )
    power = np.mean(
        np.abs(np.fft.fftshift(np.fft.fft(parts, axis=1), axes=1)) ** 2, axis=0
    )
    return np.fft.fftshift(np.fft.fftfreq(segment, 1 / fs)) / 1e3, 10 * np.log10(
        power / power.max()
    )


f_khz, raw_db = welch_db(samples)
fig = go.Figure()
fig.add_scatter(x=f_khz, y=raw_db, name="Spectrum")
fig.add_vrect(
    x0=200, x1=300, opacity=0.15, line_width=0, annotation_text="Signal of interest"
)
fig.update_xaxes(title_text="Frequency from the tuned frequency (kHz)")
fig.update_yaxes(title_text="Power (dB)")
fig.update_layout(height=300)
fig
```

A common remedy is offset tuning. The radio is tuned away from the signal of interest, as in the plot, and samples at a higher rate. The signal is then shifted to the center and filtered in software, which leaves the spike outside the retained band. Many SDRs perform offset tuning internally, which avoids sending the higher sample rate over the USB or Ethernet link.[^pysdr-sampling]

## Configuration and samples

An SDR is configured with a center frequency, a sample rate and a gain. A receiver returns an array of complex samples, as integers or floating-point numbers. A transmitting SDR operates in reverse: the computer supplies IQ samples, and the device transmits them at the configured frequency.[^pysdr-sampling] The mixing and the generation of the oscillator's sine waves are done inside the device.

Because the samples form an array, later processing, such as filtering, spectral analysis and demodulation, is ordinary numerical computation. The same code applies to a recording and to a live device. [IQ files and SigMF](iq-files-and-sigmf.md) covers storing recordings, and [Filtering and decimation](filtering-and-decimation.md) and [Digital modulation](digital-modulation.md) cover the processing steps.

Receiver applications present the samples as a spectrum and a waterfall. A waterfall, or spectrogram, plots the spectrum of a signal against time, one row per spectrum; in the screenshot, a steady signal is a vertical band.[^wiki-spectrogram] Gqrx is an open-source receiver application that displays the spectrum and waterfall of samples from a range of SDR devices and demodulates the selected signal.[^gqrx]

```{figure} images/Gqrx.png
:alt: Gqrx window with a spectrum plot above a blue, yellow and orange waterfall, centered at 95.5 MHz, with receiver options at right
:width: 90%
:align: center

The Gqrx receiver application showing a spectrum (top) and waterfall (bottom) around 95.5 MHz, with the demodulation settings at right. Screenshot by AsciiWolf, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Gqrx.png).
```

## IQ samples in Nominal

An IQ recording is an array of complex numbers with an associated sample rate and center frequency. Nominal can store it as high-rate data alongside related telemetry. [Plane with an SDR](../flight-sdr.md) places a simulated flight's telemetry and a radio's IQ samples on one asset, and [SigMF stream](../sigmf-stream.md) replays a recording to Nominal at its recorded sample rate.

[instro](https://instro.nominal.io), Nominal's Python library for test equipment, has an [`InstroSDR`](https://instro.nominal.io/sdr/) interface with `set_center_freq`, `set_sample_rate` and `set_gain` for the settings above and `measure_iq` and `measure_spectrum` for the samples. The category is new, it is in instro's unstable package, and no vendor drivers ship yet.[^instro-sdr]

## Further reading

- [PySDR](https://pysdr.org), the textbook this series condenses, and its [sampling chapter](https://pysdr.org/content/sampling.html).
- [Software-defined radio](https://en.wikipedia.org/wiki/Software-defined_radio), [In-phase and quadrature components](https://en.wikipedia.org/wiki/In-phase_and_quadrature_components), [Direct-conversion receiver](https://en.wikipedia.org/wiki/Direct-conversion_receiver), [Superheterodyne receiver](https://en.wikipedia.org/wiki/Superheterodyne_receiver), [Yagi–Uda antenna](https://en.wikipedia.org/wiki/Yagi%E2%80%93Uda_antenna) and [Spectrogram](https://en.wikipedia.org/wiki/Spectrogram) on Wikipedia.
- [Mixers](https://www.microwaves101.com/encyclopedias/mixers), [Low noise amplifiers](https://www.microwaves101.com/encyclopedias/low-noise-amplifiers) and [Microwave receivers](https://www.microwaves101.com/encyclopedias/microwave-receivers) on Microwaves101.
- [Gqrx](https://gqrx.dk), the receiver application in the screenshot.
- [Undersampling of modulated signals](https://www.rfcafe.com/references/electrical/undersampling.htm) on RF Cafe, on deliberate sampling below the Nyquist rate.
- [Smith chart](../smith-chart.md), on matching an antenna to a radio.
- [instro SDR interface](https://instro.nominal.io/sdr/), for capturing IQ samples and spectrum summaries from a radio, and [instro's supported instruments](https://instro.nominal.io/instruments/).

## References

[^pysdr-intro]: Marc Lichtman, "Introduction," in [PySDR: A Guide to SDR and DSP using Python](https://pysdr.org/content/intro.html). Licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Accessed 2026-12-07.

[^pysdr-sampling]: Marc Lichtman, "Sampling," in [PySDR](https://pysdr.org/content/sampling.html): the sections on quadrature sampling, the receiver side, baseband and bandpass signals, and the 4/5 rule for usable bandwidth.

[^mw101-mixers]: [Mixers](https://www.microwaves101.com/encyclopedias/mixers), Microwaves101: a mixer multiplies two signals, which gives sum and difference frequencies.

[^mw101-lna]: [Low noise amplifiers (LNAs)](https://www.microwaves101.com/encyclopedias/low-noise-amplifiers), Microwaves101: a low noise amplifier sits near the input of a receiver, after any filter, duplexer or protection device, and its primary characteristic is its noise figure. Accessed 2026-12-07.

[^wiki-sdr]: [Software-defined radio](https://en.wikipedia.org/wiki/Software-defined_radio), Wikipedia. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-yagi]: [Yagi–Uda antenna](https://en.wikipedia.org/wiki/Yagi%E2%80%93Uda_antenna), Wikipedia: a directional antenna with a single driven element and passive radiators, usually one reflector and any number of directors. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-superhet]: [Superheterodyne receiver](https://en.wikipedia.org/wiki/Superheterodyne_receiver), Wikipedia: a receiver that uses heterodyning to convert incoming signals to a fixed intermediate frequency, where the signal is amplified and filtered. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^mw101-superhet]: [Superheterodyne receivers](https://www.microwaves101.com/encyclopedias/superheterodyne-receivers), Microwaves101: the most popular architecture for a microwave receiver, combining amplification with frequency mixing. Accessed 2026-12-07.

[^wiki-spectrogram]: [Spectrogram](https://en.wikipedia.org/wiki/Spectrogram), Wikipedia: a visual representation of the spectrum of frequencies of a signal as it varies with time; 3D forms are called waterfall displays. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^gqrx]: [Gqrx SDR](https://gqrx.dk), Alexandru Csete: an open-source software-defined radio receiver built on GNU Radio and Qt that supports many SDR devices. Accessed 2026-12-07.

[^wiki-dcr]: [Direct-conversion receiver](https://en.wikipedia.org/wiki/Direct-conversion_receiver), Wikipedia: a receiver whose local oscillator is at, or very near, the frequency of the signal it receives. Also called a zero-IF receiver.

[^rfcafe-undersampling]: [Undersampling of modulated signals](https://www.rfcafe.com/references/electrical/undersampling.htm), RF Cafe: the sample rate must be at least twice the highest frequency in the signal, and a low-pass filter in front of the converter keeps higher frequencies from aliasing.

[^instro-sdr]: [Software Defined Radio (SDR)](https://instro.nominal.io/sdr/), instro documentation: `InstroSDR` provides a vendor-agnostic interface (`set_center_freq`, `set_sample_rate`, `set_gain`, `measure_iq`, `measure_spectrum`); `measure_iq` returns one block on paired `.i` and `.q` channels that share a timestamp vector, spaced by the sample rate the device reports, with samples between calls lost as a gap; tuners quantize frequency and sample rate, so the setting is read back; the category is new, in the unstable package, and no vendor drivers ship yet. Accessed 2026-12-07.
