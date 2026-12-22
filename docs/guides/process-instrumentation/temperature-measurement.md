# Temperature measurement

{.lead}
A temperature sensor turns heat into a resistance, a voltage, a pressure or a light intensity. The range, the accuracy and the wiring each sensor needs decide where it fits.

Contact methods include the {gloss}`RTD` and the {gloss}`thermocouple`, and a thermowell changes how fast a contact sensor responds. [Sensors and instrumentation](../sensors-and-instrumentation.md) covers how a DAQ reads these signals.

## What each sensor measures

Mechanical sensors turn expansion into motion. A bimetal strip bends because its two metals expand by different amounts, and that bending moves a pointer or a switch.[^bimetal] A filled-bulb system seals a fluid in a bulb and measures the pressure or volume change as the bulb warms. Filled-bulb sensors are seldom used in industry now because electrical sensors work better.[^bulb]

The electrical and non-contact sensors differ in what changes and where they fit:

| Sensor | What changes | Fits where |
|---|---|---|
| Thermistor | Resistance, strongly and nonlinearly | Narrow ranges where high accuracy isn't needed |
| RTD | Resistance, slightly and nearly linearly | Wide ranges that need good accuracy |
| Thermocouple | A voltage from two dissimilar metals | Rugged service and very wide ranges |
| Non-contact sensor | Radiated infrared energy | Surfaces that cannot or should not be touched |

## RTDs and thermistors

An RTD is a fine wire of platinum or copper whose resistance rises with temperature. A thermistor is made of metal oxide, and it is far more sensitive but far less linear.[^rtd] Industrial RTDs are most often 100 Ω at 0 °C, and 1000 Ω is also common.[^rtdvalues]

The linear approximation is $R_T = R_{ref}[1 + \alpha(T - T_{ref})]$. For a 100 Ω platinum RTD with $\alpha = 0.00392$ at 35 °C:

$$R_T = 100\ \Omega \times [1 + 0.00392 \times (35 - 0)] = 113.72\ \Omega$$

The Callendar-van Dusen equation fits the curve better, and published tables for each RTD type capture the nonlinearity without any math. A value that falls between two table entries is found by interpolation.[^rtdvalues]

Measuring an RTD means passing current through it, which heats it by $P = I^2R$ and reads high. Lower current reduces the error but also reduces the signal. Some instruments pulse the current and sample only while it flows, which works when the temperature changes slowly.[^selfheat]

## 2-wire, 3-wire and 4-wire RTD wiring

A 100 Ω RTD has so little resistance that the lead wires matter. Two 1 Ω wires add 2 Ω to a 100 Ω element, which is 1.96% of the 102 Ω the instrument sees. The same wires are 0.004% of a 50 kΩ thermistor.[^wiring] With the book's linear formula and $\alpha = 0.00392$, the RTD changes 0.392 Ω per °C, so 2 Ω of wire reads about 5 °C high.

```{figure} figures/temperature-measurement-rtd-wiring.svg
:figclass: fig-dark
:alt: Three schematics of an instrument connected to an RTD. The two-wire circuit has two current-carrying wires, each with 1 ohm of resistance. The three-wire circuit adds one sense wire, and the four-wire circuit adds two.
:width: 80%

Two-, three- and four-wire RTD connections. Sense wires carry no current.
```

```{figure} figures/temperature-measurement-rtd-wiring-light.svg
:figclass: fig-light
:alt: Three schematics of an instrument connected to an RTD. The two-wire circuit has two current-carrying wires, each with 1 ohm of resistance. The three-wire circuit adds one sense wire, and the four-wire circuit adds two.
:width: 80%

Two-, three- and four-wire RTD connections. Sense wires carry no current.
```

A four-wire connection removes the error. Two wires carry a known current and two other wires sense the voltage across the RTD, so lead resistance doesn't enter the reading. A three-wire connection saves a wire by assuming the two current-carrying wires have equal resistance. If they don't, the reading is off.[^wiring] [RTD wiring in Python](rtd-wiring.md) computes the error of each connection.

