# A lakehouse for LabVIEW users

{.lead}
Hardware engineering data comes from every stage of a machine's life: simulation, test, production and operation. A LabVIEW user needs a store that a VI can write to while it runs. This page compares two places to keep that data: a legacy data lakehouse, with Databricks as the example, and Nominal. It sets the two side by side for each task, and shows the task in Nominal as a LabVIEW block diagram.

For the same comparison from MATLAB, see [A lakehouse for MATLAB users](matlab-lakehouse.md).

## Where LabVIEW is used

LabVIEW is NI's graphical programming environment for building automated test systems, with more than 7,000 instrument drivers.[^ni-labview] When Emerson bought NI in 2023, NI served about 35,000 customers in semiconductor and electronics, transportation, and aerospace and defense.[^emerson]

Published programs show what LabVIEW is used for:

- **Rocket propulsion test.** NASA's Data Acquisition System, NDAS, is a LabVIEW-based application for propulsion test stands, from Stennis Space Center.[^ni-ndas] NASA designed it to give test facilities with different hardware one common interface.[^ntrs-ndas]
- **Particle accelerators.** CERN controls the Large Hadron Collider's collimators with LabVIEW on 120 PXI systems.[^ni-cern]
- **Hardware-in-the-loop test.** Engineers in automotive, aerospace and industrial machinery use NI VeriStand to configure and deploy hardware-in-the-loop systems.[^ni-veristand]

NI sells other test software alongside LabVIEW, and each tool produces data:

| Tool | What it does |
| --- | --- |
| LabVIEW | Graphical programming for automated test systems[^ni-labview] |
| NI TestStand | Test management for validation and production test, in place of an in-house sequencer[^ni-teststand] |
| NI VeriStand | Real-time testing, for hardware-in-the-loop systems[^ni-veristand] |
| NI FlexLogger | Data acquisition and logging with no programming, to CSV or TDMS files[^ni-flexlogger] |

Rankings of programming languages in general place LabVIEW low. In the TIOBE index for November 2026 it was 48th.[^tiobe]

## What the lakehouse has to do

LabVIEW and FlexLogger save measurements as TDMS files. TDMS is NI's binary file format for measurement data: a file holds groups, each group holds channels, and the file, each group and each channel can carry descriptive properties.[^ni-tdms][^ni-flexlogger] Nominal's launch video states the problem: "The most important data at your hardware company is stranded on engineer and test bench hard drives. Terabytes of simulation, analysis, test, and operations data, siloed on desktop computers and shared drives."[^nominal-launch] A TDMS file on a test stand's disk can't be searched by anyone else. A {gloss}`lakehouse` holds everyone's recordings in one store. [Engineering data and warehousing](engineering-data.md#warehouses-lakes-and-lakehouses) covers lakes, warehouses and lakehouses in general. For a team that works in LabVIEW, compare candidates on five tasks:

1. Connecting from LabVIEW, with what you have to install first.
2. Loading the files your equipment writes.
3. Streaming values from a running system, and seeing them as they arrive.
4. Finding data by the unit and the run it came from, not by file name.
5. Keeping video on the same time axis as the measurements.

## Task by task

A lakehouse stores tables in open file formats on object storage, and adds database features such as transactions over them.[^lakehouse] Databricks is built this way, for every kind of data a company has. Its manufacturing offering, for example, takes in data from historians, SCADA systems, MQTT and vision systems.[^dbx-mfg] Nominal's launch video calls Databricks and Snowflake legacy data lakehouses: lakehouses built for business tables.[^nominal-launch] This page uses that term, and checks each claim against Databricks.

