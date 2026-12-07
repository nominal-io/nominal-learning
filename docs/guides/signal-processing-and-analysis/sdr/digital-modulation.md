---
icon: broadcast
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 5. Digital modulation
{.lead}
Digital modulation maps bits onto symbols, each a point on the IQ plane, and a pulse-shaping filter turns the symbol stream into a band-limited waveform. The constellation of the symbols sets the bits carried per symbol and the margin against noise. The pulse shape sets the bandwidth and whether neighboring symbols interfere.

{download}`This page as a notebook <digital-modulation.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses simulated signals and requires no radio.

## Symbols and bits

A digital transmitter sends a sequence of {gloss}`symbols <symbol>`. Each symbol is one of $M$ possible waveform states, so it carries $\log_2 M$ bits. The number of symbols per second is the {gloss}`symbol rate <symbol rate>` $R_s$, in baud, and the bit rate is

```{figure} images/E4438C-ESG-Vector-Signal-Generator.jpg
:alt: A gray benchtop instrument with a graphical display reading 2.112 000 000 00 GHz and -10.00 dBm, a keypad and knob, BNC inputs labeled I, Q, DATA, DATA CLOCK and SYMBOL SYNC on the left, and an RF output connector on the right
:width: 85%

An Agilent E4438C ESG vector signal generator, which synthesizes modulated RF signals. Photo by Agilent Technologies, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:E4438C_ESG_Vector_Signal_Generator.jpg).
```

$$R_b = R_s \log_2 M$$

A voltage that is high or low in each interval carries one bit per symbol. Gigabit Ethernet on twisted pair uses four voltage levels, so two bits per symbol, with 8 ns symbols.[^pysdr-digmod] The symbol rate is 125 million per second, and each wire pair carries 250 Mb/s.

A wireless transmitter cannot send such a signal directly. Low frequencies need very large antennas, and the square waveform contains frequencies down to 0 Hz. Its sharp transitions also spread over a wide band; see [Frequency domain](../../frequency-domain.md).[^pysdr-digmod] The data is instead [modulated](https://en.wikipedia.org/wiki/Modulation) onto a carrier, a sinusoid at the radio frequency.[^wiki-mod][^mw-digmod] In an SDR, the baseband signal is a stream of [IQ samples](sdr-overview.md#iq-samples), the in-phase and quadrature components,[^wiki-iq] which the radio's [I-Q mixer](https://www.microwaves101.com/encyclopedias/i-q-mixers) moves to the carrier.[^mw-iqmix]

## Modulating a carrier

A sinusoid has three properties that can carry information: amplitude, phase and frequency.[^pysdr-digmod]

- **Amplitude-shift keying (ASK)** selects one of several amplitudes. Bipolar 2-ASK, with amplitudes of +1 and -1, flips the sign of the carrier, which is a 180 degree phase shift, so it is identical to BPSK.
- **Phase-shift keying (PSK)** selects one of $M$ phases of a constant-amplitude carrier. Binary PSK (BPSK) uses 0 and 180 degrees, and quadrature PSK (QPSK) uses four phases 90 degrees apart, for two bits per symbol.[^wiki-psk]
- **Quadrature amplitude modulation (QAM)** varies amplitude and phase together, so the points can sit anywhere on the plane. Common constellations are square grids such as 16-QAM and 64-QAM.[^wiki-qam]
- **Frequency-shift keying (FSK)** selects one of several carrier frequencies.[^wiki-fsk] The spacing $\Delta f$ between frequencies must exceed the width of each one, which grows with the symbol rate, or the receiver cannot tell the frequencies apart.[^pysdr-digmod]

Except for ASK and BPSK, the waveform is difficult to read in the time domain. The IQ plane shows each symbol as a point, and the set of points a scheme can send is its {gloss}`constellation`. Amplitude and phase schemes are defined by their constellations. FSK is not, because a point on the IQ plane has no frequency.[^pysdr-digmod]

## Constellations and Gray coding

The plot scales the constellations to unit average symbol power. The BPSK points are $\pm 1$. The QPSK points are $(\pm 1 \pm j)/\sqrt{2}$. The 16-QAM points have $I$ and $Q$ each drawn from $\{-3, -1, 1, 3\}$, divided by $\sqrt{10}$.

The bit labels follow a {gloss}`Gray code`, in which neighboring points differ in one bit,[^wiki-gray] so noise that carries a symbol to a neighbor causes one bit error, not several. QPSK labels each axis with one bit. 16-QAM labels each axis with two bits in the order 00, 01, 11, 10.

```{code-cell} ipython3
from itertools import product

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import signal

