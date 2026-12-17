---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# Introduction to MAVLink for beginners

{.lead}
MAVLink is the language that most small drones use to talk to the laptop or tablet that controls them. It's "a very lightweight messaging protocol for communicating with drones (and between onboard drone components)".[^mavlink-home] This page builds MAVLink messages in Python, takes them apart byte by byte, and decodes a whole flight.

Every chart on this page is interactive: hover to read values, and drag the sliders. {download}`Download this page as a notebook <mavlink.md>` to run its code in JupyterLab. [Running the notebooks](../notebooks/running.md) explains how to set it up.

## What MAVLink is for

A drone and its ground station are joined by a radio link that is slow and loses data. The drone has to send its attitude, position and battery state many times a second, and the ground station has to send commands that must not be lost. MAVLink is a set of rules for both. It's "a binary telemetry protocol designed for resource-constrained systems and bandwidth-constrained links".[^mavlink-overview]

Lorenz Meier first released MAVLink in early 2009.[^mavlink-home] The PX4 and ArduPilot autopilots and the QGroundControl ground station all use it.[^mavlink-services]

Three ideas cover most of it:

- **A message is a small record of named fields.** `ATTITUDE` holds roll, pitch and yaw. `GLOBAL_POSITION_INT` holds latitude, longitude and altitude.[^mavlink-common]
- **A packet is a message with a wrapper.** The wrapper says who sent the message and which message it is, and ends in a checksum that catches damage on the link.[^mavlink-serialization]
- **A dialect is a list of messages.** Each dialect is an XML file. `common.xml` is "the reference message set that is implemented by most ground control stations and autopilots".[^mavlink-home]

MAVLink sends telemetry as streams that any listener can read, and runs commands and missions as conversations between two systems, with retries.[^mavlink-home][^mavlink-overview]

## Build a message in Python

