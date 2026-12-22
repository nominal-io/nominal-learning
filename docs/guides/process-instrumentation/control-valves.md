# Control valves

{.lead}
A control valve throttles a flow when a controller or operator commands it. It has a body that restricts the flow and an actuator that moves the restriction, and its behavior depends on the actuator, the positioner and the pipe it sits in.

## How a control valve works: body and actuator

The valve body holds the parts that throttle the flow, called the trim. The actuator supplies the force that moves them. An on/off valve and a throttling valve often share a body and differ in the actuator, which must hold any position between open and shut.[^intro]

A sliding-stem body moves a plug along a straight line. The globe valve is a popular throttling design: the plug moves toward or away from a stationary seat, and the gap sets the flow. A double-ported globe valve balances the process pressure on two plugs, so the stem needs less force, but it is hard to shut off tightly.[^sliding] Most sliding-stem bodies are direct-acting: the valve opens as the stem is drawn out.[^sliding]

A rotary body turns a shaft instead. It leaves an almost clear path through the pipe when open. A plain ball valve suits on/off service better than throttling, and a segmented ball with a V-shaped notch gives finer control at small openings. A butterfly disk needs a soft seat for tight shut-off, and an offset (eccentric) disk seals tightly even with metal seats.[^rotary]

```{figure} figures/control-valves-valve-actuator.svg
:figclass: fig-dark
:alt: A globe valve with a diaphragm actuator. Air enters below the diaphragm and lifts the stem against a spring. The plug sits on the seat in the valve body.
:width: 60%

A globe valve with a pneumatic diaphragm actuator. Air pressure lifts the stem against the spring, and the spring pushes the plug onto the seat if the air is lost.
```

```{figure} figures/control-valves-valve-actuator-light.svg
:figclass: fig-light
:alt: A globe valve with a diaphragm actuator. Air enters below the diaphragm and lifts the stem against a spring. The plug sits on the seat in the valve body.
:width: 60%

A globe valve with a pneumatic diaphragm actuator. Air pressure lifts the stem against the spring, and the spring pushes the plug onto the seat if the air is lost.
```

## Actuators: fail open and fail closed

A control valve uses a pneumatic, hydraulic, electric or hand actuator. A pneumatic actuator pushes air pressure against a diaphragm or piston, and a spring pushes back. The force is pressure times area, so a larger diaphragm generates more force from the same signal.[^pneumatic] An I/P converter turns a 4–20 mA signal into a 3–15 psi air signal for the actuator. [Sensors and instrumentation](../sensors-and-instrumentation.md) covers the current loop.[^pneumatic]

The spring also sets the position the valve takes when the air is lost. That position depends on the body and the actuator together. A direct-acting body with an actuator that pulls the stem up as pressure rises is air-to-open and fails closed. The same body with an actuator that pushes the stem down is air-to-close and fails open.[^failure] Electric actuators usually stay in their last position when power is lost.[^failure] P&IDs show the failure mode as FO (fail open) or FC (fail closed), or as FL for a valve that fails locked in place.[^failure] The safe state of a system is described under {gloss}`fail-safe`.

## Valve positioners

A pneumatic actuator moves the stem in proportion to air pressure only when no other force acts on the stem. Packing friction and the process pressure on the plug are other forces, so the stem position no longer follows the signal.[^ch27-positioners]

A positioner corrects for them. It measures the stem position, compares it with the command, and changes the actuator pressure until the two agree.[^ch27-positioners] This is a control loop inside the valve: the command is the {gloss}`setpoint`, the stem position is the process variable, and the air pressure is the manipulated variable.[^ch27-positioners] The controller that sends the command is covered in [PID control](../pid-control.md).

```{figure} figures/control-valves-positioner-loop.svg
:figclass: fig-dark
:alt: A process controller sends a command to a summing junction. The positioner sets air pressure to the actuator and valve. The stem position returns to the junction.
:width: 90%

A positioner as a control loop. Friction and the force of the process on the plug disturb the actuator and valve, and the positioner works against them.
```

