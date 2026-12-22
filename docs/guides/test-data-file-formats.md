---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# Test data file formats

{.lead}
CSV, NI TDMS, HDF5, Apache Parquet and MCAP all store test and telemetry data, but each was designed for a different job. This guide compares what each one keeps, what it costs to write and read, and what you give up by choosing it.

This guide is for engineers who choose how a test stand, a vehicle or a lab bench writes its data. It assumes you've read [Engineering data and warehousing](engineering-data.md#file-formats), which introduces the formats.

{download}`Download this page as a notebook <test-data-file-formats.md>` to run its code in JupyterLab. [Running the notebooks](notebooks/running.md) explains how to set it up.

## Five questions to ask of a format

A format answers five questions, and no format answers all of them the way every user wants:

1. **Layout.** Are values stored by row, by column, or as a hierarchy of arrays?
2. **Self-description.** Does the file carry its own names, types, units and schemas?
3. **Compression.** Can the file compress its values, and in what units?
4. **Writing.** Can a recorder append to the file as data arrives, and what survives a crash?
5. **Tools.** Which programs open the file without a custom reader?

The answers for the five formats:

| Format | Layout | Describes itself with | Written as |
| --- | --- | --- | --- |
| CSV | Text, one record per line[^rfc4180] | An optional header line of field names[^rfc4180] | Lines of text |
| NI TDMS | Binary, a file of groups, each holding channels[^ni-tdms] | Properties on the file, each group and each channel[^ni-tdms] | A stream from the acquisition hardware[^ni-tdms] |
| HDF5 | Binary, groups holding datasets[^hdf5-intro] | Attributes on any object[^hdf5-intro] | Arrays, which can be extended[^hdf5-intro] |
| Apache Parquet | Binary, columns within row groups[^parquet-format] | File metadata, written after the data[^parquet-format] | A whole file, in one pass[^parquet-format] |
| MCAP | Binary, timestamped messages in chunks[^mcap-spec] | Schemas stored alongside the data[^mcap-home] | An append-only log[^mcap-home] |

## CSV

A CSV file is text. Each record is a line, and the first line can be a header of field names.[^rfc4180] The format defines no data types and no units, so a reader has to be told, or guess, what each field holds.

