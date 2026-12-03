# Bus protocols

{.lead}
On a fabric cutter described by Robotic Systems Integration (RSI), two servomotors move opposite ends of a crossbeam. Its EtherCAT controller runs a motion cycle every millisecond. What makes the drives apply their next commands together if one drive gets its command first?[^cutter]

Take one cycle and give it some illustrative times. Drive A receives its command at 0.30 ms and B at 0.60 ms. If each drive applies its command on receipt, A starts using its command 0.30 ms earlier. Now give each drive a synchronized clock and have it hold the command until 0.80 ms. A waits half a millisecond, B waits a fifth, and the two commands take effect together.[^etg]

![Drive A receives a command at 0.30 ms and B at 0.60 ms. With a shared target time, each buffers its command and applies it at 0.80 ms.](../../_static/thumbnails/bus-protocols.svg)

The *cycle time* is the interval between successive runs of a job. The *skew* here is the time between the two drive updates. On a shared cable, one message may have to wait for another to finish. Once the message arrives, the device still needs a rule for when to use it. On a machine run by a [programmable logic controller (PLC)](../control-and-automation/what-is-a-plc.md), the controller’s program has its own cycle to fit into that sequence.[^can-cc][^dp-sync]

## How a loader shares two wires

On Norcar’s a7750 compact loader, the operator needs to know when the engine’s particulate filter needs regeneration and decide when to allow it. The Kubota engine already spoke SAE J1939 over CAN (Controller Area Network). The engineers connected the engine controller, vehicle controller and cab display to the same bus. The harness could carry filter status, engine readings and machine-specific display messages on the same two signal wires.[^loader]

Those wires are CAN_H and CAN_L. A high-speed CAN receiver reads the voltage difference between them. Twisting the wires together helps them pick up similar interference, so much of that interference cancels in the difference. The drawing separates them so you can see the connections. Each 120 Ω resistor bridges the pair at a physical end of the trunk. The resistors match the cable impedance and limit reflections. The branches to the devices, called *stubs*, stay short. A reflection from a long stub can arrive just as a receiver is deciding which bit it saw.[^can-wire]

![CAN_H and CAN_L form a trunk with two short device branches. One 120 ohm resistor bridges the pair at each end.](bus-protocols-figures/can-wiring.svg)

What happens if two controllers start talking at once? Imagine they are sending standard 11-bit CAN data frames with message identifiers `0x120` and `0x128`. Both send the identifier most significant bit first and listen as they send. At the first bit where they differ, the sender of `0x120` sends a *dominant* zero. The sender of `0x128` sends a *recessive* one, reads back a zero, and yields. The winner finishes its frame uninterrupted. Every node on the cable can hear it and filter on the identifier.[^can-cc]

Because every node hears the frame, the controller and display can receive the same engine reading in one transmission. The arbitration rule tells you where latency comes from. Even the highest-priority message must wait for a frame already in progress. A low-priority message can lose several more times after that. To work out whether a message will meet its deadline, you need to know what else can be waiting, how often those messages appear and how long each takes to send.[^can-cc][^loader]

The CAN identifier settles priority. A higher-layer protocol tells the display what a payload means. J1939 supplies vehicle message definitions. CANopen has different rules. For example, a CANopen drive can send process data on an event or in response to a SYNC message. A client can read a configuration parameter separately via a service data object. A spare CAN connector on a machine tells you where you can listen. You still need the right message definitions to make sense of the trace.[^loader][^canopen]

Classical CAN carries up to eight payload bytes per frame. CAN FD raises that limit to 64 and can switch to a faster bit rate for the data phase. Arbitration still runs at the nominal rate. The most distant nodes must be able to hear the winning bit before they finish sampling it, which limits the combination of bit rate and trunk length.[^can-wire] If you want to use FD frames on an existing harness, the faster data phase has to work with the cable and transceivers, and every active node must tolerate the new frame format. A classical controller that sees a format error can interrupt the FD frame with an error flag.[^can-fd][^fd-migration]