The video describes Nominal as "The Hardware Intelligence Platform. Powered by a purpose-built lakehouse for engineering data."[^nominal-launch] It connects hardware data with the engineering context behind it,[^nominal-series-c] and is used for engineering and testing complex hardware, such as aircraft, nuclear reactors and smart factories.[^yahoo-series-c] Its investors describe it as a continuous test stack, in which testing, monitoring and analysis run in every phase: design, launch and live operations.[^lsvp] The same data model holds simulation executions, test campaigns and end-of-line production tests,[^nominal-data-model-overview] and satellite operators run the same limit checks on a live stream as on a run from three years ago.[^nominal-fleet]

Each task below shows the legacy data lakehouse on the left and Nominal on the right, then a block diagram from the examples that install with Nominal for LabVIEW.

### Connecting from LabVIEW

::::{grid} 1 1 2 2
:gutter: 3

:::{grid-item-card} Legacy data lakehouse (Databricks)
- Databricks provides an ODBC driver for outside tools.[^dbx-odbc]
- LabVIEW reaches an ODBC driver through the Database Connectivity Toolkit, an add-on whose readme lists Windows as its supported operating system.[^ni-dct]
- The other route is the Statement Execution REST API, which takes a SQL statement, a warehouse ID and an access token.[^dbx-sql-api]
- Either route sends SQL, so a SQL warehouse to run it, and a table in a catalog and schema to write to, have to exist before the first VI runs.[^dbx-concepts][^dbx-sql-api]
:::

:::{grid-item-card} Nominal
- You install one package, Nominal IO Client, with VIPM.[^nominal-labview]
- The package needs LabVIEW 2020 SP1 or later.[^nominal-labview]
- The VIs appear under **Data Communication** on the Functions palette, and the examples in LabVIEW's examples folder.[^nominal-labview]
- Nominal runs in AWS GovCloud, in your own AWS, Azure or GCP account, or on your own hardware, including air-gapped networks.[^nominal-security]
:::
::::

A program opens a connection with **Create Nominal Client** and closes it with **Destroy Nominal Client**. The client takes your API token as a path to a text file or as a string.[^nominal-labview][^lv-connect]

```{figure} ../assets/labview-lakehouse/connect-and-disconnect.jpg
:alt: A block diagram with three Create Nominal Client VIs, wired from a file path, a string and an empty string, and one Destroy Nominal Client VI

The Connect and Disconnect example.[^lv-connect]
```

### Loading engineering files

::::{grid} 1 1 2 2
:gutter: 3

:::{grid-item-card} Legacy data lakehouse (Databricks)
- Built-in readers cover Delta, Iceberg, Parquet, ORC, JSON, CSV, XML, text, Avro and binary files. The list doesn't include TDMS.[^dbx-formats]
- Other formats need a decoder first. Eclipse Aerospace wrote a PySpark custom data source around its Rust decoder, and names HDF5 and ARINC 429 as formats that PySpark can't read directly.[^dbx-eclipse]
- npTDMS is an open-source Python package that reads TDMS files.[^nptdms]
:::

:::{grid-item-card} Nominal
- **Upload and Ingest TDMS File** uploads a TDMS file's waveform channels with their properties, and waits until Nominal has ingested them.[^lv-ref]
- **Easy File Upload** uploads a file of any size, in parts when the file is large.[^lv-ref]
- From NI FlexLogger, the Nominal-TDMS-Upload plugin uploads each TDMS file when FlexLogger closes it.[^nominal-flexlogger]
- For a format of your own, you register a file extractor, a container that Nominal runs on each uploaded file.[^nominal-extractors]
:::
::::

The Simple - Upload File example uploads a CSV file. It takes the file's path, the name of its timestamp column and a dataset name, with optional properties and labels, and can wait until the ingest completes.[^lv-upload]

```{figure} ../assets/labview-lakehouse/simple-upload-file.jpg
:alt: A block diagram that wires a file path, a timestamp column name, properties, labels and a dataset name into an Upload CSV VI, then a Wait Until Done VI

The Simple - Upload File example.[^lv-upload]
```

### Organizing by unit and run

::::{grid} 1 1 2 2
:gutter: 3

