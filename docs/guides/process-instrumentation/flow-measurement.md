# Flow measurement

{.lead}
A {gloss}`flow meter` can report volume, mass or standardized volume per unit time, and each meter family measures one of them directly. The main families are differential pressure meters, meters with a linear output, and mass flow meters.

## Volumetric, mass and standardized flow

Volumetric flow is the volume of fluid passing per unit time. Mass flow is the mass passing per unit time. Standardized volumetric flow is the volume a gas would occupy at a reference pressure and temperature, not the line's.[^intro]

Mass flow is mass density times volumetric flow, $W = \rho Q$. For example, 1000 ft³/min of water at 62.4 lbm/ft³ is 62,400 lbm/min.[^mass] Recording density alongside volumetric flow allows mass flow to be calculated as a [derived channel](../derived-channels.md).

Liquids are incompressible, so a volumetric meter reads the same flow before and after a pressure-reducing valve. A gas expands. The book's example reads 430 ft³/min at 250 psig and 736 ft³/min at 140 psig for the same gas flow. A gas flow in volume units means little without its pressure and temperature.[^std]

## Differential pressure flow meters

A differential pressure (DP) meter forces the fluid to speed up or slow down, then measures the pressure difference that results. Orifice plates, venturi tubes, flow nozzles, V-cones, pipe elbows and Pitot tubes all work this way, and one relationship covers them all:[^dp]

$$Q = k \sqrt{\frac{\Delta P}{\rho}}$$

Here $k$ condenses the element's geometry, and its value depends on the units used.[^vol]

The orifice plate is the most common element. It is a metal plate with a hole, clamped between two pipe flanges. The fluid narrows to a minimum cross-section just past the plate, the vena contracta, where the pressure is lowest.[^orifice] Flange taps are the most popular tap location on large pipes in the United States, because the flanges can be made with the tap holes already drilled. Small pipes need corner taps, because the vena contracta is too close to the plate for a downstream flange tap.[^taps]

```{figure} figures/flow-measurement-orifice.svg
:figclass: fig-dark
:alt: A pipe with an orifice plate between two flanges. The flow narrows to the vena contracta after the plate. Taps upstream and downstream of the plate connect to the H and L sides of a DP transmitter.
:width: 80%

An orifice plate with flange taps. The fluid is at its lowest pressure at the vena contracta.
```

```{figure} figures/flow-measurement-orifice-light.svg
:figclass: fig-light
:alt: A pipe with an orifice plate between two flanges. The flow narrows to the vena contracta after the plate. Taps upstream and downstream of the plate connect to the H and L sides of a DP transmitter.
:width: 80%

An orifice plate with flange taps. The fluid is at its lowest pressure at the vena contracta.
```

Installation sets the accuracy. Elbows, tees, valves and pumps distort the velocity profile, so a DP element is best placed upstream of them where possible, with straight pipe on both sides. One gas-metering standard calls for upward of 145 pipe diameters upstream of an orifice plate.[^install]

## Square-root extraction: reading a DP signal as flow

Doubling the flow quadruples the pressure drop, so a DP transmitter's signal follows flow squared. Something in the loop must take the square root, either a transmitter with square-root output or the receiving instrument, but only one of them. The book describes installations where both did, which makes the signal a fourth root of the pressure and is as wrong as no correction.[^sqrt]

```{figure} figures/flow-measurement-square-root.svg
:figclass: fig-dark
:alt: Two plots. On the left, differential pressure rises with the square of flow, so 50 percent flow gives 25 percent differential pressure. On the right, a square-root function maps 25 percent differential pressure back to 50 percent flow.
:width: 90%

The flow element squares the flow. The square-root function undoes it.
```

```{figure} figures/flow-measurement-square-root-light.svg
:figclass: fig-light
:alt: Two plots. On the left, differential pressure rises with the square of flow, so 50 percent flow gives 25 percent differential pressure. On the right, a square-root function maps 25 percent differential pressure back to 50 percent flow.
:width: 90%

The flow element squares the flow. The square-root function undoes it.
```

In an example, a DP transmitter ranged 0 to 150 in. W.C. on an orifice that passes 300 GPM at full range has the 4–20 mA output in the table, with and without square-root output. [Sensors and instrumentation](../sensors-and-instrumentation.md) covers the current loop.

| Flow (GPM) | ΔP (in. W.C.) | With square root (mA) | Without (mA) |
|---:|---:|---:|---:|
| 300.0 | 150.0 | 20.00 | 20.00 |
| 212.1 | 75.0 | 15.31 | 12.00 |
| 150.0 | 37.5 | 12.00 | 8.00 |
| 100.0 | 16.7 | 9.33 | 5.78 |
| 0.0 | 0.0 | 4.00 | 4.00 |