## How a meter gets its turn

Suppose you need phase current from a Schneider Electric iEM3150 already wired into a cabinet. EpiSensor documents how its gateway reads that meter over RS-485. Schneider’s manual gives you two numbers that are easy to confuse. The first register is **3000** in the manual, and its address in the Modbus request is **2999** (`0x0BB7`). Request two registers starting there. The reply contains the two halves of one 32-bit floating-point current in amperes.[^meter][^episensor][^modbus-app]

On a two-wire, half-duplex RS-485 trunk, one device transmits at a time. **Modbus RTU** assigns the turns. The client sends the station address, the function (03, read holding registers), the starting address, the count and a checksum. Only the addressed meter replies. The client can poll its devices in a loop, with an occasional parameter read inserted when needed. A silent meter costs the rest of the loop time while the client waits for a reply or a timeout.[^modbus-serial][^modbus-app]

How much time does the current reading take? At 9,600 bit/s with eight data bits, even parity and one stop bit, each byte takes 11 bit times including the start bit. The request is eight bytes and the reply is nine. At this rate, RTU requires at least 3.5 character times of silence between frames.[^modbus-serial][^modbus-app]

| From the start of this request to the start of the next | Character times |
| --- | ---: |
| Send the request | 8.0 |
| Silence before the reply | 3.5 |
| Receive the reply | 9.0 |
| Silence before the next request | 3.5 |
| **Minimum total** | **24.0** |

That is 264 bit times, or **27.5 ms** between request starts. Two such meters polled in turn would take at least 55 ms for one pass. Extra turnaround time, retries and timeouts extend it. That calculation bounds how often the client can *read* the registers. You need the meter’s sampling or update specification to know how fresh those readings are.[^modbus-serial][^modbus-app]

**Modbus TCP** carries the same function, address and register count over a TCP connection. Its header includes a transaction ID, so a capable server can handle multiple outstanding requests and the client can match each reply. If the TCP endpoint is a gateway to the original serial meters, a unit ID selects the meter behind it. Ethernet gets the request across the plant to the cabinet. The gateway still has to wait for a turn on the RS-485 pair.[^modbus-tcp]

## How two drives meet one deadline

Return to the cutter. Each control cycle needs fresh positions from both sides and new commands for both drives. Reading a serial number or changing a parameter is a separate, *acyclic* job that can happen on demand. PROFIBUS DP, EtherCAT and PROFINET can all exchange cyclic inputs and outputs (I/O) alongside acyclic data. The timing question is where each one places the command before the drive needs it.[^dp][^etg][^profinet]

### PROFIBUS DP visits each station

On a copper PROFIBUS DP segment, the drives share a terminated, shielded RS-485 line. The controller, called a class 1 master, sends drive A its outputs and receives A’s inputs in the reply. It does the same with B. If several active masters share the line, a token passes the right to transmit between them. The basic DP-V0 service repeats the configured station exchanges. DP-V1 adds acyclic parameter access, so an engineering tool can read a drive setting while cyclic I/O continues.[^dp]

Consider the encoders. Both replies may reach the controller within one bus cycle, yet A could have captured its position earlier than B. **DP-V2 isochronous operation** gives compatible devices a fixed-period bus cycle as a common time reference. In Siemens’ implementation, input modules capture their values at a configured offset before a cycle boundary. Output modules apply their values at a configured offset after a boundary. The controller schedules its program around those points. Now the two replies can travel in sequence while carrying positions captured at the same phase. Achieving that timing requires support and configuration in the controller and the participating devices.[^dp][^dp-sync]

### EtherCAT passes one frame through both drives

On an EtherCAT line, the controller (the MainDevice) can place both commands in one Ethernet frame. As the frame passes, each drive’s EtherCAT hardware reads its assigned output bytes and inserts its available input bytes. The last port returns the frame to the controller over the full-duplex links. One traversal can serve many drives, and a cycle can use more than one frame. An acyclic mailbox transfer carries a job such as reading a drive parameter.[^etg]

