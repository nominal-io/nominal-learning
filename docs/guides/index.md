# Engineering Guides

{.lead}
Learn the fundamentals of test, measurement, control and engineering data analysis. Explore practical tutorials, real-world examples and reproducible Python notebooks.

```{toctree}
:hidden:
:maxdepth: 1

notebooks/running
notebooks/notebook-display
test-and-measurement/index
introduction-to-measurement
test-and-measurement/bench-bringup
test-and-measurement/leak-test
measurement-quality
sensors-and-instrumentation
test-design
systems-engineering
control-and-automation/index
introduction-to-control
pid-control
distributed-control
alarms
safety
control
communications-and-networking/index
communications
can-bus
network-performance
opc-ua
signal-processing-and-analysis/index
frequency-domain
signal-processing-and-analysis/flight-sdr
signal-processing-and-analysis/rf-radio-field-test
signal-processing-and-analysis/sigmf-stream
statistical-analysis
engineering-data-infrastructure/index
engineering-data
telemetry-ingestion
time-series-data
data-provenance
```

::::::{div} guides-rows

:::::{div} guides-row
::::{div} guides-head
{octicon}`pulse;1.1em` [Test & Measurement](test-and-measurement/index.md)

[View all →](test-and-measurement/index.md)
::::

::::{div} guides-desc
Acquiring, measuring and validating real-world data from physical systems.
::::

::::{div} guides-cards sp-gallery
[![A yellow sine wave on a grid](/_static/thumbnails/introduction-to-measurement.svg)Introduction to measurement](introduction-to-measurement.md)

[![An oscilloscope showing a sine wave, with probe leads](/_static/thumbnails/bench-bringup.png)Bench bring-up](test-and-measurement/bench-bringup.md)

[![Steel piping with a pressure gauge](/_static/thumbnails/leak-check.png)Production leak check](test-and-measurement/leak-test.md)

[![Readings along a straight line](/_static/thumbnails/measurement-quality.svg)Measurement quality](measurement-quality.md)

::::
:::::

:::::{div} guides-row
::::{div} guides-head
{octicon}`workflow;1.1em` [Control & Automation](control-and-automation/index.md)

[View all →](control-and-automation/index.md)
::::

::::{div} guides-desc
Designing, implementing and operating control systems for test and production.
::::

::::{div} guides-cards sp-gallery
[![A feedback loop as a block diagram, with C(s) and G(s)](/_static/thumbnails/introduction-to-control.svg)Introduction to control](introduction-to-control.md)

[![Step responses for three controllers](/_static/thumbnails/pid-control.svg)PID control](pid-control.md)

[![A laptop connected to three controllers](/_static/thumbnails/distributed-control.svg)Distributed control](distributed-control.md)

[![A signal rising past its alarm limit, a steady signal and a digital state, with a warning icon](/_static/thumbnails/alarms.svg)Alarms and safety](alarms.md)

::::
:::::

:::::{div} guides-row
::::{div} guides-head
{octicon}`stack;1.1em` [Communications & Networking](communications-and-networking/index.md)

[View all →](communications-and-networking/index.md)
::::

::::{div} guides-desc
Moving data between instruments, controllers and systems reliably and at scale.
::::

::::{div} guides-cards sp-gallery
[![The Modbus TCP, EtherNet/IP and PROFINET protocols](/_static/thumbnails/communications.svg)Industrial communications](communications.md)

[![A green digital square wave on a grid](/_static/thumbnails/can-bus.svg)CAN bus](can-bus.md)

[![A noisy throughput trace](/_static/thumbnails/network-performance.svg)Network performance](network-performance.md)

[![An OPC UA tree of folders and variables](/_static/thumbnails/opc-ua.svg)OPC UA](opc-ua.md)

::::
:::::

:::::{div} guides-row
::::{div} guides-head
{octicon}`graph;1.1em` [Signal Processing & Analysis](signal-processing-and-analysis/index.md)

[View all →](signal-processing-and-analysis/index.md)
::::

::::{div} guides-desc
Analyzing signals in the time and frequency domains, and extracting insight from experimental data.
::::

::::{div} guides-cards sp-gallery
[![A spectrum with one strong peak](/_static/thumbnails/frequency-domain.svg)Introduction to frequency domain](frequency-domain.md)

[![A waterfall above a spectrum, around a signal](/_static/thumbnails/flight-sdr.svg)Plane with an SDR](signal-processing-and-analysis/flight-sdr.md)

[![A spectrogram with two bright bands](/_static/thumbnails/rf-radio.svg)W-band radios](signal-processing-and-analysis/rf-radio-field-test.md)

[![Streamed I and Q samples above a spectrogram of the signal](/_static/thumbnails/sigmf-stream.svg)SigMF stream](signal-processing-and-analysis/sigmf-stream.md)

::::
:::::

:::::{div} guides-row
::::{div} guides-head
{octicon}`database;1.1em` [Engineering Data Infrastructure](engineering-data-infrastructure/index.md)

[View all →](engineering-data-infrastructure/index.md)
::::

::::{div} guides-desc
Storing, organizing and analyzing engineering data at lab, fleet and manufacturing scale.
::::

::::{div} guides-cards sp-gallery
[![A database with an arrow to a bar chart](/_static/thumbnails/engineering-data.svg)Engineering data and warehousing](engineering-data.md)

[![An aircraft circling on a flight path over farmland](/_static/thumbnails/telemetry-ingestion.png)Telemetry ingestion](telemetry-ingestion.md)

[![Three channels on one time axis](/_static/thumbnails/time-series-data.svg)Time-series data](time-series-data.md)

[![A dataset box with an arrow to a result box](/_static/thumbnails/data-provenance.svg)Data provenance](data-provenance.md)

::::
:::::

::::::
