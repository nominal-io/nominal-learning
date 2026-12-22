# Legacy data lakehouse or purpose-built lakehouse

{.lead}
Engineering data that leaves the hard drives it was recorded on needs a store that everyone can search. This guide sets out what a lakehouse built for business tables provides, what engineering data needs that it lacks, and how to move to a lakehouse built for engineering data.

This guide is for engineers and data teams deciding where test and telemetry data should live. It assumes you know what a {gloss}`lakehouse` is. [Engineering data and warehousing](engineering-data.md#warehouses-lakes-and-lakehouses) introduces lakes, warehouses and lakehouses.

## Where engineering data is stranded

Nominal's launch video states the problem: "The most important data at your hardware company is stranded on engineer and test bench hard drives. Terabytes of simulation, analysis, test, and operations data, siloed on desktop computers and shared drives."[^nominal-launch]

One place to put that data is the lakehouse a company already runs for its business data. The video calls such a product a legacy data lakehouse: a lakehouse built for business tables, such as Databricks or Snowflake.[^nominal-launch] This guide uses the same term.

## What a legacy data lakehouse provides

A data lake is low-cost storage with a file interface, holding data in open formats such as Apache Parquet.[^lakehouse] Three strengths follow from that:

- **Any data, at low cost.** A lake applies a schema when data is read, which gives "the agility of storing any data at low cost".[^lakehouse]
- **Open formats.** Other engines, such as machine learning systems, can read the files directly.[^lakehouse]
- **Database features, in a lakehouse.** A lakehouse adds management features over the same storage: "ACID transactions, data versioning, auditing, indexing, caching, and query optimization". Its metadata layer is also a natural place for access control and audit logging.[^lakehouse]

## What engineering data needs that it lacks

A legacy data lakehouse stores tables and files. It leaves their meaning to whoever writes them: the lakehouse paper notes that the first data lakes "punted the problem of data quality and governance downstream".[^lakehouse] For time series from a physical system, that meaning has four parts:

- **{gloss}`Time alignment`.** {gloss}`Channels <channel>` don't share timestamps, so comparing two of them means matching each value to the nearest one in time, not to an equal key. [Time-series data](time-series-data.md#aligning-channels) shows how. In pandas, that's `merge_asof`, which matches "on nearest key rather than equal keys".[^pandas-asof]
- **Units.** A value needs its {gloss}`engineering units` stored with it. Parquet, for example, has no field for units, so a team has to agree where they go. See [File formats](engineering-data.md#rows-and-columns).
- **The run and the unit.** A recording has to say which {gloss}`run` it belongs to, and which unit was tested, so results can be compared across runs and traced to hardware.
- **{gloss}`Provenance`.** The FAIR principles ask that data be "associated with detailed provenance".[^fair] [Data provenance](data-provenance.md) covers what to record.

The video names three more gaps in legacy data lakehouses: no native support for engineering data types like TDMS, MCAP, frequency spectra, and IRIG Chapter 10 and 11, no concept of a unit under test, and a MATLAB connection that takes drivers, toolboxes and a Python environment.[^nominal-launch] You can check the first against a vendor's docs. Snowflake's supported file formats for loading are delimited text such as CSV, JSON, Avro, ORC, Parquet and XML.[^snowflake-formats] It treats files such as images, video and audio as unstructured data, which you read from your own Java or Python code.[^snowflake-unstructured] [A lakehouse for MATLAB users](matlab-lakehouse.md) and [A lakehouse for LabVIEW users](labview-lakehouse.md) check all three against Databricks.

A team can build the missing parts on a legacy data lakehouse: columns for run and serial number, a table of units, and a library of alignment queries. The team then owns and maintains that layer, and every tool that reads the data has to use it.

## How the two compare

Each is organized around a different thing:

| | Legacy data lakehouse | Lakehouse built for engineering data |
| --- | --- | --- |
| Organized around | Tables and files | Channels, runs and the units tested |
| Typical question | A query across many tables | What one channel did during one run, next to another channel |
| Schema | Applied when read, or managed per table[^lakehouse] | Each channel's type, unit and description |
| Readers | Query engines, notebooks, machine learning systems[^lakehouse] | Engineers reviewing a test, live or afterward |
| Keeps | Data from the whole company | Time series, and the metadata that relates them to hardware |

A {gloss}`historian` also organizes data by tag and time. [Historians](engineering-data.md#historians) describes what it stores.

## Moving to a purpose-built lakehouse

A move has three parts: the data the legacy data lakehouse already holds, the systems that still read from it, and the period when both run.

### Migrate what the legacy lakehouse holds

Data that landed in the legacy data lakehouse is loaded into the purpose-built lakehouse. This suits data that already exists as files, such as Parquet exports from a logger. The purpose-built lakehouse adds the run, the unit and the units of each channel when it reads the files.

The trade-off is delay, for as long as new data still lands in the legacy data lakehouse first: engineers see it only after it lands and is loaded.

### Serve downstream consumers

Data goes to the purpose-built lakehouse first, where engineers review it. Systems that still expect results elsewhere get them as exported files or through queries, for analysis beside the company's other data.

The trade-off is a second copy to keep consistent. Export the values with their units and run identity, or the copy loses its meaning.

### While both systems run

Until the move is complete, both systems hold engineering data, and neither copies the other's data wholesale. A query on one side reads from the other when it needs to, for example by SQL.

The trade-off is that a question spanning both sides needs a shared key, such as a serial number. Agree on those keys early.

### Choosing a path

| Path | Fits when | Watch for |
| --- | --- | --- |
| Migrate what the legacy lakehouse holds | Recordings already sit in it as files | Delay while new data still lands there first |
| Serve downstream consumers | Other systems still expect results from engineering data | Units and run identity lost on export |
| While both systems run | The move takes more than one step | Keys that don't match across the two |

The paths combine. A team can stream live data to the purpose-built lakehouse, load old recordings from the legacy data lakehouse, and export summaries to the systems that still need them.

## Where this fits in Nominal

The video describes Nominal as "The Hardware Intelligence Platform. Powered by a purpose-built lakehouse for engineering data."[^nominal-launch] Nominal's data store holds time-series data, and metadata that relates it to the physical world: assets, runs and events.[^nominal-data-model] To migrate, Nominal's docs show how to upload Parquet and other files to a dataset.[^nominal-file-ingestion] To serve downstream consumers, or while both systems run, the same data store answers SQL queries, sent through a REST API or from a Postgres client.[^nominal-stack]

The video names Anduril, Shield AI, Antares, REGENT and Wisk as hardware companies that "build on Nominal instead of legacy data lakehouses", and says that Nominal "runs in your cloud, on-prem, or fully air-gapped".[^nominal-launch] Snowflake's docs, by comparison, say that you can't install and run it "locally or on private cloud infrastructures, whether on-premises or hosted".[^snowflake-deploy]

- [Data model core concepts](https://docs.nominal.io/platform/data-model/), on datasets, assets, runs and events.
- [The Nominal stack](https://docs.nominal.io/platform/stack/), on the client libraries, connectors, APIs and SQL.
- [Direct file ingestion](https://docs.nominal.io/file-ingestion/), for uploading files a legacy data lakehouse already holds.
- [SQL REST API quickstart](https://docs.nominal.io/sql-guides/quickstart/), for a first query and export.
- [nominal.io](https://nominal.io), the product site.

## Further reading

- M. Armbrust et al., [Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing and Advanced Analytics](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf), on warehouses, lakes and lakehouses.
- M. D. Wilkinson et al., [The FAIR Guiding Principles for scientific data management and stewardship](https://www.nature.com/articles/sdata201618), the principles in full.
- [A lakehouse for MATLAB users](matlab-lakehouse.md) and [A lakehouse for LabVIEW users](labview-lakehouse.md), which work through Databricks and Nominal task by task.

## Related guides

- [Engineering data and warehousing](engineering-data.md), on file formats, historians and lakes.
- [Data provenance](data-provenance.md), on recording where data came from.
- [Time-series data](time-series-data.md), on aligning channels.

## References

[^lakehouse]: M. Armbrust, A. Ghodsi, R. Xin and M. Zaharia, ["Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing and Advanced Analytics"](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf), CIDR 2021, sections 1 to 3. Retrieved 2026-12-03.
[^fair]: M. D. Wilkinson et al., ["The FAIR Guiding Principles for scientific data management and stewardship"](https://www.nature.com/articles/sdata201618), *Scientific Data* 3, 160018, 2016, principle R1.2. Read in Europe PMC's copy, PMC4792175. Retrieved 2026-12-03.
[^pandas-asof]: pandas, [`pandas.merge_asof`](https://pandas.pydata.org/docs/reference/api/pandas.merge_asof.html), pandas documentation. Retrieved 2026-12-03.
[^nominal-data-model]: Nominal, ["Data model core concepts"](https://docs.nominal.io/platform/data-model/). Retrieved 2026-12-03.
[^nominal-file-ingestion]: Nominal, ["Direct File Ingestion"](https://docs.nominal.io/file-ingestion/). Retrieved 2026-12-03.
[^nominal-stack]: Nominal, ["The Nominal stack"](https://docs.nominal.io/platform/stack/). Retrieved 2026-12-03.
[^nominal-launch]: Nominal, "The Hardware Intelligence Platform", launch video, on [nominal.io](https://nominal.io).
[^snowflake-formats]: Snowflake, ["Preparing to load data"](https://docs.snowflake.com/en/user-guide/data-load-prepare), "Supported file formats", Snowflake documentation. Retrieved 2026-12-09.
[^snowflake-unstructured]: Snowflake, ["Introduction to unstructured data"](https://docs.snowflake.com/en/user-guide/unstructured-intro), Snowflake documentation. Retrieved 2026-12-09.
[^snowflake-deploy]: Snowflake, ["Snowflake key concepts and architecture"](https://docs.snowflake.com/en/user-guide/intro-key-concepts), "Data platform as a self-managed service", Snowflake documentation. Retrieved 2026-12-09.
