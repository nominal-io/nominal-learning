# What is a PLC?

{.lead}
A programmable logic controller (PLC) is an industrial computer that runs a machine. Its inputs tell it what's happening at the machine. Its program decides which outputs to turn on or off, or what value to set.[^plc]

At a packing station, a tray holds two parts, one in each pocket. Each pocket has a sensor wired to a PLC input. A green lamp connects to an output. The packer wants the lamp on when both parts are in place and off when either pocket is empty.

## What's inside a PLC?

The central processing unit (CPU) is the processor. It runs the PLC runtime, the software that schedules your control program and exchanges its input and output values with the hardware. The controller keeps a copy in memory that survives loss of power. It also uses working memory for values that change while it runs, such as the latest sensor reading or the count of packed trays.[^plc][^bus][^s7]

The controller's electronics need a power supply. Field devices, such as sensors and lamps, also need power. The two can use the same supply if the hardware supports it. An input circuit senses a signal. An output circuit switches power to a load or sends a command to another device. The program sees values, not the current flowing through the wires.[^io][^s7]

At the packing station, each sensor can send a 24 V DC on/off signal to its own digital input. The lamp uses a digital output. An analog input instead turns a range of voltages or currents into numbers. A pressure transmitter can send a 4–20 mA signal, for example, and the program scales the reading to pressure units.[^io][^s7]

A network port can connect the PLC to a programming computer or an operator screen. The port exchanges messages. It doesn't measure the electrical signals from the sensors.[^s7]

## Where the wires connect

Inputs and outputs (I/O) can sit in the CPU housing, on modules next to it or at a separate station on a network. A controller can use more than one of these arrangements.[^s7][^logix]

### Integrated I/O

Integrated I/O puts the terminals on the CPU unit itself. If the unit has the right input and output channels, you can wire the two tray sensors and the lamp to it without adding a module.[^s7]

```{figure} plc-figures/siemens-s7-1200.jpg
:width: 460px
:align: center
:alt: Siemens S7-1200 1214C with rows of input and output indicators on the wide CPU unit and two narrower modules to its right.

**Siemens SIMATIC S7-1200, CPU 1214C DC/DC/DC.** The wide CPU unit has built-in input and output channels. The two units to its right add digital outputs (SM 1222) and analog outputs (SM 1232).[^s7] [Photo by UlrichAAB](https://commons.wikimedia.org/wiki/File:Simatic_S7-1200.JPG), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), resized.
```

### Expansion I/O

Local expansion modules add channels beside the CPU. The CPU exchanges values with them over a shared electrical connection, such as a rack backplane or a bus that passes from one module to the next.[^cx][^logix]

```{figure} plc-figures/beckhoff-cx1020.jpg
:width: 460px
:align: center
:alt: Beckhoff CX1020 with Ethernet jacks at left, a finned CPU module in the middle and a row of I/O terminals at right.

**Beckhoff CX1020.** This rail-mounted embedded PC can run the TwinCAT PLC runtime. The two Ethernet jacks sit to the left of the finned CPU housing. The power supply module on the right connects the CPU to the row of I/O terminals.[^cx] [Photo by Beckhoff Automation GmbH](https://commons.wikimedia.org/wiki/File:Embedded-PC_Beckhoff_CX1020.jpg), [CC BY-SA 3.0 DE](https://creativecommons.org/licenses/by-sa/3.0/de/).
```

### Remote I/O

Remote I/O puts the terminals at a separate station. You wire sensors and loads to that station instead of running each wire back to the controller. A network adapter at the station relays input values and output commands between the I/O modules and the PLC. The control program still runs on the PLC.[^remote][^logix]

```{figure} plc-figures/siemens-et-200m-remote-io.jpg
:width: 460px
:align: center
:alt: Remote I/O station with a Siemens power supply at left, a purple network cable plugged into the IM 153-1 adapter in the middle, and a digital input module beside it.

**Siemens SIMATIC ET 200M remote station.** The purple PROFIBUS cable plugs into the IM 153-1 adapter, next to the digital input module labeled DI. The photo shows the remote station, not the PLC.[^remote] [Photo by Alf van Beem](https://commons.wikimedia.org/wiki/File:Siemens_PS307_%26_ET_200M_%26_DI_%26_Profibus.JPG), [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), resized.
```

