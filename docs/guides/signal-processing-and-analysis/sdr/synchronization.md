---
icon: sync
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 6. Synchronization
{.lead}
Synchronization is the set of receiver steps that estimate the transmitter's symbol timing, carrier frequency and carrier phase from the received samples, so that the samples can be demodulated. Without it, the symbols of a digital signal are sampled at the wrong instants and rotate on the constellation instead of sitting in clusters.

{download}`This page as a notebook <synchronization.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses simulated signals and requires no radio.

## Why a receiver must synchronize

A transmitter and a receiver each derive their timing from their own oscillator. In an ideal system the carrier oscillators of both would match exactly in frequency and phase, which permits perfect coherent demodulation. In practice a receiver is usually independent of the transmitter and contains an oscillator with its own frequency and phase offsets and instabilities, and Doppler shift adds to the difference in mobile systems.[^wiki-carrier] The receiver must therefore estimate these quantities from the signal itself.

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item}
```{figure} images/RAKON-STP2734B-LF-OCXO-10MHZ.jpg
:alt: A small metal-cased oscillator module with a printed label reading RAKON STP2734B LF 10MHz, mounted on a green circuit board with soldered pins

A 10 MHz oven-controlled crystal oscillator (OCXO), a crystal oscillator whose crystal is held at a constant temperature to limit frequency drift. Photo by Mister rf, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:RAKON_STP2734B_LF_OCXO_10MHZ.jpg).
```
:::

:::{grid-item}
```{figure} images/FE5650-RubidiumOscillator.jpg
:alt: A black rectangular metal module with a partly legible label reading rubidium frequency electronics, on a white surface

A Frequency Electronics FE5650A rubidium oscillator, a frequency standard referenced to an atomic transition, used as a reference where a crystal's drift is too large. Photo by Joachim Noertli, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:FE5650_RubidiumOscillator.jpg).
```
:::
::::

The size of the offset follows from the oscillator's accuracy, specified in parts per million (ppm) of the carrier frequency. The PlutoSDR's oscillator, for example, is specified at a maximum offset of 25 ppm, which at a 2.4 GHz center frequency is a frequency error of up to 60 kHz.[^pysdr-sync] Doppler shift is smaller in most cases: a relative speed of 60 mph at 2.4 GHz shifts the carrier by about 214 Hz.[^pysdr-sync] The offset appears directly in the baseband {gloss}`IQ samples` (see [IQ samples](sdr-overview.md#iq-samples)), because the receiver's oscillator sets the frequency at which it downconverts.

The 25 ppm figure is typical of a plain crystal oscillator, which can hold roughly 100 ppm over a moderate temperature range, because quartz frequency depends on temperature.[^mw-xtal] An oven-controlled crystal oscillator (OCXO) holds the crystal at a fixed temperature above the highest ambient temperature and gives the highest stability available from a crystal, used for radio transmitters and cellular base stations.[^wiki-oven] A rubidium standard locks its output to a hyperfine transition of rubidium-87 atoms instead of to a crystal.[^wiki-rb]

Timing has the same cause. Receiver clocks that are not synchronized to the transmitter's sample the signal at the wrong time and decode it incorrectly. Quartz oscillators are accurate enough over short periods, but over minutes or hours their drift makes timing too inaccurate for most uses, which is why receivers recover timing from the data stream.[^wiki-clock]

Synchronization runs before demodulation and channel decoding. The order used on this page is coarse frequency correction, symbol timing recovery, then fine frequency and phase correction.[^pysdr-sync] The modulation schemes involved, such as BPSK and QPSK, are described in [Digital modulation](digital-modulation.md), and the effect of noise on all of these steps in [Noise, SNR and link budgets](noise-snr-and-link-budgets.md).

## A simulated link

The code below builds a QPSK signal at 8 samples per symbol, shapes the pulses with a raised-cosine filter and passes it through a simulated channel. The channel delays it by 3.4 samples, which is not a whole number of samples, applies a 13 kHz carrier offset, and adds noise. The sample rate is 1 MS/s, so the symbol rate is 125 kS/s. The offset is 0.104 cycles per symbol.

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import signal

from learning.style import set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes

rng = np.random.default_rng(3)
fs, sps, n_sym = 1e6, 8, 250  # sample rate, samples per symbol, symbol count
f_offset, delay = 13e3, 3.4  # carrier offset (Hz) and delay (samples) of the channel

# QPSK: one of four points at 45, 135, 225 or 315 degrees, on the unit circle
sym = (rng.choice([-1, 1], n_sym) + 1j * rng.choice([-1, 1], n_sym)) / np.sqrt(2)
up = np.zeros(n_sym * sps, complex)
up[::sps] = sym

# Raised-cosine pulse shaping, rolloff 0.35
k = np.arange(-51, 52)
rc = (
    np.sinc(k / sps)
    * np.cos(np.pi * 0.35 * k / sps)
    / (1 - (2 * 0.35 * k / sps) ** 2)
)
tx = np.convolve(up, rc, "same")

# Channel: 3 whole samples of delay, a 0.4-sample fractional delay (windowed sinc), then
# a carrier offset and noise
m = np.arange(-10, 11)
frac = np.sinc(m - 0.4) * np.hamming(21)
rx = np.convolve(np.concatenate([np.zeros(3), tx]), frac / frac.sum(), "same")
t = np.arange(rx.size) / fs
rx = rx * np.exp(2j * np.pi * f_offset * t)
rx += 0.03 * (rng.normal(size=rx.size) + 1j * rng.normal(size=rx.size))
```

