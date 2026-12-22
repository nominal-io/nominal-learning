---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# What is IRIG 106 Chapter 10?

{.lead}
IRIG 106 Chapter 10 is the standard for the files that flight data recorders write. One file holds everything a recorder captured, such as data buses, video and time, as a series of packets that all start with the same 24-byte header.[^irig-home][^hb-file] This page opens a Chapter 10 file in Python, reads its packets by hand, and decodes what's inside.

Every chart on this page is interactive: hover to read values, click to zoom, and drag the sliders. {download}`Download this page as a notebook <chapter-10.md>` to run its code in JupyterLab. [Running the notebooks](../notebooks/running.md) explains how to set it up.

## Where Chapter 10 comes from

A flight data recorder captures many kinds of data at once, and the people who read the recording aren't always the people who made the recorder. A shared standard lets one program read every recorder's files.

IRIG 106 is that standard. It's "a comprehensive telemetry standard to ensure interoperability in aeronautical telemetry application", written by the Telemetry Group of the Range Commanders Council.[^irig-home] IRIG stands for Inter-Range Instrumentation Group, the name the standard has kept from its history.[^hb-start] Each release is named for its year: IRIG 106-07 is the release of 2007.[^hb-scope]

The standard is a set of numbered chapters. Chapter 10 "defines the interfaces and operational requirements for digital data recording devices".[^hb-scope] Three other chapters come up when you work with its files:[^trmc]

| Chapter | Title |
| --- | --- |
| 9 | Telemetry Attributes Transfer Standard |
| 10 | Digital On-board Recorder Standard |
| 11 | Recorder Data Packet Format Standard |

People say "Chapter 10 file" for the file a recorder writes, and so does this page. Software libraries describe the same files as "Chapter 10 (now 11)", after the chapter that now holds the packet formats.[^pychapter10]

## Open a file

The file is a sample from the tests of PyChapter10, an open source Python library for these files. Nominal keeps a copy on Hugging Face.[^sample][^pychapter10] It's 1 MB, and it ends partway through a packet.

```{code-cell} ipython3
import re
import struct
import tempfile
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from learning.style import COLORS, set_plotly_style

set_plotly_style()  # plots that suit the page in its light and dark themes
GRID = "rgba(128, 128, 128, 0.35)"

URL = "https://huggingface.co/datasets/nominal-io/chapter10/resolve/main/sample.c10"
path = Path(tempfile.mkdtemp()) / "sample.c10"
urllib.request.urlretrieve(URL, path)

raw = path.read_bytes()
print(f"{len(raw):,} bytes, starting {raw[:24].hex(' ')}")
```

Those first 24 bytes are a packet header. A Chapter 10 file is "a sequential series of data packets", and each packet has "a standard header, a data payload containing one or multiple data messages, and a standard trailer".[^hb-file]

## The packet header

Every packet, whatever it carries, starts with the same ten fields:[^hb-file]

| Bytes | Field | What it holds |
| --- | --- | --- |
| 0 to 1 | Sync pattern | Always `0xEB25`, so a reader can find where a packet begins |
| 2 to 3 | Channel ID | Which of the recorder's inputs the packet came from |
| 4 to 7 | Packet length | The whole packet's size in bytes |
| 8 to 11 | Data length | The size of the payload |
| 12 | Data version | A version number for the payload's format |
| 13 | Sequence number | A counter |
| 14 | Packet flags | Options, such as whether a secondary header follows |
| 15 | Data type | What kind of data the payload holds |
| 16 to 21 | Relative time counter | When the data was recorded, on the recorder's own clock |
| 22 to 23 | Header checksum | A check on the 22 bytes before it |

Numbers that take more than one byte are stored little-endian, with the lowest byte first.[^hb-file] So the sync pattern `0xEB25` is the bytes `25 EB` in the file. Python's `struct` module reads the fields:

