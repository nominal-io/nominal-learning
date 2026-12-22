# Level measurement

{.lead}
A level instrument infers the height of a liquid or solid in a vessel from pressure, buoyancy, weight, capacitance, radiation or the travel time of a wave. Each method depends on a different property of the process, and that property decides where the method fits.

## What each method depends on

A method fits a process when the property it depends on stays controlled. A hydrostatic instrument needs a known liquid density, and an echo instrument needs a known wave speed above the liquid. Weight measurement needs neither, but it needs a vessel that can sit on load cells.

| Method | What it senses | What it depends on |
|---|---|---|
| Hydrostatic pressure | Pressure at the bottom of the liquid | Liquid density, and any gas pressure above the liquid |
| Displacer | Buoyant force on a submerged body | Liquid density |
| Echo (ultrasonic, radar) | Travel time of a wave to the surface | Wave speed in the vapor space |
| Weight | Weight of the whole vessel | Known tare weight |
| Capacitive | Capacitance of a probe | Permittivity of the process material |
| Radiation | Attenuation or backscatter of radiation | How strongly the process material attenuates or scatters it |

## Sight glasses and floats

A sight glass is a clear tube that shows the liquid level in the vessel, as a manometer shows pressure. Plants often keep one beside an electronic instrument so an operator can check the instrument by eye. A dirty liquid or a thermal shock can make a glass tube useless or break it. A magnetic float gauge replaces the glass with a non-magnetic metal tube, and flags outside the tube show where the float is.[^k-gauge]

A float rides on the surface. A winch or a spring-loaded reel can track it automatically. A spring-loaded float suits liquids only, because a float resting on a powder or granular solid gets buried as the vessel fills.[^k-float]

## Hydrostatic level measurement

The pressure at the bottom of a liquid column is $P = \rho g h$. It depends on the liquid's density and height, not on the vessel's width or shape.[^k-hydro] A differential pressure transmitter with its high side on the process and its low side open to the atmosphere therefore reads level. [Pressure measurement](pressure-measurement.md) covers the transmitter itself.

The reading is proportional to level only if the density is known and constant. It is proportional to mass regardless of density, as long as the vessel has a constant cross-section.[^k-hydro]

### Zero suppression and elevation

The transmitter is often not level with the 0% point. A transmitter below the 0% level sees the liquid in its impulse line, so its lower range value (LRV) is a positive pressure. This is zero suppression. A transmitter above the 0% level usually sees a negative pressure when the vessel is empty, which is zero elevation. Sources disagree on which term means which, so a drawing of the installation removes the ambiguity.[^k-suppress]

A transmitter above the process connection uses a remote seal. An open impulse line can drain, and the calibration depends on that line staying full.[^k-suppress]

### Closed vessels and wet legs

Gas pressure above the liquid adds to the pressure at the bottom, and it changes over time, so it can't be calibrated out. A second impulse line, the compensating leg, runs from the top of the vessel to the transmitter's low port. The gas pressure then acts on both ports and cancels.[^k-comp]

Condensing vapor can fill the leg and make it a wet leg. Its hydrostatic pressure is constant if the fluid in it has a constant density, so a zero shift calibrates it out.[^k-comp]

## Worked example: a vented tank

A vented tank holds a liquid of density 800 kg/m³ with a level range of 0 to 6 m. The transmitter sits 1.5 m below the 0% level, and its impulse line is full of the same liquid. The output is 4 to 20 mA.

The 0% level puts 1.5 m of liquid on the transmitter, and the 100% level puts 7.5 m on it, so with $g = 9.81$ m/s²:[^k-hydro]

$$
\mathrm{LRV} = 800 \times 9.81 \times 1.5 = 11\,772\ \mathrm{Pa} \qquad
\mathrm{URV} = 800 \times 9.81 \times 7.5 = 58\,860\ \mathrm{Pa}
$$

The span is 47.088 kPa. Pressure and output are linear in level, so the midpoint follows:

| Level (m) | Pressure (kPa) | Output (mA) |
|---:|---:|---:|
| 0.0 | 11.772 | 4.0 |
| 3.0 | 35.316 | 12.0 |
| 6.0 | 58.860 | 20.0 |

The transmitter is configured with the LRV and URV above. If the real density differs from 800 kg/m³, every pressure scales by the same ratio, which shifts the level reading. [Sensors and instrumentation](../sensors-and-instrumentation.md) covers scaling a 4–20 mA reading to engineering units.