## Coarse frequency correction

If the received baseband signal is $r(t) = s(t)\,e^{j2\pi f_o t} + n(t)$, with $s(t)$ the transmitted signal, $f_o$ the offset and $n(t)$ noise, the offset can be estimated by removing the modulation and measuring the remaining tone. Raising the signal to the power $N$, the order of the modulation, does this when the modulation is known. For QPSK, $N = 4$ maps the four constellation points to one point, because each of the four points raised to the fourth power equals $-1$. Ignoring noise,

$$r^4(t) = s^4(t)\,e^{j2\pi (4 f_o) t}$$

is a constant times a complex exponential at $4 f_o$. For BPSK, squaring does the same.[^pysdr-sync] The same fourth-power idea is one of the non-data-aided carrier recovery methods, which need no known symbols.[^wiki-carrier] A peak in the spectrum of $r^4$ at frequency $f_p$ gives the estimate $\hat f_o = f_p / 4$.

Raising to the fourth power limits the offset that can be estimated to $\pm f_s/(2N)$, which is $\pm 125$ kHz here, because the tone is at $4 f_o$ and the spectrum spans $\pm f_s/2$. The resolution of the estimate depends on the FFT size, as described in [Frequency domain](../../frequency-domain.md). The code uses only 1,024 samples, so the estimate is coarse by design, with a resolution of $f_s/1024/4 \approx 244$ Hz.

```{code-cell} ipython3
nfft = 1024
freq = np.fft.fftshift(np.fft.fftfreq(nfft, 1 / fs))


def spectrum_db(x):
    power = np.abs(np.fft.fftshift(np.fft.fft(x, nfft))) ** 2
    return 10 * np.log10(power / power.max() + 1e-9)


peak = freq[np.argmax(spectrum_db(rx**4))]
f_est = peak / 4  # the tone is at 4 * f_offset
print(f"Estimate {f_est:.0f} Hz for an offset of {f_offset:.0f} Hz")

fig = make_subplots(
    rows=1,
    cols=2,
    shared_yaxes=True,
    subplot_titles=("Received signal", "Fourth power"),
)
fig.add_scatter(x=freq / 1e3, y=spectrum_db(rx), showlegend=False, row=1, col=1)
fig.add_scatter(x=freq / 1e3, y=spectrum_db(rx**4), showlegend=False, row=1, col=2)
fig.add_vline(
    x=peak / 1e3,
    line_dash="dot",
    annotation_text=f"4f = {peak / 1e3:.1f} kHz",
    row=1,
    col=2,
)
fig.update_xaxes(title_text="Frequency (kHz)", range=[-250, 250])
fig.update_yaxes(title_text="Power (dB)", row=1, col=1)
fig.update_layout(height=320)
fig

# Remove the estimated offset: multiply by a complex exponential with the opposite sign
rx_coarse = rx * np.exp(-2j * np.pi * f_est * t)
```

