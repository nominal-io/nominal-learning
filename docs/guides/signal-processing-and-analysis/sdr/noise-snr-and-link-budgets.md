---
icon: radio-tower
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 4. Noise, SNR and link budgets
{.lead}
Every radio receiver adds {gloss}`noise` to the signal it receives, and whether a link works depends on the ratio of signal power to noise power at the receiver, the signal-to-noise ratio (SNR). A link budget is the accounting of gains and losses that predicts the received signal power, and the noise power it is compared with.

{download}`This page as a notebook <noise-snr-and-link-budgets.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses simulated signals and requires no radio.

## Overview

A receiver's main noise source is the random motion of charge carriers in its own components, modeled as Gaussian noise: zero-mean samples whose variance sets the noise power.[^pysdr-noise] [What is a software-defined radio?](sdr-overview.md) describes the receiver that produces the samples.

```{figure} images/Rigol-Spectrum-Analyzer-DSA-1030A.jpg
:alt: A benchtop spectrum analyzer with a color screen showing a yellow trace with a raised plateau between two flat noisy regions, a keypad and knob on the right, and two cables connected at the front
:width: 70%

A benchtop spectrum analyzer, which displays signal power against frequency, showing a noise floor and the signals above it.[^wiki-sa] Photo by Dave Clausen from Brooklyn, NY, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Rigol_Spectrum_Analyzer_DSA_1030A.jpg).
```

```{code-cell} ipython3
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.signal import welch

from learning.style import set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes


def db(x):
    """Convert a power ratio to decibels."""
    return 10 * np.log10(x)


def from_db(x_db):
    """Convert decibels to a power ratio."""
    return 10 ** (np.asarray(x_db) / 10)
```

## Decibels and dBm

Radio signal powers span many orders of magnitude, so ratios are expressed in [decibels](https://en.wikipedia.org/wiki/Decibel) (dB):

$$x_\text{dB} = 10 \log_{10} x$$

The factor is 10 for a power and 20 for a voltage or current amplitude, because power is proportional to amplitude squared.[^pysdr-noise] A ratio of 2 is about 3 dB, 10 is 10 dB, and 100 is 20 dB. Multiplying ratios corresponds to adding decibels, which makes a chain of gains and losses a sum.[^mw101-db]

A decibel value alone has no unit. It becomes an absolute power level when the reference is stated: dBW is relative to 1 W, and [dBm](https://en.wikipedia.org/wiki/DBm) is relative to 1 mW, so 0 dBm is 1 mW and 30 dBm is 1 W.[^wiki-dbm][^mw101-db] A level in dBm plus a gain in dB is a level in dBm, and the difference of two levels in dBm is a ratio in dB. A cellular handset transmits about 27 dBm, a Wi-Fi transmitter about 15 dBm, and a GPS receiver sees about -127 dBm from the satellites.[^pysdr-noise]

## Thermal noise

A conductor above absolute zero has a random voltage across its terminals from thermal agitation of its charge carriers, called Johnson–Nyquist noise. Its available power in a bandwidth $B$ at temperature $T$ is

$$P_\text{noise} = k T B$$

where $k = 1.38 \times 10^{-23}$ J/K is the Boltzmann constant.[^wiki-jn] The power is proportional to bandwidth, so the noise has a constant {gloss}`power spectral density`: it is white, with the same power per hertz at every frequency. Such noise, added to the signal, is called additive white Gaussian noise (AWGN).[^pysdr-noise]

At about room temperature, $kT$ is -174 dBm/Hz, so in decibels

$$P_\text{noise} \approx -174\ \text{dBm} + 10\log_{10} B_\text{Hz}$$

A 1 MHz channel (60 dB-Hz) has a thermal noise floor of -114 dBm, and a 10 MHz channel has one of -104 dBm.[^wiki-jn] The bandwidth is the receiver's, after filtering ([Filtering and decimation](filtering-and-decimation.md)).

Noise enters at the receiver and not in the air: the signal is not corrupted until the receiver's electronics process it.[^pysdr-link] In the formula, $T$ is then the system noise temperature, usually approximate.

## Complex noise and SNR

Baseband noise is complex Gaussian: the real and imaginary parts are independent and share the power equally. With each variance $\sigma^2/2$, the total power is $\sigma^2$. Power equals variance for a zero-mean signal, so SNR is a ratio of variances:[^pysdr-noise]

$$\text{SNR} = \frac{P_\text{signal}}{P_\text{noise}} = \frac{\sigma^2_\text{signal}}{\sigma^2_\text{noise}}, \qquad \text{SNR}_\text{dB} = P_{\text{signal,dB}} - P_{\text{noise,dB}}$$

An SNR of 0 dB means equal powers, and a negative SNR means noise stronger than the signal. When interference is present, SINR places it in the denominator with the noise.[^pysdr-noise]

On an IQ plot, noise appears as a cloud around each ideal symbol. The plot shows a QPSK constellation (see [Digital modulation](digital-modulation.md)) at two SNRs. At 20 dB the clouds are well separated. At 8 dB they overlap, and a receiver would decide some symbols wrongly.

```{code-cell} ipython3
rng = np.random.default_rng(1)
n_symbols = 1500
symbols = np.exp(
    1j * (np.pi / 4 + np.pi / 2 * rng.integers(0, 4, n_symbols))
)  # unit power


