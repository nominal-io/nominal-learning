# Series and parallel circuits

{.lead}
Components in series share one current, and components in parallel share one voltage. Those two rules give the voltage divider, the current divider and the equivalent resistance of any resistor network.

The analysis builds on [Ohm's law](voltage-current-resistance.md). Kuphaldt's chapters on series and parallel circuits and on divider circuits cover the same material.[^dc5][^dc6]

## Series and parallel

In a series circuit, the components connect end to end, so the circuit has a single path for current. In a parallel circuit, the components connect across the same two points, so each one forms its own branch.[^dc5]

| | Series | Parallel |
|---|---|---|
| Current | The same through every component | Branch currents add |
| Voltage | Drops add to the supply voltage | The same across every branch |
| Resistance | $R = R_1 + R_2 + \dots$ | $1/R = 1/R_1 + 1/R_2 + \dots$ |

Resistors in parallel have a total resistance smaller than the smallest branch, because each branch adds another path for current.[^dc5] Conductance, $G = 1/R$, makes the parallel rule a plain sum: $G = G_1 + G_2 + \dots$.[^dc5]

Ohm's law applies to one component, or to one group of components, at a time. The voltage, the current and the resistance in the equation must all belong to the same two points.[^dc5]

## Voltage divider

Resistors in series split the supply voltage in proportion to their resistances. Each drop is the supply voltage times that resistor's share of the total resistance.[^dc6]

$$V_n = V_\text{supply} \times \frac{R_n}{R_\text{total}}$$

A divider scales a sensor's output down to the input range of an {gloss}`analog-to-digital converter (ADC) <analog-to-digital converter>`. A 10 V signal and a 5 V input call for two equal resistors. Two 10 kΩ resistors total 20 kΩ and pass 0.5 mA. Each drops 5 V and dissipates 2.5 mW.

```{figure} figures/series-and-parallel-circuits-divider.svg
:figclass: fig-dark
:alt: A 10 V source drives two 10 kilohm resistors in series. The point between them is the output, at 5 V.
:width: 70%

A voltage divider. Both resistors carry the same 0.5 mA, so each drops half the supply.
```

```{figure} figures/series-and-parallel-circuits-divider-light.svg
:figclass: fig-light
:alt: A 10 V source drives two 10 kilohm resistors in series. The point between them is the output, at 5 V.
:width: 70%

A voltage divider. Both resistors carry the same 0.5 mA, so each drops half the supply.
```

The ratio depends only on the resistances, so the output follows the supply when it changes.[^dc6] A potentiometer is a divider with a movable tap, which sets the ratio by hand.[^dc6]

## Current divider

Resistors in parallel split the total current in inverse proportion to their resistances. The lowest resistance takes the largest share.[^dc6]

$$I_n = I_\text{total} \times \frac{R_\text{total}}{R_n}$$

Across 12 V, branches of 1 kΩ, 2 kΩ and 3 kΩ carry 12 mA, 6 mA and 4 mA. The source supplies their sum, 22 mA, so the total resistance is 12 V / 22 mA = 545 Ω. The reciprocal rule gives the same value: 1/R = 1/1 kΩ + 1/2 kΩ + 1/3 kΩ = 11/6 kΩ⁻¹.

```{figure} figures/series-and-parallel-circuits-parallel.svg
:figclass: fig-dark
:alt: A 12 V source across three branches of 1, 2 and 3 kilohms, carrying 12, 6 and 4 milliamps.
:width: 70%

Three resistors in parallel. The branch currents add to the 22 mA that the source supplies.
```

```{figure} figures/series-and-parallel-circuits-parallel-light.svg
:figclass: fig-light
:alt: A 12 V source across three branches of 1, 2 and 3 kilohms, carrying 12, 6 and 4 milliamps.
:width: 70%

Three resistors in parallel. The branch currents add to the 22 mA that the source supplies.
```

The divider formula confirms the 1 kΩ branch: 22 mA × 545 Ω / 1 kΩ = 12 mA. Meters apply the same idea: a shunt resistor in parallel routes most of the current around a sensitive detector.[^dc6]

## Series-parallel circuits

Most networks mix both. Reduction replaces each purely series or purely parallel group with its equivalent resistance, and repeats until one resistor is left. Working back out then applies the series or parallel rules to each group.[^dc7]

A load on a divider's output is the common case. A 100 kΩ load across the lower 10 kΩ resistor of the divider above is in parallel with it, so the pair acts as 9.09 kΩ. The divider now totals 19.09 kΩ, so the output is 10 V × 9.09 / 19.09 = 4.76 V, not 5 V.

```{figure} figures/series-and-parallel-circuits-loaded-divider.svg
:figclass: fig-dark
:alt: The same divider with a 100 kilohm load across the lower resistor. The output falls to 4.76 V.
:width: 70%

The divider with a 100 kΩ load on its output.
```

```{figure} figures/series-and-parallel-circuits-loaded-divider-light.svg
:figclass: fig-light
:alt: The same divider with a 100 kilohm load across the lower resistor. The output falls to 4.76 V.
:width: 70%

The divider with a 100 kΩ load on its output.
```

The ratio holds when the load resistance is much larger than the divider's resistors. The load draws only 48 µA here, against 476 µA through the lower resistor.

## Power

Power adds in every configuration. The total that the source delivers equals the sum of what each resistor dissipates.[^dc5] In the parallel example, 144 mW + 72 mW + 48 mW = 264 mW, which is 12 V × 22 mA. The sum serves as a check on a calculation.[^dc5]

## When a component fails

A failed resistor behaves as a much larger resistance (open) or a much smaller one (shorted). Redrawing the circuit with that value and recalculating gives the effect. Resistors fail open more often than shorted, usually after electrical or thermal overstress.[^dc5]

In a series circuit, an open component stops the current everywhere. In a parallel circuit, an open branch only removes that branch's current, and the other branches keep their voltage and current. In the divider, an open R2 raises the output to the full 10 V, and a shorted R2 drops it to 0 V.[^dc5][^dc6]

## Further reading

- [Voltage, current and resistance](voltage-current-resistance.md) covers Ohm's law.
- [Circuit analysis](circuit-analysis.md) solves networks that series and parallel reduction can't.
- [Introduction to measurement](../introduction-to-measurement.md) covers the ADC that a divider feeds.
- Kuphaldt, [Series and parallel circuits](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_5.html), [Divider circuits and Kirchhoff's laws](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_6.html) and [Series-parallel combination circuits](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_7.html).

## References

[^dc5]: Tony R. Kuphaldt, ["Series and parallel circuits"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_5.html), *Lessons In Electric Circuits*, Volume I (DC), chapter 5. Retrieved 2026-12-12.
[^dc6]: Tony R. Kuphaldt, ["Divider circuits and Kirchhoff's laws"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_6.html), *Lessons In Electric Circuits*, Volume I (DC), chapter 6. Retrieved 2026-12-12.
[^dc7]: Tony R. Kuphaldt, ["Series-parallel combination circuits"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_7.html), *Lessons In Electric Circuits*, Volume I (DC), chapter 7. Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Electric Circuits](https://ibiblio.org/kuphaldt/electricCircuits/index.htm), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