The sense wires must run all the way to the RTD. A jumper between a transmitter's sense and current terminals makes a three-wire or four-wire transmitter act like a two-wire one. Paralleling two wires of a four-wire cable on a three-wire RTD unbalances the current path.[^wiring]

## Thermocouples

Two dissimilar metals joined at one end make a voltage that tracks the temperature of that junction. Connecting the other ends to an instrument always creates a second dissimilar-metal junction. In an iron and copper circuit, the instrument's copper leads meet the iron at a reference junction, and its voltage opposes the measurement junction's.[^tc]

```{figure} figures/temperature-measurement-thermocouple.svg
:figclass: fig-dark
:alt: An iron wire and a copper wire meet at junction J1 in the process. At the instrument, the iron wire meets copper at junction J2, which opposes J1, and the copper wire meets copper at J3, which makes no voltage. An optional compensation source cancels J2.
:width: 85%

A thermocouple circuit. The meter reads the voltage of J1 minus the voltage of J2, plus any compensation.
```

```{figure} figures/temperature-measurement-thermocouple-light.svg
:figclass: fig-light
:alt: An iron wire and a copper wire meet at junction J1 in the process. At the instrument, the iron wire meets copper at junction J2, which opposes J1, and the copper wire meets copper at J3, which makes no voltage. An optional compensation source cancels J2.
:width: 85%

A thermocouple circuit. The meter reads the voltage of J1 minus the voltage of J2, plus any compensation.
```

The meter therefore reads $V_{J1} - V_{J2}$, so a thermocouple measures a temperature difference. The reference junction is also called the cold junction, though it can be warmer than the measurement junction.[^tc] Extra metals in the circuit, such as terminal screws, solder and circuit-board traces, add junctions. If the junctions at the instrument are all at one temperature, they act together as a single reference junction of the thermocouple's two wire metals.[^imm]

Thermocouple types differ in wire metals, range and the atmospheres they survive. The book lists type T from about −300 to 700 °F, type J from 32 to 1400 °F and type K from 32 to 2300 °F. These ranges are approximate and shrink when higher accuracy is required. In the US and Canada the negative wire is always red, but other countries use other color codes.[^types]

### Cold-junction compensation

Reading a type K thermocouple by hand adds the reference junction's voltage to the meter reading and looks up the total. With 14.30 mV on the meter and 73 °F at the instrument:

1. A type K junction at 73 °F produces 0.910 mV.
2. The measurement junction produced 14.30 + 0.910 = 15.21 mV.
3. The type K table gives 15.203 mV at 701 °F and 15.226 mV at 702 °F, so 15.21 mV is about 701.3 °F.[^cjc]

Instruments do this automatically. A hardware circuit inserts an equal and opposite voltage, found from a thermistor or RTD at the terminals. A digital transmitter digitizes the difference voltage, then adds the equivalent voltage for the terminal temperature in software. Software compensation works for any thermocouple type that has a lookup table.[^cjc] [Cold-junction compensation in Python](cold-junction-compensation.md) works through it with the NIST type K functions.

## Non-contact temperature sensors

Every object above absolute zero radiates energy, and the radiated power is proportional to the fourth power of absolute temperature. Doubling the absolute temperature of a target gives 16 times the energy at the sensor.[^ir] That nonlinearity limits good accuracy to narrow ranges.

Non-contact sensors read only surface temperature. The reading also depends on the surface's emittance, so the sensor must be calibrated for the target. Reflective surfaces and transparent materials give wrong readings, because the sensor sees what they reflect or what lies behind them. If the target fills the sensor's field of view, the reading doesn't change with distance. Thermal imagers use an array of such sensors to show hot spots on equipment that cannot be touched.[^ir]

## Thermowells

A thermowell is a pressure-tight sheath that extends into a pipe or vessel. The sensor can be replaced without depressurizing the process.[^well]

```{figure} figures/temperature-measurement-thermowell.svg
:figclass: fig-dark
:alt: A closed-bottom tube called a thermowell passes through a pipe wall into the process fluid. A temperature sensor sits inside it with its tip in contact with the bottom of the well, and a connection head sits outside the pipe.
:width: 70%

A sensor inside a thermowell.
```