def add_noise(x, snr_db):
    """Add complex Gaussian noise at a given SNR; the signal has unit power."""
    sigma2 = 1 / from_db(snr_db)  # noise power
    noise = (rng.normal(size=x.size) + 1j * rng.normal(size=x.size)) * np.sqrt(
        sigma2 / 2
    )
    return x + noise


fig = make_subplots(
    rows=1, cols=2, shared_yaxes=True, subplot_titles=("SNR 20 dB", "SNR 8 dB")
)
for col, snr in enumerate((20, 8), start=1):
    rx = add_noise(symbols, snr)
    fig.add_scatter(
        x=rx.real,
        y=rx.imag,
        mode="markers",
        marker=dict(size=4, opacity=0.5),
        showlegend=False,
        row=1,
        col=col,
    )
    fig.update_xaxes(title_text="I", range=[-2, 2], row=1, col=col)
fig.update_yaxes(title_text="Q", range=[-2, 2], scaleanchor="x", row=1, col=1)
fig.update_yaxes(scaleanchor="x2", row=1, col=2)
fig.update_layout(height=340)
fig
```

## Measuring SNR from a spectrum

SNR is measured on a recording by estimating the noise level and the signal level separately. The spectrum of the recording gives both: the {gloss}`power spectral density` shows the noise as a flat floor, with the signal standing above it, as on the display of a [spectrum analyzer](https://en.wikipedia.org/wiki/Spectrum_analyzer).[^wiki-sa][^mw101-nf] Averaging the spectra of many segments flattens the floor's jitter, as described in [Frequency domain](../../frequency-domain.md). The noise power in the signal's band is the floor's density times the bandwidth. The band's total power is signal plus noise, so subtracting the noise gives the signal power.

Alternatively, the power, equal to the variance, is computed with the signal present and again with it absent.[^pysdr-link] The spectrum method needs no switching, but it assumes flat noise and needs a stretch of spectrum without signal.

The plot simulates a 1 MS/s recording with a 200 kHz-wide signal at 10 dB SNR within its band. The dashed line is the floor, taken as the median of the density outside the signal band. The estimate agrees with the true value to a fraction of a decibel.

```{code-cell} ipython3
fs = 1e6
count = 2**18
white = (rng.normal(size=count) + 1j * rng.normal(size=count)) / np.sqrt(
    2
)  # noise power 1
freqs = np.fft.fftfreq(count, 1 / fs)
band = np.abs(freqs - 150e3) < 100e3  # a 200 kHz band, centered at +150 kHz
bandwidth = band.sum() * fs / count

