# Transistors

{.lead}
A transistor uses a small current or voltage at one terminal to control a larger current between two others. It serves as a switch that a logic pin can drive, or as an amplifier.

## Two families

Transistors fall into two groups: bipolar and field-effect.[^bjt-intro] A bipolar junction transistor (BJT) uses a small current to control a large one. A field-effect transistor (FET) uses a voltage. Both groups can switch a load on and off, and both can regulate current somewhere between off and on.[^bjt-switch][^jfet-intro]

## Bipolar transistors

A BJT is a three-layer sandwich of N-type and P-type semiconductor, either NPN or PNP. Its three leads are the emitter, base and collector. The small base current controls the large current between collector and emitter, and the two currents meet in the emitter lead.[^bjt-intro]

NPN and PNP transistors work the same way with every polarity reversed. The arrow on the emitter points the way conventional current flows through the emitter.[^bjt-intro]

```{figure} figures/transistors-symbols.svg
:figclass: fig-dark
:alt: NPN and PNP transistor symbols with base, collector and emitter currents
:width: 70%

NPN and PNP symbols. The arrows beside the leads show conventional current.
```

```{figure} figures/transistors-symbols-light.svg
:figclass: fig-light
:alt: NPN and PNP transistor symbols with base, collector and emitter currents
:width: 70%

NPN and PNP symbols. The arrows beside the leads show conventional current.
```

## Cutoff, active and saturation

With no base current, no collector current flows. The transistor is in *cutoff*, like an open switch. When the base current allows more collector current than the supply and load can deliver, the transistor is in *saturation*, like a closed switch. Between the two is the *active* mode, where the base current limits the collector current to a proportional amount.[^bjt-modes]

The ratio of collector current to base current is the transistor's β, also written h<sub>FE</sub>. β is fixed by the design of the transistor and varies from one unit to the next. It also changes with current, temperature and signal frequency. A transistor advertised at β = 50 can test anywhere from about 30 to 100.[^bjt-beta]

```{figure} figures/transistors-regions.svg
:figclass: fig-dark
:alt: Collector current against collector-emitter voltage for three base currents, showing the saturation, active and cutoff regions
:width: 70%

Each curve is one base current. The collector current stays flat in the active region and drops off in saturation.
```

```{figure} figures/transistors-regions-light.svg
:figclass: fig-light
:alt: Collector current against collector-emitter voltage for three base currents, showing the saturation, active and cutoff regions
:width: 70%

Each curve is one base current. The collector current stays flat in the active region and drops off in saturation.
```

A saturated transistor never reaches zero volts between collector and emitter. The drop is typically a few tenths of a volt, depending on the transistor.[^bjt-amp]

## Switching a load with a logic pin

A small source such as a logic pin can drive the base, and the transistor carries the load current.[^bjt-switch] A 12 V lamp that draws 50 mA, switched by a 3.3 V pin, serves as the example.

1. The base current is sized for the worst case. β can fall to about 30, so the base needs at least 50 mA ÷ 30 = 1.7 mA to hold the transistor in saturation. This example drives it with about twice that.
2. A conducting silicon base-emitter junction drops about 0.7 V.[^bjt-follower] The resistor drops the rest: 3.3 V − 0.7 V = 2.6 V.
3. For a base current of 3.5 mA, the resistor is 2.6 V ÷ 3.5 mA = 743 Ω. The next standard value, 750 Ω, gives 2.6 V ÷ 750 Ω = 3.47 mA.

At 3.47 mA, the base current is about twice the minimum, so the transistor saturates even at β = 30. With the pin low, the base current is zero and the lamp is off. The circuit works only if the logic pin can source 3.5 mA.

```{figure} figures/transistors-lamp-switch.svg
:figclass: fig-dark
:alt: A logic pin drives an NPN transistor through a 750 ohm resistor to switch a 12 V lamp
:width: 70%

An NPN transistor switching a lamp. The 750 Ω resistor sets a base current of about 3.5 mA.
```

