---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# A scalable lakehouse for MCAP video

{.lead}
MCAP is the file format that ROS 2 records to by default, and it can hold a camera's video as timestamped messages next to every other sensor.[^iron][^mcap-home][^fg-video-schema] This guide explains MCAP in plain words, traces how it replaced the ROS bag formats, and works one short clip from file to labeled video in Nominal.

This guide is for robotics and test engineers who record video with their telemetry and need to find, replay and label it later. It assumes you've read [Test data file formats](test-data-file-formats.md#mcap), which covers the records inside an MCAP file.

{download}`Download this page as a notebook <mcap-video-lakehouse.md>` to run its code in JupyterLab. [Running the notebooks](notebooks/running.md) explains how to set it up.

## What is MCAP?

Picture a robot that keeps a diary. Each time one of its parts notices something, it writes a note and stamps the time on it. The camera writes "here is a picture". A wheel writes "I turned this far". The first time a part writes, it also adds a page that explains how to read its notes. At the back of the diary is a list that says where every note is, so you can jump to 3 o'clock without reading from the start.

{gloss}`MCAP` is that diary, as a file. In its own words, it is "an open source container file format for multimodal log data".[^mcap-home] The diary's parts have names in the MCAP specification:[^mcap-spec]

| In the diary | In an MCAP file |
| --- | --- |
| A note with a time on it | A message, with a log time and a publish time in nanoseconds |
| One part's stream of notes | A channel, which carries the messages on one topic |
| The page that explains a part's notes | A schema |
| The list at the back | The summary section, an optional index of where the messages are |

MCAP doesn't decide what the notes say. A message can be encoded as Protobuf, DDS (CDR), ROS or JSON, and one file can mix them.[^mcap-home] That's what makes a camera, a lidar and a motor controller fit in one file.

## From ROS bags to MCAP

MCAP didn't replace ROS. It replaced the bag file formats that ROS records to, and ROS 2 still does the recording.

ROS 1 recorded to `.bag` files with rosbag, "a set of tools for recording from and playing back to ROS topics".[^rosbag1] ROS 2 first recorded to SQLite3 databases.[^iron] Foxglove, which makes robotics visualization software, announced MCAP in February 2022 as "a standardized container format for storing heterogeneous robotics data". It gave two reasons that concern ROS: the ROS 1 bag format "is difficult to work with outside of the ROS ecosystem", and the ROS 2 SQLite format "is not fully self-contained, making it difficult for third-party tools to read".[^fg-intro]

The ROS 2 maintainers reached a similar conclusion about SQLite3. Their testing found that it "was not performant enough and lacked certain features desirable for offline processing", and they describe MCAP as "influenced by the original ROS 1 bag file format".[^iron]

| Date | What happened |
| --- | --- |
| 2022-02-15 | Foxglove announces MCAP, in beta.[^fg-intro] |
| 2022-10-11 | Foxglove announces a ROS 2 storage plugin that records to MCAP files.[^fg-plugin] |
| 2023-05-23 | ROS 2 Iron Irwini is released. It "switches to using `mcap` as the default file format for writing new bags". SQLite3 stays available.[^iron] |
| 2023-11-07 | Foxglove announces H.264 video in MCAP, with a new message schema, `foxglove.CompressedVideo`.[^fg-h264] |
| 2024-12-18 | Foxglove announces H.265, VP9 and AV1 in the same schema.[^fg-codecs] |

### Where video fits

ROS has two standard messages for camera frames. `sensor_msgs/Image` "contains an uncompressed image". `sensor_msgs/CompressedImage` holds one compressed image per message, and its `format` field names an image codec: JPEG, PNG or TIFF.[^ros-image][^ros-compressed-image] Both treat a camera as a series of separate pictures.

A video codec such as H.264 compresses the series instead. The `foxglove.CompressedVideo` schema carries a codec's output in MCAP: each message has a `timestamp`, a `frame_id`, a `format` (`h264`, `h265`, `vp9` or `av1`) and the frame's `data`.[^fg-video-schema] Foxglove introduced it to "substantially reduce your storage requirements".[^fg-h264]

So MCAP is not a video format. It's a container, and a video stream is one more topic in it. The schema sets rules for H.264 that a recorder has to follow:[^fg-video-schema]