true_snr_db = 10
noise_in_band = 1 * bandwidth / fs  # noise power inside the band
signal = np.fft.ifft(
    np.fft.fft(rng.normal(size=count) + 1j * rng.normal(size=count)) * band
)
signal *= np.sqrt(
    from_db(true_snr_db) * noise_in_band / np.mean(np.abs(signal) ** 2)
)
rx = signal + white

f, psd = welch(rx, fs=fs, nperseg=1024, return_onesided=False)
f, psd = np.fft.fftshift(f), np.fft.fftshift(psd)
in_band = np.abs(f - 150e3) < 100e3
floor = np.median(psd[~(np.abs(f - 150e3) < 150e3)])  # density away from the signal
noise_power = floor * bandwidth
total_power = np.sum(psd[in_band]) * (f[1] - f[0])
snr_est_db = db((total_power - noise_power) / noise_power)
print(f"true SNR {true_snr_db:.1f} dB, estimated {snr_est_db:.1f} dB")

fig = go.Figure()
fig.add_scatter(x=f / 1e3, y=db(psd), name="PSD")
fig.add_hline(y=db(floor), line_dash="dash", annotation_text="Noise floor")
fig.add_vrect(
    x0=50, x1=250, opacity=0.12, line_width=0, annotation_text="Signal band"
)
fig.update_xaxes(title_text="Frequency from the tuned frequency (kHz)")
fig.update_yaxes(title_text="Power density (dB relative to 1 per Hz)")
fig.update_layout(height=320)
fig
```

## Noise figure and the Friis cascade

The noise factor $F$ of a device is the ratio of the SNR at its input to the SNR at its output, with the input noise being $kT_0B$ at the standard temperature $T_0$, usually 290 K. The [noise figure](https://en.wikipedia.org/wiki/Noise_figure) is the same quantity in decibels, $\text{NF} = 10\log_{10}F$.[^wiki-nf] A noiseless device has an NF of 0 dB, and any real device has more, since its output SNR is lower than its input SNR.[^mw101-nf] Noise figure is a ratio and has no unit like dBm.[^rfcafe-nf]

With an NF in hand, a receiver's noise floor is the thermal floor plus the NF, and the lowest signal it can detect at a required SNR is its sensitivity:

$$P_\text{sens} = -174\ \text{dBm} + 10\log_{10}B + \text{NF} + \text{SNR}_\text{req}$$

Friis's formula gives the noise factor of a cascade of amplifiers, filters and cables:[^wiki-friis]

$$F_\text{total} = F_1 + \frac{F_2 - 1}{G_1} + \frac{F_3 - 1}{G_1 G_2} + \cdots$$

where $F_i$ and $G_i$ are the noise factor and gain of stage $i$, as ratios and not decibels. Each later stage's term is divided by the gain ahead of it. A receiver's noise figure is therefore set mainly by its first amplifying stage, which is why that stage is a [low-noise amplifier](https://en.wikipedia.org/wiki/Low-noise_amplifier) (LNA).[^wiki-friis][^mw101-lna] The cascaded value is dominated by the components nearest the input as long as the cascade has positive gain.[^rfcafe-cascade] A lossy cable has a noise figure equal to its loss, so before the LNA it adds directly to the system NF.[^rfcafe-cascade] At a satellite dish, the first stage is a [low-noise block downconverter](https://en.wikipedia.org/wiki/Low-noise_block_downconverter) (LNB), whose low-noise amplifier precedes the mixer.[^wiki-lnb][^mw101-cascade]

```{figure} images/MTI-AP84-TW-Quattro-LNB-covers-removed.jpg
:alt: The inside of a rectangular metal housing with four threaded connectors on the left, a green circuit board with small components, and a large metal shield plate with screws over the center
:width: 70%

