---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# Cold-junction compensation in Python

{.lead}
A thermocouple's voltage depends on the temperature at both ends of its wires. Cold-junction compensation adds the voltage of the junction at the instrument back to the reading, so the result is the temperature at the tip.

{download}`This page as a notebook <cold-junction-compensation.md>` runs in JupyterLab; see [Running the notebooks](../notebooks/running.md). Its code uses the NIST reference functions for a type K {gloss}`thermocouple` and requires no hardware. [Temperature measurement](temperature-measurement.md) covers the sensor itself.

## Why a thermocouple needs compensation

Connecting a thermocouple to a voltmeter forms a second junction of dissimilar metals where the thermocouple wires meet the instrument. The meter indicates the difference between the voltage of the measurement junction and the voltage of this reference junction, so a thermocouple senses a temperature difference between two locations.[^manual]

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

"Cold junction" is another name for the reference junction. It can be warmer than the measurement junction.[^rjc]

Thermocouple tables give the voltage for each measurement temperature with the reference junction held at the freezing point of water, 0 °C. A reference junction in an ice bath therefore needs no correction, but an ice bath is impractical outside a laboratory.[^rjc] An instrument at any other temperature has to account for its own reference junction.

## The type K reference function

NIST publishes the voltage of each standardized thermocouple type as a function of temperature, as tables and as polynomials. For type K above 0 °C, the polynomial has an added exponential term. NIST also publishes approximate inverse polynomials, which give temperature from voltage to within 0.06 °C for type K.[^nist]

This code holds the type K coefficients and evaluates both directions:

```{code-cell} ipython3
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from learning.style import set_plotly_style
from numpy.polynomial.polynomial import polyval

set_plotly_style()  # plots that suit the page in its light and dark themes

# NIST ITS-90 type K reference function: mV from °C, lowest order first
C_BELOW_0 = [
    0.0,
    0.394501280250e-01,
    0.236223735980e-04,
    -0.328589067840e-06,
    -0.499048287770e-08,
    -0.675090591730e-10,
    -0.574103274280e-12,
    -0.310888728940e-14,
    -0.104516093650e-16,
    -0.198892668780e-19,
    -0.163226974860e-22,
]
C_ABOVE_0 = [
    -0.176004136860e-01,
    0.389212049750e-01,
    0.185587700320e-04,
    -0.994575928740e-07,
    0.318409457190e-09,
    -0.560728448890e-12,
    0.560750590590e-15,
    -0.320207200030e-18,
    0.971511471520e-22,
    -0.121047212750e-25,
]
A0, A1, A2 = 0.118597600000e00, -0.118343200000e-03, 0.126968600000e03

# NIST approximate inverse functions: °C from mV, as (lowest mV, highest mV, coefficients)
INVERSE = [
    (
        -5.891,
        0.0,
        [
            0.0,
            2.5173462e01,
            -1.1662878e00,
            -1.0833638e00,
            -8.9773540e-01,
            -3.7342377e-01,
            -8.6632643e-02,
            -1.0450598e-02,
            -5.1920577e-04,
        ],
    ),
    (
        0.0,
        20.644,
        [
            0.0,
            2.508355e01,
            7.860106e-02,
            -2.503131e-01,
            8.315270e-02,
            -1.228034e-02,
            9.804036e-04,
            -4.413030e-05,
            1.057734e-06,
            -1.052755e-08,
        ],
    ),
    (
        20.644,
        54.886,
        [
            -1.318058e02,
            4.830222e01,
            -1.646031e00,
            5.464731e-02,
            -9.650715e-04,
            8.802193e-06,
            -3.110810e-08,
        ],
    ),
]


def type_k_mv(celsius):
    """The voltage in mV of a type K junction, with its reference junction at 0 °C."""
    celsius = np.asarray(celsius, dtype=float)
    above = polyval(celsius, C_ABOVE_0) + A0 * np.exp(A1 * (celsius - A2) ** 2)
    return np.where(celsius < 0, polyval(celsius, C_BELOW_0), above)


def type_k_celsius(mv):
    """The temperature in °C of a type K junction from its voltage in mV, from -200 to 1372 °C."""
    mv = np.asarray(mv, dtype=float)
    celsius = np.full(mv.shape, np.nan)
    for low, high, coefficients in INVERSE:
        celsius = np.where(
            (mv >= low) & (mv <= high), polyval(mv, coefficients), celsius
        )
    return celsius


def to_celsius(fahrenheit):
    return (fahrenheit - 32) / 1.8


def to_fahrenheit(celsius):
    return celsius * 1.8 + 32


for fahrenheit in [73, 701, 702]:
    print(f"{fahrenheit} °F: {type_k_mv(to_celsius(fahrenheit)):.3f} mV")
```