[Pymavlink](https://github.com/ArduPilot/pymavlink) is the Python library for MAVLink. It has a class for each message of each dialect.[^mavlink-python] This cell builds a `HEARTBEAT`, the message that every MAVLink component sends to say that it exists.[^mavlink-heartbeat]

```{code-cell} ipython3
import io
import struct

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from learning.style import COLORS, set_plotly_style
from plotly.subplots import make_subplots
from pymavlink.dialects.v20 import common as mavlink  # MAVLink 2, the common dialect

set_plotly_style()  # plots that suit the page in its light and dark themes
GRID = "rgba(128, 128, 128, 0.35)"

# A sender: system 1 is the vehicle, and component 1 is its autopilot
vehicle = mavlink.MAVLink(io.BytesIO(), srcSystem=1, srcComponent=1)

heartbeat = vehicle.heartbeat_encode(
    type=mavlink.MAV_TYPE_FIXED_WING,
    autopilot=mavlink.MAV_AUTOPILOT_GENERIC,
    base_mode=mavlink.MAV_MODE_FLAG_SAFETY_ARMED,
    custom_mode=0,
    system_status=mavlink.MAV_STATE_ACTIVE,
)
packet = heartbeat.pack(vehicle)  # the bytes that go on the link

print(heartbeat)
print(f"{len(packet)} bytes: {packet.hex(' ')}")
```

The message has six fields. On the link it's 21 bytes, written above as pairs of hexadecimal digits. The rest of this section finds each field in those bytes.

The numbers 1 and 1 are the sender's address. Every system on a MAVLink network has a system ID, and every component in a system has a component ID. Both are between 1 and 255. An autopilot's system ID is usually 1, and ground stations count down from 255.[^mavlink-routing]

## Inside a packet

A MAVLink 2 packet has a 10-byte header, the message's fields, and a 2-byte checksum:[^mavlink-serialization]

| Bytes | Field | What it holds |
| --- | --- | --- |
| 0 | Start marker | Always `0xFD`, so a receiver can find where a packet begins |
| 1 | Payload length | How many bytes of fields follow the header, 0 to 255 |
| 2 | Incompatibility flags | Features a receiver must understand, or discard the packet |
| 3 | Compatibility flags | Features a receiver can ignore |
| 4 | Sequence | A counter, "used to detect packet loss" |
| 5 | System ID | Which vehicle or ground station sent the packet |
| 6 | Component ID | Which part of that system sent it |
| 7 to 9 | Message ID | Which message the payload is, in 3 bytes |
| 10 on | Payload | The message's fields |
| Last 2 | Checksum | A number worked out from the bytes before it |

Drag the slider to see four messages laid out this way, and hover on any byte to read what it's for:

```{code-cell} ipython3
:tags: [hide-input]

HEADER = [
    ("Start marker", 1, "0xFD marks a MAVLink 2 packet"),
    ("Payload length", 1, "Bytes of fields after the header"),
    ("Incompatibility flags", 1, "Features a receiver must understand"),
    ("Compatibility flags", 1, "Features a receiver can ignore"),
    ("Sequence", 1, "Counts up by one for each packet sent"),
    ("System ID", 1, "The system that sent the packet"),
    ("Component ID", 1, "The component that sent the packet"),
    ("Message ID", 3, "Which message the payload holds"),
]
SIZES = {
    "c": 1,
    "b": 1,
    "B": 1,
    "h": 2,
    "H": 2,
    "i": 4,
    "I": 4,
    "f": 4,
    "q": 8,
    "Q": 8,
    "d": 8,
}


def layout_of(message, packet):
    """Return a (label, start, length, note) row for each part of a packed message."""
    rows, start = [], 0
    for label, length, note in HEADER:
        rows.append((label, start, length, note))
        start += length
    end = len(packet) - 2  # where the payload ends
    for name, code in zip(
        message.ordered_fieldnames, message.unpacker.format.lstrip("<"), strict=True
    ):
        length = min(SIZES[code], end - start)
        if length <= 0:
            break  # MAVLink 2 left this field's zero bytes out
        note = (
            f"= {getattr(message, name)} {message.fieldunits_by_name.get(name, '')}"
        )
        rows.append((f"{message.get_type()}.{name}", start, length, note))
        start += length
    rows.append(("Checksum", end, 2, "CRC-16 of the bytes before it"))
    return rows


def byte_map(fig, message, packet, width=16):
    """Add a packet to a figure as a grid of bytes, one colour for each field."""
    rows = layout_of(message, packet)
    count = len(packet)
    height = -(-count // width)
    z = np.full((height, width), np.nan)
    text = np.full((height, width), "", dtype=object)
    hover = np.full((height, width), "", dtype=object)
    for k, (label, start, length, note) in enumerate(rows):
        for i in range(start, start + length):
            z[i // width, i % width] = k % len(COLORS)
            text[i // width, i % width] = f"{packet[i]:02X}"
            hover[i // width, i % width] = (
                f"Byte {i}: 0x{packet[i]:02X}<br><b>{label}</b><br>{note}"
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


examples = [
    heartbeat,
    vehicle.attitude_encode(
        time_boot_ms=12_000,
        roll=0.35,
        pitch=0.05,
        yaw=1.57,
        rollspeed=0.01,
        pitchspeed=0.0,
        yawspeed=0.1,
    ),
    vehicle.global_position_int_encode(
        time_boot_ms=12_000,
        lat=350_590_000,
        lon=-1_181_510_000,
        alt=950_000,
        relative_alt=120_000,
        vx=1_900,
        vy=600,
        vz=-150,
        hdg=1_750,
    ),
    vehicle.command_long_encode(
        target_system=1,
        target_component=1,
        command=mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
        confirmation=0,
        param1=1,
        param2=0,
        param3=0,
        param4=0,
        param5=0,
        param6=0,
        param7=0,
    ),
]
packed = [(message, message.pack(vehicle)) for message in examples]

fig = go.Figure()
for message, data in packed:
    byte_map(fig, message, data)
fig.update_layout(
    height=260,
    hovermode="closest",
    xaxis=dict(visible=False),
    yaxis=dict(visible=False, autorange="reversed", scaleanchor="x"),
    margin=dict(l=10, r=10),
)
add_slider(
    fig,
    [message.get_type() for message, _ in packed],
    [
        f"{message.get_type()}: message ID {message.get_msgId()}, {len(data)} bytes on the link"
        for message, data in packed
    ],
)
fig
```

A computer doesn't need the picture. Python's `struct` module unpacks the header in one line. The `<` means little-endian, the byte order MAVLink uses: the lowest byte of a number comes first.[^mavlink-serialization]

```{code-cell} ipython3
marker, length, incompat, compat, sequence, system, component = struct.unpack(
    "<BBBBBBB", packet[:7]
)
message_id = int.from_bytes(packet[7:10], "little")
payload = packet[10 : 10 + length]

print(f"Start marker 0x{marker:02X}, {length} bytes of payload, sequence {sequence}")
print(f"From system {system}, component {component}")
print(f"Message ID {message_id}, which is {mavlink.mavlink_map[message_id].msgname}")

# HEARTBEAT's fields, largest first: one 4-byte number, then five 1-byte numbers
custom_mode, vehicle_type, autopilot, base_mode, status, version = struct.unpack(
    "<IBBBBB", payload
)
print(f"Type {vehicle_type} is {mavlink.enums['MAV_TYPE'][vehicle_type].name}")
print(f"Status {status} is {mavlink.enums['MAV_STATE'][status].name}")
```

Two details in that cell come from the rules for packing fields:

- **Fields are sorted by size.** `custom_mode` is the fourth field in the message's definition, and the first in the payload. MAVLink puts the largest fields first, and keeps the defined order among fields of one size.[^mavlink-serialization]
- **Numbers are whole where they can be.** `GLOBAL_POSITION_INT` sends latitude in units of a ten-millionth of a degree, as a 4-byte whole number, and altitude in millimetres.[^mavlink-common] Pymavlink knows each field's units:

```{code-cell} ipython3
position = examples[2]
for name in position.fieldnames:
    print(
        f"{name:13} {getattr(position, name):>12}  {position.fieldunits_by_name.get(name, '')}"
    )
```

## The checksum

A radio link flips bits. The last two bytes of a packet let the receiver check for that. They hold a CRC-16/MCRF4XX checksum of every byte before them, except the start marker.[^mavlink-serialization] The sender works out the number and appends it. The receiver works it out again from the bytes that arrived. If the two differ, the packet was damaged, and the receiver drops it.

The arithmetic is a few lines of Python:

```{code-cell} ipython3
def crc16(data: bytes, crc: int = 0xFFFF) -> int:
    """Return the CRC-16/MCRF4XX checksum of some bytes."""
    for byte in data:
        tmp = (byte ^ crc) & 0xFF
        tmp = (tmp ^ (tmp << 4)) & 0xFF
        crc = ((crc >> 8) ^ (tmp << 8) ^ (tmp << 3) ^ (tmp >> 4)) & 0xFFFF
    return crc


ours = crc16(packet[1:-2] + bytes([heartbeat.crc_extra]))
theirs = int.from_bytes(packet[-2:], "little")
print(f"Worked out here: 0x{ours:04X}")
print(f"In the packet:   0x{theirs:04X}")
```

The extra byte added before the checksum is the message's `CRC_EXTRA`. It's a number made from the message's definition, so it changes if a field is added, removed, renamed or given another type. It isn't sent. Each side adds its own, so a sender and a receiver whose definitions of a message differ get different checksums, and the receiver drops the packet instead of misreading it.[^mavlink-serialization]

This cell damages the packet in every way one flipped bit can, and gives each copy to pymavlink's parser:

```{code-cell} ipython3
def survives(data: bytes) -> bool:
    """Return whether pymavlink's parser accepts some bytes as one good HEARTBEAT."""
    receiver = mavlink.MAVLink(None)
    receiver.robust_parsing = True  # report bad packets instead of raising an error
    messages = receiver.parse_buffer(data) or []
    return [m.get_type() for m in messages] == ["HEARTBEAT"]


flips = 0
undetected = 0
for position in range(len(packet) * 8):
    damaged = bytearray(packet)
    damaged[position // 8] ^= 1 << (position % 8)
    flips += 1
    undetected += survives(bytes(damaged))

print(f"The good packet is accepted: {survives(packet)}")
print(f"{flips} single-bit errors tried, {undetected} accepted")
```

## What MAVLink 2 saves

MAVLink 2 is the current version of the protocol. Major users adopted it in early 2017.[^mavlink-versions] A MAVLink 1 packet starts with `0xFE` and has a 1-byte message ID, so a dialect could have 256 messages. MAVLink 2 has a 3-byte ID, room for over 16 million.[^mavlink-serialization][^mavlink-2]

MAVLink 2's header is longer, but its packets are often shorter, because it "truncates any zero-filled bytes at the end of the payload before the message is sent".[^mavlink-serialization] This cell packs the same four messages both ways. Hover to compare them:

```{code-cell} ipython3
from pymavlink.dialects.v10 import common as mavlink1

old_vehicle = mavlink1.MAVLink(io.BytesIO(), srcSystem=1, srcComponent=1)

sizes = []
for message in examples:
    values = [getattr(message, name) for name in message.fieldnames]
    old = getattr(old_vehicle, f"{message.get_type().lower()}_encode")(*values)
    full = struct.calcsize(message.unpacker.format)
    sizes.append(
        dict(
            message=message.get_type(),
            fields=full,
            mavlink1=len(old.pack(old_vehicle)),
            mavlink2=len(message.pack(vehicle)),
        )
    )
sizes = pd.DataFrame(sizes).set_index("message")

fig = go.Figure()
fig.add_bar(x=sizes.index, y=sizes["fields"], name="The fields alone")
fig.add_bar(x=sizes.index, y=sizes["mavlink1"], name="MAVLink 1 packet")
fig.add_bar(x=sizes.index, y=sizes["mavlink2"], name="MAVLink 2 packet")
fig.update_layout(barmode="group", yaxis_title="Bytes", height=360)
fig
```

The `COMMAND_LONG` here has six parameters that are zero, and they're at the end of its payload, so MAVLink 2 leaves most of them out. A receiver puts the zeros back.

## Decode a flight

A real link carries thousands of packets, of several kinds, mixed together. This cell makes up a two-minute flight of a small fixed-wing drone, and writes what its autopilot would send: a `HEARTBEAT` and a `SYS_STATUS` every second, a `GLOBAL_POSITION_INT` five times a second, and an `ATTITUDE` ten times a second. Components typically send their heartbeat at 1 Hz.[^mavlink-heartbeat]

```{code-cell} ipython3
def simulate_flight(duration=120.0, step=0.1):
    """Return the bytes a drone sends during a made-up flight: a climb, then steady left turns."""
    sender = mavlink.MAVLink(io.BytesIO(), srcSystem=1, srcComponent=1)
    stream = bytearray()
    lat, lon = 35.0590, -118.1510  # degrees
    altitude, heading, speed = 0.0, np.radians(90), 22.0  # m above home, rad, m/s
    for k in range(round(duration / step)):
        t = k * step
        roll = np.radians(-25) if t > 20 else 0.0  # bank left after the climb
        pitch = np.radians(8) if altitude < 120 else 0.0
        heading = (heading + 9.81 * np.tan(roll) / speed * step) % (2 * np.pi)
        altitude += speed * np.sin(pitch) * step
        north, east = speed * np.cos(heading), speed * np.sin(heading)
        lat += np.degrees(north * step / 6_371_000)
        lon += np.degrees(east * step / (6_371_000 * np.cos(np.radians(lat))))
        ms = round(t * 1000)

        messages = [sender.attitude_encode(ms, roll, pitch, heading, 0, 0, 0)]
        if k % 2 == 0:
            messages.append(
                sender.global_position_int_encode(
                    ms,
                    round(lat * 1e7),
                    round(lon * 1e7),
                    round((850 + altitude) * 1000),
                    round(altitude * 1000),
                    round(north * 100),
                    round(east * 100),
                    round(-speed * np.sin(pitch) * 100),
                    round(np.degrees(heading) * 100),
                )
            )
        if k % 10 == 0:
            messages.append(
                sender.heartbeat_encode(mavlink.MAV_TYPE_FIXED_WING, 0, 128, 0, 4)
            )
            millivolts = round(16_800 - 12 * t)
            messages.append(
                sender.sys_status_encode(
                    0,
                    0,
                    0,
                    350,
                    millivolts,
                    1_250,
                    round(100 - t / 3),
                    0,
                    0,
                    0,
                    0,
                    0,
                    0,
                )
            )
        for message in messages:
            stream += message.pack(sender)
            sender.seq = (
                sender.seq + 1
            ) % 256  # the sequence number counts each packet sent
    return bytes(stream)


stream = simulate_flight()
print(f"{len(stream):,} bytes, starting {stream[:12].hex(' ')} ...")
```

The stream is one long run of bytes with no gaps between packets. A parser finds each start marker, reads the length, checks the checksum, and looks up the message ID. Pymavlink does all four:

```{code-cell} ipython3
receiver = mavlink.MAVLink(None)
received = receiver.parse_buffer(stream)

tables = {}
for message in received:
    tables.setdefault(message.get_type(), []).append(message.to_dict())
tables = {
    name: pd.DataFrame(rows).drop(columns="mavpackettype")
    for name, rows in tables.items()
}

pd.DataFrame(
    {
        "messages": {name: len(table) for name, table in tables.items()},
        "per second": {name: len(table) / 120 for name, table in tables.items()},
    }
)
```

The fields are still in MAVLink's units. Convert them to the units you plot in:

```{code-cell} ipython3
position = tables["GLOBAL_POSITION_INT"]
track = pd.DataFrame(
    {
        "time": position["time_boot_ms"] / 1000,  # s
        "latitude": position["lat"] / 1e7,  # degrees
        "longitude": position["lon"] / 1e7,  # degrees
        "height": position["relative_alt"] / 1000,  # m above home
        "heading": position["hdg"] / 100,  # degrees
    }
)
attitude = tables["ATTITUDE"]
attitude = pd.DataFrame(
    {
        "time": attitude["time_boot_ms"] / 1000,
        "roll": np.degrees(attitude["roll"]),
        "pitch": np.degrees(attitude["pitch"]),
    }
)
track.iloc[::100].round(5)
```

Drag the slider to move through the flight. The dot on the left is the drone's position, and the lines on the right mark the same moment in its height and roll:

```{code-cell} ipython3
:tags: [hide-input]

fig = make_subplots(
    rows=2,
    cols=2,
    specs=[[{"rowspan": 2}, {}], [None, {}]],
    column_widths=[0.45, 0.55],
    horizontal_spacing=0.12,
    vertical_spacing=0.16,
)
fig.add_scatter(
    x=track["longitude"],
    y=track["latitude"],
    mode="lines",
    customdata=track[["time", "height"]],
    hovertemplate="%{customdata[0]:.1f} s<br>%{customdata[1]:.0f} m above home<extra></extra>",
    row=1,
    col=1,
)
fig.add_scatter(
    x=track["time"],
    y=track["height"],
    mode="lines",
    line=dict(color=COLORS[2]),
    row=1,
    col=2,
)
fig.add_scatter(
    x=attitude["time"],
    y=attitude["roll"],
    mode="lines",
    line=dict(color=COLORS[3]),
    row=2,
    col=2,
)

moments = np.arange(0, 121, 10)
titles = []
for moment in moments:
    here = track.iloc[(track["time"] - moment).abs().argmin()]
    now = attitude.iloc[(attitude["time"] - moment).abs().argmin()]
    marker = dict(size=13, color=COLORS[1])
    fig.add_scatter(
        x=[here["longitude"]],
        y=[here["latitude"]],
        mode="markers",
        marker=marker,
        hoverinfo="skip",
        row=1,
        col=1,
    )
    fig.add_scatter(
        x=[here["time"]],
        y=[here["height"]],
        mode="markers",
        marker=marker,
        hoverinfo="skip",
        row=1,
        col=2,
    )
    fig.add_scatter(
        x=[now["time"]],
        y=[now["roll"]],
        mode="markers",
        marker=marker,
        hoverinfo="skip",
        row=2,
        col=2,
    )
    titles.append(
        f"{moment} s: {here['height']:.0f} m above home, heading {here['heading']:.0f}°, roll {now['roll']:.0f}°"
    )

steps = []
for k, (moment, title) in enumerate(zip(moments, titles, strict=True)):
    visible = [True] * 3 + [
        k * 3 <= i < (k + 1) * 3 for i in range(len(moments) * 3)
    ]
    steps.append(
        dict(
            label=f"{moment} s",
            method="update",
            args=[{"visible": visible}, {"title.text": title}],
        )
    )
for trace, shown in zip(fig.data, steps[0]["args"][0]["visible"], strict=True):
    trace.visible = shown
fig.update_layout(
    title=dict(text=titles[0], font=dict(size=14)),
    height=520,
    showlegend=False,
    hovermode="closest",
    sliders=[
        dict(
            steps=steps,
            x=0.08,
            len=0.84,
            pad=dict(t=55),
            currentvalue=dict(visible=False),
            bgcolor="rgba(128, 128, 128, 0.25)",
            bordercolor=GRID,
            tickcolor=GRID,
        )
    ],
)
fig.update_xaxes(title_text="Longitude (°)", row=1, col=1)
fig.update_yaxes(
    title_text="Latitude (°)",
    scaleanchor="x",
    scaleratio=1 / np.cos(np.radians(35.06)),
    row=1,
    col=1,
)
fig.update_yaxes(title_text="Height (m)", row=1, col=2)
fig.update_xaxes(title_text="Time (s)", row=2, col=2)
fig.update_yaxes(title_text="Roll (°)", row=2, col=2)
fig
```

## When packets go missing

Every packet carries a sequence number that counts up by one, and wraps from 255 back to 0. A receiver that sees 41 and then 44 knows that two packets were lost.[^mavlink-serialization]

This cell cuts the stream into packets, throws a share of them away at random, and counts the gaps in what's left. Drag the slider to change the share:

```{code-cell} ipython3
:tags: [hide-input]

def split(stream: bytes) -> list[bytes]:
    """Cut a clean MAVLink 2 stream into its packets, using each packet's length byte."""
    packets, start = [], 0
    while start < len(stream):
        size = 10 + stream[start + 1] + 2
        packets.append(stream[start : start + size])
        start += size
    return packets


packets = split(stream)
rng = np.random.default_rng(3)
shares = [0, 0.02, 0.05, 0.1, 0.2, 0.3]

fig = go.Figure()
titles = []
for share in shares:
    kept = [p for p in packets if rng.random() >= share]
    numbers = np.array([p[4] for p in kept])  # byte 4 is the sequence number
    gaps = (
        np.diff(numbers) - 1
    ) % 256  # packets missing before each one that arrived
    lost = int(gaps.sum())
    seconds = np.linspace(0, 120, len(kept))[1:]
    fig.add_scatter(
        x=seconds,
        y=np.cumsum(gaps),
        mode="lines",
        line=dict(shape="hv"),
        hovertemplate="%{x:.0f} s<br>%{y} packets missing so far<extra></extra>",
    )
    titles.append(
        f"{share:.0%} thrown away: {len(packets) - len(kept)} of {len(packets):,} packets lost,"
        f" and the sequence numbers show {lost}"
    )
fig.update_layout(
    height=320,
    xaxis_title="Time (s)",
    yaxis_title="Packets missing",
    showlegend=False,
)
add_slider(fig, [f"{share:.0%}" for share in shares], titles)
fig
```

The count from the sequence numbers matches the true count until losses come in long bursts. A gap of 256 packets looks like no gap at all.

Telemetry can afford losses, because a newer `ATTITUDE` is on its way. Commands can't, and MAVLink handles them differently.

## Send a command

To tell a vehicle to do something, a ground station sends a `COMMAND_LONG`. It holds a command number and up to seven parameters. The vehicle answers with a `COMMAND_ACK`, which carries the result. "If no acknowledgement is received the command must be automatically re-sent."[^mavlink-command]

The dialect describes each command and its parameters. This is the command that arms a vehicle:

```{code-cell} ipython3
arm = mavlink.enums["MAV_CMD"][mavlink.MAV_CMD_COMPONENT_ARM_DISARM]
print(f"Command {mavlink.MAV_CMD_COMPONENT_ARM_DISARM}: {arm.name}")
print(arm.description)
for number in (1, 2):
    print(f"  param{number}: {arm.param[number]}")
```

This cell plays both sides. The ground station is system 255. The made-up vehicle refuses to arm while its battery is low. Each side packs its message to bytes, and the other side parses them, as they would over a radio:

```{code-cell} ipython3
ground = mavlink.MAVLink(
    io.BytesIO(), srcSystem=255, srcComponent=mavlink.MAV_COMP_ID_MISSIONPLANNER
)


def vehicle_answers(data: bytes, battery_percent: float) -> bytes:
    """Play the vehicle: parse a COMMAND_LONG, and return the bytes of its COMMAND_ACK."""
    command = mavlink.MAVLink(None).parse_buffer(data)[0]
    wants_to_arm = (
        command.command == mavlink.MAV_CMD_COMPONENT_ARM_DISARM
        and command.param1 == 1
    )
    if wants_to_arm and battery_percent < 20:
        result = mavlink.MAV_RESULT_TEMPORARILY_REJECTED
    else:
        result = mavlink.MAV_RESULT_ACCEPTED
    return vehicle.command_ack_encode(command.command, result).pack(vehicle)


request = ground.command_long_encode(
    1, 1, mavlink.MAV_CMD_COMPONENT_ARM_DISARM, 0, 1, 0, 0, 0, 0, 0, 0
).pack(ground)

for battery in (85, 12):
    reply = mavlink.MAVLink(None).parse_buffer(vehicle_answers(request, battery))[0]
    result = mavlink.enums["MAV_RESULT"][reply.result]
    print(f"Battery at {battery}%: {result.name}")
```

Commands are one of MAVLink's microservices. Others upload missions, read and write parameters, and transfer files. Most of them work this way: the ground station asks, and the vehicle responds.[^mavlink-services]

## Connect to a real vehicle

Everything above ran without a drone. With one, `mavutil` opens the link and does the parsing. This listens on UDP port 14550, where a ground station listens by convention, and prints the attitude:[^mavlink-python]

```python
from pymavlink import mavutil

link = mavutil.mavlink_connection("udpin:localhost:14550")
link.wait_heartbeat()  # sets link.target_system and link.target_component
print(f"Heartbeat from system {link.target_system}, component {link.target_component}")

while True:
    message = link.recv_match(type="ATTITUDE", blocking=True)
    print(message.roll, message.pitch, message.yaw)  # radians
```

For a serial port, the connection string is the device, such as `/dev/ttyUSB0`. For a simulated vehicle, the same guide says to listen on UDP port 14540.[^mavlink-python]

## Put a MAVLink flight in Nominal

A ground station records the MAVLink it receives to a telemetry log, a `.tlog` file. Nominal reads these with a file extractor. Each message field becomes a channel, such as `ATTITUDE.roll`, with the time the ground station received it.[^nominal-tlog]

Enable the extractor once, in the Nominal app: open **Data**, then **File extractors**, click **NEW EXTRACTOR**, choose **Native extractor** and **MAVLink Telemetry Log**, and click **ENABLE EXTRACTOR**. Then upload a log with the [Nominal Python Client](https://docs.nominal.io/python/):[^nominal-tlog]

```python
from nominal.core import NominalClient

client = NominalClient.from_profile("default")
extractor = client.get_containerized_extractor("<EXTRACTOR_RID>")

dataset = client.create_dataset("Flight 42")
job = dataset.add_containerized(extractor, sources={"INPUT_FILE": "flight.tlog"})
for output_file in job.as_files_ingested():  # waits for ingestion
    print(output_file.name)
```

Autopilots also write logs of their own. Nominal reads ArduPilot's DataFlash logs and PX4's ULog flight logs as well.[^nominal-dataflash][^nominal-ulog] In a workbook, the channels from either log plot against time, as the charts above do, next to the flight's video and events.[^nominal-workbooks]

## Questions

### What is MAVLink?

MAVLink is a lightweight messaging protocol for communicating with drones, and between the components on board a drone. It defines messages, such as a vehicle's attitude or position, and the packets that carry them over a link.[^mavlink-home][^mavlink-serialization]

### What does MAVLink stand for?

Micro Air Vehicle Link. Lorenz Meier first released it in early 2009.[^mavlink-home][^wiki-mavlink]

### What is the difference between MAVLink 1 and MAVLink 2?

A MAVLink 1 packet starts with `0xFE`, has a 1-byte message ID and at least 8 bytes of overhead. A MAVLink 2 packet starts with `0xFD`, has a 3-byte message ID and at least 12 bytes of overhead, leaves out zero bytes at the end of its payload, and can be signed.[^mavlink-serialization][^mavlink-2]

### What is a MAVLink heartbeat?

`HEARTBEAT` is the message a component sends to show that it's present and to say what it is. It carries the vehicle type, the autopilot type, the mode and the status. Components typically send it once a second, and treat a system as disconnected when several in a row don't arrive.[^mavlink-heartbeat][^mavlink-minimal]

### What are system ID and component ID?

They're the sender's address. Each system on a MAVLink network, such as a vehicle or a ground station, has a system ID from 1 to 255. Each component in a system, such as its autopilot or a camera, has a component ID from 1 to 255. An ID of 0 in a target field means everyone.[^mavlink-routing]

### Which autopilots use MAVLink?

The PX4 and ArduPilot autopilots use it, with ground stations such as QGroundControl.[^mavlink-services]

### How do you read MAVLink in Python?

Use pymavlink. `mavutil.mavlink_connection()` opens a serial port, a UDP port or a log file, and `recv_match()` returns each message as an object with a named attribute for each field.[^mavlink-python]

## Further reading

- The [MAVLink Developer Guide](https://mavlink.io/en/), for the protocol, the microservices and every message.
- [Using Pymavlink Libraries](https://mavlink.io/en/mavgen_python/), for connecting to a vehicle from Python.
- ArduPilot, [MAVLink Basics](https://ardupilot.org/dev/docs/mavlink-basics.html), for how one autopilot uses it.
- [What is a quaternion?](quaternions.md), for another way to write the attitude that `ATTITUDE` reports as roll, pitch and yaw.
- [What is IRIG 106 Chapter 10?](chapter-10.md), for the recording format used on larger flight test aircraft.
- [CAN bus](../can-bus.md), for another protocol built from small, numbered messages.

## References

[^mavlink-home]: MAVLink, ["MAVLink Developer Guide"](https://mavlink.io/en/). Retrieved 2026-12-08.
[^mavlink-overview]: MAVLink, ["Protocol Overview"](https://mavlink.io/en/about/overview.html), MAVLink Developer Guide. Retrieved 2026-12-08.
[^mavlink-serialization]: MAVLink, ["Packet Serialization"](https://mavlink.io/en/guide/serialization.html), MAVLink Developer Guide. Retrieved 2026-12-08.
[^mavlink-versions]: MAVLink, ["MAVLink Versions"](https://mavlink.io/en/guide/mavlink_version.html), MAVLink Developer Guide. Retrieved 2026-12-08.
[^mavlink-2]: MAVLink, ["MAVLink 2"](https://mavlink.io/en/guide/mavlink_2.html), MAVLink Developer Guide. Retrieved 2026-12-08.
[^mavlink-routing]: MAVLink, ["Routing"](https://mavlink.io/en/guide/routing.html), MAVLink Developer Guide. Retrieved 2026-12-08.
[^mavlink-heartbeat]: MAVLink, ["Heartbeat/Connection Protocol"](https://mavlink.io/en/services/heartbeat.html), MAVLink Developer Guide. Retrieved 2026-12-08.
[^mavlink-services]: MAVLink, ["Microservices"](https://mavlink.io/en/services/), MAVLink Developer Guide. Retrieved 2026-12-08.
[^mavlink-command]: MAVLink, ["Command Protocol"](https://mavlink.io/en/services/command.html), MAVLink Developer Guide. Retrieved 2026-12-08.
[^mavlink-common]: MAVLink, ["MAVLINK Common Message Set (common.xml)"](https://mavlink.io/en/messages/common.html), MAVLink Developer Guide. Retrieved 2026-12-08.
[^mavlink-minimal]: MAVLink, ["MAVLink Minimal Set (minimal.xml)"](https://mavlink.io/en/messages/minimal.html), MAVLink Developer Guide. Retrieved 2026-12-08.
[^mavlink-python]: MAVLink, ["Using Pymavlink Libraries (mavgen)"](https://mavlink.io/en/mavgen_python/), MAVLink Developer Guide. Retrieved 2026-12-08.
[^wiki-mavlink]: Wikipedia, ["MAVLink"](https://en.wikipedia.org/wiki/MAVLink). Retrieved 2026-12-08.
[^nominal-tlog]: Nominal, ["MAVLink telemetry logs"](https://docs.nominal.io/file-ingestion/mavlink-tlog/). Retrieved 2026-12-08.
[^nominal-dataflash]: Nominal, ["ArduPilot DataFlash"](https://docs.nominal.io/file-ingestion/ardupilot-dataflash/). Retrieved 2026-12-08.
[^nominal-ulog]: Nominal, ["PX4 ULog"](https://docs.nominal.io/file-ingestion/px4-ulog/). Retrieved 2026-12-08.
[^nominal-workbooks]: Nominal, ["Workbooks"](https://docs.nominal.io/platform/workbooks/). Retrieved 2026-12-08.