A satellite LNB with its covers removed: the first stage of the receive chain at a dish, amplifying the weak signal and converting it to a lower frequency.[^wiki-lnb] Photo by Mister rf, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:MTI_AP84-TW_Quattro_LNB_covers_removed.jpg).
```

```{raw} html
<svg viewBox="0 0 880 250" role="img" aria-label="Three receiver stages in a chain: LNA with 20 dB gain and 1.5 dB noise figure, cable with 3 dB loss, and an SDR with an 8 dB noise figure; each stage's noise contribution is divided by the gain before it" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="nsl-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <path d="M10 110H60" marker-end="url(#nsl-arrow)"/>
  <text x="35" y="95" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">signal in</text>
  <!-- stage 1 -->
  <rect x="65" y="70" width="200" height="80" rx="8"/>
  <text x="165" y="100" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">1: LNA</text>
  <text x="165" y="125" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">G = 20 dB, NF = 1.5 dB</text>
  <path d="M265 110H320" marker-end="url(#nsl-arrow)"/>
  <!-- stage 2 -->
  <rect x="325" y="70" width="200" height="80" rx="8"/>
  <text x="425" y="100" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">2: Cable</text>
  <text x="425" y="125" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">G = -3 dB, NF = 3 dB</text>
  <path d="M525 110H580" marker-end="url(#nsl-arrow)"/>
  <!-- stage 3 -->
  <rect x="585" y="70" width="200" height="80" rx="8"/>
  <text x="685" y="100" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">3: SDR</text>
  <text x="685" y="125" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">NF = 8 dB</text>
  <path d="M785 110H840" marker-end="url(#nsl-arrow)"/>
  <text x="840" y="95" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">samples</text>
  <!-- added noise -->
  <path d="M165 15V62" marker-end="url(#nsl-arrow)" stroke-dasharray="5 4"/>
  <path d="M425 15V62" marker-end="url(#nsl-arrow)" stroke-dasharray="5 4"/>
  <path d="M685 15V62" marker-end="url(#nsl-arrow)" stroke-dasharray="5 4"/>
  <text x="165" y="10" text-anchor="middle" fill="currentColor" stroke="none" font-size="13">adds F1 - 1</text>
  <text x="425" y="10" text-anchor="middle" fill="currentColor" stroke="none" font-size="13">adds (F2 - 1) / G1</text>
  <text x="685" y="10" text-anchor="middle" fill="currentColor" stroke="none" font-size="13">adds (F3 - 1) / (G1 G2)</text>
  <!-- gain bar -->
  <path d="M165 185H685" opacity=".5"/>
  <path d="M165 178V192M425 178V192M685 178V192" opacity=".5"/>
  <text x="425" y="220" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">noise added downstream is divided by the gain accumulated before it</text>
</svg>
```

The stage values in the diagram and the code are illustrative. With the LNA first, the cascade's noise figure is 1.8 dB, close to the LNA's own 1.5 dB. With the cable first, it is 4.7 dB: the cable's 3 dB loss is added directly, and the LNA's gain then comes too late to hide the SDR's 8 dB.

```{code-cell} ipython3
def cascade_nf_db(stages):
    """Noise figure in dB of a chain of (gain_db, nf_db) stages, by Friis's formula."""
    total, gain = 0.0, 1.0
    for k, (g_db, nf_db) in enumerate(stages):
        f = from_db(nf_db)
        total = f if k == 0 else total + (f - 1) / gain
        gain *= from_db(g_db)
    return db(total)


lna, cable, sdr = (20, 1.5), (-3, 3), (0, 8)
orders = {
    "SDR alone": [sdr],
    "Cable, LNA, SDR": [cable, lna, sdr],
    "LNA, cable, SDR": [lna, cable, sdr],
}
nf = {name: cascade_nf_db(chain) for name, chain in orders.items()}
for name, value in nf.items():
    print(f"{name}: {value:.1f} dB")

fig = go.Figure(
    go.Bar(
        x=list(nf), y=list(nf.values()), text=[f"{v:.1f} dB" for v in nf.values()]
    )
)
fig.update_yaxes(title_text="System noise figure (dB)")
fig.update_layout(height=300)
fig
```

```{figure} images/LNA_076-112780-001.jpg
:alt: A gold and steel rectangular module labeled low noise amplifier, with an RF input connector on the left, an RF output port, and four power pins on top
:width: 70%

A Harris low-noise amplifier module, with RF input and output and a +4 V supply. Photo by Mister rf, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Low_Noise_Amplifier_076-112780-001.jpg).
```

## The link budget

A [link budget](https://en.wikipedia.org/wiki/Link_budget) is an accounting of all the power gains and losses a signal experiences from the transmitter to the receiver, which gives the received power and compares it with the noise.[^wiki-link][^mw101-link] A budget covers one direction, so a two-way link has two.[^pysdr-link]

```{raw} html
<svg viewBox="0 0 880 270" role="img" aria-label="Link budget: transmitter power, transmit antenna gain, path loss, receive antenna gain and miscellaneous loss lead to received power, which is compared with receiver noise" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <defs><marker id="lb-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" stroke="none"/></marker></defs>
  <!-- transmitter -->
  <rect x="5" y="90" width="110" height="70" rx="8"/>
  <text x="60" y="120" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Transmitter</text>
  <text x="60" y="142" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">Pt</text>
  <path d="M115 125H165" marker-end="url(#lb-arrow)"/>
  <!-- Tx antenna -->
  <path d="M185 125V70M185 70L168 45M185 70L202 45"/>
  <text x="185" y="165" text-anchor="middle" fill="currentColor" stroke="none">Gt</text>
  <!-- path -->
  <path d="M215 125H620" stroke-dasharray="8 6" marker-end="url(#lb-arrow)"/>
  <path d="M290 105q15-20 30 0M300 95q5-8 10 0" opacity=".55"/>
  <text x="415" y="108" text-anchor="middle" fill="currentColor" stroke="none">Free-space path loss Lp, and Lmisc</text>
  <text x="415" y="150" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">d, f</text>
  <!-- Rx antenna -->
  <path d="M650 125V70M650 70L633 45M650 70L667 45"/>
  <text x="650" y="165" text-anchor="middle" fill="currentColor" stroke="none">Gr</text>
  <path d="M672 125H715" marker-end="url(#lb-arrow)"/>
  <!-- receiver -->
  <rect x="720" y="90" width="155" height="70" rx="8"/>
  <text x="797" y="120" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">Receiver</text>
  <text x="797" y="142" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">noise kTB, NF</text>
  <!-- equation -->
  <text x="440" y="225" text-anchor="middle" fill="currentColor" stroke="none" font-size="17">Pr = Pt + Gt + Gr - Lp - Lmisc (dB)      SNR = Pr - kTB - NF (dB)</text>
  <text x="440" y="252" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">margin = SNR - required SNR</text>
