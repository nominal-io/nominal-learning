# What is a PLC?

{.lead}
A programmable logic controller (PLC) is an industrial computer built to control machines. It reads what's happening at the machine, runs the logic you give it, and sends commands back through its outputs.[^plc]

You load the program from a computer, but the code runs on the PLC. While the PLC is in Run mode, its processor (CPU) runs the stored logic over and over. The software that runs the logic is called the PLC runtime. Your programming computer doesn't need to stay connected.[^s7][^twincat]

## What makes a PLC different

PLCs look different from the computer you're using to read this article, but a desktop can run the same control logic.

> _"Why do we use them then?"_

A typical desktop needs a separate interface to read a sensor's electrical signal or switch a circuit. A PLC is built to connect to that equipment through its input and output (I/O) channels. It's also designed for industrial conditions. A CompactLogix 5380, for example, mounts inside a control enclosure and has specified operating limits for temperature and vibration.[^plc][^io][^plc-environment]

The PLC runtime can schedule a task to run at regular intervals. If the task finishes on time, the logic runs on a predictable schedule. The time from a change at the sensor to a change at the output also depends on when the I/O hardware updates. An industrial PC such as the Beckhoff CX can fill the same role when it runs a PLC runtime and connects to machine I/O.[^task-timing][^bus][^cx]

## Where the wires connect

Follow a sensor wire back from the machine. It can land on the PLC itself, on a module beside it, or at an I/O station across the network. One PLC can use more than one of these arrangements.[^s7][^logix]

### Integrated I/O

Look for terminals on the CPU unit itself. That's integrated I/O. If the unit has the channels you need, you can wire the sensors and loads right to it.[^s7]

```{figure} plc-figures/siemens-s7-1200.jpg
:width: 460px
:align: center
:alt: Siemens S7-1200 1214C with rows of input and output indicators on the wide CPU unit and two narrower modules to its right.

**Siemens SIMATIC S7-1200, CPU 1214C DC/DC/DC.** The wide CPU unit has built-in input and output channels. The two units to its right add digital outputs (SM 1222) and analog outputs (SM 1232).[^s7] [Photo by UlrichAAB](https://commons.wikimedia.org/wiki/File:Simatic_S7-1200.JPG), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), resized.
```

### Expansion I/O

Expansion modules give you more channels right beside the CPU. You wire the devices to the modules, and the CPU exchanges values with them through a shared connection, like a rack backplane or connectors that join adjacent modules.[^cx][^logix]

```{figure} plc-figures/beckhoff-cx1020.jpg
:width: 460px
:align: center
:alt: Beckhoff CX1020 with Ethernet jacks at left, a finned CPU module in the middle and a row of I/O terminals at right.

**Beckhoff CX1020.** This rail-mounted embedded PC can run the TwinCAT PLC runtime. The two Ethernet jacks sit to the left of the finned CPU housing. The power supply module on the right connects the CPU to the row of I/O terminals.[^cx] [Photo by Beckhoff Automation GmbH](https://commons.wikimedia.org/wiki/File:Embedded-PC_Beckhoff_CX1020.jpg), [CC BY-SA 3.0 DE](https://creativecommons.org/licenses/by-sa/3.0/de/).
```

### Remote I/O

If the sensors are at the far end of a machine, you can put an I/O station near them instead of running every wire back to the PLC. The station's network adapter sends input values to the PLC and receives output commands from it. The program still runs on the PLC.[^remote][^logix]

```{figure} plc-figures/siemens-et-200m-remote-io.jpg
:width: 460px
:align: center
:alt: Remote I/O station with a Siemens power supply at left, a purple network cable plugged into the IM 153-1 adapter in the middle, and a digital input module beside it.

**Siemens SIMATIC ET 200M remote station.** The purple PROFIBUS cable plugs into the IM 153-1 adapter, next to the digital input module labeled DI. The photo shows the remote station, not the PLC.[^remote] [Photo by Alf van Beem](https://commons.wikimedia.org/wiki/File:Siemens_PS307_%26_ET_200M_%26_DI_%26_Profibus.JPG), [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), resized.
```

