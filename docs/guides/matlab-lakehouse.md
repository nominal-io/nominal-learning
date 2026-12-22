# A lakehouse for MATLAB users

{.lead}
Hardware engineering data comes from every stage of a machine's life: simulation, test, production and operation. It is useful to a MATLAB user only if it can be found and read from MATLAB. This page compares two places to keep it: a legacy data lakehouse, with Databricks as the example, and Nominal. It sets the two side by side for each task, and shows the task in Nominal as MATLAB code.

For the same comparison from LabVIEW, see [A lakehouse for LabVIEW users](labview-lakehouse.md).

## Where MATLAB is used

MathWorks reports 5 million MATLAB users, installations at more than 100,000 businesses, universities and government organizations, and teaching or research use at more than 6,500 colleges and universities. Its customer list names Airbus, Boeing, Lockheed Martin and NASA in aerospace and defense, BMW, General Motors, Tesla and Toyota in automotive, and ExxonMobil, Hydro-Québec, NREL and Shell in energy.[^mw-factsheet]

Published programs in each industry show what the tools are used for:

- **Aerospace and defense.** NASA planned to generate all of the Orion spacecraft's guidance, navigation and control algorithm flight software as C++ code from MATLAB and Simulink models.[^nesc]
- **Automotive.** Embedded Coder and MathWorks' verification tools are pre-qualified by TÜV SÜD for ISO 26262.[^mw-iso26262] Vehicle Network Toolbox reads and writes ASAM MDF files.[^mw-mdf]
- **Energy.** Hydro-Québec models individual wind turbines and whole wind plants in Simulink and Simscape Electrical.[^mw-hydro]

Rankings of programming languages in general place MATLAB lower. In the TIOBE index for August 2026 it fell to 25th, out of the top 20 for the first time in more than 10 years, and in November 2026 it was 16th.[^infoworld][^tiobe]

A Databricks article on automotive test benches describes the same habit from the other side. Measurement data, it says, "is traditionally analyzed with desktop tools such as NI DIAdem or MATLAB", and domain engineers like those tools because they can focus on the analysis.[^dbx-avl]

## What the lakehouse has to do

