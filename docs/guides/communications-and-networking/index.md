{.category-title .category-stack}
# Communications & Networking

{.lead}
Moving data between instruments, controllers and systems reliably and at scale.

This section is for engineers who connect computers to instruments and controllers. The guides cover the protocols you're likely to meet, including CAN, serial, Ethernet, Modbus, SCPI and OPC UA. They also explain how bandwidth, latency and backpressure limit what a link can carry.

::::{grid} 1 2 4 4
:gutter: 4
:margin: 4 0 0 0

:::{grid-item-card} Communications
:link: /guides/communications
:link-type: doc
:img-top: /_static/thumbnails/communications.svg
:img-alt: The Modbus TCP, EtherNet/IP and PROFINET protocols
:class-card: category-card

How a computer talks to instruments and controllers: the OSI layers, CAN, serial, Ethernet, Modbus and SCPI.
:::

:::{grid-item-card} Choosing an industrial communication protocol
:link: /guides/communications-and-networking/choosing-an-industrial-communication-protocol
:link-type: doc
:img-top: /_static/thumbnails/choosing-an-industrial-communication-protocol.svg
:img-alt: A drive, a PLC, an HMI and a SCADA system linked in a chain
:class-card: category-card

Follow a pump’s speed command and pressure reading to see where EtherNet/IP, PROFINET, ADS, OPC UA and MQTT fit.
:::

:::{grid-item-card} TwinCAT, ADS and OPC UA
:link: /guides/communications-and-networking/opc-ua-and-twincat
:link-type: doc
:img-top: /_static/thumbnails/opc-ua-and-twincat.svg
:img-alt: A carton count traveling from a TwinCAT controller to a display
:class-card: category-card

Follow a carton counter from the conveyor to its display through EtherCAT, TwinCAT, ADS and OPC UA.
:::

:::{grid-item-card} CAN bus
:link: /guides/can-bus
:link-type: doc
:img-top: /_static/thumbnails/can-bus.svg
:img-alt: A green digital square wave on a grid
:class-card: category-card

How CAN nodes share one pair of wires, and how to decode their frames into channels.
:::

:::{grid-item-card} Fieldbus protocols
:link: /guides/communications-and-networking/bus-protocols
:link-type: doc
:img-top: /_static/thumbnails/bus-protocols.svg
:img-alt: Two cameras taking one picture per second, with camera B half a second behind camera A
:class-card: category-card

How devices take turns on a shared bus, exchange readings each cycle, and synchronize when they sample.
:::

:::{grid-item-card} Network performance
:link: /guides/network-performance
:link-type: doc
:img-top: /_static/thumbnails/network-performance.svg
:img-alt: A noisy throughput trace
:class-card: category-card

Bandwidth, latency and backpressure: how much data a link carries, how long it takes, and what happens when a receiver falls behind.
:::

:::{grid-item-card} Reading and controlling a PLC with OPC UA
:link: /guides/communications-and-networking/opc-ua-plc-first-steps
:link-type: doc
:img-top: /_static/thumbnails/plc-panel.svg
:img-alt: A lab panel reading 4.98 V with the run label calibration
:class-card: category-card

Read the supply voltage and change a run label on a simulated panel.
:::

:::{grid-item-card} OPC UA
:link: /guides/opc-ua
:link-type: doc
:img-top: /_static/thumbnails/opc-ua.svg
:img-alt: An OPC UA tree of folders and variables
:class-card: category-card

Nodes, polling and subscriptions: how to read values from an OPC UA server.
:::
::::
