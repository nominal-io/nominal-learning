# Logic gates and Boolean algebra

{.lead}
A logic gate turns input voltages into one output voltage that stands for a 1 or a 0. Boolean algebra describes what a combination of gates does, so you can check and simplify it on paper.

Digital circuits, from a controller's interlocks to the transceiver that puts a frame on a {gloss}`CAN bus`, are built from gates. This page covers the basic gates, the algebra that describes them, and the latch, which is how gates store a bit.

## Logic levels and truth tables

A circuit represents a binary digit by a voltage. A voltage near the supply voltage is a 1, also called high, and a voltage near ground is a 0, also called low. The general term for a voltage that represents a bit is a *logic level*.[^levels]

A truth table lists every combination of input levels and the output that each produces.[^levels] With $n$ inputs it has $2^n$ rows, so a two-input gate has four.

## The basic gates

Three gates do the basic work. A NOT gate outputs the opposite of its input. An AND gate outputs 1 only when all its inputs are 1. An OR gate outputs 1 when any input is 1. NAND and NOR gates are AND and OR gates with an inverted output. An exclusive-OR (XOR) gate outputs 1 when its two inputs differ.[^gates]

```{figure} figures/logic-gates-gate-symbols.svg
:class: fig-dark
:alt: The symbol, Boolean expression and truth table of the NOT, AND, OR, NAND, NOR and XOR gates.
:width: 100%

Six gates with their Boolean expressions and truth tables. A prime (′) means NOT.
```

```{figure} figures/logic-gates-gate-symbols-light.svg
:class: fig-light
:alt: The symbol, Boolean expression and truth table of the NOT, AND, OR, NAND, NOR and XOR gates.
:width: 100%

Six gates with their Boolean expressions and truth tables. A prime (′) means NOT.
```

Don't leave a gate input unconnected. A floating input on a transistor-to-transistor logic (TTL) gate reads as high, but other gate families don't behave that way, so tie unused inputs to a defined level.[^floating]

## Boolean algebra

Boolean algebra works on variables that are 0 or 1. Addition stands for OR, multiplication for AND, and a prime or bar for NOT. It has no subtraction or division.[^algebra]

The identities differ from ordinary algebra in a few places. Adding 1 to anything gives 1, and adding a variable to itself gives the variable. A variable plus its complement is 1, and a variable times its complement is 0.[^identities]

$$A + 1 = 1 \qquad A + A = A \qquad A + A' = 1 \qquad A \cdot A' = 0$$

These identities hold when $A$ stands for a whole expression, so $ABC + 1 = 1$ as well.[^identities] Use them to remove gates from a circuit that does more than it needs to.

## De Morgan's theorems

De Morgan's theorems give the complement of a group of terms. The complement of an OR is the AND of the complements, and the complement of an AND is the OR of the complements:[^demorgan]

$$(A + B)' = A' \cdot B' \qquad (A \cdot B)' = A' + B'$$

In gate terms, a NAND gate behaves like an OR gate with both inputs inverted, and a NOR gate behaves like an AND gate with both inputs inverted. To apply the theorems to a longer expression, break one bar at a time, starting with the longest.[^demorgan]

## Example: a run interlock

A machine runs when an operator presses START and no fault is active. The function is $\text{RUN} = \text{START} \cdot \text{FAULT}'$: a NOT gate inverts FAULT, and an AND gate combines the result with START.

```{figure} figures/logic-gates-interlock.svg
:class: fig-dark
:alt: START feeds an AND gate directly. FAULT passes through a NOT gate first. The AND gate output is RUN, which is 1 only when START is 1 and FAULT is 0.
:width: 85%

RUN is 1 only when START is 1 and FAULT is 0.
```

```{figure} figures/logic-gates-interlock-light.svg
:class: fig-light
:alt: START feeds an AND gate directly. FAULT passes through a NOT gate first. The AND gate output is RUN, which is 1 only when START is 1 and FAULT is 0.
:width: 85%

RUN is 1 only when START is 1 and FAULT is 0.
```