**Distributed Clocks** let each drive choose a local instant to apply the command. The controller measures propagation delays and aligns the participating clocks to a reference, typically the first clock-capable device on the path. It corrects drift as the machine runs. In the opening example, drive B has 0.20 ms between arrival and the local update. If its command arrives 0.10 ms later than expected, the drive can still apply it at 0.80 ms. If it arrives 0.25 ms later, the clock event has already passed. Synchronization buys tolerance to variation in delivery, up to that deadline.[^etg][^beckhoff-dc]

You can see the same choice on an input. Beckhoff’s EP1518 counter module can capture a count when the EtherCAT frame comes through or on a local clock pulse. In clock-triggered mode, the pulse can capture the count before the frame arrives to collect it. That matters when you estimate speed by subtracting successive positions and dividing by the sample interval. The clock sets that interval even if the frames come a little earlier or later.[^counter][^etg]

### PROFINET schedules the path through the switches

On **PROFINET RT**, the controller sends cyclic outputs and the I/O devices send cyclic inputs in Ethernet frames that bypass TCP/IP. Those frames travel through switches, which can be built into the devices. Acyclic services can read records such as device parameters. This arrangement suits a valve island whose outputs need regular updates and can switch independently.[^profinet]

For synchronized motion, **Isochronous Real Time (IRT)** reserves a portion of each cycle for scheduled frames. Participating devices and switches share a clock, and the schedule accounts for the configured path of each frame. Other traffic can use the remaining bandwidth. For the gantry, that means engineering the path so both commands arrive before the drives’ local update event. The devices and switches along that path have to support IRT.[^irt][^ptcp][^siemens-iso]

On Heidelberg’s ICS 670/850 carton presses, that timing has a visible consequence. A camera captures the printed registration marks together as the material moves past. The camera connects over PROFINET IRT to the motion controller, which uses the measured offsets to calculate speed corrections that keep the print aligned. A snapshot taken at a known point in the machine cycle gives the controller a position error it can act on.[^printing]

**Where does PTP fit?** IEEE 1588 Precision Time Protocol synchronizes clocks on a packet network. A shared clock answers “when is 0.80 ms?” The network still has to deliver the command, and the drive has to use that clock to trigger an update. EtherCAT uses Distributed Clocks. Isochronous PROFIBUS DP uses its bus cycle. Classic PROFINET IRT uses Precision Transparent Clock Protocol (PTCP) and schedules the frame transmissions. Beckhoff’s EL6688 terminal bridges two of those clock systems, with IEEE 1588 on its external Ethernet port and Distributed Clocks on its EtherCAT side.[^ieee][^dp-sync][^ptcp][^bridge]

## How a pressure reading reaches the PLC

A pressure transmitter on a tank has different constraints. Along a process line, a **PROFIBUS PA** segment can carry both data and power for several instruments on one twisted pair. Its Manchester-coded, bus-powered link runs at 31.25 kbit/s and supports a trunk with spurs. A DP/PA coupler or link joins it to the DP side. The controller can read pressure and quality status cyclically and request parameters on demand. Sharing the supply saves cable runs. It also means budgeting the total current and checking that every transmitter still sees enough voltage after losses in the cable.[^dp-pa]

Put that measurement on a compact machine with an I/O block nearby. Wired **IO-Link** connects one sensor to one port on an IO-Link master, up to 20 m away. A three-conductor cable can carry supply, return and bidirectional data. The master initiates the exchanges. With an ifm PN-series pressure sensor, for example, it can receive pressure cyclically and set a switching threshold with a separate parameter write. A multiport master can then forward the pressure values from its ports to the PLC over PROFINET.[^iol][^pressure]

On PA, adding a transmitter draws on a shared segment’s power and communication time. On IO-Link, adding one takes another port and cable. In both cases, the time the PLC reads the pressure is downstream of the measurement. To line up two short pressure spikes, find out when each sensor samples and how its reading travels through the master or coupler to the PLC.[^dp-pa][^iol]