The estimate is within one bin of the true offset. About 60 Hz of offset remains, which is small compared with the 125 kS/s symbol rate but still turns the constellation by a full circle roughly every 2,000 symbols. Fine correction removes it after the timing step.

## Symbol timing recovery

The receiver needs one sample per symbol, taken at the peak of each pulse. Timing recovery is a block that accepts the oversampled stream and outputs one sample per symbol. It is a decimator, as described in [Filtering and decimation](filtering-and-decimation.md), whose sampling instants are adjusted by feedback.[^pysdr-sync]

The Mueller and Muller detector estimates the timing error from the current sample, the previous two and their hard decisions, which are the nearest constellation points. With $x_n$ the sample at symbol $n$ and $\hat x_n$ its decision, the error is

$$e_n = \operatorname{Re}\big\{(x_n - x_{n-2})\,\hat x_{n-1}^{*} - (\hat x_n - \hat x_{n-2})\,x_{n-1}^{*}\big\}$$

Its sign gives the direction of the timing error. The loop adds a gain times $e_n$ to the nominal step of `sps` samples and then updates the sampling position $\mu$, in samples. A whole-sample step moves the input index, and the fractional remainder is applied by interpolating the input 16 times with `resample_poly`, which lets the sampling instant sit between the original samples.[^pysdr-sync] The gain sets a trade-off: a larger value locks faster but is noisier and less stable, and a gain of 0.05 suits this QPSK signal.

```{code-cell} ipython3
up16 = signal.resample_poly(rx_coarse, 16, 1)
gain, mu, i_in = 0.05, 0.0, 0
out, rail, positions = (
    [0j, 0j],
    [0j, 0j],
    [],
)  # the first two entries are placeholders
while i_in + 2 < rx_coarse.size - 20:
    index = i_in * 16 + int(
        mu * 16
    )  # the interpolated sample nearest the current instant
    s = up16[index]
    decision = (np.sign(s.real) + 1j * np.sign(s.imag)) / np.sqrt(2)  # nearest point
    error = np.real(
        (s - out[-2]) * np.conj(rail[-1]) - (decision - rail[-2]) * np.conj(out[-1])
    )
    out.append(s)
    rail.append(decision)
    positions.append(index / 16)
    mu += sps + gain * error  # nominal step plus the correction
    i_in += int(mu)
    mu -= int(mu)
symbols = np.array(out[2:])
positions = np.array(positions)

fig = make_subplots(
    rows=1,
    cols=2,
    column_widths=[0.55, 0.45],
    subplot_titles=(
        "Samples taken once locked",
        "Sampling position within a symbol",
    ),
)
window = slice(sps * 180, sps * 192)
fig.add_scatter(
    x=np.arange(rx_coarse.size)[window],
    y=rx_coarse.real[window],
    name="I, input",
    row=1,
    col=1,
)
locked = positions[(positions >= window.start) & (positions < window.stop)]
fig.add_scatter(
    x=locked,
    y=np.interp(locked, np.arange(rx_coarse.size), rx_coarse.real),
    mode="markers",
    marker=dict(size=9),
    name="Sampled",
    row=1,
    col=1,
)
fig.add_scatter(
    x=np.arange(positions.size),
    y=positions % sps,
    mode="markers",
    marker=dict(size=4),
    showlegend=False,
    row=1,
    col=2,
)
fig.update_xaxes(title_text="Sample index", row=1, col=1)
fig.update_xaxes(title_text="Symbol index", row=1, col=2)
fig.update_yaxes(title_text="Amplitude", row=1, col=1)
fig.update_yaxes(title_text="Position (samples)", row=1, col=2)
fig.update_layout(height=340)
fig
```

The left plot shows the in-phase component of the input and the instants the loop selects after it locks, which fall on the pulse peaks. The right plot shows the sampling position within each symbol period. It starts at 0, where the symbols do not peak, and moves toward the pulse peak, at 3.4 samples, which is the channel's 3 whole samples plus the 0.4 fractional delay. The loop takes tens of symbols to get there, so many protocols begin a frame with a known preamble that gives the receiver time to settle.[^pysdr-sync]

## The phase-locked loop

