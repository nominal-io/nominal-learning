# Instrumentation diagrams and tags

{.lead}
Four kinds of diagram describe an instrumented process, each at a different level of detail. The tag on every instrument states what it measures and what it does.

## PFD, P&ID, loop diagram and functional diagram

A process flow diagram (PFD) shows vessels, pipes and flow paths, with few instruments. A process and instrument diagram (P&ID) adds the {gloss}`instruments <instrument>` that measure and control the process. A loop diagram shows the devices, wires, terminals and calibration ranges of one instrument loop, and little of the process. A functional diagram shows the algorithms of a control strategy, and ignores piping and wiring.[^ch7-intro]

Troubleshooting moves from the broad diagrams to the detailed ones. A PFD or P&ID shows which loop to investigate. The loop diagram then shows where to connect test equipment and what signals to expect.[^ch7-intro]

## Reading a P&ID

A P&ID shows the process equipment with the instruments drawn on it. It shows what is measured and what is controlled, and how information passes between instruments.[^pid] A P&ID typically spans several sheets, each covering one part of the process.[^pid]

```{figure} figures/instrumentation-diagrams-pid.svg
:figclass: fig-dark
:alt: A vessel with a feed line carrying flow transmitter FT-101 and an outlet line with control valve LV-204. Level transmitter LT-204 on the vessel sends a dashed signal to level indicating controller LIC-204, which sends a dashed signal to the valve actuator.
:width: 90%

A level loop (204) and a flow transmitter (101) on a P&ID. Heavy lines are process pipes and dashed lines are electric signals.
```

```{figure} figures/instrumentation-diagrams-pid-light.svg
:figclass: fig-light
:alt: A vessel with a feed line carrying flow transmitter FT-101 and an outlet line with control valve LV-204. Level transmitter LT-204 on the vessel sends a dashed signal to level indicating controller LIC-204, which sends a dashed signal to the valve actuator.
:width: 90%

A level loop (204) and a flow transmitter (101) on a P&ID. Heavy lines are process pipes and dashed lines are electric signals.
```

This example is drawn for this page with the book's symbols. Instruments that share a loop number belong to the same control system. LT-204, LIC-204 and LV-204 form one loop, and FT-101 belongs to another.[^pid]

The bubble around each tag shows where the instrument is mounted.[^pid][^bubbles]

```{figure} figures/instrumentation-diagrams-bubbles.svg
:figclass: fig-dark
:alt: Five circles: field mounted with no line, main panel front with a solid line, main panel rear with a dashed line, auxiliary panel front with a double line and auxiliary panel rear with a double dashed line.
:width: 70%

Instrument bubbles by mounting location.
```

```{figure} figures/instrumentation-diagrams-bubbles-light.svg
:figclass: fig-light
:alt: Five circles: field mounted with no line, main panel front with a solid line, main panel rear with a dashed line, auxiliary panel front with a double line and auxiliary panel rear with a double dashed line.
:width: 70%

Instrument bubbles by mounting location.
```

A bubble stands for an instrument function, not always for a separate device. A box drawn around two bubbles means one physical instrument performs both functions, such as one recorder that trends two temperatures.[^pid]

## Reading an instrument tag

A tag has letters that describe the instrument's function and a number that identifies its loop. An optional number in front names the unit area of the facility, and an optional letter at the end tells apart several instruments of one kind in a loop.[^tags]

```{figure} figures/instrumentation-diagrams-tag.svg
:figclass: fig-dark
:alt: The tag 12-LIC-204A with six numbered parts: unit area 12, measured variable L, passive function I, active function C, loop number 204 and suffix A.
:width: 90%

The parts of the tag 12-LIC-204A.
```

```{figure} figures/instrumentation-diagrams-tag-light.svg
:figclass: fig-light
:alt: The tag 12-LIC-204A with six numbered parts: unit area 12, measured variable L, passive function I, active function C, loop number 204 and suffix A.
:width: 90%

The parts of the tag 12-LIC-204A.
```