```{figure} figures/transistors-lamp-switch-light.svg
:figclass: fig-light
:alt: A logic pin drives an NPN transistor through a 750 ohm resistor to switch a 12 V lamp
:width: 70%

An NPN transistor switching a lamp. The 750 Ω resistor sets a base current of about 3.5 mA.
```

The lamp's power comes from the 12 V supply. The base current only controls it.[^bjt-switch]

## Field-effect transistors

A FET passes current from source to drain, and a voltage between gate and source controls it. The current doesn't cross a PN junction on the way, so FETs are unipolar.[^jfet-intro]

A junction FET (JFET) is normally on. A reverse-biasing voltage at the gate pinches off the channel. The gate junction is reverse-biased, so the JFET draws almost no gate current. Its junction capacitance can hold a charge after the control voltage is removed and keep the JFET off. A bleed resistor from gate to source discharges it.[^jfet-switch]

An insulated-gate FET (IGFET), also called a MOSFET, separates the gate from the channel with a thin layer of insulator. The gate draws no sustained current, and either polarity of gate voltage is safe, because no junction can be forward-biased.[^igfet-depl][^igfet-gain]

Power switching shows the trade-off between the families. A power BJT with β = 20 needs 5 A of base current to carry 100 A. An IGFET needs almost no gate current, but typically drops more voltage than a saturated BJT, and dissipates more power for the same load current. An insulated-gate bipolar transistor (IGBT) combines the two: an IGFET drives a BJT. It has the high current gain of the IGFET and a BJT's low drop, but turns off more slowly.[^igfet-gain]

| | Bipolar (BJT) | Junction FET | Insulated-gate FET |
|---|---|---|---|
| Control | Base current | Gate-source voltage | Gate-source voltage |
| Gate or base current | Required | Almost none | Almost none, apart from brief charging |
| With no control signal | Off | On | Some conduction in the depletion type |

## Further reading

- [Bipolar junction transistors](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_4.html), including the common-emitter, common-collector and common-base amplifiers and amplifier classes.
- [Junction field-effect transistors](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_5.html)
- [Insulated-gate field-effect transistors](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_6.html)
- [Diodes and rectifiers](diodes-and-rectifiers.md) covers the PN junction that every transistor contains.
- [Operational amplifiers](operational-amplifiers.md) and [Logic gates](logic-gates.md) build on transistors.

## References

[^bjt-intro]: Kuphaldt, [Lessons In Electric Circuits, Vol. III, ch. 4, "Bipolar junction transistors"](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_4.html), Introduction. Retrieved 2026-12-12.
[^bjt-switch]: Kuphaldt, [Vol. III, ch. 4](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_4.html), "The transistor as a switch". Retrieved 2026-12-12.
[^bjt-modes]: Kuphaldt, [Vol. III, ch. 4](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_4.html), "Active-mode operation". Retrieved 2026-12-12.
[^bjt-beta]: Kuphaldt, [Vol. III, ch. 4](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_4.html), "Active-mode operation", on β and h<sub>FE</sub>. Retrieved 2026-12-12.
[^bjt-amp]: Kuphaldt, [Vol. III, ch. 4](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_4.html), "The common-emitter amplifier", on the saturation voltage. Retrieved 2026-12-12.
[^bjt-follower]: Kuphaldt, [Vol. III, ch. 4](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_4.html), "The common-collector amplifier", on the 0.7 V base-emitter drop. Retrieved 2026-12-12.
[^jfet-intro]: Kuphaldt, [Vol. III, ch. 5, "Junction field-effect transistors"](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_5.html), Introduction. Retrieved 2026-12-12.
[^jfet-switch]: Kuphaldt, [Vol. III, ch. 5](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_5.html), "The transistor as a switch". Retrieved 2026-12-12.
[^igfet-depl]: Kuphaldt, [Vol. III, ch. 6, "Insulated-gate field-effect transistors"](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_6.html), "Depletion-type IGFETs". Retrieved 2026-12-12.
[^igfet-gain]: Kuphaldt, [Vol. III, ch. 6](https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_6.html), "IGBTs". Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Electric Circuits](https://ibiblio.org/kuphaldt/electricCircuits/index.htm), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