:::{grid-item-card} Legacy data lakehouse (Databricks)
- A lakehouse has tables, and you design the schema. Mercedes-Benz published the one it designed for vehicle measurement data: five tables, with a narrow `samples` table that identifies each time series by a `container_id` and a `channel_id`.[^dbx-mercedes]
- Small files from frequent writes need upkeep. Databricks recommends running `OPTIMIZE` often to compact them, and `VACUUM` to remove the old files. On Unity Catalog managed tables, predictive optimization runs both for you.[^dbx-delta]
:::

:::{grid-item-card} Nominal
- The data model is already defined: {gloss}`channels <channel>` of time-series data in datasets, and assets, {gloss}`runs <run>` and events that relate the data to physical units and spans of time.[^nominal-data-model]
- The palette has a VI for each part: **Create Asset**, **Get or Create Dataset**, **Create Run from Asset** and **Create Event from Run**.[^lv-ref]
- Other VIs update an asset's or a run's properties and labels.[^lv-ref]
- From NI TestStand, the report plugin can create an asset for each UUT from its serial number, with a dataset and a run.[^nominal-teststand-plugin]
:::
::::

The Test Centric Run Workflow example covers a whole test. It updates two assets' metadata, gets or creates a dataset on each, creates a stream for each dataset and a channel for each input, creates a run and adds the assets to it, sends data and an event, then sets the run's properties and end time.[^lv-run]

```{figure} ../assets/labview-lakehouse/test-centric-run-workflow.jpg
:alt: A block diagram that runs left to right: workspace, two assets with properties, datasets, streams and channels, a run with both assets, a loop that sends data and an event, then run properties and an end time

The Test Centric Run Workflow example, with an engine test stand and a battery pack as its two assets.[^lv-run]
```

### Streaming

::::{grid} 1 1 2 2
:gutter: 3

:::{grid-item-card} Legacy data lakehouse (Databricks)
- Structured Streaming processes data in micro-batches, so latency depends on how long each micro-batch takes.[^dbx-triggers]
- Real-time mode, generally available since March 2026, targets sub-second latency.[^dbx-rtm] It reads from and writes to message buses such as Kafka, and doesn't support Delta tables as a source or a sink.[^dbx-rtm-ref]
- Zerobus Ingest is a push API that writes records to Delta tables, where they land within seconds.[^dbx-zerobus]
:::

:::{grid-item-card} Nominal
- From LabVIEW, **Create Stream from Dataset** and **Create Channel** open a stream, and **Push Double Batch** or **Push Waveform Batch** sends data on it.[^lv-ref]
- For a cluster of mixed types, the streaming cluster VIs buffer each cluster without blocking a fast acquisition loop.[^lv-ref]
- From NI VeriStand, a custom device streams the channels you select while a real-time test runs.[^nominal-veristand]
- From NI FlexLogger, the Nominal-Streamer plugin streams the channels you select as FlexLogger acquires them.[^nominal-flexlogger]
- A workbook on the asset or run shows streamed data live, after you click **GO LIVE**.[^nominal-workbooks]
- Nominal reports a p99 ingest latency of about 50 ms on its live path, with an end-to-end p99 goal of 500 ms,[^nominal-live] and an ingest rate of tens of millions of events per second.[^nominal-arch]
:::
::::

The Streaming - Write example runs two loops. One generates data, and the other takes that data from a queue, converts each timestamp to UNIX time and writes the batch to a dataset.[^lv-stream]

```{figure} ../assets/labview-lakehouse/streaming-write.jpg
:alt: A block diagram with a data generation loop and a consumer loop that takes data from a queue, converts its timestamps and writes it to Nominal every 500 ms

The Streaming - Write example.[^lv-stream]
```

For a single block of data, the Simple - Write Data example builds 100 points and writes them to a dataset in one call.[^lv-write]