```{figure} figures/level-measurement-dp.svg
:figclass: fig-dark
:alt: Left, a vented tank with a differential pressure transmitter 1.5 m below the 0% level and a 6 m span, its high port on the tank and its low port vented. Right, a closed tank where a compensating leg joins the top of the tank to the low port.
:width: 90%

A differential pressure transmitter on a vented tank, and on a closed tank with a dry compensating leg. The 0% level is the tank bottom in both.
```

```{figure} figures/level-measurement-dp-light.svg
:figclass: fig-light
:alt: Left, a vented tank with a differential pressure transmitter 1.5 m below the 0% level and a 6 m span, its high port on the tank and its low port vented. Right, a closed tank where a compensating leg joins the top of the tank to the low port.
:width: 90%

A differential pressure transmitter on a vented tank, and on a closed tank with a dry compensating leg. The 0% level is the tank bottom in both.
```

## Displacer level transmitters

A displacer is a sealed metal body too heavy to float. It hangs in a cage that connects to the vessel through two block valves, so the level in the cage matches the level in the vessel. As the level rises, the liquid supports more of the displacer, and a weight-measuring mechanism reads the drop in apparent weight as level.[^k-displ]

The buoyant force depends on the liquid's density, so a density change shifts the reading. Static pressure in the vessel has a negligible effect.[^k-displ] A cageless displacer hangs directly in the vessel. It can't be serviced without depressurizing the vessel, and agitated liquid adds noise to its reading.[^k-displ-cageless]

```{figure} figures/level-measurement-displacer.svg
:figclass: fig-dark
:alt: A vessel joined through two block valves to a vertical cage, with a displacer hanging in the cage from a weight-measuring mechanism and a drain valve below the cage.
:width: 80%

A cage-style displacer instrument. The drain valve empties the cage for service and zero calibration.
```

```{figure} figures/level-measurement-displacer-light.svg
:figclass: fig-light
:alt: A vessel joined through two block valves to a vertical cage, with a displacer hanging in the cage from a weight-measuring mechanism and a drain valve below the cage.
:width: 80%

A cage-style displacer instrument. The drain valve empties the cage for service and zero calibration.
```

## Ultrasonic, radar and guided-wave radar level

An echo instrument times a wave that travels from the top of the vessel to the surface and back. Its reading doesn't depend on the liquid's density.[^k-echo]

An ultrasonic instrument measures the ullage, the empty space above the liquid. With the vessel's total height programmed in, it reports fillage as total height minus ullage. It needs a large difference in sound speed between the gas and the liquid, and a layer of foam weakens the echo.[^k-ultra]

A radar instrument uses microwaves. A non-contact radar sends them through open space from an antenna. A guided-wave radar sends them along a probe, which loses less signal. A single-rod probe tolerates fouling best and a coaxial probe guides the signal best. Fouling on a probe can look like a liquid surface to the transmitter.[^k-radar]

The wave speed in a vapor space is $c/\sqrt{\varepsilon_r}$, where $\varepsilon_r$ is the relative permittivity. If the vapor's temperature or pressure changes a lot, its permittivity changes and the calibration shifts. This is the gas phase effect.[^k-radar]

The strength of the echo depends on the permittivity of the material. The reflected power fraction at an air interface is $R = \left(\frac{\sqrt{\varepsilon_r} - 1}{\sqrt{\varepsilon_r} + 1}\right)^2$. Water ($\varepsilon_r \approx 80$) reflects 63.8% of the power. Gasoline ($\varepsilon_r \approx 2$) reflects 2.94%.[^k-radar] Guided-wave radar is the practical radar choice for liquid-liquid interfaces.[^k-radar]

A radar pulse in air travels at about $2.9979 \times 10^8$ m/s. For 3 m of ullage, the round trip is 6 m, which takes $6 / (2.9979 \times 10^8) \approx 20$ ns.

A magnetostrictive instrument also times a wave, but the wave is a twist pulse in a rod. A magnetic float on the rod creates the pulse at the float's position, so the instrument measures the float's position and not a reflection.[^k-magneto]

```{figure} figures/level-measurement-echo.svg
:figclass: fig-dark
:alt: A radar transmitter above a tank sends a pulse down to the liquid and receives the echo. Brackets mark the ullage above the liquid and the fillage below it. A trace shows the transmitted pulse at time zero and the echo later.
:width: 80%

Ullage, fillage and the timing of a radar echo.
```

```{figure} figures/level-measurement-echo-light.svg
:figclass: fig-light
:alt: A radar transmitter above a tank sends a pulse down to the liquid and receives the echo. Brackets mark the ullage above the liquid and the fillage below it. A trace shows the transmitted pulse at time zero and the echo later.
:width: 80%

Ullage, fillage and the timing of a radar echo.
```

