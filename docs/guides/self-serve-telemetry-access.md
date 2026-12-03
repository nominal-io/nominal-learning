---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# Self-serve telemetry access

{.lead}
Test engineers can query raw telemetry themselves when the data is findable, described and reachable through an interface they already know. This guide covers why requests for data turn into tickets, and what has to be true of the data before they stop.

This guide is for test engineers who wait on someone else for their data, and for the data teams who answer those requests. It builds on [Finding data later](engineering-data.md#finding-data-later) in Engineering data and warehousing.

{download}`Download this page as a notebook <self-serve-telemetry-access.md>` to run its code in JupyterLab. [Running the notebooks](notebooks/running.md) explains how to set it up.

## Why requests become tickets

Waiting on someone else for data is a known problem beyond hardware. A survey quoted in the lakehouse paper found that 62% of analysts "report waiting on engineering resources numerous times per month".[^lakehouse] A request for telemetry becomes a ticket when the person who needs the data lacks one of three things:

- **Access.** The data sits in a system the engineer has no account for, or on a test stand's disk.
- **Knowledge of the layout.** The engineer doesn't know which file or table holds the test, what a {gloss}`channel` is called, or what unit it's in.
- **Tooling.** Reading the data takes a format library, a database driver or a script that only one team maintains.

Each ticket is then an act of translation. Someone who knows the storage turns "the chamber pressure from last Tuesday's hot fire" into paths, table names and column names. Self-serve access means the engineer can make that translation alone.

## What makes data self-serve

The FAIR principles, written for scientific data, describe data that people and machines can find and reuse without asking its author.[^fair] They map onto four properties of telemetry.

### Consistent names and units

An engineer can only ask for a channel they can name. Name each channel by where it comes from and what it measures, and store its {gloss}`engineering units` and a description with it. FAIR asks that data be "richly described with a plurality of accurate and relevant attributes".[^fair]

Names have to mean the same thing across units and tests. If `chamber_pressure` is in psig on one stand and kPa on another, every query needs the person who knows which is which.

### Searchable runs and properties

Engineers think in tests, not in files. Mark each test as a {gloss}`run`, and give it properties, such as the unit's serial number, the campaign and the configuration. FAIR asks that data and metadata be "registered or indexed in a searchable resource", and that each have a "globally unique and persistent identifier".[^fair]

With that, "last Tuesday's hot fire on engine 4" is a search, not a question for a colleague. [Data provenance](data-provenance.md) covers what else to record with a run.

One caution about the word tag. In SCADA and historian software, a tag is a channel. In Nominal, a {gloss}`tag` is a key-value pair on data points. Say which you mean when you write a naming convention.

### A query interface people already know

The interface matters as much as the data. FAIR asks that data be "retrievable by their identifier using a standardized communications protocol".[^fair] For engineers, that usually means one of:

- **SQL**, which analysts and many engineers already write.
- **A client library** in the language the team analyzes in, such as Python or MATLAB.
- **A web interface** for browsing and plotting, with no code.

Whichever you offer, it should return values with their timestamps, units and run, so the result means something outside the system. [Time-series data](time-series-data.md#aligning-channels) covers what to do when two channels in a result don't share timestamps.

### Permissions and an audit trail

Self-serve doesn't mean open to everyone. FAIR's own wording is that the protocol "allows for an authentication and authorization procedure, where necessary".[^fair] The lakehouse paper describes the same pair of controls for a data lake: its metadata layer can check whether a client may access a table before granting access, and "can reliably log all accesses".[^lakehouse]

Permissions set per project or per program let an engineer reach their own tests' data without a request. The audit trail answers who read or exported what.

## A checklist

Data is self-serve when a test engineer can answer yes to each of these, without help:

1. Can I find a test by its date, unit or campaign?
2. Can I list the channels a test recorded, with their units?
3. Can I tell what each channel measures from its name and description?
4. Can I query the values with a tool I already use?
5. Do the values come back with timestamps and units?
6. Do I have access to my program's data without asking each time?
7. Is there a record of who read or exported the data?

Each no is where a ticket comes from.

## Worked example: a query with no ticket

This example uses `aero.flight_dc`, a simulated two-minute flight from this site's [sample data](../reference/sample-data/index.md). It loads the flight into SQLite, an SQL database in Python's standard library, as three tables: the values, a description of each channel, and the runs.

The runs are made up for the example: the flight is split into three 40 s segments, each with a name and a made-up campaign property.

```{code-cell} ipython3
import sqlite3

import pandas as pd

from learning.data.aero import flight_dc

flight = flight_dc.df[["altitude", "airspeed", "engine_rpm", "bus_voltage"]]
start = flight.index[0]

# One row for each value: when, which channel, and the value
telemetry = (
    flight.rename_axis("time")
    .reset_index()
    .melt(id_vars="time", var_name="channel", value_name="value")
)
telemetry["seconds"] = (telemetry["time"] - start).dt.total_seconds()

channels = pd.DataFrame(
    [
        ("altitude", "m", "Altitude"),
        ("airspeed", "m/s", "Speed through the air"),
        ("engine_rpm", "RPM", "Engine speed"),
        ("bus_voltage", "V", "Electrical bus voltage"),
    ],
    columns=["channel", "unit", "description"],
)
runs = pd.DataFrame(
    [
        ("segment 1", "demo", 0, 40),
        ("segment 2", "demo", 40, 80),
        ("segment 3", "demo", 80, 120),
    ],
    columns=["run", "campaign", "start_s", "end_s"],
)

db = sqlite3.connect(":memory:")
telemetry[["seconds", "channel", "value"]].to_sql("telemetry", db, index=False)
channels.to_sql("channels", db, index=False)
runs.to_sql("runs", db, index=False)
print(f"{len(telemetry):,} values, {len(channels)} channels, {len(runs)} runs")
```

An engineer who has never seen this data can start by asking what's in it:

```{code-cell} ipython3
pd.read_sql("SELECT channel, unit, description FROM channels", db)
```

Then one query answers a question about every run in a campaign: the highest and the mean altitude and airspeed of each. The runs table supplies the time ranges, and the channels table supplies the units, so the query names no file and assumes no unit:

```{code-cell} ipython3
query = """
SELECT r.run, t.channel, c.unit,
       ROUND(MAX(t.value), 1) AS highest,
       ROUND(AVG(t.value), 1) AS mean
FROM runs AS r
JOIN telemetry AS t ON t.seconds >= r.start_s AND t.seconds < r.end_s
JOIN channels AS c ON c.channel = t.channel
WHERE r.campaign = 'demo' AND t.channel IN ('altitude', 'airspeed')
GROUP BY r.run, t.channel
ORDER BY t.channel, r.run
"""
pd.read_sql(query, db)
```

Nothing in the query depends on knowing how the data was stored. The three things a ticket usually supplies are in the tables: which data belongs to a test, what the channels are called, and what units they're in.

## Where this fits in Nominal

In Nominal, each channel has a data type, and can have a unit and a description, and runs carry labels and properties.[^nominal-data-model] You can search runs by label and property.[^nominal-search-runs] Nominal's SQL interface reads stored test and telemetry data with read-only `SELECT` statements, sent over HTTP or from a Postgres client, with datasets, assets, runs and events as the tables.[^nominal-sql]

- [Data model core concepts](https://dev.nominal.io/platform/data-model/), on channels, runs, labels and properties.
- [SQL REST API quickstart](https://dev.nominal.io/sql-guides/quickstart/), for a first query from code.
- [Python client quickstart](https://dev.nominal.io/python/guides/quickstart/), for reading data in Python.
- [Intro to Nominal MCP](https://dev.nominal.io/quickstart/mcp/), for connecting an AI agent to Nominal.
- [nominal.io](https://nominal.io), the product site.

## Further reading

- M. D. Wilkinson et al., [The FAIR Guiding Principles for scientific data management and stewardship](https://www.nature.com/articles/sdata201618), the principles in full.
- M. Armbrust et al., [Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing and Advanced Analytics](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf), section 3, on governance in a metadata layer.

## Related guides

- [Engineering data and warehousing](engineering-data.md), on storing names, units and context with the data.
- [Data provenance](data-provenance.md), on recording where data came from.
- [Time-series data](time-series-data.md), on aligning the channels a query returns.

## References

[^lakehouse]: M. Armbrust, A. Ghodsi, R. Xin and M. Zaharia, ["Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing and Advanced Analytics"](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf), CIDR 2021, sections 1 and 3. The survey it quotes is by Dimensional Research and Fivetran. Retrieved 2026-12-03.
[^fair]: M. D. Wilkinson et al., ["The FAIR Guiding Principles for scientific data management and stewardship"](https://www.nature.com/articles/sdata201618), *Scientific Data* 3, 160018, 2016, principles F1, F4, A1, A1.2 and R1. Read in Europe PMC's copy, PMC4792175. Retrieved 2026-12-03.
[^nominal-data-model]: Nominal, ["Data model core concepts"](https://dev.nominal.io/platform/data-model/). Retrieved 2026-12-03.
[^nominal-search-runs]: Nominal, ["Finding runs by label or property"](https://dev.nominal.io/quickstart/quick/quick-search-runs/). Retrieved 2026-12-03.
[^nominal-sql]: Nominal, ["SQL interface"](https://dev.nominal.io/sql-guides/). Retrieved 2026-12-03.
