# Kirchhoff's laws and circuit analysis

{.lead}
Kirchhoff's two laws hold in every circuit, however it's wired. Network analysis methods use them to solve circuits with several sources, where the series and parallel rules no longer apply.

## Kirchhoff's laws

Kirchhoff's voltage law (KVL) says the voltages around any closed loop add up to zero. Each source and each resistor drop counts with its sign.[^kvl] Kirchhoff's current law (KCL) says the currents into a node, a point where components join, equal the currents out of it.[^kcl]

The two laws test any solution: if the drops around a loop don't cancel, or the currents at a node don't balance, a value is wrong.

## When series and parallel rules fail

A circuit with one source reduces step by step: combine parallel resistors, add series ones, then find the current from Ohm's law. A second source in a branch breaks this, because the resistors on either side of it are no longer in parallel.[^network] Equations written from the two laws then solve the circuit.

The circuit below has two sources and three resistors.

```{figure} figures/circuit-analysis-two-source.svg
:figclass: fig-dark
:alt: A 12 V source with 2 ohms and a 6 V source with 3 ohms meet at node A, with a 6 ohm resistor from node A to the reference node. The currents are 2 A, 0.67 A and 1.33 A.
:width: 70%

Two sources and three resistors. Node A sits at 8 V, and the currents are the solution below.
```

```{figure} figures/circuit-analysis-two-source-light.svg
:figclass: fig-light
:alt: A 12 V source with 2 ohms and a 6 V source with 3 ohms meet at node A, with a 6 ohm resistor from node A to the reference node. The currents are 2 A, 0.67 A and 1.33 A.
:width: 70%

Two sources and three resistors. Node A sits at 8 V, and the currents are the solution below.
```

## Node voltage method

The node voltage method solves for the voltages at nodes from KCL equations.[^nodal] The bottom wire is the reference node, and the voltage at node A is called $V$. KCL at A says the current arriving through R1 equals the current leaving through R2 and R3:

$$\frac{12 - V}{2} = \frac{V - 6}{3} + \frac{V}{6}$$

Multiplying by 6 gives $36 - 3V = 2V - 12 + V$, so $V = 8$ V. Ohm's law then gives each current:

- I1 = (12 − 8) / 2 = 2 A
- I2 = (8 − 6) / 3 = 0.67 A, which flows into the 6 V source, against its polarity
- I3 = 8 / 6 = 1.33 A

The results satisfy both laws. At node A, 2 A in equals 0.67 A plus 1.33 A out. Around the left loop, 12 V − 4 V − 8 V = 0.

The branch current method solves for every branch current at once, using KCL and KVL equations.[^branch] The mesh current method uses only KVL, and usually needs fewer equations.[^mesh]

## Superposition

The superposition theorem analyzes one source at a time and adds the results. A source is switched off by replacing a voltage source with a wire and a current source with a break.[^super]

With only the 12 V source on, R2 and R3 in parallel make 2 Ω. The total is 4 Ω, so 3 A flows from the source, and node A is at 12 − 3 × 2 = 6 V. With only the 6 V source on, R1 and R3 in parallel make 1.5 Ω. The total is 4.5 Ω, so 1.33 A flows, and node A is at 2 V. Together, node A is at 6 V + 2 V = 8 V, which matches.

Superposition works only on linear circuits. It gives voltages and currents but not power, because power doesn't add this way.[^super]

## Thevenin and Norton equivalents

Thevenin's theorem reduces any linear network, seen from two terminals, to one voltage source in series with one resistance.[^thev] The equivalent comes from removing the load, taking the open-circuit voltage across its terminals as the source voltage, and switching off the sources to find the resistance between them.

With R3 removed from the example, the open-circuit voltage is 9.6 V: the two sources and the 2 Ω and 3 Ω resistors form one loop with 6 V net across 5 Ω, so 1.2 A flows, and the voltage at the terminals is 12 − 1.2 × 2 = 9.6 V. Switched off, the 2 Ω and 3 Ω resistors are in parallel, which makes 1.2 Ω. With R3 reconnected, the current is 9.6 / (1.2 + 6) = 1.33 A, the same as before.

```{figure} figures/circuit-analysis-thevenin.svg
:figclass: fig-dark
:alt: The two-source circuit with R3 removed, leaving open terminals a and b with 9.6 V between them, and the equivalent circuit of a 9.6 V source in series with 1.2 ohms driving R3.
:width: 85%

The network seen by R3, reduced to 9.6 V in series with 1.2 Ω.
```