</svg>
```

An [antenna's gain](https://en.wikipedia.org/wiki/Antenna_gain) is a measure of how much it concentrates power in a direction, relative to an isotropic radiator.[^wiki-gain] A directional antenna's gain holds only when it points at the other end. Omnidirectional antennas have gains of about 0 to 3 dB, and directional ones from about 5 dB to 60 dB.[^pysdr-link]

The product of transmit power and transmit antenna gain, less feed losses, is the effective isotropic radiated power (EIRP), the power an isotropic antenna would radiate to give the same signal in the main beam.[^pysdr-link]

Path loss is the largest term. In free space, with isotropic antennas, the ratio of transmitted to received power is the [free-space path loss](https://en.wikipedia.org/wiki/Free-space_path_loss) (FSPL):[^wiki-fspl]

$$\text{FSPL} = \left(\frac{4\pi d}{\lambda}\right)^2, \qquad \text{FSPL}_\text{dB} = 20\log_{10} d + 20\log_{10} f - 147.55$$

with $d$ in meters and $f$ in hertz.[^pysdr-link] Each doubling of the distance adds 6 dB, and so does each doubling of the frequency.[^mw101-fspl] Urban models such as Okumura–Hata replace this term with empirical formulas.[^pysdr-link] The remaining losses, from cables, connectors, the atmosphere, rain and imperfect antenna pointing, are lumped into $L_\text{misc}$, usually 1 to 3 dB.[^pysdr-link]

The received power, in dB units, is

$$P_r = P_t + G_t + G_r - L_p - L_\text{misc}$$

and SNR follows by subtracting the noise power. Where SNR is required to reach a value, such as 10 dB, the difference between the SNR and that value is the link margin, the allowance for losses the budget leaves out.[^wiki-link]

## Worked example: ADS-B

ADS-B is a broadcast from aircraft to ground stations that carries position and status. It is sent on 1,090 MHz with a bandwidth of about 2 MHz, from a transmitter of about 100 W (20 dBW) with a 3 dB antenna. The receiver's antenna is taken as 0 dB.[^pysdr-link] The distance (30 km), miscellaneous loss (6 dB) and system noise temperature (300 K) are illustrative assumptions.

The code computes the budget and its margin against a required SNR of 10 dB, then plots SNR against distance. The second curve adds an illustrative 25 dB of loss, as for an indoor receiver with a poorly matched antenna, which cuts the range by a factor of about 18.

```{code-cell} ipython3
k_dbw = 10 * np.log10(1.380649e-23)  # Boltzmann constant in dBW/K/Hz
pt, gt, gr, l_misc = 20, 3, 0, 6  # dBW, dB, dB, dB
f_hz, bw_hz, temp_k = 1090e6, 2e6, 300
snr_required = 10  # dB