- The data is in Annex B format.
- Each message holds "enough NAL units to decode exactly one video frame".
- Each message with a key frame also includes an SPS NAL unit.
- The stream has no B frames.

## Build an MCAP video file from a short clip

The clip is five seconds of a Raptor rocket engine test firing, from Nominal's sample data on Hugging Face.[^raptor] This cell downloads it and reads its frames with OpenCV.

```{code-cell} ipython3
import tempfile
import urllib.request
from pathlib import Path

import cv2

URL = (
    "https://huggingface.co/datasets/nominal-io/raptor-engine-fire"
    "/resolve/main/raptor_fire_first_5_seconds.mp4"
)

work = Path(tempfile.mkdtemp())
clip = work / "raptor_fire.mp4"
urllib.request.urlretrieve(URL, clip)

capture = cv2.VideoCapture(str(clip))
fps = capture.get(cv2.CAP_PROP_FPS)
frames = []  # one BGR array per frame
while True:
    ok, frame = capture.read()
    if not ok:
        break
    frames.append(frame)
capture.release()

height, width = frames[0].shape[:2]
print(f"{len(frames)} frames, {width} x {height}, {fps:.0f} frames per second")
```

The clip has no capture time in it, so this example gives the first frame an arbitrary one. A recorder on a test stand stamps each frame with the time it was captured.

The next cell encodes the frames as H.264 and writes each one as a `foxglove.CompressedVideo` message. The encoder options follow the schema's rules: no B frames, and a key frame every second. The encoder writes Annex B data, and puts the SPS in each key frame.

```{code-cell} ipython3
:tags: [remove-stderr]

from datetime import datetime, timezone

import av
from foxglove_schemas_protobuf.CompressedVideo_pb2 import CompressedVideo
from google.protobuf.timestamp_pb2 import Timestamp
from mcap_protobuf.writer import Writer

TOPIC = "/stand_cam/video"
START_NS = (
    int(datetime(2026, 1, 1, 12, tzinfo=timezone.utc).timestamp()) * 1_000_000_000
)
FRAME_NS = round(1_000_000_000 / fps)

encoder = av.CodecContext.create("libx264", "w")
encoder.width, encoder.height, encoder.pix_fmt = width, height, "yuv420p"
encoder.framerate = round(fps)
encoder.gop_size = round(fps)  # a key frame every second
encoder.options = {"bf": "0", "profile": "baseline", "tune": "zerolatency"}

mcap_path = work / "raptor_fire.mcap"
stamps = []  # each frame's time, in epoch nanoseconds
with open(mcap_path, "wb") as f, Writer(f) as writer:

    def write(packet):
        t = START_NS + len(stamps) * FRAME_NS
        stamp = Timestamp()
        stamp.FromNanoseconds(t)
        message = CompressedVideo(
            timestamp=stamp, frame_id="stand_cam", data=bytes(packet), format="h264"
        )
        writer.write_message(
            topic=TOPIC, message=message, log_time=t, publish_time=t
        )
        stamps.append(t)

    for frame in frames:
        for packet in encoder.encode(
            av.VideoFrame.from_ndarray(frame, format="bgr24")
        ):
            write(packet)
    for packet in encoder.encode(None):  # flush the encoder
        write(packet)

print(f"{len(stamps)} messages, {mcap_path.stat().st_size / 1e6:.2f} MB")
```

Read the file's summary back to check it. The topic's schema name is what a reader uses to find video.

```{code-cell} ipython3
from mcap.reader import make_reader

with open(mcap_path, "rb") as f:
    summary = make_reader(f).get_summary()

for channel_id, channel in summary.channels.items():
    schema = summary.schemas[channel.schema_id]
    count = summary.statistics.channel_message_counts[channel_id]
    print(
        f"{channel.topic}: {schema.name}, {channel.message_encoding}, {count} messages"
    )

seconds = (
    summary.statistics.message_end_time - summary.statistics.message_start_time
) / 1e9
print(f"{seconds:.2f} s from first message to last")
```

### What the codec saves

This cell stores the same frames the three ways above: as uncompressed images, as one JPEG per frame, and as the H.264 topic.