from learning.style import set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes

GRAY2 = {"00": -3, "01": -1, "11": 1, "10": 3}  # two bits per axis, in Gray order


def constellation(name):
    """Return {bit label: complex point} with unit average symbol power."""
    if name == "BPSK":
        return {"0": 1 + 0j, "1": -1 + 0j}
    if name == "QPSK":
        return {
            a + b: ((1 - 2 * int(a)) + 1j * (1 - 2 * int(b))) / np.sqrt(2)
            for a, b in product("01", "01")
        }
    return {
        a + b: (GRAY2[a] + 1j * GRAY2[b]) / np.sqrt(10)
        for a, b in product(GRAY2, GRAY2)
    }


NAMES = ("BPSK", "QPSK", "16-QAM")


def iq_axes(fig, col, row=1, lim=1.5):
    """Square axes, so that distances on screen are distances on the IQ plane."""
    n = (row - 1) * len(NAMES) + col
    suffix = "" if n == 1 else str(n)
    fig.update_xaxes(title_text="I", range=[-lim, lim], row=row, col=col)
    fig.update_yaxes(
        title_text="Q" if col == 1 else None,
        range=[-lim, lim],
        scaleanchor="x" + suffix,
        row=row,
        col=col,
    )


fig = make_subplots(rows=1, cols=3, subplot_titles=NAMES)
for col, name in enumerate(NAMES, start=1):
    pts = constellation(name)
    fig.add_scatter(
        x=[p.real for p in pts.values()],
        y=[p.imag for p in pts.values()],
        mode="markers+text",
        text=list(pts),
        textposition="top center",
        textfont=dict(size=10),
        showlegend=False,
        row=1,
        col=col,
    )
    iq_axes(fig, col)
fig.update_layout(height=340)
fig
```

At equal average power, more points mean closer neighbors, so higher-order QAM carries more bits per symbol and tolerates less noise.[^wiki-qam]

## Noise on a constellation

Additive white Gaussian noise displaces each received symbol by a random complex amount, which spreads each point into a round cloud; see [Noise, SNR and link budgets](noise-snr-and-link-budgets.md). The receiver decides each symbol by the nearest constellation point, so noise that carries a symbol past the midpoint to a neighbor causes an error.

The plot simulates 3,000 symbols of each scheme at an SNR of 18 dB and of 10 dB, the ratio of average symbol power to noise power. Titles give the symbol error rate. At 18 dB all three are almost error-free. At 10 dB, the 16-QAM clouds overlap and more than one symbol in five is wrong, while QPSK errs on about 0.1% of symbols and the BPSK sample has none.

```{code-cell} ipython3
rng = np.random.default_rng(1)


def simulate(name, snr_db, count=3000):
    """Send random symbols through additive complex Gaussian noise and decide by nearest point."""
    pts = np.array(list(constellation(name).values()))
    tx = rng.choice(pts, count)
    sigma = np.sqrt(10 ** (-snr_db / 10) / 2)  # per component; symbol power is 1
    rx = tx + sigma * (rng.normal(size=count) + 1j * rng.normal(size=count))
    decided = pts[np.argmin(np.abs(rx[:, None] - pts[None, :]), axis=1)]
    return rx, np.mean(decided != tx)


snrs = (18, 10)
titles = []
fig = make_subplots(rows=len(snrs), cols=3, vertical_spacing=0.14)
for row, snr in enumerate(snrs, start=1):
    for col, name in enumerate(NAMES, start=1):
        rx, ser = simulate(name, snr)
        titles.append(f"{name}, {snr} dB: {ser:.1%} errors")
        fig.add_scatter(
            x=rx.real,
            y=rx.imag,
            mode="markers",
            marker=dict(size=3, opacity=0.35),
            showlegend=False,
            row=row,
            col=col,
        )
        iq_axes(fig, col, row)
for annotation, text in zip(fig.layout.annotations, titles):
    annotation.text = text
