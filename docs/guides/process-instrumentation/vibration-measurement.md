# Vibration measurement

{.lead}
A machine's vibration is measured as displacement, velocity or acceleration. Sensors on the shaft or the frame feed monitoring hardware that raises alarms and trips the machine.

Vibration monitoring protects the machine, not the process it serves. A compressor's vibration says little about the gas it moves, but excessive vibration can destroy the compressor, so protection equipment shuts it down automatically. Instrument technicians often configure and maintain that equipment and its sensors.[^sinus]

## Displacement, velocity and acceleration

A shaft with an off-center mass moves toward and away from a nearby displacement sensor in a sinusoidal pattern. Its displacement is $x = D \cos \omega t + b$, where $D$ is the peak displacement, $\omega$ is the angular velocity in radians per second, and $b$ is the bias gap with no vibration. Differentiating once gives the velocity, $v = -\omega D \sin \omega t$. Differentiating again gives the acceleration, $a = -\omega^2 D \cos \omega t$.[^sinus]

The three quantities have peak values $D$, $\omega D$ and $\omega^2 D$. For a given displacement, velocity rises in proportion to speed and acceleration rises with its square. Force on the part is mass times acceleration, so doubling the speed quadruples the force, even if the displacement stays the same.[^sinus]

```{figure} figures/vibration-measurement-phase.svg
:figclass: fig-dark
:alt: Three stacked sine-shaped traces over two cycles: displacement, velocity and acceleration. Each trace leads the one above it by a quarter cycle.
:width: 70%

Each trace leads the one above it by a quarter cycle. Acceleration is the mirror image of displacement. The peaks are drawn at equal height. In a real machine, $\omega D$ and $\omega^2 D$ differ in size from $D$.
```

```{figure} figures/vibration-measurement-phase-light.svg
:figclass: fig-light
:alt: Three stacked sine-shaped traces over two cycles: displacement, velocity and acceleration. Each trace leads the one above it by a quarter cycle.
:width: 70%

Each trace leads the one above it by a quarter cycle. Acceleration is the mirror image of displacement. The peaks are drawn at equal height. In a real machine, $\omega D$ and $\omega^2 D$ differ in size from $D$.
```

In the United States, displacement is customarily in mils (0.001 inch) and velocity in inches per second. Acceleration is usually in G, a multiple of Earth's gravitational acceleration, which is about 386 inches per second squared.[^sinus]

### Example: 3 mils at two speeds

A shaft vibrates with a peak displacement of 3 mils (0.003 inch) at 3,600 RPM. That is 60 Hz, so $\omega = 2\pi \times 60 = 376.99$ rad/s. The peak velocity is $\omega D = 1.131$ in/s. The peak acceleration is $\omega^2 D = 426.4$ in/s², which is $426.4 / 386 = 1.10$ G. Doubling the speed at the same displacement doubles the peak velocity and quadruples the peak acceleration:

| Speed (RPM) | Frequency (Hz) | Peak velocity (in/s) | Peak acceleration (in/s²) | Peak acceleration (G) |
|---:|---:|---:|---:|---:|
| 3,600 | 60 | 1.131 | 426.4 | 1.10 |
| 7,200 | 120 | 2.262 | 1,705.5 | 4.42 |

On a 500 lb rotating part, 1.10 G is a force of about 552 lb. At twice the speed, it is about 2,209 lb.[^sinus]

## Non-sinusoidal vibration and harmonics

Machine vibration is periodic but rarely a pure sinusoid. Any periodic waveform equals a sum of sinusoids at integer multiples of its fundamental frequency, called {gloss}`harmonics <harmonic>`. A fast Fourier transform (FFT) of a sampled waveform gives each harmonic's amplitude and frequency, and sometimes its phase. Machine vibration analysts label the harmonics 1X, 2X and 3X.[^nonsinus] [Introduction to frequency domain](../frequency-domain.md) covers {gloss}`spectra <spectrum>`, and its section on rotating machinery covers {gloss}`orders <order>`.

Harmonics also guide balancing. A mass placed opposite an unbalance, with the right size and exactly 180° out of phase, cancels that harmonic. A weight on a crankshaft produces only a first-order vibration, so an inline four-cylinder engine needs balance shafts at twice crankshaft speed to cancel its second harmonic.[^nonsinus]

A spectrum alone doesn't show whether a machine is healthy, because some machines have rich spectra when normal. Spectra recorded from a new machine at each measuring point serve as a baseline for later spectra. Changed amplitudes or new harmonics can point to a specific problem, though interpreting them takes expertise.[^nonsinus]

## Vibration sensors and eddy current probes

Vibration sensors come in three types: displacement, velocity and acceleration. A displacement probe threads into the machine frame just above a rotating shaft and measures the gap to the shaft. Velocity and acceleration sensors measure the motion of the part they are mounted on, which is usually the frame, because a sensor on the rotating part would need a wireless link.[^ch24-sensors]

An eddy current probe is a coil driven at high frequency. Its magnetic field induces eddy currents in the shaft, and the closer the shaft, the more the coil's oscillator is loaded. A module called a proximitor powers the coil through a coaxial cable and outputs a DC voltage that tracks the gap, with 200 mV per mil as the standard calibration. With no vibration, the output is a constant voltage. A vibration appears as a waveform at the vibration frequency on top of that bias.[^ch24-sensors]