An Allen-Bradley [CompactLogix 5380 controller](https://www.rockwellautomation.com/en-us/products/hardware/programmable-controllers/compactlogix-5380-controllers.html) can use the same arrangement over EtherNet/IP. The [5069-AENTR adapter](https://www.rockwellautomation.com/en-us/products/details.5069-AENTR.html) sits with the remote Compact 5000 I/O modules on a separate station. [Rockwell's network diagram](https://literature.rockwellautomation.com/idc/groups/literature/documents/um/5069-um001_-en-p.pdf#page=144) shows how the controller and remote station connect.[^logix]

## What happens in a scan

At the packing station, the input circuit turns the right sensor's electrical signal into an on/off bit. The configured I/O mapping makes that bit available to the program as `RightPart`. In the other direction, the runtime passes the value of `FullLamp` to the mapped output circuit as a command to switch the lamp.[^io][^s7]

A loop is one way to schedule when the program reads inputs and computes output commands. One trip around the loop is a *scan*. In this model, the scan is a simple state machine: read inputs, run the program, update outputs, then repeat. When each phase finishes, the runtime moves to the next. These phases describe the runtime. The program can model its own machine states, such as waiting for a tray or marking it complete. A controller can run several tasks or update its physical I/O on a separate schedule.[^plc][^bus]

```{image} plc-figures/scan.svg
:width: 380px
:align: center
:alt: Read inputs, run the program, update outputs, then return to read inputs.
```

Suppose the left pocket is full. The PLC reads the right pocket as empty, then the packer puts the second part in before the program runs. The lamp stays off for this scan: the program still sees the snapshot with one part. On the next scan it sees both and turns the lamp on.

## How the program is written

IEC 61131-3 defines text and graphical languages for PLCs. It describes how to express a rule such as “turn on the lamp when both sensors are on.” The controller's engineering software is where you put that rule in a project and connect it to the machine.[^iec][^s7][^twincat][^studio]

### From editor to controller

You select the controller and I/O modules in the project, then map program variables to the channels they represent. For the tray, that means mapping `LeftPart` and `RightPart` to the two sensor inputs and `FullLamp` to the lamp output. The project also defines when to run the code. For example, a cyclic task runs the assigned code at a configured interval. The engineering software checks and builds the project and downloads it to the controller, where the runtime runs it.[^s7][^twincat][^studio]

Siemens calls its engineering software STEP 7 in TIA Portal. On an S7-1200, the cyclic block OB1 can call the control logic. In Beckhoff TwinCAT XAE, you can assign a program to a PLC task and link its variables to hardware channels. In Rockwell Studio 5000 Logix Designer, a task schedules programs, which contain routines written in a selected language.[^s7][^twincat][^studio]

The Boolean rule can carry over to another PLC, but shared syntax doesn't make the project portable. The target may support different instructions or vendor libraries, and you have to set up its tasks and I/O mappings.[^s7][^twincat][^studio]

### The tray rule in three languages

**Structured Text (ST).** In this program, `AT` ties each name to a single input bit (`%IX`) or output bit (`%QX`). The addresses here belong to the example. On a machine they must match its input and output configuration.[^addresses]

```{raw} html
:file: plc-examples/tray-indicator.html
```

If the packer wants the lamp on when *either* pocket holds a part, change `AND` to `OR`. The wiring stays the same.

**Ladder Diagram (LD).** Read the horizontal line, or *rung*, from left to right. Each pair of bars is a contact that passes a true value only when its named input is true. With the contacts in series, both must pass for the coil at the right to set `FullLamp` to true.[^graphics]

```{image} plc-figures/ladder.svg
:width: 540px
:align: center
:alt: One ladder rung with LeftPart and RightPart contacts in series driving the FullLamp coil.
```

**Function Block Diagram (FBD).** The lines in a function block editor carry values from one element to the next. Here the two sensor values feed an `AND` block. Its one output supplies the value of `FullLamp`.[^graphics]

```{image} plc-figures/function-block.svg
:width: 540px
:align: center
:alt: Illustrated function block editor with LeftPart and RightPart connected to an AND block whose output is FullLamp.
```

## References

[^plc]: AutomationDirect, [What is a PLC?](https://library.automationdirect.com/what-is-a-plc/), on the processor, scan and I/O modules.
[^bus]: ABB, [I/O bus: Bus cycle task](https://help.plc.abb.com/buscycle_task_general.html), on when a task reads and writes buffered data and when the hardware exchanges it.
[^iec]: International Electrotechnical Commission, [IEC 61131-3:2025, *Programmable controllers – Part 3: Programming languages*](https://webstore.iec.ch/en/publication/68533).
[^addresses]: CODESYS, [Addresses](https://content.helpme-codesys.com/en/CODESYS%20Development%20System/_cds_operands_addresses.html), on input and output bit addresses.
[^graphics]: Beckhoff, [FBD/LD/IL](https://infosys.beckhoff.com/content/1033/tc3_plc_intro/2526631051.html), on signal flow in function block and ladder diagrams.
[^s7]: Siemens, [*S7-1200 Programmable Controller System Manual*](https://cache.industry.siemens.com/dl/files/302/109977302/att_1307432/v1/s71200_system_manual_en-US.pdf), on memory, cyclic program execution, hardware configuration and S7-1200 signal modules.
[^io]: AutomationDirect, [Sinking and Sourcing Concepts](https://library.automationdirect.com/sinking-sourcing-concepts/), on field wiring and power supplies.
[^cx]: Beckhoff, [CX1020 and CX1030 System Overview](https://infosys.beckhoff.com/content/1033/cx1020_cx1030_hw/1489416715.html) and [CX1020 Technical Data](https://infosys.beckhoff.com/content/1033/cx1020_cx1030_hw/1489419659.html).
[^logix]: Rockwell Automation, [Compact 5000 I/O Modules](https://www.rockwellautomation.com/en-us/products/hardware/i-o/5069-compact-5000-i-o.html), on local and distributed I/O for the CompactLogix 5380.
[^remote]: Siemens, [*ET 200M Operating Instructions*](https://cache.industry.siemens.com/dl/files/798/1142798/att_859626/v1/et200M_operating_instructions_en-US_en-US.pdf#page=36), on the IM 153-1 adapter and a separate controller linked over PROFIBUS DP.
[^twincat]: Beckhoff, [Your first TwinCAT 3 PLC project](https://infosys.beckhoff.com/content/1033/tc3_plc_intro/2525041803.html) and [Linking variables](https://infosys.beckhoff.com/content/1033/cx8180_hw/5115677067.html).
[^studio]: Rockwell Automation, [About Logix Designer project components](https://www.rockwellautomation.com/en-us/docs/studio-5000-logix-designer/39-00/contents-ditamap/studio-5000-logix-designer/about_rsl5k_project_components.html) and [Logix Designer Instruction Set](https://www.rockwellautomation.com/en-us/docs/studio-5000-logix-designer/39-00/contents-ditamap/instruction-set/logix-designer-instruction-set.html).