fig.update_layout(height=620)
fig
```

## The transmit chain

The mapper turns bits into complex symbols. A radio works at its {gloss}`sample rate` $f_s$, normally an integer multiple of the symbol rate. The ratio is the number of **samples per symbol**, $N = f_s / R_s$. The transmitter inserts $N - 1$ zeros after each symbol, and a pulse-shaping filter turns the resulting impulse train into a smooth waveform.

```{raw} html
<svg viewBox="0 0 900 270" role="img" aria-label="Transmit chain: bits, mapper, upsample by N, pulse-shaping filter, SDR. Receive chain: SDR, matched filter, synchronization, decision, bits" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="dm-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <text x="10" y="22" fill="currentColor" stroke="none" font-weight="600">Transmit</text>
  <rect x="10" y="40" width="110" height="60" rx="8"/>
  <text x="65" y="76" text-anchor="middle" fill="currentColor" stroke="none">Bits</text>
  <path d="M120 70H160" marker-end="url(#dm-arrow)"/>
  <rect x="165" y="40" width="130" height="60" rx="8"/>
  <text x="230" y="66" text-anchor="middle" fill="currentColor" stroke="none">Mapper</text>
  <text x="230" y="86" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">bits to symbols</text>
  <path d="M295 70H335" marker-end="url(#dm-arrow)"/>
  <rect x="340" y="40" width="140" height="60" rx="8"/>
  <text x="410" y="66" text-anchor="middle" fill="currentColor" stroke="none">Upsample</text>
  <text x="410" y="86" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">N-1 zeros per symbol</text>
  <path d="M480 70H520" marker-end="url(#dm-arrow)"/>
  <rect x="525" y="40" width="160" height="60" rx="8"/>
  <text x="605" y="66" text-anchor="middle" fill="currentColor" stroke="none">Pulse shaping</text>
  <text x="605" y="86" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">root raised cosine</text>
  <path d="M685 70H725" marker-end="url(#dm-arrow)"/>
  <rect x="730" y="40" width="160" height="60" rx="8" stroke-width="3"/>
  <text x="810" y="66" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">SDR</text>
  <text x="810" y="86" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">IQ samples to carrier</text>
  <path d="M810 100V165" stroke-dasharray="6 6" opacity=".6"/>
  <text x="798" y="138" text-anchor="end" fill="currentColor" stroke="none" opacity=".7" font-size="13">channel: delay, noise</text>
  <text x="10" y="172" fill="currentColor" stroke="none" font-weight="600">Receive</text>
  <rect x="730" y="190" width="160" height="60" rx="8" stroke-width="3"/>
  <text x="810" y="216" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">SDR</text>
  <text x="810" y="236" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">carrier to IQ samples</text>
  <path d="M730 220H690" marker-end="url(#dm-arrow)"/>
  <rect x="525" y="190" width="160" height="60" rx="8"/>
  <text x="605" y="216" text-anchor="middle" fill="currentColor" stroke="none">Matched filter</text>
  <text x="605" y="236" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">root raised cosine</text>
  <path d="M525 220H485" marker-end="url(#dm-arrow)"/>
  <rect x="340" y="190" width="140" height="60" rx="8"/>
  <text x="410" y="216" text-anchor="middle" fill="currentColor" stroke="none">Synchronize</text>
  <text x="410" y="236" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">phase, timing</text>
  <path d="M340 220H300" marker-end="url(#dm-arrow)"/>
  <rect x="165" y="190" width="130" height="60" rx="8"/>
  <text x="230" y="216" text-anchor="middle" fill="currentColor" stroke="none">Decision</text>
  <text x="230" y="236" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7" font-size="13">nearest point</text>
  <path d="M165 220H125" marker-end="url(#dm-arrow)"/>
  <rect x="10" y="190" width="110" height="60" rx="8"/>
  <text x="65" y="226" text-anchor="middle" fill="currentColor" stroke="none">Bits</text>
</svg>
```

The receiver reverses the chain. The channel delays the signal by an unknown amount, which rotates the constellation and shifts the symbol timing, and the receiver estimates both before the decision; see [Synchronization](synchronization.md).[^pysdr-digmod]

## Rectangular pulses and bandwidth

The simplest pulse holds each symbol's value for $N$ samples, a rectangle. Its spectrum is a sinc function, whose sidelobes fall off slowly, so the signal spills outside the band that its symbol rate needs. {gloss}`Pulse shaping`, a low-pass filter applied to the impulse train, confines the signal to a band of roughly $R_s$.[^pysdr-pulse] The plot compares QPSK at 8 samples per symbol with rectangular pulses and with root raised-cosine pulses, described below.

```{code-cell} ipython3
def raised_cosine(t, beta):
    """Raised-cosine impulse response, with t in symbol periods; zero at every nonzero integer t."""
    t = np.asarray(t, dtype=float)
    den = 1 - (2 * beta * t) ** 2
    singular = np.isclose(den, 0)
    safe = np.where(singular, 1.0, den)
    h = np.sinc(t) * np.cos(np.pi * beta * t) / safe
    limit = (
        np.pi / 4 * np.sinc(1 / (2 * beta)) if beta > 0 else 0.0
    )  # at t = +-1 / (2 beta)
    return np.where(singular, limit, h)