The three values match the entries of the type K table that the next section uses.[^manual]

## Compensating a reading

Compensation takes three steps: find the reference junction's voltage from its temperature, add it to the meter's voltage, and convert the sum to a temperature. In *Lessons In Industrial Instrumentation*, a meter on a type K thermocouple reads 14.30 mV with 73 °F at the meter's terminals. A type K junction at 73 °F produces 0.910 mV, so the measurement junction produced 15.21 mV, which the table places at 701.3 °F.[^manual]

```{code-cell} ipython3
def compensate(meter_mv, terminal_celsius):
    """The measurement junction's temperature in °C, from the meter's voltage and the terminal temperature."""
    return type_k_celsius(meter_mv + type_k_mv(terminal_celsius))


meter_mv, terminal = 14.30, to_celsius(73)
print(
    f"compensated:              {to_fahrenheit(compensate(meter_mv, terminal)):.1f} °F"
)
print(f"no compensation:          {to_fahrenheit(type_k_celsius(meter_mv)):.1f} °F")
print(
    f"adding the temperatures:  {to_fahrenheit(type_k_celsius(meter_mv)) + (73 - 32):.1f} °F"
)
```

Without compensation, the meter's 14.30 mV converts to a temperature about 39 °F low. Converting the meter's voltage first and then adding the terminal's 41 °F above freezing reads 2 °F high, because the voltages add and the temperatures don't. The functions for thermocouples are less linear than those for RTDs.[^manual]

An instrument does these steps automatically. An analog transmitter inserts a voltage source in series with the circuit, equal and opposite to the reference junction's voltage, which is hardware compensation. A thermistor or RTD at the terminal block senses the terminal temperature and sets that voltage. A digital transmitter digitizes the difference voltage, and its microprocessor then adds the voltage that corresponds to the terminal temperature, which is software compensation.[^rjc][^software] `compensate` is software compensation.

A second temperature sensor at the terminals doesn't make the thermocouple redundant. Thermocouples are rugged and cover far greater temperature ranges than thermistors and RTDs.[^rjc]

## An error in the terminal temperature

The compensation is only as good as the terminal temperature it uses. This plot shifts the terminal temperature that `compensate` is given, with the true measurement junction at 701.3 °F and the true terminals at 73 °F:

```{code-cell} ipython3
terminal_error = np.linspace(-10, 10, 81)  # °F
reading = to_fahrenheit(compensate(meter_mv, terminal + terminal_error / 1.8))
reading_error = reading - to_fahrenheit(compensate(meter_mv, terminal))

fig = go.Figure(go.Scatter(x=terminal_error, y=reading_error, mode="lines"))
fig.update_layout(
    xaxis_title="Error in the terminal temperature (°F)",
    yaxis_title="Error in the reading (°F)",
)
fig.show()
```

Each degree of error at the terminals moves this reading by about a degree. The two aren't equal, because the slope of the type K function differs between 73 °F and 701 °F.

## What compensation does to a shorted or simulated input

Compensation stays active when no thermocouple is connected, which has two effects on bench tests.

An instrument with its thermocouple terminals shorted together registers ambient temperature, whatever thermocouple type it is configured for. The input is 0 mV, and the only signal left is the compensation. The source describes this as a quick test of an instrument in the field.[^side]

A millivolt source set to a table value doesn't simulate that temperature. To simulate a type K thermocouple at 300 °F, the table gives 6.094 mV. At 71 °F ambient, the instrument adds 0.865 mV of compensation and registers 339 °F. The source has to be set 0.865 mV lower, to 5.229 mV. Thermocouple calibrators measure their own ambient temperature and subtract this offset automatically.[^side]

