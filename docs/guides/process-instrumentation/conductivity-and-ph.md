# Conductivity and pH measurement

{.lead}
Conductivity and pH both infer what is dissolved in a liquid from an electrical signal. Conductivity reports the total ion content. pH reports hydrogen ion activity, as a voltage across a glass membrane.

## Conductivity measures ions in total

Ions carry current through a liquid, so a liquid conducts better the more ions it holds per unit volume.[^cond-ions] Conductivity doesn't say which ions are present. It's useful where any dissolved ion is unwanted, such as in ultra-pure water, or where one ion dominates, such as salt in brine.[^cond-ions]

The relationship between conductivity and concentration is often not linear, and its slope can even change sign over a wide range. A conductivity reading therefore works for concentration only over a limited range.[^cond-nonlinear]

A cell with two plates measures conductance $G$, which depends on the plate area $A$ and spacing $d$ as well as on the liquid. Manufacturers fold the geometry into one cell constant, $\theta = d/A$, in cm⁻¹. Conductivity is then $k = G\theta$, in S/cm.[^cond-cell] For a four-electrode cell, $G = I/V$, so $k = I\theta/V$. As an example, 1 mA through a cell with $\theta = 1.0$ cm⁻¹ that reads 2.0 V gives $k = 0.5$ mS/cm.

## Choosing a conductivity cell

A two-electrode cell passes the measuring current through the same electrodes that touch the liquid. Minerals and metals deposit on them and insulate them, and the instrument then reads the liquid as less conductive than it is. Exciting the cell with AC reduces this but doesn't remove it.[^cond-two]

A four-electrode cell separates the roles. A current source drives the outer pair. A voltmeter with a very high input impedance reads the voltage across the liquid between the inner pair, which carry almost no current. Fouling on the outer pair only makes the current source work harder. It doesn't change the voltage the inner pair sees. A second voltmeter across the outer pair gives a fouling indicator for planned cleaning.[^cond-four]

```{figure} figures/conductivity-and-ph-cell.svg
:figclass: fig-dark
:alt: A tank of sample liquid with four electrodes. A current source drives the two outer electrodes and a voltmeter reads the two inner ones.
:width: 70%

A four-electrode conductivity cell. The outer electrodes carry the current. The inner electrodes sense the voltage.
```

```{figure} figures/conductivity-and-ph-cell-light.svg
:figclass: fig-light
:alt: A tank of sample liquid with four electrodes. A current source drives the two outer electrodes and a voltmeter reads the two inner ones.
:width: 70%

A four-electrode conductivity cell. The outer electrodes carry the current. The inner electrodes sense the voltage.
```

An electrodeless cell uses two toroidal coils. One induces a current in the liquid, and the other senses it. No metal touches the liquid, so fouling barely affects it, and the output rises with conductivity. It isn't sensitive enough for high-purity water, such as boiler feedwater or ultra-pure water.[^cond-toroid]

## How a pH electrode makes a voltage

A pH electrode has a bulb of special glass that passes hydrogen ions. Inside the bulb is a buffer at 7 pH. When the process liquid has a different hydrogen ion activity, a Nernst voltage develops across the glass:[^ph-nernst]

$$V = \frac{2.303\,R\,T}{n\,F}\,(7 - \mathrm{pH})$$

Here $R$ is the gas constant, $T$ is the absolute temperature, $F$ is the Faraday constant, and $n = 1$ for hydrogen ions. At 25 °C the slope is about 59.2 mV per pH unit. The voltage is zero at 7 pH and changes sign above it. A decade change in hydrogen ion activity moves the voltage by one slope's worth, so pH 4 and pH 10 give about +178 mV and −178 mV.[^ph-table]

A voltage needs two terminals, so the glass electrode is paired with a reference electrode. The reference electrode connects to the process liquid through a porous junction. Most industrial probes combine both in one body.[^ph-reference]

```{figure} figures/conductivity-and-ph-electrode.svg
:figclass: fig-dark
:alt: A glass bulb of 7 pH buffer with a silver wire inside a body filled with potassium chloride, which holds a second silver wire and a porous junction to the process liquid.
:width: 65%

A combination pH electrode in cross section.
```

```{figure} figures/conductivity-and-ph-electrode-light.svg
:figclass: fig-light
:alt: A glass bulb of 7 pH buffer with a silver wire inside a body filled with potassium chloride, which holds a second silver wire and a porous junction to the process liquid.
:width: 65%

A combination pH electrode in cross section.
```

The glass works only while it is hydrated, so it has to be kept wet. Hydration also wears the glass away, so a probe ages whether it sits in a process or on a shelf.[^ph-wet] Sodium ions at high concentration also produce a voltage across the glass. This sodium error shows up mainly at high pH.[^ph-sodium]

## Temperature changes the slope

The slope is the only part of the equation that depends on temperature. At 70 °C it is about 68.1 mV per pH unit, not 59.2.[^ph-temp] A pH instrument must know the liquid temperature to convert millivolts to pH, so many probes include an {gloss}`RTD` and many instruments have an RTD input.[^ph-rtd] [Temperature measurement](temperature-measurement.md) covers the sensor.

A reading of +100 mV between the glass and reference electrodes converts as follows:

- At 25 °C: pH = 7 − 100 / 59.2 = 5.31.
- At 70 °C: pH = 7 − 100 / 68.1 = 5.53.

An instrument that assumed 25 °C for a liquid at 70 °C would be off by 0.22 pH.

