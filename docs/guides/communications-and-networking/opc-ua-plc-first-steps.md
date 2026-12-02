# Reading and controlling a PLC with OPC UA

{.lead}
A programmable logic controller ({gloss}`PLC`) can share a voltage reading without letting you overwrite it. An OPC Unified Architecture (OPC UA) server on the controller or a gateway gives your laptop access to selected variables, called *tags*, and reports which ones you can write.[^plc][^gateway][^access]

## Start a panel on your laptop

Suppose a panel shows a supply voltage and the name of the current lab run. An operator should be able to change the run name, but not the voltage reading. The simulator gives the client two tags: `SupplyVoltageV` is a read-only number, and `RunLabel` is writable text. Neither connects to hardware.

Save {download}`lab_panel.py <plc-panel/lab_panel.py>` and {download}`read_and_label.py <plc-panel/read_and_label.py>` in one directory. In a terminal there, start the simulator with [uv](https://docs.astral.sh/uv/guides/scripts/):

```bash
uv run --python 3.12 lab_panel.py
```

Wait for `Panel ready`. The simulator listens only on your laptop at `127.0.0.1`. Leave the simulator running and, in a second terminal in the same directory, run the client:

```bash
uv run --python 3.12 read_and_label.py
```

On the first run, the client prints:

```text
Panel tags: RunLabel, SupplyVoltageV
Supply: 4.98 V
Before: unassigned
After: calibration
```

## Find the voltage

Browsing tells you *what is there*. Reading tells you *what value it has*. The client starts at `Objects`, opens `LabPanel` and browses its children. The `2:` in `2:LabPanel` identifies the namespace this simulator uses for its own names.[^services][^name]

A read returns a status as well as a value. A bad status means the value is unusable. An uncertain status means its quality is in doubt. The client accepts only good readings, so it never prints a failed read as zero volts.[^quality][^client]

```{literalinclude} plc-panel/read_and_label.py
:language: python
:start-at: from instro.opcua
:end-before: label = tags
```

## Change the label, not the voltage

The rest of the client uses the same connection. First it checks whether this user can write the label. Then it assigns `"calibration"` and reads the label back. A writable flag is not a promise: the server can still reject the write, in which case the client stops with an error.[^access][^services][^client]

```{literalinclude} plc-panel/read_and_label.py
:language: python
:start-at: label = tags
:dedent: 4
```

Run the client again before stopping the simulator. Now `Before` is `calibration`. The new label lives on the server, not in the first client. Press Ctrl+C in the simulator's terminal when you're done.

Reading a tag back confirms what the server reports, not what a machine physically did.[^services] This is *supervisory* control. The client doesn't decide when the PLC runs its next control cycle, and the script has no guaranteed response time. Leave timed control to the controller and safety functions to a system designed for them.[^task][^safety]

## Further reading

[OPC UA](../opc-ua.md) shows how to follow a changing value with polling or subscriptions rather than reading it once.

## References

[^plc]: CODESYS, [Symbol configuration](https://content.helpme-codesys.com/en/CODESYS%20Communication/_cds_symbolconfiguration.html).
[^gateway]: Beckhoff, [TwinCAT OPC UA Server: Installation variants](https://infosys.beckhoff.com/content/1033/tf6100_tc3_opcua_server/15562618123.html).
[^services]: OPC Foundation, OPC UA Part 4, [Browse](https://reference.opcfoundation.org/specs/OPC-10000-4/5.9.2), [Read](https://reference.opcfoundation.org/specs/OPC-10000-4/5.11.2) and [Write](https://reference.opcfoundation.org/specs/OPC-10000-4/5.11.4).
[^name]: OPC Foundation, OPC UA Part 3, [QualifiedName](https://reference.opcfoundation.org/specs/OPC-10000-3/8.3).
[^quality]: OPC Foundation, OPC UA Part 4, [StatusCode assigned to a value](https://reference.opcfoundation.org/specs/OPC-10000-4/7.11.5).
[^client]: Nominal, [instro-opcua 1.1.0](https://pypi.org/project/instro-opcua/1.1.0/), the Python client used in this exercise.
[^access]: OPC Foundation, OPC UA Part 3, [Variable NodeClass](https://reference.opcfoundation.org/specs/OPC-10000-3/5.6.2).
[^task]: CODESYS, [Task configuration](https://content.helpme-codesys.com/en/CODESYS%20Development%20System/_cds_f_task_configuration.html).
[^safety]: OPC Foundation, OPC UA Part 15, [Scope of OPC UA Safety](https://reference.opcfoundation.org/specs/OPC-10000-15/1).