def root_raised_cosine(sps, beta, span=16):
    """Unit-energy root raised-cosine filter taps, 2 * span * sps + 1 of them."""
    t = np.arange(-span * sps, span * sps + 1) / sps
    with np.errstate(divide="ignore", invalid="ignore"):
        h = (
            np.sin(np.pi * t * (1 - beta))
            + 4 * beta * t * np.cos(np.pi * t * (1 + beta))
        ) / (np.pi * t * (1 - (4 * beta * t) ** 2))
    h[span * sps] = 1 + beta * (4 / np.pi - 1)  # limit at t = 0
    edge = np.isclose(np.abs(t), 1 / (4 * beta))  # limit at t = +-1/(4 beta)
    h[edge] = (beta / np.sqrt(2)) * (
        (1 + 2 / np.pi) * np.sin(np.pi / (4 * beta))
        + (1 - 2 / np.pi) * np.cos(np.pi / (4 * beta))
    )
    return h / np.sqrt(np.sum(h**2))


sps, beta = 8, 0.35
rng = np.random.default_rng(2)
qpsk = np.array(list(constellation("QPSK").values()))
symbols = rng.choice(qpsk, 4000)

rect = np.repeat(
    symbols, sps
)  # rectangular pulses: hold each symbol for sps samples
impulses = np.zeros(symbols.size * sps, dtype=complex)
impulses[::sps] = symbols  # upsample: one symbol, then sps - 1 zeros
shaped = np.convolve(impulses, root_raised_cosine(sps, beta), mode="same")


def psd_db(x):
    f, p = signal.welch(x, fs=sps, nperseg=2048, return_onesided=False)
    order = np.argsort(f)
    return f[order], 10 * np.log10(p[order] / p.max())


fig = go.Figure()
for label, x in (("Rectangular", rect), ("Root raised cosine, 0.35", shaped)):
    f, db = psd_db(x)
    fig.add_scatter(x=f, y=db, name=label)
fig.add_vrect(
    x0=-(1 + beta) / 2,
    x1=(1 + beta) / 2,
    opacity=0.12,
    line_width=0,
    annotation_text="R<sub>s</sub>(1 + β)",
)
fig.update_xaxes(
    title_text="Frequency (multiples of the symbol rate)", range=[-4, 4]
)
fig.update_yaxes(title_text="Power spectral density (dB)", range=[-80, 5])
fig.update_layout(height=340)
fig
```

The rectangular spectrum is still at -12 dB at 1.5 times the symbol rate from the center, so most of the plotted span is occupied. The shaped spectrum is flat across the shaded band and at least 57 dB below its peak beyond 1.5 times the symbol rate. The occupied bandwidth is $R_s(1 + \beta)$, with the roll-off factor $\beta$ defined below.[^wiki-rc] At 1 MBd, QPSK with $\beta = 0.35$ occupies about 1.35 MHz and carries 2 Mb/s. The table gives the spectral efficiency, $\log_2 M / (1 + \beta)$.

| Scheme | $M$ | Bits per symbol | Bit/s/Hz at $\beta = 0.35$ |
| :----- | --: | --------------: | -------------------------: |
| BPSK | 2 | 1 | 0.74 |
| QPSK | 4 | 2 | 1.48 |
| 16-QAM | 16 | 4 | 2.96 |
| 64-QAM | 64 | 6 | 4.44 |

## Raised-cosine pulses and intersymbol interference

A filter lengthens each pulse in time, so adjacent symbols overlap, and the overlap is {gloss}`intersymbol interference <intersymbol interference>` (ISI), a distortion in which one symbol affects the samples of later ones.[^wiki-isi] The overlap is harmless at the receiver's sampling instants, provided the filter's impulse response is zero at every nonzero multiple of the symbol period $T$, so that all pulses but one are zero when a symbol is sampled. This is the Nyquist criterion, and the **raised-cosine** filter meets it:[^wiki-rc]

$$h(t) = \mathrm{sinc}\!\left(\frac{t}{T}\right)\frac{\cos(\pi\beta t/T)}{1 - (2\beta t/T)^2}$$

The roll-off factor $\beta$, from 0 to 1, sets how fast the response decays and how wide the spectral transition is. At $\beta = 0$ it is a sinc, a brick-wall filter whose response never ends, and the bandwidth is $R_s$. At $\beta = 1$ the spectrum is a cosine raised to sit on the axis, and the bandwidth is $2R_s$. A smaller $\beta$ saves bandwidth at the cost of a longer response, so more filter taps. PySDR suggests 0.2 to 0.5 for wireless links.[^pysdr-pulse]

The left panel shows the impulse response for three values of $\beta$, each zero at the integer symbol periods. At right, ten BPSK symbols pass through a raised cosine with $\beta = 0.35$. The dotted curves are the individual pulses, the solid curve is their sum, and the markers are at the symbol instants, where the sum equals $\pm 1$ exactly.

```{code-cell} ipython3
t = np.linspace(-5, 5, 801)
fig = make_subplots(
    rows=1, cols=2, subplot_titles=("Impulse response", "Ten BPSK symbols, β = 0.35")
)
for b in (0, 0.35, 1):
    fig.add_scatter(x=t, y=raised_cosine(t, b), name=f"β = {b}", row=1, col=1)
