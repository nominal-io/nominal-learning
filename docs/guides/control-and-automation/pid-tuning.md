---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# PID tuning in Python: Ziegler–Nichols and after

{.lead}
Tuning a PID controller means choosing its three gains. The Ziegler–Nichols rules compute them from one short experiment on the process, and give a starting point that is then adjusted by hand.

{download}`This page as a notebook <pid-tuning.md>` runs in JupyterLab; see [Running the notebooks](../notebooks/running.md). Its code simulates a heater and requires no hardware. [PID control](../pid-control.md) covers what each term of the controller does.

## The controller and its gains

An ideal PID controller computes its output $u$ from the error $e$, the {gloss}`setpoint` minus the measurement:[^basic]

$$u = k_p e + k_i \int_0^t e \, d\tau + k_d \frac{de}{dt} = k_p \left( e + \frac{1}{T_i} \int_0^t e \, d\tau + T_d \frac{de}{dt} \right)$$

The first form has three gains. The second has one gain, an integral time $T_i$ and a derivative time $T_d$, so $k_i = k_p / T_i$ and $k_d = k_p T_d$. The rules below are written in the second form.

A process may have thousands of PID controllers. Because the controller has so few parameters, empirical methods were developed for adjusting them directly, as an alternative to modeling the process and designing the controller from the model.[^tuning]

## A process to tune

The process here is a heater with a time constant of 8 s, a gain of 0.8 °C per percent of power, and 1 s of dead time between a change in power and its first effect on the measurement. It is made up for the simulation. The controller limits its output to 0 to 100% and stops integrating while its output is limited, as the controller in [PID control](../pid-control.md) does. Its derivative term acts on the measurement and not on the error, which avoids the large peak in the output that a step in the setpoint otherwise causes.[^weighting]

```{code-cell} ipython3
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from learning.style import set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes

dt = 0.05  # s per control cycle
ROOM = 20.0  # °C


class Heater:
    """A first-order heater with dead time, starting at steady state."""

    def __init__(self, power=25.0):
        self.temperature = ROOM + 0.8 * power
        self.pipeline = [power] * int(1.0 / dt)  # 1 s of dead time

    def step(self, power):
        self.pipeline.append(power)
        delayed = self.pipeline.pop(0)
        self.temperature += dt * (-(self.temperature - ROOM) + 0.8 * delayed) / 8.0
        return self.temperature


class PID:
    """A PID controller with its output limited to 0 to 100 %, starting at `output`."""

    def __init__(self, kp, ki=0.0, kd=0.0, output=25.0):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.integral = output / ki if ki else 0.0
        self.bias = 0.0 if ki else output
        self.last_measured = None

    def update(self, setpoint, measured):
        error = setpoint - measured
        if self.last_measured is None:
            self.last_measured = measured
        derivative = (
            -(measured - self.last_measured) / dt
        )  # on the measurement, not the error
        self.last_measured = measured
        integral = self.integral + error * dt
        output = (
            self.bias + self.kp * error + self.ki * integral + self.kd * derivative
        )
        if 0 <= output <= 100:  # add to the sum only while the output isn't limited
            self.integral = integral
        return float(np.clip(output, 0, 100))
```

## The step response method

The first tuning rules were developed by Ziegler and Nichols in the 1940s. Their idea was to perform a simple experiment on the process and extract features of its dynamics.[^tuning]

The step response method uses a bump test. The process is brought to steady state, the input is changed by a suitable amount, and the output is measured and scaled to correspond to a unit step. The steepest tangent of that response gives two parameters, its intercepts with the axes. The intercept with the time axis, $\tau$, approximates the time delay. The intercept with the vertical axis is $-a$, and $a/\tau$ is the steepest slope. The test can stop once the response has passed its inflection point.[^tuning]

```{code-cell} ipython3
t = np.arange(0, 60, dt)
heater = Heater()
bump = np.array(
    [heater.step(25.0 if time < 5 else 35.0) for time in t]
)  # +10 % at 5 s

unit = (bump - bump[0]) / 10.0  # °C per % of power: the response to a unit step
since = t - 5  # s since the step
slope = np.gradient(unit, dt)
steepest = slope.argmax()
tau = (
    since[steepest] - unit[steepest] / slope[steepest]
)  # the tangent's intercept with the time axis
a = slope[steepest] * tau  # the tangent crosses the vertical axis at -a

fig = go.Figure()
fig.add_scatter(x=since, y=unit, name="unit step response")
fig.add_scatter(
    x=[0, 4],
    y=[-a, -a + slope[steepest] * 4],
    name="steepest tangent",
    line_dash="dash",
)
fig.update_layout(
    xaxis_title="Time since the step (s)", yaxis_title="Response (°C per %)"
)
fig.update_xaxes(range=[-2, 30])
fig.show()
print(f"a = {a:.3f} °C per %, τ = {tau:.2f} s")
```

