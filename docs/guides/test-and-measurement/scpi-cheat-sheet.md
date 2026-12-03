---
description: "A searchable SCPI command cheat sheet with Python (PyVISA) examples: IEEE 488.2 common commands, multimeter, power supply, oscilloscope and switch commands, syntax rules, status registers and error codes."
---

# SCPI commands cheat sheet, with Python examples

{.lead}
SCPI (Standard Commands for Programmable Instruments) is the text command language that test instruments such as multimeters, power supplies and oscilloscopes accept.[^scpi-compliance] This page lists SCPI commands by instrument, each with the Python line that sends it, and covers the syntax, the status registers and the error codes.

## Send a SCPI command from Python

[PyVISA](https://pyvisa.readthedocs.io/en/latest/) is a Python package that sends SCPI commands over GPIB, USB, Ethernet and serial links.[^pyvisa-home] Install it with a backend. `pyvisa-py` is a backend written in Python, and PyVISA also works with the VISA libraries from NI and Keysight.[^pyvisa-install]

```bash
pip install -U pyvisa pyvisa-py
```

```python
import pyvisa

rm = pyvisa.ResourceManager()  # ResourceManager("@py") picks pyvisa-py
print(rm.list_resources())  # a tuple of resource names

inst = rm.open_resource("TCPIP0::192.168.1.20::INSTR")
inst.timeout = 5000  # milliseconds

print(inst.query("*IDN?"))  # query: send a command, then read the answer
inst.write("*RST")  # write: send a command that has no answer
inst.close()
```

`query` is a `write` followed by a `read`.[^pyvisa-communication] The examples on this page use `query` for commands that end in `?` and `write` for the rest.

The resource name tells PyVISA which link the instrument is on:[^pyvisa-names]

| Link | Resource name | Example |
|---|---|---|
| GPIB | `GPIB[board]::primary address[::INSTR]` | `GPIB0::12::INSTR` |
| USB | `USB[board]::manufacturer ID::model code::serial number[::INSTR]` | `USB0::0x1234::125::A22-5::INSTR` |
| Ethernet, VXI-11 | `TCPIP[board]::host address[::LAN device name][::INSTR]` | `TCPIP0::192.168.1.20::INSTR` |
| Ethernet, raw socket | `TCPIP[board]::host address::port::SOCKET` | `TCPIP0::192.168.1.20::5025::SOCKET` |
| Serial | `ASRLboard[::INSTR]` | `ASRL1::INSTR` |

`list_resources()` lists only the names that end in `::INSTR`. Pass `"?*"` to list socket resources too.[^pyvisa-communication]

## SCPI syntax

A SCPI command is a path through a tree of keywords, then its parameters. `MEASure:VOLTage:DC? 10,0.001` asks for a DC voltage measurement on the 10 V range with 1 mV resolution.[^scpi-headers][^scpi-parameters]

| You see | It means | Example |
|---|---|---|
| `:` between keywords | One level down the command tree. | `SYSTem:ERRor?` |
| Capitals, then lowercase | The capitals are the short form. Send the short form or the whole keyword, and nothing in between. Instruments ignore case. | `MEAS` or `MEASURE`, not `MEASU` |
| `?` at the end | A query. The instrument answers with the setting or the reading. | `VOLTage?` |
| `[ ]` around a keyword | An optional keyword. The command works the same without it. | `[SOURce:]VOLTage` |
| `< >` around a parameter | A value you supply. | `VOLTage <volts>` |
| `\|` between parameters | A choice of one. | `OUTPut ON\|OFF` |
| `,` between parameters | More than one parameter. | `CONFigure:VOLTage:DC 10,0.001` |
| `;` between commands | Several commands in one message. The next command starts at the level of the one before it. | `FREQuency:STARt 3 MHZ;STOP 5 MHZ` |
| `;:` between commands | The next command starts at the root of the tree. | `VOLTage 5;:OUTPut ON` |
| `*` at the start | A common command from IEEE 488.2, the same on every instrument. | `*IDN?` |
| `MIN`, `MAX` | The smallest and largest values the setting accepts. `VOLTage? MAX` asks what the largest is. | `VOLTage MAX` |
| A unit after a number | A unit with an optional multiplier. Without one, the instrument uses its default unit. | `FREQuency 3 MHZ` |
| `ON`, `OFF`, `1`, `0` | A Boolean. Queries answer `1` or `0`, never `ON` or `OFF`. | `OUTPut ON` |
| A number after a keyword | Which channel or copy of a function. No number means 1. | `TRIGger1` is `TRIGger` |
| `(@...)` | A channel list. A colon gives a range. | `(@1,3,4:6)` |

The short form is the first four letters of the keyword, or the first three when the fourth is a vowel and the keyword is longer than four letters. `SWEep` shortens to `SWE`, and `FREE` stays `FREE`.[^scpi-headers]

## Try it on a simulated power supply

```{raw} html
<div class="scpi-console" data-scpi-console hidden></div>
```

This power supply is simulated in your browser, so nothing here needs an instrument. It's a 30 V, 5 A supply connected to a 10 Ω resistor, and it accepts `VOLTage`, `CURRent`, `OUTPut`, `MEASure:VOLTage?`, `MEASure:CURRent?`, `SYSTem:ERRor?` and the common commands. It follows the syntax rules above, so `VOLTA 5` adds error -113 to the error queue. Each command also shows the PyVISA line that sends it.

To run SCPI code in Python without an instrument, use [pyvisa-sim](https://pyvisa.readthedocs.io/projects/pyvisa-sim/en/latest/), a PyVISA backend that simulates instruments from a YAML file.[^pyvisa-sim] [Industrial communications](../communications.md) runs an exchange against one.

## Command reference

The common commands and the error codes come from the SCPI standard. The commands for each kind of instrument come from one manufacturer's manual, named in each section. Other instruments differ, and a SCPI instrument's manual lists the commands it accepts.[^scpi-compliance]

```{raw} html
<div class="scpi-finder" data-scpi-finder hidden></div>
```

### Common commands

Every SCPI instrument accepts these IEEE 488.2 common commands.[^scpi-compliance] `*TRG`, `*SAV`, `*RCL` and `*OPT?` are optional in IEEE 488.2, and the descriptions of those four are from a Keysight multimeter.[^truevolt]

:::{div} scpi-ref
| Command | What it does | Python |
|---|---|---|
| `*IDN?` | Identify the instrument. The answer has four fields: manufacturer, model, serial number and firmware version. | `inst.query("*IDN?")` |
| `*RST` | Reset the instrument to a known configuration. Leaves the status registers and the error queue alone. | `inst.write("*RST")` |
| `*CLS` | Clear the status event registers and the error queue. Leaves the enable registers alone. | `inst.write("*CLS")` |
| `*OPC?` | Answer `1` once no operation is pending. | `inst.query("*OPC?")` |
| `*OPC` | Set bit 0 of the standard event status register once no operation is pending. | `inst.write("*OPC")` |
| `*WAI` | Run no further commands until no operation is pending. | `inst.write("*WAI")` |
| `*ESR?` | Read the standard event status register, which clears it. | `int(inst.query("*ESR?"))` |
| `*ESE <mask>` | Choose which standard event bits set bit 5 of the status byte. | `inst.write("*ESE 60")` |
| `*STB?` | Read the status byte. | `int(inst.query("*STB?"))` |
| `*SRE <mask>` | Choose which status byte bits request service. | `inst.write("*SRE 32")` |
| `*TST?` | Run a self-test and return the result. | `inst.query("*TST?")` |
| `*TRG` | Trigger the instrument, when its trigger source is the bus. | `inst.write("*TRG")` |
| `*SAV <n>` | Save the instrument's settings in memory location `<n>`. | `inst.write("*SAV 1")` |
| `*RCL <n>` | Recall the settings from memory location `<n>`. | `inst.write("*RCL 1")` |
| `*OPT?` | List the installed options. | `inst.query("*OPT?")` |
:::

### Errors and status

Every SCPI instrument also accepts these commands.[^scpi-compliance][^scpi-errors]

:::{div} scpi-ref
| Command | What it does | Python |
|---|---|---|
| `SYSTem:ERRor[:NEXT]?` | Read the oldest error and remove it from the error queue. Answers `0,"No error"` when the queue is empty. | `inst.query("SYSTem:ERRor?")` |
| `SYSTem:VERSion?` | The version of SCPI the instrument follows, such as `1999.0`. | `inst.query("SYSTem:VERSion?")` |
| `STATus:OPERation:CONDition?` | What the instrument is doing now, such as measuring or waiting for a trigger. | `int(inst.query("STATus:OPERation:CONDition?"))` |
| `STATus:OPERation[:EVENt]?` | Operation conditions that have changed since the last read. | `int(inst.query("STATus:OPERation?"))` |
| `STATus:OPERation:ENABle <mask>` | Choose which operation events reach the status byte. | `inst.write("STATus:OPERation:ENABle 16")` |
| `STATus:QUEStionable:CONDition?` | Conditions that make the data questionable now. | `int(inst.query("STATus:QUEStionable:CONDition?"))` |
| `STATus:QUEStionable[:EVENt]?` | Questionable conditions that have changed since the last read. | `int(inst.query("STATus:QUEStionable?"))` |
| `STATus:QUEStionable:ENABle <mask>` | Choose which questionable events reach the status byte. | `inst.write("STATus:QUEStionable:ENABle 1")` |
| `STATus:PRESet` | Preset the SCPI status registers, so the error queue reports only errors. | `inst.write("STATus:PRESet")` |
:::

### Digital multimeter

`MEASure`, `CONFigure`, `READ?`, `FETCh?` and `INITiate` are part of SCPI.[^scpi-measure] The rest of these commands are from the Keysight Truevolt multimeters (34460A, 34461A, 34465A and 34470A).[^truevolt]

:::{div} scpi-ref
| Command | What it does | Python |
|---|---|---|
| `MEASure:VOLTage:DC?` | Configure for DC voltage, take a reading and return it. | `float(dmm.query("MEASure:VOLTage:DC?"))` |
| `MEASure:VOLTage:AC?` | Measure AC voltage. | `float(dmm.query("MEASure:VOLTage:AC?"))` |
| `MEASure:CURRent:DC?` | Measure DC current. | `float(dmm.query("MEASure:CURRent:DC?"))` |
| `MEASure:RESistance?` | Measure resistance with two wires. | `float(dmm.query("MEASure:RESistance?"))` |
| `MEASure:FRESistance?` | Measure resistance with four wires. | `float(dmm.query("MEASure:FRESistance?"))` |
| `MEASure:FREQuency?` | Measure frequency. | `float(dmm.query("MEASure:FREQuency?"))` |
| `MEASure:CONTinuity?` | Measure continuity. | `float(dmm.query("MEASure:CONTinuity?"))` |
| `MEASure:DIODe?` | Run a diode test. | `float(dmm.query("MEASure:DIODe?"))` |
| `CONFigure:VOLTage:DC <range>,<resolution>` | Set up a DC voltage measurement without taking it. | `dmm.write("CONFigure:VOLTage:DC 10,0.001")` |
| `READ?` | Start a measurement with the current setup, wait for it and return the readings. | `float(dmm.query("READ?"))` |
| `INITiate` | Start a measurement and return at once. The readings stay in the instrument. | `dmm.write("INITiate")` |
| `FETCh?` | Return the readings from the last `INITiate`, without measuring again. | `dmm.query_ascii_values("FETCh?")` |
| `ABORt` | Stop a measurement in progress. | `dmm.write("ABORt")` |
| `[SENSe:]VOLTage:DC:RANGe <range>` | Set a fixed range. | `dmm.write("VOLTage:DC:RANGe 10")` |
| `[SENSe:]VOLTage:DC:RANGe:AUTO ON\|OFF` | Turn autoranging on or off. | `dmm.write("VOLTage:DC:RANGe:AUTO ON")` |
| `[SENSe:]VOLTage:DC:NPLC <cycles>` | Set the integration time, in power line cycles. | `dmm.write("VOLTage:DC:NPLC 10")` |
| `SAMPle:COUNt <n>` | Take `<n>` readings for each trigger. | `dmm.write("SAMPle:COUNt 100")` |
| `TRIGger:SOURce IMMediate\|EXTernal\|BUS` | Choose what triggers a measurement. | `dmm.write("TRIGger:SOURce BUS")` |
| `TRIGger:COUNt <n>` | Accept `<n>` triggers before returning to idle. | `dmm.write("TRIGger:COUNt 5")` |
| `TRIGger:DELay <seconds>` | Wait between the trigger and the reading. | `dmm.write("TRIGger:DELay 0.5")` |
| `DISPlay:TEXT "<message>"` | Show a message on the front panel. | `dmm.write('DISPlay:TEXT "TEST RUNNING"')` |
:::

### DC power supply

These commands are from the Keysight E36300 series (E36311A, E36312A and E36313A).[^e36300]

:::{div} scpi-ref
| Command | What it does | Python |
|---|---|---|
| `[SOURce:]VOLTage <volts>` | Set the output voltage. | `psu.write("VOLTage 3.3")` |
| `[SOURce:]CURRent <amps>` | Set the current limit. | `psu.write("CURRent 0.5")` |
| `[SOURce:]VOLTage?` | Read back the voltage setting. | `float(psu.query("VOLTage?"))` |
| `OUTPut ON\|OFF` | Turn the output on or off. | `psu.write("OUTPut ON")` |
| `OUTPut?` | Whether the output is on: `1` or `0`. | `int(psu.query("OUTPut?"))` |
| `MEASure:VOLTage?` | Measure the voltage at the output. | `float(psu.query("MEASure:VOLTage?"))` |
| `MEASure:CURRent?` | Measure the current the output delivers. | `float(psu.query("MEASure:CURRent?"))` |
| `INSTrument:NSELect <n>` | Select output `<n>` for the commands that follow. | `psu.write("INSTrument:NSELect 2")` |
| `VOLTage <volts>,(@<channels>)` | Set the voltage of the outputs in a channel list. | `psu.write("VOLTage 3.3,(@1)")` |
| `APPLy <output>,<volts>,<amps>` | Select an output and set its voltage and current in one command. | `psu.write("APPLy CH1,5,1")` |
| `[SOURce:]VOLTage:PROTection <volts>` | Set the overvoltage protection level. | `psu.write("VOLTage:PROTection 6")` |
| `[SOURce:]CURRent:PROTection:STATe ON\|OFF` | Turn overcurrent protection on or off. | `psu.write("CURRent:PROTection:STATe ON")` |
| `OUTPut:PROTection:CLEar` | Clear a tripped protection. | `psu.write("OUTPut:PROTection:CLEar")` |
:::

### Oscilloscope

Oscilloscope commands differ between manufacturers, so this table gives two sets. The first column is from the Keysight InfiniiVision 3000 X-Series, and the second is from the Tektronix 3 Series MDO.[^infiniivision][^tektronix]

:::{div} scpi-ref scpi-wide
| Keysight | Tektronix | What it does | Python, for Keysight |
|---|---|---|---|
| `:AUToscale` | `AUTOSet EXECute` | Set the scales and trigger for the signal automatically. | `scope.write(":AUToscale")` |
| `:RUN` | `ACQuire:STATE RUN` | Start acquiring. | `scope.write(":RUN")` |
| `:STOP` | `ACQuire:STATE STOP` | Stop acquiring. | `scope.write(":STOP")` |
| `:SINGle` | `ACQuire:STOPAfter SEQuence` | Acquire once, then stop. | `scope.write(":SINGle")` |
| `:DIGitize CHANnel1` | | Acquire the channel's waveform, then stop. | `scope.write(":DIGitize CHANnel1")` |
| `:CHANnel1:DISPlay ON\|OFF` | `SELect:CH1 ON\|OFF` | Show or hide a channel. | `scope.write(":CHANnel1:DISPlay ON")` |
| `:CHANnel1:SCALe <volts>` | `CH1:SCAle <volts>` | Set the volts per division. | `scope.write(":CHANnel1:SCALe 0.5")` |
| `:CHANnel1:OFFSet <volts>` | `CH1:OFFSet <volts>` | Set the vertical offset. | `scope.write(":CHANnel1:OFFSet 0")` |
| `:CHANnel1:COUPling AC\|DC` | `CH1:COUPling AC\|DC` | Set the input coupling. | `scope.write(":CHANnel1:COUPling DC")` |
| `:CHANnel1:PROBe <ratio>` | | Set the probe attenuation ratio. | `scope.write(":CHANnel1:PROBe 10")` |
| `:TIMebase:SCALe <seconds>` | `HORizontal:SCAle <seconds>` | Set the seconds per division. | `scope.write(":TIMebase:SCALe 0.001")` |
| `:TRIGger:EDGE:SOURce CHANnel1` | `TRIGger:A:EDGE:SOUrce CH1` | Choose the edge trigger's source. | `scope.write(":TRIGger:EDGE:SOURce CHANnel1")` |
| `:TRIGger:EDGE:LEVel <volts>` | `TRIGger:A:LEVel:CH1 <volts>` | Set the trigger level. | `scope.write(":TRIGger:EDGE:LEVel 1.5")` |
| `:TRIGger:EDGE:SLOPe POSitive\|NEGative` | `TRIGger:A:EDGE:SLOpe RISe\|FALL` | Trigger on a rising or falling edge. | `scope.write(":TRIGger:EDGE:SLOPe POSitive")` |
| `:TRIGger:SWEep AUTO\|NORMal` | `TRIGger:A:MODe AUTO\|NORMal` | Acquire without a trigger, or wait for one. | `scope.write(":TRIGger:SWEep NORMal")` |
| `:MEASure:FREQuency? CHANnel1` | `MEASUrement:IMMed:TYPe FREQuency` | Measure frequency. | `float(scope.query(":MEASure:FREQuency? CHANnel1"))` |
| `:MEASure:VPP? CHANnel1` | `MEASUrement:IMMed:TYPe PK2pk` | Measure peak-to-peak voltage. | `float(scope.query(":MEASure:VPP? CHANnel1"))` |
| `:MEASure:VRMS? CHANnel1` | `MEASUrement:IMMed:TYPe RMS` | Measure RMS voltage. | `float(scope.query(":MEASure:VRMS? CHANnel1"))` |
| `:MEASure:RISetime? CHANnel1` | `MEASUrement:IMMed:TYPe RISe` | Measure rise time. | `float(scope.query(":MEASure:RISetime? CHANnel1"))` |
| | `MEASUrement:IMMed:VALue?` | Read the measurement that `TYPe` chose. | |
| `:WAVeform:SOURce CHANnel1` | `DATa:SOUrce CH1` | Choose the waveform to transfer. | `scope.write(":WAVeform:SOURce CHANnel1")` |
| `:WAVeform:FORMat BYTE\|WORD\|ASCii` | `DATa:ENCdg RIBinary` | Choose how the waveform's points are encoded. | `scope.write(":WAVeform:FORMat BYTE")` |
| `:WAVeform:POINts <n>` | `DATa:STARt 1` and `DATa:STOP <n>` | Choose how many points to transfer. | `scope.write(":WAVeform:POINts 1000")` |
| `:WAVeform:PREamble?` | `WFMOutpre?` | Read the scaling that turns the points into volts and seconds. | `scope.query_ascii_values(":WAVeform:PREamble?")` |
| `:WAVeform:DATA?` | `CURVe?` | Transfer the waveform's points. | `scope.query_binary_values(":WAVeform:DATA?", datatype="B")` |
| `:DISPlay:DATA? PNG` | | Transfer a screenshot. | `scope.query_binary_values(":DISPlay:DATA? PNG", datatype="B", container=bytes)` |
:::

### Function generator

These commands are from the Keysight Trueform 33500B and 33600A waveform generators.[^trueform]

:::{div} scpi-ref
| Command | What it does | Python |
|---|---|---|
| `APPLy:SINusoid <hertz>,<amplitude>,<offset>` | Output a sine wave with this frequency, amplitude and offset, in one command. | `fgen.write("APPLy:SINusoid 1000,2,0")` |
| `[SOURce:]FUNCtion SINusoid\|SQUare\|RAMP\|PULSe\|NOISe\|DC` | Choose the waveform. | `fgen.write("FUNCtion SQUare")` |
| `[SOURce:]FREQuency <hertz>` | Set the frequency. | `fgen.write("FREQuency 1000")` |
| `[SOURce:]VOLTage <amplitude>` | Set the amplitude. | `fgen.write("VOLTage 2")` |
| `[SOURce:]VOLTage:OFFSet <volts>` | Set the DC offset. | `fgen.write("VOLTage:OFFSet 0.5")` |
| `[SOURce:]VOLTage:UNIT VPP\|VRMS\|DBM` | Choose the unit of the amplitude. | `fgen.write("VOLTage:UNIT VPP")` |
| `[SOURce:]FUNCtion:SQUare:DCYCle <percent>` | Set a square wave's duty cycle. | `fgen.write("FUNCtion:SQUare:DCYCle 25")` |
| `[SOURce:]PHASe <angle>` | Set the phase offset. | `fgen.write("PHASe 90")` |
| `OUTPut ON\|OFF` | Turn the output on or off. | `fgen.write("OUTPut ON")` |
| `OUTPut:LOAD <ohms>\|INFinity` | Tell the generator the impedance of the load, so the amplitude it shows is the amplitude at the load. | `fgen.write("OUTPut:LOAD INFinity")` |
| `[SOURce:]BURSt:NCYCles <n>` | Set the number of cycles in each burst. | `fgen.write("BURSt:NCYCles 5")` |
| `[SOURce:]BURSt:STATe ON\|OFF` | Turn burst mode on or off. | `fgen.write("BURSt:STATe ON")` |
| `[SOURce:]FREQuency:STARt <hertz>` | Set the frequency a sweep starts at. | `fgen.write("FREQuency:STARt 100")` |
| `[SOURce:]FREQuency:STOP <hertz>` | Set the frequency a sweep stops at. | `fgen.write("FREQuency:STOP 10000")` |
| `[SOURce:]SWEep:STATe ON\|OFF` | Turn the frequency sweep on or off. | `fgen.write("SWEep:STATe ON")` |
:::

### Electronic load

These commands are from the Keysight EL30000 Series electronic loads.[^el30000] A load turns its input on, where a power supply turns its output on.

:::{div} scpi-ref
| Command | What it does | Python |
|---|---|---|
| `[SOURce:]FUNCtion CURRent\|VOLTage\|POWer\|RESistance` | Choose what the load regulates. | `load.write("FUNCtion CURRent")` |
| `[SOURce:]CURRent <amps>` | Set the current to draw, in constant current mode. | `load.write("CURRent 1.5")` |
| `[SOURce:]VOLTage <volts>` | Set the voltage to hold, in constant voltage mode. | `load.write("VOLTage 5")` |
| `[SOURce:]RESistance <ohms>` | Set the resistance, in constant resistance mode. | `load.write("RESistance 10")` |
| `[SOURce:]POWer <watts>` | Set the power to draw, in constant power mode. | `load.write("POWer 20")` |
| `INPut ON\|OFF` | Turn the input on or off. | `load.write("INPut ON")` |
| `MEASure:VOLTage?` | Measure the voltage at the input. | `float(load.query("MEASure:VOLTage?"))` |
| `MEASure:CURRent?` | Measure the current the load draws. | `float(load.query("MEASure:CURRent?"))` |
| `MEASure:POWer?` | Measure the power the load draws. | `float(load.query("MEASure:POWer?"))` |
:::

### Switch and data acquisition

These commands are from the Keysight DAQ970A and DAQ973A data acquisition systems.[^daq970] A channel number is the slot, then the channel, so 301 is channel 01 of the module in slot 3.

:::{div} scpi-ref
| Command | What it does | Python |
|---|---|---|
| `ROUTe:CLOSe (@<channels>)` | Close the relays on these channels. | `daq.write("ROUTe:CLOSe (@101,103)")` |
| `ROUTe:OPEN (@<channels>)` | Open the relays on these channels. | `daq.write("ROUTe:OPEN (@101,103)")` |
| `ROUTe:CLOSe:EXCLusive (@<channels>)` | Open every channel on the module, then close these. | `daq.write("ROUTe:CLOSe:EXCLusive (@101)")` |
| `ROUTe:CLOSe? (@<channels>)` | Whether each channel is closed: `1` or `0`. | `daq.query_ascii_values("ROUTe:CLOSe? (@101,103)")` |
| `ROUTe:SCAN (@<channels>)` | Choose the channels a scan steps through. | `daq.write("ROUTe:SCAN (@101:110)")` |
| `MEASure:VOLTage:DC? (@<channels>)` | Scan the channels once, measuring DC voltage on each. | `daq.query_ascii_values("MEASure:VOLTage:DC? (@101:110)")` |
| `MEASure:TEMPerature:TCouple? K,(@<channels>)` | Scan the channels once, measuring a type K thermocouple on each. | `daq.query_ascii_values("MEASure:TEMPerature:TCouple? K,(@101:104)")` |
:::

### Error codes

`SYSTem:ERRor?` answers with a number and a message, such as `-113,"Undefined header"`. SCPI defines the negative numbers, and the hundreds digit gives the class. Positive numbers are the instrument's own, and its manual lists them.[^scpi-errors]

:::{div} scpi-ref scpi-errors
| Code | Message | What it means |
|---|---|---|
| `0` | No error | The error queue is empty. |
| `-100` | Command error | The class from -100 to -199: the instrument couldn't parse the command. Sets bit 5 of the standard event status register. |
| `-101` | Invalid character | A keyword or parameter contains a character that isn't allowed there. |
| `-102` | Syntax error | The instrument met a command or data type it doesn't recognize. |
| `-103` | Invalid separator | The instrument expected a separator and found something else, such as a missing semicolon between two commands. |
| `-104` | Data type error | A parameter has the wrong type, such as a string where a number belongs. |
| `-108` | Parameter not allowed | The command got more parameters than it takes. |
| `-109` | Missing parameter | The command got fewer parameters than it needs. |
| `-112` | Program mnemonic too long | A keyword has more than twelve characters. |
| `-113` | Undefined header | The command is well formed, but this instrument doesn't have it. Check the spelling and the keyword's short and long forms. |
| `-114` | Header suffix out of range | The number attached to a keyword is out of range, such as a channel the instrument doesn't have. |
| `-121` | Invalid character in number | A number contains a character that isn't part of a number. |
| `-123` | Exponent too large | A number's exponent is larger than 32000. |
| `-124` | Too many digits | A number has more than 255 digits. |
| `-128` | Numeric data not allowed | The command got a number where it doesn't take one. |
| `-131` | Invalid suffix | The unit after a number is malformed or wrong for this instrument. |
| `-138` | Suffix not allowed | The command got a unit after a number that doesn't take one. |
| `-141` | Invalid character data | A word parameter, such as `MAX` or `ON`, isn't one this command takes. |
| `-148` | Character data not allowed | The command got a word parameter where it doesn't take one. |
| `-151` | Invalid string data | A string is malformed, such as a missing closing quote. |
| `-158` | String data not allowed | The command got a string where it doesn't take one. |
| `-161` | Invalid block data | A block of binary data is malformed, such as one that ends before its stated length. |
| `-168` | Block data not allowed | The command got a block of binary data where it doesn't take one. |
| `-200` | Execution error | The class from -200 to -299: the instrument parsed the command but couldn't run it. Sets bit 4 of the standard event status register. |
| `-211` | Trigger ignored | The instrument got a trigger and wasn't ready for it. |
| `-213` | Init ignored | The instrument got `INITiate` while a measurement was already in progress. |
| `-214` | Trigger deadlock | `READ?` was sent with the trigger source set to `BUS`, so the trigger it waits for can't arrive. |
| `-221` | Settings conflict | The parameter is legal, but not in the instrument's current state. |
| `-222` | Data out of range | The value is outside the range the instrument accepts. |
| `-223` | Too much data | A block, expression or string holds more data than the instrument can take. |
| `-224` | Illegal parameter value | The command takes one of a list of values, and this isn't one of them. |
| `-230` | Data corrupt or stale | The data may be invalid: a new reading started and hasn't finished. |
| `-240` | Hardware error | A hardware problem stopped the command. |
| `-241` | Hardware missing | The command needs hardware that isn't there, such as an option that isn't installed. |
| `-300` | Device-specific error | The class from -300 to -399: an error in the instrument itself. Sets bit 3 of the standard event status register. |
| `-310` | System error | The instrument reports a system error. |
| `-311` | Memory error | The instrument's memory has a physical fault. |
| `-313` | Calibration memory lost | The stored calibration data is lost. |
| `-314` | Save/recall memory lost | The settings stored with `*SAV` are lost. |
| `-315` | Configuration memory lost | The stored configuration is lost. |
| `-350` | Queue overflow | The error queue is full, and an error happened that it couldn't record. |
| `-363` | Input buffer overrun | A serial port's input buffer overflowed, because of missing flow control. |
| `-400` | Query error | The class from -400 to -499: a problem with reading an answer. Sets bit 2 of the standard event status register. |
| `-410` | Query INTERRUPTED | A new command arrived before the answer to the last query was read. |
| `-420` | Query UNTERMINATED | The computer tried to read an answer when no complete query had been sent. |
| `-430` | Query DEADLOCKED | The input and output buffers are both full, so the instrument can't continue. |
| `-440` | Query UNTERMINATED after indefinite response | A query followed, in the same message, one whose answer has no fixed end. |
:::

## Python recipes

### Check for errors

Read the error queue until it's empty. The queue is first in, first out, and each read removes one error.[^scpi-errors]

```python
def check_errors(inst, limit=50):
    """Read the whole error queue, and raise if it held any errors."""
    errors = []
    for _ in range(limit):
        error = inst.query("SYSTem:ERRor?").strip()
        if int(error.split(",")[0]) == 0:
            break
        errors.append(error)
    if errors:
        raise RuntimeError(f"Instrument errors: {errors}")
```

### Wait for an operation to finish

Some commands are overlapped: the instrument starts the next command before they finish. `*OPC?` answers `1` only once no operation is pending, so the next line of Python runs after the measurement is done.[^scpi-compliance] Set the timeout longer than the operation takes.

```python
dmm.timeout = 30_000  # milliseconds
dmm.write("INITiate")
dmm.query("*OPC?")  # waits here until the measurement is done
readings = dmm.query_ascii_values("FETCh?")
```

To keep the program free while it waits, send `*OPC` and poll the standard event status register. `*OPC` sets bit 0 once no operation is pending.[^scpi-compliance][^scpi-errors]

```python
import time

dmm.write("*CLS")
dmm.write("INITiate;*OPC")
while not int(dmm.query("*ESR?")) & 1:
    time.sleep(0.1)
```

### Measure in a loop

`MEASure?` configures the instrument each time it runs. To change a setting between the configuration and the reading, send `CONFigure`, then the setting, then `READ?` for each reading.[^scpi-measure]

```python
dmm.write("CONFigure:VOLTage:DC 10")
dmm.write("VOLTage:DC:NPLC 1")
readings = [float(dmm.query("READ?")) for _ in range(100)]
```

### Read a waveform

An oscilloscope sends a waveform as a block of binary data. `query_binary_values` reads the block's header and returns the points.[^pyvisa-values] The preamble holds the scaling that turns the points into volts and seconds. This example is for the Keysight InfiniiVision 3000 X-Series.[^infiniivision]

```python
import numpy as np

scope.write(":WAVeform:SOURce CHANnel1")
scope.write(":WAVeform:FORMat BYTE")
pre = scope.query_ascii_values(":WAVeform:PREamble?")
points = scope.query_binary_values(":WAVeform:DATA?", datatype="B", container=np.array)

x_increment, x_origin, x_reference = pre[4:7]
y_increment, y_origin, y_reference = pre[7:10]
seconds = (np.arange(points.size) - x_reference) * x_increment + x_origin
volts = (points - y_reference) * y_increment + y_origin
```

### Send SCPI without VISA

Python's `socket` module can send SCPI to an instrument that accepts it on a TCP socket. The Keysight 33500B waveform generators and DAQ970A use port 5025 for SCPI socket sessions.[^trueform][^daq970]

```python
import socket

with socket.create_connection(("192.168.1.20", 5025), timeout=5) as sock:
    sock.sendall(b"*IDN?\n")
    print(sock.makefile().readline().strip())
```

## Status registers

The status byte summarizes the instrument's other registers in eight bits. Read it with `*STB?`, and read the standard event status register with `*ESR?`.[^scpi-status] Enter the number either one returns to see which bits are set.

```{raw} html
<div class="scpi-decoder" data-scpi-decoder hidden></div>
```

The status byte:[^scpi-status][^truevolt]

:::{div} scpi-bits scpi-bits-stb
| Bit | Value | Name | Meaning |
|---|---|---|---|
| 2 | 4 | Error queue | The error queue holds at least one error. |
| 3 | 8 | Questionable data summary | An enabled bit is set in the questionable data register. |
| 4 | 16 | Message available | An answer is waiting in the instrument's output buffer. |
| 5 | 32 | Standard event summary | An enabled bit is set in the standard event status register. |
| 6 | 64 | Master summary | An enabled bit is set in the status byte, so the instrument requests service. |
| 7 | 128 | Operation summary | An enabled bit is set in the operation status register. |
:::

The standard event status register:[^scpi-errors][^truevolt]

:::{div} scpi-bits scpi-bits-esr
| Bit | Value | Name | Meaning |
|---|---|---|---|
| 0 | 1 | Operation complete | No operation is pending, after an `*OPC` command. |
| 1 | 2 | Request control | The instrument asks to become the controller of the GPIB bus. |
| 2 | 4 | Query error | An error from -400 to -499, such as reading an answer when no query was sent. |
| 3 | 8 | Device-specific error | An error from -300 to -399, or a positive error number. |
| 4 | 16 | Execution error | An error from -200 to -299, such as a value out of range. |
| 5 | 32 | Command error | An error from -100 to -199, such as a misspelled command. |
| 6 | 64 | User request | Someone used a front panel control that requests attention. |
| 7 | 128 | Power on | The instrument has been switched on since the register was last read or cleared. |
:::

## Troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| A `VisaIOError` that reports a timeout | PyVISA is waiting for a termination character the instrument didn't send.[^pyvisa-communication] | Set `inst.read_termination` and `inst.write_termination` to the characters in the instrument's manual, such as `"\n"`. |
| A timeout on a slow command or a large transfer | The answer takes longer than the timeout.[^pyvisa-communication] | Raise `inst.timeout`. |
| A timeout on `read` after `write` | The command wasn't a query, so the instrument has no answer to send.[^scpi-errors] | Use `query` only for commands that end in `?`. Read the error queue. |
| `-113,"Undefined header"` | The instrument doesn't have the command, or a keyword isn't in its short or long form.[^scpi-errors][^scpi-headers] | Check the command against the instrument's manual. |
| An error after a `;` | The command after the semicolon started at the level of the one before it.[^scpi-headers] | Start it with a colon: `VOLTage 5;:OUTPut ON`. |
| `-410,"Query INTERRUPTED"` | A command was sent before the last answer was read.[^scpi-errors] | Read the answer to each query before sending the next command. |
| A serial instrument answers with garbage or not at all | The baud rate doesn't match. PyVISA's default is 9600.[^pyvisa-communication] | Set `inst.baud_rate` to the instrument's rate. |
| A socket instrument is missing from `list_resources()` | Only names that end in `::INSTR` are listed by default.[^pyvisa-communication] | Call `rm.list_resources("?*")`, or open the resource by name. |

## Questions

### What is SCPI?

SCPI stands for Standard Commands for Programmable Instruments. It is a standard set of text commands for controlling test instruments, built on IEEE 488.2. A command such as `MEASure:VOLTage:DC?` reads the same on any instrument that follows the standard.[^scpi-compliance][^scpi-headers]

### Are SCPI commands case-sensitive?

No. Instruments accept uppercase and lowercase letters as the same. The mix of cases in a manual shows the short form: `MEASure` can be sent as `MEAS` or `MEASURE`.[^scpi-headers]

### What is the difference between MEASure?, READ? and FETCh?

`MEASure?` configures the instrument, takes a measurement and returns it. `READ?` takes a new measurement with the configuration the instrument already has. `FETCh?` returns the readings from the last measurement without taking a new one.[^scpi-measure]

### What is the difference between SCPI and VISA?

SCPI is the language of the commands. VISA is a standard for the software that carries them to the instrument over GPIB, USB, Ethernet or serial. PyVISA is a Python package that uses VISA to send SCPI commands.[^pyvisa-home]

### What does \*IDN? return?

`*IDN?` returns four comma-separated fields: the manufacturer, the model, the serial number and the firmware version. A Keysight 34461A answers `Keysight Technologies,34461A,` and then its serial number and revision code.[^truevolt]

### What does SCPI error -113 mean?

`-113,"Undefined header"` means the command is well formed but the instrument doesn't have it. The usual fixes are to correct a misspelled keyword, to use the exact short or long form of each keyword, and to check that the instrument's manual lists the command.[^scpi-errors][^scpi-headers]

### Which port does SCPI use over Ethernet?

It depends on the protocol. Keysight instruments such as the 33500B waveform generators and the DAQ970A use TCP port 5025 for SCPI socket sessions and port 5024 for Telnet.[^trueform][^daq970] HiSLIP uses port 4880.[^hislip] A VXI-11 resource name, such as `TCPIP0::192.168.1.20::INSTR`, has no port number.[^pyvisa-names]

### Do all instruments use the same SCPI commands?

No. Every SCPI instrument accepts the IEEE 488.2 common commands, `SYSTem:ERRor?`, `SYSTem:VERSion?` and the `STATus` commands. All other commands are optional, and manufacturers add their own. An instrument's manual lists the commands it accepts.[^scpi-compliance]

### Can I test SCPI code without an instrument?

Yes. pyvisa-sim is a PyVISA backend that simulates instruments from a YAML file, so the same Python code runs with no hardware.[^pyvisa-sim]

## Further reading

- [Industrial communications](../communications.md), on SCPI and VISA next to CAN, serial and Modbus.
- [Bench bring-up with instro](bench-bringup.md), which connects a power supply, a multimeter and an electronic load to Nominal.
- SCPI Consortium, [SCPI-99](https://www.ivifoundation.org/downloads/SCPI/scpi-99.pdf), the full standard, with every command it defines.
- PyVISA, [Communicating with your instrument](https://pyvisa.readthedocs.io/en/latest/introduction/communication.html).

## References

[^scpi-compliance]: SCPI Consortium, ["Standard Commands for Programmable Instruments (SCPI), Volume 1: Syntax and Style"](https://www.ivifoundation.org/downloads/SCPI/scpi-99.pdf), version 1999.0, chapter 4, "SCPI Compliance Criteria", and chapter 10, "\*RST Conditions". Retrieved 2026-12-02.
[^scpi-headers]: SCPI Consortium, ["SCPI, Volume 1: Syntax and Style"](https://www.ivifoundation.org/downloads/SCPI/scpi-99.pdf), version 1999.0, chapter 5, "Notation", and chapter 6, "Program Headers". Retrieved 2026-12-02.
[^scpi-parameters]: SCPI Consortium, ["SCPI, Volume 1: Syntax and Style"](https://www.ivifoundation.org/downloads/SCPI/scpi-99.pdf), version 1999.0, chapter 7, "Parameters", and section 8.3.2, on channel lists. Retrieved 2026-12-02.
[^scpi-status]: SCPI Consortium, ["SCPI, Volume 1: Syntax and Style"](https://www.ivifoundation.org/downloads/SCPI/scpi-99.pdf), version 1999.0, chapter 9, "Status Reporting". Retrieved 2026-12-02.
[^scpi-measure]: SCPI Consortium, ["SCPI, Volume 2: Command Reference"](https://www.ivifoundation.org/downloads/SCPI/scpi-99.pdf), version 1999.0, chapter 3, "Measurement Instructions". Retrieved 2026-12-02.
[^scpi-errors]: SCPI Consortium, ["SCPI, Volume 2: Command Reference"](https://www.ivifoundation.org/downloads/SCPI/scpi-99.pdf), version 1999.0, section 21.8, "SYSTem:ERRor", and chapter 20, "STATus Subsystem". Retrieved 2026-12-02.
[^pyvisa-home]: PyVISA, ["PyVISA: Control your instruments with Python"](https://pyvisa.readthedocs.io/en/latest/). Retrieved 2026-12-02.
[^pyvisa-install]: PyVISA, ["Installation"](https://pyvisa.readthedocs.io/en/latest/introduction/getting.html) and ["Configuring the backend"](https://pyvisa.readthedocs.io/en/latest/introduction/configuring.html). Retrieved 2026-12-02.
[^pyvisa-communication]: PyVISA, ["Communicating with your instrument"](https://pyvisa.readthedocs.io/en/latest/introduction/communication.html) and ["A more complex example"](https://pyvisa.readthedocs.io/en/latest/introduction/resources.html). Retrieved 2026-12-02.
[^pyvisa-names]: PyVISA, ["VISA resource names"](https://pyvisa.readthedocs.io/en/latest/introduction/names.html). Retrieved 2026-12-02.
[^pyvisa-values]: PyVISA, ["Reading and Writing values"](https://pyvisa.readthedocs.io/en/latest/introduction/rvalues.html). Retrieved 2026-12-02.
[^pyvisa-sim]: PyVISA, ["PyVISA-sim: Simulator backend for PyVISA"](https://pyvisa.readthedocs.io/projects/pyvisa-sim/en/latest/). Retrieved 2026-12-02.
[^truevolt]: Keysight, ["Truevolt Series Digital Multimeters Operating and Service Guide"](https://www.keysight.com/content/dam/keysight/en/doc/gate/service-manuals/9018-03876.pdf), for the 34460A, 34461A, 34465A and 34470A, "SCPI Programming Reference". Retrieved 2026-12-02.
[^e36300]: Keysight, ["E36300 Series Programmable DC Power Supplies Programming Guide"](https://www.keysight.com/content/dam/keysight/en/doc/gate/programming-guides/9018-04577.pdf). Retrieved 2026-12-02.
[^infiniivision]: Keysight, ["InfiniiVision 3000 X-Series Oscilloscopes Programmer's Guide"](https://www.keysight.com/content/dam/keysight/en/doc/gate/programming-guides/9018-06894.pdf), version 02.66.0000. Retrieved 2026-12-02.
[^tektronix]: Tektronix, ["3 Series MDO Oscilloscopes Programmer Manual"](https://download.tek.com/manual/3-MDO-Oscilloscope-Programmer-Manual-077149800.pdf), 077-1498-00. Retrieved 2026-12-02.
[^trueform]: Keysight, ["Trueform Series Operating and Service Guide"](https://www.keysight.com/content/dam/keysight/en/doc/gate/service-manuals/9018-03714.pdf), for the 33500B and 33600A waveform generators. Retrieved 2026-12-02.
[^el30000]: Keysight, ["EL30000 Series DC Electronic Loads Programming Guide"](https://www.keysight.com/content/dam/keysight/en/doc/gate/programming-guides/EL34243-90007-Programming-Guide.pdf). Retrieved 2026-12-02.
[^daq970]: Keysight, ["DAQ970A/DAQ973A Data Acquisition System Programming Guide"](https://www.keysight.com/us/en/assets/9018-04756/programming-guides/9018-04756.pdf). Retrieved 2026-12-02.
[^hislip]: IVI Foundation, ["IVI-6.1: High-Speed LAN Instrument Protocol (HiSLIP)"](https://www.ivifoundation.org/downloads/Protocol%20Specifications/IVI-6.1_HiSLIP-2.0-2020-04-23.pdf), revision 2.0, section 2.2. Retrieved 2026-12-02.
