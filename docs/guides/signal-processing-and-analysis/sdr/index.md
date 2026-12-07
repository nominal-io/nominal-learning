{.category-title .category-graph}
# Software-defined radio

{.lead}
How a software-defined radio delivers samples, and how they are stored, filtered, demodulated and synchronized in Python. Read in order; each page takes about ten minutes. Condensed from the open textbook PySDR.

::::{grid} 1 2 4 4
:gutter: 4
:margin: 4 0 0 0

:::{grid-item-card} 1. What is a software-defined radio?
:link: sdr-overview
:link-type: doc
:img-top: /_static/thumbnails/sdr-overview.svg
:img-alt: An antenna, a receiver chain, and an IQ constellation
:class-card: category-card series-card
:::

:::{grid-item-card} 2. IQ files and SigMF
:link: iq-files-and-sigmf
:link-type: doc
:img-top: /_static/thumbnails/iq-files-and-sigmf.svg
:img-alt: A row of alternating I and Q sample blocks, labeled as raw bytes, above a small block of JSON metadata that describes them.
:class-card: category-card series-card
:::

:::{grid-item-card} 3. Filtering and decimation
:link: filtering-and-decimation
:link-type: doc
:img-top: /_static/thumbnails/filtering-and-decimation.svg
:img-alt: A spectrum with a wanted signal at the center and an interferer to the right, a low-pass filter curve around the wanted signal, and every fourth sample marked below
:class-card: category-card series-card
:::

:::{grid-item-card} 4. Noise, SNR and link budgets
:link: noise-snr-and-link-budgets
:link-type: doc
:img-top: /_static/thumbnails/noise-snr-and-link-budgets.svg
:img-alt: A noisy spectrum with a signal peak standing above a dashed noise floor, and a transmitting and a receiving antenna linked by a dashed path.
:class-card: category-card series-card
:::

:::{grid-item-card} 5. Digital modulation
:link: digital-modulation
:link-type: doc
:img-top: /_static/thumbnails/digital-modulation.svg
:img-alt: A 16-QAM constellation of noisy point clouds beside an eye diagram of overlaid pulse-shaped waveforms.
:class-card: category-card series-card
:::

:::{grid-item-card} 6. Synchronization
:link: synchronization
:link-type: doc
:img-top: /_static/thumbnails/synchronization.svg
:img-alt: A ring of rotating constellation points at left, an arrow, and four tight clusters on IQ axes at right
:class-card: category-card series-card
:::
::::

```{toctree}
:hidden:

sdr-overview
iq-files-and-sigmf
filtering-and-decimation
noise-snr-and-link-budgets
digital-modulation
synchronization
```