With square-root output, 12 mA means 150 GPM. Without it, 150 GPM gives 8 mA, which a receiver ranged 0 to 300 GPM reads as 75 GPM.[^sqrt]

The same square law limits the low end. At 100 GPM the pressure drop is 16.7 in. W.C. A 0.25 in. W.C. error, such as a worn plate edge or uneven liquid in the impulse tubes, changes the flow reading by about 0.75%. At 300 GPM the same error changes it by about 0.08%. Because of this, the book puts the practical turndown of a DP meter at about 3:1, or up to 10:1 on a good installation with a modern DP transmitter.[^turndown] [Measurement quality](../measurement-quality.md) covers how errors combine.

## Meters with a linear output

### Rotameters

A rotameter holds a float in a tapered tube. Flow lifts the float until the pressure force on it equals its weight, so the float's position on the scale shows the flow. Most rotameters only indicate locally. They are common as purge-flow indicators.[^rota]

### Turbine flow meters

A turbine meter spins a free-running wheel, and a pickup coil produces pulses at a rate $f = kQ$, with $k$ in pulses per gallon. Counting pulses totals the volume. Swirl changes the wheel speed, so a typical installation has 20 pipe diameters of straight pipe upstream and 5 downstream.[^turb]

### Vortex flow meters

A vortex meter puts a bluff body in the flow. It sheds vortices at a frequency proportional to velocity, so it also follows $f = kQ$. It has no moving parts. Below a certain flow rate the vortices stop forming and its output falls to zero, so it suits flows that never run down to zero. Typical straight pipe is 10 diameters upstream and 5 downstream.[^vortex]

### Magnetic flow meters

A magnetic meter measures the voltage that a conductive liquid induces as it crosses a magnetic field. For a round pipe, $Q = k \pi d E / (4B)$, which is linear. The liquid must conduct, the pipe must be full, and the flowtube must be grounded. Gases do not work.[^mag]

```{figure} figures/flow-measurement-magnetic.svg
:figclass: fig-dark
:alt: Cross-section of a flowtube. A vertical magnetic field between north and south poles crosses the liquid, which flows into the page. Electrodes at the left and right sides connect to a voltmeter that reads the induced voltage E. The equations for E and Q are listed beside it.
:width: 80%

A magnetic flowtube in cross-section. The liquid moves into the page, and the electrodes pick up the induced voltage.
```

```{figure} figures/flow-measurement-magnetic-light.svg
:figclass: fig-light
:alt: Cross-section of a flowtube. A vertical magnetic field between north and south poles crosses the liquid, which flows into the page. Electrodes at the left and right sides connect to a voltmeter that reads the induced voltage E. The equations for E and Q are listed beside it.
:width: 80%

A magnetic flowtube in cross-section. The liquid moves into the page, and the electrodes pick up the induced voltage.
```

The open bore of a magnetic meter adds almost no pressure loss and tolerates solids. Typical straight pipe is 5 diameters upstream and 3 downstream.[^mag]

### Ultrasonic flow meters

An ultrasonic meter sends sound through the fluid. A Doppler meter measures the frequency shift of echoes from bubbles or particles, so it needs them and works only on liquids. Its calibration also depends on the speed of sound in the fluid. A transit-time meter compares the travel time of pulses with and against the flow. It is immune to changes in the speed of sound, but needs a fluid free of bubbles and particles. It can also be used on gas.[^us]

### Positive displacement flow meters

A positive displacement meter passes a fixed volume per cycle, so counting cycles gives the total volume. It needs a clean fluid, handles viscous fluids, and needs no straight pipe.[^pd]

## Mass flow meters

### Coriolis flow meters

A Coriolis meter vibrates the flow tubes at their resonant frequency. That frequency indicates the fluid's density. The twist of the tubes, measured as a phase shift between two points, is proportional to mass flow. One meter therefore reports both. Its main drawback is its high initial cost.[^cor]

### Thermal mass flow meters

A thermal meter places a heated element in the flow and measures how much heat the moving fluid carries away, which depends on mass flow.[^thermal]

### Pressure and temperature compensation

A DP, turbine or ultrasonic meter can be compensated with pressure and temperature measurements instead of a mass flow meter being bought. The book notes that this takes more calibration effort to keep accurate.[^mass]

## Choosing a flow meter