## The frequency response method

The second method closes the loop. With the integral and derivative gains at zero, the proportional gain is increased until the system starts to oscillate. That gain is the critical gain $k_c$, and the period of the oscillation is the critical period $T_c$.[^tuning]

Relay feedback obtains the same two numbers automatically. A relay in the loop switches the input between two levels, $d$ above and below its starting value, depending on the sign of the error. For many systems the output then oscillates with the critical period, close to a sinusoid. If its amplitude is $a_r$, the critical gain is $k_c = 4d / (\pi a_r)$. Many commercial PID controllers use relay feedback for automatic tuning.[^relay]

```{code-cell} ipython3
d = 10.0  # % of power above and below the starting value
setpoint = 40.0  # °C: the steady state at 25 % power
heater = Heater()
measured, relay = setpoint, []
for _ in t:
    measured = heater.step(25.0 + (d if measured < setpoint else -d))
    relay.append(measured)
relay = np.array(relay)

settled = t > 30
amplitude = (relay[settled].max() - relay[settled].min()) / 2
rising = np.flatnonzero(
    (relay[:-1] < setpoint) & (relay[1:] >= setpoint) & settled[1:]
)
tc = np.diff(t[rising]).mean()
kc = 4 * d / (np.pi * amplitude)

fig = go.Figure(go.Scatter(x=t, y=relay))
fig.update_layout(xaxis_title="Time (s)", yaxis_title="Temperature (°C)")
fig.show()
print(f"kc = {kc:.1f} % per °C, Tc = {tc:.2f} s")
```

## The rules

Each experiment gives two numbers, and the Ziegler–Nichols rules turn them into controller parameters. Ziegler and Nichols obtained the rules by tuning controllers manually for a range of representative processes, then correlating the parameters with the measured features.[^tuning]

| Controller | Step response method | Frequency response method |
|---|---|---|
| P | $k_p = 1/a$ | $k_p = 0.5 k_c$ |
| PI | $k_p = 0.9/a$, $T_i = \tau/0.3$ | $k_p = 0.45 k_c$, $T_i = T_c/1.2$ |
| PID | $k_p = 1.2/a$, $T_i = \tau/0.5$, $T_d = 0.5\tau$ | $k_p = 0.6 k_c$, $T_i = T_c/2$, $T_d = T_c/8$ |

The rules have two severe drawbacks: they use too little information about the process, and the closed loops they give lack robustness.[^tuning] Tuning improves when the process is described by more parameters. A bump test that runs to steady state also gives the gain $K$ and a time constant $T = T_{63} - \tau$, where $T_{63}$ is the time at which the output reaches 63% of its final value. One improved rule for PI control from the same source is:[^fotd]

$$k_p = \frac{0.15\tau + 0.35T}{K\tau} \qquad k_i = \frac{0.46\tau + 0.02T}{K\tau^2}$$

```{code-cell} ipython3
K = unit[-1]  # the steady-state gain, °C per %
T = since[np.argmax(unit >= 0.63 * K)] - tau  # T63 less the delay

tunings = {  # name: (kp, ki, kd), with ki = kp / Ti and kd = kp * Td
    "Z–N step, PI": (0.9 / a, 0.9 / a / (tau / 0.3), 0.0),
    "Z–N step, PID": (1.2 / a, 1.2 / a / (tau / 0.5), 1.2 / a * 0.5 * tau),
    "Z–N frequency, PI": (0.45 * kc, 0.45 * kc / (tc / 1.2), 0.0),
    "Z–N frequency, PID": (0.6 * kc, 0.6 * kc / (tc / 2), 0.6 * kc * tc / 8),
    "improved PI": (
        (0.15 * tau + 0.35 * T) / (K * tau),
        (0.46 * tau + 0.02 * T) / (K * tau**2),
        0.0,
    ),
}
pd.DataFrame(
    tunings, index=["kp (% per °C)", "ki (% per °C per s)", "kd (% s per °C)"]
).T.round(2)
```

The improved rule gives lower gains than either Ziegler–Nichols rule, as the source says is typical.[^fotd]

## Comparing the tunings

This test steps the setpoint from 40 °C to 42 °C at 5 s, then removes 10% of heater power at 35 s as a load disturbance:

```{code-cell} ipython3
def closed_loop(kp, ki, kd):
    heater, controller = Heater(), PID(kp, ki, kd)
    measured, temperatures = heater.temperature, []
    for time in t:
        power = controller.update(40.0 if time < 5 else 42.0, measured)
        measured = heater.step(
            power - (10.0 if time >= 35 else 0.0)
        )  # the disturbance
        temperatures.append(measured)
    return np.array(temperatures)


fig = go.Figure()
rows = {}
for name, gains in tunings.items():
    temperatures = closed_loop(*gains)
    fig.add_scatter(x=t, y=temperatures, name=name)
    rows[name] = {
        "overshoot (% of the step)": (temperatures[t < 35].max() - 42.0) / 2.0 * 100,
        "dip after the disturbance (°C)": 42.0 - temperatures[t >= 35].min(),
    }
fig.update_layout(xaxis_title="Time (s)", yaxis_title="Temperature (°C)")
fig.show()
pd.DataFrame(rows).T.round(1)
```

On this heater, every Ziegler–Nichols tuning overshoots the setpoint step by a large share of the step, and the improved PI rule overshoots far less. The higher gains recover from the disturbance with a smaller dip. The source describes the Ziegler–Nichols rules as giving initial conditions for manual tuning.[^tuning]

## Recording tuning runs

Each tuning attempt is a test. [PID control](../pid-control.md#in-nominal) shows how to give each attempt its own dataset in Nominal, with its gains as properties, so the attempts can be compared afterwards. [Control loops in practice](../control.md#how-to-read-a-step-response) covers how to read the step responses.

## Questions

### What are the Ziegler–Nichols tuning rules?

They are two sets of formulas that give PID controller parameters from a simple experiment on the process. The step response method uses the steepest tangent of an open-loop step response. The frequency response method uses the critical gain and critical period at which the loop oscillates under proportional control.[^tuning]

### What is the critical gain of a control loop?

The proportional gain at which the loop starts to oscillate, with the integral and derivative gains at zero. The period of that oscillation is the critical period.[^tuning]

### What are the Ziegler–Nichols PID settings?

From the critical gain $k_c$ and critical period $T_c$: $k_p = 0.6 k_c$, $T_i = T_c/2$ and $T_d = T_c/8$. From the step response's $a$ and $\tau$: $k_p = 1.2/a$, $T_i = \tau/0.5$ and $T_d = 0.5\tau$.[^tuning]

### Why does Ziegler–Nichols tuning overshoot?

The rules use only two parameters of the process, and the closed loops they give lack robustness. Improved rules typically give lower controller gains.[^tuning][^fotd]

### How does PID autotuning work?

Many commercial controllers use relay feedback. A relay in the loop makes the process oscillate at its critical period, the controller computes the critical gain from the amplitude of the oscillation, and tuning rules give the parameters.[^relay]

## Further reading

- K. J. Åström and R. M. Murray, [Feedback Systems: An Introduction for Scientists and Engineers](https://fbswiki.org/wiki/index.php/Main_Page), chapter 11, which also covers windup, filtering of the derivative and setpoint weighting.
- [PID control](../pid-control.md), for what the P, I and D terms do on a simpler heater.
- [Control loops in practice](../control.md), for output limits, ramps and loop rates on a real machine.

## References

[^basic]: K. J. Åström and R. M. Murray, ["PID Control"](https://www.cds.caltech.edu/~murray/books/AM08/pdf/fbs-pid_24Jul2020.pdf), chapter 11 of *Feedback Systems: An Introduction for Scientists and Engineers*, 2nd edition, version 3.1.5, 2020-07-24, Princeton University Press, section 11.1, equation 11.1. Retrieved 2026-12-17.
[^tuning]: Åström and Murray, "PID Control", section 11.3, "PID Tuning": the number of controllers in a process, the Ziegler–Nichols experiments, Table 11.1, how the rules were obtained, their use as initial conditions for manual tuning, and their drawbacks. Retrieved 2026-12-17.
[^fotd]: Åström and Murray, "PID Control", section 11.3, "Tuning Based on the FOTD Model": the gain and time constant from a bump test, equation 11.10a, and the lower gains of the improved formulas. Retrieved 2026-12-17.
[^relay]: Åström and Murray, "PID Control", section 11.3, "Relay Feedback": the relay experiment, the critical gain from the relay amplitude and the output amplitude, and automatic tuning in commercial controllers. Retrieved 2026-12-17.
[^weighting]: Åström and Murray, "PID Control", section 11.5, "Setpoint Weighting": derivative action on the error causes a large initial peak in the control signal when the reference steps, and acting on the process output avoids it. Retrieved 2026-12-17.
