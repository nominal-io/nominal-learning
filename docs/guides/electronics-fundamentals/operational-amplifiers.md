# Operational amplifiers

{.lead}
An operational amplifier, or op-amp, amplifies the voltage difference between its two inputs. With negative feedback, two resistors set its gain, which makes it the usual building block for conditioning a sensor signal.

## Two inputs, one output

An op-amp has a noninverting input (+), an inverting input (−) and one output. Its output follows the difference between the two inputs, multiplied by a very large gain. An op-amp with a differential gain of 200,000 needs only about 30 µV between its inputs to produce 6 V.[^neg-fb]

With no feedback, that gain drives the output to one of two limits, depending on which input is higher. This is a *comparator*: it reports which of two voltages is larger, such as a measured value against a reference.[^opamp]

```{figure} figures/operational-amplifiers-transfer.svg
:figclass: fig-dark
:alt: Output voltage against input difference. The output is flat at the negative saturation voltage, rises steeply through a narrow linear region around zero, and is flat at the positive saturation voltage.
:width: 70%

The output saturates unless the inputs are within microvolts of each other.
```

```{figure} figures/operational-amplifiers-transfer-light.svg
:figclass: fig-light
:alt: Output voltage against input difference. The output is flat at the negative saturation voltage, rises steeply through a narrow linear region around zero, and is flat at the positive saturation voltage.
:width: 70%

The output saturates unless the inputs are within microvolts of each other.
```

## Negative feedback and the two rules

Connecting part of the output back to the inverting input makes the circuit stable: the output settles where the difference between the inputs is almost zero.[^neg-fb] That gives two rules for analyzing an op-amp circuit with negative feedback:

1. The two inputs sit at the same voltage.
2. The inputs draw almost no current.[^div-fb]

The gain of the circuit then depends on the feedback resistors, not on the op-amp's own gain, so it holds even if the op-amp's gain varies.[^neg-fb]

## Voltage follower

With the output wired straight to the inverting input, the output copies the voltage at the noninverting input. The gain is 1, the input impedance is high and the output impedance is low. A follower, also called a buffer, lets a weak signal source drive a load that would otherwise pull its voltage down.[^neg-fb]

## Noninverting amplifier

In a noninverting amplifier, the input goes to the noninverting input, R2 connects the output to the inverting input, and R1 connects that input to ground. The gain is 1 + R2 / R1, so it is never below 1, and the output has the same polarity as the input.[^div-fb]

```{figure} figures/operational-amplifiers-noninverting.svg
:figclass: fig-dark
:alt: An op-amp with the input signal at the plus input. R2 connects the output to the minus input, and R1 connects the minus input to ground.
:width: 70%

A noninverting amplifier. The gain is 1 + R2 / R1.
```

```{figure} figures/operational-amplifiers-noninverting-light.svg
:figclass: fig-light
:alt: An op-amp with the input signal at the plus input. R2 connects the output to the minus input, and R1 connects the minus input to ground.
:width: 70%

A noninverting amplifier. The gain is 1 + R2 / R1.
```

To [condition a sensor signal](../sensors-and-instrumentation.md) that spans 0 to 50 mV so that it spans 0 to 5 V, the gain must be 5 V / 50 mV = 100. Then R2 / R1 = 99, so R1 = 1 kΩ and R2 = 99 kΩ work. A 50 mV input gives 50 mV × 100 = 5 V at the output. The supply must be higher than 5 V, with allowance for the op-amp's output limits, described below.

## Inverting amplifier

In an inverting amplifier, the input reaches the inverting input through R1, the noninverting input is grounded, and R2 connects the output to the inverting input. Feedback holds the inverting input at 0 V, so it is called a *virtual ground*. The gain is −R2 / R1: the output has the opposite polarity, and the gain can be below 1.[^div-fb]

```{figure} figures/operational-amplifiers-inverting.svg
:figclass: fig-dark
:alt: An op-amp with its plus input grounded. The input signal reaches the minus input through R1, and R2 connects the output to the minus input.
:width: 70%

An inverting amplifier. The gain is −R2 / R1.
```

