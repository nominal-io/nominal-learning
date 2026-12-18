---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# PID control

{.lead}
A PID controller adds an integral and a derivative term to proportional feedback. This page adds each term in turn to a simulated heater, and shows what each one changes.

{download}`Download this page as a notebook <pid-control.md>` to run its code in JupyterLab. [Running the notebooks](notebooks/running.md) explains how to set it up. It uses the heater from [Feedback control basics](introduction-to-control.md).

## The proportional, integral and derivative terms

"Proportional-integral-derivative (PID) control is by far the most common way of using feedback in engineering systems."[^fbs-pid] A PID controller sets its output from the error, the setpoint minus the measurement, as the sum of three terms:

- **Proportional.** Depends only on the present error. Raising its gain speeds up the response, but too much gain makes the process variable oscillate.[^ni-pid]
- **Integral.** Sums the error over time, so it keeps pushing until no error is left. It removes steady-state error, but increases overshoot.[^ni-pid]
- **Derivative.** Pushes back when the process variable is changing fast, which reduces overshoot. It's very sensitive to noise in the measurement, so most real systems use only a little of it.[^ni-pid]

## A PID controller in Python

This controller runs every `dt` seconds. It keeps a running sum of the error for the integral term and the previous error for the derivative term, and limits its output to 0 to 100 %. It stops adding to the sum while its output is limited, so the integral term can't wind up. The heater has a time constant of 8 s, and the room cools from 20 °C to 10 °C at 20 s. The measurement has 0.1 °C of noise. The process is made up for the simulation:

```{code-cell} ipython3
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from learning.style import set_matplotlib_style

set_matplotlib_style()
```

```{code-cell} ipython3
dt = 0.05  # s per control cycle
t = np.arange(0, 40, dt)
setpoint = 50.0  # °C


class PID:
    """A PID controller with its output limited to 0 to 100 %."""

    def __init__(self, kp, ki=0.0, kd=0.0):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.integral = 0.0
        self.last_error = 0.0

    def update(self, setpoint, measured):
        error = setpoint - measured
        derivative = (error - self.last_error) / dt
        self.last_error = error
        integral = self.integral + error * dt
        output = self.kp * error + self.ki * integral + self.kd * derivative
        if 0 <= output <= 100:  # add to the sum only while the output isn't limited
            self.integral = integral
        return float(np.clip(output, 0, 100))


def simulate(controller, seed=1):
    """Run the heater, and return each cycle's temperature and power."""
    rng = np.random.default_rng(seed)
    temperature = 20.0
    temps, powers = [], []
    for time in t:
        room = 20.0 if time < 20 else 10.0  # °C: the disturbance
        power = controller.update(setpoint, temperature + rng.normal(0, 0.1))  # %
        temperature += dt * (-(temperature - room) + 0.8 * power) / 8.0
        temps.append(temperature)
        powers.append(power)
    return np.array(temps), np.array(powers)


gains = {
    "P": PID(kp=10),
    "PI": PID(kp=10, ki=8),
    "PID": PID(kp=10, ki=8, kd=2),
}
results = {name: simulate(c) for name, c in gains.items()}

fig, (top, bottom) = plt.subplots(2, 1, sharex=True)
top.axhline(setpoint, color="0.5", linestyle="--")
for name, (temps, powers) in results.items():
    top.plot(t, temps, label=name)
    bottom.plot(t, powers)
top.set_ylabel("Temperature (°C)")
top.legend()
bottom.set_ylabel("Heater power (%)")
bottom.set_xlabel("Time (s)")
plt.show()

pd.DataFrame(
    {
        name: {
            "peak before 20 s (°C)": temps[: int(20 / dt)].max(),
            "temperature at 40 s (°C)": temps[-1],
            "output noise, last 5 s (% std)": powers[-int(5 / dt) :].std(),
        }
        for name, (temps, powers) in results.items()
    }
).round(1)
```

On this heater:

- **P** settles below the setpoint, and stays there.
- **PI** reaches the setpoint, including after the room cools. It overshoots it on the way up, as the table's peak shows.
- **PID** barely changes the response, but its output is much noisier. The derivative term differentiates the noise in the measurement, as well as the signal.

The derivative term is meant to reduce overshoot,[^ni-pid] but on this process it has little overshoot to reduce. [Control loops in practice](control.md#output-limits-and-integral-windup) covers integral windup, step responses and loop rates.

## PID tuning

Tuning means choosing the three gains. Classic methods such as Ziegler–Nichols tuning give starting values from a simple test of the process.[^ni-pid][^fbs-pid] [PID tuning in Python](control-and-automation/pid-tuning.md) runs both Ziegler–Nichols methods on a heater with dead time. Record each attempt, with its gains, so you can compare them afterwards.

## In Nominal

Each tuning attempt is a test, so give each its own dataset, with its gains as properties. A property is a key-value pair stored with the dataset.[^nominal-data-model] This code uploads the three runs above:

```python
from nominal.core import NominalClient

client = NominalClient.from_profile("default")

for name, controller in gains.items():
    # one CSV file for each attempt, with a "timestamp" column and the channels below
    dataset = client.create_dataset(
        f"Heater tuning: {name}",
        properties={
            "kp": str(controller.kp),
            "ki": str(controller.ki),
            "kd": str(controller.kd),
        },
    )
    dataset.add_tabular_data(f"tuning-{name}.csv", timestamp_column="timestamp", timestamp_type="iso_8601")
```

Then plot the attempts' temperature channels in one {gloss}`workbook`, and compare their overshoot and settling time against the gains in each dataset's properties.[^nominal-client]

## Questions

### What do the P, I and D terms do?

The proportional term depends only on the present error. The integral term sums the error over time, so it removes steady-state error. The derivative term pushes back when the process variable is changing fast, which reduces overshoot.[^ni-pid]

### Why does a proportional-only controller settle below the setpoint?

A proportional controller's output depends on the error, so it needs an error to produce any output. The integral term removes the offset.[^ni-pid]

### What is integral windup, and how do you prevent it?

Integral windup happens when a controller's output is held at a limit while the error persists, so the integral term keeps growing.[^fbs-pid] The controller on this page stops adding to its sum while its output is limited. [Control loops in practice](control.md#output-limits-and-integral-windup) covers windup on a real machine.

### Why does the derivative term make the output noisy?

The derivative term differentiates the noise in the measurement, as well as the signal. It's very sensitive to that noise, so most real systems use only a little of it.[^ni-pid]

### What is Ziegler–Nichols tuning?

A classic tuning method. It gives starting values for the gains from a simple test of the process.[^ni-pid][^fbs-pid]

## Further reading

- [Control loops in practice](control.md), on tuning a dynamometer's speed loop.
- K. J. Åström and R. M. Murray, [Feedback Systems: An Introduction for Scientists and Engineers](https://fbswiki.org/wiki/index.php/Main_Page), a free textbook, with a chapter on PID control.
- NI, [The PID Controller & Theory Explained](https://www.ni.com/en/shop/labview/pid-theory-explained.html).

## References

[^ni-pid]: NI, ["The PID Controller & Theory Explained"](https://www.ni.com/en/shop/labview/pid-theory-explained.html), updated 2025-03-07. Retrieved 2026-11-12.
[^fbs-pid]: K. J. Åström and R. M. Murray, ["PID Control"](https://www.cds.caltech.edu/~murray/books/AM08/pdf/fbs-pid_24Jul2020.pdf), chapter 11 of *Feedback Systems: An Introduction for Scientists and Engineers*, 2nd edition, version 3.1.5, 2020-07-24, Princeton University Press. Retrieved 2026-11-13.
[^nominal-data-model]: Nominal, ["Data model core concepts"](https://docs.nominal.io/platform/data-model/). Retrieved 2026-11-24.
[^nominal-client]: Nominal, `NominalClient.create_dataset` and `Dataset.add_tabular_data` in the [nominal](https://pypi.org/project/nominal/) Python client, version 1.186.0. Retrieved 2026-11-30.