Timing recovery and fine frequency correction both use the same structure, the phase-locked loop (PLL), a control system that generates an output signal whose phase is fixed relative to the phase of an input signal.[^wiki-pll] A simple analog PLL has a variable-frequency oscillator and a phase detector in a feedback loop. The oscillator's frequency is proportional to an applied voltage, hence the name voltage-controlled oscillator (VCO). The phase detector compares the phase of the oscillator's output with that of the reference and produces a signal, smoothed by a loop filter, that adjusts the oscillator.[^wiki-pll] The same loop can lock an oscillator to a stable reference, and phase noise, the random phase fluctuation of an oscillator, measures how clean the result is.[^wiki-pn] Integrated circuits such as the 4046 family combine a VCO and phase comparators on one die.[^commons-4046]

```{figure} images/Philips-T4046A-HD.jpg
:alt: A microscope photograph of an integrated circuit die with green, pink and blue regions, metal tracks and round bond pads along its edges

The die of a Philips T4046A, a phase-locked loop integrated circuit with a voltage-controlled oscillator and three phase comparators. Photo by Mikhail Svarichevsky, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Philips-T4046A-HD.jpg).
```

```{raw} html
<svg viewBox="0 0 880 150" role="img" aria-label="A phase-locked loop: the input and the oscillator output enter a phase detector, whose error passes through a loop filter to the oscillator, which feeds back" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="sync-arrow-a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <text x="10" y="50" fill="currentColor" stroke="none">input</text>
  <path d="M10 62H100" marker-end="url(#sync-arrow-a)"/>
  <rect x="105" y="30" width="150" height="64" rx="8"/>
  <text x="180" y="58" text-anchor="middle" fill="currentColor" stroke="none">Phase detector</text>
  <text x="180" y="78" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">phase error</text>
  <path d="M255 62H340" marker-end="url(#sync-arrow-a)"/>
  <rect x="345" y="30" width="150" height="64" rx="8"/>
  <text x="420" y="58" text-anchor="middle" fill="currentColor" stroke="none">Loop filter</text>
  <text x="420" y="78" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">smooths the error</text>
  <path d="M495 62H580" marker-end="url(#sync-arrow-a)"/>
  <rect x="585" y="30" width="150" height="64" rx="8"/>
  <text x="660" y="58" text-anchor="middle" fill="currentColor" stroke="none">Oscillator</text>
  <text x="660" y="78" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">frequency and phase</text>
  <path d="M735 62H840" marker-end="url(#sync-arrow-a)"/>
  <text x="845" y="50" fill="currentColor" stroke="none">output</text>
  <path d="M790 62V125H180V98" marker-end="url(#sync-arrow-a)"/>
  <text x="485" y="142" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">feedback</text>
</svg>
```

The Mueller and Muller loop above has this shape. The detector is the timing error $e_n$, the loop filter is the gain, and the oscillator state is $\mu$. The fine frequency loop below replaces them with a phase detector for the carrier.

## Fine frequency and phase correction

A Costas loop is a PLL-based circuit for carrier recovery from suppressed-carrier and phase-modulated signals such as BPSK and QPSK. John P. Costas invented it at General Electric in the 1950s.[^wiki-costas] A local VCO supplies quadrature outputs to two phase detectors, which are product detectors. Their outputs pass through low-pass filters into a third phase detector, whose output, after a noise-reduction filter, drives the VCO.[^wiki-costas] The diagram shows this structure.