```{code-cell} ipython3
FIELDS = [
    # (name, start, length, what it holds)
    ("Sync pattern", 0, 2, "Always 0xEB25"),
    ("Channel ID", 2, 2, "The recorder input the packet came from"),
    ("Packet length", 4, 4, "The whole packet, in bytes"),
    ("Data length", 8, 4, "The payload, in bytes"),
    ("Data version", 12, 1, "A version number for the payload's format"),
    ("Sequence number", 13, 1, "A counter"),
    ("Packet flags", 14, 1, "Options for this packet"),
    ("Data type", 15, 1, "What kind of data the payload holds"),
    ("Relative time counter", 16, 6, "Ticks of the recorder's 10 MHz clock"),
    ("Header checksum", 22, 2, "A check on the 22 bytes before it"),
]


def read_header(data: bytes) -> dict:
    """Return the fields of the 24-byte packet header at the start of some bytes."""
    (
        sync,
        channel,
        packet_length,
        data_length,
        version,
        sequence,
        flags,
        data_type,
    ) = struct.unpack("<HHIIBBBB", data[:16])
    return {
        "Sync pattern": sync,
        "Channel ID": channel,
        "Packet length": packet_length,
        "Data length": data_length,
        "Data version": version,
        "Sequence number": sequence,
        "Packet flags": flags,
        "Data type": data_type,
        "Relative time counter": int.from_bytes(data[16:22], "little"),
        "Header checksum": int.from_bytes(data[22:24], "little"),
    }


header = read_header(raw)
for name, value in header.items():
    print(f"{name:22} {value:>13,}  0x{value:X}")
```

The first packet is 6,680 bytes long, from channel 0, with data type 1. The checksum lets a reader confirm that it has found a real header, and not two bytes of data that happen to be `25 EB`. This cell adds up the header's first eleven 16-bit numbers. The low 16 bits of the total match the stored checksum:

```{code-cell} ipython3
total = sum(struct.unpack("<11H", raw[:22])) & 0xFFFF
print(f"Sum of the first 22 bytes, as 16-bit numbers: 0x{total:04X}")
print(
    f"Header checksum:                              0x{header['Header checksum']:04X}"
)
```

### Walk the file

The packet length says where the next packet starts. That's all a reader needs to step through a file without understanding any payload:

```{code-cell} ipython3
rows = []
offset = 0
while offset + 24 <= len(raw):
    fields = read_header(raw[offset:])
    if fields["Sync pattern"] != 0xEB25:
        raise ValueError(f"No sync pattern at byte {offset}")
    if offset + fields["Packet length"] > len(raw):
        break  # the sample is cut off partway through its last packet
    rows.append({"Offset": offset, **fields})
    offset += fields["Packet length"]

packets = pd.DataFrame(rows)
print(f"{len(packets)} whole packets, on {packets['Channel ID'].nunique()} channels")
packets.head(8)
```

Drag the slider to compare the headers of five packets, and hover on any byte to read its field. The layout never changes. Only the values do:

```{code-cell} ipython3
:tags: [hide-input]

def add_slider(fig, labels, titles, per_step=1):
    """Add a slider that shows `per_step` traces for each step."""
    steps = []
    for k, (label, title) in enumerate(zip(labels, titles, strict=True)):
        visible = [
            k * per_step <= i < (k + 1) * per_step for i in range(len(fig.data))
        ]
        steps.append(
            dict(
                label=label,
                method="update",
                args=[{"visible": visible}, {"title.text": title}],
            )
        )
        if k == 0:
            for trace, shown in zip(fig.data, visible, strict=True):
                trace.visible = shown
            fig.update_layout(title=dict(text=title, font=dict(size=14)))
    fig.update_layout(
        sliders=[
            dict(
                steps=steps,
                active=0,
                x=0.08,
                len=0.84,
                pad=dict(t=45),
                currentvalue=dict(visible=False),
                bgcolor="rgba(128, 128, 128, 0.25)",
                bordercolor=GRID,
                tickcolor=GRID,
            )
        ],
        height=fig.layout.height + 70,
    )


def header_map(fig, data: bytes, width=12):
    """Add a header to a figure as a grid of bytes, one colour for each field."""
    values = read_header(data)
    z = np.zeros((24 // width, width))
    text = np.empty_like(z, dtype=object)
    hover = np.empty_like(z, dtype=object)
    for k, (name, start, length, note) in enumerate(FIELDS):
        for i in range(start, start + length):
            z[i // width, i % width] = k
            text[i // width, i % width] = f"{data[i]:02X}"
            hover[i // width, i % width] = (
                f"Byte {i}: 0x{data[i]:02X}<br><b>{name}</b> = {values[name]:,}<br>{note}"
            )
    fig.add_heatmap(
        z=z,
        text=text,
        customdata=hover,
        texttemplate="%{text}",
        hovertemplate="%{customdata}<extra></extra>",
        colorscale=[
            [i / (len(COLORS) - 1), color] for i, color in enumerate(COLORS)
        ],
        zmin=0,
        zmax=len(COLORS) - 1,
        showscale=False,
        xgap=3,
        ygap=3,
        textfont=dict(color="#111111", family="monospace"),
    )


# The first packet of each data type in the file
firsts = packets.drop_duplicates("Data type").head(5)
fig = go.Figure()
for offset in firsts["Offset"]:
    header_map(fig, raw[offset : offset + 24])
fig.update_layout(
    height=200,
    hovermode="closest",
    xaxis=dict(visible=False),
    yaxis=dict(visible=False, autorange="reversed", scaleanchor="x"),
    margin=dict(l=10, r=10),
)
add_slider(
    fig,
    [f"Type 0x{t:02X}" for t in firsts["Data type"]],
    [
        f"Packet at byte {row['Offset']:,}: channel {row['Channel ID']}, data type 0x{row['Data type']:02X},"
        f" {row['Packet length']:,} bytes"
        for _, row in firsts.iterrows()
    ],
)
fig
```

## What the recorder captured

The data type says how to read a payload. Each kind of input has its own number. These are the ones in this file, with names from PyChapter10's list:[^pychapter10]

```{code-cell} ipython3
DATA_TYPES = {
    0x00: "Computer-generated, format 0",
    0x01: "Computer-generated, format 1 (setup record)",
    0x11: "Time",
    0x19: "MIL-STD-1553",
    0x30: "Message",
    0x38: "ARINC 429",
    0x40: "Video",
}
packets["Kind"] = packets["Data type"].map(DATA_TYPES)
summary = packets.groupby("Kind").agg(
    packets=("Offset", "size"),
    channels=("Channel ID", "nunique"),
    bytes=("Packet length", "sum"),
)
summary.sort_values("bytes", ascending=False)
```

Other files hold other types. The standard has numbers for PCM, analog and discrete signals, serial ports, Ethernet and more.[^pychapter10] Three of the names in this file need a word:

- **MIL-STD-1553** is a United States military standard for a data bus. Its messages are made of 16-bit words.[^wiki-1553]
- **ARINC 429** is "the predominant avionics data bus used on most higher-end commercial and transport aircraft". Its data words are 32 bits long.[^wiki-429]
- **Computer-generated** packets hold data that the recorder made itself, not data from an input.[^hb-file]

### The setup record

The channel IDs are only numbers so far. The names are in the file's first packet. The standard requires a file to start with a setup record in the format of Chapter 9, the Telemetry Attributes Transfer Standard, or TMATS.[^hb-file][^hb-setup] It's text. Each attribute "has the form: CODE:DATA;".[^hb-setup]

The payload starts with a 4-byte word that's specific to the data type, and the text follows it:[^hb-file]