| Meter | Output | Fits | Avoid for |
|---|---|---|---|
| DP (orifice, venturi) | ΔP, needs a square root | Liquids and gases | A wide flow range |
| Rotameter | Float position | Local indication, purge flow | Remote signals |
| Turbine | Pulse frequency | A wide flow range, totalizing | Swirl without straight pipe |
| Vortex | Pulse frequency | Erratic flows, no moving parts | Flow that runs down to zero |
| Magnetic | Voltage | Conductive liquids with solids | Gases, oils, deionized water, part-full pipes |
| Doppler ultrasonic | Frequency shift | Dirty liquids, slurries | Gases, clean liquids |
| Transit-time ultrasonic | Time difference | Clean liquids and gases | Bubbles, particles |
| Positive displacement | Count of cycles | Clean, viscous fluids | Abrasive fluids |
| Coriolis | Tube twist and frequency | Mass flow and density | Low-density gases, mixed-phase flows |

## Questions

### How does a differential pressure flow meter work?

It forces the fluid to speed up or slow down, then measures the pressure difference that results. Orifice plates, venturi tubes, flow nozzles, V-cones, pipe elbows and Pitot tubes all work this way.[^dp]

### Why does a DP flow signal need a square root?

Doubling the flow quadruples the pressure drop, so a DP transmitter's signal follows flow squared. Either the transmitter or the receiving instrument takes the square root, but only one of them.[^sqrt]

### What is the turndown of a DP flow meter?

The source puts the practical turndown of a DP meter at about 3:1, or up to 10:1 on a good installation with a modern DP transmitter.[^turndown]

### How does a vortex flow meter work?

A bluff body in the flow sheds vortices at a frequency proportional to velocity. The meter has no moving parts. Below a certain flow rate the vortices stop forming and its output falls to zero.[^vortex]

### How does a magnetic flow meter work?

It measures the voltage that a conductive liquid induces as it crosses a magnetic field. The liquid must conduct, the pipe must be full, and the flowtube must be grounded. Gases do not work.[^mag]

### What is the difference between volumetric flow and mass flow?

Volumetric flow is the volume of fluid passing per unit time, and mass flow is the mass passing per unit time.[^intro] Mass flow is mass density times volumetric flow.[^mass]

## Further reading

- Tony Kuphaldt, [*Lessons In Industrial Instrumentation*](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), chapter 22, "Continuous fluid flow measurement". It also covers laminar and insertion meters, weirs and flumes, and weighfeeders.
- [Pressure measurement](pressure-measurement.md) covers the DP transmitter that a DP flow meter relies on.
- [Control valves](control-valves.md) covers the element that usually sits downstream of a flow meter in a flow loop.

## References

[^intro]: Tony R. Kuphaldt, [*Lessons In Industrial Instrumentation*](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), version 2.33, chapter 22, "Continuous fluid flow measurement", introduction. Retrieved 2026-12-12.
[^mass]: Kuphaldt, chapter 22, "True mass flowmeters". Retrieved 2026-12-12.
[^std]: Kuphaldt, chapter 22, "Standardized volumetric flow". Retrieved 2026-12-12.
[^dp]: Kuphaldt, chapter 22, "Pressure-based flowmeters" and "Venturi tubes and basic principles". Retrieved 2026-12-12.
[^vol]: Kuphaldt, chapter 22, "Volumetric flow calculations". Retrieved 2026-12-12.
[^orifice]: Kuphaldt, chapter 22, "Orifice plates". Retrieved 2026-12-12.
[^taps]: Kuphaldt, chapter 22, "Orifice plates", on pressure tap locations. Retrieved 2026-12-12.
[^install]: Kuphaldt, chapter 22, "Proper installation", including its footnote on API 14.3. Retrieved 2026-12-12.
[^sqrt]: Kuphaldt, chapter 22, "Square-root characterization", including its calibration table for a DP transmitter ranged 0 to 150 in. W.C. The table values, and the receiver reading without square-root output, were recalculated for this page's 300 GPM example. Retrieved 2026-12-12.
[^turndown]: Kuphaldt, chapter 22, "Square-root characterization", on turndown. Retrieved 2026-12-12. The two error percentages are calculated for this page from $Q \propto \sqrt{\Delta P}$: a small pressure error changes the flow by half its fraction of the current $\Delta P$.
[^rota]: Kuphaldt, chapter 22, "Rotameters". Retrieved 2026-12-12.
[^turb]: Kuphaldt, chapter 22, "Turbine flowmeters". Retrieved 2026-12-12.
[^vortex]: Kuphaldt, chapter 22, "Vortex flowmeters". Retrieved 2026-12-12.
[^mag]: Kuphaldt, chapter 22, "Magnetic flowmeters". Retrieved 2026-12-12.
[^us]: Kuphaldt, chapter 22, "Ultrasonic flowmeters". Retrieved 2026-12-12.
[^pd]: Kuphaldt, chapter 22, "Positive displacement flowmeters". Retrieved 2026-12-12.
[^cor]: Kuphaldt, chapter 22, "Coriolis flowmeters". Retrieved 2026-12-12.
[^thermal]: Kuphaldt, chapter 22, "Thermal flowmeters". Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/index.html), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