## Which part of the gantry moved late?

If one end of the crossbeam lags, start with the event you can measure. A network trace timestamps a frame at the capture point. If the drives expose a test output tied to the event that applies a command, toggle one output on each drive and compare the edges on the same oscilloscope. Their separation gives the skew at the pins. Account for each output path’s delay when inferring when the drive used its command.[^etg][^dp-sync]

Even two perfectly aligned edges leave a question open. Which command did each drive use? If B missed the 0.80 ms deadline, its clock could still fire on time with the previous command in its buffer. Where the drive exposes the active command or its cycle number, compare it with what the controller sent.[^etg]

Finally, compare encoder readings taken at the same instant. RSI’s gantry controller can use a separate encoder on each side. Once you know which commands the drives used and when they applied them, the difference between those positions tells you how closely the two ends of the beam actually followed one another.[^gantry]

## Further reading

- [Communications](../communications.md) walks through the layers and decodes a motor controller’s message.
- [CAN bus](../can-bus.md) turns frames into signals using a DBC file.
- [Network performance](../network-performance.md) works through bus load, round trips and jitter.

## References

[^cutter]: Robotic Systems Integration, [“Automatic Cutting Machine”](https://www.roboticsys.com/case-studies/automatic-cutting-machine), the gantry configuration and its 1 kHz motion loop.
[^etg]: EtherCAT Technology Group, [*EtherCAT — The Ethernet Fieldbus*](https://www.ethercat.org/download/documents/ETG_Brochure_EN.pdf), pp. 11–17 and 30. Frame traversal, topology, Distributed Clocks and mailbox services.
[^loader]: Simon Byholm, TK Engineering, [“CAN-based control system for compact loaders”](https://www.can-cia.org/fileadmin/cia/documents/publications/cnlm/march_2026/cnlm_26-1_p30_can-based_control_system_for_compact_loaders_simon_byholm_tke.pdf), *CAN Newsletter* 1/2026, pp. 30–32.
[^can-wire]: Steve Corrigan, Texas Instruments, [*Controller Area Network Physical Layer Requirements*](https://www.ti.com/lit/pdf/slla270), §§4.1–4.2, 4.5 and 4.8.
[^can-cc]: CAN in Automation, [“CAN CC”](https://www.can-cia.org/can-knowledge/can-cc), especially “Network arbitration.”
[^canopen]: CAN in Automation, [“Process data object (PDO)”](https://www.can-cia.org/can-knowledge/pdo-protocol) and [“Service data object (SDO)”](https://www.can-cia.org/can-knowledge/sdo-protocol).
[^can-fd]: CAN in Automation, [“CAN FD”](https://www.can-cia.org/can-knowledge/can-fd-the-basic-idea), frame formats, bit rates and payload lengths.
[^fd-migration]: Cindy Weissmueller, CAN in Automation, [“Migration to CANopen FD”](https://www.can-cia.org/fileadmin/cia/documents/publications/cnlm/june_2018/18-2_p26_migration_to_canopen_fd_or_no_advantage_without_disadvantage_cindy_weissmueller_cia.pdf), *CAN Newsletter* 2/2018, p. 26.
[^meter]: Schneider Electric, [*iEM3100 / iEM3200 / iEM3300 series user manual*](https://www.se.com/us/en/download/document/DOCA0005EN/), Modbus register list, “Current, voltage, power, power factor and frequency.”
[^episensor]: EpiSensor, [“Schneider Electric iEM3xxx via Modbus”](https://episensor.com/devices/schneider-electric-iem3xxx-modbus), iEM3150 model and gateway integration.
[^modbus-app]: Modbus Organization, [*Modbus Application Protocol Specification* V1.1b3](https://modbus.org/file/secure/modbusprotocolspecification.pdf), §§4.4 and 6.3.
[^modbus-serial]: Modbus Organization, [*Modbus over Serial Line Specification and Implementation Guide* V1.02](https://www.modbus.org/file/secure/modbusoverserial.pdf), §§2.1, 2.4, 2.5.1 and 3.4.
[^modbus-tcp]: Modbus Organization, [*Modbus Messaging on TCP/IP Implementation Guide* V1.0b](https://www.modbus.org/file/secure/messagingimplementationguide.pdf), §§3.1.2–3.1.3 and 4.4.1.2.
[^dp]: PROFIBUS & PROFINET International, [*PROFIBUS System Description*](https://www.profibus.com/fileadmin/media/downloadsection/PROFIBUS_Systembeschreibung_ENG_web.pdf#page=16), §§2.1 and 3.1–3.4. Copper DP, cyclic exchange, access and performance levels.
[^dp-sync]: Siemens, [*Isochrone Mode*](https://support.industry.siemens.com/cs/attachments/14040505/TS_en.pdf), the PROFIBUS DP cycle and the Ti and To timing diagrams.
[^beckhoff-dc]: Beckhoff, [“Distributed Clocks”](https://infosys.beckhoff.com/content/1033/tc3_io_intro/1446575627.html), reference-clock selection and device capabilities.
[^counter]: Beckhoff, [“Distributed Clocks (DC)” for the EP1518-0002](https://infosys.beckhoff.com/content/1033/ep1518/3997042315.html), SM-synchronous and DC-synchronous counter capture.
[^profinet]: PROFIBUS & PROFINET International, [“PROFINET Technology Description”](https://www.profinet.com/profinet-explained/technology-description), network topology, communication channels and cyclic inputs and outputs.
[^irt]: PI North America, [“PROFINET IRT — Isochronous Real Time”](https://us.profinet.com/profinet-irt-isochronous-real-time/), synchronization, bandwidth reservation and scheduling.
[^ptcp]: Texas Instruments, [*Certified PROFINET IRT V2.3 Device with 1-GHz ARM Application Processor*](https://www.ti.com/lit/pdf/tiduak0), pp. 2 and 5, the protected communication phase and PTCP.
[^siemens-iso]: Siemens, [*S7-1500/ET 200 Isochronous Mode*](https://support.industry.siemens.com/cs/mdm/109755401?c=115973487499&dl=en), configuring isochronous operation with distributed I/O.
[^ieee]: IEEE, [IEEE 1588-2019](https://standards.ieee.org/ieee/1588/6825/), scope of the Precision Time Protocol.
[^bridge]: Beckhoff, [EL6688 IEEE 1588 communication terminal](https://www.beckhoff.com/en-en/products/i-o/ethercat-terminals/el-ed6xxx-communication/el6688.html), synchronizing an external PTP network and an EtherCAT system.
[^dp-pa]: PROFIBUS & PROFINET International, [*PROFIBUS System Description*](https://www.profibus.com/fileadmin/media/downloadsection/PROFIBUS_Systembeschreibung_ENG_web.pdf#page=11), §§2.2, 2.5–2.6, 2.9 and 4.2. Bus-powered cabling, installation and PA device profiles.
[^iol]: IO-Link Community, [*IO-Link System Description*](https://io-link.com/fileadmin/user_upload/Downloads/About_IO-Link/IO-Link_System_Description_eng_2018.pdf), §§2.1–2.3 and 3.2.
[^pressure]: ifm, [“Programming the PN series pressure sensors”](https://www.ifm.com/us/en/us/learn-more/pressure/pn/programming), IO-Link configuration and switching setpoints.
[^printing]: Siemens, [“Perfecting the art of inline converting”](https://assets.new.siemens.com/siemens/assets/api/uuid:9f23ff405a5e5f7981d06d986913aedf574e2873/spectrumprinting16-en-heidelberg-web-carton-converting.pdf), *Spectrum Printing* (2016), pp. 10–11.
[^gantry]: Robotic Systems Integration, [“Gantry”](https://support.roboticsys.com/rmp/gantry.html), two-motor control and encoder feedback.