```{code-cell} ipython3
first = packets.iloc[0]
body = raw[first["Offset"] + 24 : first["Offset"] + 24 + first["Data length"]]
tmats = body[4:].decode("ascii", errors="replace")
print(tmats[:330])
```

A regular expression turns the text into a dictionary. The attributes that start with `R-1` describe the recorder's channels. For channel number `n`, `R-1\TK1-n` is the channel ID that its packets carry.[^hb-file] In this file, `R-1\DSI-n` holds a name for the channel and `R-1\CDT-n` holds its kind of input:

```{code-cell} ipython3
attributes = dict(re.findall(r"([^:;\r\n]+):([^;]*);", tmats))
print(f"{len(attributes)} attributes")

count = int(attributes[r"R-1\N"])
channels = pd.DataFrame(
    {
        "Channel ID": [
            int(attributes[rf"R-1\TK1-{n}"]) for n in range(1, count + 1)
        ],
        "Name": [attributes[rf"R-1\DSI-{n}"] for n in range(1, count + 1)],
        "Input": [attributes[rf"R-1\CDT-{n}"] for n in range(1, count + 1)],
    }
)
names = dict(zip(channels["Channel ID"], channels["Name"], strict=True))
names[0] = "Recorder"  # in this file, channel 0 has the computer-generated packets
packets["Channel"] = packets["Channel ID"].map(names)
channels.groupby("Input")["Name"].agg(
    channels="count", first_names=lambda names: ", ".join(names[:3])
)
```

### Where the bytes go

With names for the channels, the packet table shows what fills the file. Click a block to zoom in, and click the bar at the top to zoom out:

```{code-cell} ipython3
:tags: [hide-input]

by_channel = packets.groupby(["Kind", "Channel"], as_index=False)[
    "Packet length"
].sum()
by_kind = by_channel.groupby("Kind", as_index=False)["Packet length"].sum()

fig = go.Figure(
    go.Treemap(
        ids=[
            "file",
            *by_kind["Kind"],
            *(by_channel["Kind"] + "/" + by_channel["Channel"]),
        ],
        labels=["sample.c10", *by_kind["Kind"], *by_channel["Channel"]],
        parents=["", *["file"] * len(by_kind), *by_channel["Kind"]],
        values=[
            packets["Packet length"].sum(),
            *by_kind["Packet length"],
            *by_channel["Packet length"],
        ],
        branchvalues="total",
        texttemplate="%{label}<br>%{value:,} bytes",
        hovertemplate="%{label}<br>%{value:,} bytes<br>%{percentRoot:.1%} of the file<extra></extra>",
    )
)
fig.update_layout(
    height=420, margin=dict(l=10, r=10, t=10, b=10), treemapcolorway=COLORS
)
fig
```

Video takes most of this file. A program that wants only the bus data still steps through all of it, one packet length at a time.

## Time

Every packet needs a time that can be compared with every other packet's. Chapter 10 uses one counter for that: "a 48-bit Relative Time Counter (RTC) as the basis for all packet and message time stamps". It counts at 10 MHz, so one tick is 100 nanoseconds.[^hb-file]

The counter says how far apart two packets are. It doesn't say what time it was. Time packets make that link. They "are used to record input time signals", and each one has a clock time with the counter's value at that moment.[^hb-time][^hb-file] To get the time of any other packet, take the difference of the two counters:

```{code-cell} ipython3
from chapter10 import C10

time_packet = next(packet for packet in C10(str(path)) if packet.data_type == 0x11)
clock = (
    time_packet.time
)  # PyChapter10 decodes the clock time; the packet holds the day of the year
print(
    f"Time packet: day {clock:%j}, {clock:%H:%M:%S}, at counter {time_packet.rtc:,}"
)

TICK = 100e-9  # seconds
packets["Seconds"] = (packets["Relative time counter"] - time_packet.rtc) * TICK
print(f"The latest packet is {packets['Seconds'].max() * 1000:.1f} ms later")
```

