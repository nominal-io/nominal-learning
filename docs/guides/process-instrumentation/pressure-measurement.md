# Pressure measurement

{.lead}
Pressure is the force a fluid exerts on each unit of area. Gauges and transmitters measure it directly, and flow, liquid level, density and weight are inferred from it.[^ch19-intro]

The [level](level-measurement.md) and [flow](flow-measurement.md) pages use the same sensors to measure those quantities.

## Gauge, absolute and differential pressure

A pressure value always has a reference. {gloss}`Gauge pressure` is measured against the surrounding air, so 0 PSIG is atmospheric pressure. Absolute pressure is measured against a perfect vacuum, so it is larger by about 14.7 PSI at sea level. Differential pressure is the difference between two applied pressures.[^ch2-systems]

A manometer, a mechanical sensing element or a DP transmitter can measure any of the three. Each has two sides. Venting one side to the atmosphere gives gauge pressure, sealing one side as a vacuum gives absolute pressure, and connecting both sides to the process gives differential pressure.[^ch19-manometers][^ch19-mechanical]

## Manometers

A manometer is a liquid-filled tube. Applied pressure moves the liquid, and the height of the column shows the pressure. This is why pressure is often given in units of liquid height, such as inches of water or inches of mercury.[^ch19-manometers] The height difference between the two columns in a U-tube is the differential pressure. Venting one tube makes it a gauge pressure instrument.

```{figure} figures/pressure-measurement-manometer.svg
:figclass: fig-dark
:alt: A U-tube partly filled with liquid. The greater pressure on the left pushes the left level down and the right level up, and the height difference h shows the pressure difference.
:width: 60%

In a U-tube manometer, the height difference $h$ between the two liquid levels shows the pressure difference.
```

```{figure} figures/pressure-measurement-manometer-light.svg
:figclass: fig-light
:alt: A U-tube partly filled with liquid. The greater pressure on the left pushes the left level down and the right level up, and the height difference h shows the pressure difference.
:width: 60%

In a U-tube manometer, the height difference $h$ between the two liquid levels shows the pressure difference.
```

A well manometer has one wide reservoir and one narrow tube. The liquid level in the reservoir barely moves, so only one column needs reading instead of two. An inclined tube spreads the same vertical change over a longer length of tube, which gives finer resolution at low pressures. The liquid is read at the centerline of the column, whatever the shape of the meniscus.[^ch19-manometers]

**Worked example.** A water manometer reads 30 inches of water column. One PSI is about 27.68 inches of water, so the pressure is $30 / 27.68 = 1.084$ PSI. One PSI is also about 2.036 inches of mercury, so the same pressure reads $1.084 \times 2.036 = 2.207$ inches of mercury on a mercury manometer.[^ch2-hydrostatic] The water figure can be checked with $P = \gamma h$. Water has a weight density of 62.4 lb/ft³ and 30 inches is 2.5 ft, so $P = 62.4 \times 2.5 = 156$ lb/ft². Dividing by 144 in²/ft² gives 1.083 PSI.[^ch2-hydrostatic][^ch2-density]

## Bourdon tubes, bellows and diaphragms

A bellows, a diaphragm or a Bourdon tube turns fluid pressure into force. Unrestrained, each one also moves in proportion to the pressure.[^ch19-mechanical] A Bourdon tube is a curved metal tube. Pressure inside it tries to straighten the tube, and the motion of the tip drives a pointer through a link and gears. Most pressure gauges use a Bourdon tube, and most pressure transmitters use a diaphragm.[^ch19-mechanical]

```{figure} figures/pressure-measurement-bourdon-tube.svg
:figclass: fig-dark
:alt: A C-shaped Bourdon tube fixed at a socket. Pressure inside makes the tip move outward, and a link and gears turn the pointer on a dial.
:width: 70%

In a Bourdon tube gauge, rising pressure straightens the tube, and a link and gears turn the pointer.
```

```{figure} figures/pressure-measurement-bourdon-tube-light.svg
:figclass: fig-light
:alt: A C-shaped Bourdon tube fixed at a socket. Pressure inside makes the tip move outward, and a link and gears turn the pointer on a dial.
:width: 70%

In a Bourdon tube gauge, rising pressure straightens the tube, and a link and gears turn the pointer.
```

