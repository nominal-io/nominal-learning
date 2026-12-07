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
A serial instrument exchanges bytes with a computer one bit at a time over a UART link, and pySerial is the Python package that opens that link as a file-like object with `read` and `write`. The instrument's command language, such as SCPI, is a separate layer on top of those bytes.

{download}`This page as a notebook <serial-ports-pyserial.md>` runs in JupyterLab; see [Running the notebooks](../../notebooks/running.md). Its code uses pySerial's `loop://` loopback and a stand-in instrument written on the page, so it requires no hardware.

## Overview

A serial link carries bytes between two devices over one wire per direction plus a common ground. A universal asynchronous receiver-transmitter ({gloss}`UART`) at each end converts bytes to a stream of bits and back. It sends the bits least significant first and frames each byte with a start bit and one or more stop bits, so the receiver finds the byte boundaries without a shared clock.[^wiki-uart] RS-232 interfaces remain in use in scientific instruments as a short-range, point-to-point, low-speed wired link, and USB-to-UART bridges connect such instruments to a computer without an RS-232 port.[^wiki-rs232][^wiki-uart] [pySerial](https://pyserial.readthedocs.io) wraps access to the serial port on Windows, macOS, Linux and BSD behind one class-based interface.[^pyserial-home]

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

The left cable is titled a serial console cable on Commons. The right cable, titled FTDI Cable there, is of the kind that contains a USB-to-UART bridge chip.[^wiki-uart]

```{code-cell} ipython3
import numpy as np
import serial
```

## The UART frame

The line idles at logic high. A byte starts with one start bit at logic low, followed by 5 to 8 data bits, an optional parity bit, and one or two stop bits at logic high. The start bit gives the receiver a falling edge, and the stop bit guarantees a high level before the next start.[^wiki-uart] The letter K (0x4B) in the common 8N1 format (8 data bits, no parity, 1 stop bit) is one such frame.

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

Both ends must use the same bit rate (the baud rate), character length, parity and number of stop bits. A mismatch can produce a framing error or a stream of mangled characters.[^wiki-uart] In 8N1 each byte occupies 10 bit times, so a 9600 baud link carries 960 bytes per second, and a 20-byte reply needs about 21 ms of line time.[^wiki-uart]

The UART leaves the electrical signal levels to a driver circuit. RS-232, RS-485 and raw TTL levels are used.[^wiki-uart] RS-232 represents logic one as -15 V to -3 V and logic zero as +3 V to +15 V, so a TTL-level signal does not satisfy the standard.[^wiki-rs232] A USB-to-UART bridge chip, such as those from FTDI and Cypress, converts between USB and UART signaling. The operating system lists the adapter as a serial port, and pySerial opens it by name.[^wiki-uart]

### Flow control

Flow control lets a receiver pause the sender. Hardware flow control with the RTS and CTS lines needs wires beyond transmit, receive and ground, and RS-232 hardware handshaking is not reliably implemented in devices.[^wiki-rs232] pySerial exposes software flow control (`xonxoff`), RTS/CTS (`rtscts`) and DSR/DTR (`dsrdtr`) as constructor options. Its documentation notes that enabling software and RTS/CTS flow control together may not be supported.[^pyserial-api]

## Opening a port

`serial.Serial(port, baudrate, ...)` opens the named port immediately. The defaults are 9600 baud, 8 data bits, no parity, 1 stop bit and no read timeout. The device name depends on the operating system, such as `/dev/ttyUSB0` on Linux and `COM3` on Windows.[^pyserial-api] The command `python -m serial.tools.list_ports` lists the available ports. `serial.tools.list_ports.comports()` returns `ListPortInfo` objects with a `device` name and, for USB devices, a description and a hardware ID with the vendor and product IDs. Enumeration may be incomplete on some systems, and the strings differ across platforms.[^pyserial-tools]

```bash
python -m serial.tools.list_ports -v
```

`serial.serial_for_url(url)` accepts a device name or a URL, and the pySerial documentation recommends it over constructing `Serial` directly.[^pyserial-api] The URL schemes include `loop://`, `socket://`, `rfc2217://`, `hwgrep://` and `spy://`.[^pyserial-urls] The `loop://` handler simulates a loopback connection (RX to TX, RTS to CTS, DTR to DSR) for testing applications. A `Serial()` object created without a port stays closed until `open()` is called, and the object is a context manager that closes the port on exit.[^pyserial-intro]

## Timeouts and reading

The `timeout` argument selects one of three read modes.[^pyserial-api]

- `timeout=None`: `read(n)` blocks until `n` bytes have arrived.
- `timeout=0`: `read(n)` returns at once with whatever is buffered, up to `n` bytes.
- `timeout=x` seconds: `read(n)` returns as soon as `n` bytes are available, otherwise after `x` seconds with the bytes received so far.

`write` blocks unless `write_timeout` is set, and a write that exceeds it raises `SerialTimeoutException`. `read_until(expected=b"\n", size=None)` reads until the expected bytes appear, `size` bytes have arrived or the timeout expires, and includes the terminator in the result. `readline()` blocks forever without a timeout if no newline arrives, and a returned line without the trailing `\n` indicates a timeout.[^pyserial-intro] `in_waiting` reports the number of buffered bytes, and `reset_input_buffer()` discards them.[^pyserial-api]

Everything written to a `loop://` port returns as received data. A timed read on such a port returns a terminated line, partial data after the timeout, or nothing.

```{code-cell} ipython3
port = serial.serial_for_url("loop://", baudrate=9600, timeout=0.2)
print(port)

port.write(b"*IDN?\n")
print("read_until:", port.read_until())  # the terminator is included

port.write(b"abc")
print("read(10), 3 bytes buffered:", port.read(10), "after the 0.2 s timeout")

port.timeout = 0  # non-blocking
port.write(b"xy")
print("timeout=0:", port.read(5), port.read(5))
port.close()
```

## A command-response exchange on a simulated instrument

A command-response instrument stays silent until it receives a complete command, then sends one reply. Both sides must agree on where a message ends, for example with a newline terminator. The SCPI command syntax rides on top of this exchange.[^scpi-sheet] pySerial delivers bytes and does not interpret them. Terminators, parsing and error checks belong to the application or to a library such as PyVISA, covered in [VISA, SCPI and PyVISA](visa-and-pyvisa.md).

A `loop://` port has no second end, so the stand-in `FakeInstrument` below takes a command off the loopback queue and writes its reply into the same queue. The commands and replies are invented for this page and follow the SCPI style of [the SCPI commands cheat sheet](../scpi-cheat-sheet.md). The third command is unknown to the stand-in, which returns an error string.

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

If the host omits the newline, the instrument's `read_until(b"\n")` returns only after the timeout, with a command it cannot match.

## Why a wrong baud rate yields garbage

A UART has no clock line. The receiver detects the falling edge of the start bit and samples each bit in the middle of its expected bit time.[^wiki-uart] When the receiver's bit time differs from the sender's, the samples land on the wrong bits. The simulation below encodes `*IDN?` as 8N1 frames at 16 samples per bit and decodes the line with receivers at several multiples of the sender's rate. It is a simplified decoder written for this page, not pySerial code, and the tolerance it shows applies only to this model.

```{code-cell} ipython3
SPB = 16  # simulation samples per bit at the sender's rate


def encode(data, idle=2):
    bits = [1] * idle
    for byte in data:
        bits += (
            [0] + [(byte >> i) & 1 for i in range(8)] + [1]
        )  # start, D0..D7, stop
    return np.repeat(bits + [1] * idle, SPB)


def decode(line, ratio):
    """Decode with a receiver running at ratio times the sender's baud rate."""
    t_bit, out, i = SPB / ratio, [], 0
    while i < len(line):
        if line[i] == 0:  # falling edge of a start bit
            idx = [int(i + (k + 0.5) * t_bit) for k in range(10)]
            if idx[-1] >= len(line):
                break
            s = [int(line[j]) for j in idx]
            out.append(sum(s[1 + n] << n for n in range(8)))
            i = int(i + 10 * t_bit)
        else:
            i += 1
    return bytes(out)


line = encode(b"*IDN?\n")
for ratio in (1.0, 1.05, 1.15, 2.0, 0.5):
    print(f"receiver at {ratio:4.2f} x sender baud:", decode(line, ratio))
```

Equal rates return the original bytes. A 5 percent mismatch still decodes in the model, while a 15 percent mismatch, a doubled rate or a halved rate returns different bytes.

## Serial ports in Nominal

[instro](instro-overview.md), a library under active development, installs pySerial as a dependency of PyVISA, and its `VisaDriver` reaches serial (ASRL) resources through PyVISA, which uses pySerial.[^instro-install] [Bench bring-up with instro](../bench-bringup.md) connects three simulated instruments through instro and streams their data, and [Fieldbus protocols](../../communications-and-networking/bus-protocols.md) describes how Modbus RTU runs over an RS-485 serial line, where a request is followed by a reply or a timeout.

## Further reading

- [pySerial documentation](https://pyserial.readthedocs.io): the short introduction, the API reference, the URL handlers and the tools.
- [Universal asynchronous receiver-transmitter](https://en.wikipedia.org/wiki/Universal_asynchronous_receiver-transmitter) and [RS-232](https://en.wikipedia.org/wiki/RS-232), Wikipedia.
- [SCPI commands cheat sheet](../scpi-cheat-sheet.md), for the command language that instruments speak over these links.
- [VISA, SCPI and PyVISA](visa-and-pyvisa.md), the next page in the series, on PyVISA's layer above the port.

## References

[^pyserial-home]: pySerial, [pySerial documentation: Overview and Features](https://pyserial.readthedocs.io/en/latest/pyserial.html), Chris Liechti. Accessed 2026-12-07. BSD-style license, see [LICENSE.txt](https://github.com/pyserial/pyserial/blob/master/LICENSE.txt).

[^pyserial-intro]: pySerial, [Short introduction](https://pyserial.readthedocs.io/en/latest/shortintro.html): opening ports, configuring a port later, the context manager, and the behavior and timeout warnings of `readline`. Accessed 2026-12-07. BSD-style license.

[^pyserial-api]: pySerial, [pySerial API](https://pyserial.readthedocs.io/en/latest/pyserial_api.html): the `Serial` constructor and defaults, the timeout modes, `write_timeout`, `read_until`, flow control options, `cancel_read`, and the `serial.threaded` module. Accessed 2026-12-07. BSD-style license.

[^pyserial-urls]: pySerial, [URL Handlers](https://pyserial.readthedocs.io/en/latest/url_handlers.html): the URL schemes accepted by `serial_for_url`, and the `loop://` handler. Accessed 2026-12-07. BSD-style license.

[^pyserial-tools]: pySerial, [Tools](https://pyserial.readthedocs.io/en/latest/tools.html): `serial.tools.list_ports`, `comports` and `ListPortInfo`. Accessed 2026-12-07. BSD-style license.

[^wiki-uart]: [Universal asynchronous receiver-transmitter](https://en.wikipedia.org/wiki/Universal_asynchronous_receiver-transmitter), Wikipedia: UART framing, 8N1 efficiency, mismatched settings, signaling levels and USB-to-UART bridges. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^wiki-rs232]: [RS-232](https://en.wikipedia.org/wiki/RS-232), Wikipedia: voltage levels, TTL levels outside the standard, and handshaking. Accessed 2026-12-07. Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

[^scpi-sheet]: [SCPI commands cheat sheet, with Python examples](../scpi-cheat-sheet.md), Nominal Learning.

[^instro-install]: Nominal, [instro installation](https://instro.nominal.io/installation/) and [VISA transport](https://instro.nominal.io/library/transports/visa/): the PyVISA and pySerial dependencies, and serial settings for ASRL resources. Accessed 2026-12-07.