This chart puts every packet at its time. The size of a dot is the packet's size. Hover to read one, and click a name in the legend to hide that kind:

```{code-cell} ipython3
:tags: [hide-input]

fig = go.Figure()
for kind, group in packets[packets["Channel ID"] > 0].groupby("Kind"):
    fig.add_scatter(
        x=group["Seconds"] * 1000,
        y=group["Channel"],
        mode="markers",
        name=kind,
        marker=dict(size=4 + np.sqrt(group["Packet length"]) / 6, opacity=0.8),
        customdata=group[["Packet length", "Sequence number"]],
        hovertemplate=(
            "%{y}<br>%{x:.1f} ms<br>%{customdata[0]:,} bytes, sequence %{customdata[1]}<extra></extra>"
        ),
    )
fig.update_layout(
    height=520,
    hovermode="closest",
    xaxis_title="Time since the time packet (ms)",
    yaxis=dict(
        categoryorder="array",
        categoryarray=[names[i] for i in sorted(names, reverse=True) if i > 0],
    ),
)
fig
```

The packets in this file aren't in order of time: the first video packets are earlier, by the counter, than the bus packets written before them. Sort by the counter before you compare channels.

## Decode a data bus

The payload of a MIL-STD-1553 packet holds a batch of bus messages. Each message has its own time stamp, on the same counter, and a short header with its length and any errors the recorder saw.[^hb-1553] PyChapter10 reads the packet and hands back the messages:

```{code-cell} ipython3
messages = []
for packet in C10(str(path)):
    if packet.data_type != 0x19:
        continue
    for message in packet:
        words = struct.unpack(f"<{len(message.data) // 2}H", message.data)
        messages.append(
            dict(
                channel=names[packet.channel_id],
                seconds=(message.ipts - time_packet.rtc)
                * TICK,  # ipts is the message's time stamp
                command=words[0],  # the first word is always the command word
                words=len(words),
            )
        )
messages = pd.DataFrame(messages)
print(f"{len(messages)} messages on {messages['channel'].nunique()} buses")
messages.head()
```

The first word of each message is a command word, addressed to a device on the bus called a remote terminal.[^hb-1553] The word's 16 bits are four fields:[^wiki-1553]

- The top 5 bits are the address of the remote terminal.
- The next bit is 1 if the terminal should transmit, and 0 if it should receive.
- The next 5 bits are the subaddress, which says where on the terminal the data goes or comes from.
- The last 5 bits are the number of data words to expect.

Shifting and masking pull the fields out:

```{code-cell} ipython3
command = messages["command"].to_numpy()
messages["terminal"] = command >> 11
messages["transmit"] = (command >> 10) & 1
messages["subaddress"] = (command >> 5) & 0x1F
messages["word_count"] = command & 0x1F
messages[
    [
        "channel",
        "seconds",
        "command",
        "terminal",
        "transmit",
        "subaddress",
        "word_count",
    ]
].head()
```

Drag the slider to see which terminals and subaddresses each bus talked to. Hover on a square for the count:

```{code-cell} ipython3
:tags: [hide-input]

buses = sorted(messages["channel"].unique())
fig = go.Figure()
titles = []
for bus in buses:
    on_bus = messages[messages["channel"] == bus]
    counts = np.zeros((32, 32))
    np.add.at(counts, (on_bus["terminal"], on_bus["subaddress"]), 1)
    fig.add_heatmap(
        z=np.where(counts > 0, counts, np.nan),
        colorscale=[[0, COLORS[3]], [1, COLORS[1]]],
        xgap=1,
        ygap=1,
        colorbar=dict(title="Messages"),
        hovertemplate="Terminal %{y}, subaddress %{x}<br>%{z} messages<extra></extra>",
    )
    titles.append(
        f"{bus}: {len(on_bus)} messages, {on_bus['terminal'].nunique()} remote terminal addresses,"
        f" in {on_bus['seconds'].max() - on_bus['seconds'].min():.2f} s"
    )
fig.update_layout(
    height=440,
    hovermode="closest",
    xaxis=dict(title="Subaddress", range=[-0.5, 31.5], dtick=4),
    yaxis=dict(title="Remote terminal", range=[-0.5, 31.5], dtick=4),
)
add_slider(fig, buses, titles)
fig
```

