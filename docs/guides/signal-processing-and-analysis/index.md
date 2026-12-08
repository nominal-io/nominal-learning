{.category-title .category-graph}
# Signal Processing & Analysis

{.lead}
Analyzing signals in the time and frequency domains, and extracting insight from experimental data.

This section is for engineers who analyze recorded signals, from rotating machinery to radio. The guides cover spectra, windows and spectrograms, the Smith chart, and the statistics behind control charts and design of experiments. Three notebooks work through flight telemetry and radio data.

::::{grid} 1 2 4 4
:gutter: 4
:margin: 4 0 0 0

:::{grid-item-card} Frequency domain
:link: /guides/frequency-domain
:link-type: doc
:img-top: /_static/thumbnails/frequency-domain.svg
:img-alt: A spectrum with one strong peak
:class-card: category-card

Spectra, windows, PSDs, spectrograms and orders: what a signal's frequencies show, and the sample rate and record length you need to see them.
:::

:::{grid-item-card} Smith chart
:link: smith-chart
:link-type: doc
:img-top: /_static/thumbnails/smith-chart.svg
:img-alt: A Smith chart with a curve through its center
:class-card: category-card

What a Smith chart plots, how to read one, and how to use it to match an antenna, with interactive charts.
:::

:::{grid-item-card} Software-defined radio
:link: sdr/index
:link-type: doc
:img-top: /_static/thumbnails/sdr-overview.svg
:img-alt: An antenna, a receiver chain, and an IQ constellation
:class-card: category-card

IQ samples, sampling and spectra for software-defined radio, in short notebooks that run on simulated signals.
:::

:::{grid-item-card} Kalman filters
:link: kalman/index
:link-type: doc
:img-top: /_static/thumbnails/kalman-filter-1d.svg
:img-alt: Noisy measurements with a smooth Kalman filter estimate and its uncertainty band
:class-card: category-card

State estimation from noisy measurements: the g-h, Bayes, Kalman, nonlinear and particle filters, and smoothers, in short notebooks on simulated data.
:::

:::{grid-item-card} Plane with an SDR
:link: flight-sdr
:link-type: doc
:img-top: /_static/thumbnails/flight-sdr.svg
:img-alt: A waterfall above a spectrum, around a signal
:class-card: category-card

A simulated flight's telemetry and a software-defined radio's IQ samples on one asset, shown together in a workbook.
:::

:::{grid-item-card} W-band radios
:link: rf-radio-field-test
:link-type: doc
:img-top: /_static/thumbnails/rf-radio.svg
:img-alt: A spectrogram with two bright bands
:class-card: category-card

Component data and field-test telemetry for two simulated W-band radios, used to find out why one of them dropped packets.
:::

:::{grid-item-card} SigMF stream
:link: sigmf-stream
:link-type: doc
:img-top: /_static/thumbnails/sigmf-stream.svg
:img-alt: Streamed I and Q samples above a spectrogram of the signal
:class-card: category-card

Replay a SigMF radio recording to Nominal in real time, at its recorded sample rate or a fraction of it.
:::

:::{grid-item-card} Statistical analysis and DOE
:link: /guides/statistical-analysis
:link-type: doc
:img-top: /_static/thumbnails/statistical-analysis.svg
:img-alt: A control chart, with points between two control limits
:class-card: category-card

Means, confidence intervals and t-tests, control charts and process capability, and design of experiments for planning test points.
:::
::::