fig.add_scatter(
    x=np.arange(-5, 6),
    y=np.zeros(11),
    mode="markers",
    name="Zero at nonzero integers",
    marker=dict(symbol="x"),
    row=1,
    col=1,
)

rng = np.random.default_rng(3)
bits = rng.integers(0, 2, 10)
amplitudes = 1 - 2 * bits  # bit 0 is +1, bit 1 is -1
tt = np.linspace(-3, 12, 1201)
total = np.zeros_like(tt)
for k, a in enumerate(amplitudes):
    pulse = a * raised_cosine(tt - k, 0.35)
    total += pulse
    fig.add_scatter(
        x=tt,
        y=pulse,
        line=dict(width=1, dash="dot"),
        opacity=0.6,
        showlegend=False,
        row=1,
        col=2,
    )
fig.add_scatter(x=tt, y=total, name="Sum", line=dict(width=3), row=1, col=2)
fig.add_scatter(
    x=np.arange(10),
    y=amplitudes,
    mode="markers",
    name="Symbol instants",
    marker=dict(size=9),
    row=1,
    col=2,
)
fig.update_xaxes(title_text="Time (symbol periods)")
fig.update_yaxes(title_text="Amplitude", range=[-1.6, 1.6], col=2)
fig.update_layout(height=360)
fig
```

A receiver that samples early or late sees values skewed by the neighboring pulses; recovering the sampling instants is a task of [Synchronization](synchronization.md).[^pysdr-pulse]

## Matched filtering

The receiver also needs a low-pass filter, to reject noise outside the signal's band, and the pulses need to be ISI-free only after that filter. The transmitter and the receiver therefore each apply a **root raised-cosine** (RRC) filter, whose frequency response is the square root of the raised cosine's, so the cascade is a raised cosine.[^wiki-rc] The receiver's copy is also a matched filter, which correlates the received signal with the known pulse and maximizes the SNR of the sampled output in additive noise.[^wiki-matched] [Filtering and decimation](filtering-and-decimation.md) covers filters and their taps.

## Eye diagrams

An {gloss}`eye diagram` overlays many short segments of the received waveform, each a couple of symbol periods long and aligned to the symbol timing. For binary signals the pattern resembles an eye, and its interior is the eye opening. Noise, ISI and timing error close the eye.[^wiki-eye] The height of the opening is the margin against noise, and its width is the margin against timing error.[^pysdr-pulse]

The plot shows three eyes for BPSK at 16 samples per symbol. In the clean eye at left, every trace passes through $\pm 1$ at the sampling instant. In the middle, noise at 14 dB SNR blurs the traces and shrinks the vertical opening. At right, a channel low-pass filter with a cutoff of $0.35 R_s$ is narrower than the signal needs, which smears the symbols into each other, and the eye closes.

```{code-cell} ipython3
sps, span = 16, 8
rng = np.random.default_rng(4)
n_sym = 1500
amps = 1.0 - 2.0 * rng.integers(0, 2, n_sym)
rrc = root_raised_cosine(sps, 0.35, span)
impulses = np.zeros(n_sym * sps)
impulses[::sps] = amps


