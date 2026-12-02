# OPC UA, TwinCAT and ADS

{.lead}
TwinCAT runs the program that controls a machine. OPC UA gives another application a standard way to read values that the machine exposes. A TwinCAT system can use both.[^twincat-platform][^opc-standard][^beckhoff-server]

## What each one does

TwinCAT 3 is Beckhoff's automation platform. You write and configure a programmable logic controller (PLC) program in TwinCAT Engineering (XAE). TwinCAT Runtime (XAR) runs the program on the controller.[^twincat-platform]

ADS (Automation Device Specification) is TwinCAT's communication protocol. An ADS client can ask a TwinCAT runtime for a PLC variable by name.[^beckhoff-ads]

OPC UA (OPC Unified Architecture) is a standard for exchanging data between applications on different platforms. An OPC UA server exposes data as nodes that an OPC UA client can browse and read. The client does not need to know which automation platform supplies the data.[^opc-standard][^opc-read]

## Follow a temperature reading

Picture a machine with a temperature sensor connected to a remote input module. The module sends the reading over EtherCAT, a network for exchanging inputs and outputs with a controller.[^etg-ethercat] A PLC program running in TwinCAT stores the reading in a variable called `TankTemperature` and uses it to control a heater.[^twincat-platform]

Suppose a dashboard needs to display the same temperature. You can configure Beckhoff's TwinCAT OPC UA Server to expose `TankTemperature`. The server gets the value from the PLC runtime over ADS and exposes it as an OPC UA node. The dashboard reads the node over OPC UA while the PLC program continues to control the heater.[^beckhoff-server][^beckhoff-runtime][^beckhoff-plc][^opc-read]

```mermaid
flowchart LR
    IO["Temperature input module"] -- EtherCAT --> PLC["TwinCAT PLC runtime"]
    PLC -- "ADS" --> Server["OPC UA server"]
    Server -- "OPC UA" --> Dashboard["Dashboard"]
```

## Which one do you need?

| If you want to… | Use… |
| --- | --- |
| Write or change what a TwinCAT controller does | TwinCAT Engineering to edit the PLC program that TwinCAT Runtime runs.[^twincat-platform] |
| Read a PLC variable directly from TwinCAT | An ADS client, if your application supports ADS.[^beckhoff-ads] |
| Read data from a server through a standard interface | An OPC UA client and an OPC UA server that exposes the values you need.[^opc-standard][^opc-read] |
| Connect remote input and output modules to a controller | A field network that both sides support, such as EtherCAT.[^etg-ethercat] |

## Further reading

- [OPC UA](opc-ua.md) explains how to find a node and choose between polls and subscriptions.
- [Communications](communications.md) compares the links used to move data between instruments and controllers.

## References

[^twincat-platform]: Beckhoff, [TwinCAT automation software](https://www.beckhoff.com/en-us/products/automation/twincat/).
[^beckhoff-server]: Beckhoff, [TwinCAT 3 OPC UA Server overview](https://infosys.beckhoff.com/content/1033/tf6100_tc3_opcua_server/15549180427.html).
[^beckhoff-ads]: Beckhoff, [ADS](https://infosys.beckhoff.com/content/1033/tcinfosys3/11291871243.html).
[^opc-standard]: OPC Foundation, [OPC UA Part 1, §4.2: General](https://reference.opcfoundation.org/specs/OPC-10000-1/4.2).
[^opc-read]: OPC Foundation, [OPC UA Part 4, §5.11.2: Read](https://reference.opcfoundation.org/specs/OPC-10000-4/5.11.2).
[^etg-ethercat]: EtherCAT Technology Group, [EtherCAT technology](https://www.ethercat.org/technology/).
[^beckhoff-runtime]: Beckhoff, [Connection with the runtime](https://infosys.beckhoff.com/content/1033/tf6100_tc3_opcua_server/15620326795.html).
[^beckhoff-plc]: Beckhoff, [Configuring PLC symbols in the TwinCAT 3 OPC UA Server](https://infosys.beckhoff.com/content/1033/tf6100_tc3_opcua_server/15620470667.html).
