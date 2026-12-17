# Capacitors and inductors

{.lead}
A capacitor stores energy in an electric field and holds its voltage steady. An inductor stores energy in a magnetic field and holds its current steady. In a circuit with a resistor, each one changes over time instead of instantly.

## Capacitors

A capacitor is two conductors separated by an insulator. A voltage across the conductors creates an electric field between them, and extra electrons collect on the negative one.[^c13] The energy sits in that field, so the capacitor resists changes in voltage. It draws current while the voltage rises and supplies current while the voltage falls.[^c13]

*Capacitance* measures how much energy a capacitor stores for a given voltage. Its unit is the farad (F).[^c13] A real capacitor leaks, and a charged one can take years to lose its charge on a shelf.[^c13]

## Inductors

Current through a wire creates a magnetic field, and winding the wire into a coil strengthens it.[^c15] The energy sits in that field, so the inductor resists changes in current. It drops a voltage that opposes the change, absorbing energy while the current rises and returning it while the current falls.[^c15]

*Inductance* measures how much energy an inductor stores for a given current. Its unit is the henry (H).[^c15] A core of ferromagnetic material, such as soft iron, gives a stronger field than air for the same current.[^c15]

The two parts mirror each other. As a capacitor stores energy, its voltage rises. As an inductor stores energy, its current rises and its voltage drops.[^c15]

## Combining them

Capacitors combine opposite to resistors, and inductors combine like resistors.[^c13-series][^c15-series]

| Connection | Capacitors | Inductors |
|---|---|---|
| Series | Reciprocal sum: 1/C = 1/C₁ + 1/C₂ | Sum: L = L₁ + L₂ |
| Parallel | Sum: C = C₁ + C₂ | Reciprocal sum: 1/L = 1/L₁ + 1/L₂ |

Two 100 µF capacitors in series give 50 µF. In parallel they give 200 µF.

## Charging through a resistor

When the switch in the circuit below closes, a discharged capacitor acts like a short circuit, so the current starts at its maximum. As the capacitor voltage rises toward the battery voltage, the current falls toward zero. A fully charged capacitor acts like an open circuit.[^c16]

```{figure} figures/capacitors-and-inductors-rc-circuit.svg
:figclass: fig-dark
:alt: A 15 V battery, a switch, a 10 kΩ resistor and a 100 µF capacitor in a series loop.
:width: 70%

A series RC circuit.
```

```{figure} figures/capacitors-and-inductors-rc-circuit-light.svg
:figclass: fig-light
:alt: A 15 V battery, a switch, a 10 kΩ resistor and a 100 µF capacitor in a series loop.
:width: 70%

A series RC circuit.
```

An inductor behaves the other way around. An unmagnetized inductor acts like an open circuit and drops the full battery voltage. As the current rises, the inductor voltage falls toward zero, and the inductor then acts like a short circuit.[^c16]

```{figure} figures/capacitors-and-inductors-lr-circuit.svg
:figclass: fig-dark
:alt: A 15 V battery, a switch, a 10 Ω resistor and a 100 mH inductor in a series loop.
:width: 70%

A series L/R circuit.
```

```{figure} figures/capacitors-and-inductors-lr-circuit-light.svg
:figclass: fig-light
:alt: A 15 V battery, a switch, a 10 Ω resistor and a 100 mH inductor in a series loop.
:width: 70%

A series L/R circuit.
```

## The time constant

The *time constant*, τ (tau), sets how fast these changes happen. In a series RC circuit, τ is the resistance in ohms times the capacitance in farads. In a series L/R circuit, τ is the inductance in henrys divided by the resistance in ohms. Either way, τ is in seconds.[^c16-tau]

After one time constant, a value has moved about 63% of the way from its starting value to its final value. Each further time constant moves it about 63% of the remaining distance.[^c16-tau] The change after time $t$ follows:

$$\text{change} = (\text{final} - \text{start}) \times \left(1 - e^{-t/\tau}\right)$$

After 5τ, the value has covered more than 99% of the distance, and the transient is effectively over.

```{figure} figures/capacitors-and-inductors-rc-curves.svg
:figclass: fig-dark
:alt: Capacitor voltage rising and current falling as curves over five time constants, with both marked at one time constant.
:width: 70%

Capacitor voltage and current while a capacitor charges. After one time constant, the voltage is at 63.2% of its final value and the current is at 36.8% of its starting value.
```