```{figure} figures/temperature-measurement-thermowell-light.svg
:figclass: fig-light
:alt: A closed-bottom tube called a thermowell passes through a pipe wall into the process fluid. A temperature sensor sits inside it with its tip in contact with the bottom of the well, and a connection head sits outside the pipe.
:width: 70%

A sensor inside a thermowell.
```

The well's mass slows the sensor's response. An air gap between the sensor tip and the bottom of the well adds a second lag, and enough lag can destabilize a feedback loop.[^well] [PID control](../pid-control.md) shows how lag affects a loop.

## RTD vs thermocouple: choosing a sensor

The temperature range narrows the choice first. Bimetal and filled-bulb sensors suit low temperatures and short distances. Thermocouples are the most rugged and cover the widest range. RTDs are more fragile but more linear, and need no reference junction. Optical sensors are the only practical choice for live electrical equipment. For contact sensors in a corrosive process, the thermowell and thermocouple metals are chosen to resist the chemistry.[^suit]

## Questions

### What is the difference between an RTD and a thermocouple?

An RTD is a fine wire whose resistance rises with temperature.[^rtd] A thermocouple is two dissimilar metals joined at one end, and it makes a voltage that tracks the temperature of that junction.[^tc] Thermocouples are the most rugged and cover the widest range. RTDs are more fragile but more linear, and need no reference junction.[^suit]

### What is cold-junction compensation?

A thermocouple circuit has a second junction at the instrument, the reference or cold junction, and its voltage opposes the measurement junction's.[^tc] Cold-junction compensation adds that voltage back. A hardware circuit inserts an equal and opposite voltage, found from a thermistor or RTD at the terminals, and a digital transmitter adds it in software.[^cjc] See [Cold-junction compensation](#cold-junction-compensation).

### Why does an RTD have three or four wires?

The extra wires remove the error from lead resistance. In a four-wire connection, two wires carry a known current and two sense the voltage across the RTD, so lead resistance doesn't enter the reading. A three-wire connection saves a wire by assuming the two current-carrying wires have equal resistance.[^wiring]

### What is a thermowell?

A thermowell is a pressure-tight sheath that extends into a pipe or vessel, so the sensor can be replaced without depressurizing the process. Its mass slows the sensor's response.[^well]

### Which thermocouple wire is red?

In the US and Canada the negative wire is always red. Other countries use other color codes.[^types]

## Further reading

- Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), chapter 21, "Continuous temperature measurement."
- [Measurement quality](../measurement-quality.md) covers accuracy, error and calibration.
- [Pressure measurement](pressure-measurement.md) covers the pressure elements that filled-bulb systems use.

## References

[^bimetal]: Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), chapter 21, "Bi-metal temperature sensors." Retrieved 2026-12-12.
[^bulb]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, "Filled-bulb temperature sensors." Retrieved 2026-12-12.
[^rtd]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, "Thermistors and Resistance Temperature Detectors (RTDs)." Retrieved 2026-12-12.
[^rtdvalues]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, "Temperature coefficient of resistance (α)," which gives the linear formula, the 113.72 Ω example, the Callendar-van Dusen equation, tables and common reference resistances. Retrieved 2026-12-12.
[^selfheat]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, "Self-heating error." Retrieved 2026-12-12.
[^wiring]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, "Two-wire RTD circuits," "Four-wire RTD circuits," "Three-wire RTD circuits" and "Proper RTD sensor connections." The 5 °C estimate applies the chapter's linear formula to its 2 Ω of wire resistance. Retrieved 2026-12-12.
[^tc]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, "Thermocouples" and "Dissimilar metal junctions." Retrieved 2026-12-12.
[^imm]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, "Law of Intermediate Metals." Retrieved 2026-12-12.
[^types]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, "Thermocouple types." Retrieved 2026-12-12.
[^cjc]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, "Manually interpreting thermocouple voltages," "Reference junction compensation" and "Software compensation." Retrieved 2026-12-12.
[^ir]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, "Non-contact temperature sensors," including "Emissivity" and "Thermal imaging." Retrieved 2026-12-12.
[^well]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, "Temperature sensor accessories." Retrieved 2026-12-12.
[^suit]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, "Process/instrument suitability." Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/index.html), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
