---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# OPC UA

{.lead}
OPC UA is a standard for reading data from industrial systems by name. This page covers how a client finds a value, the two ways to get it, and how to send it to Nominal.

{download}`Download this page as a notebook <opc-ua.md>` to run its code in JupyterLab. [Running the notebooks](notebooks/running.md) explains how to set it up. To open the downloaded guide as an ordinary notebook, run `jupytext --from md:myst --to ipynb opc-ua.md` and open `opc-ua.ipynb`.

## How OPC UA works

OPC UA is "a platform independent service-oriented architecture" that integrates all the functionality of the individual OPC Classic specifications into one extensible framework.[^opc-page] It models data with its meaning, such as units and relationships, and supports both client-server requests and publish-subscribe.[^opc-page]

A server holds its data in an address space, which represents data hierarchically, like files and folders.[^opc-page] A node is a "fundamental component of an AddressSpace".[^opc-part1] Each node has a node ID. A client can also follow a browse path from the root, such as `/Objects/2:Furnace/2:Temperature`, to find a variable and read its value.[^instro]

## Polling and subscriptions

A client can get a value in two ways:

- **Polling.** The client reads the node on its own schedule, and gets a value each time, changed or not.
- **A subscription.** A subscription is a client-defined endpoint in the server, used to return notifications to the client.[^opc-part1] The client adds monitored items to it, each of which is a client-defined entity that monitors an attribute for new values.[^opc-part1] The server reports by exception: when a value changes, according to the client's criteria.[^opc-page]

Two intervals control a subscription. The sampling interval is the fastest rate at which the server samples its source for changes. The publishing interval is the rate at which the subscription tries to send a message to the client.[^opc-part4]

This simulation compares the two for a temperature that sits at one value for a while and then steps to another. It reads the temperature 10 times a second, and counts the values a simple report-on-change rule would send, which are the values that differ from the last one:

```{code-cell} ipython3
import matplotlib.pyplot as plt
import numpy as np
from learning.style import set_matplotlib_style

set_matplotlib_style()
```

```{code-cell} ipython3
t = np.arange(0, 60, 0.1)  # s: a read every 0.1 s
rng = np.random.default_rng(3)
temperature = np.where(t < 20, 21.0, np.where(t < 40, 24.5, 22.0))  # °C, in steps
temperature = np.round(
    temperature + rng.normal(0, 0.02, t.size), 1
)  # 0.1 °C resolution

changed = np.r_[
    True, np.diff(temperature) != 0
]  # values that differ from the last one

fig, ax = plt.subplots()
ax.plot(t, temperature, color="0.7", label=f"Polled: {t.size} values")
ax.plot(
    t[changed],
    temperature[changed],
    "o",
    label=f"Reported on change: {changed.sum()} values",
)
ax.set_xlabel("Time (s)")
ax.set_ylabel("Temperature (°C)")
ax.legend()
plt.show()
```

The changed values describe the same temperature as the polled ones with far fewer values. The cost is that a value that hasn't changed isn't re-sent, so a quiet signal and a dead connection look alike unless the server's keep-alive messages, which it sends when there's nothing to report, tell them apart.[^opc-part4] Which to use depends on the data: poll when you want a value at a steady rate, and subscribe when changes matter more than the rate.

## In Nominal

Nominal's channels hold timestamped values. To poll a furnace temperature, install the OPC UA client and Nominal SDK in the environment where you will run the example.

```bash
python -m pip install instro-opcua nominal
```

Start your OPC UA server or simulator and enable a readable scalar Double variable for temperature. The example assumes a local endpoint allowing anonymous access, with a `Furnace` object under `Objects` and a `Temperature` variable beneath it, both in namespace 2. Substitute your server's endpoint and browse path. For an authenticated endpoint, use the connection settings in the [instro client guide](https://instro.nominal.io/library/protocols/opcua/).

Configure the `default` Nominal profile and replace `<dataset RID>` with a dataset you can write to. Run the following code and interrupt it to disconnect and close the write stream.

