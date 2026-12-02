# What is a PLC?

{.lead}
A programmable logic controller (PLC) is an industrial computer that runs a machine. Its inputs tell it what's happening at the machine. Its program decides which outputs to turn on or off, or what value to set.[^plc]

At a packing station, a tray holds two parts, one in each pocket. Each pocket has a sensor wired to a PLC input. A green lamp connects to an output. The packer wants the lamp on when both parts are in place and off when either pocket is empty.

The sensors don't power the lamp. Each input gives the processor a value it can use in a program: `TRUE` for a part and `FALSE` for an empty pocket. The processor runs the program stored in memory, and the output switches the lamp. These are digital signals, with two possible states. A PLC can also read an analog input, such as the pressure measured by a transmitter.[^plc]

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

```text
PROGRAM TrayIndicator
VAR
    LeftPart  AT %IX0.0 : BOOL;
    RightPart AT %IX0.1 : BOOL;
    FullLamp  AT %QX0.0 : BOOL;
END_VAR

IF LeftPart AND RightPart THEN
    FullLamp := TRUE;
ELSE
    FullLamp := FALSE;
END_IF;
END_PROGRAM
```

If the packer wants the lamp on when *either* pocket holds a part, change `AND` to `OR`. The wiring stays the same.

**Ladder Diagram (LD).** Read the horizontal line, or *rung*, from left to right. Each pair of bars is a contact that passes a true value only when its named input is true. With the contacts in series, both must pass for the coil at the right to set `FullLamp` to true.[^graphics]

```{image} plc-figures/ladder.svg
:alt: One ladder rung with LeftPart and RightPart contacts in series driving the FullLamp coil.
```

**Function Block Diagram (FBD).** The lines in a function block editor carry values from one element to the next. Here the two sensor values feed an `AND` block. Its one output supplies the value of `FullLamp`.[^graphics]

```{image} plc-figures/function-block.svg
:alt: Illustrated function block editor with LeftPart and RightPart connected to an AND block whose output is FullLamp.
```

## References

[^plc]: AutomationDirect, [What is a PLC?](https://library.automationdirect.com/what-is-a-plc/), on the processor, scan and I/O modules.
[^bus]: ABB, [I/O bus: Bus cycle task](https://help.plc.abb.com/buscycle_task_general.html), on when a task reads and writes buffered data and when the hardware exchanges it.
[^iec]: International Electrotechnical Commission, [IEC 61131-3:2025, *Programmable controllers – Part 3: Programming languages*](https://webstore.iec.ch/en/publication/68533).
[^addresses]: CODESYS, [Addresses](https://content.helpme-codesys.com/en/CODESYS%20Development%20System/_cds_operands_addresses.html), on input and output bit addresses.
[^graphics]: Beckhoff, [FBD/LD/IL](https://infosys.beckhoff.com/content/1033/tc3_plc_intro/2526631051.html), on signal flow in function block and ladder diagrams.