def fspl_db(d_m, f):
    """Free-space path loss in dB for distance d_m in meters and frequency f in Hz."""
    return 20 * np.log10(d_m) + 20 * np.log10(f) - 147.55


noise_dbw = k_dbw + db(temp_k) + db(bw_hz)
pr_dbw = lambda d_m, extra=0: pt + gt + gr - fspl_db(d_m, f_hz) - l_misc - extra

d0 = 30e3
print(f"Path loss at 30 km: {fspl_db(d0, f_hz):.1f} dB")
print(f"Received power: {pr_dbw(d0):.1f} dBW = {pr_dbw(d0) + 30:.1f} dBm")
print(f"Noise power:    {noise_dbw:.1f} dBW = {noise_dbw + 30:.1f} dBm")
print(
    f"SNR: {pr_dbw(d0) - noise_dbw:.1f} dB, margin over {snr_required} dB: {pr_dbw(d0) - noise_dbw - snr_required:.1f} dB"
)

d = np.logspace(3, 6.5, 300)  # 1 km to about 3,000 km
fig = go.Figure()
for label, extra in (("Free space", 0), ("25 dB extra loss", 25)):
    snr = pr_dbw(d, extra) - noise_dbw
    fig.add_scatter(x=d / 1e3, y=snr, name=label)
    d_max = d[np.argmin(np.abs(snr - snr_required))] / 1e3
    print(f"{label}: SNR falls to {snr_required} dB at {d_max:.0f} km")
