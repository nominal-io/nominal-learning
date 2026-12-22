# Choosing an industrial communication protocol

{.lead}
Which of EtherNet/IP, PROFINET, ADS, OPC UA and MQTT should carry a pump’s pressure reading depends on who needs it. A programmable logic controller ({gloss}`PLC`) adjusting the pump speed has a different deadline from the engineer investigating a pressure drop the next morning.

Suppose a cooling-water pump, P-101, comes with its own controller. A transmitter measures the water pressure in the outlet pipe. The controller compares that measurement with the requested pressure and adjusts the drive for motor M-101. An operator has a screen with a box labeled *Pressure*. That box could show the pressure the operator wants or the pressure in the pipe, and those two numbers travel in opposite directions.

(protocol-guide-drive)=
## Cyclic I/O between a controller and a drive

Start at the drive. The pump PLC sends it a speed command and gets feedback. With cyclic input/output (I/O), the two devices agree on which fields to exchange, then send them on a repeating schedule. On a PowerFlex 525 drive using **EtherNet/IP**, for example, one 16-bit field carries the frequency command in hundredths of a hertz. Send `3000` and you’re asking for 30.00 Hz. If the feedback field reads `2980`, the drive is reporting 29.80 Hz. To find out what happened to the water, you still need the pressure transmitter.[^drive][^enip-io]

::::{container} motor-demo
```{image} protocol-figures/three-phase-induction-motor.jpg
:class: motor-photo
:alt: Gray three-phase induction motor seen from the side, with a finned body, a terminal box, a nameplate and a shaft projecting on the right.
```

```{raw} html
<noscript><p>The interactive pump panels on this page need JavaScript.</p></noscript>
<div class="motor-motion" hidden>
  <div class="motor-bearing" aria-hidden="true"><div class="motor-spindle"></div></div>
  <span>Shaft end view · slow motion</span>
</div>
<div class="motor-controls" hidden>
  <fieldset>
    <legend>M-101 drive · PLC frequency command</legend>
    <label><input type="radio" name="motor-command" value="0" checked>0 Hz</label>
    <label><input type="radio" name="motor-command" value="30">30 Hz</label>
    <label><input type="radio" name="motor-command" value="45">45 Hz</label>
    <label><input type="radio" name="motor-command" value="60">60 Hz</label>
  </fieldset>
  <div class="motor-readings">
    <div><b>Command word · PLC to drive</b><span data-command>0 · 0.00 Hz</span></div>
    <div><b>Feedback word · drive to PLC</b><span data-feedback>0 · 0.00 Hz</span></div>
  </div>
  <dl class="pump-readbacks">
    <div><dt>Run state</dt><dd data-run-status>Stopped</dd></div>
    <div><dt>Actual shaft speed</dt><dd data-actual-rpm>0 RPM</dd></div>
    <div><dt>Retained speed setpoint</dt><dd data-speed-setting>900 RPM</dd></div>
  </dl>
</div>
```

