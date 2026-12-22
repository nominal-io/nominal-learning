% Each entry's first paragraph is a plain-text summary that link tooltips reuse; details and links follow it.

# Glossary

{.lead}
Test and measurement terms, with the other names you may hear for them. The [guides](../index.md) cover each area in depth.

## Accuracy

How close a measurement is to the true value.

Datasheets state accuracy as a number, such as ±0.25% of full scale (FS) or of the reading. In metrology, that number is the maximum permissible error: the largest error the specification allows. Accuracy isn't the same as [precision](#precision): a sensor can give the same wrong reading every time. See [Measurement quality](../guides/measurement-quality.md).

## Actuator

A device that changes something physical when a control system commands it, such as a valve, motor, compressor or pressure regulator.

Also called an output device, or in process control a final control element. With sensors, actuators are also called control points.

## Administrative control

A hazard control that changes how people work, such as a procedure, training, a sign, or a limit on who can enter an area.

Lockout/tagout and a safety briefing are administrative controls. They work only if people follow them, so they back up engineering controls rather than replace them. See [Hierarchy of controls](#hierarchy-of-controls).

## Alarm

A visible or audible signal that tells an operator about an abnormal condition that needs a timely response.

In software operations, the equivalent is an alert or a page. An alarm needs a person to act, where a [trip](#trip) acts on its own. A condition that needs no response is better recorded as an [event](#event). See [Alarms](../guides/alarms.md).

## Alarm fatigue

When people receive so many alarms, most needing no response, that they become desensitized and miss the alarms that matter.

Also called the cry-wolf effect. See [Alarms](../guides/alarms.md#alarm-fatigue).

## Alarm flood

More alarms than an operator can handle. The UK alarm management guide, EEMUA 191, starts a flood at more than 10 new alarms in 10 minutes.

Also called an alarm storm. See [Alarms](../guides/alarms.md#floods).

## Algebraic Riccati equation

The matrix equation whose solution gives the optimal gain of a linear-quadratic regulator.

For the cost with weights $Q$ and $R$, it reads $\Pi B R^{-1} B^\top \Pi - \Pi A - A^\top \Pi - Q = 0$, and the gain is $K = R^{-1} B^\top \Pi$. SciPy's `solve_continuous_are` solves the same equation with the opposite sign. See [Optimal control](../guides/control-and-automation/state-space/optimal-control.md).

## Aliasing

A false, slower signal that appears in data when a channel is sampled too slowly for how fast its value changes.

To avoid it, sample at more than twice the fastest frequency in the signal, or remove faster content before sampling with an anti-aliasing [filter](#filter).

In [design of experiments](#design-of-experiments-doe), aliasing means something else: two effects share one estimate. See [Fractional factorials and aliasing](../guides/statistical-analysis.md#fractional-factorials-and-aliasing).

## Analog-to-digital converter (ADC)

The part of a DAQ that turns a sensor's voltage or current into a number.

Its number of bits sets its [resolution](#resolution): a 16-bit ADC divides its range into 65,536 steps.

## Asymptotic stability

A property of an equilibrium: nearby solutions converge to it, and the convergence is robust to the choice of the starting state.

An equilibrium that is asymptotically stable is also stable, so a small disturbance stays small and then dies out. Attractivity alone does not imply stability, as the Vinograd system shows. For a linear system $\dot{x} = Ax$, the origin is globally asymptotically stable when every eigenvalue of $A$ has a negative real part. See [Stability](../guides/control-and-automation/state-space/stability.md#asymptotic-stability-and-stability).

## Backpressure

A receiver making a sender wait when it can't keep up, instead of losing data.

TCP's flow control does this by telling the sender how much buffer space the receiver has left. See [Network performance](../guides/network-performance.md#backpressure).

## Bandwidth

The number of bits a link can carry each second.

What a system achieves in practice, its throughput, is often lower. See [Network performance](../guides/network-performance.md#bandwidth-and-throughput).

## Batch

A quantity of material made together, in one run of a process with a distinct start and end, and identified by a batch number.

Batch manufacturing is one of three manufacturing types, with [discrete manufacturing](#discrete-manufacturing) and [continuous processes](#continuous-process). Food manufacturing is a typical example. A batch is tested through samples taken from it.

## Bayesian filter

A recursive estimator that alternates a prediction from a process model with an update from a measurement, both expressed as probability distributions.

The discrete Bayes filter, the Kalman filter and the particle filter are Bayesian filters. They differ in how the belief is represented: an array, a Gaussian or a set of samples.

## Belief

A probability distribution over the possible values of a state, given everything measured so far.

In a discrete Bayes filter the belief is an array with one probability per state, summing to 1. The prior is the belief before a measurement and the posterior is the belief after it. See [Discrete Bayes filter](../guides/signal-processing-and-analysis/kalman/discrete-bayes.md).

## Belief

A probability distribution over the possible values of a state, given everything measured so far.

In a discrete Bayes filter the belief is an array with one probability per state, summing to 1. The prior is the belief before a measurement and the posterior is the belief after it. See [Discrete Bayes filter](../guides/signal-processing-and-analysis/kalman/discrete-bayes.md).

## Calibration

Comparing a sensor or instrument with a known reference, and recording the difference so its readings can be corrected.

Calibration doesn't change the sensor. Changing it so it reads correctly, such as by zeroing it, is a separate step called adjustment. Calibration is repeated on a schedule, because sensors [drift](#drift). Traceable calibration links a result to a reference, such as a national standard, through an unbroken chain of calibrations, each adding to the uncertainty.

## CAN bus

A recursive estimator that alternates a prediction from a process model with an update from a measurement, both expressed as probability distributions.

The discrete Bayes filter, the Kalman filter and the particle filter are Bayesian filters. They differ in how the belief is represented: an array, a Gaussian or a set of samples.

## CAN bus

A [communications bus](#communications-bus) that connects the controllers in a vehicle or machine, so they can exchange commands and measurements over one pair of wires.

Short for controller area network. See [Communications](../guides/communications.md#can).

## Carrier frequency offset

Summary: The difference between the frequency of a received carrier and the frequency of the receiver's local oscillator, caused by oscillator inaccuracy and Doppler shift.

Detail: A carrier offset appears in baseband IQ samples as a rotation of the constellation at a constant rate. Oscillator accuracy is specified in parts per million of the carrier frequency, so the offset grows with the center frequency.

## Channel

A named value that a system reads or writes, such as `inlet_pressure`, together with the series of values it records over time.

Also called a tag in SCADA, PLC and historian software, a signal, a point, or in flight test a parameter or measurand. In Nominal, a tag is something else: see [Tag](#tag).

A channel has a data type, and units if it's a quantity. It can hold a measurement, a command, a calculated value such as power from voltage and current, or a state such as whether a machine is running. Nominal's own definition is in the [platform glossary](https://docs.nominal.io/platform/reference/glossary/#channel).

## Characteristic impedance

The impedance that a transmission line, such as a coaxial cable, presents to a wave traveling along it, written Z0. RF and microwave systems usually use 50 Ω, and broadcast and cable television systems 75 Ω.

A load equal to Z0 absorbs the whole wave. See [The problem the Smith chart solves](../guides/signal-processing-and-analysis/smith-chart.md#the-problem-the-smith-chart-solves).

## Characterization

Testing that maps how a DUT behaves across its operating range, rather than checking that it passes.

Running a motor across a range of speeds and loads is a characterization. An acceptance test, by contrast, checks a DUT against [pass/fail criteria](#passfail-criteria).

## Closed loop

Control that keeps adjusting a command from a measurement of the result, so the result holds at its setpoint.

Also called feedback control. Open-loop control sends a command without checking the result. A motor controller that adjusts its motor's current to hold a commanded speed runs closed loop. See [Open loop vs closed loop control](../guides/introduction-to-control.md#open-loop-vs-closed-loop-control).

## Command

A value written to ask a system for something, such as "open the valve 40%" or "spin at 1,000 RPM".

Also called a demand, a request, a write, or an output. The value a command asks for is its [setpoint](#setpoint).

A command doesn't tell you what happened. The [measurement](#measurement) that shows its effect does.

## Communications bus

A data connection that a computer uses to send commands to instruments and read their measurements, as messages rather than as raw electrical signals.

Also called a bus, a fieldbus, or an industrial network. See [Communications](../guides/communications.md).

## Confidence interval

A range, computed from a sample, that contains the true value, such as a population mean, for a stated share of samples, such as 95%.

Also called confidence limits. See [Confidence intervals](../guides/statistical-analysis.md#confidence-intervals).

## Constellation

The set of points on the IQ plane that a modulation scheme can send.

Each point is one symbol, with an amplitude and a phase. BPSK has 2 points, QPSK 4 and 16-QAM 16. At a fixed average power, more points sit closer together, so a higher-order constellation carries more bits per symbol and tolerates less noise. FSK cannot be drawn as a constellation, because its symbols differ in frequency.

## Continuous process

A process that runs without breaks between units of product, such as a refinery, or a rolling mill making aluminum sheet.

Its product has no natural identity, so it's identified by a window of time or quantity, or by the coil or reel it's wound onto.

## Control chart

A plot of a measured characteristic against time or sample number, with a center line at the in-control mean and limits three standard deviations either side. A point outside the limits, or a pattern inside them, means the process has changed.

See [Control charts](../guides/statistical-analysis.md#control-charts).

## Control cycle

One pass of the loop that control software runs at a set rate: read the latest commands and measurements, decide, and write the results.

Also called a control loop, a tick, or on a PLC a scan cycle. Its rate is the loop rate, in hertz (Hz).

## Control point

A general name for a sensor or an actuator, or for the I/O point it connects to.

See [Sensor](#sensor), [Actuator](#actuator) and [I/O point](#io-point).

## Control software

Software that reads a system's channels, decides what each actuator should do, and writes commands, in a loop at a set rate.

Also called control logic, control code, or on a PLC a PLC program or ladder logic.

Control software works with channels, not with hardware. [Drivers](#driver) connect channels to hardware.

## Controllability

The property that some input can move a system from any state to any other state in finite time.

A linear system $\dot{x} = Ax + Bu$ with $n$ states is controllable if and only if the controllability matrix $[B, AB, \dots, A^{n-1}B]$ has rank $n$ (the Kalman criterion). A system that fails the test has states that no input can reach, often because of a symmetry. See [Controllability](../guides/control-and-automation/state-space/controllability.md).

## Costas loop

Summary: A phase-locked loop that recovers the carrier frequency and phase of a BPSK or QPSK signal from the received symbols.

Detail: Its phase error, formed from the in-phase and quadrature components of the corrected samples, is zero when the constellation points lie on their ideal positions. It has a 90-degree phase ambiguity for QPSK, which differential coding resolves.

## Covariance matrix

A square matrix that holds the variance of each variable on its diagonal and the covariance of each pair of variables off it.

A covariance matrix is symmetric and positive semi-definite. Dividing a covariance by the product of the two standard deviations gives the correlation coefficient, from -1 to 1. A Kalman filter keeps its uncertainty as a covariance matrix, and the off-diagonal terms let a measurement of one variable correct another. See [Multivariate Kalman filter](../guides/signal-processing-and-analysis/kalman/multivariate-kalman.md).

## Current loop

A way of sending a measurement or command as an electrical current between 4 and 20 mA, where 4 mA is the bottom of the range and 20 mA the top.

Also called a 4–20 mA signal. Because the bottom of the range is 4 mA, a reading of 0 mA means a broken wire rather than a zero value. See [Sensors and instrumentation](../guides/sensors-and-instrumentation.md#420-ma-current-loops).

## Data acquisition (DAQ)

Hardware that connects sensors and actuators to a computer. It reads the sensors' signals and drives the actuators.

Also called a DAQ system, an I/O system, remote I/O, or a data logger if it records on its own. Its modules plug into a chassis. A [PLC](#plc) reads and drives I/O too, and also runs control software on the same hardware.

## Data lake

Low-cost storage that holds raw data as files in open formats, such as Parquet, and applies a schema when the data is read. A [lakehouse](#lakehouse) adds database features over it, such as transactions and versioning.

See [Warehouses, lakes and lakehouses](../guides/engineering-data.md#warehouses-lakes-and-lakehouses).

## Data warehouse

A database that collects data from a business's operational systems for reporting and decision support, written to a schema chosen in advance.

See [Warehouses, lakes and lakehouses](../guides/engineering-data.md#warehouses-lakes-and-lakehouses).

## Deadband

A band within which a change is ignored, so small fluctuations don't cause a reaction.

Also called a dead zone. It's used in several places:

- **Control:** around a setpoint, so the controller doesn't act on every small error.
- **Alarms:** past an [alarm](#alarm)'s limit, so a noisy value must come back by a margin before the alarm clears.
- **Historians:** a [historian](#historian) stores a new value only when it differs from the last stored value by at least the deadband.
- **Metrology:** an instrument's insensitivity: the largest change in the measured quantity, in either direction, that doesn't change its reading.

## Decibel (dB)

Ten times the base-10 logarithm of a power ratio, which turns multiplying ratios into adding decibels.

dBm is a power relative to 1 mW and dBW one relative to 1 W. Twenty times the logarithm is used for voltage or current amplitude ratios.

## Decimation

Keeping every Mth sample of a signal, which divides the sample rate by M.

A low-pass filter must come first. Without it, energy outside the new span folds into it as aliasing. See [Filtering and decimation](../guides/signal-processing-and-analysis/sdr/filtering-and-decimation.md#decimation).

## Derating

Lowering a device's allowed output, such as its current, when conditions such as temperature make full output unsafe.

A motor controller can derate as it heats up, so its motor may fall short of its command near the temperature limit.

## Derived channel

A channel calculated from other channels rather than measured, such as power calculated from voltage and current.

Also called a calculated channel, a computed channel, or a math channel. In a Nominal workbook, a formula or transform builds one from other channels after the test.

## Design of experiments (DOE)

A method for choosing test points in advance, so that the results separate the effect of each input, and of their interactions, from random variation.

See [Design of experiments](../guides/statistical-analysis.md#design-of-experiments).

## Design testing

Testing a design, once per version, on a few representative units, to show it meets its requirements with margin.

Also called qualification testing, or in hardware product development a design validation test (DVT). Compare [production testing](#production-testing). See [Test design](../guides/test-design.md).

## Device under test (DUT)

The device or system a test stand tests, such as a motor, a valve or a circuit board.

Also called a unit under test (UUT), a test article, equipment under test (EUT), or in materials testing a specimen.

## Discrete manufacturing

Making separate units that each keep their own identity, such as a serial number.

Assembling electronic and mechanical parts, and machining parts, are discrete.

## Downsampling

Reducing data to fewer values, such as the minimum and maximum of each time bucket, so a chart can show a long recording. Downsample for display, and keep the raw data.

See [Downsampling for display](../guides/engineering-data.md#downsampling-for-display).

## Drift

A slow change in a sensor's reading over time, when the quantity it measures hasn't changed.

Zero drift shifts the whole reading. Span drift changes how far the reading moves for a given change in the quantity. [Calibration](#calibration) measures both, so they can be corrected. A change caused by temperature is a separate error, the temperature error.

## Driver

The software that talks to one piece of hardware and turns its signals into channel values, and channel values into its signals.

Also called a device driver, an instrument driver, or a hardware adapter.

## Duty cycle

The fraction of time something is on. For a pulsed signal, such as one that drives a motor, it's the fraction of each cycle the signal is high.

For a device, duty cycle also means the pattern of running and resting it needs to stay within its temperature limits.

## Dwell

Holding a command steady for a set time, so the measurements can settle and be recorded.

Also called a hold. A long dwell, such as one to see how hot a DUT gets, is called a soak.

## Dynamometer (dyno)

A test stand that loads a motor or engine and records its speed and torque.

The motors that apply the load are also called load motors, absorbers or absorption units.

## E-stop

An emergency stop button that removes power from a machine's actuators, and keeps the machine stopped until someone resets it.

Also called an emergency stop, an emergency off (EMO), or a kill switch. An E-stop backs up [guards](#guard) and other controls, and doesn't replace them. It has to stop the machine in [stop category](#stop-category) 0 or 1. See [Safety](../guides/safety.md#emergency-stop).

## Effective sample size

An estimate of how many particles in a weighted set contribute to a particle filter's estimate, $1/\sum_i w_i^2$.

It equals the number of particles $N$ when all weights are equal and 1 when one particle holds all the weight. A filter commonly resamples when it falls below a threshold such as $N/2$. See [Particle filters](../guides/signal-processing-and-analysis/kalman/particle-filters.md#degeneracy-and-resampling).

## Eigenvalue

A number by which a matrix scales some nonzero vector, the eigenvector, without changing its direction.

A matrix $A$ has eigenvalue $s$ and eigenvector $v$ when $A v = s v$. For the system $\dot{x} = A x$, the real part of an eigenvalue sets whether the matching mode decays or grows, and the imaginary part sets its oscillation rate. The eigenvalues are the roots of $\det(sI - A) = 0$. See [Eigenvalues, modes and poles](../guides/control-and-automation/state-space/linear-systems.md#eigenvalues-modes-and-poles).

## Encoder

A sensor on a shaft that reports its position or speed as a stream of pulses.

A tachometer measures speed only.

## Endianness

The order in which a multi-byte number's bytes are stored: big-endian stores the most significant byte first, little-endian the least significant.

A binary file does not record its byte order, so a reader must know it. SigMF data types end in `_le` or `_be`. Most current computers are little-endian. See [IQ files and SigMF](../guides/signal-processing-and-analysis/sdr/iq-files-and-sigmf.md).

## Engineering control

A hazard control built into the equipment that keeps people away from a hazard, such as a guard, an interlock, or fail-safe wiring.

Engineering controls work without anyone having to remember them, so the [hierarchy of controls](#hierarchy-of-controls) ranks them above administrative controls and PPE.

## Engineering units

The units a quantity is measured in, such as psig, RPM or °C, as opposed to the raw electrical signal a sensor sends.

Also called EU or scaled units. The raw signal is also called raw counts or the raw value. Converting one to the other is called scaling. [Calibration](#calibration) checks that conversion, so it can be corrected.

## Equilibrium

A state of a dynamical system that stays unchanged if the system starts there.

For a system $\dot{x} = f(x)$, an equilibrium $x_e$ satisfies $f(x_e) = 0$. A system can have several equilibria, and a globally attractive equilibrium is its only one. See [Stability](../guides/control-and-automation/state-space/stability.md#equilibria).

## Equipment protection

Protecting a machine, a plant or its product from damage, as opposed to [safety](#safety), which protects people.

Also called asset protection or machine protection. Accelerators call the system that does it a machine protection system (MPS). See [Safety and equipment protection](../guides/safety.md#safety-and-equipment-protection) and [Protecting equipment](../guides/safety.md#protecting-equipment).

## Event

In Nominal, a named point or span of time on one or more assets, such as a test step, a fault or a limit violation. You review events in a workbook.

See Nominal's [Event](https://docs.nominal.io/platform/reference/glossary/#event) entry.

## Excitation

Power that a DAQ supplies to a sensor so it can work, such as a voltage across a strain gauge.

In vibration and acoustics testing, excitation also means the [stimulus](#stimulus-and-response) applied to the DUT.

## Extended Kalman filter (EKF)

- Summary: A Kalman filter for nonlinear models that linearizes the process and measurement functions at the current estimate.
- Detail: The EKF replaces the matrices F and H of the linear filter with the Jacobians of the nonlinear functions, evaluated at the latest state estimate. The state is still propagated through the nonlinear function itself. It requires derivatives and is not optimal. See [Nonlinear filtering: EKF and UKF](../guides/signal-processing-and-analysis/kalman/nonlinear-filters.md).

## Eye diagram

A display that overlays many short segments of a received digital signal, each aligned to the symbol timing.

The pattern resembles an eye. The height of the opening is the margin against noise, and the width is the margin against timing error. Noise, intersymbol interference and timing error close the eye. A complex signal has one eye for I and one for Q.

## Fail-safe

A design where a failure, such as a power loss or a broken wire, leaves the system in a safe state.

Also called de-energize-to-trip, or fail-safe wiring when the wiring does it. A fail-safe valve or circuit needs power to stay in its running state, so losing power moves it to the safe one. For example, a normally open vent valve releases a vessel's pressure when it loses power. See [Safety](../guides/safety.md#fail-safe-design).

## Failure mode and effects analysis (FMEA)

A review that lists each way each part of a system can fail, what happens as a result, and how the failure is detected or prevented.

A [risk assessment](#risk-assessment) starts from hazards. An FMEA starts from failures. Its types include design FMEA (DFMEA) and process FMEA (PFMEA). See [Systems engineering](../guides/systems-engineering.md#failure-mode-and-effects-analysis).

## Fast Fourier transform (FFT)

An efficient way to compute the discrete Fourier transform, which turns a record of samples into a [spectrum](#spectrum). A record of N samples taken at a sample rate fs gives frequency bins fs/N apart, up to fs/2.

See [From samples to a spectrum](../guides/frequency-domain.md#from-samples-to-a-spectrum).

## Filter

Processing that removes unwanted parts of a signal, such as a low-pass filter, which removes fast noise and keeps slow changes.

A filter can be hardware, before the ADC, or software, after it. Filtering delays a signal slightly, which matters for [closed-loop](#closed-loop) control. See [Filters in the frequency domain](../guides/frequency-domain.md#filters-in-the-frequency-domain).

## FIR filter (finite impulse response)

A filter whose output is a weighted sum of the latest input samples, with the weights called taps.

Its impulse response is the list of taps and has finite length. Filtering is the convolution of the signal with the taps. See [Filtering and decimation](../guides/signal-processing-and-analysis/sdr/filtering-and-decimation.md#filter-taps-and-convolution).

## Fixture

Hardware that holds a DUT in place on a test stand and connects it to the stand's sensors, actuators and power.

Also called a jig, or for electronics a test socket.

## Flow meter

A sensor that measures how much fluid passes per unit of time, such as liters per minute.

A rotameter is a flow gauge with no electrical output: a float rides up a tapered tube as flow increases, and you read it by eye.

## Front panel

The physical controls and display on an instrument, such as knobs, buttons and a screen, for operating it by hand.

Also called a local interface. LabVIEW calls each program's user interface a front panel, after the instruments its programs imitate. A LabVIEW front panel is an [HMI](#hmi) on a screen, not part of an instrument. See [Sensors and instrumentation](../guides/sensors-and-instrumentation.md#instruments).

## Gauge pressure

Pressure measured relative to the surrounding air, in units such as psig, so an open tank reads 0.

Absolute pressure, in psia, is measured relative to a vacuum. Differential pressure, in psid, is the difference between two points.

## Gauge R&R

A study that measures the same items repeatedly, to split a measurement's variation into repeatability, over a short time, and reproducibility, such as between operators or from day to day.

Sources define reproducibility differently. [NIST's statistics handbook](https://www.itl.nist.gov/div898/handbook/mpc/section4/mpc44.htm) includes day-to-day changes at one site. The [International Vocabulary of Metrology](https://www.bipm.org/en/doi/10.59161/jcgm200-2012) calls those intermediate precision, and keeps reproducibility for a change of site, operator or instrument. See [Measurement system analysis](../guides/statistical-analysis.md#measurement-system-analysis).

## Gaussian distribution

A bell-shaped probability distribution, described by its mean and variance. Also called a normal distribution.

About 68% of values fall within one standard deviation of the mean, 95% within two and 99.7% within three. The product and the sum of Gaussians are Gaussians, which is why a Kalman filter can carry a belief as two numbers. See [A Gaussian as a belief](../guides/signal-processing-and-analysis/kalman/kalman-filter-1d.md#a-gaussian-as-a-belief).

## Genealogy

The record of what went into each product, and what each material and machine went into.

Also called material traceability. A backward trace goes from a product to its materials, and to the equipment that made and tested it. A forward trace goes from a material [lot](#lot) or a machine to every product it touched.

## Golden unit

A unit known to be good, kept as a reference to develop and check production tests.

Also called a golden sample or reference unit. A golden unit can degrade over time, so check it against its own history. See [Test design](../guides/test-design.md#the-golden-unit).

## GPIB

General Purpose Interface Bus: a parallel instrument bus, standardized as IEEE 488, in which a controller addresses up to 15 devices.

Each device has a primary address from 0 to 30, and a controller addresses one device as the talker and others as listeners. See [VISA, SCPI and PyVISA](../guides/test-and-measurement/instrument-control/visa-and-pyvisa.md).

## GPIB (IEEE-488)

A short-range, eight-bit parallel bus, developed by Hewlett-Packard and standardized as IEEE 488.1, that connects test instruments to a computer.

Also called the General Purpose Interface Bus or HP-IB. Test equipment still uses it. See [The Python instrument control ecosystem](../guides/test-and-measurement/instrument-control/instrument-control-landscape.md).

## Gray code

An ordering of binary numbers in which neighboring values differ in one bit.

Constellations are labeled with a Gray code, so that a noise-induced decision error between neighboring points causes one bit error, not several.

## Ground loop

Unwanted current that flows when two connected devices are grounded at points with slightly different voltages, which adds [noise](#noise) or an offset to measurements.

Electrically isolating the devices breaks the loop.

## Guard

A physical barrier that keeps people away from a hazard, such as moving parts.

Also called guarding, a shield or an enclosure. A guard is an [engineering control](#engineering-control). An interlocked guard also stops the machine when it's opened.

## Hardware-in-the-loop (HiL)

Testing the real controller hardware, with its real inputs and outputs, against a model of the system it controls, running in real time on a test system.

HiL testing can repeat faults and edge cases that would be dangerous or expensive on the real system. Compare [MiL](#model-in-the-loop-mil), [SiL](#software-in-the-loop-sil) and [PiL](#processor-in-the-loop-pil). See [Test design](../guides/test-design.md#testing-before-the-hardware-is-ready-mil-sil-pil-and-hil).

## Harmonic

A frequency at a whole multiple of a fundamental frequency. A repeating signal that isn't a pure sine wave has harmonics, such as mains interference at multiples of 50 Hz or 60 Hz.

See [Time domain and frequency domain](../guides/frequency-domain.md#time-domain-and-frequency-domain).

## Hazard

A source of possible harm, such as stored air pressure, a spinning shaft, or a live electrical circuit.

Risk combines how likely the harm is with how bad it would be. [Hazard controls](#hazard-control) reduce it.

## Hazard control

A measure that reduces the risk from a hazard, such as a guard, a procedure, or safety glasses.

Also called a safety control, or a control. This is a different sense from [control software](#control-software) or [closed-loop](#closed-loop) control. Hazard controls are chosen in the order of the [hierarchy of controls](#hierarchy-of-controls).

## Hierarchy of controls

The order in which to choose hazard controls, from most to least effective: elimination, substitution, engineering controls, administrative controls, and personal protective equipment (PPE).

An ordinary control system's [trips](#trip) get little or no credit as protection for people. See [Safety](../guides/safety.md#the-hierarchy-of-controls).

## Historian

A database that records the time series of a plant's or machine's tags, so operators can look back at them.

Also called a process historian or a data historian. See [Historians](../guides/engineering-data.md#historians).

## HMI

Short for human-machine interface: the screen an operator uses to watch a machine or process and send it commands.

Also called an operator interface, a control app, or a SCADA screen. An instrument's [front panel](#front-panel) is its own physical HMI.

## Human safety

Protecting people from harm. Safety standards call this [safety](#safety).

Also called personnel safety, personnel protection or operator safety. Compare [equipment protection](#equipment-protection).

## Hysteresis

When a reading or a switch point depends on which direction the value is moving.

A pressure switch that turns a compressor off at a high pressure and back on at a lower one has hysteresis on purpose, so the compressor doesn't switch on and off rapidly. In a sensor, hysteresis is an error: its reading on the way up differs from its reading on the way down.

## I/O point

One input or output on a DAQ, wired to one sensor or actuator.

Also called a point, an I/O channel, a physical channel, or a control point. The four kinds are analog input, digital input, analog output and digital output, abbreviated AI, DI, AO and DO. See [Sensors and instrumentation](../guides/sensors-and-instrumentation.md#daq-inputs-and-outputs).

## Impedance matching

Adding parts between a source and a load, such as inductors and capacitors, so that the load reflects none of the signal sent to it.

See [Designing a matching network](../guides/signal-processing-and-analysis/smith-chart.md#designing-a-matching-network).

## Impulse response

The output of a linear system that starts at rest when its input is a unit impulse.

The output for any input is the convolution of the input with the impulse response, and the step response is its running integral. See [Input-output behavior](../guides/control-and-automation/state-space/input-output-behavior.md).

## Innovation (residual)

The difference between a measurement and the filter's prediction of it, $\mathbf y = \mathbf z - \mathbf H\bar{\mathbf x}$.

For a filter whose model and noise covariances are correct, the innovations are zero-mean white noise with covariance $\mathbf S = \mathbf H\bar{\mathbf P}\mathbf H^\mathsf T + \mathbf R$. Testing them against this, with the normalized innovation squared, checks the filter without the true state. See [Designing and tuning Kalman filters](../guides/signal-processing-and-analysis/kalman/tuning-kalman-filters.md).

## Instrument

A self-contained device with its own transducers and electronics built in, and any actuators it needs, which a computer controls over a communications bus and a person through its front panel.

Also called an integrated instrument or a smart device. In metrology, any device used for making measurements is a measuring instrument. A motor controller and a programmable power supply are both instruments in the first sense. See [Sensors and instrumentation](../guides/sensors-and-instrumentation.md#instruments).

## Interaction

In [design of experiments](#design-of-experiments-doe), when the effect of one factor on a response depends on the level of another factor.

See [Why one factor at a time misses interactions](../guides/statistical-analysis.md#why-one-factor-at-a-time-misses-interactions).

## Interface control document (ICD)

A document that defines an interface between two parts of a system, so both sides build to the same definition.

An ICD covers the physical, electrical, data and behavioral details of the interface, and who owns each side.

## Interlock

A condition that must be true before a machine allows an action, or that stops the machine if it changes, such as a switch on a guard or a test cell's door.

An interlock that protects people is a [safety function](#safety-function), built and rated as one, such as a switch wired [fail-safe](#fail-safe) or logic in a [safety controller](#safety-controller). An interlock can also protect equipment, such as control software that sends motor commands only while a machine is running. See [Guards and interlocks](../guides/safety.md#guards-and-interlocks).

## Intersymbol interference (ISI)

Distortion in which a symbol affects the samples of the symbols after it.

Filtering lengthens each pulse in time, so neighboring pulses overlap. The overlap does not matter at the sampling instants if the pulse shape is zero at every nonzero multiple of the symbol period, as a raised-cosine pulse is. A filter that is too narrow, or a receiver that samples at the wrong time, leaves ISI.

## IQ samples

Complex numbers, each holding the amplitude and phase of a radio signal at one instant: I, the in-phase part, is the real part, and Q, the quadrature part, is the imaginary part.

A software-defined radio produces them at its [sample rate](#sample-rate). See [What is a software-defined radio?](../guides/signal-processing-and-analysis/sdr/sdr-overview.md#iq-samples).

## ISA-95

The standard for connecting a factory's control systems to its business systems, published internationally as IEC 62264.

It splits a factory's systems into five levels, from the physical process at level 0 to business planning at level 4, and defines common models for equipment, physical assets, materials and tests. The [MES](#manufacturing-execution-system-mes) is level 3.

## Jacobian

- Summary: The matrix of first-order partial derivatives of a vector function, which gives its best linear approximation near a point.
- Detail: Row i, column j holds the derivative of output i with respect to input j. The extended Kalman filter evaluates the Jacobians of its process and measurement functions at the current estimate.

## Jitter

The variation in latency from one message to the next.

Where values are timestamped when they arrive, jitter shows up as uneven gaps between samples. See [Network performance](../guides/network-performance.md#jitter).

## Kalman filter

A recursive estimator that combines a model's prediction with each new measurement, weighting them by their uncertainties.

The filter carries an estimate and its variance. Each cycle predicts the next state from a model, which raises the variance, then corrects the prediction with the measurement, which lowers it. The weight given to the measurement is the Kalman gain. See [One-dimensional Kalman filter](../guides/signal-processing-and-analysis/kalman/kalman-filter-1d.md).

## Kalman gain

The weight, between 0 and 1, that a Kalman filter gives to a measurement against its prediction.

In one dimension, K = P / (P + R), where P is the variance of the prediction and R the variance of the measurement. A noisy sensor gives a small gain and an uncertain prediction gives a large one. See [The Kalman gain](../guides/signal-processing-and-analysis/kalman/kalman-filter-1d.md#the-kalman-gain).

## Lakehouse

A data lake with database features added over its files, such as transactions, data versioning, auditing and query optimization.

The files stay in open formats, such as Parquet, so other tools can still read them directly. See [Data lake](#data-lake), and [Legacy data lakehouse or purpose-built lakehouse](../guides/legacy-vs-purpose-built-lakehouse.md) for what engineering data needs from one.

## Latency

The delay between something happening and its effect showing up, such as between a sensor reading and the value appearing on screen.

Also called lag or delay. See [Network performance](../guides/network-performance.md#latency).

## Leak check

A test that fills a vessel with pressure, seals it, and measures how fast the pressure drops.

Also called a leak test or a pressure decay test. The test passes if the pressure drops more slowly than an allowed rate.

## Likelihood

The probability of a measurement for each possible value of the state.

The likelihood is not a distribution over the state and does not sum to 1. A Bayesian update multiplies the prior by the likelihood and normalizes the product to get the posterior.

## Limit

A value a measurement must stay above or below. A test limit decides pass or fail. An alarm limit causes an [alarm](#alarm), which asks an operator to act. A protection limit causes a [trip](#trip), which protects the equipment.

Also called a threshold or a bound, or in rocket engine testing a redline. Upper and lower limits together make an allowed range.

## Linear time-invariant (LTI) system

A system whose state-space equations have constant matrices, so that responses add up and shift with the input.

The model has the form $\dot{x} = A x + B u$ with output $y = C x + D u$. Responses to weighted sums of inputs and initial states are the same weighted sums of responses, and delaying the input delays the response by the same time. The response splits into an internal part, from the initial state, and an external part, from the input. See [Linear systems](../guides/control-and-automation/state-space/linear-systems.md).

## Linear-quadratic regulator (LQR)

A state feedback controller whose gain minimizes a cost that adds a weighted quadratic penalty on the state and on the input.

For a plant $\dot{x} = A x + B u$, the cost is $J = \int_0^\infty x^\top Q x + u^\top R u \, dt$ with symmetric positive definite weights $Q$ and $R$. When the plant is controllable, the minimizer is $u = -K x$ with $K = R^{-1} B^\top \Pi$, where $\Pi$ solves the algebraic Riccati equation, and the closed loop is asymptotically stable. Only the relative size of the weights matters. See [Optimal control](../guides/control-and-automation/state-space/optimal-control.md).

## Link budget

An accounting of the gains and losses between a transmitter and a receiver, which gives the received signal power.

Compared with the receiver's noise power, it gives the {gloss}`SNR <signal-to-noise ratio>` and the link margin. See [Noise, SNR and link budgets](../guides/signal-processing-and-analysis/sdr/noise-snr-and-link-budgets.md).

## Load cell

A sensor that measures force, using strain gauges that stretch slightly under load.

A load cell needs [excitation](#excitation) from the DAQ. A [torque sensor](#torque-sensor) works the same way, on a twisting shaft.

## Lockout/tagout (LOTO)

A procedure that isolates every energy source on a machine, such as electrical power or air pressure, and locks it off before anyone works on it.

Each person working puts their own lock and tag on the isolation point. Lockout/tagout is an [administrative control](#administrative-control) that uses physical locks. Pressing an E-stop isn't lockout, because anyone can release it. See [Safety](../guides/safety.md#lockouttagout).

## Lot

An identified quantity of material of uniform character and quality, such as a [batch](#batch), part of a batch, or the amount a [continuous process](#continuous-process) makes in a set time.

A lot number identifies a lot, and links it to its history. See [Genealogy](#genealogy).

## Machine safety

A term with two opposite meanings. In the machinery standards, "safety of machinery" means protecting people from a machine's hazards. Some facilities use "machine safety" for protecting the machine itself, which this glossary calls [equipment protection](#equipment-protection).

NIF's Machine Safety System (MSS), for example, protects only the machine. See [Safety and equipment protection](../guides/safety.md#safety-and-equipment-protection).

## Manufacturing execution system (MES)

The factory software that tracks each unit through production, including what to test it against and whether it passed.

In a production test, the test executive gets the unit's details from the MES, and sends the result back.

## MCAP

An open source container file format for timestamped messages, designed for recording data from robots and other publish-subscribe systems.

An MCAP file stores whole messages in the order they were logged, in whatever encoding the system already uses, such as Protobuf, ROS or JSON. It's the default log format in ROS 2. An MCAP channel is a stream of messages on a topic, not a single measured value as a [channel](#channel) is in these guides. See [Test data file formats](../guides/test-data-file-formats.md#mcap).

## Measurement

A value a sensor reports about what actually happened, such as a pressure or a speed.

Also called a reading, a sample, feedback, a readback, telemetry, or in process control the process value (PV). In metrology, a measurement is the process of obtaining a value, and the value it gives is the measured value.

## Model-in-the-loop (MiL)

Testing a model of a controller against a model of the system it controls, with nothing physical involved.

The first in-the-loop stage, before [SiL](#software-in-the-loop-sil). See [Test design](../guides/test-design.md#testing-before-the-hardware-is-ready-mil-sil-pil-and-hil).

## Noise

Random variation in a measurement that doesn't come from the quantity being measured.

Signal-to-noise ratio (SNR) compares the size of the real signal with the noise. [Filters](#filter), shielded cables and electrical isolation reduce noise.

## Noise figure (NF)

How much a device degrades the signal-to-noise ratio, in decibels.

It is the input SNR divided by the output SNR, referred to a standard 290 K source. In an amplifier chain, the first stage sets most of it (the Friis formula). See [Noise, SNR and link budgets](../guides/signal-processing-and-analysis/sdr/noise-snr-and-link-budgets.md#noise-figure-and-the-friis-cascade).

## Normalized innovation squared (NIS)

The statistic $\mathbf y^\mathsf T\mathbf S^{-1}\mathbf y$, which follows a chi-squared distribution when a Kalman filter is consistent.

Its degrees of freedom equal the number of measurement components, and its time average should be near that number. A mean well above it indicates a $\mathbf Q$ or model that is too small, and one below it indicates noise covariances that are too large. See [Designing and tuning Kalman filters](../guides/signal-processing-and-analysis/kalman/tuning-kalman-filters.md).

## Normally open (NO)

A valve that's open when it has no power, so losing power lets fluid through.

Also called fail-open. A normally closed (NC) valve is the opposite.

For an electrical contact, normally open means the circuit is open, so no current flows, when it isn't actuated. That's the opposite effect from a normally open valve.

## Observability

The property that the measured output of a system determines its initial state, and with it every later state.

A linear system is observable if and only if the matrix $[C; CA; \dots; CA^{n-1}]$ has rank $n$, the number of state variables. The number and position of sensors both matter: in a symmetric network, a single sensor can leave a pattern of states invisible. Observability of $(A, C)$ is equivalent to controllability of $(A^\top, C^\top)$. See [Observers](../guides/control-and-automation/state-space/observers.md).

## Observer (state observer)

A model of a system that is run alongside it and corrected with the measured output, so that its state estimate converges to the true state.

The observer has the form $\dot{\hat{x}} = A\hat{x} + Bu - L(\hat{y} - y)$ for a linear system, and the estimation error obeys $\dot{e} = (A - LC)e$. The observer gain $L$ sets the eigenvalues of $A - LC$ and with them the speed of convergence. A high gain converges fast but passes more sensor noise into the estimate. See [Observers](../guides/control-and-automation/state-space/observers.md).

## Operating envelope

The range of conditions, such as speed, load, pressure and temperature, that a device or system is designed to run in.

Also called the operating range, or for power electronics the safe operating area (SOA).

## Order (rotating machinery)

A frequency expressed as the number of times something happens per revolution of a reference shaft. The frequency in Hz is the order times the shaft's speed in RPM, divided by 60, and a gear's mesh order equals its tooth count.

See [Rotating machinery and orders](../guides/frequency-domain.md#rotating-machinery-and-orders).

## Particle filter

A state estimator that represents the probability distribution of a system's state with many weighted random samples, called particles.

Each particle is a candidate state. The filter moves the particles with the system model, weights them by how well they match each measurement, and resamples them when a few particles hold most of the weight. Also called sequential Monte Carlo. It handles nonlinear models and multimodal or non-Gaussian distributions, at a cost that grows with the number of particles and, exponentially, with the dimension of the state. See [Particle filters](../guides/signal-processing-and-analysis/kalman/particle-filters.md).

## Pass/fail criteria

The conditions a test result must meet for the DUT to pass, such as a maximum leak rate.

Also called acceptance criteria. They come from the DUT's specification.

## Passband

The range of frequencies a filter lets through; the stopband is the range it blocks.

The transition band lies between them. See [Filtering and decimation](../guides/signal-processing-and-analysis/sdr/filtering-and-decimation.md#what-a-filter-does).

## Personal protective equipment (PPE)

Equipment people wear to reduce their exposure to a hazard, such as safety glasses, gloves, or hearing protection.

PPE is the last level of the [hierarchy of controls](#hierarchy-of-controls). Use it with the other controls, not instead of them.

## Phase-locked loop (PLL)

Summary: A feedback circuit or algorithm that makes the phase of its oscillator follow the phase of an input signal.

Detail: A phase detector compares the oscillator's phase with the input's, a loop filter smooths the error, and the error adjusts the oscillator's frequency. Receivers use PLLs to recover carrier phase and symbol timing. See [Synchronization](../guides/signal-processing-and-analysis/sdr/synchronization.md).

## PID control

A closed-loop control method that sets its output from the error between the setpoint and the measurement: in proportion to the error (P), to its sum over time (I), and to its rate of change (D).

Tuning a PID controller means choosing how much weight each term gets. See [PID control](../guides/pid-control.md#pid-tuning).

## PLC

Short for programmable logic controller: a rugged industrial computer that reads inputs, runs control software in a fixed scan cycle, and drives outputs.

PLCs are programmed in languages such as ladder logic.

## Pole (of a linear system)

An eigenvalue of the state matrix of a linear system.

The system is asymptotically stable when every pole has a negative real part. A pair with a nonzero imaginary part makes the response oscillate. See [Eigenvalues, modes and poles](../guides/control-and-automation/state-space/linear-systems.md#eigenvalues-modes-and-poles).

## Pole placement

The design of a feedback gain so that the poles of the closed loop are at chosen locations.

For a controllable system, any set of $n$ poles that is closed under complex conjugation can be assigned with a state feedback gain. SciPy's `scipy.signal.place_poles` computes the gain. See [State feedback](../guides/control-and-automation/state-space/state-feedback.md).

## Power spectral density (PSD)

A [spectrum](#spectrum) whose power in each bin is divided by the bin spacing, in units such as g²/Hz, so a broadband random signal reads the same at any resolution. Use it for random signals, and an amplitude spectrum for tones.

See [Amplitude spectrum or power spectral density](../guides/frequency-domain.md#amplitude-spectrum-or-power-spectral-density).

## Precision

How close repeated measurements of the same value are to each other.

Repeatability is precision under unchanged conditions: the same operator, instrument and place, over a short time. A precise sensor can still be inaccurate, if it's off by the same amount every time. Compare [accuracy](#accuracy).

## Pressure regulator

A valve that holds the pressure downstream of it at a set value, as long as the supply pressure is higher.

An electronic pressure regulator takes its setpoint as a command.

## Process capability

How well an in-control process fits inside its specification limits. Cp compares the limits' width with six standard deviations, and Cpk also accounts for a mean that's off center.

See [Process capability](../guides/statistical-analysis.md#process-capability).

## Process noise (Q)

The covariance matrix $\mathbf Q$ in a Kalman filter that represents the motion the model does not describe.

Process noise is added to the predicted state covariance at each step. A $\mathbf Q$ that is too small makes the estimate lag changes in the true state, and one that is too large passes measurement noise into the estimate. In the discrete white noise acceleration model, $\mathbf Q = \sigma_a^2\,\boldsymbol\Gamma\boldsymbol\Gamma^\mathsf T$ for a noise gain vector $\boldsymbol\Gamma$. See [Designing and tuning Kalman filters](../guides/signal-processing-and-analysis/kalman/tuning-kalman-filters.md).

## Processor-in-the-loop (PiL)

Testing a controller's code on its target processor against a model of the system it controls, to check it gives the same results as on a desktop computer.

PiL can also measure how long the code takes to run on the target. It comes between [SiL](#software-in-the-loop-sil) and [HiL](#hardware-in-the-loop-hil). See [Test design](../guides/test-design.md#testing-before-the-hardware-is-ready-mil-sil-pil-and-hil).

## Production testing

Testing every unit built, to catch the ones built wrong.

Also called acceptance testing, or end-of-line (EOL) testing on a production line. Compare [design testing](#design-testing). See [Test design](../guides/test-design.md).

## Proof test

A test that pressurizes a part to a set pressure, above what it sees in service, to prove it holds without damage.

Also called a proof pressure test.

## Proportional valve

A valve that opens partway, in proportion to its command, rather than only open or shut.

Compare a [solenoid valve](#solenoid-valve).

## Provenance

The record of where data came from and what was done to it.

Also called data provenance. For a recording of a test, it covers the source of each channel, its units, the software that wrote the data, each change made afterward, and the unit that was tested. See [Data provenance](../guides/data-provenance.md).

## Pulse shaping

Filtering a symbol stream with a low-pass filter so that its spectrum occupies a limited band.

A rectangular pulse has a sinc spectrum with large sidelobes. A raised-cosine pulse, usually split into a root raised-cosine filter at the transmitter and another at the receiver, confines the signal to about the symbol rate times one plus the roll-off factor, with no intersymbol interference at the sampling instants.

## Ramp

Changing a command gradually at a set rate, instead of in one step.

The rate is the ramp rate, such as RPM per second.

## Range

The interval of values a sensor or channel can measure, such as 0 to 100 psig.

Also called the measurement range. Its width, such as 100 psig, is the span. The top of the range is full scale (FS), and a sensor's specifications can be given as a percentage of it, such as ±0.5% FS.

## Rauch-Tung-Striebel (RTS) smoother

Summary: A fixed-interval smoother that runs a Kalman filter forward over a recording, then a backward pass that corrects each estimate with the smoothed estimate of the next step.

Detail: Also called the RTS smoother. Each estimate then uses all measurements, past and future, under the filter's model. It costs about twice a filter pass. See [Smoothing](../guides/signal-processing-and-analysis/kalman/smoothing.md).

## Raw data

Values as they were recorded, before any filtering, downsampling or compression.

Also called raw values. Information removed before logging can't be recovered, so keep the raw data and reduce it only for display. A [derived channel](#derived-channel) is calculated from raw channels. In some file formats, such as ASAM MDF4, a raw value also means the number stored before a conversion rule turns it into [engineering units](#engineering-units). See [Downsampling for display](../guides/engineering-data.md#downsampling-for-display).

## Redundancy

Using two or more independent parts for one function, so that one failure doesn't defeat it.

Safety circuits use redundancy, such as an E-stop with two separate contacts, each able to stop the machine. A single point of failure is a part whose failure alone defeats a function.

## Reflection coefficient

The reflected voltage wave at a load divided by the incident one, written Γ. It's a complex number: 0 for a matched load, −1 for a short circuit and +1 for an open circuit.

Measured on a one-port device with a [vector network analyzer](#vector-network-analyzer-vna), it's called S11. [Return loss](#return-loss) and [VSWR](#voltage-standing-wave-ratio-vswr) are other ways to state its magnitude. See [What is a Smith chart?](../guides/signal-processing-and-analysis/smith-chart.md).

## Regen

Short for regenerative braking: a motor braking by working as a generator, which turns the energy it absorbs into electrical power.

## Requirement

A statement of what a system has to do or be, written with "shall", that can be checked.

A good requirement says one thing, states what is needed rather than how, and can be verified by test, analysis, demonstration or inspection.

## Resolution

The smallest change a measurement can show.

For a DAQ, the [ADC](#analog-to-digital-converter-adc)'s number of bits sets the smallest step it can show, but noise can hide changes smaller than that. Resolution isn't [accuracy](#accuracy): a reading can show many digits and still be wrong.

## Return loss

How far the reflection from a load is below the signal sent to it, in decibels: −20 log10 of the magnitude of the [reflection coefficient](#reflection-coefficient). A higher return loss is a better match.

See [Judging a match](../guides/signal-processing-and-analysis/smith-chart.md#judging-a-match).

## Risk assessment

A structured review that finds a machine's or process's hazards, estimates the risk of each, and decides which controls bring the risk down to an acceptable level.

ISO 12100 describes how to do one for machines. An [FMEA](#failure-mode-and-effects-analysis-fmea) is a related review that starts from how each part can fail.

## RTD

Short for resistance temperature detector: a temperature sensor whose resistance rises with temperature, such as a Pt100.

It's more accurate and stable than a [thermocouple](#thermocouple), over a smaller temperature range.

## Run

In general, one execution of a test. In Nominal, a run is a named period of time on one or more assets, such as a test, a flight or a race session.

See Nominal's [Run](https://docs.nominal.io/platform/reference/glossary/#run) entry.

## Safety

Freedom from unacceptable risk of harm to people. Some standards also count harm that reaches people through damage to property or the environment.

Protecting equipment for its own sake is [equipment protection](#equipment-protection). See [Safety and equipment protection](../guides/safety.md#safety-and-equipment-protection), and [Which control covers which failure](../guides/safety.md#which-control-covers-which-failure).

## Safety controller

Hardware designed and certified to carry out safety functions, such as stopping a machine when an E-stop is pressed or a guard opens.

Also called a safety relay, or a safety PLC if it's programmable. It's built and rated to standards such as ISO 13849-1 or IEC 62061, so it can carry [safety functions](#safety-function). See [Safety](../guides/safety.md#safety-controllers).

## Safety function

A function whose failure can immediately increase the risk to people, such as stopping a machine when a guard opens.

ISO 13849-1 rates how reliably it works as a performance level (PL), and IEC 62061 and IEC 61511 as a safety integrity level (SIL). In process plants, a [safety instrumented system](#safety-instrumented-system-sis) carries out safety instrumented functions (SIFs). See [Safety functions and the control system](../guides/safety.md#safety-functions-and-the-control-system).

## Safety instrumented system (SIS)

In process plants, the system that carries out safety instrumented functions, from sensors to final elements such as valves. It's kept separate from the basic process control system (BPCS) that runs the process.

IEC 61511 sets its requirements. Some labs use SIS for a safety interlock system instead, such as NIF's, which protects people. See [Safety functions and the control system](../guides/safety.md#safety-functions-and-the-control-system).

## Sample rate

How often a channel's value is read, in samples per second or hertz (Hz).

Also called a sampling rate, a scan rate, or an acquisition rate. Sampling too slowly causes [aliasing](#aliasing).

## Saturation

The clipping of a signal that exceeds the full-scale range of an ADC, which truncates its peaks to the maximum sample value.

Clipping flattens the waveform and adds spectral components that are not in the signal. Also called clipping. See [IQ files and SigMF](../guides/signal-processing-and-analysis/sdr/iq-files-and-sigmf.md).

## SCADA

Short for supervisory control and data acquisition: software that monitors and controls equipment spread across a site from one place.

It shows [HMI](#hmi) screens, records data in a [historian](#historian), and names each value a [tag](#tag).

## SCPI

Standard Commands for Programmable Instruments: a common syntax, command structure and data format for controlling programmable test instruments.

SCPI does not define the physical link. It runs over GPIB, RS-232, USB and Ethernet, among others. See [SCPI commands cheat sheet](../guides/test-and-measurement/scpi-cheat-sheet.md).

## Sensor

A device that measures something physical, such as pressure or flow, and turns it into an electrical signal.

Also called a probe. With actuators, sensors are also called control points.

A sensor is a kind of [transducer](#transducer). It can be wired to a DAQ on its own, or built into an [instrument](#instrument) with its own electronics and bus connection. A gauge, such as a dial pressure gauge, shows a measurement on the device itself and doesn't produce a channel. In metrology, the sensor is only the part the quantity acts on directly, such as the Bourdon tube inside a dial pressure gauge, whatever its output.

## Sequence

A test's steps in order, from start up to shut down, each with what to do and what you should see.

Also called a procedure, a test procedure, a test script, or in process industries a recipe.

## Setpoint

The value a command asks for, such as a speed of 1,000 RPM.

Also called a target, a demand, a reference, or SP.

## Shelving

Hiding an alarm from operators for a limited time, such as while someone works on its cause.

Shelving hides an alarm without fixing it, so alarm software such as Ignition limits how long an alarm stays shelved. See [Alarms](../guides/alarms.md#fixing-nuisance-alarms).

## Sigma points

- Summary: A small set of weighted points chosen to have a given mean and covariance, used by the unscented transform.
- Detail: For an n-dimensional Gaussian, the scaled scheme uses 2n + 1 points: the mean and a pair along each column of a matrix square root of the covariance. The points depend on the mean and covariance only, not on the function applied to them.

## SigMF

The Signal Metadata Format, an open standard that describes a recording of digital samples, usually IQ samples, with a JSON metadata file beside the raw data file.

A SigMF recording is a `.sigmf-meta` file, with the data type, sample rate, center frequency and annotations, and a `.sigmf-data` file of samples with no header. Collections group recordings, and Archives bundle files as a tar. See [IQ files and SigMF](../guides/signal-processing-and-analysis/sdr/iq-files-and-sigmf.md).

## Signal-to-noise ratio (SNR)

The ratio of signal power to noise power, usually in decibels.

0 dB means equal powers. It can be estimated from a spectrum, as the signal's power above the noise floor divided by the noise power in the same band.

## Smith chart

A circular graph of the complex [reflection coefficient](#reflection-coefficient), with a grid of circles and arcs that reads as normalized impedance. The center is a matched load.

Used to judge and design [impedance matching](#impedance-matching), and to show what a [vector network analyzer](#vector-network-analyzer-vna) measures. See [What is a Smith chart?](../guides/signal-processing-and-analysis/smith-chart.md).

## Smoother

Summary: An estimator that computes the state at a past time from measurements taken before and after that time.

Detail: A Kalman filter is causal and uses only past data, so it can run live. A smoother adds later measurements, which lowers the error at the cost of a delay (fixed-lag) or of waiting for the whole recording (fixed-interval). See [Smoothing](../guides/signal-processing-and-analysis/kalman/smoothing.md).

## Software-defined radio (SDR)

Radio signal processing done in software. Also, a device that digitizes a radio signal and sends its samples to a computer.

The samples are [IQ samples](#iq-samples). See [What is a software-defined radio?](../guides/signal-processing-and-analysis/sdr/sdr-overview.md).

## Software-in-the-loop (SiL)

Testing a controller's code on a desktop computer against a model of the system it controls, with no real hardware.

SiL checks that the code behaves like the controller's model. It comes between [MiL](#model-in-the-loop-mil) and [PiL](#processor-in-the-loop-pil). See [Test design](../guides/test-design.md#testing-before-the-hardware-is-ready-mil-sil-pil-and-hil).

## Solenoid valve

An on/off valve that an electromagnet opens or closes when it's powered.

Compare a [proportional valve](#proportional-valve).

## Spectral leakage

Energy from one frequency spreading into other bins of a [spectrum](#spectrum), because the record doesn't hold a whole number of its cycles. A [window](#window-function) reduces it.

See [Leakage and windows](../guides/frequency-domain.md#leakage-and-windows).

## Spectrogram

A plot of how a signal's [spectrum](#spectrum) changes over time, made from the spectra of short, overlapping records. For rotating machinery, the same plot against speed is called a colormap.

See [Signals that change: the spectrogram](../guides/frequency-domain.md#signals-that-change-the-spectrogram).

## Spectrum

A plot of how much of a signal is at each frequency, computed from a time series with an [FFT](#fast-fourier-transform-fft).

See [Frequency domain](../guides/frequency-domain.md).

## Standard deviation

A measure of how far a set of values spreads around its mean. For a sample, it's the square root of the sum of the squared differences from the mean, divided by one less than the number of values.

See [Describing a set of results](../guides/statistical-analysis.md#describing-a-set-of-results).

## State (of a dynamical system)

The vector of variables that, with the input, determines how a dynamical system evolves.

For a pendulum, the state is the angle and the angular velocity. The set of all possible states is the state space, and a vector field assigns a direction and speed to each point of it. See [State-space models](../guides/control-and-automation/state-space/state-space-models.md).

## State estimation

Computing the values of quantities that cannot be measured directly, such as velocity, from noisy measurements of related quantities and a model of how they evolve.

The state is the vector of quantities estimated. A Kalman filter is a state estimator that alternates a prediction from the model with an update from each measurement. See [Multivariate Kalman filter](../guides/signal-processing-and-analysis/kalman/multivariate-kalman.md).

## State feedback

A control law that computes a system's input from its measured state, usually as a linear combination $u = -Kx$.

For $\dot{x} = Ax + Bu$, the law $u = -Kx$ gives the closed loop $\dot{x} = (A - BK)x$, whose poles are the eigenvalues of $A - BK$. The law needs every component of the state, measured or estimated. See [State feedback](../guides/control-and-automation/state-space/state-feedback.md).

## State-space model

A model that writes a system's dynamics as first-order differential equations in a state vector, with an optional input and output.

The state $x$ collects the variables that determine the system's future, and the model has the form $\dot{x} = f(x, u)$ with the output $y = g(x, u)$. A higher-order differential equation converts to this form by taking the variable and its derivatives as the state. See [State-space models](../guides/control-and-automation/state-space/state-space-models.md).

## Steady state

When a system's measurements have stopped changing after a change in its commands.

The changing period before it is the transient. A [dwell](#dwell) gives a measurement time to reach steady state before it's recorded.

## Step response

How a measurement responds when its command changes suddenly, in one step.

It's described by the rise time, the overshoot, and the settling time. See [How to read a step response](../guides/control.md#how-to-read-a-step-response).

## Stimulus and response

A stimulus is what a test applies to the DUT, such as a speed, a load or a pressure. The response is how the DUT reacts, as its sensors measure it.

Also called input and output, or in vibration and acoustics testing excitation and response.

## Stop category

How a machine stops, as defined in IEC 60204-1. Category 0 removes power at once, category 1 makes a controlled stop and then removes power, and category 2 makes a controlled stop and leaves power on.

An E-stop has to be category 0 or 1.

## Sweep

Running a test across a range of one input, such as speed, in steps or continuously, and recording the response at each point.

## Symbol

One of the waveform states a digital modulation sends in each interval.

A scheme with $M$ states carries $\log_2 M$ bits per symbol. A point of the constellation represents each state.

## Symbol rate

The number of symbols sent per second, in baud.

The bit rate is the symbol rate times the bits per symbol. A radio's sample rate divided by the symbol rate is the number of samples per symbol.

## Symbol timing recovery

Summary: Estimating, from the received samples, the instants at which to sample each symbol, usually at the pulse peaks.

Detail: Also called clock recovery. The Mueller and Muller detector is a common feedback method. Timing recovery outputs one sample per symbol.

## Tag

In Nominal, a key-value pair on data points, such as `motor_id: 1`, that lets you filter part of a dataset. In SCADA, PLC and historian software, a tag is what Nominal calls a channel.

See [Channel](#channel), and Nominal's [Tag](https://docs.nominal.io/platform/reference/glossary/#tag) entry.

## Test executive

Software that runs a test's steps in order, records each step's result, and decides whether the unit passed.

Also called a test sequencer. NI TestStand is one. Nominal's [TestStand steps](https://docs.nominal.io/ni-teststand/) can create runs and events from a TestStand sequence.

## Test plan

A document that says what to test on a DUT, how, and the [pass/fail criteria](#passfail-criteria).

A test plan is carried out as one or more [sequences](#sequence). Each scenario in it is a test case.

## Test record

The result of one test run on one unit: its identifier, start and end times, each step's measurements and outcome, and the overall pass or fail.

A test sequencer such as OpenHTF writes one record per unit, for example as a JSON file. See [Test sequencing with OpenHTF](../guides/test-and-measurement/instrument-control/test-sequencing-openhtf.md).

## Test stand

The equipment that runs tests on a device under test: its sensors, actuators, DAQ, power, and the software that drives them.

Also called a test rig, a rig, a test bench, a tester, a test station, or automatic test equipment (ATE). A test cell is a room or enclosure built around one.

## Thermistor

A temperature sensor made of a resistor whose resistance changes strongly with temperature.

An NTC thermistor's resistance falls as it heats up.

## Thermocouple

A temperature sensor made of two different metals joined at the tip, which produces a small voltage that depends on temperature.

It covers a wide range of temperatures. To read it, the DAQ also measures the temperature where the wires connect, which is called cold-junction compensation.

## Time alignment

Putting channels that were sampled at different times onto shared timestamps, so their values can be compared or combined.

One way is to carry each channel's last value forward to each shared timestamp. In a database or in pandas, the same operation on two tables is an as-of join: it matches each row to the nearest row in time, not to an equal key. See [Aligning channels](../guides/time-series-data.md#aligning-channels) and [Derived channels](../guides/derived-channels.md#time-alignment).

## Time constant

The time that sets the speed of an exponential decay in a first-order system, equal to one over the decay rate.

In $\dot{x} = a x$ with $a < 0$, the time constant is $\tau = 1/|a|$. After one time constant the distance to the final value has fallen to about 37% of its initial size, and after three it has fallen to about 5%. See [Scalar solutions and the time constant](../guides/control-and-automation/state-space/linear-systems.md#scalar-solutions-and-the-time-constant).

## Time-series database

A database built to store and query values by time. Compression that uses the regular gaps between timestamps, and the small changes between values, can store each value in far fewer bytes than its raw size.

See [Time-series databases](../guides/engineering-data.md#time-series-databases).

## Tolerance

How far a value may be from its target and still be acceptable, such as 100 mm ± 0.1 mm.

A tolerance sets the [limits](#limit) of a pass/fail check.

## Torque sensor

A sensor that measures the twisting force on a shaft, with strain gauges on the shaft or in a flange.

Also called a torque transducer or a torque cell.

## Traceability

The links between each requirement, the requirements it came from and was split into, and the tests that check it.

Bidirectional traceability means you can follow those links both up and down. In manufacturing, traceability also means following a product back to its materials, or a material forward to its products: see [Genealogy](#genealogy).

In metrology, traceability, or metrological traceability, means a result can be related to a reference, such as a national standard, through an unbroken chain of calibrations, each adding to the uncertainty. See [Calibration](#calibration).

## Transducer

A device that converts energy from one form to another, such as a pressure into an electrical signal, or an electrical signal into motion.

A [sensor](#sensor), such as a pressure transducer, is a transducer that measures. An [actuator](#actuator) is one that acts. A transmitter is a transducer with built-in electronics that output a standard signal, such as a 4–20 mA [current loop](#current-loop). In metrology, a measuring transducer is any device whose output has a specified relation to its input, such as a thermocouple.

## Transfer function

The Laplace transform of a linear system's impulse response, which turns the output into the input multiplied by a function of s.

For a system $\dot{x} = Ax + Bu$, $y = Cx + Du$ it equals $C(sI - A)^{-1}B + D$. Its poles decide whether every bounded input gives a bounded output, and $H(j\omega)$ gives the gain and phase at each frequency. See [Input-output behavior](../guides/control-and-automation/state-space/input-output-behavior.md).

## Trip

An automatic stop that the control software makes when a measurement leaves its allowed range.

Also called an automatic abort or an interlock trip. An abort that an operator starts isn't a trip. Nor is an [alarm](#alarm), which asks an operator to act rather than acting itself.

A trip in an ordinary control system is [equipment protection](#equipment-protection), and gets little or no credit as protection for people. A trip that protects people is a [safety function](#safety-function), carried out by a rated system such as a [safety controller](#safety-controller).

## UART

A universal asynchronous receiver-transmitter (UART) converts bytes to a stream of framed bits for a serial link, and back.

A UART sends each byte as a start bit, 5 to 8 data bits, an optional parity bit and one or two stop bits, at a baud rate that both ends set in advance. It needs no shared clock line. RS-232, RS-485 and TTL-level links use UARTs, and USB-to-serial adapters contain one. See [Serial ports and pySerial](../guides/test-and-measurement/instrument-control/serial-ports-pyserial.md).

## Uncertainty

How far the true value may be from a measurement, given as a range and a probability, such as ±0.7 psig at about 95%.

Also called measurement uncertainty. An uncertainty budget lists each source of uncertainty, and how they're calculated and combined. An error budget does the same with each source's error limits. See [Measurement quality](../guides/measurement-quality.md#uncertainty).

## Unit under test (UUT)

Another name for a device under test (DUT): the device or system a test stand tests.

See [Device under test (DUT)](#device-under-test-dut).

## Unscented Kalman filter (UKF)

- Summary: A Kalman filter for nonlinear models that propagates sigma points through the process and measurement functions and recomputes the mean and covariance.
- Detail: The UKF needs the functions but not their derivatives. It applies the unscented transform in the predict step and in the update step, and obtains the gain from the cross covariance of the state and measurement points.

## V-model

A layout of a project as a V: requirements split into designs down the left side, and parts built, integrated and tested up the right, each level against its matching specification.

Also called the Vee. See [Test design](../guides/test-design.md#the-v-model).

## Variance

The expected squared deviation of a quantity from its mean, in the square of the quantity's unit. Its square root is the [standard deviation](#standard-deviation).

Variances of independent quantities add, which is why a prediction step widens a Kalman filter's belief.

## Vector network analyzer (VNA)

An instrument that sends a sine wave into a device and measures the waves that reflect from it and pass through it, in magnitude and phase, across a [sweep](#sweep) of frequencies.

Its results are S-parameters, often saved as a Touchstone file. See [Reading a frequency sweep](../guides/signal-processing-and-analysis/smith-chart.md#reading-a-frequency-sweep).

## VISA

Virtual Instrument Software Architecture: an industry-standard API for communicating with instruments over GPIB, serial, USB, Ethernet and other interfaces.

Several vendors implement it, and PyVISA is a Python front end to such implementations. See [The Python instrument control ecosystem](../guides/test-and-measurement/instrument-control/instrument-control-landscape.md).

## Voltage standing wave ratio (VSWR)

The ratio of the largest to the smallest voltage along a transmission line whose load reflects part of the signal: (1 + |Γ|) / (1 − |Γ|), where Γ is the [reflection coefficient](#reflection-coefficient). A matched load has a VSWR of 1.

See [Judging a match](../guides/signal-processing-and-analysis/smith-chart.md#judging-a-match).

## Watchdog

A timer that puts a device in a safe state if the software controlling it stops checking in.

For example, a motor controller can stop driving its motor if no command arrives within a set time, so a crashed program can't leave the motor running.

## Window function

A curve that multiplies a record before an [FFT](#fast-fourier-transform-fft), tapering to zero at both ends to reduce [spectral leakage](#spectral-leakage). A Hann window suits most signals, and a flat top window reads a tone's amplitude accurately.

Also called a window. See [Leakage and windows](../guides/frequency-domain.md#leakage-and-windows).

## Workbook

Where you analyze time-series data in Nominal, in tabs and panels, after a test or live.

Nominal's own definition is in the [platform glossary](https://docs.nominal.io/platform/reference/glossary/#workbook).

## Zero offset

A sensor's reading when the quantity it measures is zero.

Also called zero error. It's a kind of bias: a systematic error, in this case the one at zero. Zeroing subtracts the zero offset, and on a scale it's called taring. In Nominal, an [offset](https://docs.nominal.io/platform/reference/glossary/#offset) is a time shift, not this.