```{code-cell} ipython3
raw_bytes = sum(frame.nbytes for frame in frames)
jpeg_bytes = sum(len(cv2.imencode(".jpg", frame)[1]) for frame in frames)
h264_bytes = mcap_path.stat().st_size

print(f"Uncompressed images  {raw_bytes / 1e6:7.2f} MB")
print(f"One JPEG per frame   {jpeg_bytes / 1e6:7.2f} MB")
print(f"H.264 in MCAP        {h264_bytes / 1e6:7.2f} MB")
```

The numbers are for this clip, with OpenCV's default JPEG quality and the encoder's default H.264 quality. They change with the scene and the settings. A lake that keeps years of camera data pays for the difference on every recording, so the choice of message type matters more than the choice of store.

## Upload the MCAP file to Nominal

Nominal uploads a video topic from an MCAP file as a {gloss}`channel` on a dataset. The topic uses the `foxglove.CompressedVideo` schema with H.264 frames, and the frame times come from the file.[^nominal-mcap-video] This block connects with a profile, which [the Python client's setup guide](https://docs.nominal.io/python/guides/api-keys-setup/) explains. It isn't run when this page is built, because it creates resources in your workspace.

```python
from nominal.core import NominalClient

client = NominalClient.from_profile("default")

# The asset is the engine. Its datasets hold what was recorded from it.
asset = client.get_or_create_asset_by_properties({"serial": "<serial number>"}, name="Test engine")
dataset = asset.get_or_create_dataset("stand_cam")

video = dataset.add_mcap_video(mcap_path, channel="video", topic=TOPIC)
video.poll_until_ingestion_completed()  # raises if the ingest fails
```

For the file's other topics, call `add_mcap()` on the same dataset. Nominal reads MCAP topics whose messages are encoded as protobuf, ROS 1, ROS 2 (CDR) or JSON.[^nominal-mcap][^nominal-mcap-video]

## Process the video with OpenCV

A measurement taken from each frame is a time series, on the video's own clock. This cell measures how much of each frame is close to white, which rises when the engine's plume fills the picture.

```{code-cell} ipython3
import numpy as np
import pandas as pd

BRIGHT = 240  # of 255, on the V channel of HSV

rows = []
for frame in frames:
    value = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)[..., 2]
    rows.append(
        {
            "bright_fraction": float((value > BRIGHT).mean()),
            "mean_brightness": float(value.mean()),
        }
    )

measurements = pd.DataFrame(rows, index=pd.Index(stamps, name="timestamp"))

THRESHOLD = 0.1  # the plume is in frame when a tenth of the picture is bright
lit = np.flatnonzero(measurements["bright_fraction"] > THRESHOLD)
first, last = int(lit[0]), int(lit[-1])
print(f"Plume in frame from {first / fps:.2f} s to {last / fps:.2f} s")
```

```{code-cell} ipython3
import matplotlib.pyplot as plt
from learning.style import set_matplotlib_style

set_matplotlib_style()

seconds = (measurements.index - START_NS) / 1e9
fig = plt.figure(figsize=(9, 5.5), layout="constrained")
grid = fig.add_gridspec(2, 2, height_ratios=[1.3, 1])

for column, index in enumerate((first - 1, first + round(fps))):
    ax = fig.add_subplot(grid[0, column])
    ax.imshow(cv2.cvtColor(frames[index], cv2.COLOR_BGR2RGB))
    ax.set_title(f"{index / fps:.2f} s")
    ax.axis("off")

ax = fig.add_subplot(grid[1, :])
ax.plot(seconds, measurements["bright_fraction"])
ax.axhline(THRESHOLD, linestyle="--", linewidth=1)
ax.axvspan(first / fps, last / fps, alpha=0.15)
ax.set_xlabel("Time since the first frame (s)")
ax.set_ylabel("Bright fraction")
plt.show()
```

The shaded span is the label this example gives the video: the time the plume is in frame.

## Label the video in Nominal

Nominal labels a video through its timeline. This example uses three of its labeling features: channels for the per-frame measurements, an {gloss}`event` for the span, and labels and properties on the event and the run.

First, upload the measurements to the dataset that holds the video. They become channels with the same timestamps as the frames. Nominal's object identification guide does the same with a detection model's counts and confidence scores.[^nominal-objects]

```python
from nominal.thirdparty.pandas import upload_dataframe_to_dataset

upload_dataframe_to_dataset(dataset, measurements, "timestamp", "epoch_nanoseconds")
```

Then mark the span with an event. An event has a level, a start and a duration, and it can carry labels and properties that you search by later.[^nominal-events][^nominal-data-model]

```python
from nominal.core import EventType

asset.create_event(
    "Plume in frame",
    EventType.INFO,
    start=stamps[first],
    duration=stamps[last] - stamps[first],
    labels=["plume", "opencv"],
    properties={"channel": "bright_fraction", "threshold": THRESHOLD},
)
```

A {gloss}`run` names the whole recording, so the video, the channels and the event open together.[^nominal-data-model][^nominal-video-ingest]

```python
run = asset.create_run("Engine fire", start=stamps[0], end=stamps[-1], labels=["hot-fire"])
```

To review it, open a workbook on the run, add a video panel and select the `video` channel.[^nominal-video-ingest] To label by hand instead, drag across a time series chart over the span to mark, choose **New event**, enter a **Name**, choose an **Event level** and click **CREATE EVENT**.[^nominal-quick-events]

A check can do the labeling on every later recording. A check is a condition on channel data, and it creates an event wherever the condition is met.[^nominal-checklists][^nominal-workbooks]

## What a video lakehouse needs

A {gloss}`lakehouse` holds everyone's recordings in one store. Nominal's launch video calls lakehouses built for business tables, such as Databricks and Snowflake, legacy data lakehouses.[^nominal-launch] A lakehouse built on Apache Spark keeps a video as a file. Spark's binary file source, for example, "converts each file into a single record that contains the raw content and metadata of the file", in four columns: `path`, `modificationTime`, `length` and `content`.[^spark-binary] None of the four is a frame's time, the camera or the test. You add those as tables of your own, and write the code that joins them to the telemetry.

The video describes Nominal as "The Hardware Intelligence Platform. Powered by a purpose-built lakehouse for engineering data."[^nominal-launch] Video is one of its channel types.[^nominal-data-model] The five areas below are where that changes the work.

### Storage

Nominal stores a video as a channel on a dataset.[^nominal-video] It reads MP4, MKV, AVI and MPEG-TS files with H.264 or H.265 video, and `foxglove.CompressedVideo` topics in MCAP files.[^nominal-video][^nominal-mcap-video] More files on the same channel add to it, so one camera's channel grows across recordings instead of becoming a folder of files to list.[^nominal-video-ingest] A camera can also stream live: video goes to Nominal over WebRTC, and each frame carries its capture time.[^nominal-live-video]

### Processing

Your code processes the frames, in the environment you choose, and the results go back as channels next to the video. The section above does this with OpenCV, and Nominal's guide does it with a detection model.[^nominal-objects] From there Nominal's own tools take over: in a run, "the detections chart in sync with the video, and checklists can flag frames that need review".[^nominal-objects]

### Alignment with time series channels

Every frame has an absolute time. For an MCAP topic the times come from the file. For a video file, you give the time of the first frame, or each frame's time in epoch nanoseconds.[^nominal-mcap-video][^nominal-video-ingest] With the right times, the video "plays in sync with the telemetry in the same run".[^nominal-video-ingest] When a camera's clock was offset from the data system's, an offset on the data scope aligns the two "without changing the stored timestamps".[^nominal-data-model]

### Data model

The objects a video needs to be found by already exist. An asset is the physical or simulated system. A dataset holds its channels, and each channel has a data type, "such as floating-point numbers, integers, strings or video". A run is a labeled time range, and an event marks how the data behaved within it.[^nominal-data-model][^nominal-glossary] Assets, runs, events and datasets take labels and properties.[^nominal-glossary] A search for every hot-fire run of one engine returns its video with its telemetry, with no schema to design first.

### Video player

The video plays in a workbook, in a panel beside the charts.[^nominal-video-ingest] The panel and the charts share one time axis: "Playing the video moves the chart's cursor with it."[^nominal-chart-animations] The events you or a check created sit on the same timeline, so a reviewer goes from a flagged span to the frames it covers.[^nominal-workbooks][^nominal-quick-events] A workbook can also go live and update as new points arrive.[^nominal-workbooks]

### Choosing

Use Nominal when the video is evidence about hardware: it has to be found by asset and run, watched against telemetry, and labeled by the engineers who ran the test. A team that keeps video in a legacy data lakehouse builds the frame times, the tables and the joins itself. [Legacy data lakehouse or purpose-built lakehouse](legacy-vs-purpose-built-lakehouse.md) covers moving from one to the other.

## Questions

### What is MCAP?

MCAP is an open source container file format for multimodal log data. It stores timestamped messages from many sources in one file, each with a schema that says how to read it, and an optional index for looking messages up by time or topic.[^mcap-home][^mcap-spec]

### Is MCAP a video format?

No. MCAP is a container for timestamped messages, and it doesn't define how a picture is compressed. A video stream is one topic in the file. With the `foxglove.CompressedVideo` schema, each message holds one frame of H.264, H.265, VP9 or AV1 data.[^mcap-home][^fg-video-schema]

### Did MCAP replace ROS?

No. MCAP replaced the file formats that ROS records to. ROS 1 recorded to `.bag` files, and ROS 2 first recorded to SQLite3 databases. Since ROS 2 Iron Irwini, rosbag2 writes MCAP files by default.[^rosbag1][^iron]

### When did MCAP become the default bag format in ROS 2?

In ROS 2 Iron Irwini, released on May 23, 2023. Before that release, rosbag2 recorded to SQLite3 databases by default. SQLite3 is still available for writing and playback.[^iron]

### How do you store video in an MCAP file?

Encode the camera's frames with a video codec, and write each encoded frame as a `foxglove.CompressedVideo` message with its capture time. For H.264, use Annex B data, put exactly one frame in each message, include an SPS NAL unit with each key frame, and don't use B frames.[^fg-video-schema]

### Can Nominal ingest video from an MCAP file?

Yes. `add_mcap_video()` in Nominal's Python client uploads a video topic from an MCAP file as a channel on a dataset. The topic uses the `foxglove.CompressedVideo` schema with H.264 frames, and the frame times come from the file.[^nominal-mcap-video]

### How do you keep video in sync with telemetry?

Give every frame an absolute time from the same clock as the telemetry. An MCAP file stores a time with each message. For a plain video file, record the capture time of the first frame, or of every frame, and pass it when you upload.[^mcap-spec][^nominal-video-ingest]

### How do you label video in Nominal?

Label spans of time with events. Create an event from code, or drag across a chart in a workbook and choose **New event**. Per-frame results from a vision model or OpenCV upload as channels beside the video, and a check on those channels creates events for you.[^nominal-events][^nominal-quick-events][^nominal-objects][^nominal-workbooks]

## Further reading

- [MCAP guides](https://mcap.dev/guides), for the libraries that read and write MCAP in each language.
- [MCAP video ingest](https://docs.nominal.io/python/guides/video/mcap-video-ingest/) and [Video ingest](https://docs.nominal.io/python/guides/video/video-ingest/), in the Nominal Python client's guides.
- [Object identification](https://docs.nominal.io/python/guides/video/object-identification/), for a detection model's results beside a video.
- [Data model core concepts](https://docs.nominal.io/platform/data-model/), for assets, datasets, runs and events.

## Related guides

- [Test data file formats](test-data-file-formats.md) compares MCAP with CSV, TDMS, HDF5 and Parquet.
- [Time-series data](time-series-data.md) covers lining up channels that don't share timestamps.
- [Legacy data lakehouse or purpose-built lakehouse](legacy-vs-purpose-built-lakehouse.md) covers what engineering data needs from a lakehouse, and how to move to one built for it.

## References

[^mcap-home]: MCAP, ["MCAP"](https://mcap.dev/), home page. Retrieved 2026-12-07.
[^mcap-spec]: MCAP, ["Specification"](https://mcap.dev/spec). Retrieved 2026-12-07.
[^rosbag1]: ROS, [`package.xml` of the rosbag package](https://github.com/ros/ros_comm/blob/noetic-devel/tools/rosbag/package.xml), ros_comm, `noetic-devel` branch. Retrieved 2026-12-07.
[^iron]: ROS 2 documentation, ["Iron Irwini (`iron`)"](https://github.com/ros2/ros2_documentation/blob/rolling/source/Releases/Release-Iron-Irwini.rst), "Change default bag file type to `mcap`" and "Release Timeline". Retrieved 2026-12-07.
[^fg-intro]: E. Weon, ["Introducing the MCAP File Format"](https://foxglove.dev/blog/introducing-the-mcap-file-format), Foxglove, 2022-02-15. Retrieved 2026-12-07.
[^fg-plugin]: E. Weon, ["Announcing the MCAP Storage Plugin for ROS 2"](https://foxglove.dev/blog/announcing-the-mcap-storage-plugin-for-ros2), Foxglove, 2022-10-11. Retrieved 2026-12-07.
[^fg-h264]: R. Shtylman, ["Announcing H.264 Support in Foxglove"](https://foxglove.dev/blog/announcing-h264-support-in-foxglove), Foxglove, 2023-11-07. Retrieved 2026-12-07.
[^fg-codecs]: Foxglove, ["Announcing: Support for H.265, VP9, and AV1 video codecs"](https://foxglove.dev/blog/announcing-support-for-h265-vp9-and-av1-video-codecs), 2024-12-18. Retrieved 2026-12-07.
[^fg-video-schema]: Foxglove, ["CompressedVideo"](https://docs.foxglove.dev/docs/visualization/message-schemas/compressed-video), message schemas. Retrieved 2026-12-07.
[^ros-image]: ROS 2, [`sensor_msgs/msg/Image.msg`](https://github.com/ros2/common_interfaces/blob/master/sensor_msgs/msg/Image.msg), common_interfaces. Retrieved 2026-12-07.
[^ros-compressed-image]: ROS 2, [`sensor_msgs/msg/CompressedImage.msg`](https://github.com/ros2/common_interfaces/blob/master/sensor_msgs/msg/CompressedImage.msg), common_interfaces. Retrieved 2026-12-07.
[^raptor]: Nominal, ["raptor-engine-fire"](https://huggingface.co/datasets/nominal-io/raptor-engine-fire), Hugging Face dataset, MIT license. Retrieved 2026-12-07.
[^spark-binary]: Apache Spark, ["Binary File Data Source"](https://spark.apache.org/docs/latest/sql-data-sources-binaryFile.html), Spark SQL guide. Retrieved 2026-12-07.
[^nominal-video]: Nominal, ["Video"](https://docs.nominal.io/file-ingestion/video/). Retrieved 2026-12-07.
[^nominal-mcap]: Nominal, ["MCAP"](https://docs.nominal.io/file-ingestion/mcap/). Retrieved 2026-12-07.
[^nominal-mcap-video]: Nominal, ["MCAP video ingest"](https://docs.nominal.io/python/guides/video/mcap-video-ingest/), Python client guides. Retrieved 2026-12-07.
[^nominal-video-ingest]: Nominal, ["Video ingest"](https://docs.nominal.io/python/guides/video/video-ingest/), Python client guides. Retrieved 2026-12-07.
[^nominal-objects]: Nominal, ["Object identification"](https://docs.nominal.io/python/guides/video/object-identification/), Python client guides. Retrieved 2026-12-07.
[^nominal-live-video]: Nominal, ["Live video streaming"](https://docs.nominal.io/python/guides/video/live-video-streaming/), Python client guides. Retrieved 2026-12-07.
[^nominal-chart-animations]: Nominal, ["Chart animations"](https://docs.nominal.io/python/guides/video/chart-animations/), Python client guides. Retrieved 2026-12-07.
[^nominal-events]: Nominal, ["Events"](https://docs.nominal.io/python/guides/events/), Python client guides. Retrieved 2026-12-07.
[^nominal-quick-events]: Nominal, ["Creating event metadata"](https://docs.nominal.io/quickstart/quick/quick-events/). Retrieved 2026-12-07.
[^nominal-checklists]: Nominal, ["Authoring checklists as code"](https://docs.nominal.io/python/guides/checklists/authoring/), Python client guides. Retrieved 2026-12-07.
[^nominal-workbooks]: Nominal, ["Workbooks"](https://docs.nominal.io/platform/workbooks/). Retrieved 2026-12-07.
[^nominal-data-model]: Nominal, ["Data model core concepts"](https://docs.nominal.io/platform/data-model/). Retrieved 2026-12-07.
[^nominal-glossary]: Nominal, ["Glossary"](https://docs.nominal.io/platform/reference/glossary/). Retrieved 2026-12-07.
[^nominal-launch]: Nominal, "The Hardware Intelligence Platform", launch video, on [nominal.io](https://nominal.io).