```{raw} html
<svg viewBox="0 0 880 290" role="img" aria-label="A Costas loop: the input is multiplied by the cosine and negative sine outputs of an oscillator, low-pass filtered into I and Q, multiplied together to form an error, passed through a loop filter, and fed back to the oscillator" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="sync-arrow-b" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <text x="8" y="120" fill="currentColor" stroke="none">input</text>
  <path d="M8 130H70M70 55V205"/>
  <circle cx="70" cy="130" r="3.5" fill="currentColor"/>
  <path d="M70 55H166M70 205H166" marker-end="url(#sync-arrow-b)"/>
  <!-- mixers -->
  <circle cx="190" cy="55" r="22"/><path d="M175 40L205 70M205 40L175 70"/>
  <circle cx="190" cy="205" r="22"/><path d="M175 190L205 220M205 190L175 220"/>
  <!-- VCO -->
  <rect x="140" y="108" width="100" height="44" rx="8"/>
  <text x="190" y="136" text-anchor="middle" fill="currentColor" stroke="none">Oscillator</text>
  <path d="M190 108V79" marker-end="url(#sync-arrow-b)"/>
  <text x="200" y="96" fill="currentColor" stroke="none" opacity=".7" font-size="13">cos</text>
  <path d="M190 152V181" marker-end="url(#sync-arrow-b)"/>
  <text x="200" y="171" fill="currentColor" stroke="none" opacity=".7" font-size="13">-sin</text>
  <!-- low-pass filters -->
  <path d="M212 55H290" marker-end="url(#sync-arrow-b)"/>
  <rect x="295" y="35" width="90" height="40" rx="8"/>
  <text x="340" y="60" text-anchor="middle" fill="currentColor" stroke="none">Low-pass</text>
  <path d="M212 205H290" marker-end="url(#sync-arrow-b)"/>
  <rect x="295" y="185" width="90" height="40" rx="8"/>
  <text x="340" y="210" text-anchor="middle" fill="currentColor" stroke="none">Low-pass</text>
  <!-- I, Q to the error multiplier -->
  <path d="M385 55H500V104" marker-end="url(#sync-arrow-b)"/>
  <path d="M385 205H500V156" marker-end="url(#sync-arrow-b)"/>
  <text x="430" y="46" fill="currentColor" stroke="none">I</text>
  <text x="430" y="196" fill="currentColor" stroke="none">Q</text>
  <circle cx="500" cy="130" r="22"/><path d="M485 115L515 145M515 115L485 145"/>
  <text x="500" y="176" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">phase error</text>
  <path d="M522 130H580" marker-end="url(#sync-arrow-b)"/>
  <rect x="585" y="108" width="120" height="44" rx="8"/>
  <text x="645" y="136" text-anchor="middle" fill="currentColor" stroke="none">Loop filter</text>
  <!-- feedback -->
  <path d="M705 130H740V262H262V130H240" marker-end="url(#sync-arrow-b)"/>
  <text x="500" y="280" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">frequency and phase estimate</text>
  <text x="400" y="20" fill="currentColor" stroke="none" opacity=".7" font-size="13">corrected I and Q</text>
</svg>
```

Digitally, the oscillator multiplies each sample by $e^{-j\hat\phi}$, with $\hat\phi$ the running phase estimate, which rotates the sample back toward the constellation. For BPSK the error is the product of the corrected sample's real and imaginary parts, $e = IQ$. It is zero when the energy is all in $I$ and grows with the rotation, as $\tfrac12 \sin 2\theta$ for a phase error $\theta$ with unit-amplitude symbols. Because the error contains $2\theta$, the Costas loop has double the sensitivity of a plain PLL error of $\sin\theta$ at small deviations, and tracks Doppler-shifted carriers well.[^wiki-costas] For QPSK, the detector compares each axis with the decision on the other, $e = \operatorname{sgn}(I)\,Q - \operatorname{sgn}(Q)\,I$, which is zero when the points sit on the diagonals.[^pysdr-sync]

The loop keeps a frequency estimate $\hat\omega$ and a phase estimate $\hat\phi$, and updates them each symbol with two gains, $\alpha$ for phase and $\beta$ for frequency.

$$\hat\omega \leftarrow \hat\omega + \beta e, \qquad \hat\phi \leftarrow \hat\phi + \hat\omega + \alpha e$$

Larger gains lock faster and track faster changes, with higher noise and risk of instability.[^pysdr-sync] The loop runs on the timing recovery's output, one sample per symbol, so its frequency estimate converts to hertz with $\hat\omega f_s / (2\pi\,\mathrm{sps})$.