```python
from datetime import datetime, timezone
from time import sleep

from instro.opcua import OpcUaClient
from nominal.core import NominalClient

client = NominalClient.from_profile("default")
dataset = client.get_dataset("<dataset RID>")

with OpcUaClient.connect("opc.tcp://127.0.0.1:4840") as opc:
    node = opc.get_node("/Objects/2:Furnace/2:Temperature")
    with dataset.get_write_stream() as stream:
        while True:
            sample = node.value
            read_time = datetime.now(timezone.utc)
            if sample.status.is_good and isinstance(sample.value, float):
                stream.enqueue("furnace.temperature", read_time, sample.value)
            sleep(1.0)
```

Each read returns a sample with a payload, quality status, and timestamps.[^instro] The loop sends good floating-point values, skips missing or unexpected payloads, and waits one second between reads. `get_write_stream` sends the values in batches.[^nominal-client] The channel timestamp records when the computer finished the read. A change between polls can therefore appear about one polling interval late. [What the link means for your data](communications.md#what-the-link-means-for-your-data) explains why that matters.

### Publish temperature changes with a subscription

Save the following configuration as `furnace.json` in your working directory. It requests a temperature sample every 100 ms and delivery of change notifications every 500 ms. Setting `poll_interval_ms` to `null` disables fallback polling.

```json
{
  "connection": {"endpoint_url": "opc.tcp://127.0.0.1:4840"},
  "nodes": {"temperature": "/Objects/2:Furnace/2:Temperature"},
  "sampling": {
    "kind": "subscription",
    "sampling_interval_ms": 100,
    "publishing_interval_ms": 500,
    "poll_interval_ms": null
  }
}
```

Replace `<dataset RID>` with the same dataset RID as above. Opening the device starts the subscription. For the next ten seconds, change the temperature on the server to see new values arrive in Nominal.

```python
from time import sleep

from instro.lib import NominalCorePublisher
from instro.opcua import OpcUaDevice

publisher = NominalCorePublisher("<dataset RID>", profile="default")
device = OpcUaDevice("furnace", "furnace.json", publishers=[publisher])
try:
    device.open()
    sleep(10)
finally:
    device.close()
```

The device automatically publishes good temperature samples under the device name and browse path. It uses the source timestamp when available, then the server timestamp, and finally the local clock. Closing the device drains the subscription, closes the publisher's write stream, and disconnects from the server.

## Further reading

- [Communications](communications.md), on the other links a test system uses, and how to check what each does to your data.
- OPC Foundation, [Unified Architecture](https://opcfoundation.org/about/opc-technologies/opc-ua/).
- OPC Foundation, [OPC 10000-4: Services](https://reference.opcfoundation.org/specs/OPC-10000-4/1), the full definitions of subscriptions and monitored items.
- Nominal, [OPC UA client guide](https://instro.nominal.io/library/protocols/opcua/), including subscriptions and secure connections.

## References

[^opc-page]: OPC Foundation, ["Unified Architecture"](https://opcfoundation.org/about/opc-technologies/opc-ua/). Retrieved 2026-11-30.
[^opc-part1]: OPC Foundation, ["OPC 10000-1: Overview and Concepts"](https://reference.opcfoundation.org/specs/OPC-10000-1/1), the definitions of Node, Subscription and MonitoredItem. Retrieved 2026-11-30.
[^opc-part4]: OPC Foundation, ["OPC 10000-4: Services"](https://reference.opcfoundation.org/specs/OPC-10000-4/1), sections 5.13.1.2 and 5.14.1.1. Retrieved 2026-11-30.
[^instro]: Nominal, [OPC UA API reference](https://github.com/nominal-io/instro/blob/main/docs/ref/protocols/opcua.md), on browse paths, attribute values and quality.
[^nominal-client]: Nominal, `Dataset.get_write_stream` in the [nominal](https://pypi.org/project/nominal/) Python client, version 1.186.0. Retrieved 2026-11-30.