The truth table in the figure has RUN at 1 in one row of four. De Morgan's theorems give an equal form, $\text{RUN} = (\text{START}' + \text{FAULT})'$, which is a NOR gate with START inverted instead of an AND gate with FAULT inverted. Both forms give the same four outputs, so you can use whichever gates you have.

## Memory: the S-R latch

The gates above have no memory: the output depends only on the current inputs. Feeding each gate's output back into the other's input creates a circuit that holds its state. Two NOR gates wired this way make a set-reset (S-R) latch.[^latch]

```{figure} figures/logic-gates-sr-latch.svg
:class: fig-dark
:alt: Two NOR gates with their outputs crossed back to each other's inputs. Setting S to 1 makes Q 1, setting R to 1 makes Q 0, and 0 on both inputs holds the last state.
:width: 85%

An S-R latch. Q and Q′ hold their last values while S and R are both 0.
```

```{figure} figures/logic-gates-sr-latch-light.svg
:class: fig-light
:alt: Two NOR gates with their outputs crossed back to each other's inputs. Setting S to 1 makes Q 1, setting R to 1 makes Q 0, and 0 on both inputs holds the last state.
:width: 85%

An S-R latch. Q and Q′ hold their last values while S and R are both 0.
```

Setting S to 1 with R at 0 sets Q to 1. Setting R to 1 with S at 0 resets Q to 0. With both inputs at 0, the outputs keep their previous values. With both at 1, both outputs go to 0, which the book calls an invalid state.[^latch]

A relay circuit does the same job in motor control. A start pushbutton energizes a relay, a contact of that relay in parallel with the pushbutton keeps it energized after you release it, and the stop pushbutton breaks the circuit.[^latch] A flip-flop is a latch that changes state only on a clock edge, and flip-flops wired to toggle are the building block of binary counters.[^flipflop][^counters]

## Further reading

- Kuphaldt, [Logic gates](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_3.html), [Boolean algebra](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_7.html) and [Multivibrators](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_10.html), *Lessons In Electric Circuits*, Volume IV.
- [Transistors](transistors.md) shows the switching circuits that gates are built from.
- [CAN bus](../can-bus.md) and [Communications](../communications.md) cover how digital signals travel between devices.

## References

[^levels]: Kuphaldt, *Lessons In Electric Circuits*, Vol. IV, ["Logic gates"](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_3.html), the inverter and truth table discussion. Retrieved 2026-12-12.
[^gates]: Kuphaldt, *Lessons In Electric Circuits*, Vol. IV, ["Logic gates"](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_3.html), the NOT, AND, OR, NAND, NOR and Exclusive-OR gate sections. Retrieved 2026-12-12.
[^floating]: Kuphaldt, *Lessons In Electric Circuits*, Vol. IV, ["Logic gates"](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_3.html), the TTL input and output discussion. Retrieved 2026-12-12.
[^algebra]: Kuphaldt, *Lessons In Electric Circuits*, Vol. IV, ["Boolean algebra"](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_7.html), "Boolean arithmetic". Retrieved 2026-12-12.
[^identities]: Kuphaldt, *Lessons In Electric Circuits*, Vol. IV, ["Boolean algebra"](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_7.html), "Boolean algebraic identities". Retrieved 2026-12-12.
[^demorgan]: Kuphaldt, *Lessons In Electric Circuits*, Vol. IV, ["Boolean algebra"](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_7.html), "DeMorgan's Theorems". Retrieved 2026-12-12.
[^latch]: Kuphaldt, *Lessons In Electric Circuits*, Vol. IV, ["Multivibrators"](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_10.html), "The S-R latch". Retrieved 2026-12-12.
[^flipflop]: Kuphaldt, *Lessons In Electric Circuits*, Vol. IV, ["Multivibrators"](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_10.html), "Edge-triggered latches: Flip-Flops". Retrieved 2026-12-12.
[^counters]: Kuphaldt, *Lessons In Electric Circuits*, Vol. IV, ["Counters"](https://ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_11.html). Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Electric Circuits](https://ibiblio.org/kuphaldt/electricCircuits/index.htm), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
