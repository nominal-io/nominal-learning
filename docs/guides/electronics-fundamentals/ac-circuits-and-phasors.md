# AC circuits and phasors

{.lead}
Alternating current reverses direction many times a second. You describe it with a frequency and an amplitude, and you treat capacitors and inductors as opposition to current that depends on frequency.

## Frequency and period

An AC voltage reverses polarity, and an AC current reverses direction, in a repeating pattern. The pattern is a waveform, and a sine wave is the one that rotating generators produce.[^ac1] One repetition is a cycle. The period $T$ is the time one cycle takes. The frequency $f$ is the number of cycles per second, in hertz (Hz), and it is the reciprocal of the period: $f = 1/T$.[^ac1]

A 60 Hz supply has a period of 1/60 s, or 16.67 ms. [Introduction to frequency domain](../frequency-domain.md) shows how to read the frequencies in a recorded signal.

## Amplitude: peak, peak-to-peak and RMS

You can state the size of a sine wave in three ways:

- **Peak** is the largest value from zero.
- **Peak-to-peak** is the distance between the highest and lowest points.
- **RMS** is the value of a DC source that heats a resistor as much as the wave does.[^ac1]

```{figure} figures/ac-circuits-and-phasors-measures.svg
:class: fig-dark
:alt: One cycle of a sine wave, marked with its peak, peak-to-peak value, RMS value and period.
:width: 80%

Peak, peak-to-peak, RMS and period of one sine wave cycle.
```

```{figure} figures/ac-circuits-and-phasors-measures-light.svg
:class: fig-light
:alt: One cycle of a sine wave, marked with its peak, peak-to-peak value, RMS value and period.
:width: 80%

Peak, peak-to-peak, RMS and period of one sine wave cycle.
```

For a sine wave, RMS is 0.707 times the peak, and peak-to-peak is twice the peak.[^ac1] A nominal 120 V supply is an RMS value. Its peak is 120 × 1.414 = 169.7 V, and its peak-to-peak value is 339.4 V.

Those ratios hold only for a pure sine wave. A square or distorted wave has different ratios, and a meter calibrated for sine waves reads it wrongly. Use a true-RMS meter for other shapes.[^ac1] [Introduction to measurement](../introduction-to-measurement.md) covers how an instrument samples a signal.

## Phase

Two waves of the same frequency can be out of step. The offset between them is the phase shift, in degrees of one cycle, and the wave that reaches its peak first leads the other.[^ac1] In a resistor, voltage and current peak together. In an inductor, the current peaks 90° after the voltage, so it lags. In a capacitor, the current peaks 90° before the voltage, so it leads.[^ac3][^ac4]

```{figure} figures/ac-circuits-and-phasors-phase.svg
:class: fig-dark
:alt: Voltage and current sine waves of the same frequency. The current peaks a quarter cycle, 90 degrees, after the voltage.
:width: 80%

Current lags voltage by 90° in an inductor.
```

```{figure} figures/ac-circuits-and-phasors-phase-light.svg
:class: fig-light
:alt: Voltage and current sine waves of the same frequency. The current peaks a quarter cycle, 90 degrees, after the voltage.
:width: 80%

Current lags voltage by 90° in an inductor.
```

## Reactance

An inductor or a capacitor opposes AC current in a way that depends on frequency. This opposition is reactance, written $X$ and measured in ohms.[^ac3][^ac4]

- Inductive reactance rises with frequency: $X_L = 2\pi f L$, with $L$ in henries.[^ac3]
- Capacitive reactance falls with frequency: $X_C = 1/(2\pi f C)$, with $C$ in farads.[^ac4]

Reactance relates RMS voltage to RMS current the way resistance does, so $I = V / X$. At 60 Hz with a 120 V RMS source:

| Part | Reactance | Current | Phase of current |
|---|---:|---:|---|
| 100 mH inductor | 37.70 Ω | 3.18 A | lags 90° |
| 100 µF capacitor | 26.53 Ω | 4.52 A | leads 90° |

At 600 Hz the inductor's reactance is ten times larger, 376.99 Ω, and the capacitor's is ten times smaller, 2.65 Ω.

## Complex numbers and phasors

Reactance has a 90° phase shift that resistance lacks, so one number can't hold both. A complex number can. You write it as a real part plus an imaginary part, with $j$ marking the imaginary part, $j = \sqrt{-1}$.[^ac2] The same number in polar form is a magnitude and an angle. A quantity written this way, with a magnitude and a phase angle, is a phasor. Convert between the forms with the right triangle that the two parts make:[^ac2]

- Magnitude: $\sqrt{a^2 + b^2}$ for $a + jb$.
- Angle: $\arctan(b / a)$.

Resistance is a real number with an angle of 0°. Inductive reactance is $+jX_L$, with an angle of +90°. Capacitive reactance is $-jX_C$, with an angle of −90°.[^ac3][^ac4] The sum of resistance and reactance is the impedance $Z$, and Ohm's law becomes $I = V / Z$.[^ac3]

As an example, take a 5 Ω resistor in series with a 10 mH inductor at 60 Hz. The reactance is $X_L = 2\pi \times 60 \times 0.010 = 3.77$ Ω, so:

$Z = 5 + j3.77\ \Omega = 6.26\ \Omega \angle 37.0°$

```{figure} figures/ac-circuits-and-phasors-impedance.svg
:class: fig-dark
:alt: A right triangle on the complex plane. The resistance of 5 ohms runs along the real axis, the inductive reactance of 3.77 ohms runs up the imaginary axis, and the impedance of 6.26 ohms is the hypotenuse at 37 degrees.
:width: 70%

The impedance of a 5 Ω resistor in series with a 10 mH inductor at 60 Hz.
```

```{figure} figures/ac-circuits-and-phasors-impedance-light.svg
:class: fig-light
:alt: A right triangle on the complex plane. The resistance of 5 ohms runs along the real axis, the inductive reactance of 3.77 ohms runs up the imaginary axis, and the impedance of 6.26 ohms is the hypotenuse at 37 degrees.
:width: 70%

The impedance of a 5 Ω resistor in series with a 10 mH inductor at 60 Hz.
```

A 10 V RMS source gives $I = 10 / 6.26 = 1.60$ A. The current lags the voltage by 37.0°, which is between the 0° of a resistor and the 90° of an inductor.[^ac3]

## Further reading

- Kuphaldt, [Basic AC theory](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_1.html), [Complex numbers](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_2.html), [Reactance and impedance, inductive](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_3.html) and [capacitive](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_4.html).
- [Impedance and resonance](impedance-and-resonance.md) combines resistance, inductance and capacitance in one circuit.
- [Capacitors and inductors](capacitors-and-inductors.md) covers how they store energy.

## References

[^ac1]: Tony R. Kuphaldt, ["Basic AC theory"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_1.html), *Lessons In Electric Circuits*, Volume II, chapter 1. Retrieved 2026-12-12.
[^ac2]: Tony R. Kuphaldt, ["Complex numbers"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_2.html), *Lessons In Electric Circuits*, Volume II, chapter 2. Retrieved 2026-12-12.
[^ac3]: Tony R. Kuphaldt, ["Reactance and impedance, inductive"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_3.html), *Lessons In Electric Circuits*, Volume II, chapter 3. Retrieved 2026-12-12.
[^ac4]: Tony R. Kuphaldt, ["Reactance and impedance, capacitive"](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_4.html), *Lessons In Electric Circuits*, Volume II, chapter 4. Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Electric Circuits](https://ibiblio.org/kuphaldt/electricCircuits/index.htm), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