The first letter names the variable the loop senses or controls, whatever the instrument's construction. A level transmitter that infers level from pressure is still an LT, and the controller and valve in that loop are an LC and an LV.[^tags] In cascade and feedforward loops, each transmitter takes the letter of its own variable, and each controller follows.[^tags]

The letters after the first give the function. When there are two, the first is the passive function, usually shown to a person, and the second is the active, automatic one. A modifier letter changes the variable: PT is a pressure transmitter, and PDT measures a pressure difference.[^tags-letters]

| Tag | Reads as |
|---|---|
| FT-101 | Flow transmitter, loop 101 |
| LIC-204 | Level indicating controller, loop 204 |
| LV-204 | Control valve in a level loop |
| 12-LIC-204A | The same controller, in unit area 12, instrument A of the loop |
| LSHH-205 | Level switch, high-high |
| PDT-42 | Pressure differential transmitter, loop 42 |
| TE-310 | Temperature element, the sensing part, such as a thermocouple |

The book's list of tag examples gives the meanings of LSHH, PDT and TE.[^tag-examples] The loop numbers and the unit area are examples.

## Reading a loop diagram

In a loop diagram, each bubble is one device with its own terminals. Dashed lines are individual wires instead of whole cables, and squares are terminals. The diagram also records cable numbers, wire colors and junction box numbers.[^loop]

The ISA 5.1 layout is fixed. Field instruments go on the left, panel instruments on the right, and the text that lists tags, ranges and notes along the bottom.[^loop-layout]

```{figure} figures/instrumentation-diagrams-loop.svg
:figclass: fig-dark
:alt: A loop diagram with field instruments on the left, a junction box in the middle and the panel controller on the right. Level transmitter LT 204 sends 4 to 20 milliamps through junction box terminals 1 and 2 to controller LIC 204. The controller output returns through terminals 3 and 4 to converter LY 204, which drives valve LV 204 with 3 to 15 psi. A table lists each tag, its description, input and output calibration and notes.
:width: 100%

Loop diagram for loop 204. The loop has a converter, LY-204, that the P&ID doesn't show.
```

```{figure} figures/instrumentation-diagrams-loop-light.svg
:figclass: fig-light
:alt: A loop diagram with field instruments on the left, a junction box in the middle and the panel controller on the right. Level transmitter LT 204 sends 4 to 20 milliamps through junction box terminals 1 and 2 to controller LIC 204. The controller output returns through terminals 3 and 4 to converter LY 204, which drives valve LV 204 with 3 to 15 psi. A table lists each tag, its description, input and output calibration and notes.
:width: 100%

Loop diagram for loop 204. The loop has a converter, LY-204, that the P&ID doesn't show.
```

The loop diagram can show instruments that the P&ID leaves out. In the book's compressor example, the P&ID shows transmitters, a controller and a valve, and the loop diagram adds two signal converters: a square root extractor and a current-to-pressure converter.[^loop]

Every instrument has an input and an output with a known relation between them, so the table lists an input and an output calibration for each tag. Finding a faulty instrument involves applying known inputs and checking the outputs. In the book's example, a transmitter with a range of 0 to 100 inches of water column should output 4 mA at 0, 12 mA at 50 and 20 mA at 100.[^loop-cal] The same scaling puts 8 mA at 25 inches. [Sensors and instrumentation](../sensors-and-instrumentation.md) explains 4–20 mA loops, and [measurement quality](../measurement-quality.md) covers calibration.

Next to each bubble, an arrow marks the direction of action. An up arrow is direct acting, so the output rises with the input. A down arrow is reverse acting, so the output falls.[^direction] In the book's compressor loop, the pressure differential transmitter PDT-42 is reverse acting over 0 to 200 psid. It outputs 20 mA at 0 psid, 16 mA at 50 psid and 4 mA at 200 psid. A broken wire reads 0 mA, which the controller sees as an over-range pressure difference. The controller then opens the recycle valve, which is the safe state for the compressor.[^direction]

## Functional diagrams