```{figure} figures/vibration-measurement-proximitor.svg
:figclass: fig-dark
:alt: A coil probe near a shaft induces eddy currents in it. A coaxial cable connects the probe to a proximitor powered by 24 volts DC, which outputs a DC bias with the vibration waveform on top, at 200 millivolts per mil.
:width: 70%

The proximitor converts the probe-to-shaft gap into a voltage.
```

```{figure} figures/vibration-measurement-proximitor-light.svg
:figclass: fig-light
:alt: A coil probe near a shaft induces eddy currents in it. A coaxial cable connects the probe to a proximitor powered by 24 volts DC, which outputs a DC bias with the vibration waveform on top, at 200 millivolts per mil.
:width: 70%

The proximitor converts the probe-to-shaft gap into a voltage.
```

The 3 mil vibration in the example above therefore appears as a 0.6 V peak waveform. Any equipment that reads voltage can analyze the output, such as an oscilloscope, a spectrum analyzer, or a peak or RMS voltmeter.[^ch24-sensors]

A shaft usually has three displacement probes: two radial probes at right angles to each other, and one axial probe for thrust. A fourth probe, the keyphasor, detects a keyway or other mark on the shaft and gives one pulse per revolution. The pulse is a phase reference and a measure of shaft speed. The delay between a vibration peak and the pulse shows where on the shaft the imbalance is.[^ch24-sensors]

```{figure} figures/vibration-measurement-probes.svg
:figclass: fig-dark
:alt: End view of a shaft inside its machine frame. Two radial probes sit 90 degrees apart, a keyphasor probe sits over a keyway, and a velocity or acceleration sensor is mounted on the outside of the frame.
:width: 70%

Probes around a shaft, and a sensor on the frame.
```

```{figure} figures/vibration-measurement-probes-light.svg
:figclass: fig-light
:alt: End view of a shaft inside its machine frame. Two radial probes sit 90 degrees apart, a keyphasor probe sits over a keyway, and a velocity or acceleration sensor is mounted on the outside of the frame.
:width: 70%

Probes around a shaft, and a sensor on the frame.
```

## Vibration monitoring and machine protection

A monitoring rack holds cards that each process vibration, thrust, temperature or speed signals. A card has front-panel bar graphs and BNC connectors for test equipment, which allow diagnostic measurements without disconnecting wires. Each card sets an "alert" and a "danger" level. When a measurement passes one, the card closes a contact that can feed an automatic shutdown system. That is an {gloss}`alarm` at the alert level and a {gloss}`trip` at the danger level.[^monitor] [Alarms](../alarms.md) and [Safety](../safety.md) cover alarms and protective shutdowns in general.

Other monitors send vibration data in digital form to a programmable logic controller. This lets a human-machine interface display it remotely, and lets the controller's trip logic shut the machine down.[^monitor]

For less critical machines, a mechanical vibration switch gives a qualitative indication of gross vibration. A weighted lever is held by magnets in either a reset or a tripped position, and a spring preloads it toward the tripped position. When acceleration exceeds the breakaway force, the lever moves to the other magnet and stays there, so more vibration does not reset it. A screw adjusts the spring preload, which sets the sensitivity.[^switch]

## Questions

### Is vibration measured as displacement, velocity or acceleration?

Any of the three. For a given displacement, velocity rises in proportion to speed and acceleration rises with its square.[^sinus] Vibration sensors come in the same three types.[^ch24-sensors]

### What units is vibration measured in?

In the United States, displacement is customarily in mils (0.001 inch) and velocity in inches per second. Acceleration is usually in G.[^sinus]

### How does an eddy current probe measure vibration?

The probe is a coil driven at high frequency, and its magnetic field induces eddy currents in the shaft. A module called a proximitor outputs a DC voltage that tracks the gap to the shaft, with 200 mV per mil as the standard calibration. A vibration appears as a waveform on top of that voltage.[^ch24-sensors]

### What is a keyphasor?

A probe that detects a keyway or other mark on the shaft and gives one pulse per revolution. The pulse is a phase reference and a measure of shaft speed.[^ch24-sensors]

### What do 1X, 2X and 3X mean in vibration analysis?

They label the harmonics of a machine's vibration, the sinusoids at integer multiples of its fundamental frequency.[^nonsinus]

## Further reading

- Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), chapter 24, "Machine vibration measurement."
- [Introduction to frequency domain](../frequency-domain.md), for spectra, windows and orders.
- [Measurement quality](../measurement-quality.md), for accuracy, resolution and sample rate.
- [Sensors and instrumentation](../sensors-and-instrumentation.md), for how sensor signals reach a data acquisition system.

## References

[^sinus]: Tony R. Kuphaldt, [*Lessons In Industrial Instrumentation*](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), version 2.33 (development), 9 October 2024, chapter 24, "Machine vibration measurement," introduction and section 24.1.1, "Sinusoidal vibrations." The example's numbers apply the book's formulas. Retrieved 2026-12-12.
[^nonsinus]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 24, section 24.1.2, "Non-sinusoidal vibrations." Retrieved 2026-12-12.
[^ch24-sensors]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 24, section 24.2, "Vibration sensors." Retrieved 2026-12-12.
[^monitor]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 24, section 24.3, "Monitoring hardware." Retrieved 2026-12-12.
[^switch]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 24, section 24.4, "Mechanical vibration switches." Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/index.html), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
