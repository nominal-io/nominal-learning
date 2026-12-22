---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# RTD wiring in Python: 2-wire, 3-wire and 4-wire

{.lead}
An instrument reads an {gloss}`RTD` by measuring its resistance, and the wires to the RTD have resistance of their own. A 2-wire connection adds all of it to the reading, a 3-wire connection cancels it if two wires match, and a 4-wire connection removes it.

{download}`This page as a notebook <rtd-wiring.md>` runs in JupyterLab; see [Running the notebooks](../notebooks/running.md). Its code models each connection with Ohm's law and requires no hardware. [Temperature measurement](temperature-measurement.md) covers the RTD itself.

## Resistance to temperature

An RTD is a fine metal wire whose resistance changes with temperature, approximately as $R_T = R_{ref}[1 + \alpha(T - T_{ref})]$. Industrial RTDs are very commonly 100 Ω at 0 °C. Platinum RTD wire is available with $\alpha$ = 0.00385, which is the most commonly used value, and 0.00392.[^alpha] This page uses 0.00392, as the examples in *Lessons In Industrial Instrumentation* do.

The formula is linear, so it is only an approximation. The Callendar-van Dusen formula adds higher-order terms for a better fit, and published tables for each RTD type capture the nonlinearity.[^alpha] The lead-wire errors below don't depend on which conversion an instrument uses.

```{code-cell} ipython3
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from learning.style import set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes

R_REF = 100.0  # Ω at 0 °C
ALPHA = 0.00392  # Ω per Ω per °C


def resistance(celsius, r_ref=R_REF):
    """An RTD's resistance in Ω, from the linear formula."""
    return r_ref * (1 + ALPHA * celsius)


def temperature(ohms, r_ref=R_REF):
    """The temperature in °C that an instrument infers from a resistance in Ω."""
    return (ohms / r_ref - 1) / ALPHA


print(f"{resistance(35):.2f} Ω at 35 °C")
```

The result is the 113.72 Ω of the source's example.[^alpha]

## What each connection measures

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

In a 2-wire connection, the wire resistance adds to the RTD's resistance, and the instrument interprets the total as a falsely high temperature.[^two]

In a 4-wire connection, two wires carry the excitation current, and two other wires sense the voltage across the RTD. The current-carrying wires drop voltage, but the voltmeter never senses it. The sense wires carry practically no current, so they drop negligible voltage. Wire resistance has no effect, even when the wires differ from each other. The cost is the number of wires.[^four]

A 3-wire connection is a compromise. One voltmeter measures the voltage across the RTD plus one current-carrying wire, and a second measures the voltage across the other current-carrying wire. Subtracting the second from the first gives the RTD's voltage, if the two current-carrying wires have the same resistance. Real instruments do this with a conditioning circuit, not two voltmeters.[^three]

Each function below returns the resistance the instrument computes. `lead_a` and `lead_b` are the resistances of the two current-carrying wires:

```{code-cell} ipython3
def two_wire(rtd, lead_a, lead_b):
    return rtd + lead_a + lead_b  # one voltmeter across the RTD and both wires


def three_wire(rtd, lead_a, lead_b):
    meter_a = rtd + lead_b  # the RTD plus one current-carrying wire
    meter_b = lead_a  # the other current-carrying wire
    return meter_a - meter_b


def four_wire(rtd, lead_a, lead_b):
    return rtd  # the sense wires reach the RTD itself, and carry no current


def errors(lead_a, lead_b, celsius=35.0, r_ref=R_REF):
    """Each connection's error in °C, for an RTD at `celsius`."""
    rtd = resistance(celsius, r_ref)
    return {
        name: temperature(connection(rtd, lead_a, lead_b), r_ref) - celsius
        for name, connection in [
            ("2-wire", two_wire),
            ("3-wire", three_wire),
            ("4-wire", four_wire),
        ]
    }


pd.DataFrame(
    {
        "1 Ω and 1 Ω": errors(1.0, 1.0),
        "1 Ω and 1.1 Ω": errors(1.0, 1.1),
        "1 Ω and 1 Ω, 1000 Ω RTD": errors(1.0, 1.0, r_ref=1000.0),
    }
).round(2)
```

The rows are errors in °C. With 1 Ω in each wire, as in the source's circuits, the 2-wire connection reads about 5 °C high, and the 3-wire and 4-wire connections read correctly.[^two] When one current-carrying wire has 0.1 Ω more than the other, the 3-wire connection is off by about a quarter of a degree. The same wires on a 1000 Ω RTD cause a tenth of the 2-wire error, because the wire resistance is a smaller share of the total. This is also why wire resistance matters little for a thermistor of tens of thousands of ohms.[^two]

## Error against wire resistance

The 2-wire error grows with the total wire resistance. The 3-wire error grows only with the difference between the two current-carrying wires. This plot gives each wire the resistance on the horizontal axis, and makes one wire of the 3-wire connection 5% higher:

```{code-cell} ipython3
lead = np.linspace(0, 5, 51)  # Ω in each wire
fig = go.Figure()
fig.add_scatter(x=lead, y=errors(lead, lead)["2-wire"], name="2-wire")
fig.add_scatter(
    x=lead, y=errors(lead, lead * 1.05)["3-wire"], name="3-wire, one wire 5% higher"
)
fig.add_scatter(
    x=lead, y=np.full_like(lead, errors(1.0, 1.0)["4-wire"]), name="4-wire"
)
fig.update_layout(
    xaxis_title="Resistance of each wire (Ω)", yaxis_title="Error (°C)"
)
fig.show()
```

## Two wiring mistakes

The sense wires only help if they extend to the RTD itself. A jumper between a transmitter's sense terminal and a current-carrying terminal makes the transmitter sense the voltage dropped by the wires as well, which downgrades a 3-wire or 4-wire transmitter to a 2-wire system.[^proper]

Connecting a 3-wire RTD with a 4-wire cable, and paralleling the spare wire with one of the others, causes a different error. If the paralleled wires carry current, the two current paths no longer have equal resistance, which is the one assumption a 3-wire measurement makes. The source's advice is to use all four wires in 4-wire mode, or to leave the fourth wire unused.[^proper]

```{code-cell} ipython3
wire = 1.0  # Ω in each wire of the cable
pd.Series(
    {
        "3-wire, wired correctly": errors(wire, wire)["3-wire"],
        "3-wire, sense terminal jumpered at the transmitter": errors(wire, wire)[
            "2-wire"
        ],
        "3-wire, two current-carrying wires in parallel": errors(wire / 2, wire)[
            "3-wire"
        ],
    },
    name="error (°C)",
).round(2)
```

Two equal wires in parallel have half the resistance of one, so the paralleled path differs from the other by 0.5 Ω, and the reading is off by more than a degree.

## Related guides

[Measurement quality](../measurement-quality.md) covers systematic errors and calibration, and [Sensors and instrumentation](../sensors-and-instrumentation.md) covers how a sensor's signal becomes a channel.

## Questions

### What is the difference between a 2-wire, 3-wire and 4-wire RTD?

A 2-wire connection measures the RTD and its wires together, so it reads high.[^two] A 4-wire connection senses the voltage across the RTD with two wires that carry no current, so wire resistance has no effect.[^four] A 3-wire connection subtracts the voltage of one current-carrying wire, which cancels the wire resistance if the two current-carrying wires match.[^three]

### How much error does a 2-wire RTD have?

It depends on the wire resistance. In the model on this page, a 100 Ω RTD with the linear formula and $\alpha$ = 0.00392, each ohm of wire adds about 2.6 °C, so two 1 Ω wires add 5.1 °C.

### Why is a 3-wire RTD less accurate than a 4-wire RTD?

The 3-wire connection assumes that its two current-carrying wires have exactly the same resistance, including any connections in those paths, such as terminal blocks. If one has more resistance than the other, a measurement error results. The 4-wire connection makes no such assumption.[^three]

### Can a 3-wire RTD be connected with a 4-wire cable?

Yes, by leaving the fourth wire unused, or by using all four wires with the transmitter in 4-wire mode. Paralleling two of the wires in the current path causes an error.[^proper]

### Can a 2-wire RTD be used with a 3-wire or 4-wire transmitter?

Yes. The junctions to the extra wires are made as close to the sensor as possible. Jumpers at the transmitter's terminals downgrade it to a 2-wire system.[^proper]

## Further reading

- Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), chapter 21, "Continuous temperature measurement," which also covers the self-heating error of an RTD.
- [Temperature measurement](temperature-measurement.md), for thermistors, thermocouples and thermowells.
- [Cold-junction compensation in Python](cold-junction-compensation.md), for the equivalent correction on a thermocouple.

## References

[^alpha]: Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), version 2.33, chapter 21, section 21.3.1, "Temperature coefficient of resistance (α)": the linear formula, the 113.72 Ω example, the Callendar-van Dusen formula, tables, the two industrial alpha values and common reference resistances. Licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retrieved 2026-12-17.
[^two]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, section 21.3.2, "Two-wire RTD circuits": 1 Ω wires on a 100 Ω RTD and on a 50 kΩ thermistor. The errors in °C are this page's own, from the chapter's linear formula. Retrieved 2026-12-17.
[^four]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, section 21.3.3, "Four-wire RTD circuits." Retrieved 2026-12-17.
[^three]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, section 21.3.4, "Three-wire RTD circuits": the two-voltmeter circuit, its assumption of equal wire resistance, and conditioning circuits in real instruments. Retrieved 2026-12-17.
[^proper]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, section 21.3.5, "Proper RTD sensor connections": jumpers at the transmitter, a 2-wire RTD on a 3-wire or 4-wire transmitter, and a 3-wire RTD on a 4-wire cable. The errors in °C are this page's own. Retrieved 2026-12-17.

Adapted from Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/index.html), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
