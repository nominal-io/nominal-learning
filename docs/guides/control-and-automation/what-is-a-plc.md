# What is a PLC?

{.lead}
A programmable logic controller (PLC) is an industrial computer that runs a machine. Its inputs tell it what's happening at the machine. Its program decides which outputs to turn on or off, or what value to set.[^plc]

At a packing station, a tray holds two parts, one in each pocket. Each pocket has a sensor wired to a PLC input. A green lamp connects to an output. The packer wants the lamp on when both parts are in place and off when either pocket is empty.

## What's inside a PLC?

The central processing unit (CPU) is the processor. It runs the PLC runtime, the software that schedules your control program and exchanges its input and output values with the hardware. To change the machine's behavior, you edit the program on a computer and download it to the controller. The controller keeps a copy in memory that survives loss of power. It also uses working memory for values that change while it runs, such as the latest sensor reading or the count of packed trays.[^plc][^bus][^s7]

The controller's electronics need a power supply. Field devices, such as sensors and lamps, also need power. The two can use the same supply if the hardware supports it. An input circuit senses a signal. An output circuit switches power to a load or sends a command to another device. The program sees values, not the current flowing through the wires.[^io][^s7]

At the packing station, each sensor can send a 24 V DC signal to its own digital input. The input circuit interprets the signal as on or off, which the program reads as `TRUE` or `FALSE`. The lamp uses a digital output. When the program sets it to `TRUE`, the output switches the lamp circuit on. An analog input instead turns a range of voltages or currents into numbers. A pressure transmitter can send a 4–20 mA signal, for example, and the program scales the reading to pressure units.[^io][^s7]

## Where the wires connect

Inputs and outputs (I/O) may share the same housing as the CPU. **Integrated I/O** has terminals on the CPU unit itself. **Local expansion I/O** adds terminals in separate modules. Those modules exchange values with the CPU over an internal connection, such as a rack backplane or a bus that passes from one module to the next.[^s7][^cx][^logix]

```{figure} plc-figures/siemens-s7-1200.jpg
:width: 460px
:align: center
:alt: Siemens S7-1200 1214C with rows of input and output indicators on the wide CPU unit and two narrower modules to its right.

**Siemens SIMATIC S7-1200, CPU 1214C DC/DC/DC.** The wide CPU unit has built-in input and output channels. The two units to its right add digital outputs (SM 1222) and analog outputs (SM 1232).[^s7] [Photo by UlrichAAB](https://commons.wikimedia.org/wiki/File:Simatic_S7-1200.JPG), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), resized.
```

```{figure} plc-figures/beckhoff-cx1020.jpg
:width: 460px
:align: center
:alt: Beckhoff CX1020 with Ethernet jacks at left, a finned CPU module in the middle and a row of I/O terminals at right.

**Beckhoff CX1020.** This rail-mounted embedded PC can run the TwinCAT PLC runtime. The two Ethernet jacks sit to the left of the finned CPU housing. The power supply module on the right connects the CPU to the row of I/O terminals.[^cx] [Photo by Beckhoff Automation GmbH](https://commons.wikimedia.org/wiki/File:Embedded-PC_Beckhoff_CX1020.jpg), [CC BY-SA 3.0 DE](https://creativecommons.org/licenses/by-sa/3.0/de/).
```

```{figure} plc-figures/allen-bradley-compactlogix.jpg
:width: 350px
:align: center
:alt: Open cabinet with a CompactLogix controller at the left end of a horizontal row of modules, wired terminal blocks above and below, and a laptop in front.

**Allen-Bradley CompactLogix.** The CPU is at the left end of the row of gray modules, where the blue Ethernet cable plugs in. CompactLogix 1769-L3x systems place the CPU, power supply and local I/O on the same bus.[^logix] See [Rockwell's 1769-L35E product photo](https://www.rockwellautomation.com/en-us/products/details.1769-L35e.html) for a close-up of a CPU from that family. [Cabinet photo by sirdle](https://commons.wikimedia.org/wiki/File:PLC_Control_Panel.jpg), [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/).
```

**Remote I/O** puts the terminals at a separate station, which can be closer to the machine. You still wire the sensors and loads to those terminals. A network adapter sends input values back to the PLC and receives output commands over an industrial network. A PLC's communication ports can also connect to a programming computer or an operator screen. Those ports exchange messages instead of sensing a voltage on a sensor wire.[^remote][^s7]

## What happens in a scan

Picture a PLC running one program in a loop. One trip around the loop is a *scan*. The PLC takes a snapshot of the inputs, runs the program using those values, then updates the outputs. Other controllers can exchange data with their input and output hardware on a separate schedule.[^plc][^bus]

```{image} plc-figures/scan.svg
:width: 380px
:align: center
:alt: Read inputs, run the program, update outputs, then return to read inputs.
```

Suppose the left pocket is full. The PLC reads the right pocket as empty, then the packer puts the second part in before the program runs. The lamp stays off for this scan: the program still sees the snapshot with one part. On the next scan it sees both and turns the lamp on.

## How the program is written

IEC 61131-3 defines both text and graphical languages for PLCs.[^iec] The packing station needs only one rule, whether you write it as text or draw it.

**Structured Text (ST).** In this program, `AT` ties each name to a single input bit (`%IX`) or output bit (`%QX`). The addresses here belong to the example. On a machine they must match its input and output configuration.[^addresses]

```{raw} html
:file: plc-examples/tray-indicator.html
```

{download}`Download the Structured Text program <plc-examples/tray-indicator.st>`.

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
[^s7]: Siemens, [*S7-1200 Programmable Controller System Manual*](https://cache.industry.siemens.com/dl/files/302/109977302/att_1307432/v1/s71200_system_manual_en-US.pdf), §5.1 on memory, §12 on communication and Appendix A on CPU 1214C and signal modules.
[^io]: AutomationDirect, [Sinking and Sourcing Concepts](https://library.automationdirect.com/sinking-sourcing-concepts/), on field wiring and power supplies.
[^cx]: Beckhoff, [CX1020 and CX1030 System Overview](https://infosys.beckhoff.com/content/1033/cx1020_cx1030_hw/1489416715.html) and [CX1020 Technical Data](https://infosys.beckhoff.com/content/1033/cx1020_cx1030_hw/1489419659.html).
[^logix]: Rockwell Automation, [*1769 CompactLogix Controllers User Manual*](https://literature.rockwellautomation.com/idc/groups/literature/documents/um/1769-um011_-en-p.pdf), on the controller, power supply and local I/O.
[^remote]: Beckhoff, [EK1100 EtherCAT Coupler](https://www.beckhoff.com/en-us/products/i-o/ethercat-terminals/ek-ec1xxx-bk1xx0-ethercat-coupler/ek1100.html), an example of a remote I/O adapter.
