(bus-protocols)=
# Fieldbus protocols

{.lead}
Two digital thermometers share one data wire back to a computer. If the computer asks for the temperature and both thermometers answer at once, whose reading does it get?

That shared communication path is a *bus*. Running one data wire per thermometer would give each reading its own way back to the computer. Sharing a data wire saves a connection. If the thermometers reply together, the computer sees a single sequence of high and low voltages. It can’t separate that sequence into two readings. It needs a way to select one thermometer.[^thermometers]

The DS18B20 thermometer solves this with a serial number. Suppose you put one sensor inside a fridge and another in the kitchen. The computer sends the fridge sensor’s serial number, then asks for its reading. Both sensors share the data wire and a ground connection, so both hear the selection. Only the fridge sensor answers the read request. To find out how warm the kitchen is, the computer selects the other sensor and asks again.[^thermometers]

Those rules make up a *protocol*. They tell the devices what a request looks like, who may answer and how to interpret the reply. A wire can carry the signals for a conversation. It takes an agreement like this to get two temperatures out of it.[^thermometers]

## Who gets to talk?

### Modbus calls on one instrument

A building’s ventilation system might need both temperature and humidity from the same instrument. Now the computer has two things to specify. Which instrument should answer? Which reading does it want?[^vaisala]

In Modbus, a *register* is a numbered slot that holds 16 bits of data. One measurement can occupy several slots. Consider a Vaisala HMD65 duct sensor configured as device 7. In plain English, one request would be “Device 7, read two registers starting at address 2.” The sensor’s manual tells you to interpret those two registers together as a temperature in °C. Start at address 0 instead and the same size reply gives you relative humidity. Another manufacturer can put temperature somewhere else, so the register map belongs beside the wiring diagram when you connect a new instrument.[^vaisala][^modbus]

The HMD65 uses **Modbus RTU over RS-485**. On this sensor, RS-485 lets several instruments share a pair of data wires. Modbus RTU tells them how to recognize a complete message in the stream of bits on that pair. One computer initiates a request, waits for the reply or a timeout, then moves on. Repeating those requests is called *polling*. It works well for a room temperature display. A brief excursion between polls, though, can disappear before the computer ever reads it.[^vaisala][^serial]

On equipment with **Modbus TCP**, the same register operations travel over a TCP connection, often on Ethernet. The register map is still necessary. The rule about taking turns on a shared serial line belongs to the RTU example. You can keep the question “which register?” even when you change how the question gets there.[^modbus]

### On CAN, a device can speak up

A car’s transmission computer needs to know how fast the engine is turning. Mitsubishi’s service manual lists the engine computer as a sender of engine speed and the transmission computer as a receiver. Its wiring diagram puts both computers on a shared drivetrain CAN segment. On CAN (Controller Area Network), the engine computer can publish a message when the bus is free. Any device on that segment can listen. The engine computer labels the message with an *identifier*. The transmission computer recognizes that identifier as the one carrying engine speed. The same sender can use a different identifier for a different reading. The vehicle’s message definitions specify how to [decode the data](../can-bus.md) into revolutions per minute.[^mitsubishi][^can]

Suppose both computers start sending messages with different identifiers at the same instant. Each sends the bits of its identifier and listens to the bus as it goes. Where the bits match, both keep going. At the first place one sends a 0 and the other a 1, the electrical signal for 0 wins. The sender of the 1 reads back a 0, stops transmitting and lets the other finish. This is *arbitration*. The winning message gets through intact. The other sender can try again when the bus is free. The identifier determines which message has priority, so nobody has to poll the computers to find out who should go next. It also means low-priority traffic can wait on a busy bus.[^can]

![Two devices tap the same two CAN signal wires. A 120-ohm resistor bridges the wires at each end of the main cable.](bus-protocols-figures/can-wiring.svg)

