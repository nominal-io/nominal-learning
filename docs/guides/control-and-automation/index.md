{.category-title .category-workflow}
# Control & Automation

{.lead}
Designing, implementing and operating control systems for test and production.

This section is for engineers who write, tune or operate control systems. The guides start with open-loop, on/off and PID control of a simulated heater, then cover how a PLC works and how control is split between controllers. They also explain how alarms and safety functions differ from ordinary control.

::::{grid} 1 2 4 4
:gutter: 4
:margin: 4 0 0 0

:::{grid-item-card} Introduction to control
:link: /guides/introduction-to-control
:link-type: doc
:img-top: /_static/thumbnails/introduction-to-control.svg
:img-alt: A feedback loop as a block diagram, with C(s) and G(s)
:class-card: category-card

Open loop, on/off and proportional control of a simulated heater.
:::

:::{grid-item-card} PID control
:link: /guides/pid-control
:link-type: doc
:img-top: /_static/thumbnails/pid-control.svg
:img-alt: Step responses for three controllers
:class-card: category-card

What the integral and derivative terms add to proportional control, shown on a simulated heater.
:::

:::{grid-item-card} Distributed control
:link: /guides/distributed-control
:link-type: doc
:img-top: /_static/thumbnails/distributed-control.svg
:img-alt: A laptop connected to three controllers
:class-card: category-card

Central and distributed control: where control lives, what each controller is responsible for, and how separate controllers coordinate.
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

:::{grid-item-card} Control
:link: /guides/control
:link-type: doc
:img-top: /_static/thumbnails/control.svg
:img-alt: A step response that overshoots its setpoint, then settles on it
:class-card: category-card

Setpoints, open and closed loops, PID, and how a measurement responds to a change in its command.
:::

:::{grid-item-card} What is a PLC?
:link: /guides/control-and-automation/what-is-a-plc
:link-type: doc
:img-top: /_static/thumbnails/what-is-a-plc.svg
:img-alt: A PLC processor and two digital I/O modules on a mounting rail
:class-card: category-card

How a PLC reads two sensors and switches a lamp, with the same rule written three ways.
:::

:::{grid-item-card} Live monitoring and post-test review
:link: /guides/live-monitoring-vs-post-test-review
:link-type: doc
:img-top: /_static/thumbnails/live-monitoring-vs-post-test-review.svg
:img-alt: A trace up to a line marked now, with the part already recorded shaded
:class-card: category-card

Watching a test as it runs and reviewing it afterward: who acts, how fast, and where software and AI assistance help.
:::
::::
