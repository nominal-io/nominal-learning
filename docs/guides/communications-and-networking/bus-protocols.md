# Bus protocols

{.lead}
A gantry has a drive at each end of its crossbeam. If its [programmable logic controller (PLC)](../control-and-automation/what-is-a-plc.md) sends both drives a new target every millisecond, what makes them apply their targets together?

Suppose drive A receives its target 0.30 ms into the cycle and B receives its target at 0.60 ms. Applying each target on arrival puts A 0.30 ms ahead. Give each drive a synchronized clock and a buffer, and both can wait until 0.80 ms to apply the update. The two cases below use identical arrival times. The numbers are illustrative.[^etg]

![Both targets arrive before 0.80 ms. The first pair of drives acts on receipt. The second pair acts at the same scheduled time.](../../_static/thumbnails/bus-protocols.svg)

## How a loader shares two wires

On Norcar’s a7750 loader, the engine controller reports status to the cab over CAN. A high-speed CAN trunk uses one twisted pair with 120 Ω across the pair at each end. Short branches connect the devices and limit reflections. When two nodes start transmitting together, they listen as they send their identifiers. The first sender to put out a recessive bit and hear a dominant bit yields. That gives an urgent message priority at the next arbitration opportunity. A frame already on the wire finishes first.[^loader][^wiring][^arbitration]

J1939 supplies the message definitions the loader needs. To see how a receiver turns CAN payloads into measurements, see [CAN bus](../can-bus.md).[^loader]

## How a meter gets its turn

Schneider Electric’s iEM3150 meter stores phase 1 current in two consecutive registers. On a two-wire RS-485 trunk, a Modbus RTU client requests those registers and waits for the addressed meter’s reply. If the next meter is offline, its timeout can delay the rest of the poll list. Modbus TCP carries the same register read over Ethernet. If the request passes through a gateway to the original serial trunk, the meters still take turns there.[^meter][^serial][^tcp]

## How two drives meet one deadline

**PROFIBUS DP** sends one drive its outputs and receives that drive’s inputs in the reply, then visits the next drive. Repeating those exchanges gives the controller cyclic I/O. With optional DP-V2 isochronous operation, compatible devices can capture inputs and apply outputs at configured offsets from the bus cycle. Two encoders can then return positions sampled at the same instant in successive replies.[^dp][^iso]

**EtherCAT** can deliver both targets in one passing frame. Each drive reads its assigned bytes and inserts its inputs as the frame goes by. With Distributed Clocks, each drive can apply its buffered target on a local clock event. In the gantry example, drive B has 0.20 ms of margin before that event.[^etg]

**PROFINET RT** carries cyclic I/O over switched Ethernet. For the same gantry, classic PROFINET IRT uses its Precision Transparent Clock Protocol (PTCP) to synchronize the participating devices. It reserves transmission windows along the configured path. Other traffic can use the rest of the cycle. IEEE 1588 Precision Time Protocol (PTP) also lets clocks agree on the time. Clock agreement alone leaves the target delivery deadline open.[^profinet][^ptcp][^ieee]

## How a pressure reading reaches the PLC

A PROFIBUS PA segment can power several field instruments and carry their data on the same trunk and spurs. The segment supply has to cover their combined load. With wired IO-Link, a pressure sensor gets its own cable to one master port. That port can read pressure each cycle and change a threshold on demand. The master can then forward the measurement over PROFINET to the PLC. Adding a transmitter on PA uses shared segment capacity. Adding one on IO-Link takes another port.[^dp][^iol]

## References

[^loader]: Simon Byholm, TK Engineering, [“CAN-based control system for compact loaders”](https://www.can-cia.org/fileadmin/cia/documents/publications/cnlm/march_2026/cnlm_26-1_p30_can-based_control_system_for_compact_loaders_simon_byholm_tke.pdf), pp. 30–32.
[^wiring]: Texas Instruments, [*Controller Area Network Physical Layer Requirements*](https://www.ti.com/lit/pdf/slla270), §4.
[^arbitration]: CAN in Automation, [“CAN CC”](https://www.can-cia.org/can-knowledge/can-cc), “Network arbitration.”
[^meter]: Schneider Electric, [*iEM3100 / iEM3200 / iEM3300 series user manual*](https://www.se.com/us/en/download/document/DOCA0005EN/), Modbus register list, phase 1 current.
[^serial]: Modbus Organization, [*Modbus over Serial Line Specification and Implementation Guide*](https://www.modbus.org/file/secure/modbusoverserial.pdf), §§2.1, 2.4 and 3.4.
[^tcp]: Modbus Organization, [*Modbus Messaging on TCP/IP Implementation Guide*](https://www.modbus.org/file/secure/messagingimplementationguide.pdf), §3.1.3.
[^dp]: PROFIBUS & PROFINET International, [*PROFIBUS System Description*](https://www.profibus.com/fileadmin/media/downloadsection/PROFIBUS_Systembeschreibung_ENG_web.pdf), §§2.2, 2.6 and 3.1–3.4.
[^iso]: Siemens, [*Isochrone Mode*](https://support.industry.siemens.com/cs/attachments/14040505/TS_en.pdf), timing diagrams for PROFIBUS DP input capture and output update.
[^etg]: EtherCAT Technology Group, [*EtherCAT — The Ethernet Fieldbus*](https://www.ethercat.org/download/documents/ETG_Brochure_EN.pdf), pp. 11–17.
[^profinet]: PI North America, [“PROFINET IRT — Isochronous Real Time”](https://us.profinet.com/profinet-irt-isochronous-real-time/), RT, clock synchronization and scheduling.
[^ptcp]: Texas Instruments, [*Certified PROFINET IRT V2.3 Device*](https://www.ti.com/lit/pdf/tiduak0), pp. 2 and 5.
[^ieee]: IEEE, [IEEE 1588-2019](https://standards.ieee.org/ieee/1588/6825/), scope of the Precision Time Protocol.
[^iol]: IO-Link Community, [*IO-Link System Description*](https://io-link.com/fileadmin/user_upload/Downloads/About_IO-Link/IO-Link_System_Description_eng_2018.pdf), §§2.1–2.3 and 3.2.
