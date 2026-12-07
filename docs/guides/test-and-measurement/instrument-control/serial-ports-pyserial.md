---
icon: plug
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# 2. Serial ports and pySerial
{.lead}
A serial instrument exchanges bytes with a computer one bit at a time over a UART link, and pySerial is the Python package that opens that link as a file-like object.

{download}`This page as a notebook <serial-ports-pyserial.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses pySerial's `loop://` loopback and a stand-in instrument written on the page, so it requires no hardware.

## Overview

A serial link carries bytes between two devices over one wire per direction plus a common ground. A universal asynchronous receiver-transmitter ({gloss}`UART`) at each end converts bytes to a stream of bits and back, framing each byte with a start bit and stop bits so the receiver finds the byte boundaries without a shared clock.[^wiki-uart] RS-232 remains in use in scientific instruments as a short-range, low-speed wired link, and USB-to-UART bridges connect such instruments to a computer without an RS-232 port.[^wiki-rs232][^wiki-uart] [pySerial](https://pyserial.readthedocs.io) wraps access to the serial port on Windows, macOS, Linux and BSD behind one class-based interface.[^pyserial-home]

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item}
```{figure} images/Serial-console-cable-D-sub-25-male-and-female-connectors-with-DIP-switches-integrated-0362.jpg
:alt: A grey cable with a 25-pin male D-sub connector labeled TERMINAL at one end and a 25-pin female D-sub connector labeled COMPUTER at the other, each with a row of blue DIP switches on its shell

A serial cable with 25-pin D-sub connectors and DIP switches on both shells. Photo by Raimond Spekking, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Serial_console_cable,_D-sub_25_male_and_female_connectors_with_DIP_switches_integrated-0362.jpg).
```
:::

:::{grid-item}
```{figure} images/FTDI-Cable.jpg
:alt: A black USB cable with a type-A plug at one end and a six-pin socket with colored wires at the other

A USB cable with a six-pin socket, of the kind that connects a USB port to a UART. Photo by oomlout, [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:FTDI_Cable.jpg).
```
:::
::::

## The UART frame

The line idles at logic high. A byte starts with one low start bit, followed by 5 to 8 data bits, an optional parity bit, and one or two high stop bits.[^wiki-uart] The letter K (0x4B) in the common 8N1 format (8 data bits, no parity, 1 stop bit) is one such frame.

```{raw} html
<svg viewBox="0 0 880 215" role="img" aria-label="Voltage-versus-time diagram of one UART frame carrying the byte 0x4B: idle high, a low start bit, data bits 1 1 0 1 0 0 1 0 from D0 to D7, a high stop bit, then idle high" style="width:100%;height:auto;color:inherit;font:15px sans-serif" fill="none" stroke="currentColor" stroke-width="2">
  <path d="M50 70H114V130H178V70H242H306V130H370V70H434V130H498H562V70H626V130H690V70H754H818" stroke-width="3"/>
  <path d="M114 55V205M178 55V205M690 55V205M754 55V205" stroke-dasharray="4 5" opacity=".4" stroke-width="1.5"/>
  <text x="30" y="75" text-anchor="end" fill="currentColor" stroke="none" opacity=".7">1</text>
  <text x="30" y="135" text-anchor="end" fill="currentColor" stroke="none" opacity=".7">0</text>
  <text x="82" y="165" text-anchor="middle" fill="currentColor" stroke="none">idle</text>
  <text x="146" y="165" text-anchor="middle" fill="currentColor" stroke="none">start</text>
  <text x="210" y="165" text-anchor="middle" fill="currentColor" stroke="none">D0</text>
  <text x="274" y="165" text-anchor="middle" fill="currentColor" stroke="none">D1</text>
  <text x="338" y="165" text-anchor="middle" fill="currentColor" stroke="none">D2</text>
  <text x="402" y="165" text-anchor="middle" fill="currentColor" stroke="none">D3</text>
  <text x="466" y="165" text-anchor="middle" fill="currentColor" stroke="none">D4</text>
  <text x="530" y="165" text-anchor="middle" fill="currentColor" stroke="none">D5</text>
  <text x="594" y="165" text-anchor="middle" fill="currentColor" stroke="none">D6</text>
  <text x="658" y="165" text-anchor="middle" fill="currentColor" stroke="none">D7</text>
  <text x="722" y="165" text-anchor="middle" fill="currentColor" stroke="none">stop</text>
  <text x="786" y="165" text-anchor="middle" fill="currentColor" stroke="none">idle</text>
  <text x="210" y="190" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">1</text>
  <text x="274" y="190" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">1</text>
  <text x="338" y="190" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">0</text>
  <text x="402" y="190" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">1</text>
  <text x="466" y="190" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">0</text>
  <text x="530" y="190" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">0</text>
  <text x="594" y="190" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">1</text>
  <text x="658" y="190" text-anchor="middle" fill="currentColor" stroke="none" opacity=".7">0</text>
  <text x="440" y="30" text-anchor="middle" fill="currentColor" stroke="none" font-weight="600">0x4B, "K": bits sent least significant first</text>
</svg>
```

Both ends must use the same bit rate (the baud rate), character length, parity and number of stop bits. A mismatch can produce a framing error or a stream of mangled characters.[^wiki-uart] In 8N1 each byte occupies 10 bit times, so a 9600 baud link carries 960 bytes per second.[^wiki-uart]

## Opening a port