A transmitter can also pair a Bourdon tube or bellows with a potentiometer, LVDT or Hall effect sensor. That design is simpler and cheaper, but the large motion adds friction and backlash, which show up as {gloss}`hysteresis` and {gloss}`deadband`.[^ch19-adaptations] [Measurement quality](../measurement-quality.md) covers both errors.

## Electrical pressure sensors

An electrical element converts a very small diaphragm motion into a signal. A transmitter then sends that signal as 4–20 mA or as a digital value, as [Sensors and instrumentation](../sensors-and-instrumentation.md) describes.[^ch19-electrical]

### Piezoresistive pressure sensors

A strain gauge bonded to a diaphragm changes resistance as the diaphragm bends, and a bridge circuit converts the change into a voltage proportional to the pressure. Silicon gauges are more linear and fatigue less than metal ones. An over-stressed silicon gauge fails completely, so the failure is evident. An over-stressed metal gauge loses accuracy and can look as if it still works.[^ch19-piezo]

### Differential capacitance pressure sensors

A taut sensing diaphragm sits between two stationary plates. Pressure moves it toward the low-pressure side, which narrows one gap and widens the other. Capacitance is inversely proportional to the gap, so a detector circuit reads the difference between the two capacitances as differential pressure.[^ch19-capacitance]

```{figure} figures/pressure-measurement-dp-cell.svg
:figclass: fig-dark
:alt: Two isolating diaphragms transfer pressure through fill fluid to a sensing diaphragm between two stationary plates. The sensing diaphragm bows toward the low-pressure side, narrowing that gap and raising its capacitance.
:width: 80%

A differential capacitance cell. The sensing diaphragm moves toward the low-pressure plate, which raises that capacitance and lowers the other.
```

```{figure} figures/pressure-measurement-dp-cell-light.svg
:figclass: fig-light
:alt: Two isolating diaphragms transfer pressure through fill fluid to a sensing diaphragm between two stationary plates. The sensing diaphragm bows toward the low-pressure side, narrowing that gap and raising its capacitance.
:width: 80%

A differential capacitance cell. The sensing diaphragm moves toward the low-pressure plate, which raises that capacitance and lowers the other.
```

The two isolating diaphragms pass pressure to the sensing diaphragm through a liquid fill fluid. The fill fluid keeps the process fluid away from the sensor, and it gives the capacitors a constant dielectric. When pressure is too high, the isolating diaphragm flattens against the frame and stops moving, which protects the sensing diaphragm.[^ch19-capacitance] The book notes that most modern pressure transmitters use a fill fluid, including piezoresistive ones.[^ch19-piezo]

### Resonant pressure sensors

The natural frequency of a tensed string is $f = \frac{1}{2L}\sqrt{F_T/\mu}$, where $L$ is the length, $F_T$ the tension and $\mu$ the mass per unit length. Pressure on a diaphragm changes the tension, so the frequency indicates pressure. The relationship is nonlinear, and the transmitter linearizes it. Doubling the force raises the frequency by a factor of $\sqrt{2}$.[^ch19-resonant] One commercial design uses two silicon resonators near 90 kHz. One is tensed and the other compressed, and the frequency difference gives the pressure. A counter measures frequency directly, so this design needs no analog-to-digital converter.[^ch19-resonant]

## Differential pressure transmitters

A differential pressure (DP) transmitter has a high port (H) and a low port (L). Its output depends only on the difference between them. Tubes called impulse lines connect the ports to the process.[^ch19-dp]

Connecting H upstream and L downstream of a filter measures the pressure drop across it, and a clogged filter raises the output. The line pressure does not matter: a drop of 1 PSI reads the same at 10 PSI as at 10,000 PSI. Connecting H to a vessel and venting L to the atmosphere makes the transmitter read gauge pressure.[^ch19-dp]

