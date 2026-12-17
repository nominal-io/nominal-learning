# Diodes and rectifiers

{.lead}
A diode passes current in one direction and blocks it in the other. Rectifiers use that to turn AC into DC, and a few other circuits use it to regulate or protect.

## Forward and reverse bias

A diode is a semiconductor junction. When the supply pushes current the way the symbol's triangle points, the diode is forward biased and conducts. When the supply is reversed, the diode is reverse biased and blocks. A diode can be treated as a switch that closes on forward bias and opens on reverse bias.[^lice-intro]

Unlike a mechanical switch, a conducting diode drops voltage. A silicon diode needs about 0.7 V before it conducts, and a germanium diode about 0.3 V. The drop stays close to that value over a wide range of current, so most circuit analysis treats it as constant.[^lice-junction]

In reverse, a diode passes only a small leakage current. If the reverse voltage exceeds the diode's peak inverse voltage (PIV) rating, the diode breaks down, usually destructively.[^lice-junction]

```{figure} figures/diodes-and-rectifiers-diode-curve.svg
:figclass: fig-dark
:alt: A diode's current against voltage. Current stays near zero until about 0.7 volts forward, then rises steeply. In reverse it stays near zero until breakdown.
:width: 70%

A silicon diode conducts above about 0.7 V and leaks only slightly in reverse until it breaks down.
```

```{figure} figures/diodes-and-rectifiers-diode-curve-light.svg
:figclass: fig-light
:alt: A diode's current against voltage. Current stays near zero until about 0.7 volts forward, then rises steeply. In reverse it stays near zero until breakdown.
:width: 70%

A silicon diode conducts above about 0.7 V and leaks only slightly in reverse until it breaks down.
```

The forward voltage depends on temperature, so a forward-biased junction can also sense it. A multimeter's diode-check function shows the forward voltage, which reads slightly below the nominal value because the meter's test current is small.[^lice-meter] [Sensors and instrumentation](../sensors-and-instrumentation.md) covers temperature sensors in general.

## Rectifiers

Rectification converts AC to DC. A half-wave rectifier is one diode in series with the load, and it passes only one half-cycle of the AC waveform. The load receives power for half of each cycle, and the output pulses strongly.[^lice-rect]

A full-wave rectifier passes both half-cycles with the same polarity at the load. One design uses a transformer with a center-tapped secondary and two diodes. The more common design is the four-diode bridge, which needs no center tap. In a bridge, current flows through two diodes in series on either half-cycle, so the output loses two diode drops, about 1.4 V for silicon.[^lice-rect]

```{figure} figures/diodes-and-rectifiers-bridge-rectifier.svg
:figclass: fig-dark
:alt: A four-diode bridge between an AC source and a load. The positive half-cycle's current path is highlighted.
:width: 70%

In a bridge rectifier, current always enters the load at the same terminal.
```

```{figure} figures/diodes-and-rectifiers-bridge-rectifier-light.svg
:figclass: fig-light
:alt: A four-diode bridge between an AC source and a load. The positive half-cycle's current path is highlighted.
:width: 70%

In a bridge rectifier, current always enters the load at the same terminal.
```

The AC left in the rectifier's output is called ripple. Rectifying polyphase AC gives less ripple than single-phase AC.[^lice-rect]

## Peak detector and filter capacitor

A diode in series with a capacitor charges the capacitor to the peak of the input. When the input falls below the stored voltage, the diode blocks, so the capacitor holds the peak. The capacitor ends up one diode drop below the input peak. This is a half-wave rectifier with a filter capacitor, and it is the basis of a simple DC supply.[^lice-peak]

### Example: bridge output voltage

A transformer secondary gives 12 V RMS. For a sine wave, the RMS value is about 0.707 of the peak, so the peak is 12 V × 1.414 ≈ 17.0 V.[^lice-rms] A bridge subtracts two diode drops: 17.0 V − 1.4 V ≈ 15.6 V. A half-wave rectifier subtracts one: 17.0 V − 0.7 V ≈ 16.3 V. With a filter capacitor, the output sits near these values, less the ripple.

## Zener regulator

A zener diode is built to survive reverse breakdown. In reverse it stays off until the voltage reaches its zener voltage. Above that, it conducts and holds its voltage near that value. It is connected in reverse, in parallel with the load, behind a series resistor.[^lice-zener]

