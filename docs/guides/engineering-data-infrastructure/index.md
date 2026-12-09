{.category-title .category-database}
# Engineering Data Infrastructure

{.lead}
Storing, organizing and analyzing engineering data at lab, fleet and manufacturing scale.

This section is for engineers and developers who store data from tests and operations, and need to find it again. The guides cover file formats, historians, time-series databases and data lakes, how telemetry gets from its source to a store, and how to record where data came from. Some guides compare general-purpose data systems with a store built for test data, such as [Legacy data lakehouse or purpose-built lakehouse](../legacy-vs-purpose-built-lakehouse.md) and [Replacing a historian](../replacing-a-historian.md). Others work through a legacy data lakehouse and Nominal task by task, for MATLAB and LabVIEW users.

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

:::{grid-item-card} A lakehouse for MATLAB users
:link: /guides/matlab-lakehouse
:link-type: doc
:img-top: /_static/thumbnails/matlab-lakehouse.svg
:img-alt: A matrix with an arrow to a database
:class-card: category-card

Keeping hardware engineering data where MATLAB can reach it: a legacy data lakehouse compared with Nominal, with MATLAB examples.
:::

:::{grid-item-card} A lakehouse for LabVIEW users
:link: /guides/labview-lakehouse
:link-type: doc
:img-top: /_static/thumbnails/labview-lakehouse.svg
:img-alt: Two wired blocks with an arrow to a database
:class-card: category-card

Keeping hardware engineering data where a VI can write to it: a legacy data lakehouse compared with Nominal, with LabVIEW block diagrams.
:::

:::{grid-item-card} Test data file formats
:link: /guides/test-data-file-formats
:link-type: doc
:img-top: /_static/thumbnails/test-data-file-formats.svg
:img-alt: Four files, labeled CSV, TDMS, HDF5 and MCAP
:class-card: category-card

CSV, TDMS, HDF5, Parquet and MCAP compared: what each keeps, how it's written, and what you give up by choosing it.
:::

:::{grid-item-card} A scalable lakehouse for MCAP video
:link: /guides/mcap-video-lakehouse
:link-type: doc
:img-top: /_static/thumbnails/mcap-video-lakehouse.svg
:img-alt: A video frame with a play button, above a trace on the same time axis
:class-card: category-card

What MCAP is, how it replaced ROS bags, and one clip from MCAP file to labeled video in Nominal, with OpenCV.
:::

:::{grid-item-card} Legacy data lakehouse or purpose-built lakehouse
:link: /guides/legacy-vs-purpose-built-lakehouse
:link-type: doc
:img-top: /_static/thumbnails/legacy-vs-purpose-built-lakehouse.svg
:img-alt: A dashed legacy lakehouse with one arrow up to a purpose-built lakehouse
:class-card: category-card

What a lakehouse built for business tables provides, what engineering data needs that it lacks, and how to move to one built for it.
:::

:::{grid-item-card} Replacing a historian
:link: /guides/replacing-a-historian
:link-type: doc
:img-top: /_static/thumbnails/replacing-a-historian.svg
:img-alt: A noisy trace with one spike, and the flat line a deadband stores
:class-card: category-card

Where a plant historian and engineering test data part ways, what a deadband hides, and how to move test data out.
:::

:::{grid-item-card} Derived channels
:link: /guides/derived-channels
:link-type: doc
:img-top: /_static/thumbnails/derived-channels.svg
:img-alt: A noisy channel, an arrow through a function, and the smooth channel it makes
:class-card: category-card

Defining a calculated channel once, with its units, alignment, gaps and version, and applying it to every run.
:::

:::{grid-item-card} Self-serve telemetry access
:link: /guides/self-serve-telemetry-access
:link-type: doc
:img-top: /_static/thumbnails/self-serve-telemetry-access.svg
:img-alt: A query box above the rows it returns
:class-card: category-card

Why requests for data become tickets, and what lets test engineers query raw telemetry themselves.
:::
::::
