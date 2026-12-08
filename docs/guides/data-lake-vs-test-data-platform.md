# Data lake or test data platform

{.lead}
A company with a data lake doesn't have to choose between it and a platform for hardware test data. This guide sets out what each layer does well, where the boundary between them sits, and three ways to connect them.

This guide is for engineers and data teams deciding where test and telemetry data should live. It assumes you know what a {gloss}`data lake` is. [Engineering data and warehousing](engineering-data.md#warehouses-lakes-and-lakehouses) introduces lakes, warehouses and lakehouses.

## What a lake does well

A data lake is low-cost storage with a file interface, holding data in open formats such as Apache Parquet.[^lakehouse] Three strengths follow from that:

- **Any data, at low cost.** A lake applies a schema when data is read, which gives "the agility of storing any data at low cost".[^lakehouse]
- **Open formats.** Other engines, such as machine learning systems, can read the files directly.[^lakehouse]
- **Database features, in a lakehouse.** A {gloss}`lakehouse` adds management features over the same storage: "ACID transactions, data versioning, auditing, indexing, caching, and query optimization". Its metadata layer is also a natural place for access control and audit logging.[^lakehouse]

## What hardware test data needs on top

A lake stores tables and files. It leaves their meaning to whoever writes them: the same paper notes that the first data lakes "punted the problem of data quality and governance downstream".[^lakehouse] For time series from a physical system, that meaning has four parts:

- **{gloss}`Time alignment`.** {gloss}`Channels <channel>` don't share timestamps, so comparing two of them means matching each value to the nearest one in time, not to an equal key. [Time-series data](time-series-data.md#aligning-channels) shows how. In pandas, that's `merge_asof`, which matches "on nearest key rather than equal keys".[^pandas-asof]
- **Units.** A value needs its {gloss}`engineering units` stored with it. Parquet, for example, has no field for units, so a team has to agree where they go. See [File formats](engineering-data.md#rows-and-columns).
- **The run and the unit.** A recording has to say which {gloss}`run` it belongs to, and which unit was tested, so results can be compared across runs and traced to hardware.
- **{gloss}`Provenance`.** The FAIR principles ask that data be "associated with detailed provenance".[^fair] [Data provenance](data-provenance.md) covers what to record.

None of this is beyond a lake. A team can add columns for run and serial number, a table of units, and a library of alignment queries. The question is who builds and maintains that layer, and whether every tool that reads the data uses it.

## Where the boundary sits

Each layer owns what it's organized around:

| | The lake or lakehouse | The test data layer |
| --- | --- | --- |
| Organized around | Tables and files | Channels, runs and the units tested |
| Typical question | A query across many tables | What one channel did during one run, next to another channel |
| Schema | Applied when read, or managed per table[^lakehouse] | Each channel's type, unit and description |
| Readers | Query engines, notebooks, machine learning systems[^lakehouse] | Engineers reviewing a test, live or afterward |
| Keeps | Data from the whole company | Time series, and the metadata that relates them to hardware |

A {gloss}`historian` sits on the same boundary from the plant side: it also organizes data by tag and time. [Historians](engineering-data.md#historians) describes what it stores.

## Three ways to connect them

### The lake as source

Data lands in the lake first, and the test data layer reads it. This suits data that already arrives as files, such as Parquet exports from a logger. The test data layer adds the run, the unit and the units of each channel when it reads the files.

The trade-off is delay: the test data layer sees data only after it lands and is read.

### The lake as sink

Data goes to the test data layer first, where engineers review it. Results then flow to the lake, as exported files or through queries, for analysis beside the company's other data.

The trade-off is a second copy to keep consistent. Export the values with their units and run identity, or the copy in the lake loses its meaning.

### Side by side

Each system keeps what it's organized around, and neither copies the other's data wholesale. The lake holds business and production data. The test data layer holds time series. A query on one side reads from the other when it needs to, for example by SQL.

The trade-off is that a question spanning both sides needs a shared key, such as a serial number. Agree on those keys early.

### Choosing a pattern

| Pattern | Fits when | Watch for |
| --- | --- | --- |
| Lake as source | Recordings already arrive as files in the lake | Delay before engineers see new data |
| Lake as sink | Engineers need the data first, live or soon after a test | Units and run identity lost on export |
| Side by side | Both systems are established | Keys that don't match across the two |

The patterns combine. A team can stream live data to the test data layer, export summaries to the lake, and load old recordings from the lake.

## Where this fits in Nominal

Nominal's data store holds time-series data, and metadata that relates it to the physical world: assets, runs and events.[^nominal-data-model] For the lake as source, Nominal's docs show how to upload Parquet and other files to a dataset.[^nominal-file-ingestion] For the lake as sink or side by side, the same data store answers SQL queries, sent through a REST API or from a Postgres client.[^nominal-stack]

- [Data model core concepts](https://dev.nominal.io/platform/data-model/), on datasets, assets, runs and events.
- [The Nominal stack](https://dev.nominal.io/platform/stack/), on the client libraries, connectors, APIs and SQL.
- [Direct file ingestion](https://dev.nominal.io/file-ingestion/), for uploading files a lake already holds.
- [SQL REST API quickstart](https://dev.nominal.io/sql-guides/quickstart/), for a first query and export.
- [nominal.io](https://nominal.io), the product site.

## Further reading

- M. Armbrust et al., [Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing and Advanced Analytics](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf), on warehouses, lakes and lakehouses.
- M. D. Wilkinson et al., [The FAIR Guiding Principles for scientific data management and stewardship](https://www.nature.com/articles/sdata201618), the principles in full.
- [A data lake for MATLAB users](matlab-data-lake.md) and [A data lake for LabVIEW users](labview-data-lake.md), which work through one lakehouse and Nominal task by task.

## Related guides

- [Engineering data and warehousing](engineering-data.md), on file formats, historians and lakes.
- [Data provenance](data-provenance.md), on recording where data came from.
- [Time-series data](time-series-data.md), on aligning channels.

## References

[^lakehouse]: M. Armbrust, A. Ghodsi, R. Xin and M. Zaharia, ["Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing and Advanced Analytics"](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf), CIDR 2021, sections 1 to 3. Retrieved 2026-12-03.
[^fair]: M. D. Wilkinson et al., ["The FAIR Guiding Principles for scientific data management and stewardship"](https://www.nature.com/articles/sdata201618), *Scientific Data* 3, 160018, 2016, principle R1.2. Read in Europe PMC's copy, PMC4792175. Retrieved 2026-12-03.
[^pandas-asof]: pandas, [`pandas.merge_asof`](https://pandas.pydata.org/docs/reference/api/pandas.merge_asof.html), pandas documentation. Retrieved 2026-12-03.
[^nominal-data-model]: Nominal, ["Data model core concepts"](https://dev.nominal.io/platform/data-model/). Retrieved 2026-12-03.
[^nominal-file-ingestion]: Nominal, ["Direct File Ingestion"](https://dev.nominal.io/file-ingestion/). Retrieved 2026-12-03.
[^nominal-stack]: Nominal, ["The Nominal stack"](https://dev.nominal.io/platform/stack/). Retrieved 2026-12-03.
