# TwinCAT, ADS and OPC UA

{.lead}
TwinCAT is Beckhoff's software for writing and running a machine's control program.[^twincat] Other applications can read data from that program directly with Beckhoff's ADS protocol, or through an OPC UA server that offers software from different vendors a common interface.[^ads][^server][^ua]

## From a conveyor to a display

Suppose a conveyor display reads **42 cartons**. The sensor on the line has only two states: off when its beam is clear, on when a carton blocks it. An input terminal such as Beckhoff's EL1008 turns that 24 V signal into a bit. **EtherCAT** carries the input bit from the terminal to the controller.[^input][^ethercat]

In TwinCAT's engineering environment, you write the program for the programmable logic controller ({gloss}`PLC`). TwinCAT's runtime executes it on the machine. Here the program adds one to `CartonCount` each time the input changes from off to on. A carton that stops in the beam still counts only once.[^twincat][^counter]

To show the count, configure the TwinCAT OPC UA Server to expose `CartonCount`. The server reads the variable from the PLC over **ADS** (Automation Device Specification).[^server][^ads] The display acts as an **OPC UA client**: it browses the variables the server exposes, finds the count and subscribes to changes.[^ua] If you unplug the display, the PLC in this example keeps counting.

```{mermaid}
:name: carton-count-flow
:caption: EtherCAT carries the input bit to the PLC. The server reads the carton count over ADS, and the display receives the count over OPC UA.

block-beta
    columns 3
    INPUT["Input terminal<br>beam blocked"] space PLC["TwinCAT PLC<br>count = 42"]
    space:3
    DISPLAY["Line display<br>42 cartons"] space SERVER["OPC UA server<br>42"]
    INPUT -- "EtherCAT" --> PLC
    PLC -- "ADS" --> SERVER
    SERVER -- "OPC UA" --> DISPLAY
```

## Which interface do you need?

If you're writing a diagnostic tool for this TwinCAT project, an ADS client can read a PLC variable by its name, for example `MAIN.CartonCount`. You don't need an OPC UA server for that path.[^ads]

For a display shared by different makes of controller, check whether each one exposes its count through OPC UA. If so, one client can use the same browse and read operations on all of them. Each machine can still give its counter a different name.[^ua]

## Further reading

- [OPC UA](../opc-ua.md) shows how a client browses, reads and subscribes to variables.
- [Distributed control](../distributed-control.md) looks at which parts of a system need to run on the controller.

## References

[^twincat]: Beckhoff, ["Structure of TwinCAT 3"](https://www.beckhoff.com/en-us/products/automation/twincat/), on the engineering environment and the runtime. Retrieved 2026-12-02.
[^ads]: Beckhoff, ["ADS introduction"](https://infosys.beckhoff.com/content/1033/tc3_grundlagen/116157835.html) and ["Access by variable name"](https://infosys.beckhoff.com/content/1033/tc3_adsdll2/124826379.html). Retrieved 2026-12-02.
[^ua]: OPC Foundation, OPC 10000-1, ["Overview"](https://reference.opcfoundation.org/specs/OPC-10000-1/4) and ["Client/Server Service Sets"](https://reference.opcfoundation.org/specs/OPC-10000-1/6). Retrieved 2026-12-02.
[^input]: Beckhoff, ["EL1008: 8-channel digital input, 24 V DC"](https://www.beckhoff.com/en-us/products/i-o/ethercat-terminals/el-ed1xxx-digital-input/el1008.html). Retrieved 2026-12-02.
[^ethercat]: Beckhoff, ["EtherCAT master in TwinCAT"](https://infosys.beckhoff.com/content/1033/ethercatsystem/2469087755.html), on the exchange of process data with field I/O. Retrieved 2026-12-02.
[^counter]: Beckhoff, ["CTU"](https://infosys.beckhoff.com/content/1033/tcplclib_tc2_standard/74400523.html), on counting off-to-on transitions. Retrieved 2026-12-02.
[^server]: Beckhoff, TwinCAT 3 OPC UA Server, ["Connection with the runtime"](https://infosys.beckhoff.com/content/1033/tf6100_tc3_opcua_server/15620326795.html) and ["Enabling symbols"](https://infosys.beckhoff.com/content/1033/tf6100_tc3_opcua_server/15620321931.html). Retrieved 2026-12-02.