## Weight, capacitance and radiation

A weight-based instrument subtracts the vessel's tare weight from the total weight on its load cells. It measures true mass, for liquids and solids, and needs no conversion from height. The signals of all the load cells are summed, because the weight isn't always shared equally between the supports.[^k-weight]

A capacitive probe uses the capacitance $C = \varepsilon A / d$ between a rod and the vessel wall. A conductive liquid needs a probe with an insulating sheath. The reading depends on the material's permittivity, and the source describes the method as generally used where precision isn't important.[^k-cap]

A radiation instrument places a radioactive source on one side of the vessel and a detector on the other, or measures backscatter through one wall. It gives an approximate level. The source is always active, so maintenance uses a lead shutter with a lockout. Cesium-137 has a half-life of 30 years and drifts less than cobalt-60, whose half-life is 5.3 years, but cobalt-60 penetrates thicker vessels.[^k-rad]

## Questions

### How does hydrostatic level measurement work?

The pressure at the bottom of a liquid column depends on the liquid's density and height, not on the vessel's width or shape. A pressure reading there is proportional to level if the density is known and constant.[^k-hydro]

### What is the difference between zero suppression and zero elevation?

A transmitter below the 0% level sees the liquid in its impulse line, so its lower range value is a positive pressure. This is zero suppression. A transmitter above the 0% level usually sees a negative pressure when the vessel is empty, which is zero elevation. Sources disagree on which term means which.[^k-suppress]

### What is a wet leg?

In a closed vessel, a compensating leg runs from the top of the vessel to the transmitter's low port, so the gas pressure acts on both ports and cancels. Condensing vapor can fill the leg and make it a wet leg. A zero shift calibrates out its hydrostatic pressure if the fluid in it has a constant density.[^k-comp]

### What is guided-wave radar?

A guided-wave radar sends microwaves along a probe instead of through open space, which loses less signal. It is the practical radar choice for liquid-liquid interfaces.[^k-radar]

### Does liquid density affect a level reading?

It does for a hydrostatic instrument and a displacer, which both depend on the liquid's density.[^k-hydro][^k-displ] An echo instrument's reading doesn't depend on the liquid's density.[^k-echo]

## Further reading

- Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), Chapter 20, "Continuous level measurement."
- [Pressure measurement](pressure-measurement.md): the differential pressure transmitter and remote seals used for hydrostatic level.
- [Instrumentation diagrams](instrumentation-diagrams.md): how a level transmitter (LT) and level element (LE) appear on a diagram.
- [Measurement quality](../measurement-quality.md): accuracy, error and calibration.

## References

[^k-gauge]: Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), version 2.33, Chapter 20, "Level gauges (sightglasses)." Retrieved 2026-12-12.
[^k-float]: Kuphaldt, Chapter 20, "Float," including its note on spring-loaded and retracting floats. Retrieved 2026-12-12.
[^k-hydro]: Kuphaldt, Chapter 20, "Hydrostatic pressure," "Pressure of a fluid column." Retrieved 2026-12-12.
[^k-suppress]: Kuphaldt, Chapter 20, "Hydrostatic pressure," "Transmitter suppression and elevation." Retrieved 2026-12-12.
[^k-comp]: Kuphaldt, Chapter 20, "Hydrostatic pressure," "Compensated leg systems." Retrieved 2026-12-12.
[^k-displ]: Kuphaldt, Chapter 20, "Displacement," "Buoyant-force instruments." Retrieved 2026-12-12.
[^k-displ-cageless]: Kuphaldt, Chapter 20, "Displacement," "Buoyant-force instruments," on cageless displacers. Retrieved 2026-12-12.
[^k-echo]: Kuphaldt, Chapter 20, "Echo." Retrieved 2026-12-12.
[^k-ultra]: Kuphaldt, Chapter 20, "Echo," "Ultrasonic level measurement." Retrieved 2026-12-12.
[^k-radar]: Kuphaldt, Chapter 20, "Echo," "Radar level measurement," including the wave speed, gas phase effect and power reflection factor. The 3 m example applies the book's speed of light in air; the arithmetic is this page's. Retrieved 2026-12-12.
[^k-magneto]: Kuphaldt, Chapter 20, "Echo," "Magnetostrictive level measurement." Retrieved 2026-12-12.
[^k-weight]: Kuphaldt, Chapter 20, "Weight." Retrieved 2026-12-12.
[^k-cap]: Kuphaldt, Chapter 20, "Capacitive." Retrieved 2026-12-12.
[^k-rad]: Kuphaldt, Chapter 20, "Radiation." Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/index.html), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