def received(noise_std=0.0, cutoff=None):
    """Transmit RRC, optional narrow channel, noise, then the matched RRC."""
    x = np.convolve(impulses, rrc)
    if cutoff is not None:
        sos = signal.butter(4, cutoff / (sps / 2), output="sos")
        x = signal.sosfiltfilt(sos, x)  # zero-phase, so the symbol instants stay put
    x = x + noise_std * np.random.default_rng(5).normal(size=x.size)
    return np.convolve(x, rrc)


def eye_traces(y):
    """Cut y into windows two symbols long, centered on symbol instants, as one line with gaps."""
    first = 2 * span * sps  # total delay of the two filters
    xs, ys = [], []
    for k in range(4, n_sym - 4):
        c = first + k * sps
        xs += list(np.arange(-sps, sps + 1) / sps) + [None]
        ys += list(y[c - sps : c + sps + 1]) + [None]
    return xs, ys


cases = (
    ("Clean", received()),
    ("Noise, SNR 14 dB", received(noise_std=10 ** (-14 / 20))),
    ("Channel cutoff 0.35 R<sub>s</sub>", received(cutoff=0.35)),
)
fig = make_subplots(
    rows=1, cols=3, shared_yaxes=True, subplot_titles=[c[0] for c in cases]
)
for col, (_, y) in enumerate(cases, start=1):
    xs, ys = eye_traces(y)
    fig.add_scatter(
        x=xs,
        y=ys,
        mode="lines",
        line=dict(width=1),
        opacity=0.25,
        showlegend=False,
        row=1,
        col=col,
    )
fig.update_xaxes(title_text="Time (symbol periods)", range=[-1, 1])
fig.update_yaxes(title_text="Amplitude", range=[-1.8, 1.8], col=1)
fig.update_layout(height=340)
fig
```

For QPSK and QAM, the I and Q components carry separate symbols, so each has its own eye diagram, and both must be open.[^pysdr-pulse]

## Measuring modulated signals

A vector signal generator creates digitally modulated test signals, in formats such as QPSK, QAM and OFDM, as a stimulus for receivers.[^wiki-siggen] It performs the end of the transmit chain above: shaped I and Q samples in, a modulated carrier out.

A vector signal analyzer measures the magnitude and phase of a signal, and displays a constellation, the spectrum and demodulation errors.[^wiki-vsa] The error vector magnitude (EVM) is the distance in the IQ plane between a received point and its ideal point, which noise, distortion and phase noise increase.[^wiki-evm] The spread of the clouds in the noisy-constellation plot is what EVM measures. A spectrum analyzer, of which the real-time analyzer is one type, plots magnitude against frequency, like the spectrum plot above.[^wiki-sa][^mw-sa]

```{figure} images/A-modern-real-time-spectrum-analyzer.jpg
:alt: A rendering of a flat black finned instrument with a blue side, labeled SPECTRAN 6, with two receive connectors, Rx1 and Rx2, and one transmit connector, Tx, on the front edge
:width: 70%

A compact real-time spectrum analyzer. Photo by Soulera, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:A_modern_real_time_spectrum_analyzer.jpg).
```

On an oscilloscope, an eye diagram is built from repeated samples of the received signal, with the sweep triggered at the data rate.[^wiki-eye]

```{figure} images/SyntheSys-Research-Eye-Diagram.jpg
:alt: Two eye diagrams drawn as three-dimensional surfaces, one in blue and one in red and yellow, each with a depth axis marked from 0 to 1,000
:width: 85%

