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

With that, "last Tuesday's hot fire on engine 4" is a search, not a question for a colleague. [Data provenance](data-provenance.md) covers the rest of a run's {gloss}`provenance`.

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

This example uses `auto.fsae_endurance_laps`, from this site's [sample data](../reference/sample-data/index.md): three consecutive laps of a Formula SAE car in an endurance event, recorded by the car's data logger at 100 Hz.[^fsae-data] It loads four of the channels into SQLite, an SQL database in Python's standard library, as three tables: the values, a description of each channel, and the runs.

Each lap is a run. The logger's column names end with the unit, as in `GPS_Speed_mph` and `F88_ECT1_°F`, so each column gives a channel name and its unit. The descriptions are this guide's reading of those names.

```{code-cell} ipython3
import sqlite3

import pandas as pd

from learning.data.auto import fsae_endurance_laps

channels = pd.DataFrame(
    [
        ("GPS_Speed", "mph", "Speed, from GPS"),
        ("Front_brake", "psi", "Front brake pressure"),
        ("F88_RPM", "rpm", "Engine speed"),
        ("F88_ECT1", "°F", "Engine coolant temperature"),
    ],
    columns=["channel", "unit", "description"],
)
columns = {f"{c.channel}_{c.unit}": c.channel for c in channels.itertuples()}

telemetry, runs = [], []
for path in fsae_endurance_laps.paths.values():  # one file for each lap
    lap = pd.read_csv(path, usecols=["iso_8601", *columns]).rename(columns=columns)
    runs.append(
        {
            "run": f"lap {path.stem.rpartition('_')[2]}",
            "event": "2016 Michigan endurance",
            "start": lap["iso_8601"].iloc[0],
            "end": lap["iso_8601"].iloc[-1],
        }
    )
    # One row for each value: when, which channel, and the value
    telemetry.append(
        lap.melt(id_vars="iso_8601", var_name="channel", value_name="value")
    )
telemetry = pd.concat(telemetry).rename(columns={"iso_8601": "time"})
runs = pd.DataFrame(runs)

db = sqlite3.connect(":memory:")
telemetry.to_sql("telemetry", db, index=False)
channels.to_sql("channels", db, index=False)
runs.to_sql("runs", db, index=False)
print(f"{len(telemetry):,} values, {len(channels)} channels, {len(runs)} runs")
```

An engineer who has never seen this data can start by asking what's in it:

```{code-cell} ipython3
pd.read_sql("SELECT * FROM runs", db)
```

```{code-cell} ipython3
pd.read_sql("SELECT * FROM channels", db)
```

Then one query answers a question about every run in an event: the highest and the mean speed and coolant temperature of each lap. The runs table supplies the time ranges, and the channels table supplies the units, so the query names no file and assumes no unit:

```{code-cell} ipython3
query = """
SELECT r.run, t.channel, c.unit,
       ROUND(MAX(t.value), 1) AS highest,
       ROUND(AVG(t.value), 1) AS mean
FROM runs AS r
JOIN telemetry AS t ON t.time BETWEEN r.start AND r."end"
JOIN channels AS c ON c.channel = t.channel
WHERE r.event = '2016 Michigan endurance'
  AND t.channel IN ('GPS_Speed', 'F88_ECT1')
GROUP BY r.run, t.channel
ORDER BY t.channel, r.run
"""
pd.read_sql(query, db)
```

Nothing in the query depends on knowing how the data was stored. The three things a ticket usually supplies are in the tables: which data belongs to a test, what the channels are called, and what units they're in.

## Where this fits in Nominal

In Nominal, each channel has a data type, and can have a unit and a description, and runs carry labels and properties.[^nominal-data-model] You can search runs by label and property.[^nominal-search-runs] Nominal's SQL interface reads stored test and telemetry data with read-only `SELECT` statements, sent over HTTP or from a Postgres client, with datasets, assets, runs and events as the tables.[^nominal-sql]

- [Data model core concepts](https://docs.nominal.io/platform/data-model/), on channels, runs, labels and properties.
- [SQL REST API quickstart](https://docs.nominal.io/sql-guides/quickstart/), for a first query from code.
- [Python client quickstart](https://docs.nominal.io/python/guides/quickstart/), for reading data in Python.
- [Intro to Nominal MCP](https://docs.nominal.io/quickstart/mcp/), for connecting an AI agent to Nominal.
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
[^nominal-data-model]: Nominal, ["Data model core concepts"](https://docs.nominal.io/platform/data-model/). Retrieved 2026-12-03.
[^nominal-search-runs]: Nominal, ["Finding runs by label or property"](https://docs.nominal.io/quickstart/quick/quick-search-runs/). Retrieved 2026-12-03.
[^nominal-sql]: Nominal, ["SQL interface"](https://docs.nominal.io/sql-guides/). Retrieved 2026-12-03.
[^fsae-data]: Nominal, ["UCONN_FSAE_2016_Endurance"](https://huggingface.co/datasets/nominal-io/UCONN_FSAE_2016_Endurance), Hugging Face dataset. Data from the University of Connecticut's 2016 Formula SAE car at FSAE Michigan, recorded on an AIM data logger. MIT license. Retrieved 2026-12-04.