A 12.6 V zener fed from a 45 V supply through a 1 kΩ resistor illustrates the arithmetic. The resistor drops 45 V − 12.6 V = 32.4 V, so it carries 32.4 mA. With a 500 Ω load, the load takes 12.6 V ÷ 500 Ω = 25.2 mA, and the zener carries the remaining 7.2 mA.[^lice-zener]

```{figure} figures/diodes-and-rectifiers-zener-regulator.svg
:figclass: fig-dark
:alt: A 45 volt source, a 1 kilohm resistor, and a zener diode in parallel with a 500 ohm load, with the currents labeled.
:width: 70%

The zener holds 12.6 V across the load while the resistor carries the supply's excess voltage.
```

```{figure} figures/diodes-and-rectifiers-zener-regulator-light.svg
:figclass: fig-light
:alt: A 45 volt source, a 1 kilohm resistor, and a zener diode in parallel with a 500 ohm load, with the currents labeled.
:width: 70%

The zener holds 12.6 V across the load while the resistor carries the supply's excess voltage.
```

The zener only regulates while the load leaves it enough current. With a 100 kΩ resistor and the same 500 Ω load, the load gets about 0.224 V and the zener never turns on.[^lice-zener]

## LEDs and inductive loads

A light-emitting diode (LED) emits light when forward biased. Its forward voltage is higher than a rectifier's, from about 1.6 V to over 3 V depending on color, and a typical LED runs at about 20 mA. An LED needs a series resistor to set that current. From a 6 V source, a 1.6 V LED at 20 mA needs (6 V − 1.6 V) ÷ 20 mA = 220 Ω.[^lice-led]

A diode also protects against inductive kickback. When a switch interrupts current in a coil such as a relay, the coil produces a high-voltage spike. A diode across the coil, reverse biased in normal operation, conducts when the voltage reverses, and the spike drops to about one diode drop. The coil's field then decays more slowly, which delays a relay's release.[^lice-kickback]

## Further reading

- [Lessons In Electric Circuits, Volume III, chapter 3: Diodes and rectifiers](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_3.html) covers the clipper, clamper and voltage multiplier circuits and the special-purpose diodes.
- [Capacitors and inductors](capacitors-and-inductors.md) explains the filter capacitor and the coil in the kickback circuit.
- [Transistors](transistors.md) continues with three-terminal semiconductors.

## References

[^lice-intro]: Kuphaldt, [Lessons In Electric Circuits, Vol. III, ch. 3](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_3.html), "Introduction." Retrieved 2026-12-12.
[^lice-junction]: Kuphaldt, [Lessons In Electric Circuits, Vol. III, ch. 3](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_3.html), the opening section, on forward voltage, leakage current, breakdown and PIV. Retrieved 2026-12-12.
[^lice-meter]: Kuphaldt, [Lessons In Electric Circuits, Vol. III, ch. 3](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_3.html), "Meter check of a diode." Retrieved 2026-12-12.
[^lice-rect]: Kuphaldt, [Lessons In Electric Circuits, Vol. III, ch. 3](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_3.html), "Rectifier circuits." Retrieved 2026-12-12.
[^lice-peak]: Kuphaldt, [Lessons In Electric Circuits, Vol. III, ch. 3](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_3.html), "Peak detector." Retrieved 2026-12-12.
[^lice-rms]: Kuphaldt, [Lessons In Electric Circuits, Vol. II, ch. 1](https://ibiblio.org/kuphaldt/electricCircuits/AC/AC_1.html), on RMS value. Retrieved 2026-12-12.
[^lice-zener]: Kuphaldt, [Lessons In Electric Circuits, Vol. III, ch. 3](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_3.html), "Zener diodes." Retrieved 2026-12-12.
[^lice-led]: Kuphaldt, [Lessons In Electric Circuits, Vol. III, ch. 3](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_3.html), "Light-emitting diodes." Retrieved 2026-12-12.
[^lice-kickback]: Kuphaldt, [Lessons In Electric Circuits, Vol. III, ch. 3](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_3.html), "Inductor commutating circuits." Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Electric Circuits](https://ibiblio.org/kuphaldt/electricCircuits/index.htm), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