The same idea works over EtherNet/IP with an Allen-Bradley [CompactLogix 5380](https://www.rockwellautomation.com/en-us/products/hardware/programmable-controllers/compactlogix-5380-controllers.html). The [5069-AENTR adapter](https://www.rockwellautomation.com/en-us/products/details.5069-AENTR.html) connects the Compact 5000 I/O modules at the remote station to the network. [Rockwell's diagram](https://literature.rockwellautomation.com/idc/groups/literature/documents/um/5069-um001_-en-p.pdf#page=144) shows the path from the PLC to the station.[^logix]

## The PLC scan cycle

One pass through your control program is a *scan*. Here the PLC reads the inputs, runs your code with the values it just read, then updates the outputs and starts over. That's a simple state machine: finish one step, move to the next.[^plc]

```{image} plc-figures/scan.svg
:width: 380px
:align: center
:alt: Read inputs, run the program, update outputs, then return to read inputs.
```

Say you want a lamp on only when both inputs are true. The PLC reads the first input as true and the second as false. If the second input goes true while your code runs, the code still sees the earlier value and commands the lamp off. If both read true on the next scan, the code commands the lamp on.

## PLC programming languages

In this example, the PLC evaluates the lamp rule every scan, even if neither sensor changes, using the inputs it read on that pass. That's true whether you write the rule in Structured Text, Ladder Diagram or Function Block Diagram. IEC 61131-3 defines all three languages.[^plc][^iec]

### From editor to controller

In the controller's engineering software, you set up a project for your hardware. That's where you link `LeftPart` and `RightPart` to the tray's sensor inputs and `FullLamp` to the lamp output. Build the project and download it to the PLC. The PLC runs it from there.[^s7][^twincat][^studio]

On a Siemens S7-1200, you'd use STEP 7 in TIA Portal. The cyclic block `OB1` can call your logic. In Beckhoff TwinCAT XAE, you assign the program to a PLC task. In Rockwell Studio 5000 Logix Designer, you write the logic in a routine within a program.[^s7][^twincat][^studio]

Switch PLC families and the lamp rule still makes sense. You'll have to set up the new controller's tasks and I/O mappings and check whether it supports the instructions and libraries you used.[^s7][^twincat][^studio]

### Structured Text (ST)

In Structured Text you write declarations and statements. Look at `LeftPart AT %IX0.0 : BOOL` inside `VAR`. It gives the input bit a name and declares it as `BOOL`, a value that can be `TRUE` or `FALSE`. The `AT` ties the name to an I/O address: `%IX` marks an input bit and `%QX` an output bit. Use addresses that match your controller's I/O configuration.[^addresses][^st]

On each scan, `IF` tests the expression `LeftPart AND RightPart`. The operator `:=` writes the value on its right to the variable on its left. One branch writes `TRUE` to `FullLamp`; the other writes `FALSE`. The lamp command depends on the readings for this scan, not on its previous value.[^st]

```{raw} html
:file: plc-examples/tray-indicator.html
```

To command the lamp on when *either* pocket holds a part, change `AND` to `OR`. The wiring stays the same.

### Ladder Diagram (LD)

A ladder rung looks like a relay circuit. Read it from left to right. Each pair of bars is a contact that tests a Boolean variable. The contacts for `LeftPart` and `RightPart` are in series, so both must pass for the rung to be true. The coil on the right writes the rung's result to `FullLamp`.[^graphics]

An editor such as CODESYS highlights the rung using values from the running PLC. That *power flow* is a view of the logic, not a measurement of current through the lamp.[^ladder-monitor] The exhibit slows down one pass through a single rung using inputs you set yourself.

**Try it:** Press **LeftPart** to turn it on, leave **RightPart** off, then select **Cycle** to trace the rung from left to right. The highlight stops at the open contact. Turn **RightPart** on and run another cycle to see the coil go true. Select **Add contact** to put another condition in series.

```{raw} html
<div class="plc-lab" data-plc-exhibit="ladder" hidden></div>
```

:::{div} plc-fallback
```{image} plc-figures/ladder.svg
:width: 540px
:align: center
:alt: One ladder rung with LeftPart and RightPart contacts in series driving the FullLamp coil.
```
:::

### Function Block Diagram (FBD)

In a Function Block Diagram, you connect output pins to input pins. Each pin has a data type. Here the two `AND` inputs take `BOOL` values from the sensors, and the output sends a `BOOL` result to `FullLamp`. A numeric pin could instead carry a measurement into a comparison.[^graphics][^fbd-order]

Logix Designer uses those connections to work out execution order: a block produces a value before another block uses it. Moving a block doesn't change that dependency; rewiring it can.[^fbd-order] This exhibit uses only Boolean logic and evaluates it on demand instead of showing live values from a PLC.

In a network-based editor like TwinCAT, you lay out blocks in numbered rows called networks. Here you can place blocks anywhere on the canvas.[^graphics]

**Try it:** Make either sensor turn on the lamp. Choose **OR** in the **Node** menu and select **Add node**. Drag each sensor's **OUT** to one of the new block's inputs, **A** and **B**, or select the pins in the same order. Connect the **OR** block's **OUT** to **A** on `FullLamp` to replace its old connection. Check just one sensor and select **Cycle** to see the lamp command go true.

```{raw} html
<div class="plc-lab" data-plc-exhibit="fbd" hidden></div>
```

:::{div} plc-fallback
```{image} plc-figures/function-block.svg
:width: 540px
:align: center
:alt: Illustrated function block editor with LeftPart and RightPart connected to an AND block whose output is FullLamp.
```
:::

## Questions

### What does a PLC do?

It reads what's happening at the machine, runs the logic you give it, and sends commands back through its outputs.[^plc]

### What is a PLC scan?

A scan is one pass through the control program. The PLC reads the inputs, runs your code with the values it just read, then updates the outputs and starts over.[^plc]

### What is the difference between integrated, expansion and remote I/O?

Integrated I/O is the terminals on the CPU unit itself.[^s7] Expansion modules add channels beside the CPU.[^cx][^logix] A remote I/O station sits near the sensors and exchanges values with the PLC over a network.[^remote][^logix]

### What is the difference between Structured Text, Ladder Diagram and Function Block Diagram?

In Structured Text you write declarations and statements.[^st] A ladder rung looks like a relay circuit, with contacts that test Boolean variables and a coil that writes the result. In a Function Block Diagram you connect output pins to input pins.[^graphics] IEC 61131-3 defines all three languages.[^iec]

### Does the programming computer need to stay connected to a PLC?

No. You load the program from a computer, but the code runs on the PLC.[^s7][^twincat]

## Further reading

- [Feedback control basics](../introduction-to-control.md) covers the open and closed loops a controller runs.
- [Control loops in practice](../control.md) covers how fast a control loop should run.
- [Choosing an industrial communication protocol](../communications-and-networking/choosing-an-industrial-communication-protocol.md) compares EtherNet/IP, PROFINET, ADS, OPC UA and MQTT.
- [Instrumentation diagrams and tags](../process-instrumentation/instrumentation-diagrams.md) covers how instruments and controllers appear on a P&ID.

## References

[^plc]: AutomationDirect, [What is a PLC?](https://library.automationdirect.com/what-is-a-plc/), on the processor, scan and I/O modules.
[^bus]: ABB, [I/O bus: Bus cycle task](https://help.plc.abb.com/buscycle_task_general.html), on when a task reads and writes buffered data and when the hardware exchanges it.
[^iec]: International Electrotechnical Commission, [IEC 61131-3:2025, *Programmable controllers – Part 3: Programming languages*](https://webstore.iec.ch/en/publication/68533).
[^addresses]: CODESYS, [Addresses](https://content.helpme-codesys.com/en/CODESYS%20Development%20System/_cds_operands_addresses.html), on input and output bit addresses.
[^st]: Beckhoff, [Declaring variables](https://infosys.beckhoff.com/content/1033/tc3_plc_intro/2526557579.html) and [Structured Text (ST)](https://infosys.beckhoff.com/content/1033/tcplccontrol/925248523.html), on declarations, Boolean expressions and assignments.
[^graphics]: Beckhoff, [FBD/LD/IL](https://infosys.beckhoff.com/content/1033/tc3_plc_intro/2526631051.html), on signal flow in function block and ladder diagrams.
[^ladder-monitor]: CODESYS, [Monitoring](https://content.helpme-codesys.com/en/CODESYS%20LD%20FBD/_cds_using_monitoring_in_pous.html), on displaying live ladder values.
[^fbd-order]: Rockwell Automation, [*Logix 5000 Controllers Function Block Diagram*](https://literature.rockwellautomation.com/idc/groups/literature/documents/pm/1756-pm009_-en-p.pdf#page=13), on typed connections and block execution order.
[^s7]: Siemens, [*S7-1200 Programmable Controller System Manual*](https://support.industry.siemens.com/cs/ww/en/view/109977302), on memory, cyclic program execution, hardware configuration and S7-1200 signal modules.
[^io]: AutomationDirect, [Sinking and Sourcing Concepts](https://library.automationdirect.com/sinking-sourcing-concepts/), on field wiring and power supplies.
[^cx]: Beckhoff, [CX1020 and CX1030 System Overview](https://infosys.beckhoff.com/content/1033/cx1020_cx1030_hw/1489416715.html) and [CX1020 Technical Data](https://infosys.beckhoff.com/content/1033/cx1020_cx1030_hw/1489419659.html).
[^logix]: Rockwell Automation, [Compact 5000 I/O Modules](https://www.rockwellautomation.com/en-us/products/hardware/i-o/5069-compact-5000-i-o.html), on local and distributed I/O for the CompactLogix 5380.
[^remote]: Siemens, [*ET 200M Operating Instructions*](https://cache.industry.siemens.com/dl/files/798/1142798/att_859626/v1/et200M_operating_instructions_en-US_en-US.pdf#page=36), on the IM 153-1 adapter and a separate controller linked over PROFIBUS DP.
[^twincat]: Beckhoff, [Your first TwinCAT 3 PLC project](https://infosys.beckhoff.com/content/1033/tc3_plc_intro/2525041803.html) and [Linking variables](https://infosys.beckhoff.com/content/1033/cx8180_hw/5115677067.html).
[^studio]: Rockwell Automation, [About Logix Designer project components](https://www.rockwellautomation.com/en-us/docs/studio-5000-logix-designer/39-00/contents-ditamap/studio-5000-logix-designer/about_rsl5k_project_components.html) and [Logix Designer Instruction Set](https://www.rockwellautomation.com/en-us/docs/studio-5000-logix-designer/39-00/contents-ditamap/instruction-set/logix-designer-instruction-set.html).
[^plc-environment]: Rockwell Automation, [*CompactLogix 5380 Controllers Installation Instructions*](https://literature.rockwellautomation.com/idc/groups/literature/documents/in/5069-in013_-en-p.pdf#page=3) and [*CompactLogix 5380 Controllers Product Profile*](https://literature.rockwellautomation.com/idc/groups/literature/documents/pp/5069-pp003_-en-p.pdf#page=3), on enclosure and environmental ratings.
[^task-timing]: Beckhoff, [Tasks](https://infosys.beckhoff.com/content/1033/tc3_grundlagen/17677068555.html) and [TwinCAT 3 Real-Time](https://infosys.beckhoff.com/content/1033/te1010_tc3_realtime_monitor/6828869003.html), on cycle times, priorities and overruns.
