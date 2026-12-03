{.category-title .category-database}
# Engineering Data Infrastructure

{.lead}
Storing, organizing and analyzing engineering data at lab, fleet and manufacturing scale.

This section is for engineers and developers who store data from tests and operations, and need to find it again. The guides cover file formats, historians, time-series databases and data lakes, how telemetry gets from its source to a store, and how to record where data came from. Two guides compare a general-purpose lakehouse with Nominal, for MATLAB and LabVIEW users.

::::{grid} 1 2 4 4
:gutter: 4
:margin: 4 0 0 0

:::{grid-item-card} Engineering data and warehousing
:link: /guides/engineering-data
:link-type: doc
:img-top: /_static/thumbnails/engineering-data.svg
:img-alt: A database with an arrow to a bar chart
:class-card: category-card

File formats, historians, time-series databases and data lakes: how data from industrial systems is stored, how much space it takes, and how you find it again.
:::

:::{grid-item-card} Telemetry ingestion
:link: /guides/telemetry-ingestion
:link-type: doc
:img-top: /_static/thumbnails/telemetry-ingestion.png
:img-alt: An aircraft circling on a flight path over farmland
:class-card: category-card

Moving values from their source to a store as they're measured, and how batching trades delay for fewer requests.
:::

:::{grid-item-card} Time-series data
:link: /guides/time-series-data
:link-type: doc
:img-top: /_static/thumbnails/time-series-data.svg
:img-alt: Three channels on one time axis
:class-card: category-card

Channels, timestamps and values: lining up channels and drawing long recordings.
:::

:::{grid-item-card} Data provenance
:link: /guides/data-provenance
:link-type: doc
:img-top: /_static/thumbnails/data-provenance.svg
:img-alt: A dataset box with an arrow to a result box
:class-card: category-card

Recording where data came from and what was done to it.
:::

:::{grid-item-card} A data lake for MATLAB users
:link: /guides/matlab-data-lake
:link-type: doc
:img-top: /_static/thumbnails/matlab-data-lake.svg
:img-alt: A matrix with an arrow to a database
:class-card: category-card

Keeping hardware engineering data where MATLAB can reach it: a general-purpose lakehouse compared with Nominal, with MATLAB examples.
:::

:::{grid-item-card} A data lake for LabVIEW users
:link: /guides/labview-data-lake
:link-type: doc
:img-top: /_static/thumbnails/labview-data-lake.svg
:img-alt: Two wired blocks with an arrow to a database
:class-card: category-card

Keeping hardware engineering data where a VI can write to it: a general-purpose lakehouse compared with Nominal, with LabVIEW block diagrams.
:::
::::