What you get is reach: spreadsheets and nearly every analysis tool read CSV. What you lose is everything a {gloss}`channel` needs besides its values. [Text and binary](engineering-data.md#text-and-binary) covers the cost of storing numbers as text.

## NI TDMS

TDMS is a binary format with three levels: a file, its groups, and each group's channels. Each level can store any number of custom properties.[^ni-tdms] NI describes it as "high-speed-streaming-capable", and reports streaming rates of more than 1.2 GB/s in its own tests of NI-DAQmx logging.[^ni-tdms]

That makes TDMS a natural fit when NI {gloss}`DAQ <data acquisition>` hardware writes the data. LabVIEW, DIAdem and a free Excel add-in read it.[^ni-tdms] A TDMS file also generates a `.tdms_index` file beside it, which speeds up reads and isn't needed to store or share the data.[^ni-tdms] What you lose is the wider tool support of the open formats below.

## HDF5

HDF5 organizes a file like a file system. Groups organize the objects, datasets hold the values, and attributes attach small named metadata to either.[^hdf5-intro] A dataset's storage can be chunked, or chunked and compressed, and a dimension can be unlimited, so the dataset can grow.[^hdf5-intro]

HDF5 suits arrays that aren't a simple table: an image stack, a spectrum per time step, or many channels at different {gloss}`sample rates <sample rate>`. What you lose is a fixed layout. HDF5 files have no fixed layout, so a reader has to know which arrays it needs.[^nominal-hdf5]

## Apache Parquet

Parquet stores a table by column. The table is split into row groups, and each column's values for a row group are stored together. The file metadata, which holds the location of every column chunk, is written after the data, "to allow for single pass writing". A reader starts with that metadata, then reads only the column chunks it needs.[^parquet-format]

That layout makes Parquet a good archive and analysis format. [Rows and columns](engineering-data.md#rows-and-columns) explains why columns compress well and read fast. What you lose is live writing. The metadata comes last, so a reader can't find the columns of a file that's still being written. Parquet also has no field for {gloss}`engineering units`, although a file can carry them as key-value metadata.[^parquet-thrift]

## MCAP

{gloss}`MCAP` is "an open source container file format for multimodal log data", designed for pub/sub and robotics applications.[^mcap-home] Where the formats above store channels of numbers, MCAP stores timestamped messages, in whatever encoding the system already uses, such as Protobuf, DDS (CDR), ROS or JSON.[^mcap-home]

### What's in an MCAP file

An MCAP file is a sequence of records:[^mcap-spec]

- A **Schema** record defines a schema, so the file describes its own messages.
- A **Channel** record defines "an encoded stream of messages on a topic". An MCAP channel is a message stream, not a single measured value.
- A **Message** record holds one timestamped message on a channel.
- A **Chunk** record holds a batch of records, compressed or not.
- **Attachment** records hold auxiliary files, such as calibration data or core dumps.
- **Metadata** records hold key-value pairs of user data.

Each message carries two timestamps, in nanoseconds: the log time, when the message was recorded, and the publish time, when it was published.[^mcap-spec] Keeping both follows the advice in [Telemetry ingestion](telemetry-ingestion.md#from-source-to-store): a value timestamped only on arrival carries the link's delay with it.

```mermaid
flowchart LR
    header["Header"] --> c1["Chunk<br>Schema, Channel<br>and Message records"]
    c1 --> c2["Chunk<br>Message records"]
    c2 --> att["Attachment and<br>Metadata records"]
    att --> summary["Summary section<br>Chunk indexes<br>(optional)"]
    summary --> footer["Footer"]
```

### What MCAP is designed for

MCAP is designed for recording. It "uses a row-oriented, append-only design to minimize disk I/O and reduce the risk of data corruption during unclean shutdowns".[^mcap-home] Chunks can be compressed with LZ4 or Zstandard.[^mcap-home] An optional index lets a reader look up messages by log time or topic without reading the whole file.[^mcap-spec]

It's the default log format in ROS 2, and has reader and writer libraries in C++, Go, Python, Rust, Swift and TypeScript.[^mcap-home]

### What you give up

MCAP's design is row-oriented:[^mcap-home] it stores whole messages, in the order they were logged. A column format stores each field's values together instead, which is what lets a reader fetch one column.[^parquet-format] So MCAP suits recording and replay, and a column format suits analysis across many recordings. You can record in one and convert to the other.

## Choosing by use case

The table is a starting point. The reasons matter more than the choices:

| Use case | Start with | Why | What you give up |
| --- | --- | --- | --- |
| Flight or vehicle logging, with many message types | MCAP | Append-only writing, and schemas stored in the file[^mcap-home] | Reading one field means decoding messages |
| A lab bench with NI DAQ hardware | NI TDMS | The acquisition hardware streams straight to it[^ni-tdms] | Tool support outside NI's software |
| Arrays that aren't a table | HDF5 | Groups, n-dimensional datasets and attributes[^hdf5-intro] | A layout every reader already knows |
| Long archives and analysis across runs | Apache Parquet | A reader fetches only the columns it needs[^parquet-format] | Reading a file while it's being written |
| A small table for a spreadsheet | CSV | Every tool opens it | Types, units and precision |

Two formats are often better than one. Record in the format that suits the recorder, then convert to the format that suits the analysis, and keep the original.

## Worked example: three laps, three files

The Python environment for these guides includes libraries for CSV, Parquet and HDF5, so the example compares those three. It doesn't write TDMS or MCAP files.

The dataset is `auto.fsae_endurance_laps`, from this site's [sample data](../reference/sample-data/index.md): three consecutive laps of a Formula SAE car in an endurance event, recorded by the car's data logger at 100 Hz.[^fsae-data] Each lap is a CSV file of 73 channels, with the unit at the end of each column name, as in `Front_brake_psi`.

```{code-cell} ipython3
import tempfile
import timeit
from pathlib import Path

import h5py
import pandas as pd
import pyarrow.parquet as pq

from learning.data.auto import fsae_endurance_laps

# The three files download on first use. Join the laps into one recording
df = pd.concat(
    pd.read_csv(path, index_col="iso_8601", parse_dates=True)
    for path in fsae_endurance_laps.paths.values()
)
print(f"{df.shape[0]:,} rows, {df.shape[1]} channels, {df.index[-1] - df.index[0]}")
```

Write the same table three ways. The HDF5 file gets a dataset of timestamps and one dataset per channel, with the channel's unit as an attribute:

```{code-cell} ipython3
folder = Path(tempfile.mkdtemp())  # not in the working folder

df.to_csv(folder / "laps.csv")
df.to_parquet(folder / "laps.parquet")
with h5py.File(folder / "laps.h5", "w") as h5:
    h5["timestamp"] = df.index.asi8  # nanoseconds since 1970-01-01T00:00:00Z
    for column in df:
        name, _, unit = column.rpartition(
            "_"
        )  # "Front_brake_psi" is Front_brake, in psi
        h5[name] = df[column].to_numpy()
        h5[name].attrs["units"] = unit
    print(f"Front_brake is in {h5['Front_brake'].attrs['units']}")
```

Then read one channel back from each file, and time it. Each time is the fastest of 20 reads:

```{code-cell} ipython3
def read_csv():
    return pd.read_csv(folder / "laps.csv", usecols=["Front_brake_psi"])


def read_parquet():
    return pq.read_table(folder / "laps.parquet", columns=["Front_brake_psi"])


def read_hdf5():
    with h5py.File(folder / "laps.h5") as h5:
        return h5["Front_brake"][:]


readers = {
    "laps.csv": read_csv,
    "laps.parquet": read_parquet,
    "laps.h5": read_hdf5,
}
pd.DataFrame(
    {
        "Size (MB)": {f: (folder / f).stat().st_size / 1e6 for f in readers},
        "Read one channel (ms)": {
            f: min(timeit.repeat(read, number=1, repeat=20)) * 1e3
            for f, read in readers.items()
        },
    }
).round(1)
```

The CSV reader has to parse every line to find one column. The Parquet and HDF5 readers go to that channel's values.

What the numbers show is the direction of each difference, on one recording of about four minutes. They don't show how the formats behave at scale, where a recording can be hours long and far wider. The times also depend on the computer, the library versions and the options used. This HDF5 file is uncompressed, for example, and Parquet compresses by default. Measure with your own data before you choose on speed.

## Where this fits in Nominal

Nominal's launch video describes it as "The Hardware Intelligence Platform. Powered by a purpose-built lakehouse for engineering data."[^nominal-launch] Nominal's docs show how to upload NI TDMS, MCAP, HDF5, Parquet, CSV, Avro, PX4 ULog, ArduPilot DataFlash and MAVLink files, and video, to a dataset.[^nominal-file-ingestion] For MCAP, Nominal reads topics whose messages are encoded as protobuf, ROS 1, ROS 2 (CDR) or JSON.[^nominal-mcap] A TDMS channel becomes a channel named `<group>.<channel>`.[^nominal-tdms]

- [Direct file ingestion](https://docs.nominal.io/file-ingestion/), for the list of formats.
- [MCAP](https://docs.nominal.io/file-ingestion/mcap/), on choosing which topics to convert.
- [HDF5](https://docs.nominal.io/file-ingestion/hdf5/), on reading the arrays you need and uploading them.
- [TDMS](https://docs.nominal.io/file-ingestion/tdms/), on groups, channels and timing.
- [CSV and Parquet](https://docs.nominal.io/file-ingestion/csv-parquet/), on the timestamp column.
- [nominal.io](https://nominal.io), the product site.

## Further reading

- MCAP, [Specification](https://mcap.dev/spec), for every record type.
- NI, [NI TDMS File Format](https://www.ni.com/en/support/documentation/supplemental/06/the-ni-tdms-file-format.html), on TDMS and its properties.
- The HDF Group, [Introduction to HDF5](https://support.hdfgroup.org/documentation/hdf5/latest/_intro_h_d_f5.html), on groups, datasets and attributes.
- Apache Parquet, [File Format](https://parquet.apache.org/docs/file-format/), on row groups and file metadata.

## Related guides

- [Engineering data and warehousing](engineering-data.md), on where files go once they're written.
- [Time-series data](time-series-data.md), on lining up channels that don't share timestamps.
- [Telemetry ingestion](telemetry-ingestion.md), on sending values to a store as they're measured.

## References

[^rfc4180]: Y. Shafranovich, ["Common Format and MIME Type for Comma-Separated Values (CSV) Files"](https://www.rfc-editor.org/rfc/rfc4180), RFC 4180, IETF, October 2005. Retrieved 2026-12-03.
[^ni-tdms]: NI, ["NI TDMS File Format"](https://www.ni.com/en/support/documentation/supplemental/06/the-ni-tdms-file-format.html), updated 2026-03-11. Retrieved 2026-12-03.
[^hdf5-intro]: The HDF Group, ["Introduction to HDF5"](https://support.hdfgroup.org/documentation/hdf5/latest/_intro_h_d_f5.html), HDF5 documentation. Retrieved 2026-12-03.
[^parquet-format]: Apache Parquet, ["File Format"](https://parquet.apache.org/docs/file-format/), Parquet documentation. Retrieved 2026-12-03.
[^parquet-thrift]: Apache Parquet, `ColumnMetaData` and `FileMetaData` in [parquet.thrift](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift), parquet-format. Retrieved 2026-12-03.
[^mcap-home]: MCAP, ["MCAP"](https://mcap.dev/), home page. Retrieved 2026-12-03.
[^mcap-spec]: MCAP, ["Specification"](https://mcap.dev/spec). Retrieved 2026-12-03.
[^nominal-file-ingestion]: Nominal, ["Direct File Ingestion"](https://docs.nominal.io/file-ingestion/). Retrieved 2026-12-03.
[^nominal-mcap]: Nominal, ["MCAP"](https://docs.nominal.io/file-ingestion/mcap/). Retrieved 2026-12-03.
[^nominal-hdf5]: Nominal, ["HDF5"](https://docs.nominal.io/file-ingestion/hdf5/). Retrieved 2026-12-03.
[^nominal-tdms]: Nominal, ["TDMS"](https://docs.nominal.io/file-ingestion/tdms/). Retrieved 2026-12-03.
[^fsae-data]: Nominal, ["UCONN_FSAE_2016_Endurance"](https://huggingface.co/datasets/nominal-io/UCONN_FSAE_2016_Endurance), Hugging Face dataset. Data from the University of Connecticut's 2016 Formula SAE car at FSAE Michigan, recorded on an AIM data logger. MIT license. Retrieved 2026-12-04.
[^nominal-launch]: Nominal, "The Hardware Intelligence Platform", launch video, on [nominal.io](https://nominal.io).
