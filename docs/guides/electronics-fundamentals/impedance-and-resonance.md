# Impedance, resonance and filters

{.lead}
Impedance is a component's opposition to alternating current, in ohms, including its phase shift. It explains why a capacitor and an inductor can resonate at one frequency, and how a resistor and a capacitor can pass low frequencies and block high ones.

## Impedance

Resistance, reactance and impedance are all measured in ohms. A resistor's voltage is in phase with its current. A capacitor or an inductor has reactance, and its voltage is 90° out of phase with its current. Impedance, written $Z$, covers both. It is the opposition of any component or circuit, and its phase shift lies between 0° and 90°.[^ac5-review]

Capacitive reactance falls as frequency rises: $X_C = 1/(2\pi f C)$.[^ac4-xc] Inductive reactance rises with frequency.[^ac4-xl]

Impedances add in series and combine like resistances in parallel, and Ohm's law and Kirchhoff's laws still hold. You work with complex numbers instead of plain ones, so each value carries a phase.[^ac5-review] An inductor's reactance counts as positive and a capacitor's as negative, so in series they partly cancel.[^ac5-series] Resistance and reactance are 90° apart, so a resistor and a capacitor in series have a total impedance of $\sqrt{R^2 + X_C^2}$.[^ac5-series]

## Resonance

An inductor and a capacitor connected together exchange energy at one natural frequency, which depends only on their values: $f_0 = 1/(2\pi\sqrt{LC})$. The circuit resonates when the source runs at that frequency. At $f_0$ the two reactances are equal.[^ac6-tank]

The reactances cancel at $f_0$, but the effect on the circuit depends on the wiring:

- **Series LC**: the impedance is at its minimum, so the current peaks. The circuit looks purely resistive. Below $f_0$ it looks capacitive, and above it looks inductive.[^ac6-series]
- **Parallel LC (a tank circuit)**: the impedance is at its maximum, so the source supplies almost no current. Below $f_0$ it looks inductive, and above it looks capacitive.[^ac6-parallel]

In a series circuit, adding resistance does not move $f_0$. In most other arrangements it shifts the peak.[^ac6-shift]

## Q and bandwidth

The quality factor $Q = X/R$ compares the energy a circuit stores with the energy its resistance dissipates. At resonance in a series circuit, the voltage across the inductor or the capacitor is $Q$ times the source voltage.[^ac6-q] The bandwidth is the range between the two frequencies where the response falls to 70.7% of its peak, the half-power points. It equals $f_0/Q$. A high $Q$ means a narrow peak.[^ac6-bw]

For example, take a series circuit with $L$ = 100 mH, $C$ = 10 µF and $R$ = 10 Ω. Then $f_0$ is 159 Hz. At that frequency $X_L = 2\pi f_0 L$ = 100 Ω, so $Q$ = 100 Ω / 10 Ω = 10. The bandwidth is 159 Hz / 10 = 15.9 Hz, and a 1 V source puts 10 V across the inductor. Raising $R$ to 50 Ω lowers $Q$ to 2 and widens the peak to about 80 Hz.

```{figure} figures/impedance-and-resonance-series-resonance.svg
:class: fig-dark
:alt: Current against frequency for two series RLC circuits. Both peak at 159 hertz. The Q of 10 curve is narrow and the Q of 2 curve is wide, with arrows between the 70.7 percent points.
:width: 80%

Current in a series circuit with $L$ = 100 mH and $C$ = 10 µF. The arrows mark each bandwidth.
```

```{figure} figures/impedance-and-resonance-series-resonance-light.svg
:class: fig-light
:alt: Current against frequency for two series RLC circuits. Both peak at 159 hertz. The Q of 10 curve is narrow and the Q of 2 curve is wide, with arrows between the 70.7 percent points.
:width: 80%

Current in a series circuit with $L$ = 100 mH and $C$ = 10 µF. The arrows mark each bandwidth.
```

## Filters

A filter is a circuit that separates some frequencies from others in a mixed signal. A Bode plot graphs its amplitude or phase against frequency.[^ac8-what] The four basic kinds are:

- **Low-pass**: passes low frequencies and blocks high ones.[^ac8-lp]
- **High-pass**: the opposite.[^ac8-hp]
- **Band-pass**: passes one band. You can build it from a low-pass and a high-pass filter in series.[^ac8-bp]
- **Band-stop** (notch): blocks one band. You can build it from a low-pass and a high-pass filter in parallel.[^ac8-bs]

Series or parallel LC circuits also make band-pass and band-stop filters, because of their resonance.[^ac8-res]

A filter's cutoff frequency is where its output falls to 70.7% of its input. In a resistor-and-capacitor low-pass filter, that is where $X_C$ equals $R$, and $f_c = 1/(2\pi R C)$.[^ac8-lp] The same formula gives a capacitor-and-resistor high-pass filter's cutoff.[^ac8-hp] Capacitors are the usual choice over inductors because they are closer to purely reactive.[^ac8-lp]

## Example: an RC low-pass filter

A 1 kΩ resistor in series with a 100 nF capacitor, with the output taken across the capacitor, has $f_c = 1/(2\pi \times 1000 \times 100 \times 10^{-9})$ = 1.59 kHz.