```{figure} figures/control-valves-positioner-loop-light.svg
:figclass: fig-light
:alt: A process controller sends a command to a summing junction. The positioner sets air pressure to the actuator and valve. The stem position returns to the junction.
:width: 90%

A positioner as a control loop. Friction and the force of the process on the plug disturb the actuator and valve, and the positioner works against them.
```

## Valve sizing with Cv

A valve's flow coefficient, Cv, is the flow of water in gallons per minute (GPM) that passes with a pressure drop of 1 psi. Kv is the metric version, in cubic meters per hour at a drop of 1 bar.[^cv] For a liquid:

$$Q = C_v \sqrt{\frac{P_1 - P_2}{G_f}}$$

$Q$ is the flow in GPM, $P_1 - P_2$ is the pressure drop in psi, and $G_f$ is the specific gravity of the liquid.[^cv] Cv works like an electrical conductance: it relates flow to pressure drop, and it doesn't cap the flow.[^sizing] Cv also changes with stem position, from the rated value fully open to zero when shut.[^sizing] The formula gives approximate values, and manufacturers' sizing software accounts for more factors.[^cv]

A water line that must pass 60 GPM with 9 psi across the valve needs $C_v = 60 / \sqrt{9 / 1} = 20$. For a liquid with $G_f$ = 0.8 at the same flow and drop, $C_v = 60 / \sqrt{9 / 0.8} = 17.9$. The result is the minimum full-open Cv, and a much larger valve causes its own problems. It runs mostly near closed, where friction and positioning errors are a larger share of the valve's travel.[^sizing]

## Linear, equal-percentage and quick-opening characteristics

A valve's inherent characteristic is how Cv changes with stem position, measured at a constant pressure drop. A linear valve has $C_v = x \, C_{v,\max}$, where $x$ is the stem position from 0 to 1. An equal-percentage valve has $C_v = C_{v,\max} R^{x-1}$, where $R$ is a rangeability coefficient. A quick-opening valve gains most of its Cv in the first part of the travel, which suits pressure relief.[^characterization]

```{figure} figures/control-valves-characteristics.svg
:figclass: fig-dark
:alt: Cv as a percentage of full-open Cv against stem position for linear, equal-percentage and quick-opening valves.
:width: 70%

Inherent characteristics. The equal-percentage curve uses R = 50 for illustration, and the quick-opening curve shows only the shape.
```

```{figure} figures/control-valves-characteristics-light.svg
:figclass: fig-light
:alt: Cv as a percentage of full-open Cv against stem position for linear, equal-percentage and quick-opening valves.
:width: 70%

Inherent characteristics. The equal-percentage curve uses R = 50 for illustration, and the quick-opening curve shows only the shape.
```

With $R$ = 50, an equal-percentage valve passes 14% of its full-open Cv at half travel and 46% at 80% travel.

The installed characteristic is the flow obtained in the pipe. The pressure drop across the valve usually falls as the flow rises, so the flow droops below the inherent curve at wide openings.[^characterization] Equal-percentage trim is built to counter that droop and make the installed response more even.[^characterization] The equal-percentage formula never reaches zero, so it isn't reliable at small openings.[^characterization]

## Stiction, deadband, flashing and cavitation

Static friction in the packing exceeds the friction once the stem moves. A pneumatic actuator then moves in steps, which is called stiction: the stem holds, the pressure builds, the stem jumps, and the cycle repeats.[^friction] The friction also gives {gloss}`deadband`. To reverse direction, the pressure must change by twice the friction's equivalent pressure.[^friction] A valve with 80 lb of static friction and a 10-inch diaphragm (78.5 in²) needs 80 / 78.5 = 1.02 psi to overcome it, and 2.04 psi to reverse. That is 17% of the 12 psi span of a 3–15 psi signal. A common source of excess friction is packing nuts that are tightened too far.[^friction]

Friction can be measured from the valve signature, a plot of logged actuator pressure against stem position. The opening and closing branches are offset by twice the friction, so the friction force is half the pressure difference at one position times the diaphragm area.[^ch27-positioners] The offset between the branches is a form of {gloss}`hysteresis`.