On high-speed CAN, the electronics at each device read the voltage *difference* between two signal wires twisted together. Electrical noise that shifts both voltages alike has little effect on that difference. In the wiring shown above, one main cable has short branches to the devices. A 120-ohm resistor across the pair at each end keeps signals from reflecting back along the cable. A long branch adds another place for a signal to reflect. That matters when two senders need to see the same bit before they send the next one.[^can-wire]

## How does a controller exchange a whole round of inputs and outputs?

Think of two stations, A and B, each with a pushbutton and a lamp. The computer running the machine is its *controller*, often a [programmable logic controller (PLC)](../control-and-automation/what-is-a-plc.md). A button state is an *input* the controller reads. A lamp setting is an *output* it writes. Each round, it needs to send two lamp settings and collect two button states. Repeating that exchange is called *cyclic I/O*. The interesting difference between PROFIBUS DP and EtherCAT is what has to travel along the cable to finish one round.[^panel][^dp][^ethercat]

**PROFIBUS DP** gives each configured station a turn. The controller sends station A its lamp setting. A replies with its button state. The controller then does the same with B and starts the round again. That’s how a Siemens PP7 pushbutton panel can give a machine program a set of keys to read and lights to control. The controller’s configuration specifies which bits belong to which keys and lights. Their positions stay the same from one round to the next, even as someone presses and releases a button. Adding another station adds another exchange. A one-off request for information about a device can be handled separately on equipment that supports it. That kind of request is called *acyclic*.[^dp][^panel]

**EtherCAT** can do the same job with one message that passes through both stations. Use two EtherCAT I/O devices for the buttons and lamps. The controller prepares a *frame* (one Ethernet message) with room for both stations’ data and sends it down a chain of links. A reads the part containing its lamp setting and fills in the part reserved for its button. B does the same with its own parts. The last station sends the frame back along the same chain. It reaches the controller carrying both button states. If the program decides to turn on B’s lamp because A’s button is down, that new setting goes out in a later frame.[^ethercat]

One passing frame can carry many small updates. The trade is that each station needs hardware that can read and write its part while the frame passes. At the Font dels Colors fountain in Andorra, for example, distributed EtherCAT modules connect the control computer to equipment around the installation. Separate lighting links let the same computer coordinate the lights with the water jets.[^ethercat][^fountain]

To *sample* a button, a station records whether it is down at a particular instant. Hold the button down and the next sample will show it. Press and release it entirely between two samples and both can say “up.” Either bus can deliver those readings faithfully. Even when two stations’ readings arrive in the same frame, when did each station take its sample?[^dp][^sampling]

## Do two cameras taking one picture a second catch the same moment?

Point two cameras at a bouncing ball. Suppose camera A takes pictures at 0, 1 and 2 seconds, and camera B at 0.5, 1.5 and 2.5 seconds. Both deliver one picture per second. Pair their first pictures and the ball has had half a second to move.[^cameras]

![Camera A exposes at 0, 1 and 2 seconds. Camera B exposes half a second after each of those times.](../../_static/thumbnails/bus-protocols.svg)

One way to line up the pictures is to give the cameras a shared sense of time **and** tell them when to start each exposure. For example, Basler’s Synchronous Free Run mode on supported cameras uses IEEE 1588 Precision Time Protocol (PTP) to align their clocks. The camera settings determine when acquisitions begin and how often they repeat. Even with aligned clocks, you can deliberately set one camera to start later.[^cameras][^ptp]

EtherCAT has its own mechanism called *Distributed Clocks*. The devices that support it keep their local clocks aligned to a reference clock on the network, accounting for the time a signal takes to reach each one. An input device can then use its local clock to sample at a configured instant. The frame that picks up the result can arrive afterward. PROFIBUS DP also has an optional synchronized mode, called *isochronous* operation in DP-V2. On equipment configured for it, several stations can capture inputs at the same point in the cycle even though the controller collects their replies one at a time.[^ethercat][^sampling][^isochronous]

The fridge thermometers make that distinction visible with a single wire. The computer can broadcast one command for both DS18B20s to start measuring. Once they’ve finished, it reads the fridge result, then the kitchen result. The first reply through the wire tells you which thermometer the computer *read* first. It doesn’t tell you which one *started measuring* first.[^thermometers]