```{figure} figures/conductivity-and-ph-probe-voltage.svg
:figclass: fig-dark
:alt: Two straight lines cross 0 mV at 7 pH. The 25 degree line falls 59.2 mV per pH. The 70 degree line falls 68.1 mV per pH. A 100 mV reading marks pH 5.31 on one line and pH 5.53 on the other.
:width: 70%

Electrode voltage against pH. The slope grows with temperature.
```

```{figure} figures/conductivity-and-ph-probe-voltage-light.svg
:figclass: fig-light
:alt: Two straight lines cross 0 mV at 7 pH. The 25 degree line falls 59.2 mV per pH. The 70 degree line falls 68.1 mV per pH. A 100 mV reading marks pH 5.31 on one line and pH 5.53 on the other.
:width: 70%

Electrode voltage against pH. The slope grows with temperature.
```

## The glass is a very high resistance

Glass insulates, so a glass electrode has a resistance of hundreds of megohms. The instrument's input impedance must be orders of magnitude higher, or it loads the probe and doesn't register its voltage accurately.[^ph-impedance]

The cable adds a second problem. Its capacitance and the electrode resistance form an RC delay. With 700 MΩ and 30 ft of RG-58U coaxial cable at 28.5 pF/ft, the time constant is $700\times10^{6}\ \Omega \times 855\ \mathrm{pF} \approx 0.6$ s, and the reading takes about 3 s to settle after a step. A short cable limits the delay, and a unity-gain preamplifier near the probe lowers the output impedance and makes the delay negligible.[^ph-cable]

## Calibration and care

A pH instrument calibrates against two buffers of known pH. The two points define the line from probe voltage to pH. The buffers are chosen to bracket the expected process range, and the usual values are 4, 7 and 10.[^ph-cal] [Measurement quality](../measurement-quality.md) covers how {gloss}`calibration` fits into an error budget.

Most instruments display the slope after calibration. The source's example uses 4.02 pH at 172 mV and 10.06 pH at −165 mV. That gives a slope of 337 / 6.04 = 55.8 mV per pH, about 94% of the 25 °C value. A glass electrode loses output with age, so a low slope can mean the probe needs replacing.[^ph-slope]

Fouled probes are cleaned with a solution matched to the deposit, such as a surfactant for oils and an acid solution for minerals. The glass is never wiped with an abrasive or a towel, and the probe is rinsed with deionized water afterwards.[^ph-clean]

## Further reading

- Kuphaldt, [*Lessons In Industrial Instrumentation*](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), chapter 23, sections 23.1 and 23.2. The chapter continues with chromatography and optical analyzers.
- [Temperature measurement](temperature-measurement.md), for the RTD that compensates the pH slope.
- [Sensors and instrumentation](../sensors-and-instrumentation.md), for sending an analyzer's output into a DAQ over a 4–20 mA loop.

## References

[^cond-ions]: Tony R. Kuphaldt, [*Lessons In Industrial Instrumentation*](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), version 2.33 (development), 9 October 2024, chapter 23, section 23.1 "Conductivity measurement," and 23.1.1 "Dissociation and ionization in aqueous solutions." Retrieved 2026-12-12.
[^cond-nonlinear]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.1.1, footnote 4. Retrieved 2026-12-12.
[^cond-cell]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.1.2 "Two-electrode conductivity probes," which gives $G = kA/d$, the cell constant $\theta = d/A$ and $k = G\theta$, and section 23.1.3, which gives $k = I\theta/V$. The 0.5 mS/cm example is arithmetic from that formula. Retrieved 2026-12-12.
[^cond-two]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.1.2 "Two-electrode conductivity probes." Retrieved 2026-12-12.
[^cond-four]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.1.3 "Four-electrode conductivity probes." Retrieved 2026-12-12.
[^cond-toroid]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.1.4 "Electrodeless conductivity probes." Retrieved 2026-12-12.
[^ph-nernst]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.2.2 "Potentiometric pH measurement." Retrieved 2026-12-12.
[^ph-table]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.2.2, the table of hydrogen ion activity, pH and probe voltage at 25 °C. The source gives 59.17 mV per pH from rounded constants. Retrieved 2026-12-12.
[^ph-reference]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.2.2, on the reference electrode and the combination electrode. Retrieved 2026-12-12.
[^ph-wet]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.2.2, on keeping the glass hydrated and the limited life of glass electrodes. Retrieved 2026-12-12.
[^ph-sodium]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.2.2, footnote 13. Retrieved 2026-12-12.
[^ph-temp]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.2.2, on the temperature dependence of the Nernst slope, which gives 68.11 mV per pH unit at 70 °C. Retrieved 2026-12-12.
[^ph-rtd]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.2.2, on RTD inputs and built-in RTDs. Retrieved 2026-12-12.
[^ph-impedance]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.2.2, on probe impedance and instrument input impedance. Retrieved 2026-12-12.
[^ph-cable]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.2.2, on cable capacitance, the 0.599 s time constant and the preamplifier. Retrieved 2026-12-12.
[^ph-cal]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.2.2, on two-point calibration and choosing buffers. Retrieved 2026-12-12.
[^ph-slope]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.2.2, on the calibrated slope. The 55.8 mV per pH figure is in the source's graph. The 94% is arithmetic from that slope and 59.2 mV per pH. Retrieved 2026-12-12.
[^ph-clean]: Kuphaldt, *Lessons In Industrial Instrumentation*, section 23.2.2, on probe care and cleaning. Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/index.html), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