Liquid damage comes from vapor. If the pressure inside the valve falls below the liquid's vapor pressure, the liquid boils. This is flashing. It chokes the flow and erodes the trim.[^flashing] If the pressure then recovers above the vapor pressure, the bubbles collapse and pit the metal, which is cavitation.[^flashing]

## Questions

### How does a control valve work?

The valve body holds the trim, the parts that throttle the flow, and the actuator supplies the force that moves them.[^intro] In a globe valve, a plug moves toward or away from a stationary seat, and the gap sets the flow.[^sliding]

### What do fail open and fail closed mean?

They name the position a valve takes when its air is lost. An air-to-open valve fails closed, and an air-to-close valve fails open. P&IDs show them as FO and FC.[^failure]

### What does a valve positioner do?

A positioner measures the stem position, compares it with the command, and changes the actuator pressure until the two agree. It corrects for packing friction and the process pressure on the plug.[^ch27-positioners]

### What is a valve's Cv?

The flow coefficient, Cv, is the flow of water in gallons per minute that passes with a pressure drop of 1 psi. Kv is the metric version, in cubic meters per hour at a drop of 1 bar.[^cv]

### What is an equal-percentage valve?

A valve that gains little Cv at small openings and most of it near full travel. With a rangeability coefficient of 50, it passes 14% of its full-open Cv at half travel and 46% at 80% travel. The trim is built to counter the droop of the installed characteristic.[^characterization]

### What is the difference between flashing and cavitation?

Flashing is the liquid boiling when the pressure inside the valve falls below its vapor pressure. Cavitation follows if the pressure then recovers above the vapor pressure: the bubbles collapse and pit the metal.[^flashing]

## Further reading

- Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), Chapter 27, "Control valves". It also covers dampers, valve packing, bench-set, split-ranging and noise.
- [Flow measurement](flow-measurement.md), the measurement that most control valves act on.
- [Pressure measurement](pressure-measurement.md), for the pressure drop that sets a valve's flow.

## References

[^intro]: Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), Chapter 27, "Control valves" (introduction). Retrieved 2026-12-12.
[^sliding]: Kuphaldt, Chapter 27, section 27.1, "Sliding-stem valves" (globe valves and double-ported globe valves). Retrieved 2026-12-12.
[^rotary]: Kuphaldt, Chapter 27, section 27.2, "Rotary-stem valves" (ball, butterfly and disk valves). Retrieved 2026-12-12.
[^pneumatic]: Kuphaldt, Chapter 27, section 27.6.1, "Pneumatic actuators". Retrieved 2026-12-12.
[^failure]: Kuphaldt, Chapter 27, section 27.7, "Valve failure mode", including 27.7.1 "Direct/reverse actions" and 27.7.2 "Available failure modes". Retrieved 2026-12-12.
[^ch27-positioners]: Kuphaldt, Chapter 27, section 27.10, "Valve positioners", including the valve signature and footnote 19 on packing friction. Retrieved 2026-12-12.
[^cv]: Kuphaldt, Chapter 27, section 27.12.1, "Physics of energy dissipation in a turbulent fluid stream", which gives the sizing equation for incompressible fluids, the definition of Cv and Kv, and the advice to use manufacturers' sizing software. Retrieved 2026-12-12.
[^sizing]: Kuphaldt, Chapter 27, section 27.12.2, "Importance of proper valve sizing". Retrieved 2026-12-12.
[^characterization]: Kuphaldt, Chapter 27, section 27.13, "Control valve characterization", including 27.13.1 "Inherent versus installed characteristics" and 27.13.4 for the linear, equal-percentage and quick-opening formulas. Retrieved 2026-12-12.
[^friction]: Kuphaldt, Chapter 27, section 27.14.1, "Mechanical friction". The numbers in the deadband example are this page's own, from the same force and pressure formula. Retrieved 2026-12-12.
[^flashing]: Kuphaldt, Chapter 27, sections 27.14.2, "Flashing", and 27.14.3, "Cavitation". Retrieved 2026-12-12.

Adapted from Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/index.html), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