Two eye diagrams drawn as three-dimensional surfaces. Photo by Jimwaschura, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:SyntheSys_Research_Eye_Diagram.jpg).
```

## Differential coding

A BPSK constellation is symmetric, so a receiver cannot tell whether the points are rotated by 180 degrees. Pilot symbols resolve this at the cost of data rate; differential coding does not need them: the transmitter sends $y_i = y_{i-1} \oplus x_i$ for input bit $x_i$, and the receiver recovers $x_i = y_i \oplus y_{i-1}$, which does not change if every symbol is inverted. One received bit error then produces two decoded errors.[^pysdr-digmod]

## Modulation in Nominal

A recording of a modulated signal is an array of IQ samples, and a demodulated symbol stream is an array of complex values. Nominal can hold either beside concurrent telemetry. [SigMF stream](../sigmf-stream.md) replays an IQ recording at its recorded sample rate, and [Plane with an SDR](../flight-sdr.md) places a radio's samples and a flight's telemetry on one asset, so that a fall in the decision SNR can be compared with the vehicle's range or attitude.

The instruments that generate and measure modulated signals can be driven from Python. [instro](https://instro.nominal.io) has an [arbitrary waveform generator interface](https://instro.nominal.io/awg/) with `set_modulation` and `set_sweep`, with drivers for the Rigol DG1022Z and the Keysight 33521B,[^instro-awg] and an [oscilloscope interface](https://instro.nominal.io/scope/) with `fetch_waveform` and `measure`.[^instro-scope] The [SCPI cheat sheet](../../test-and-measurement/scpi-cheat-sheet.md) covers the command language these instruments share, and [Bench bring-up with instro](../../test-and-measurement/bench-bringup.md) connects instruments to Nominal.

## Further reading

- [PySDR](https://pysdr.org), chapters [Digital modulation](https://pysdr.org/content/digital_modulation.html) and [Pulse shaping](https://pysdr.org/content/pulse_shaping.html), the sources this page condenses.
- [Phase-shift keying](https://en.wikipedia.org/wiki/Phase-shift_keying), [Quadrature amplitude modulation](https://en.wikipedia.org/wiki/Quadrature_amplitude_modulation) and [Frequency-shift keying](https://en.wikipedia.org/wiki/Frequency-shift_keying) on Wikipedia.
- [Raised-cosine filter](https://en.wikipedia.org/wiki/Raised-cosine_filter), [Intersymbol interference](https://en.wikipedia.org/wiki/Intersymbol_interference) and [Eye pattern](https://en.wikipedia.org/wiki/Eye_pattern) on Wikipedia.
- [Gray code](https://en.wikipedia.org/wiki/Gray_code) and [Matched filter](https://en.wikipedia.org/wiki/Matched_filter) on Wikipedia.
- [Modulation](https://en.wikipedia.org/wiki/Modulation), [In-phase and quadrature components](https://en.wikipedia.org/wiki/In-phase_and_quadrature_components), [Signal generator](https://en.wikipedia.org/wiki/Signal_generator), [Vector signal analyzer](https://en.wikipedia.org/wiki/Vector_signal_analyzer), [Spectrum analyzer](https://en.wikipedia.org/wiki/Spectrum_analyzer) and [Error vector magnitude](https://en.wikipedia.org/wiki/Error_vector_magnitude) on Wikipedia.
- Microwaves101: [Digital modulation](https://www.microwaves101.com/encyclopedias/digital-modulation), [I-Q mixers](https://www.microwaves101.com/encyclopedias/i-q-mixers), [Vector modulator](https://www.microwaves101.com/encyclopedias/vector-modulator) and [Spectrum analyzer](https://www.microwaves101.com/encyclopedias/spectrum-analyzer).
- [What is a software-defined radio?](sdr-overview.md), on IQ samples, and [Synchronization](synchronization.md), on recovering phase and timing.
- [instro arbitrary waveform generators](https://instro.nominal.io/awg/) and [oscilloscopes](https://instro.nominal.io/scope/), and the [SCPI cheat sheet](../../test-and-measurement/scpi-cheat-sheet.md).

## References

[^pysdr-digmod]: Marc Lichtman, "Digital Modulation," in [PySDR: A Guide to SDR and DSP using Python](https://pysdr.org/content/digital_modulation.html): symbols and bits per symbol, the Gigabit Ethernet example, why square waveforms are not transmitted, the ASK, PSK, QAM and FSK sections, constellations, random phase rotation by the channel, and differential coding. Licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Accessed 2026-12-07.

[^pysdr-pulse]: Marc Lichtman, "Pulse Shaping," in [PySDR](https://pysdr.org/content/pulse_shaping.html): intersymbol interference, the matched filter, the raised-cosine and root raised-cosine filters, roll-off, the $R_s(1+\beta)$ bandwidth rule, sampling-time sensitivity and eye diagrams. Licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Accessed 2026-12-07.

[^wiki-psk]: [Phase-shift keying](https://en.wikipedia.org/wiki/Phase-shift_keying), Wikipedia: QPSK uses four equispaced points on a circle to encode two bits per symbol, with Gray coding to minimize the bit error rate. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-qam]: [Quadrature amplitude modulation](https://en.wikipedia.org/wiki/Quadrature_amplitude_modulation), Wikipedia: square QAM constellations, and the closer spacing of points, with more noise susceptibility, in higher-order constellations of the same mean energy. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-fsk]: [Frequency-shift keying](https://en.wikipedia.org/wiki/Frequency-shift_keying), Wikipedia: digital information is encoded by periodically shifting the frequency of a carrier. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-gray]: [Gray code](https://en.wikipedia.org/wiki/Gray_code), Wikipedia: an ordering of binary numbers in which two successive values differ in one bit. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-rc]: [Raised-cosine filter](https://en.wikipedia.org/wiki/Raised-cosine_filter), Wikipedia: the filter's frequency response and impulse response, its role in minimizing ISI, the roll-off factor, the radio bandwidth $B = R_s(\beta + 1)$, and the root raised-cosine pair whose product is the raised cosine. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-isi]: [Intersymbol interference](https://en.wikipedia.org/wiki/Intersymbol_interference), Wikipedia: a distortion in which one symbol interferes with subsequent symbols, and the zero-ISI property of consecutive raised-cosine impulses. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-matched]: [Matched filter](https://en.wikipedia.org/wiki/Matched_filter), Wikipedia: the optimal linear filter for maximizing the SNR in the presence of additive stochastic noise. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-eye]: [Eye pattern](https://en.wikipedia.org/wiki/Eye_pattern), Wikipedia: a display of a repetitively sampled digital signal, triggered at the data rate, used to evaluate the combined effects of channel noise, dispersion and ISI. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-mod]: [Modulation](https://en.wikipedia.org/wiki/Modulation), Wikipedia: the process of varying one or more properties of a periodic waveform, the carrier, with a modulating signal. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-iq]: [In-phase and quadrature components](https://en.wikipedia.org/wiki/In-phase_and_quadrature_components), Wikipedia: a modulated sinusoid decomposes into two amplitude-modulated sinusoids in quadrature phase, the I and Q components. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-siggen]: [Signal generator](https://en.wikipedia.org/wiki/Signal_generator), Wikipedia: a vector signal generator, also called a digital signal generator, generates digitally modulated radio signals in formats such as QAM, QPSK, FSK, BPSK and OFDM. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-vsa]: [Vector signal analyzer](https://en.wikipedia.org/wiki/Vector_signal_analyzer), Wikipedia: an instrument that measures the magnitude and phase of the input signal, for in-channel measurements such as error vector magnitude on digitally modulated signals, with a display of constellation, demodulation error data and spectrum. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-evm]: [Error vector magnitude](https://en.wikipedia.org/wiki/Error_vector_magnitude), Wikipedia: the vector in the I-Q plane between the ideal and the received constellation point, degraded by noise, distortion, spurious signals and phase noise. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^wiki-sa]: [Spectrum analyzer](https://en.wikipedia.org/wiki/Spectrum_analyzer), Wikipedia: an instrument that measures the magnitude of an input signal versus frequency, in swept-tuned, vector signal and real-time types. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Accessed 2026-12-07.

[^mw-digmod]: [Digital modulation](https://www.microwaves101.com/encyclopedias/digital-modulation), Microwaves101: vocabulary of bits, symbols and ASK, PSK and FSK shift keying. Copyright Microwaves101, all rights reserved; linked, not reproduced. Accessed 2026-12-07.

[^mw-iqmix]: [I-Q mixers](https://www.microwaves101.com/encyclopedias/i-q-mixers), Microwaves101: four-port devices of two mixers, an in-phase and a quadrature combiner, with two IF ports for separate data in two sidebands. Copyright Microwaves101, all rights reserved; linked, not reproduced. Accessed 2026-12-07.

[^mw-sa]: [Spectrum analyzer](https://www.microwaves101.com/encyclopedias/spectrum-analyzer), Microwaves101: spectrum analysis measures power, frequency and noise, and locates the frequencies where energy exists. Copyright Microwaves101, all rights reserved; linked, not reproduced. Accessed 2026-12-07.

[^instro-awg]: [Arbitrary Waveform Generator (AWG)](https://instro.nominal.io/awg/), instro documentation: `InstroAWG` provides a vendor-agnostic interface (`set_waveform`, `set_amplitude`, `set_offset`, `set_modulation`, `set_sweep`) over SCPI-based arbitrary waveform generators, with drivers for the Rigol DG1022Z and the Keysight 33521B. Accessed 2026-12-07.

[^instro-scope]: [Oscilloscope (Scope)](https://instro.nominal.io/scope/), instro documentation: `InstroScope` provides a vendor-agnostic interface (`set_vertical_scale`, `fetch_waveform`, `measure`, `set_trigger_level`) over drivers for Keysight, Siglent and Tektronix oscilloscopes, and a virtual scope. Accessed 2026-12-07.