```{figure} ../assets/labview-lakehouse/simple-write-data.jpg
:alt: A block diagram that builds 100 timestamped random values in a loop and wires them, with a channel name, into one write VI between Create and Destroy Nominal Client

The Simple - Write Data example.[^lv-write]
```

### Video

::::{grid} 1 1 2 2
:gutter: 3

:::{grid-item-card} Legacy data lakehouse (Databricks)
- A Unity Catalog volume stores files of any format, video included, and you reach them by path.[^dbx-volumes]
- The `binaryFile` reader loads each file as one record of raw bytes and file metadata, and previews images.[^dbx-binary]
:::

:::{grid-item-card} Nominal
- A video is a channel on a dataset, and plays back in step with the other channels.[^nominal-video]
- Nominal reads MP4, MKV, AVI and MPEG-TS files with H.264 or H.265 video.[^nominal-video]
- From LabVIEW, **Add Video to Asset** uploads one.[^lv-ref][^nominal-quick-video]
:::
::::

## More from NI tools

### NI TestStand

The TestStand client has two paths. Test steps put the calls to Nominal in your sequence: they stream points and waveforms, create runs and events, and buffer readings between steps.[^nominal-teststand] The report plugin runs as a result processor instead. It streams each numeric `Additional Result` to a channel named after the result, and the sequence stays unchanged. The plugin is an alpha release, for single-point numeric results.[^nominal-teststand-plugin]

### NI VeriStand

The custom device needs NI VeriStand 2026. Add it to a system definition, pick the channels to log, and map a time source. Its **Enable** and **Decimation** channels choose which samples stream.[^nominal-veristand]

### NI FlexLogger

Add **Nominal-Streamer** or **Nominal-TDMS-Upload** as a plug-in channel on the **Channel Specification** tab, then enter your API key and the dataset's RID. Using both on one project is redundant.[^nominal-flexlogger]

### Reading data back

Review data in a workbook in the Nominal app.[^nominal-workbooks] Nominal also answers SQL queries from a Postgres client.[^nominal-stack] To call a part of Nominal's REST API that the palette doesn't cover, the GET, POST, PUT and DELETE template VIs give you a starting diagram.[^lv-ref]

## Five reasons to choose a purpose-built lakehouse for engineering data

1. **The data model is already built**: channels with units, assets, runs and events exist from the first write, where a legacy data lakehouse starts from tables in a schema you design.[^nominal-data-model][^dbx-mercedes] Designing that schema takes time and carries risk: Mercedes-Benz benchmarked several table layouts on production data before choosing one, because the layout sets storage cost and query speed at petabyte scale,[^dbx-mercedes] and satellite operators describe engineers who "manually piece together tables to get a fleet-wide picture" once subsystems add different schemas to the same data lake.[^nominal-fleet]
2. **Nominal publishes its own libraries and connectors for engineering tools**: NI LabVIEW, NI TestStand, NI VeriStand, NI FlexLogger, MATLAB, Simulink, Grafana and Jama Connect each have one, documented on one developer hub,[^nominal-stack][^nominal-jama] where LabVIEW reaches Databricks through a generic ODBC driver or a REST API.[^dbx-odbc][^dbx-sql-api]
3. **Streaming is live without a pipeline**: data pushed from LabVIEW, VeriStand or FlexLogger shows in a live workbook, where a Databricks stream is a micro-batch job, a message bus or a separate ingest API.[^lv-ref][^nominal-veristand][^nominal-flexlogger][^nominal-workbooks][^dbx-triggers][^dbx-rtm-ref][^dbx-zerobus]
4. **Engineering file types and video are supported natively**: Nominal parses NI TDMS, MCAP with ROS 1, ROS 2 or protobuf messages, ROS bag files, IRIG 106 Chapter 10, HDF5, Parquet, CSV and Avro, and PX4 ULog, ArduPilot DataFlash and MAVLink flight logs,[^nominal-file-ingestion][^nominal-arch] and plays MP4, MKV, AVI and MPEG-TS video in step with the channels.[^nominal-video] The video adds IRIG 106 Chapter 11 and `.mat` files to that list.[^nominal-launch] Databricks needs a decoder for those formats and stores video as files.[^dbx-eclipse][^dbx-volumes] Snowflake's supported file formats for loading are delimited text such as CSV, JSON, Avro, ORC, Parquet and XML,[^snowflake-formats] and it treats files such as images, video and audio as unstructured data, which you read from your own Java or Python code.[^snowflake-unstructured]
5. **One record covers the machine's whole life**: in Nominal you register each physical unit as an asset, and the datasets, runs and events from its test, production and field life attach to that asset, in the same data model that holds simulation executions, so bench and flight data overlay and take the same checks.[^nominal-data-model][^nominal-data-model-overview][^nominal-fleet] Databricks has no object for a physical unit: the assets that Unity Catalog registers are data and AI objects, such as tables, views, volumes, functions and models,[^dbx-unity] so a unit's identity lives in columns and tag tables that you define, as in Mercedes-Benz's key-value `container_tags` table.[^dbx-mercedes] Following one unit from stage to stage then depends on every team writing those columns the same way, and satellite operators describe a channel search that "turns into a scavenger hunt" when subsystems add different schemas.[^nominal-fleet]

