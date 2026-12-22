{.category-title .category-workflow}
# Control & Automation

{.lead}
Designing, implementing and operating control systems for test and production.

This section is for engineers who write, tune or operate control systems. If you're new to control, read the four control guides in order. Feedback control basics and PID control build one loop on a simulated heater. Control loops in practice runs loops on a real machine. Central and distributed control covers how control is split between controllers. What is a PLC? shows how one controller works, and Alarms, Safety, and Live monitoring and post-test review cover what surrounds the loop.

::::{grid} 1 2 4 4
:gutter: 4
:margin: 4 0 0 0

:::{grid-item-card} Live monitoring and post-test review
:link: /guides/live-monitoring-vs-post-test-review
:link-type: doc
:img-top: /_static/thumbnails/live-monitoring-vs-post-test-review.svg
:img-alt: A trace up to a line marked now, with the part already recorded shaded
:class-card: category-card

Watching a test as it runs and reviewing it afterward: who acts, how fast, and where software and AI assistance help.
:::

:::{grid-item-card} Feedback control basics
:link: /guides/introduction-to-control
:link-type: doc
:img-top: /_static/thumbnails/introduction-to-control.svg
:img-alt: A feedback loop as a block diagram, with C(s) and G(s)
:class-card: category-card

Start here. Open loop, on/off and proportional control compared on one simulated heater.
:::

:::{grid-item-card} PID control
:link: /guides/pid-control
:link-type: doc
:img-top: /_static/thumbnails/pid-control.svg
:img-alt: Step responses for three controllers
:class-card: category-card

The next step. What the integral and derivative terms add to proportional control, on the same heater.
:::

:::{grid-item-card} PID tuning in Python
:link: /guides/control-and-automation/pid-tuning
:link-type: doc
:img-top: /_static/thumbnails/pid-tuning.svg
:img-alt: A step response with its steepest tangent drawn as a dashed line down to the time axis
:class-card: category-card

A notebook that runs both Ziegler–Nichols methods on a heater with dead time, and compares the tunings.
:::

:::{grid-item-card} Control loops in practice
:link: /guides/control
:link-type: doc
:img-top: /_static/thumbnails/control.svg
:img-alt: A step response that overshoots its setpoint, then settles on it
:class-card: category-card

Running a loop on a real machine: step responses, ramps and limits, loop rates and sequences, on a dynamometer.
:::

:::{grid-item-card} Central and distributed control
:link: /guides/distributed-control
:link-type: doc
:img-top: /_static/thumbnails/distributed-control.svg
:img-alt: A laptop connected to three controllers
:class-card: category-card

Architecture, not algorithms: one controller or several, what each is responsible for, and how they coordinate.
:::

:::{grid-item-card} What is a PLC?
:link: /guides/control-and-automation/what-is-a-plc
:link-type: doc
:img-top: /_static/thumbnails/what-is-a-plc.svg
:img-alt: A PLC processor and two digital I/O modules on a mounting rail
:class-card: category-card

How a PLC reads two sensors and switches a lamp, with the same rule written three ways.
:::

:::{grid-item-card} Alarms
:link: /guides/alarms
:link-type: doc
:img-top: /_static/thumbnails/alarms.svg
:img-alt: A signal rising past its alarm limit, a steady signal and a digital state, with a warning icon
:class-card: category-card

What deserves an alarm, how alarm software handles one, and alarm fatigue: why operators stop trusting alarms, and how to keep their trust.
:::

:::{grid-item-card} Safety
:link: /guides/safety
:link-type: doc
:img-top: /_static/thumbnails/safety.svg
:img-alt: A pressure that reaches its trip limit, then drops as the equipment shuts down
:class-card: category-card

Protecting people and protecting equipment, what sets a safety function apart from ordinary control, and the hazard controls that cover each failure.
:::

:::{grid-item-card} State-space control
:link: state-space/index
:link-type: doc
:img-top: /_static/thumbnails/state-space-models.svg
:img-alt: A phase portrait of a pendulum: closed cyan orbits around a green origin, between two amber rotation curves above and below.
:class-card: category-card

Modeling, simulating and controlling a system through its state: stability, controllability, state feedback, optimal control and observers, in short notebooks on simulated data.
:::

::::