## References

[^thermometers]: Analog Devices, [DS18B20 digital thermometer data sheet](https://www.analog.com/media/en/technical-documentation/data-sheets/DS18B20.pdf), “1-Wire Bus System,” “Match ROM” and “Skip ROM.”

[^vaisala]: Vaisala, [HMD65 measurement data registers](https://docs.vaisala.com/r/M212243EN-C/en-US/GUID-BD253180-F696-448F-906C-0528DA9AED31/GUID-3A122B29-E8C5-4EA7-9A15-BDDD2102A3D8?contentId=dV1a5lZnydjgMOubZcqPHg) and [RS-485 interface and device address settings](https://docs.vaisala.com/r/M212243EN-C/en-US/GUID-4A519D5D-2B89-4149-9039-C1B2A3CB1FD4).

[^modbus]: Modbus Organization, [Modbus Application Protocol](https://modbus.org/file/secure/modbusprotocolspecification.pdf), §§4.1–4.4, and [Modbus Messaging on TCP/IP](https://modbus.org/file/secure/messagingimplementationguide.pdf), §3.

[^serial]: Modbus Organization, [Modbus over Serial Line](https://modbus.org/file/secure/modbusoverserial.pdf), §§2.1–2.5 and 3.3.

[^mitsubishi]: Mitsubishi Motors, [CAN system wiring diagram](https://mitsubishitechinfo.com/data/DG/img/14/CF100C1IAA00USA.png), “Drivetrain CAN communication 2 circuit,” and [CAN communication signal chart](https://mitsubishitechinfo.com/data/DG/2022/14/HTML/N5140300T0000300USA.htm), “Engine speed signal.”

[^can]: CAN in Automation, [Classical CAN](https://www.can-cia.org/can-knowledge/can-cc), “Principles of data exchange” and “Real-time data transmission.”

[^can-wire]: Texas Instruments, [Controller Area Network Physical Layer Requirements](https://www.ti.com/lit/pdf/slla270), §§4.2, 4.5 and 4.8. See also Mitsubishi’s [description of the CAN signal pair](https://mitsubishitechinfo.com/data/DG/2022/14/HTML/N5140304B0000800USA.htm).

[^panel]: Siemens, [PP7 and PP17 pushbutton panel manual](https://cache.industry.siemens.com/dl/files/916/1142916/att_32208/v1/Pp717_e.pdf), §§2.2.2, 2.3.2 and 3.

[^dp]: PROFIBUS & PROFINET International, [PROFIBUS System Description](https://www.profibus.com/fileadmin/media/downloadsection/PROFIBUS_Systembeschreibung_ENG_web.pdf), §§3.1–3.4.

[^ethercat]: EtherCAT Technology Group, [EtherCAT technology overview](https://www.ethercat.org/en/technology.html), §§1.1–1.2 and 1.5.

[^fountain]: Beckhoff, [Font dels Colors fountain control system](https://www.beckhoff.com/en-us/company/applications-and-references/water-light-and-audio-coordinated-with-outstanding-precision.html), “Precise synchronization a must.”

[^sampling]: Beckhoff, [EL1202/EL1252 digital input sampling](https://infosys.beckhoff.com/content/1033/el1202_el1252/1627194379.html).

[^cameras]: Basler, [Synchronous Free Run](https://docs.baslerweb.com/synchronous-free-run), “How It Works” and “Using Synchronous Free Run.”

[^ptp]: IEEE, [IEEE 1588-2019](https://standards.ieee.org/ieee/1588/6825/).

[^isochronous]: Siemens, [Isochronous Mode](https://cache.industry.siemens.com/dl/files/401/109755401/att_965576/v1/s71500_isochronous_mode_function_manual_en-US_en-US.pdf#page=19), §4.1, figure 4-1, and PI’s [PROFIBUS System Description](https://www.profibus.com/fileadmin/media/downloadsection/PROFIBUS_Systembeschreibung_ENG_web.pdf), §3.1.