fig.add_hline(y=snr_required, line_dash="dash", annotation_text="Required SNR")
fig.update_xaxes(title_text="Distance (km)", type="log")
fig.update_yaxes(title_text="SNR (dB)")
fig.update_layout(height=320)
fig
```

| Term | Value |
| --- | --- |
| Transmit power $P_t$ | 20 dBW |
| Transmit antenna gain $G_t$ | 3 dB |
| Receive antenna gain $G_r$ | 0 dB |
| Path loss $L_p$ at 30 km | -122.7 dB |
| Miscellaneous loss $L_\text{misc}$ | -6 dB |
| **Received power $P_r$** | **-105.7 dBW** |
| Noise power $kTB$ at 300 K, 2 MHz | -140.8 dBW |
| **SNR** | **35.1 dB** |

The SNR of 35 dB is 25 dB over the required 10 dB. The table's noise power is the thermal floor; a receiver NF of 8 dB lowers the SNR by 8 dB, leaving a margin of about 17 dB. The free-space range at which the margin reaches zero is about 530 km. The figure is an idealization that omits terrain, the horizon and interference, which the margin covers.[^pysdr-link]

## Noise and link budgets in Nominal

Link data such as received power, SNR and packet errors is a time series that can be compared with the budget's prediction. [W-band radios](../rf-radio-field-test.md) analyses field-test telemetry from radios that dropped packets, and [Plane with an SDR](../flight-sdr.md) stores a flight's telemetry with IQ samples on one asset. For uncertainty in the measurements themselves, see [Measurement quality](../../measurement-quality.md), and for averaging noisy estimates, [Statistical analysis](../../statistical-analysis.md).

## Further reading

- [PySDR](https://pysdr.org), the textbook this series condenses: [Noise and Random Variables](https://pysdr.org/content/noise.html) and [Link Budgets](https://pysdr.org/content/link_budgets.html).
- Wikipedia: [Johnson–Nyquist noise](https://en.wikipedia.org/wiki/Johnson%E2%80%93Nyquist_noise), [Noise figure](https://en.wikipedia.org/wiki/Noise_figure), [Friis formulas for noise](https://en.wikipedia.org/wiki/Friis_formulas_for_noise), [Link budget](https://en.wikipedia.org/wiki/Link_budget), [Decibel](https://en.wikipedia.org/wiki/Decibel), [Low-noise amplifier](https://en.wikipedia.org/wiki/Low-noise_amplifier), [LNB](https://en.wikipedia.org/wiki/Low-noise_block_downconverter), [Spectrum analyzer](https://en.wikipedia.org/wiki/Spectrum_analyzer), [Antenna gain](https://en.wikipedia.org/wiki/Antenna_gain) and [Free-space path loss](https://en.wikipedia.org/wiki/Free-space_path_loss).
- Microwaves101: [Noise figure](https://www.microwaves101.com/encyclopedias/noise-figure), [Cascade analysis](https://www.microwaves101.com/encyclopedias/cascade-analysis), [Low noise amplifiers](https://www.microwaves101.com/encyclopedias/low-noise-amplifiers), [Decibels](https://www.microwaves101.com/encyclopedias/decibels), [Free space path loss](https://www.microwaves101.com/encyclopedias/free-space-path-loss), [Microwave link budget](https://www.microwaves101.com/encyclopedias/microwave-link-calculator) and [Antenna design](https://www.microwaves101.com/encyclopedias/antenna-design).
- [Cascaded noise figure](https://www.rfcafe.com/references/electrical/noise-figure.htm) on RF Cafe.
- [Smith chart](../smith-chart.md), on matching an antenna to a receiver, which affects the miscellaneous loss.
- [Digital modulation](digital-modulation.md), on the SNR each modulation needs.

## References

[^pysdr-noise]: Marc Lichtman, "Noise and Random Variables," in [PySDR: A Guide to SDR and DSP using Python](https://pysdr.org/content/noise.html): the sections on Gaussian noise, decibels, complex noise, AWGN and SNR. Licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Accessed 2026-12-07.

[^pysdr-link]: Marc Lichtman, "Link Budgets," in [PySDR](https://pysdr.org/content/link_budgets.html): the signal and noise power budgets, SNR and the ADS-B example. Licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Accessed 2026-12-07.

[^wiki-dbm]: [Decibel-milliwatt](https://en.wikipedia.org/wiki/DBm), Wikipedia: dBm is a power level relative to 1 mW. Accessed 2026-12-07.

[^wiki-jn]: [Johnson–Nyquist noise](https://en.wikipedia.org/wiki/Johnson%E2%80%93Nyquist_noise), Wikipedia: thermal noise power proportional to $k_B T \Delta f$, and a table of available noise power by bandwidth at 300 K, starting at -174 dBm in 1 Hz. Accessed 2026-12-07.

[^wiki-nf]: [Noise figure](https://en.wikipedia.org/wiki/Noise_figure), Wikipedia: the noise factor is the ratio of input SNR to output SNR, and the noise figure is its decibel value, referenced to a standard temperature, usually 290 K. Accessed 2026-12-07.

[^mw101-nf]: [Noise figure](https://www.microwaves101.com/encyclopedias/noise-figure), Microwaves101: the noise factor is the ratio of the input to the output signal-to-noise ratio, which always worsens through a device, and SNR is how far a signal "pokes through" the noise floor on a spectrum analyzer display. Accessed 2026-12-07.

[^rfcafe-nf]: [Cascaded noise figure and noise temperature](https://www.rfcafe.com/references/electrical/noise-figure.htm), RF Cafe: noise figure is not a power level and never has units of dBm. Accessed 2026-12-07.

[^rfcafe-cascade]: Same RF Cafe page: cascaded noise figure is affected most by the components closest to the input, when the cascade has positive gain. Accessed 2026-12-07.

[^wiki-friis]: [Friis formulas for noise](https://en.wikipedia.org/wiki/Friis_formulas_for_noise), Wikipedia: the formula for the noise factor of a multistage amplifier, and the consequence that the noise figure of a receiver is primarily set by its first amplifying stage. Accessed 2026-12-07.

[^wiki-link]: [Link budget](https://en.wikipedia.org/wiki/Link_budget), Wikipedia: an accounting of all the power gains and losses a signal experiences from transmitter to receiver, a design aid for ensuring an adequate signal-to-noise ratio, with a link margin as the allowance. Accessed 2026-12-07.

[^wiki-sa]: [Spectrum analyzer](https://en.wikipedia.org/wiki/Spectrum_analyzer), Wikipedia: an instrument that measures the magnitude of an input signal versus frequency, primarily to measure the power of the spectrum of signals. Accessed 2026-12-07.

[^wiki-lnb]: [Low-noise block downconverter](https://en.wikipedia.org/wiki/Low-noise_block_downconverter), Wikipedia: the receiving device on satellite dishes, combining a low-noise amplifier, mixer, local oscillator and IF amplifier as the satellite receiver's RF front end. Accessed 2026-12-07.

[^wiki-gain]: [Antenna gain](https://en.wikipedia.org/wiki/Antenna_gain), Wikipedia: gain compares an antenna's power density in a direction with that of an isotropic antenna radiating the same total power. Accessed 2026-12-07.

[^mw101-db]: [Decibels](https://www.microwaves101.com/encyclopedias/decibels), Microwaves101: the decibel as a logarithmic ratio, and dBm and dBW as decibels referenced to 1 mW and 1 W. Accessed 2026-12-07.

[^mw101-lna]: [Low noise amplifiers](https://www.microwaves101.com/encyclopedias/low-noise-amplifiers), Microwaves101: an LNA's primary characteristic is its noise figure, and it sits right after the antenna in a receiver. Accessed 2026-12-07.

[^mw101-cascade]: [Cascade analysis](https://www.microwaves101.com/encyclopedias/cascade-analysis), Microwaves101: the noise figure of a cascade follows the Friis equations. Accessed 2026-12-07.

[^mw101-link]: [Microwave link budget](https://www.microwaves101.com/encyclopedias/microwave-link-calculator), Microwaves101: the maximum link distance depends on antenna gain, frequency band and capacity. Accessed 2026-12-07.

[^mw101-fspl]: [Free space path loss](https://www.microwaves101.com/encyclopedias/free-space-path-loss), Microwaves101: a rule of thumb of 22 dB for the first wavelength plus 20 log of the number of wavelengths. Accessed 2026-12-07.

[^wiki-fspl]: [Free-space path loss](https://en.wikipedia.org/wiki/Free-space_path_loss), Wikipedia: $\text{FSPL} = (4\pi d/\lambda)^2$ for isotropic antennas. Accessed 2026-12-07.
