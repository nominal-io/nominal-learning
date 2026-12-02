# Read and write PLC values with OPC UA

{.lead}
An OPC UA client can read a measurement from a programmable logic controller (PLC) and request a new target without running the controller's program. Try both operations on a local simulator before connecting to equipment.[^plc-server][^ua-services]

## What the client sees

The PLC runs the machine's logic. An OPC UA server on the controller or on a separate computer can expose selected PLC variables, also called tags, as nodes in its address space.[^plc-server][^ua-variables] The client sees that address space, not the whole PLC program. Start by browsing the server's nodes to find the variables the PLC program exposes.[^ua-browse]

In a simulated temperature controller, expose two tags under `Objects → Demo`:

| Tag | Type | Client access | Meaning |
| --- | --- | --- | --- |
| `Temperature` | Double | Read only | The simulated measured temperature, initially 21.5 °C |
| `TargetTemperature` | Double | Read and write | The simulated target temperature, initially 22.0 °C |

Reading `Temperature` asks what the controller reports. Writing `TargetTemperature` changes a value the controller can use in its own logic. It doesn't write to the temperature sensor or tell you whether the measured temperature has reached the target.[^ua-variables][^ua-write]

## Browse, read and write in a simulator

Use an OPC UA simulator on your own computer, at `opc.tcp://127.0.0.1:4840`, with no connection to a PLC or other equipment. Configure the two scalar Double variables above in namespace 2, and enable write access only for `TargetTemperature`. In a client, check the variable's data type and `UserAccessLevel`, which reports access for your session. A variable can be readable without being writable.[^ua-variables]

Install the Python client with `python -m pip install instro-opcua`. The example assumes the local simulator accepts anonymous sessions and uses the names and namespace above. If your simulator assigns a different namespace index, replace `2:` in the paths with that index.[^instro-client]

```python
from instro.opcua import OpcUaClient

with OpcUaClient.connect("opc.tcp://127.0.0.1:4840") as client:
    demo = client.objects.get_child("/2:Demo")
    for child in demo.children:
        print(child.browse_name.value.name)

    measured = demo.get_child("/2:Temperature").value
    if not measured.status.is_good:
        raise RuntimeError(f"Temperature read: {measured.status.name()}")
    print(f"Measured: {measured.value} °C")

    target = demo.get_child("/2:TargetTemperature")
    target.value = 24.0
    reported = target.value
    if not reported.status.is_good or reported.value != 24.0:
        raise RuntimeError("Simulator did not report the requested target")
    print(f"Target: {reported.value} °C")
```

The write raises an error if the server rejects it. A subsequent good read of `24.0` verifies what the server reports for the target, not that a physical change took place. On a gateway, a write can reach an intermediate system without confirming that the underlying controller acted on it.[^instro-client][^ua-write]

This is supervisory control: your client requests a target, while the controller decides what to do with it. This read/write sequence does not run on the PLC's control cycle and is not a safety function.[^plc-server][^ua-services][^ua-safety]

## Further reading

- [OPC UA](opc-ua.md), for node IDs, polling and subscriptions.
- [Introduction to control](introduction-to-control.md), for how a controller uses a target and a measurement to make decisions.

## References

[^plc-server]: Beckhoff, [TwinCAT 3 OPC UA Server: Quick start](https://infosys.beckhoff.com/content/1033/tf6100_tc3_opcua_server/15618696331.html) and [Connection with the runtime](https://infosys.beckhoff.com/content/1033/tf6100_tc3_opcua_server/15620326795.html), on the PLC cycle and exposing selected PLC variables from local or remote runtimes.
[^ua-variables]: OPC Foundation, [OPC 10000-3: Variable NodeClass](https://reference.opcfoundation.org/specs/OPC-10000-3/5.6.2), on Value, DataType, AccessLevel and UserAccessLevel.
[^ua-browse]: OPC Foundation, [OPC 10000-4: Browse](https://reference.opcfoundation.org/specs/OPC-10000-4/5.9.2).
[^ua-services]: OPC Foundation, [OPC 10000-4: Read](https://reference.opcfoundation.org/specs/OPC-10000-4/5.11.2) and [Write](https://reference.opcfoundation.org/specs/OPC-10000-4/5.11.4).
[^ua-write]: OPC Foundation, [OPC 10000-4: Write description](https://reference.opcfoundation.org/specs/OPC-10000-4/5.11.4.1), on writes to an intermediate system and their status codes.
[^ua-safety]: OPC Foundation, [OPC 10000-15: Safety](https://reference.opcfoundation.org/specs/OPC-10000-15/4.1), on the separate safety communication layer.
[^instro-client]: Nominal, [OPC UA client, node attributes and wire types](https://dev.nominal.io/instro/ref/protocols/opcua/) and [instro-opcua](https://pypi.org/project/instro-opcua/).