```{code-cell} ipython3
alpha, beta = 0.04, 0.0015  # phase and frequency gains of the loop
phase = omega = 0.0
corrected = np.zeros(symbols.size, complex)
freq_trace = np.zeros(symbols.size)
for i, s in enumerate(symbols):
    corrected[i] = s * np.exp(-1j * phase)  # undo the current phase estimate
    error = (
        np.sign(corrected[i].real) * corrected[i].imag
        - np.sign(corrected[i].imag) * corrected[i].real
    )
    omega += beta * error  # frequency integrates the error
    phase += omega + alpha * error
    freq_trace[i] = omega * fs / sps / (2 * np.pi)  # radians per symbol to Hz

residual = f_offset - f_est  # what the coarse step left behind
fig = go.Figure()
fig.add_scatter(y=freq_trace, name="Loop's estimate")
fig.add_hline(
    y=residual,
    line_dash="dot",
    annotation_text=f"Remaining offset {residual:.0f} Hz",
)
fig.update_xaxes(title_text="Symbol index")
fig.update_yaxes(title_text="Frequency estimate (Hz)")
fig.update_layout(height=300)
fig
```

The estimate reaches the remaining offset after about 100 symbols and then fluctuates around it.

## Before and after

The constellation shows the combined effect. The received oversampled samples form a smear around the unit circle, because the pulse shaping, the timing offset and the rotation all move the points. After coarse correction and timing recovery, the points lie on the unit circle with positions near the four ideal points, rotating slowly because of the remaining 60 Hz. After the Costas loop, they form four clusters.

```{code-cell} ipython3
fig = make_subplots(
    rows=1,
    cols=3,
    shared_yaxes=True,
    subplot_titles=(
        "Received samples",
        "After coarse correction and timing",
        "After the Costas loop",
    ),
)
settled = slice(120, None)  # skip the symbols before the loops lock
for col, points in enumerate(
    (rx[::2], symbols[settled], corrected[settled]), start=1
):
    fig.add_scatter(
        x=points.real,
        y=points.imag,
        mode="markers",
        marker=dict(size=4, opacity=0.6),
        showlegend=False,
        row=1,
        col=col,
    )
fig.update_xaxes(
    title_text="I", range=[-1.6, 1.6], scaleanchor="y", constrain="domain"
)
fig.update_yaxes(title_text="Q", range=[-1.6, 1.6], col=1)
fig.update_layout(height=360)
fig
```

The clusters are on the diagonals, as transmitted, but the Costas loop does not know the original orientation. A QPSK loop can lock to any of four rotations, 90 degrees apart, and BPSK to either of two. Differential coding, which maps data to changes between symbols instead of to absolute positions, removes the ambiguity.[^pysdr-sync]

## Synchronization in Nominal

A recording and its telemetry have to line up in time as well as in frequency. [SigMF stream](../sigmf-stream.md) stamps sample $n$ with the start time plus $n$ divided by the stream rate, so the timestamps assume the recorded sample rate holds exactly. A sample clock that is off by 25 ppm shifts a sample's true time by $3600 \times 25 \times 10^{-6} = 0.09$ s after one hour, which is the amount a comparison with telemetry from another clock could show as a lag. [Plane with an SDR](../flight-sdr.md) places a flight's telemetry and the radio's IQ samples on one asset. The Costas loop's frequency estimate, which follows oscillator drift and Doppler shift, is a time series that could be stored with them.