A three-valve manifold sits between the impulse lines and the transmitter. It has two block valves and an equalizing valve. In normal operation the block valves are open and the equalizing valve is shut. Isolating the transmitter follows a fixed order: the high-side block valve closes, the equalizing valve opens, the low-side block valve closes, and the bleed valve opens last. This order keeps a high differential pressure from reaching the sensor.[^ch19-manifold]

## Pulsation and pressure snubbers

Pulsating pressure, such as at the discharge of a piston pump, wears and fatigues mechanical sensors. A glycerin or oil fill damps the gauge mechanism, but not high-amplitude pulsation. A snubber, such as a partly open needle valve in front of the gauge, restricts flow in and out of the sensing element. Together with the element's fluid capacitance, it forms a low-pass filter, like an RC filter smoothing a voltage.[^ch19-pulsation]

## Questions

### What is the difference between PSIG and PSIA?

PSIG is gauge pressure, measured against the surrounding air, so 0 PSIG is atmospheric pressure. PSIA is absolute pressure, measured against a perfect vacuum, so it is larger by about 14.7 PSI at sea level.[^ch2-systems]

### How does a Bourdon tube work?

A Bourdon tube is a curved metal tube. Pressure inside it tries to straighten the tube, and the motion of the tip drives a pointer through a link and gears.[^ch19-mechanical]

### What does a differential pressure transmitter measure?

The difference between the pressures at its high port and its low port. The line pressure does not matter: a drop of 1 PSI reads the same at 10 PSI as at 10,000 PSI.[^ch19-dp]

### How does a piezoresistive pressure sensor work?

A strain gauge bonded to a diaphragm changes resistance as the diaphragm bends, and a bridge circuit converts the change into a voltage proportional to the pressure.[^ch19-piezo]

### What does a pressure snubber do?

A snubber, such as a partly open needle valve in front of a gauge, restricts flow in and out of the sensing element. Together with the element's fluid capacitance, it forms a low-pass filter that damps pulsation.[^ch19-pulsation]

## Further reading

- The book's chapter, ["Continuous pressure measurement"](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), also covers force-balance transmitters and more accessories.
- [Level measurement](level-measurement.md) and [flow measurement](flow-measurement.md) show how a DP transmitter infers those quantities.
- [Sensors and instrumentation](../sensors-and-instrumentation.md) covers 4–20 mA loops.

## References

[^ch19-intro]: Tony R. Kuphaldt, [*Lessons In Industrial Instrumentation*](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), version 2.33, chapter 19, "Continuous pressure measurement", introduction. Retrieved 2026-12-12.
[^ch19-manometers]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 19, section 19.1, "Manometers". Retrieved 2026-12-12.
[^ch19-mechanical]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 19, section 19.2, "Mechanical pressure elements". Retrieved 2026-12-12.
[^ch19-electrical]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 19, section 19.3, "Electrical pressure elements", introduction. Retrieved 2026-12-12.
[^ch19-piezo]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 19, section 19.3.1, "Piezoresistive (strain gauge) sensors". Retrieved 2026-12-12.
[^ch19-capacitance]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 19, section 19.3.2, "Differential capacitance sensors". Retrieved 2026-12-12.
[^ch19-resonant]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 19, section 19.3.3, "Resonant element sensors". Retrieved 2026-12-12.
[^ch19-adaptations]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 19, section 19.3.4, "Mechanical adaptations". Retrieved 2026-12-12.
[^ch19-dp]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 19, section 19.5, "Differential pressure transmitters", subsections 19.5.1 and 19.5.2. Retrieved 2026-12-12.
[^ch19-manifold]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 19, section 19.6.1, "Valve manifolds". Retrieved 2026-12-12.
[^ch19-pulsation]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 19, section 19.6.3, "Pressure pulsation damping". Retrieved 2026-12-12.
[^ch2-systems]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 2, "Physics", section 2.11.5, "Systems of pressure measurement". Retrieved 2026-12-12.
[^ch2-hydrostatic]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 2, "Physics", section 2.11.2, "Pascal's Principle and hydrostatic pressure". Retrieved 2026-12-12.
[^ch2-density]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 2, "Physics", section 2.11.3, "Fluid density expressions", which gives the density of water as 62.4 lb/ft³. Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/index.html), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