A functional diagram documents a control strategy as information flow: a transmitter at the top, algorithms in the middle and the final control element at the bottom. Its layout doesn't follow the equipment.[^functional] Rectangular blocks are automatic functions, such as the P, I and D terms of a controller, and diamonds are manual functions set by an operator. Solid lines carry analog signals such as the process variable, {gloss}`setpoint` and output, and dashed lines carry discrete signals.[^functional] A cascade shows one controller's output as the setpoint of another. [PID control](../pid-control.md) covers the controller itself.

## Questions

### What is the difference between a PFD and a P&ID?

A process flow diagram (PFD) shows vessels, pipes and flow paths, with few instruments. A process and instrument diagram (P&ID) adds the instruments that measure and control the process.[^ch7-intro]

### What do the letters in an instrument tag mean?

The first letter names the variable the loop senses or controls.[^tags] The letters after it give the function, and a modifier letter changes the variable: PT is a pressure transmitter, and PDT measures a pressure difference.[^tags-letters]

### What does the number in an instrument tag mean?

It identifies the loop.[^tags] Instruments that share a loop number belong to the same control system.[^pid]

### What does a loop diagram show?

The devices, wires, terminals and calibration ranges of one instrument loop, and little of the process.[^ch7-intro]

### What do the arrows on a loop diagram mean?

An arrow next to a bubble marks the direction of action. An up arrow is direct acting, so the output rises with the input. A down arrow is reverse acting, so the output falls.[^direction]

## Further reading

- Chapter 7, "Instrumentation documents", in [*Lessons In Industrial Instrumentation*](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), which also draws the symbols for valves, actuators, flowmeters, level devices and process equipment.
- [Level measurement](level-measurement.md), [flow measurement](flow-measurement.md) and [control valves](control-valves.md), the instruments in the figures above.
- [Feedback control basics](../introduction-to-control.md), for the loop that LT, LIC and LV form.

## References

[^ch7-intro]: Tony R. Kuphaldt, [*Lessons In Industrial Instrumentation*](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), version 2.33, Chapter 7, "Instrumentation documents", pp. 531–532. Retrieved 2026-12-12.
[^pid]: Kuphaldt, *Lessons In Industrial Instrumentation*, Chapter 7, section 7.2, "Process and Instrument Diagrams", pp. 535–536, with footnote 2 on p. 535. Retrieved 2026-12-12.
[^bubbles]: Kuphaldt, *Lessons In Industrial Instrumentation*, Chapter 7, section 7.2, p. 536, and section 7.5.3, "Instrument bubbles", p. 545. Retrieved 2026-12-12.
[^tags]: Kuphaldt, *Lessons In Industrial Instrumentation*, Chapter 7, section 7.6, "Instrument identification tags", p. 558, with footnote 5. Retrieved 2026-12-12.
[^tags-letters]: Kuphaldt, *Lessons In Industrial Instrumentation*, Chapter 7, section 7.6, pp. 559–560. Retrieved 2026-12-12.
[^tag-examples]: Kuphaldt, *Lessons In Industrial Instrumentation*, Chapter 7, section 7.6, p. 561. Retrieved 2026-12-12.
[^loop]: Kuphaldt, *Lessons In Industrial Instrumentation*, Chapter 7, section 7.3, "Loop diagrams", p. 537. Retrieved 2026-12-12.
[^loop-layout]: Kuphaldt, *Lessons In Industrial Instrumentation*, Chapter 7, section 7.3, p. 538. Retrieved 2026-12-12.
[^loop-cal]: Kuphaldt, *Lessons In Industrial Instrumentation*, Chapter 7, section 7.3, p. 538. Retrieved 2026-12-12.
[^direction]: Kuphaldt, *Lessons In Industrial Instrumentation*, Chapter 7, section 7.3, p. 539, with footnote 3. Retrieved 2026-12-12.
[^functional]: Kuphaldt, *Lessons In Industrial Instrumentation*, Chapter 7, section 7.4, "Functional diagrams", pp. 540–543. Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/index.html), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