```{code-cell} ipython3
ambient = to_celsius(71)
table_mv = float(type_k_mv(to_celsius(300)))
offset_mv = float(type_k_mv(ambient))

pd.DataFrame(
    {
        "source (mV)": [0.0, table_mv, table_mv - offset_mv],
        "instrument reads (°F)": [
            float(to_fahrenheit(compensate(mv, ambient)))
            for mv in (0.0, table_mv, table_mv - offset_mv)
        ],
    },
    index=["shorted input", "table value for 300 °F", "table value less the offset"],
).round(3)
```

## Recording the terminal temperature

A compensated instrument senses the temperature at its terminal block.[^rjc] Where the instrument reports that temperature, it can be recorded as a channel of its own next to the thermocouple channels. [Derived channels](../derived-channels.md) covers computing one channel from others, and [Sensors and instrumentation](../sensors-and-instrumentation.md) covers how a signal becomes a channel.

## Questions

### What is cold-junction compensation?

A thermocouple circuit has a reference junction where its wires meet the instrument, and the meter indicates the measurement junction's voltage minus the reference junction's.[^manual] Cold-junction compensation adds the reference junction's voltage back, with a voltage source in the circuit or with arithmetic in a digital transmitter.[^rjc][^software]

### Why is it called a cold junction?

Thermocouple tables assume a reference junction held at the freezing point of water, which an ice bath provides.[^rjc] "Cold junction" is another name for the reference junction, which can be warmer than the measurement junction.[^rjc]

### Can the terminal temperature be added to the reading instead?

Not accurately. Compensation adds voltages, and the voltage of a thermocouple isn't a linear function of temperature.[^manual] In the example above, adding temperatures reads 2 °F high.

### What does a thermocouple input read when it is shorted?

Ambient temperature. The input is 0 mV, so the compensation is the only signal left.[^side]

### How is a thermocouple simulated with a millivolt source?

The source is set to the table value for the temperature, less the voltage that corresponds to the ambient temperature at the instrument. The instrument's compensation adds that voltage back.[^side]

## Further reading

- Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), chapter 21, "Continuous temperature measurement," which also covers extension wire and burnout detection.
- NIST, [ITS-90 Thermocouple Database](https://its90.nist.gov/), for the tables and coefficients of the other thermocouple types.
- [Temperature measurement](temperature-measurement.md), for thermocouple types, RTDs and thermowells.
- [RTD wiring in Python](rtd-wiring.md), for the lead-wire error of the other common contact sensor.

## References

[^manual]: Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/book/liii.pdf), version 2.33, chapter 21, section 21.4.4, "Manually interpreting thermocouple voltages": the meter indicates the difference between the two junctions' voltages, thermocouple functions are less linear than RTD functions, and the type K example of 14.30 mV at 73 °F. Licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retrieved 2026-12-17.
[^rjc]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, section 21.4.5, "Reference junction compensation": tables referenced to the freezing point of water, the ice bath, the compensating voltage source and its thermistor or RTD, the name "cold junction", and why a thermocouple is still used. Retrieved 2026-12-17.
[^software]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, section 21.4.7, "Software compensation": hardware compensation in analog transmitters and arithmetic compensation in digital ones. Retrieved 2026-12-17.
[^side]: Kuphaldt, *Lessons In Industrial Instrumentation*, chapter 21, section 21.4.9, "Side-effects of reference junction compensation": the shorted input, the 300 °F simulation at 71 °F, and calibrators that subtract the offset. Retrieved 2026-12-17.
[^nist]: NIST, [ITS-90 Thermocouple Database](https://its90.nist.gov/), NIST Standard Reference Database 60, version 3.0: the [coefficients of the reference functions and approximate inverse functions](https://its90.nist.gov/downloadFiles/allcoeff.tab.txt) for type K, with the error range of each inverse function. Retrieved 2026-12-17.

Adapted from Tony R. Kuphaldt, [Lessons In Industrial Instrumentation](https://ibiblio.org/kuphaldt/socratic/sinst/index.html), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