The words after the command word are status and data words.[^wiki-1553] This page stops at the command word. What each data word means depends on the aircraft, and this file's setup record doesn't say.

## Put Chapter 10 data in Nominal

Once a bus is decoded into columns, it's a table with a time for each row, and it uploads to Nominal like any other. The time packet in this file has a day of the year and no year, so this example counts from an arbitrary start:

```{code-cell} ipython3
start = pd.Timestamp(
    "2026-01-01T12:00:00Z"
)  # stands in for the time packet's clock time
bus = messages[messages["channel"] == buses[0]]
upload = bus[["terminal", "transmit", "subaddress", "word_count"]].set_index(
    pd.Index(start + pd.to_timedelta(bus["seconds"], unit="s"), name="time")
)
upload.head(3)
```

This uploads the table with the [Nominal Python Client](https://docs.nominal.io/python/), and creates a workbook for it. It needs a `default` profile, which [Running the notebooks](../notebooks/running.md) covers:

```python
from nominal.core import NominalClient
from nominal.thirdparty.pandas import upload_dataframe_to_dataset

client = NominalClient.from_profile("default")

# The asset is the aircraft, and each bus is a dataset on it
asset = client.create_asset("Test aircraft 001", labels=["flight-test"])
dataset = asset.get_or_create_dataset("bus_1553_1", name="Test aircraft 001, 1553 bus 1")
upload_dataframe_to_dataset(dataset, upload, "time", "iso_8601")

workbook = asset.create_workbook(title="Test aircraft 001 bus activity")
print(workbook.nominal_url)
```

To do the conversion inside Nominal instead, wrap code like this page's in a file extractor. An extractor runs on each uploaded file and turns a format that Nominal doesn't read natively into time-series data.[^nominal-extractors] With the buses, the video and the events of a flight on one asset, a workbook plots them on one time axis.[^nominal-workbooks]

## Questions

### What is IRIG 106 Chapter 10?

It's the chapter of the IRIG 106 telemetry standard that covers digital flight data recorders. It defines how a recorder operates and the file it writes: a series of packets, each with a 24-byte header that gives its channel, length, data type and time.[^irig-home][^hb-scope][^hb-file]

### What does IRIG stand for?

Inter-Range Instrumentation Group. IRIG 106 is the telemetry standard of the Range Commanders Council, and its Telemetry Group maintains it.[^hb-start][^irig-home]

### What is in a Chapter 10 file?

A setup record that describes the recorder's channels, time packets that tie the recorder's counter to clock time, and data packets from each input. The inputs can be data buses such as MIL-STD-1553 and ARINC 429, PCM and analog signals, Ethernet, and video.[^hb-file][^pychapter10]

### What is TMATS?

TMATS is the Telemetry Attributes Transfer Standard, Chapter 9 of IRIG 106. In a Chapter 10 file it's the setup record in the first packet: text attributes of the form `CODE:DATA;` that describe the recording and its channels.[^hb-setup][^hb-file]

### How is time stored in a Chapter 10 file?

Every packet header carries a 48-bit relative time counter that ticks at 10 MHz, so each tick is 100 nanoseconds. Time packets record a clock time with the counter's value. The time of any other packet is the clock time plus the difference between the counters.[^hb-file][^hb-time]

### What is the difference between Chapter 10 and Chapter 11?

Chapter 10 is the Digital On-board Recorder Standard, and Chapter 11 is the Recorder Data Packet Format Standard. Software that reads the files describes them as "Chapter 10 (now 11)" files.[^trmc][^pychapter10]

### How do you read a Chapter 10 file in Python?

PyChapter10 is an open source, pure Python library for reading and writing these files. `C10(path)` iterates over a file's packets, and iterating over a packet gives its messages.[^pychapter10]

## Further reading

- The [IRIG 106 Chapter 10 Programming Handbook](https://www.irig106.org/wiki/ch10_handbook:start), for each data type's layout, with C structures.
- [irig106.org](https://www.irig106.org/), for the standard's chapters and open source tools.
- [PyChapter10's documentation](https://pychapter10.readthedocs.io/), for the library this page uses.
- [Introduction to MAVLink for beginners](mavlink.md), for the message protocol of small drones.
- [Test data file formats](../test-data-file-formats.md), for CSV, TDMS, HDF5, Parquet and MCAP.

## References

[^irig-home]: irig106.org, ["IRIG 106"](https://www.irig106.org/), home page. Retrieved 2026-12-08.
[^hb-start]: irig106.org wiki, ["IRIG 106-07 Chapter 10 Programming Handbook"](https://www.irig106.org/wiki/ch10_handbook:start), last modified 2014-05-29. Retrieved 2026-12-08.
[^hb-scope]: irig106.org wiki, ["Scope"](https://www.irig106.org/wiki/ch10_handbook:scope), IRIG 106-07 Chapter 10 Programming Handbook, last modified 2014-05-29. Retrieved 2026-12-08.
[^hb-file]: irig106.org wiki, ["Data File Interpretation"](https://www.irig106.org/wiki/ch10_handbook:data_file_interpretation), IRIG 106-07 Chapter 10 Programming Handbook, last modified 2014-07-16. Retrieved 2026-12-08.
[^hb-time]: irig106.org wiki, ["Time Data"](https://www.irig106.org/wiki/ch10_handbook:time_data), IRIG 106-07 Chapter 10 Programming Handbook, last modified 2014-05-29. Retrieved 2026-12-08.
[^hb-setup]: irig106.org wiki, ["Recorder Setup and Configuration"](https://www.irig106.org/wiki/ch10_handbook:recorder_setup_and_configuration), IRIG 106-07 Chapter 10 Programming Handbook, last modified 2014-05-29. Retrieved 2026-12-08.
[^hb-1553]: irig106.org wiki, ["MIL-STD-1553 Data"](https://www.irig106.org/wiki/ch10_handbook:mil-std-1553_data), IRIG 106-07 Chapter 10 Programming Handbook, last modified 2014-05-29. Retrieved 2026-12-08.
[^trmc]: Range Commanders Council, ["106 Telemetry Standards"](https://www.trmc.osd.mil/wiki/display/publicRCC/106+Telemetry+Standards), Test Resource Management Center, last updated 2025-01-31. Retrieved 2026-12-08.
[^pychapter10]: ATAC, [PyChapter10](https://github.com/atac/pychapter10), README and [documentation](https://pychapter10.readthedocs.io/). Retrieved 2026-12-08.
[^sample]: Nominal, ["chapter10"](https://huggingface.co/datasets/nominal-io/chapter10), Hugging Face dataset, BSD-3-Clause license. The files are from PyChapter10's tests. Retrieved 2026-12-08.
[^wiki-1553]: Wikipedia, ["MIL-STD-1553"](https://en.wikipedia.org/wiki/MIL-STD-1553). Retrieved 2026-12-08.
[^wiki-429]: Wikipedia, ["ARINC 429"](https://en.wikipedia.org/wiki/ARINC_429). Retrieved 2026-12-08.
[^nominal-extractors]: Nominal, ["File extractors"](https://docs.nominal.io/extractors/). Retrieved 2026-12-08.
[^nominal-workbooks]: Nominal, ["Workbooks"](https://docs.nominal.io/platform/workbooks/). Retrieved 2026-12-08.