In [instro](https://instro.nominal.io)'s [SDR interface](https://instro.nominal.io/sdr/), the timestamps of a captured block are spaced by the sample rate the device reports. Tuners quantize the requested frequency and sample rate, so the interface reads the setting back instead of assuming the request took effect exactly.[^instro-sdr]

## Further reading

- [PySDR synchronization chapter](https://pysdr.org/content/sync.html), the source of this page, which includes frame synchronization with preambles and a GNU Radio flowgraph.
- [Phase-locked loop](https://en.wikipedia.org/wiki/Phase-locked_loop), [Costas loop](https://en.wikipedia.org/wiki/Costas_loop), [Carrier recovery](https://en.wikipedia.org/wiki/Carrier_recovery) and [Clock recovery](https://en.wikipedia.org/wiki/Clock_recovery) on Wikipedia, and [Crystal oven](https://en.wikipedia.org/wiki/Crystal_oven), [Rubidium standard](https://en.wikipedia.org/wiki/Rubidium_standard) and [Phase noise](https://en.wikipedia.org/wiki/Phase_noise) for reference oscillators.
- Microwaves101 on [crystal oscillators](https://www.microwaves101.com/encyclopedias/crystal-oscillators), including OCXO and VCXO definitions, and on [oscillators](https://www.microwaves101.com/encyclopedias/oscillators), including the VCO and local oscillator. Its [phase noise](https://www.microwaves101.com/encyclopedias/phase-noise) page is a stub.
- [Digital modulation](digital-modulation.md), for the constellations used on this page.
- [Frequency domain](../../frequency-domain.md), for spectra and FFT resolution.
- [instro SDR interface](https://instro.nominal.io/sdr/), on how a captured block is timestamped.

## References

[^pysdr-sync]: Marc Lichtman, "Synchronization," in [PySDR: A Guide to SDR and DSP using Python](https://pysdr.org/content/sync.html). Licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Accessed 2026-12-07. Used for the 25 ppm oscillator specification, the 214 Hz Doppler shift, squaring for coarse frequency estimation, the Mueller and Muller loop with interpolation, the Costas loop error terms and the order of the stages.

[^wiki-carrier]: [Carrier recovery](https://en.wikipedia.org/wiki/Carrier_recovery), Wikipedia: carrier recovery estimates and compensates for frequency and phase differences between a received carrier and the receiver's oscillator, which have offsets and instabilities, with Doppler shift also contributing. Accessed 2026-12-07.

[^wiki-clock]: [Clock recovery](https://en.wikipedia.org/wiki/Clock_recovery), Wikipedia: a receiver clock not synchronized to the transmitter's samples the signal at the wrong time, and quartz oscillator drift over minutes or hours makes timing too inaccurate. Accessed 2026-12-07.

[^wiki-pll]: [Phase-locked loop](https://en.wikipedia.org/wiki/Phase-locked_loop), Wikipedia: a control system that generates an output signal whose phase is fixed relative to an input signal, built from a voltage-controlled oscillator and a phase detector in a feedback loop. Accessed 2026-12-07.

[^wiki-costas]: [Costas loop](https://en.wikipedia.org/wiki/Costas_loop), Wikipedia: a PLL-based circuit for carrier recovery from suppressed-carrier and phase-modulated signals such as BPSK and QPSK, invented by John P. Costas at General Electric in the 1950s, with an error of $\sin 2\theta$ instead of $\sin\theta$ at small deviations. Accessed 2026-12-07.

[^mw-xtal]: [Crystal Oscillators](https://www.microwaves101.com/encyclopedias/crystal-oscillators), Microwaves101: a plain crystal oscillator provides maybe 100 ppm over a moderate temperature range, an ovenized one can reach 10^-10, and a voltage-controlled crystal oscillator is at the heart of many phase-locked loops. Accessed 2026-12-07. License not stated.

[^wiki-oven]: [Crystal oven](https://en.wikipedia.org/wiki/Crystal_oven), Wikipedia: a temperature-controlled chamber that keeps a quartz crystal at constant temperature; the oscillator achieves the highest stability possible with a crystal and is used in radio transmitters and cellular base stations. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-rb]: [Rubidium standard](https://en.wikipedia.org/wiki/Rubidium_standard), Wikipedia: a frequency standard in which a hyperfine transition of electrons in rubidium-87 atoms controls the output frequency. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-pn]: [Phase noise](https://en.wikipedia.org/wiki/Phase_noise), Wikipedia: the frequency-domain representation of random fluctuations in the phase of a waveform, usually discussed for oscillators. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^commons-4046]: [File:Philips-T4046A-HD.jpg](https://commons.wikimedia.org/wiki/File:Philips-T4046A-HD.jpg), Wikimedia Commons: description of the Philips T4046A / 74HCT4046 as a phase-locked loop with a VCO and three digital phase comparators. Accessed 2026-12-07. Licensed [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).

[^instro-sdr]: [Software Defined Radio (SDR)](https://instro.nominal.io/sdr/), instro documentation: `InstroSDR` provides a vendor-agnostic interface (`set_center_freq`, `set_sample_rate`, `set_gain`, `measure_iq`, `measure_spectrum`); `measure_iq` returns one block on paired `.i` and `.q` channels that share a timestamp vector, spaced by the sample rate the device reports, with samples between calls lost as a gap; tuners quantize frequency and sample rate, so the setting is read back; the category is new, in the unstable package, and no vendor drivers ship yet. Accessed 2026-12-07.