`serial.serial_for_url(url)` opens a device name, such as `/dev/ttyUSB0` on Linux or `COM3` on Windows, or a URL, and the pySerial documentation recommends it over constructing `Serial` directly. The defaults are 9600 baud, 8N1 and no read timeout.[^pyserial-api] The command `python -m serial.tools.list_ports` lists the available ports.[^pyserial-tools] The `loop://` URL simulates a loopback connection for testing, so everything written to it returns as received data.[^pyserial-urls]

The `timeout` argument sets how long `read(n)` waits. `None` blocks until `n` bytes arrive, `0` returns at once with whatever is buffered, and a number of seconds returns when `n` bytes are available or the time expires, whichever comes first.[^pyserial-api] `read_until` reads up to a terminator and includes it in the result.[^pyserial-api]

```{code-cell} ipython3
import serial

port = serial.serial_for_url("loop://", baudrate=9600, timeout=0.2)

port.write(b"*IDN?\n")
print("read_until:", port.read_until())  # the terminator is included

port.write(b"abc")
print("read(10):", port.read(10), "after the 0.2 s timeout")
port.close()
```

## A command-response exchange

A command-response instrument stays silent until it receives a complete command, then sends one reply. Both sides agree on where a message ends, for example with a newline terminator, and the SCPI command syntax rides on this exchange.[^scpi-sheet] pySerial delivers bytes and does not interpret them. Parsing and error checks belong to the application or to a library such as PyVISA, covered in [VISA, SCPI and PyVISA](visa-and-pyvisa.md).

A `loop://` port has no second end, so the stand-in `FakeInstrument` below takes a command off the loopback queue and writes its reply into the same queue. Its commands and replies are invented for this page, in the style of [the SCPI commands cheat sheet](../scpi-cheat-sheet.md).

```{code-cell} ipython3
class FakeInstrument:
    """A simulated voltmeter that shares a loopback port with the host."""

    def __init__(self, port):
        self.port = port
        self.volts = 11.998

    def service(self):
        """Take one newline-terminated command off the port and answer it."""
        command = self.port.read_until(b"\n").strip()
        if command == b"*IDN?":
            reply = b"ACME,VM-1,0,1.0"
        elif command == b"MEAS:VOLT?":
            reply = f"{self.volts:.3f}".encode()
        else:
            reply = b'-113,"Undefined header"'
        self.port.write(reply + b"\n")


def query(port, instrument, command):
    """Send a command, let the instrument answer, and read the reply line."""
    port.reset_input_buffer()
    port.write(command + b"\n")
    instrument.service()
    return port.readline().decode().strip()


bench = serial.serial_for_url("loop://", baudrate=9600, timeout=0.5)
meter = FakeInstrument(bench)
for cmd in (b"*IDN?", b"MEAS:VOLT?", b"MEAS:CURR?"):
    print(cmd.decode().ljust(11), "->", query(bench, meter, cmd))
```

The third command is unknown to the stand-in, which returns an error string.

## Serial ports in Nominal

instro, Nominal's library, reaches serial instruments through its `VisaDriver`, which uses PyVISA and pySerial; [Bench bring-up with instro](../bench-bringup.md) shows it in use.[^instro-install]

## Further reading

- [pySerial documentation](https://pyserial.readthedocs.io): the short introduction, the API reference, the URL handlers and the tools.
- [Universal asynchronous receiver-transmitter](https://en.wikipedia.org/wiki/Universal_asynchronous_receiver-transmitter) and [RS-232](https://en.wikipedia.org/wiki/RS-232), Wikipedia.
- [SCPI commands cheat sheet](../scpi-cheat-sheet.md), for the command language that instruments speak over these links.
- [VISA, SCPI and PyVISA](visa-and-pyvisa.md), the next page in the series, on PyVISA's layer above the port.

## References

[^pyserial-home]: pySerial, [pySerial documentation: Overview and Features](https://pyserial.readthedocs.io/en/latest/pyserial.html), Chris Liechti. Accessed 2026-12-07. BSD-style license, see [LICENSE.txt](https://github.com/pyserial/pyserial/blob/master/LICENSE.txt).

[^pyserial-api]: pySerial, [pySerial API](https://pyserial.readthedocs.io/en/latest/pyserial_api.html): the `Serial` constructor and defaults, the timeout modes and `read_until`. Accessed 2026-12-07. BSD-style license.

[^pyserial-urls]: pySerial, [URL Handlers](https://pyserial.readthedocs.io/en/latest/url_handlers.html): the URL schemes accepted by `serial_for_url`, and the `loop://` handler. Accessed 2026-12-07. BSD-style license.

[^pyserial-tools]: pySerial, [Tools](https://pyserial.readthedocs.io/en/latest/tools.html): `serial.tools.list_ports`. Accessed 2026-12-07. BSD-style license.

[^wiki-uart]: [Universal asynchronous receiver-transmitter](https://en.wikipedia.org/wiki/Universal_asynchronous_receiver-transmitter), Wikipedia: UART framing, 8N1 efficiency, mismatched settings and USB-to-UART bridges. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-rs232]: [RS-232](https://en.wikipedia.org/wiki/RS-232), Wikipedia: use in scientific instruments. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^scpi-sheet]: [SCPI commands cheat sheet, with Python examples](../scpi-cheat-sheet.md), Nominal Learning.

[^instro-install]: Nominal, [instro installation](https://instro.nominal.io/installation/) and [VISA transport](https://instro.nominal.io/library/transports/visa/): the PyVISA and pySerial dependencies, and serial settings for ASRL resources. Accessed 2026-12-07.