```{figure} figures/impedance-and-resonance-rc-lowpass.svg
:class: fig-dark
:alt: A source drives a 1 kilohm resistor in series. A 100 nanofarad capacitor connects the far end of the resistor to ground. The output is taken across the capacitor.
:width: 70%

An RC low-pass filter.
```

```{figure} figures/impedance-and-resonance-rc-lowpass-light.svg
:class: fig-light
:alt: A source drives a 1 kilohm resistor in series. A 100 nanofarad capacitor connects the far end of the resistor to ground. The output is taken across the capacitor.
:width: 70%

An RC low-pass filter.
```

The output-to-input ratio at any frequency is $X_C / \sqrt{R^2 + X_C^2}$, from the series impedance above:

| Frequency | $X_C$ | Output / input |
|:---|---:|---:|
| 159 Hz | 10,000 Ω | 99.5% |
| 1.59 kHz | 1,000 Ω | 70.7% |
| 10 kHz | 159 Ω | 15.7% |

```{figure} figures/impedance-and-resonance-lowpass-response.svg
:class: fig-dark
:alt: The output-to-input voltage ratio of the RC low-pass filter against frequency on a log axis. It is near 100 percent at 159 hertz, 70.7 percent at the 1.59 kilohertz cutoff, and 15.7 percent at 10 kilohertz.
:width: 80%

The filter's response. The cutoff is where the output is 70.7% of the input.
```

```{figure} figures/impedance-and-resonance-lowpass-response-light.svg
:class: fig-light
:alt: The output-to-input voltage ratio of the RC low-pass filter against frequency on a log axis. It is near 100 percent at 159 hertz, 70.7 percent at the 1.59 kilohertz cutoff, and 15.7 percent at 10 kilohertz.
:width: 80%

The filter's response. The cutoff is where the output is 70.7% of the input.
```

These numbers assume nothing is connected to the output. A load resistance shifts the response, so include it when you calculate a real filter's cutoff.[^ac8-lp] [Introduction to measurement](../introduction-to-measurement.md) uses a low-pass filter ahead of an analog-to-digital converter.

## Further reading

- [Chapter 5, Reactance and impedance: R, L and C](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_5.html)
- [Chapter 6, Resonance](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_6.html)
- [Chapter 8, Filters](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_8.html)
- [AC circuits and phasors](ac-circuits-and-phasors.md) and [Capacitors and inductors](capacitors-and-inductors.md), earlier pages in this section
- [Introduction to frequency domain](../frequency-domain.md), for how signals split into frequencies

## References

[^ac5-review]: Kuphaldt, [Volume II, chapter 5, "Review of R, X, and Z"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_5.html). Retrieved 2026-12-12.
[^ac5-series]: Kuphaldt, [Volume II, chapter 5, "Series R, L, and C"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_5.html). Retrieved 2026-12-12.
[^ac4-xc]: Kuphaldt, [Volume II, chapter 4, "AC capacitor circuits"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_4.html). Retrieved 2026-12-12.
[^ac4-xl]: Kuphaldt, [Volume II, chapter 4](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_4.html), which contrasts capacitive reactance with inductive reactance. Retrieved 2026-12-12.
[^ac6-tank]: Kuphaldt, [Volume II, chapter 6, "An electric pendulum" and "Simple parallel (tank circuit) resonance"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_6.html). Retrieved 2026-12-12.
[^ac6-series]: Kuphaldt, [Volume II, chapter 6, "Series resonant circuits"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_6.html). Retrieved 2026-12-12.
[^ac6-parallel]: Kuphaldt, [Volume II, chapter 6, "Parallel resonant circuits"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_6.html). Retrieved 2026-12-12.
[^ac6-shift]: Kuphaldt, [Volume II, chapter 6, "Resonance in series-parallel circuits"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_6.html). Retrieved 2026-12-12.
[^ac6-q]: Kuphaldt, [Volume II, chapter 6, "Q and bandwidth of a resonant circuit"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_6.html). Retrieved 2026-12-12.
[^ac6-bw]: Kuphaldt, [Volume II, chapter 6, "Series resonant circuits"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_6.html), which defines bandwidth between the 70.7% points. Retrieved 2026-12-12.
[^ac8-what]: Kuphaldt, [Volume II, chapter 8, "What is a filter?"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_8.html). Retrieved 2026-12-12.
[^ac8-lp]: Kuphaldt, [Volume II, chapter 8, "Low-pass filters"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_8.html). Retrieved 2026-12-12.
[^ac8-hp]: Kuphaldt, [Volume II, chapter 8, "High-pass filters"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_8.html). Retrieved 2026-12-12.
[^ac8-bp]: Kuphaldt, [Volume II, chapter 8, "Band-pass filters"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_8.html). Retrieved 2026-12-12.
[^ac8-bs]: Kuphaldt, [Volume II, chapter 8, "Band-stop filters"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_8.html). Retrieved 2026-12-12.
[^ac8-res]: Kuphaldt, [Volume II, chapter 8, "Resonant filters"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_8.html). Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Electric Circuits](https://ibiblio.org/kuphaldt/electricCircuits/index.htm), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