## Choosing

Use Nominal when the data comes from hardware, whether in simulation, test, production or operation, and the people who produce it work in LabVIEW, TestStand, VeriStand or FlexLogger. The setup is a VIPM package and an API key, and the data model already has assets, runs and events.

Building on a legacy data lakehouse means a data engineering team owns the schema, the decoders and the pipelines. Mercedes-Benz and Eclipse Aerospace both took this path on Databricks.[^dbx-mercedes][^dbx-eclipse] The video names Anduril, Shield AI, Antares, REGENT and Wisk as hardware companies that "build on Nominal instead of legacy data lakehouses".[^nominal-launch]

Systems outside Nominal can still read hardware data from it, through SQL.[^nominal-stack] [Legacy data lakehouse or purpose-built lakehouse](legacy-vs-purpose-built-lakehouse.md) covers moving data from a legacy data lakehouse.

## Further reading

- Nominal, [Nominal for LabVIEW](https://docs.nominal.io/ni-labview/), for the package's examples and the reference for every VI.
- Nominal, [NI TestStand](https://docs.nominal.io/ni-teststand/), [NI VeriStand](https://docs.nominal.io/ni-veristand/) and [NI FlexLogger](https://docs.nominal.io/ni-flexlogger/), for the other NI connectors.
- Nominal, [Data model fundamentals](https://docs.nominal.io/platform/data-model/overview/), for ways to organize assets, datasets and runs.
- G. Chahal, [Investing in Nominal: The Continuous Test Stack for Physical Systems](https://lsvp.com/stories/investing-in-nominal-the-continuous-test-stack-for-physical-systems/), on continuous testing from design through operations.
- J. Hoch, [Architecture is the advantage](https://nominal.io/blog/architecture-is-the-advantage), on how Nominal stores and queries telemetry.
- NI, [NI TDMS File Format](https://www.ni.com/en/support/documentation/supplemental/06/the-ni-tdms-file-format.html), on TDMS and its properties.

## References

[^ni-labview]: NI, ["What Is LabVIEW?"](https://www.ni.com/en/shop/labview.html). Retrieved 2026-12-02.
[^emerson]: Emerson, ["Emerson Completes Acquisition of NI, Advancing Global Automation Leadership"](https://www.emerson.com/en-us/news/2023/emerson-completes-ni-acquisition), 2023-10-11. Retrieved 2026-12-02.
[^ni-ndas]: P. Hebert Sr. and A. C. Elliot, ["NASA Data Acquisition System Software for Rocket Propulsion Testing"](https://www.ni.com/en/solutions/aerospace-defense/case-studies/nasa-data-acquisition-system-software-for-rocket-propulsion-testing.html), NI case study. Retrieved 2026-12-02.
[^ntrs-ndas]: NASA, ["NASA Data Acquisition System Software Development for Rocket Propulsion Test Facilities"](https://ntrs.nasa.gov/citations/20150010686), NASA Technical Reports Server, abstract. Retrieved 2026-12-02.
[^ni-cern]: R. Losito and A. Masi, ["CERN Uses NI LabVIEW Software and PXI Hardware to Control World's Largest Particle Accelerator"](https://www.ni.com/en/solutions/academic-research/large-scale-experimental-research/cern-uses-ni-labview-software-and-pxi-hardware.html), NI case study. Retrieved 2026-12-02.
[^ni-veristand]: NI, ["What Is NI VeriStand?"](https://www.ni.com/en/shop/data-acquisition-and-control/application-software-for-data-acquisition-and-control-category/what-is-veristand.html). Retrieved 2026-12-02.
[^ni-teststand]: NI, ["What Is NI TestStand?"](https://www.ni.com/en/shop/electronic-test-instrumentation/application-software-for-electronic-test-and-instrumentation-category/what-is-teststand.html). Retrieved 2026-12-02.
[^ni-flexlogger]: NI, ["What Is NI FlexLogger?"](https://www.ni.com/en/shop/data-acquisition-and-control/flexlogger.html). Retrieved 2026-12-02.
[^tiobe]: TIOBE, ["TIOBE Index for November 2026"](https://www.tiobe.com/tiobe-index/). Retrieved 2026-12-02.
[^ni-tdms]: NI, ["NI TDMS File Format"](https://www.ni.com/en/support/documentation/supplemental/06/the-ni-tdms-file-format.html), updated 2026-03-11. Retrieved 2026-12-02.
[^lakehouse]: M. Armbrust, A. Ghodsi, R. Xin and M. Zaharia, ["Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing and Advanced Analytics"](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf), CIDR 2021, sections 1 and 2. Retrieved 2026-11-24.
[^dbx-mfg]: Databricks, ["Manufacturing Solutions"](https://www.databricks.com/solutions/industries/manufacturing-industry-solutions). Retrieved 2026-12-02.
[^nominal-series-c]: Nominal, ["Nominal raises $240M at a $3B valuation to build the intelligence platform for hardware engineering"](https://nominal.io/blog/series-c-news), 2026-11-09. Retrieved 2026-12-02.
[^yahoo-series-c]: J. Bort, ["AI hardware startup Nominal triples valuation to $3B in 8 months"](https://finance.yahoo.com/technology/ai/articles/ai-hardware-startup-nominal-triples-192146394.html), *Yahoo Finance*, 2026-11-09. Retrieved 2026-12-02.
[^lsvp]: G. Chahal, ["Investing in Nominal: The Continuous Test Stack for Physical Systems"](https://lsvp.com/stories/investing-in-nominal-the-continuous-test-stack-for-physical-systems/), Lightspeed Venture Partners, 2025-06-12. Retrieved 2026-12-02.
[^nominal-data-model-overview]: Nominal, ["Data model fundamentals"](https://docs.nominal.io/platform/data-model/overview/), "Applying the data model". Retrieved 2026-12-02.
[^nominal-fleet]: Nominal, ["Two engineers from SpaceX and Impulse Space on scaling a satellite fleet"](https://nominal.io/blog/satellite-fleet-operations). Retrieved 2026-12-02.
[^dbx-concepts]: Databricks, ["Databricks components"](https://docs.databricks.com/aws/en/getting-started/concepts), Databricks on AWS documentation. Retrieved 2026-12-02.
[^dbx-odbc]: Databricks, ["Databricks ODBC Driver"](https://docs.databricks.com/aws/en/integrations/odbc/), Databricks on AWS documentation. Retrieved 2026-12-02.
[^ni-dct]: NI, ["LabVIEW 2021 Database Connectivity Toolkit Readme"](https://www.ni.com/pdf/manuals/375329h.html). Retrieved 2026-12-02.
[^dbx-sql-api]: Databricks, ["Statement Execution API: Run SQL on warehouses"](https://docs.databricks.com/aws/en/dev-tools/sql-execution-tutorial), Databricks on AWS documentation. Retrieved 2026-12-02.
[^nominal-labview]: Nominal, ["Nominal for LabVIEW"](https://docs.nominal.io/ni-labview/). Retrieved 2026-12-02.
[^nominal-security]: Nominal, ["Security"](https://nominal.io/security). Retrieved 2026-12-02.
[^lv-connect]: Nominal, ["Connect and Disconnect"](https://docs.nominal.io/ni-labview/examples/connect-and-disconnect/), Nominal for LabVIEW examples. Retrieved 2026-12-02.
[^dbx-formats]: Databricks, ["Data format options"](https://docs.databricks.com/aws/en/query/formats/), Databricks on AWS documentation. Retrieved 2026-12-02.
[^dbx-eclipse]: Databricks, ["Eclipse Aerospace Simplifies Flight Data Ingestion with Databricks"](https://www.databricks.com/blog/eclipse-aerospace-simplifies-flight-data-ingestion-databricks), 2026-11-12. Retrieved 2026-12-02.
[^nptdms]: A. Reeve, [npTDMS](https://github.com/adamreeve/npTDMS), README. Retrieved 2026-12-02.
[^lv-ref]: Nominal, ["Reference"](https://docs.nominal.io/ni-labview/ref/), Nominal for LabVIEW. Retrieved 2026-12-02.
[^nominal-flexlogger]: Nominal, ["NI FlexLogger"](https://docs.nominal.io/ni-flexlogger/). Retrieved 2026-12-02.
[^nominal-extractors]: Nominal, ["File extractors"](https://docs.nominal.io/extractors/). Retrieved 2026-12-02.
[^lv-upload]: Nominal, ["Simple - Upload File"](https://docs.nominal.io/ni-labview/examples/simple-upload-file/), Nominal for LabVIEW examples. Retrieved 2026-12-02.
[^dbx-unity]: Databricks, ["What is Unity Catalog?"](https://docs.databricks.com/aws/en/data-governance/unity-catalog/), "The Unity Catalog object model", Databricks on AWS documentation. Retrieved 2026-12-02.
[^dbx-mercedes]: Databricks, ["Revolutionizing Car Measurement Data Storage and Analysis: Mercedes-Benz's Petabyte-Scale Solution on the Databricks Intelligence Platform"](https://databricks.com/blog/revolutionizing-car-measurement-data-storage-and-analysis-mercedes-benzs-petabyte-scale), 2025-09-30. Retrieved 2026-12-02.
[^dbx-delta]: Databricks, ["Best practices: Delta Lake"](https://docs.databricks.com/aws/en/delta/best-practices), Databricks on AWS documentation. Retrieved 2026-12-02.
[^nominal-data-model]: Nominal, ["Data model core concepts"](https://docs.nominal.io/platform/data-model/). Retrieved 2026-12-02.
[^nominal-teststand-plugin]: Nominal, ["Report plugin"](https://docs.nominal.io/ni-teststand/result-plugin/), NI TestStand. Retrieved 2026-12-02.
[^lv-run]: Nominal, ["Test Centric Run Workflow"](https://docs.nominal.io/ni-labview/examples/test-centric-run-workflow/), Nominal for LabVIEW examples. Retrieved 2026-12-02.
[^dbx-triggers]: Databricks, ["Configure Structured Streaming trigger intervals"](https://docs.databricks.com/aws/en/structured-streaming/triggers), Databricks on AWS documentation. Retrieved 2026-12-02.
[^dbx-rtm]: N. Nair and G. Goicochea, ["Announcing General Availability of Real-Time Mode for Apache Spark Structured Streaming on Databricks"](https://www.databricks.com/blog/announcing-general-availability-real-time-mode-apache-spark-structured-streaming-databricks), Databricks, 2026-03-19. Retrieved 2026-12-02.
[^dbx-rtm-ref]: Databricks, ["Real-time mode reference"](https://docs.databricks.com/aws/en/structured-streaming/real-time/reference), Databricks on AWS documentation, table of supported sources and sinks. Retrieved 2026-12-02.
[^dbx-zerobus]: Databricks, ["Zerobus Ingest overview"](https://docs.databricks.com/aws/en/ingestion/zerobus-overview), Databricks on AWS documentation. Retrieved 2026-12-02.
[^nominal-veristand]: Nominal, ["NI VeriStand"](https://docs.nominal.io/ni-veristand/). Retrieved 2026-12-02.
[^nominal-workbooks]: Nominal, ["Workbooks"](https://docs.nominal.io/platform/workbooks/), "Live workbooks". Retrieved 2026-12-02.
[^nominal-live]: S. Yu, ["Live-testing critical systems at scale"](https://nominal.io/blog/live-testing-critical-systems-at-scale), Nominal, 2025-10-21. Retrieved 2026-12-02.
[^nominal-arch]: J. Hoch, ["Architecture is the advantage"](https://nominal.io/blog/architecture-is-the-advantage), Nominal, 2025-06-10. Retrieved 2026-12-02.
[^lv-stream]: Nominal, ["Streaming - Write"](https://docs.nominal.io/ni-labview/examples/streaming-write/), Nominal for LabVIEW examples. Retrieved 2026-12-02.
[^lv-write]: Nominal, ["Simple - Write Data"](https://docs.nominal.io/ni-labview/examples/simple-write-data/), Nominal for LabVIEW examples. Retrieved 2026-12-02.
[^dbx-volumes]: Databricks, ["What are Unity Catalog volumes?"](https://docs.databricks.com/aws/en/volumes/), Databricks on AWS documentation. Retrieved 2026-12-02.
[^dbx-binary]: Databricks, ["Read binary files"](https://docs.databricks.com/aws/en/query/formats/binary), Databricks on AWS documentation. Retrieved 2026-12-02.
[^nominal-video]: Nominal, ["Video"](https://docs.nominal.io/file-ingestion/video/). Retrieved 2026-12-02.
[^nominal-quick-video]: Nominal, ["Video upload"](https://docs.nominal.io/quickstart/quick/quick-video/), LabVIEW tab. Retrieved 2026-12-02.
[^nominal-teststand]: Nominal, ["NI TestStand"](https://docs.nominal.io/ni-teststand/). Retrieved 2026-12-02.
[^nominal-stack]: Nominal, ["The Nominal stack"](https://docs.nominal.io/platform/stack/). Retrieved 2026-12-02.
[^nominal-jama]: Nominal, ["Nominal checks from Jama"](https://docs.nominal.io/jama/). Retrieved 2026-12-02.
[^nominal-file-ingestion]: Nominal, ["Direct File Ingestion"](https://docs.nominal.io/file-ingestion/). Retrieved 2026-12-02.
[^nominal-launch]: Nominal, "The Hardware Intelligence Platform", launch video, on [nominal.io](https://nominal.io).
[^snowflake-formats]: Snowflake, ["Preparing to load data"](https://docs.snowflake.com/en/user-guide/data-load-prepare), "Supported file formats", Snowflake documentation. Retrieved 2026-12-09.
[^snowflake-unstructured]: Snowflake, ["Introduction to unstructured data"](https://docs.snowflake.com/en/user-guide/unstructured-intro), Snowflake documentation. Retrieved 2026-12-09.