```{figure} figures/capacitors-and-inductors-rc-curves-light.svg
:figclass: fig-light
:alt: Capacitor voltage rising and current falling as curves over five time constants, with both marked at one time constant.
:width: 70%

Capacitor voltage and current while a capacitor charges. After one time constant, the voltage is at 63.2% of its final value and the current is at 36.8% of its starting value.
```

## Worked example

The circuit in the first figure has 15 V, 10 kΩ and 100 µF. Its time constant is 10,000 Ω × 0.0001 F = 1 s. The capacitor starts at 0 V, so the current starts at 15 V ÷ 10 kΩ = 1.5 mA. Applying the formula gives the capacitor voltage and the current:[^c16-tau]

| Time (s) | Capacitor voltage (V) | Current (µA) |
|---:|---:|---:|
| 0 | 0.00 | 1500.0 |
| 0.5 | 5.90 | 909.8 |
| 1 | 9.48 | 551.8 |
| 2 | 12.97 | 203.0 |
| 5 | 14.90 | 10.1 |

For an L/R circuit, 100 mH and 10 Ω give τ = 0.1 H ÷ 10 Ω = 10 ms. The current rises toward 15 V ÷ 10 Ω = 1.5 A, reaching about 0.95 A after 10 ms.

Resistance has opposite effects in the two circuits. A larger resistor slows an RC circuit and speeds up an L/R circuit.[^c16-r] A resistor converts the stored energy to heat. A capacitor holds its energy as voltage, so a larger resistance passes less current and the capacitor discharges more slowly. An inductor holds its energy as current, so a larger resistance dissipates that energy faster.[^c16-r]

The time to reach a given value follows from solving the formula for $t$, which requires the natural logarithm.[^c16-t] When other resistors surround the capacitor or inductor, a Thevenin equivalent replaces them, and its resistance enters τ.[^c16-complex]

## Further reading

- Lessons In Electric Circuits, Volume I: [Chapter 13, Capacitors](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_13.html), [Chapter 15, Inductors](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_15.html) and [Chapter 16, RC and L/R time constants](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_16.html).
- [Circuit analysis](circuit-analysis.md) covers the Thevenin equivalent.
- [AC circuits and phasors](ac-circuits-and-phasors.md) and [Impedance and resonance](impedance-and-resonance.md) show how capacitors and inductors respond to alternating current.

## References

[^c13]: Tony R. Kuphaldt, ["Capacitors"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_13.html), "Electric fields and capacitance", *Lessons In Electric Circuits*, Volume I. Retrieved 2026-12-12.
[^c13-series]: Tony R. Kuphaldt, ["Capacitors"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_13.html), "Series and parallel capacitors", *Lessons In Electric Circuits*, Volume I. Retrieved 2026-12-12.
[^c15]: Tony R. Kuphaldt, ["Inductors"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_15.html), "Magnetic fields and inductance", *Lessons In Electric Circuits*, Volume I. Retrieved 2026-12-12.
[^c15-series]: Tony R. Kuphaldt, ["Inductors"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_15.html), "Series and parallel inductors", *Lessons In Electric Circuits*, Volume I. Retrieved 2026-12-12.
[^c16]: Tony R. Kuphaldt, ["RC and L/R time constants"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_16.html), "Capacitor transient response" and "Inductor transient response", *Lessons In Electric Circuits*, Volume I. Retrieved 2026-12-12.
[^c16-tau]: Tony R. Kuphaldt, ["RC and L/R time constants"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_16.html), "Voltage and current calculations", *Lessons In Electric Circuits*, Volume I. Retrieved 2026-12-12. The chapter's capacitor example uses the same 15 V, 10 kΩ and 100 µF.
[^c16-r]: Tony R. Kuphaldt, ["RC and L/R time constants"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_16.html), "Why L/R and not LR?", *Lessons In Electric Circuits*, Volume I. Retrieved 2026-12-12.
[^c16-t]: Tony R. Kuphaldt, ["RC and L/R time constants"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_16.html), "Solving for unknown time", *Lessons In Electric Circuits*, Volume I. Retrieved 2026-12-12.
[^c16-complex]: Tony R. Kuphaldt, ["RC and L/R time constants"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_16.html), "Complex circuits", *Lessons In Electric Circuits*, Volume I. Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Electric Circuits](https://ibiblio.org/kuphaldt/electricCircuits/index.htm), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