```{figure} figures/circuit-analysis-thevenin-light.svg
:figclass: fig-light
:alt: The two-source circuit with R3 removed, leaving open terminals a and b with 9.6 V between them, and the equivalent circuit of a 9.6 V source in series with 1.2 ohms driving R3.
:width: 85%

The network seen by R3, reduced to 9.6 V in series with 1.2 Ω.
```

The result is useful when the load changes and everything else stays fixed. The network is solved once, and only the simple series circuit is re-solved for each new load.[^thev]

Norton's theorem is the same idea with a current source in parallel with the resistance. Ohm's law converts between the two forms.[^norton] Here the Norton current is 9.6 V / 1.2 Ω = 8 A, which is also the current through a short in place of R3.

## Maximum power transfer

A load receives the most power when its resistance equals the Thevenin or Norton resistance of the network that feeds it.[^maxp] In the example, R3 = 1.2 Ω receives 19.2 W. The actual 6 Ω load receives 10.7 W.

```{figure} figures/circuit-analysis-power-transfer.svg
:figclass: fig-dark
:alt: Power in the load against load resistance, peaking at 19.2 W at 1.2 ohms and falling to 10.7 W at 6 ohms.
:width: 70%

Power in the load of the Thevenin equivalent, from 0 to 12 Ω.
```

```{figure} figures/circuit-analysis-power-transfer-light.svg
:figclass: fig-light
:alt: Power in the load against load resistance, peaking at 19.2 W at 1.2 ohms and falling to 10.7 W at 6 ohms.
:width: 70%

Power in the load of the Thevenin equivalent, from 0 to 12 Ω.
```

## Further reading

- [Series and parallel circuits](series-and-parallel-circuits.md) covers the reductions that these methods replace.
- [Sensors and instrumentation](../sensors-and-instrumentation.md) covers sources and loads in measurement.
- [Divider circuits and Kirchhoff's laws](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_6.html) and [DC network analysis](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_10.html) are the source chapters, with more worked examples, Millman's theorem and Δ-Y conversions.

## References

[^kvl]: Tony R. Kuphaldt, ["Kirchhoff's Voltage Law (KVL)"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_6.html), Lessons In Electric Circuits, Volume I, chapter 6. Retrieved 2026-12-12.
[^kcl]: Tony R. Kuphaldt, ["Kirchhoff's Current Law (KCL)"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_6.html), Lessons In Electric Circuits, Volume I, chapter 6. Retrieved 2026-12-12.
[^network]: Tony R. Kuphaldt, ["What is network analysis?"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_10.html), Lessons In Electric Circuits, Volume I, chapter 10. Retrieved 2026-12-12.
[^nodal]: Tony R. Kuphaldt, ["Node voltage method"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_10.html), Lessons In Electric Circuits, Volume I, chapter 10. Retrieved 2026-12-12.
[^branch]: Tony R. Kuphaldt, ["Branch current method"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_10.html), Lessons In Electric Circuits, Volume I, chapter 10. Retrieved 2026-12-12.
[^mesh]: Tony R. Kuphaldt, ["Mesh current method"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_10.html), Lessons In Electric Circuits, Volume I, chapter 10. Retrieved 2026-12-12.
[^super]: Tony R. Kuphaldt, ["Superposition Theorem"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_10.html), Lessons In Electric Circuits, Volume I, chapter 10. Retrieved 2026-12-12.
[^thev]: Tony R. Kuphaldt, ["Thevenin's Theorem"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_10.html), Lessons In Electric Circuits, Volume I, chapter 10. Retrieved 2026-12-12.
[^norton]: Tony R. Kuphaldt, ["Norton's Theorem"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_10.html) and ["Thevenin-Norton equivalencies"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_10.html), Lessons In Electric Circuits, Volume I, chapter 10. Retrieved 2026-12-12.
[^maxp]: Tony R. Kuphaldt, ["Maximum Power Transfer Theorem"](https://ibiblio.org/kuphaldt/electricCircuits/DC/DC_10.html), Lessons In Electric Circuits, Volume I, chapter 10. Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Electric Circuits](https://ibiblio.org/kuphaldt/electricCircuits/index.htm), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