```{figure} figures/operational-amplifiers-inverting-light.svg
:figclass: fig-light
:alt: An op-amp with its plus input grounded. The input signal reaches the minus input through R1, and R2 connects the output to the minus input.
:width: 70%

An inverting amplifier. The gain is −R2 / R1.
```

The same layout, with several input resistors into the virtual ground, makes a *summer*, whose output is the sum of its inputs.[^summer] One op-amp and four resistors make a *differential amplifier* that amplifies the difference between two signals. Buffering each input with a follower raises its input impedance, and linking the two buffers through one more resistor makes an *instrumentation amplifier*, whose gain is set by changing that single resistor.[^diff][^inamp]

## Practical limits

A real op-amp departs from the ideal in ways that matter for measurements:

- **Output limits.** The output can't reach the supply voltage. A 741 on ±15 V peaks about 1 V below +V and 2 V below −V. Op-amps with field-effect transistors at the output can swing closer to the supply.[^neg-fb]
- **Offset voltage.** With both inputs at 0 V, the output isn't zero. Manufacturers state this as an equivalent voltage at the input, and the circuit's gain multiplies it. For example, an input offset of 1 mV in the 0 to 5 V circuit above adds 100 mV at the output.[^offset]
- **Bias current.** The inputs draw a small current, and each needs a path for it to ground or a supply rail.[^bias]
- **Common-mode gain.** A real op-amp also responds a little to a voltage common to both inputs. The common-mode rejection ratio compares the two gains. In a differential circuit, unequal resistors worsen it.[^cmrr]
- **Frequency response.** The gain falls as frequency rises, which limits the signal bandwidth.[^freq]

## Further reading

- Kuphaldt, [Operational amplifiers](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_8.html), the full chapter, which also covers differentiators, integrators and positive feedback.
- [Transistors](transistors.md) covers the single-transistor amplifier that an op-amp replaces in most circuits.
- [Introduction to measurement](../introduction-to-measurement.md) covers what happens to the conditioned signal at the ADC.

## References

[^opamp]: Kuphaldt, Lessons In Electric Circuits, Vol. III, ["The operational amplifier"](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_8.html#xtocid90722), and the comparator discussion in the same section. Retrieved 2026-12-12.
[^neg-fb]: Kuphaldt, Lessons In Electric Circuits, Vol. III, ["Negative feedback"](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_8.html#xtocid90723). Retrieved 2026-12-12.
[^div-fb]: Kuphaldt, Lessons In Electric Circuits, Vol. III, ["Divided feedback"](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_8.html#xtocid90724). Retrieved 2026-12-12.
[^summer]: Kuphaldt, Lessons In Electric Circuits, Vol. III, ["Averager and summer circuits"](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_8.html#xtocid90727). Retrieved 2026-12-12.
[^diff]: Kuphaldt, Lessons In Electric Circuits, Vol. III, ["Building a differential amplifier"](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_8.html#xtocid90728). Retrieved 2026-12-12.
[^inamp]: Kuphaldt, Lessons In Electric Circuits, Vol. III, ["The instrumentation amplifier"](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_8.html#xtocid90729). Retrieved 2026-12-12.
[^offset]: Kuphaldt, Lessons In Electric Circuits, Vol. III, ["Offset voltage"](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_8.html#xtocid907212), under "Practical considerations". Retrieved 2026-12-12.
[^bias]: Kuphaldt, Lessons In Electric Circuits, Vol. III, ["Bias current"](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_8.html#xtocid907212), under "Practical considerations". Retrieved 2026-12-12.
[^cmrr]: Kuphaldt, Lessons In Electric Circuits, Vol. III, ["Common-mode gain"](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_8.html#xtocid907212), under "Practical considerations". Retrieved 2026-12-12.
[^freq]: Kuphaldt, Lessons In Electric Circuits, Vol. III, ["Frequency response"](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_8.html#xtocid907212), under "Practical considerations". Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Electric Circuits](https://ibiblio.org/kuphaldt/electricCircuits/index.htm), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
