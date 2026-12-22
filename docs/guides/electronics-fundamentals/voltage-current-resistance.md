# Voltage, current and resistance

{.lead}
Voltage pushes current through a circuit, and resistance limits it. Ohm's law and the power equations link the three, and they are the starting point for every circuit calculation.

## Current and voltage

Current is the continuous movement of free electrons through a conductor. It flows only where an unbroken conductive path leads from the source back to it, so cutting the wire, or opening a switch, stops it.[^ch1-conductors] One amp is one coulomb of charge passing a point each second.[^ch2-units]

Voltage is the energy available to move each unit of charge: one volt is one joule per coulomb. It is always measured between two points, and has no meaning without both.[^ch2-units]

Resistance is the opposition to that movement, measured in ohms (Ω).[^ch2-units] In a simple loop, the current is the same at every point. The voltage between two points is proportional to the resistance between them. A lamp's resistance is much larger than the wires' resistance, so nearly all of the battery's voltage appears across the lamp.[^ch1-practical]

## Current direction

Benjamin Franklin guessed the direction of charge flow before electrons were known. His guess was wrong: electrons move from the negative terminal toward the positive one. *Conventional flow* notation keeps his direction and draws current from positive to negative. *Electron flow* notation draws the actual electron motion.[^ch1-flow]

Either notation gives the same results in analysis, provided one is used throughout. Most electrical engineers use conventional flow, and the diagrams on this page do too.[^ch1-flow]

```{figure} figures/voltage-current-resistance-circuit.svg
:figclass: fig-dark
:alt: A battery and a resistor in a loop. Conventional current runs clockwise, and electron flow runs counterclockwise.
:width: 70%

A 24 V battery drives 0.2 A through a 120 Ω resistor. Conventional current and electron flow point in opposite directions.
```

```{figure} figures/voltage-current-resistance-circuit-light.svg
:figclass: fig-light
:alt: A battery and a resistor in a loop. Conventional current runs clockwise, and electron flow runs counterclockwise.
:width: 70%

A 24 V battery drives 0.2 A through a 120 Ω resistor. Conventional current and electron flow point in opposite directions.
```

## Ohm's law

In a metal conductor at a fixed temperature, current is proportional to the voltage across it.[^ch2-ohm] Ohm's law writes this as V = I × R, which rearranges to I = V / R or R = V / I.[^ch2-ohm]

The three quantities move together predictably. With resistance fixed, more voltage means more current. With voltage fixed, more resistance means less current.[^ch2-analogy]

For example, a 24 V supply across a 120 Ω resistor gives I = 24 V / 120 Ω = 0.2 A. On a plot of current against voltage, each resistor traces a straight line, and a larger resistance gives a shallower slope.

```{figure} figures/voltage-current-resistance-ohms-law.svg
:figclass: fig-dark
:alt: Two straight lines of current against voltage. The 120 ohm line is steeper than the 240 ohm line. A point on the 120 ohm line marks 24 V and 0.2 A.
:width: 70%

Current against voltage for a 120 Ω and a 240 Ω resistor.
```

```{figure} figures/voltage-current-resistance-ohms-law-light.svg
:figclass: fig-light
:alt: Two straight lines of current against voltage. The 120 ohm line is steeper than the 240 ohm line. A point on the 120 ohm line marks 24 V and 0.2 A.
:width: 70%

Current against voltage for a 120 Ω and a 240 Ω resistor.
```

## Power

Power is the rate at which a circuit does work, measured in watts. In a resistor it is P = V × I.[^ch2-power] Substituting Ohm's law gives two more forms, P = I² × R and P = V² / R, so power follows from any two of the three quantities.[^ch2-joule]

The 24 V example dissipates P = 24 V × 0.2 A = 4.8 W, and 0.2² × 120 or 24² / 120 gives the same result. Doubling the supply to 48 V doubles the current to 0.4 A. Power rises by a factor of four, to 19.2 W, because both voltage and current doubled.[^ch2-power]

An open circuit has voltage across its terminals but no current, so it dissipates no power. A path with zero resistance carries current with no voltage across it, and also dissipates none.[^ch2-power]

## Resistors

A resistor is a component made to supply a specific resistance. Schematics draw it as a zigzag line, or a small rectangle, labeled with its value in ohms and an identifier such as R1.[^ch2-resistors]

A resistor turns the power it dissipates into heat, so it also has a power rating in watts. Resistors in small electronic devices are typically rated at ¼ W or less. The rating grows with the resistor's physical size, and the resistance does not.[^ch2-resistors] The 4.8 W in the example above is far past that, so a resistor in that circuit must be rated above 4.8 W.

## Further reading

- Chapter 1, [Basic concepts of electricity](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_1.html), and chapter 2, [Ohm's law](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_2.html), of Lessons In Electric Circuits.
- [Series and parallel circuits](series-and-parallel-circuits.md) applies these three quantities to circuits with more than one resistor.
- [Sensors and instrumentation](../sensors-and-instrumentation.md) covers the sensors that turn a physical quantity into a voltage or current.

## References

[^ch1-conductors]: Tony R. Kuphaldt, [Lessons In Electric Circuits, Volume I, chapter 1](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_1.html), "Conductors, insulators, and electron flow" and "Electric circuits." Retrieved 2026-12-12.
[^ch1-practical]: Kuphaldt, [chapter 1](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_1.html), "Voltage and current in a practical circuit." Retrieved 2026-12-12.
[^ch1-flow]: Kuphaldt, [chapter 1](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_1.html), "Conventional versus electron flow." Retrieved 2026-12-12.
[^ch2-units]: Kuphaldt, [chapter 2](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_2.html), "How voltage, current, and resistance relate." Retrieved 2026-12-12.
[^ch2-ohm]: Kuphaldt, [chapter 2](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_2.html), "How voltage, current, and resistance relate." Retrieved 2026-12-12.
[^ch2-analogy]: Kuphaldt, [chapter 2](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_2.html), "An analogy for Ohm's Law." Retrieved 2026-12-12.
[^ch2-power]: Kuphaldt, [chapter 2](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_2.html), "Power in electric circuits" and "Calculating electric power." Retrieved 2026-12-12.
[^ch2-joule]: Kuphaldt, [chapter 2](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_2.html), "Calculating electric power," which gives P = I²R as Joule's law. Retrieved 2026-12-12.
[^ch2-resistors]: Kuphaldt, [chapter 2](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_2.html), "Resistors." Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Electric Circuits](https://ibiblio.org/kuphaldt/electricCircuits/index.htm), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