**Select 45 Hz to start the pump.** The command word jumps to `4500`. The drive’s output frequency rises first, then the shaft catches up. Look for the same run state, actual shaft speed and retained speed setpoint at the [PLC](#process-control-between-controllers) and [operator panel](#hmi-interoperability-at-the-operator-panel). All three views share one pump simulation in your browser.

[Three-phase induction motor photo by KishanMalaviyaatCHETAK ELECTRICALS](https://commons.wikimedia.org/wiki/File:Three_Phase_Induction_Motor.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), resized.
::::

Suppose the EtherNet/IP connection sends an output packet every 10 ms. If the PLC computes a new command just after a packet leaves, almost the entire interval can pass before the next packet carries it to the drive. The *requested packet interval* describes that exchange. A deadline for the whole loop also includes the wait for the PLC task to run and the time the drive takes to apply its command.[^enip-io][^plc-timing]

On a controller and drive built for **PROFINET**, RT (real-time) communication carries that same cyclic I/O. For a single pump, you might only care how old its command can get. Now picture two drives moving opposite ends of a gantry. Each could receive a command on time and still move a little ahead of its partner. For machinery that needs that synchronization, PROFINET IRT (isochronous real-time) schedules traffic against synchronized clocks and requires IRT-capable equipment along the path. EtherNet/IP has its own option for coordinated axes in devices that support CIP Motion and CIP Sync.[^pn-io][^enip-io]

You can also watch a drive value on a laptop. Beckhoff’s Automation Device Specification (**ADS**) lets an application subscribe to a variable in TwinCAT, Beckhoff’s control software. ADS can buffer notifications before the application receives them. An **OPC UA** Client/Server subscription has a similar limitation for this job. The server samples on a best-effort basis and can revise the interval the client requests. Both are useful ways to observe the pump. A drive command that has to arrive every cycle needs a verified delivery deadline for the whole path. OPC UA Field eXchange (UAFX) has separate provisions for time-sensitive networks.[^ads][^ua-timing]

Suppose the PLC publishes the speed command every 10 ms over **MQTT**. The PLC sends each message to a *broker*, which forwards it to clients subscribed to the matching *topic*. MQTT’s quality of service (QoS) settings govern delivery. A command that arrives a cycle late can still satisfy the highest QoS level. Keep the drive on its cyclic link and use MQTT to publish speed feedback for other readers.[^mqtt]

## Process control between controllers

Now move up one connection. The production line asks the pump for 3.2 bar. The line PLC can leave that target alone while the pump PLC makes dozens of small speed adjustments. The line waits for a signal called *pressure ready*. The pump PLC sets it when the measured pressure reaches the agreed operating range.

Select **Request 3.2 bar** to send a target from the line PLC. The simulated pump PLC uses one calibrated speed for that request, 1,800 RPM. It reads M-101’s shaft speed and checks P-101’s discharge pressure to decide when to signal *Ready*. If the operator lowers the speed, the line still requests 3.2 bar and the PLC goes back to *Waiting*.

```{raw} html
<section class="pump-panel pump-process" aria-labelledby="pressure-request-title" hidden>
  <div class="pump-header"><strong id="pressure-request-title">Pump PLC · P-101 / M-101</strong></div>
  <div class="pump-body">
    <dl class="pump-readbacks">
      <div><dt>Run state</dt><dd data-run-status>Stopped</dd></div>
      <div><dt>Actual shaft speed</dt><dd data-actual-rpm>0 RPM</dd></div>
      <div><dt>Retained speed setpoint</dt><dd data-speed-setting>900 RPM</dd></div>
    </dl>
    <dl class="pump-tags">
      <div><dt>Pressure requested by line PLC</dt><dd data-pressure-target>—</dd></div>
      <div><dt>Modeled discharge pressure</dt><dd data-pressure>0.00 bar</dd></div>
      <div><dt>Pressure ready</dt><dd data-pressure-ready aria-live="polite">No request</dd></div>
    </dl>
    <button type="button" data-request-pressure>Request 3.2 bar</button>
  </div>
</section>
```

```{figure} protocol-figures/aalborg-water-laboratory.jpg
:width: 720px
:align: center
:alt: Panoramic view of Aalborg’s water laboratory, with rows of tank and pipe modules, small control panels on the rigs and a workstation on the right.

**Several controllers share one water system at Aalborg University.** Each module controls its own equipment. Its controller can exchange data with another module or with the central controller over Modbus TCP. [Figure 1 by Jorge Val Ledesma, Rafał Wisniewski and Carsten Skovmose Kallesøe](https://www.mdpi.com/2073-4441/13/13/1875#fig1-water-13-01875), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), resized and converted to JPEG.
```

If the pump runs TwinCAT, one way to make the request is to give the line controller an **ADS** client and a route to the pump’s PLC runtime. The client writes a named variable such as `PressureTarget_bar` and reads `PressureReady`. The names make the exchange easy to follow in the PLC program. They also become part of the interface. Rename a variable or change its type and the client mapping needs attention.[^ads]

Two Rockwell Logix controllers can do this over **EtherNet/IP** with *produced and consumed tags*. A tag is a named value. The line PLC publishes the target at a configured interval and the pump PLC receives it. The two projects must agree on the tag’s type. **PROFINET** offers a different arrangement when the pump PLC supports *I-device* mode. It presents itself to the line PLC as an I/O device. From the line PLC’s point of view, the target goes into its output block and the pump’s status comes back in its input block. Both teams have to agree on that layout.[^logix][^pn-device]

An **OPC UA** Client/Server write is a reasonable choice for an occasional setpoint if the server exposes it and the sequence can wait for a reply. Say the server accepts the new target of 3.2 bar. The water might still be at 2.8 bar. To decide when to start the next step, read the measured pressure or wait for the pump’s ready signal. If a step needs a new value by a fixed point in every cycle, choose a controller link whose timing you can verify.[^ua-services][^ua-timing]

**MQTT** can carry an occasional pressure target if the line can wait for the pump. At QoS 1, a successful acknowledgment from the broker means the broker accepted the message. The pump could still be offline. Give each target request an ID and have the pump include it in the *pressure ready* reply. Then the line can tell which request the pump has fulfilled.[^mqtt]

## HMI interoperability at the operator panel

The operator’s human-machine interface ({gloss}`HMI`) shows where the pressure reading comes from. Follow the water on the piping and instrumentation diagram (P&ID). It enters pump P-101 from the left and exits through the discharge pipe. The circle marked *PT* and labeled *PT-101* is the pressure transmitter connected to that pipe. Motor M-101 drives the pump shaft.

Select **900 RPM**. If the motor is stopped, press **Start**. In this model, discharge pressure rises with the square of actual shaft speed. When the shaft settles at 900 RPM, PT-101 reads 0.80 bar. The {ref}`drive <protocol-guide-drive>` shows the same speed setpoint. If you requested 3.2 bar at the [PLC](#process-control-between-controllers), check what happens to *Pressure ready* at this speed. Press **Stop**. When the modeled water flow stops, press **Start** and see which speed the pump returns to.

```{raw} html
<section class="pump-panel pump-hmi" aria-labelledby="pump-hmi-title" data-flowing="false" hidden>
  <div class="pump-header">
    <strong id="pump-hmi-title">Cooling-water pump · P-101</strong>
    <span class="pump-status" data-run-status aria-live="polite">Stopped</span>
  </div>
  <div class="pump-body">
    <div class="pump-toolbar">
      <label>
        <span>Target shaft speed</span>
        <select data-target-rpm>
          <option value="900">900 RPM</option>
          <option value="1350">1,350 RPM</option>
          <option value="1800">1,800 RPM</option>
        </select>
      </label>
      <button type="button" class="pump-start" data-start>Start</button>
      <button type="button" class="pump-stop" data-stop disabled>Stop</button>
    </div>

    <figure class="pump-schematic">
      <figcaption>Piping and instrumentation diagram</figcaption>
      <svg viewBox="0 0 360 174" role="img" aria-labelledby="pump-pid-title pump-pid-desc">
        <title id="pump-pid-title">Motor M-101, pump P-101 and pressure transmitter PT-101</title>
        <desc id="pump-pid-desc">The motor shaft drives the pump. Water enters from the left and leaves through the discharge pipe on the right. PT-101 measures pressure at the tap in the discharge pipe.</desc>
        <g class="pump-piping">
          <path d="M10 117H106 M147 102V85H346"/>
          <path class="pump-tap" d="M222 85V70"/>
        </g>
        <circle class="pump-junction" cx="222" cy="85" r="3.5"/>
        <path class="pump-flow-arrow" d="m62 111 11 6-11 6z M334 78l13 7-13 7z"/>

        <g class="pump-equipment">
          <path class="pump-shaft" d="M126 69V94 M132 69V94"/>
          <circle cx="129" cy="50" r="19"/>
          <circle cx="129" cy="117" r="23"/>
          <path class="pump-impeller" d="M129 117q-8-1-10-10 M129 117q5-7 14-6 M129 117q4 8-3 15"/>
          <circle cx="222" cy="53" r="17"/>
        </g>
        <g class="pump-symbol-text" text-anchor="middle">
          <text x="129" y="56">M</text>
          <text x="222" y="59">PT</text>
        </g>
        <g class="pump-pid-label">
          <text x="101" y="42" text-anchor="end">M-101</text>
          <text x="101" y="70" text-anchor="end">Motor</text>
          <text x="129" y="163" text-anchor="middle">Pump P-101</text>
          <text x="215" y="23" text-anchor="middle">PT-101</text>
          <text x="255" y="22">Pressure</text>
          <text x="255" y="49">transmitter</text>
          <text x="10" y="143">Inlet</text>
          <text x="346" y="112" text-anchor="end">Discharge</text>
        </g>
        <text class="pump-pid-reading" x="255" y="76" data-pressure>0.00 bar</text>
      </svg>
      <dl class="pump-readbacks">
        <div><dt>Retained speed setpoint</dt><dd data-speed-setting>900 RPM</dd></div>
        <div><dt>Water flow</dt><dd data-flow-status>No flow</dd></div>
        <div><dt>Discharge pressure</dt><dd data-pressure>0.00 bar</dd></div>
      </dl>
    </figure>

    <figure class="pump-trend">
      <figcaption><strong>Actual shaft speed</strong><span data-actual-rpm>0 RPM</span></figcaption>
      <div class="pump-plot">
        <div class="pump-scale" aria-hidden="true"><span>1,800</span><span>900</span><span>0</span></div>
        <svg viewBox="0 0 400 90" preserveAspectRatio="none" role="img" aria-label="Measured shaft speed over the last 30 seconds, from 0 to 1,800 RPM">
          <path class="pump-grid" d="M0 5H400 M0 45H400 M0 85H400"/>
          <polyline class="pump-line" points=""/>
        </svg>
      </div>
      <div class="pump-axis" aria-hidden="true"><span>−30 s</span><span>Now</span></div>
    </figure>
  </div>
</section>
```

```{figure} protocol-figures/simatic-operator-panel.jpg
:width: 540px
:align: center
:alt: Siemens SIMATIC operator panel showing “Unit Stop,” a flow reading of 0.0 l/h and a vessel with pipes. Mode and Reset controls sit below the diagram.

**An operator panel shows states and readings, and sends commands.** On this panel, “Unit Stop” reports a state, `0.0 l/h` reports a flow rate and *Reset* gives the operator a way to send a command back. [Photo by ZianMan](https://commons.wikimedia.org/wiki/File:SIMATIC_HMI.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), resized.
```

For one machine, start with the panel’s supported drivers. A TwinCAT HMI can map PLC symbols over **ADS** and grant an operator group write access to the target. For a Rockwell controller, a visualization system such as Ignition can use its Logix driver to read tags over **EtherNet/IP**. On a Siemens S7-1200 G2, the panel can plug into the PLC’s **PROFINET** port. The panel still needs a compatible SIMATIC HMI driver. Reading a PLC tag from a screen and exchanging cyclic I/O with a drive are different services available through that port.[^ads-hmi][^logix-driver][^s7-hmi]

The choice changes if you want the same panel application on machines from several vendors. With **OPC UA**, one client can browse the variables each server offers, subscribe to measured pressure and write an authorized target. You still have to identify the right variables. One machine might expose discharge pressure in bar and another in kPa. Check the units and the operator’s write permissions before reusing the screen.[^ua-services][^ua-data][^ua-access]

An **MQTT** panel can subscribe to a topic such as `pump/1/discharge-pressure`. The panel and publisher have to agree on what the message contains, including the units. Suppose the panel restarts and immediately displays 3.2 bar. If the publisher asked the broker to *retain* the reading, the panel may have received yesterday’s measurement. Include the measurement time so the operator can see how old it is.[^mqtt]

## SCADA integration across machines

The next morning, an engineer opens the pressure trend in the plant’s supervisory control and data acquisition ({gloss}`SCADA`) system. The shift log mentions a pressure drop, but the trace sits at 3.2 bar all night. The pump might have held pressure that well. A graph can look just as steady when the system keeps plotting the last reading it had.

```{figure} protocol-figures/eclipse-scada-trend.png
:width: 350px
:align: center
:alt: Eclipse SCADA trend with three traces against time. Light rises and falls while temperature and humidity change little.

**Three sensors on one time axis.** In this Eclipse SCADA demo, the green light trace rises and falls while the temperature and humidity traces stay nearly level. The level traces alone don’t show whether those two sensors are still sending readings. [Screenshot by Jens Reimann](https://commons.wikimedia.org/wiki/File:Eclipse_SCADA_Demo_System.png), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), cropped to the trend.
```

**OPC UA** gives a collector more to work with than the number alone. A reading can include status and a source timestamp. If the measurement stays constant and its status stays good, the source timestamp can stay the same too. If the server subsequently loses contact with the transmitter, it can return the last usable number and mark it *uncertain*. A {gloss}`historian` that records the status can mark that part of the trend as last known pressure. Polling the same number more often can’t recover that distinction.[^ua-data][^ua-quality]

For a plant full of TwinCAT machines, collecting symbols over **ADS** may be all you need. The collector needs a route and a mapping for each controller. A plant using Logix controllers can make the same choice with an **EtherNet/IP** driver. Across a mixed fleet, an OPC UA interface gives the plant a common way to read the values. If the machines also share an information model, the collector can identify *discharge pressure* the same way on each one.[^ads][^logix-driver][^ua-data]

**MQTT** is a good fit when several systems want the same reading. A pump station gateway publishes each pressure update once, and the historian and a dashboard can subscribe independently. *Sparkplug* adds industrial conventions to MQTT. When the gateway comes online, a *birth* message lists its measurements. If the gateway loses its broker connection, a *death* message tells subscribers to mark its readings stale. A transmitter can also fail while the gateway stays online. In that case, the station has to detect the fault and report the quality of that individual reading.[^mqtt][^sparkplug]

```{figure} protocol-figures/freer-water-treatment.jpg
:width: 565px
:align: center
:alt: An operator at a desktop monitor with three blue treatment vessels and the piping between them displayed on one screen.

**A view across the treatment plant.** In Freer, Texas, water district manager Diana Adame can check the status of three arsenic-removal vessels from the operations office. [Photo by Lance Cheung, USDA](https://www.flickr.com/photos/usdagov/9407104372/), [public domain](https://creativecommons.org/publicdomain/mark/1.0/), resized.
```

These protocols can coexist at one pump station. The drive can exchange cyclic I/O over **PROFINET** while a gateway publishes pressure over MQTT. The controller can also expose device diagnostics and asset information through an OPC UA server using the PROFINET companion specification. To give the engineer a trend that answers the question, ask the supplier for measured discharge pressure in bar, with its source time and status. Then check what the trend shows when the transmitter stops reporting. If the graph keeps drawing 3.2 bar and gives no sign that the reading is uncertain, it can’t tell a steady pump from a silent transmitter.[^pn-scada][^ua-data][^mqtt]

## Further reading

- [What is a PLC?](../control-and-automation/what-is-a-plc.md) follows an input through the controller to an output.
- [OPC UA](../opc-ua.md) shows how to browse a server and subscribe to a variable.

## References

[^drive]: Rockwell Automation, [PowerFlex 525 Embedded EtherNet/IP Adapter User Manual](https://literature.rockwellautomation.com/idc/groups/literature/documents/um/520com-um001_-en-e.pdf#page=63), p. 63, reference and feedback units.
[^plc-timing]: Siemens, [Cycle time and response time](https://support.industry.siemens.com/cs/document/59193558/s7-1500-et-200-cycle-and-response-times), on cyclic program execution and I/O delays.
[^enip-io]: ODVA, [EtherNet/IP Quick Start](https://www.odva.org/wp-content/uploads/2020/05/PUB00213R0_EtherNetIP_Developers_Guide.pdf#page=24) and [CIP Motion](https://www.odva.org/technology-standards/distinct-cip-services/cip-motion/).
[^pn-io]: PI North America, [PROFINET RT and IRT](https://us.profinet.com/profinet-rt-vs-irt/).
[^ads]: Beckhoff, [TwinCAT ADS routes and symbols](https://infosys.beckhoff.com/content/1033/tf3710_tc3_interface_for_labview/9919633931.html) and [ADS notification timing](https://infosys.beckhoff.com/content/1033/tc3_adsdll2/117553803.html).
[^ua-timing]: OPC Foundation, [Client/Server sampling interval](https://reference.opcfoundation.org/specs/OPC-10000-4/5.13.1.2) and [UAFX network quality of service](https://reference.opcfoundation.org/specs/OPC-10000-82/5.6).
[^logix]: Rockwell Automation, [Produce and Consume (Interlock) Data](https://www.rockwellautomation.com/en-gb/docs/technical/logix5000/_online/1756-um900/controllogix-5590-controller-user-manual-ditamap/manage-controller-communication/produce-and-consume--interlock--data.html).
[^pn-device]: Siemens, [Configuring a PROFINET I-device](https://docs.tia.siemens.cloud/r/en-us/v20/editing-devices-and-networks/creating-configurations/configuring-profinet-io/special-profinet-configurations/configuring-i-devices/configuring-the-i-device).
[^ua-services]: OPC Foundation, [Client/Server Service Sets](https://reference.opcfoundation.org/specs/OPC-10000-1/6) and [Write](https://reference.opcfoundation.org/specs/OPC-10000-4/5.11.4.1).
[^ads-hmi]: Beckhoff, [Mapping PLC symbols and access rights in TwinCAT HMI](https://infosys.beckhoff.com/content/1033/te2000_tc3_hmi_engineering/17249397003.html).
[^logix-driver]: Inductive Automation, [Connecting Ignition to ControlLogix](https://docs.inductiveautomation.com/docs/8.3/ignition-modules/opc-ua/opc-ua-drivers/allen-bradley-ethernet/connecting-to-logix).
[^s7-hmi]: Siemens, [S7-1200 G2 HMI-to-PLC communication](https://docs.tia.siemens.cloud/r/simatic_s7_1200_g2_manual_collection_enus_20/communication/profinet/hmi-to-plc-communication).
[^ua-data]: OPC Foundation, [DataValue](https://reference.opcfoundation.org/specs/OPC-10000-4/7.11) and [What is a Companion Specification?](https://reference.opcfoundation.org/specs/OPC-11030/6.1).
[^pn-scada]: PI North America, [PROFINET diagnostics and assets in OPC UA](https://us.profinet.com/opc-ua-profinet-update/).
[^ua-access]: OPC Foundation, [Variable NodeClass](https://reference.opcfoundation.org/specs/OPC-10000-3/5.6.2), on permitted access, and [EngineeringUnits](https://reference.opcfoundation.org/specs/OPC-10000-8/3.1.5).
[^ua-quality]: OPC Foundation, [Data Access result codes](https://reference.opcfoundation.org/specs/OPC-10000-8/7.3.2), including the last usable value after a communication failure.
[^mqtt]: OASIS, [MQTT Version 5.0](https://docs.oasis-open.org/mqtt/mqtt/v5.0/os/mqtt-v5.0-os.html), §§3.3.1.3, 4.3 and 4.7 on retained messages, delivery acknowledgments and topic matching.
[^sparkplug]: Eclipse Foundation, [Sparkplug 3.0](https://sparkplug.eclipse.org/specification/version/3.0/documents/sparkplug-specification-3.0.0.pdf), §§5.5, 5.7, 5.16 and 6.4.9 on session loss, birth messages and measurement quality.