Nominal's launch video states the problem: "The most important data at your hardware company is stranded on engineer and test bench hard drives. Terabytes of simulation, analysis, test, and operations data, siloed on desktop computers and shared drives."[^nominal-launch] A recording on one engineer's disk can't be searched by anyone else. A {gloss}`lakehouse` holds everyone's recordings in one store. [Engineering data and warehousing](engineering-data.md#warehouses-lakes-and-lakehouses) covers lakes, warehouses and lakehouses in general. For a team that works in MATLAB, compare candidates on five tasks:

1. Connecting from MATLAB, with what you have to install first.
2. Loading the files your equipment writes.
3. Streaming values from a running system, and seeing them as they arrive.
4. Finding data by the unit and the run it came from, not by file name.
5. Keeping video on the same time axis as the measurements.

## Task by task

A lakehouse stores tables in open file formats on object storage, and adds database features such as transactions over them.[^lakehouse] Databricks is built this way, for every kind of data a company has. Its manufacturing offering, for example, takes in data from historians, SCADA systems, MQTT and vision systems.[^dbx-mfg] Nominal's launch video calls Databricks and Snowflake legacy data lakehouses: lakehouses built for business tables.[^nominal-launch] This page uses that term, and checks each claim against Databricks.

The video describes Nominal as "The Hardware Intelligence Platform. Powered by a purpose-built lakehouse for engineering data."[^nominal-launch] It connects hardware data with the engineering context behind it,[^nominal-series-c] and is used for engineering and testing complex hardware, such as aircraft, nuclear reactors and smart factories.[^yahoo-series-c] Its investors describe it as a continuous test stack, in which testing, monitoring and analysis run in every phase: design, launch and live operations.[^lsvp] The same data model holds simulation executions, test campaigns and end-of-line production tests,[^nominal-data-model-overview] and satellite operators run the same limit checks on a live stream as on a run from three years ago.[^nominal-fleet]

Each task below shows the legacy data lakehouse on the left and Nominal on the right, then the MATLAB code for Nominal.

### Connecting from MATLAB

::::{grid} 1 1 2 2
:gutter: 3

:::{grid-item-card} Legacy data lakehouse (Databricks)
- The MATLAB Interface for Databricks needs MATLAB R2024b or newer.[^mw-dbx-interface]
- SQL queries need Database Toolbox and the Databricks JDBC or ODBC driver.[^mw-dbx-interface]
- Spark commands go through Databricks Connect, which needs Python 3.10, 3.11 or 3.12.[^mw-dbx-interface]
- A query from MATLAB runs on Databricks compute, such as a SQL warehouse, and addresses a table by its catalog and schema, so those have to exist before the first query.[^dbx-concepts]
- To run MATLAB on Databricks compute, an administrator enables Databricks Container Services, builds and pushes a Docker image that contains MATLAB, sets up the license manager, and creates a compute policy.[^mw-on-dbx]
:::

:::{grid-item-card} Nominal
- You install one toolbox file, `NominalForMATLAB-<version>.mltbx`.[^nominal-matlab-quickstart]
- The toolbox needs MATLAB R2021a or newer, on Windows x86-64, Apple silicon or Linux x86-64.[^nominal-matlab-quickstart]
- It reads your API key from a profile.[^nominal-matlab-quickstart]
- Nominal runs in AWS GovCloud, in your own AWS, Azure or GCP account, or on your own hardware, including air-gapped networks.[^nominal-security]
:::
::::

```matlab
matlab.addons.install("<folder>\NominalForMATLAB-<version>.mltbx")

c = nominal.Client.fromProfile();
disp(c.whoAmI())                           % prints your name once the toolbox can reach Nominal
```

### Loading engineering files

::::{grid} 1 1 2 2
:gutter: 3

:::{grid-item-card} Legacy data lakehouse (Databricks)
- Built-in readers cover Delta, Iceberg, Parquet, ORC, JSON, CSV, XML, text, Avro and binary files.[^dbx-formats]
- Other formats need a decoder first. Eclipse Aerospace wrote a PySpark custom data source around its Rust decoder, and names HDF5 and ARINC 429 as formats that PySpark can't read directly.[^dbx-eclipse]
- AVL loads MDF4 files with a Databricks solution accelerator, which it extended for its own measurement data.[^dbx-avl]
:::

:::{grid-item-card} Nominal
- From MATLAB, you write a matrix from the workspace, or pass the path of a CSV or Parquet file.[^nominal-matlab-data-in]
- From the Nominal app, the Python client or `nomctl`, you upload HDF5, NI TDMS, MCAP and flight controller logs.[^nominal-file-ingestion]
- For a format of your own, you register a file extractor, a container that Nominal runs on each uploaded file.[^nominal-extractors]
:::
::::

Write a matrix that is already in the workspace, one column per channel. Declare each {gloss}`channel`'s unit first, as a UCUM symbol, so its first plot is labelled.[^nominal-matlab-data-in]

```matlab
load("<file>.mat");                        % a datetime vector t and an N-by-3 matrix V

a  = c.getOrCreateAsset("airframe-7");
ds = a.getOrCreateDataset("Flight 12");

ds.setChannelMetadata("rpm", "double", Unit="1/min");
ds.setChannelMetadata("egt", "double", Unit="Cel", Description="Exhaust gas temp");
ds.write(["rpm" "egt" "psi"], t, V);
```

For a CSV or Parquet file, pass its path and the name of its time column, and Nominal parses the file.[^nominal-matlab-data-in]

```matlab
job = c.ingest("<file>.csv", TimestampColumn="<time column>", Dataset=ds);
job.wait();                                % raises if the ingest fails
```

### Organizing by unit and run

::::{grid} 1 1 2 2
:gutter: 3

:::{grid-item-card} Legacy data lakehouse (Databricks)
- A lakehouse has tables, and you design the schema. Mercedes-Benz published the one it designed for vehicle measurement data: five tables, with a narrow `samples` table that identifies each time series by a `container_id` and a `channel_id`.[^dbx-mercedes]
- Small files from frequent writes need upkeep. Databricks recommends running `OPTIMIZE` often to compact them, and `VACUUM` to remove the old files. On Unity Catalog managed tables, predictive optimization runs both for you.[^dbx-delta]
:::

:::{grid-item-card} Nominal
- The data model is already defined: channels of time-series data in datasets, and assets, {gloss}`runs <run>` and events that relate the data to physical units and spans of time.[^nominal-data-model]
- A run marks a time window on an asset, such as a test, a flight or a simulation execution, and shows every data source on that asset.[^nominal-matlab-data-in]
- An event marks a moment or an interval.[^nominal-matlab-data-in]
- You search runs by name, label, property and start time.[^nominal-matlab-cheatsheet]
:::
::::

Bracket a test as a run, and flag what happened in it as an event.[^nominal-matlab-data-in]

```matlab
r = a.run("burn-12");                      % starts now
% ... the test runs ...
c.createEvent(a.Rid, "overspeed", Type="error", ...
              Timestamp=datetime("now", TimeZone="UTC"), Duration=seconds(3));
r = r.finish();                            % ends now
```

On a production line, one dataset can hold every unit. Tag each point with its unit, and give each unit's asset the points with its tag.[^nominal-matlab-data-in]

```matlab
ds = c.createDataset("bench telemetry");
ds.write("rpm", t, V, Tags=struct(UUT="A"));
unitA.addDataset(ds, Tags=struct(UUT="A"));
unitB.addDataset(ds, Tags=struct(UUT="B"));
```

A run search returns a table.[^nominal-matlab-cheatsheet]

```matlab
t0   = datetime(2026, 1, 1, 12, 0, 0, TimeZone="UTC");
runs = c.runs("burn", Labels="hot-fire", Properties=struct(stand="B2"), StartAfter=t0);
r    = c.runByRid(runs.Rid(1));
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
- From MATLAB, you open a stream on a dataset and push blocks.[^nominal-matlab-streaming]
- From Simulink, the **Nominal Stream Sink** block writes the signals wired into it while a model runs.[^nominal-simulink-block]
- A workbook on the asset or run shows streamed data live, after you click **GO LIVE**.[^nominal-workbooks]
- Nominal reports a p99 ingest latency of about 50 ms on its live path, with an end-to-end p99 goal of 500 ms,[^nominal-live] and an ingest rate of tens of millions of events per second.[^nominal-arch]
:::
::::

Push blocks as your acquisition loop fills them. `nominal.now()` returns `int64` nanoseconds, which keeps the precision that `datetime` loses.[^nominal-matlab-streaming]

```matlab
s     = ds.stream();
chans = [s.channel("rpm"), s.channel("egt"), s.channel("psi")];

t = zeros(1000, 1, 'int64');
v = zeros(1000, 3);
while acquiring
    for i = 1:1000
        t(i)    = nominal.now();
        v(i, :) = readSample();
    end
    s.push(chans, t, v);
end
delete(s);                                 % flushes and waits until the data lands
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
- You upload one from the Nominal app or the Python client, with the time its first frame was recorded.[^nominal-video]
:::
::::

## More from MATLAB

### Which script produced the data

Record which script produced the data as properties and labels on the dataset.[^nominal-matlab-data-in]

```matlab
ds.update(Properties=struct(script="reduce_flight.m", ...
                            version="2.4.1", ...
                            matlab=string(version("-release")), ...
                            operator=c.whoAmI()), ...
          Labels=["flight-test" "reduced"]);
```

### A campaign of simulations

For a campaign, the **Nominal Stream Sink** block tags each execution and creates a run for it, and a script sets each execution's values:[^nominal-simulink]

```matlab
for k = 1:50
    in(k) = Simulink.SimulationInput('<model>');
    in(k) = in(k).setVariable('execId', k);
    in(k) = in(k).setVariable('nmTags', ["parameter-set" string(<parameter set of execution k>)]);
end
out = sim(in);
```

Each execution starts at time zero, so the runs overlay in a workbook without shifting.[^nominal-simulink]

### Reading data back

`fetch` returns a timetable, so `synchronize`, `retime` and `stackedplot` take it directly. For a wide time window, `Buckets` has Nominal reduce the channel to about that many points. Each point is the mean of its bucket, so fetch without `Buckets` when you need short spikes.[^nominal-matlab-data-out]

```matlab
egt  = r.fetch("egt");                     % from the run's start to its end
rpm  = r.fetch("rpm");
both = synchronize(egt, rpm);
stackedplot(both)

t1   = datetime("now", TimeZone="UTC");
wide = ds.fetch("egt", t1 - calyears(1), t1, Buckets=2000);
```

`export` writes a run's numeric channels to a `.mat` file in one request.[^nominal-matlab-data-out]

```matlab
ch      = ds.channels();
numeric = ch.Name(ismember(ch.DataType, ["double" "int" "uint"]))';
ds.export("run.mat", numeric, r.StartTime, r.EndTime);
```

`query` runs SQL and returns a table.[^nominal-matlab-data-out] The same SQL is available from a Postgres client.[^nominal-stack]

```matlab
rows = c.query("SELECT ts, channel, value FROM points_double " + ...
               "WHERE dataset_rid = '" + ds.Rid + "' ORDER BY ts LIMIT 100");
rows.ts = nominal.fromNanos(rows.ts);      % timestamps come back as int64 nanoseconds
```

## Five reasons to choose a purpose-built lakehouse for engineering data

1. **The data model is already built**: channels with units, assets, runs and events exist from the first write, where a legacy data lakehouse starts from tables in a schema you design.[^nominal-data-model][^dbx-mercedes] Designing that schema takes time and carries risk: Mercedes-Benz benchmarked several table layouts on production data before choosing one, because the layout sets storage cost and query speed at petabyte scale,[^dbx-mercedes] and satellite operators describe engineers who "manually piece together tables to get a fleet-wide picture" once subsystems add different schemas to the same data lake.[^nominal-fleet]
2. **Nominal publishes its own libraries and connectors for engineering tools**: MATLAB, Simulink, NI LabVIEW, NI TestStand, NI VeriStand, NI FlexLogger, Grafana and Jama Connect each have one, documented on one developer hub,[^nominal-stack][^nominal-jama] where the MATLAB interface for Databricks comes from MathWorks and needs R2024b, Database Toolbox and a JDBC or ODBC driver for SQL.[^mw-dbx-interface]
3. **Streaming is live without a pipeline**: a block pushed from MATLAB or Simulink shows in a live workbook, where a Databricks stream is a micro-batch job, a message bus or a separate ingest API.[^nominal-matlab-streaming][^nominal-workbooks][^dbx-triggers][^dbx-rtm-ref][^dbx-zerobus]
4. **Engineering file types and video are supported natively**: Nominal parses NI TDMS, MCAP with ROS 1, ROS 2 or protobuf messages, ROS bag files, IRIG 106 Chapter 10, HDF5, Parquet, CSV and Avro, and PX4 ULog, ArduPilot DataFlash and MAVLink flight logs,[^nominal-file-ingestion][^nominal-arch] and plays MP4, MKV, AVI and MPEG-TS video in step with the channels.[^nominal-video] The video adds IRIG 106 Chapter 11 and `.mat` files to that list.[^nominal-launch] Databricks needs a decoder for those formats and stores video as files.[^dbx-eclipse][^dbx-volumes] Snowflake's supported file formats for loading are delimited text such as CSV, JSON, Avro, ORC, Parquet and XML,[^snowflake-formats] and it treats files such as images, video and audio as unstructured data, which you read from your own Java or Python code.[^snowflake-unstructured]
5. **One record covers the machine's whole life**: in Nominal you register each physical unit as an asset, and the datasets, runs and events from its test, production and field life attach to that asset, in the same data model that holds simulation executions, so bench and flight data overlay and take the same checks.[^nominal-data-model][^nominal-data-model-overview][^nominal-fleet] Databricks has no object for a physical unit: the assets that Unity Catalog registers are data and AI objects, such as tables, views, volumes, functions and models,[^dbx-unity] so a unit's identity lives in columns and tag tables that you define, as in Mercedes-Benz's key-value `container_tags` table.[^dbx-mercedes] Following one unit from stage to stage then depends on every team writing those columns the same way, and satellite operators describe a channel search that "turns into a scavenger hunt" when subsystems add different schemas.[^nominal-fleet]

## Choosing

Use Nominal when the data comes from hardware, whether in simulation, test, production or operation, and the people who read it work in MATLAB, Simulink or the Nominal app. The setup is a toolbox and an API key, and the data model already has assets, runs and events.

Building on a legacy data lakehouse means a data engineering team owns the schema, the decoders and the pipelines. Mercedes-Benz and Eclipse Aerospace both took this path on Databricks.[^dbx-mercedes][^dbx-eclipse] The video names Anduril, Shield AI, Antares, REGENT and Wisk as hardware companies that "build on Nominal instead of legacy data lakehouses".[^nominal-launch]

Systems outside Nominal can still read hardware data from it, through SQL or exported files.[^nominal-stack][^nominal-matlab-data-out] [Legacy data lakehouse or purpose-built lakehouse](legacy-vs-purpose-built-lakehouse.md) covers moving data from a legacy data lakehouse.

## Further reading

- Nominal, [Nominal for MATLAB](https://docs.nominal.io/matlab/), for the toolbox's guides, examples and reference.
- Nominal, [Nominal for Simulink](https://docs.nominal.io/simulink/), for the block's parameters and timing.
- Nominal, [Data model fundamentals](https://docs.nominal.io/platform/data-model/overview/), for ways to organize assets, datasets and runs.
- G. Chahal, [Investing in Nominal: The Continuous Test Stack for Physical Systems](https://lsvp.com/stories/investing-in-nominal-the-continuous-test-stack-for-physical-systems/), on continuous testing from design through operations.
- J. Hoch, [Architecture is the advantage](https://nominal.io/blog/architecture-is-the-advantage), on how Nominal stores and queries telemetry.
- Databricks, [Revolutionizing Car Measurement Data Storage and Analysis](https://databricks.com/blog/revolutionizing-car-measurement-data-storage-and-analysis-mercedes-benzs-petabyte-scale), for a measurement data model built on a lakehouse.
- MathWorks, [MATLAB Interface for Databricks](https://github.com/mathworks/MATLAB-Interface-for-Databricks/), for connecting MATLAB to Databricks.

## References

[^mw-factsheet]: MathWorks, ["Company Fact Sheet"](https://ch.mathworks.com/content/dam/mathworks/fact-sheet/2026-company-factsheet-8-5x11-8282v27.pdf), March 2026. Retrieved 2026-12-02.
[^nesc]: NASA Engineering and Safety Center, ["Applying Model-Based Development to Flight Software"](https://www.nasa.gov/centers-and-facilities/nesc/applying-model-based-development-to-flight-software), 2016-08-22. Retrieved 2026-12-02.
[^mw-iso26262]: MathWorks, ["ISO 26262 Support in MATLAB and Simulink"](https://www.mathworks.com/solutions/automotive/standards/iso-26262.html). Retrieved 2026-12-02.
[^mw-mdf]: MathWorks, ["MDF Files"](https://www.mathworks.com/help/vnt/mdf-files.html), Vehicle Network Toolbox documentation. Retrieved 2026-12-02.
[^mw-hydro]: MathWorks, ["Hydro-Québec Models Wind Power Plant Performance"](https://www.mathworks.com/company/user_stories/hydro-qubec-models-wind-power-plant-performance.html), user story. Retrieved 2026-12-02.
[^infoworld]: P. Krill, ["MATLAB programming language sinking in popularity"](https://www.infoworld.com/article/4207496/matlab-programming-language-sinking-in-popularity.html), *InfoWorld*, 2026-08-10. Retrieved 2026-12-02.
[^tiobe]: TIOBE, ["TIOBE Index for November 2026"](https://www.tiobe.com/tiobe-index/). Retrieved 2026-12-02.
[^dbx-avl]: Databricks, ["From Test Bench to Lakehouse: How AVL Modernizes Measurement Data Analytics with Impulse"](https://www.databricks.com/blog/test-bench-lakehouse-how-avl-modernizes-measurement-data-analytics-impulse), 2026-06-25. Retrieved 2026-12-02.
[^lakehouse]: M. Armbrust, A. Ghodsi, R. Xin and M. Zaharia, ["Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing and Advanced Analytics"](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf), CIDR 2021, sections 1 and 2. Retrieved 2026-11-24.
[^dbx-mfg]: Databricks, ["Manufacturing Solutions"](https://www.databricks.com/solutions/industries/manufacturing-industry-solutions). Retrieved 2026-12-02.
[^dbx-concepts]: Databricks, ["Databricks components"](https://docs.databricks.com/aws/en/getting-started/concepts), Databricks on AWS documentation. Retrieved 2026-12-02.
[^mw-dbx-interface]: MathWorks, [MATLAB Interface for Databricks](https://github.com/mathworks/MATLAB-Interface-for-Databricks/), README, "Requirements". Retrieved 2026-12-02.
[^mw-on-dbx]: MathWorks, ["Set Up MATLAB in Databricks"](https://github.com/mathworks-ref-arch/matlab-on-databricks/blob/main/guides/admin/set-up-matlab-on-databricks.md), matlab-on-databricks administrator guide. Retrieved 2026-12-02.
[^dbx-formats]: Databricks, ["Data format options"](https://docs.databricks.com/aws/en/query/formats/), Databricks on AWS documentation. Retrieved 2026-12-02.
[^dbx-eclipse]: Databricks, ["Eclipse Aerospace Simplifies Flight Data Ingestion with Databricks"](https://www.databricks.com/blog/eclipse-aerospace-simplifies-flight-data-ingestion-databricks), 2026-11-12. Retrieved 2026-12-02.
[^dbx-unity]: Databricks, ["What is Unity Catalog?"](https://docs.databricks.com/aws/en/data-governance/unity-catalog/), "The Unity Catalog object model", Databricks on AWS documentation. Retrieved 2026-12-02.
[^dbx-mercedes]: Databricks, ["Revolutionizing Car Measurement Data Storage and Analysis: Mercedes-Benz's Petabyte-Scale Solution on the Databricks Intelligence Platform"](https://databricks.com/blog/revolutionizing-car-measurement-data-storage-and-analysis-mercedes-benzs-petabyte-scale), 2025-09-30. Retrieved 2026-12-02.
[^dbx-delta]: Databricks, ["Best practices: Delta Lake"](https://docs.databricks.com/aws/en/delta/best-practices), Databricks on AWS documentation. Retrieved 2026-12-02.
[^dbx-triggers]: Databricks, ["Configure Structured Streaming trigger intervals"](https://docs.databricks.com/aws/en/structured-streaming/triggers), Databricks on AWS documentation. Retrieved 2026-12-02.
[^dbx-rtm]: N. Nair and G. Goicochea, ["Announcing General Availability of Real-Time Mode for Apache Spark Structured Streaming on Databricks"](https://www.databricks.com/blog/announcing-general-availability-real-time-mode-apache-spark-structured-streaming-databricks), Databricks, 2026-03-19. Retrieved 2026-12-02.
[^dbx-rtm-ref]: Databricks, ["Real-time mode reference"](https://docs.databricks.com/aws/en/structured-streaming/real-time/reference), Databricks on AWS documentation, table of supported sources and sinks. Retrieved 2026-12-02.
[^dbx-zerobus]: Databricks, ["Zerobus Ingest overview"](https://docs.databricks.com/aws/en/ingestion/zerobus-overview), Databricks on AWS documentation. Retrieved 2026-12-02.
[^dbx-volumes]: Databricks, ["What are Unity Catalog volumes?"](https://docs.databricks.com/aws/en/volumes/), Databricks on AWS documentation. Retrieved 2026-12-02.
[^dbx-binary]: Databricks, ["Read binary files"](https://docs.databricks.com/aws/en/query/formats/binary), Databricks on AWS documentation. Retrieved 2026-12-02.
[^nominal-data-model]: Nominal, ["Data model core concepts"](https://docs.nominal.io/platform/data-model/). Retrieved 2026-12-02.
[^nominal-series-c]: Nominal, ["Nominal raises $240M at a $3B valuation to build the intelligence platform for hardware engineering"](https://nominal.io/blog/series-c-news), 2026-11-09. Retrieved 2026-12-02.
[^yahoo-series-c]: J. Bort, ["AI hardware startup Nominal triples valuation to $3B in 8 months"](https://finance.yahoo.com/technology/ai/articles/ai-hardware-startup-nominal-triples-192146394.html), *Yahoo Finance*, 2026-11-09. Retrieved 2026-12-02.
[^lsvp]: G. Chahal, ["Investing in Nominal: The Continuous Test Stack for Physical Systems"](https://lsvp.com/stories/investing-in-nominal-the-continuous-test-stack-for-physical-systems/), Lightspeed Venture Partners, 2025-06-12. Retrieved 2026-12-02.
[^nominal-data-model-overview]: Nominal, ["Data model fundamentals"](https://docs.nominal.io/platform/data-model/overview/), "Applying the data model". Retrieved 2026-12-02.
[^nominal-fleet]: Nominal, ["Two engineers from SpaceX and Impulse Space on scaling a satellite fleet"](https://nominal.io/blog/satellite-fleet-operations). Retrieved 2026-12-02.
[^nominal-matlab-quickstart]: Nominal, ["Quickstart"](https://docs.nominal.io/matlab/quickstart/), Nominal for MATLAB. Retrieved 2026-12-02.
[^nominal-matlab-data-in]: Nominal, ["Getting data in"](https://docs.nominal.io/matlab/guides/data-in/), Nominal for MATLAB. Retrieved 2026-12-02.
[^nominal-matlab-cheatsheet]: Nominal, ["Cheat sheet"](https://docs.nominal.io/matlab/guides/cheatsheet/), Nominal for MATLAB. Retrieved 2026-12-02.
[^nominal-matlab-streaming]: Nominal, ["Streaming"](https://docs.nominal.io/matlab/guides/streaming/), Nominal for MATLAB. Retrieved 2026-12-02.
[^nominal-matlab-data-out]: Nominal, ["Getting data out"](https://docs.nominal.io/matlab/guides/data-out/), Nominal for MATLAB. Retrieved 2026-12-02.
[^nominal-file-ingestion]: Nominal, ["Direct File Ingestion"](https://docs.nominal.io/file-ingestion/). Retrieved 2026-12-02.
[^nominal-extractors]: Nominal, ["File extractors"](https://docs.nominal.io/extractors/). Retrieved 2026-12-02.
[^nominal-workbooks]: Nominal, ["Workbooks"](https://docs.nominal.io/platform/workbooks/), "Live workbooks". Retrieved 2026-12-02.
[^nominal-live]: S. Yu, ["Live-testing critical systems at scale"](https://nominal.io/blog/live-testing-critical-systems-at-scale), Nominal, 2025-10-21. Retrieved 2026-12-02.
[^nominal-arch]: J. Hoch, ["Architecture is the advantage"](https://nominal.io/blog/architecture-is-the-advantage), Nominal, 2025-06-10. Retrieved 2026-12-02.
[^nominal-simulink-block]: Nominal, ["Nominal for Simulink"](https://docs.nominal.io/simulink/). Retrieved 2026-12-02.
[^nominal-simulink]: Nominal, ["Run a campaign of simulations"](https://docs.nominal.io/simulink/guides/campaigns/), Nominal for Simulink. Retrieved 2026-12-02.
[^nominal-video]: Nominal, ["Video"](https://docs.nominal.io/file-ingestion/video/). Retrieved 2026-12-02.
[^nominal-stack]: Nominal, ["The Nominal stack"](https://docs.nominal.io/platform/stack/). Retrieved 2026-12-02.
[^nominal-jama]: Nominal, ["Nominal checks from Jama"](https://docs.nominal.io/jama/). Retrieved 2026-12-02.
[^nominal-security]: Nominal, ["Security"](https://nominal.io/security). Retrieved 2026-12-02.
[^nominal-launch]: Nominal, "The Hardware Intelligence Platform", launch video, on [nominal.io](https://nominal.io).
[^snowflake-formats]: Snowflake, ["Preparing to load data"](https://docs.snowflake.com/en/user-guide/data-load-prepare), "Supported file formats", Snowflake documentation. Retrieved 2026-12-09.
[^snowflake-unstructured]: Snowflake, ["Introduction to unstructured data"](https://docs.snowflake.com/en/user-guide/unstructured-intro), Snowflake documentation. Retrieved 2026-12-09.
