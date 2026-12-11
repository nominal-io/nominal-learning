/* The bench panel without a server. The Dash app reads instro's virtual instruments
   in Python. This page simulates the same power supply and DMM in the browser, and
   draws the widgets that Dash DAQ draws in the Dash app, with the same markup, so
   the Dash app's stylesheet and sounds work here unchanged. */
(() => {
  const START = { on: true, volts: 5, limit: 1, load: 10 };
  const INK = "#1d1d1b";
  const ORANGE = "#e2531f";
  const GREEN = "#3f7d4e";
  const GRID = "#d4d3cb";
  const LCD = "#c9cdbd";
  const LCD_INK = "#20231d";
  const SVG = "http://www.w3.org/2000/svg";
  const byId = (id) => document.getElementById(id);

  // Make an element from markup.
  function build(markup) {
    const template = document.createElement("template");
    template.innerHTML = markup.trim();
    return template.content.firstChild;
  }

  // -- The instruments -----------------------------------------------------------
  // The model of instro's VirtualPSU: the supply holds its setpoint (CV) unless the
  // load would draw more than the current limit, and then it holds the limit (CC).
  function operatingPoint({ on, volts, limit, load }) {
    if (!on) return { volts: 0, amps: 0, mode: "OFF" };
    const demand = load === 0 ? (volts > 0 ? Infinity : 0) : volts / load;
    if (demand <= limit) return { volts, amps: demand, mode: "CV" };
    return { volts: limit * load, amps: limit, mode: "CC" };
  }

  // A reading with the virtual instruments' noise: 0.5% of the value, at 3 sigma.
  function reading(value) {
    const gauss =
      Math.sqrt(-2 * Math.log(1 - Math.random())) * Math.cos(2 * Math.PI * Math.random());
    return value + gauss * ((Math.abs(value) * 0.005) / 3);
  }

  // -- The widgets ---------------------------------------------------------------
  // A knob from 0 to `max`, with a tick every `step` and a number every `labels` ticks.
  // It turns by as much as the pointer turns around its center, while the pointer
  // is on the knob, as Dash DAQ's knob does.
  function knob(id, value) {
    const root = byId(id);
    const max = Number(root.dataset.max);
    const step = Number(root.dataset.step);
    const labels = Number(root.dataset.labels);
    const size = 84;
    const c = size / 2 + 40; // the center
    const cap = size / 2 - 12;
    const around = 2 * Math.PI * (size / 2);
    const rotation = (v) => (v / max) * 270 - 225;

    let scale = "";
    for (let i = 0; i <= Math.round(max / step); i++) {
      const angle = ((135 + ((i * step) / max) * 270) * Math.PI) / 180;
      const at = (r) => [c + r * Math.cos(angle), c + r * Math.sin(angle)];
      const labeled = i % labels === 0;
      const [x1, y1] = at(size / 2 + 9);
      const [x2, y2] = at(size / 2 + (labeled ? 8.5 : 11.5));
      scale += `<line class="tick" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke-linecap="round"></line>`;
      if (labeled) {
        const [x, y] = at(size / 2 + 22);
        scale += `<text x="${x}" y="${y + 4}" text-anchor="middle">${+(i * step).toFixed(2)}</text>`;
      }
    }
    const track = `cx="${c}" cy="${c}" r="${size / 2}" fill="none" stroke-dasharray="${around}" stroke-width="6" transform="rotate(-225 ${c} ${c})"`;
    root.className = "daq-knob--light";
    root.innerHTML = `<div class="daq-wrap daq-knob--light__label"><label></label>
      <div class="daq-knob--light__container"><svg width="${2 * c}" height="${2 * c}" viewBox="0 0 ${2 * c} ${2 * c}">
        <g class="scale">${scale}</g>
        <g class="knob"><g>
          <circle class="base" cx="0" cy="0" r="${cap}" fill="#fff"></circle>
          <circle class="indent" cx="${(cap * 2) / 3}" cy="0" r="${cap / 6}" fill="#fff"></circle>
        </g></g>
        <g><circle class="track" ${track} stroke-dashoffset="${around / 4}"></circle>
          <circle class="track progress" ${track}></circle></g>
      </svg></div></div>`;
    const grip = root.querySelector(".knob");
    const progress = root.querySelector(".progress");

    function show() {
      grip.firstElementChild.setAttribute("transform", `translate(${c} ${c}) rotate(${rotation(value)})`);
      progress.setAttribute("stroke-dashoffset", around * (1 - 0.75 * (value / max)));
    }

    // The pointer's angle around the knob's center, in degrees.
    function angleOf(event) {
      const box = root.querySelector("svg").getBoundingClientRect();
      const x = event.clientX - (box.left + box.width / 2);
      const y = event.clientY - (box.top + box.height / 2);
      return (Math.atan2(y, x) * 180) / Math.PI;
    }

    let last = null; // the pointer's last angle while it turns the knob
    let turned = 0; // the knob's rotation during a turn, before the value is rounded
    grip.addEventListener("pointerdown", (event) => {
      last = angleOf(event);
      turned = rotation(value);
      event.preventDefault();
    });
    grip.addEventListener("pointerenter", (event) => {
      if (last !== null) last = angleOf(event);
    });
    grip.addEventListener("pointermove", (event) => {
      if (last === null) return;
      const angle = angleOf(event);
      // The knob's rotation runs from -225 (0) to 45 (max). Between 45 and 135 is the
      // gap under the scale, which the knob doesn't stop in.
      turned += ((((angle - last) % 360) + 540) % 360) - 180;
      turned = ((((turned + 225) % 360) + 360) % 360) - 225;
      if (turned > 45) turned = turned < 90 ? 45 : -225;
      last = angle;
      value = Math.round(((turned + 225) / 270) * max * 100) / 100;
      show();
    });
    window.addEventListener("pointerup", () => (last = null));
    window.addEventListener("pointercancel", () => (last = null));

    show();
    return { get value() { return value; } };
  }

  // The seven segments of a digit, from the top one clockwise, and then the middle one.
  // The shapes are Dash DAQ's.
  const SEGMENTS = [
    "M3.778 3.778L6.555 1h16.667L26 3.778l-2.778 2.778H6.555L3.778 3.778z",
    "M26 3.778l2.778 2.777v16.667L26 26l-2.778-2.778V6.555L26 3.778z",
    "M26 26l2.778 2.778v16.666L26 48.222l-2.778-2.778V28.778L26 26z",
    "M26 48.222L23.222 51H6.555l-2.777-2.778 2.777-2.778h16.667L26 48.222z",
    "M3.778 48.222L1 45.444V28.778L3.778 26l2.778 2.778v16.666l-2.778 2.778z",
    "M3.778 26L1 23.222V6.555l2.778-2.777 2.778 2.777v16.667L3.778 26z",
    "M3.778 26l2.777-2.778h16.667L26 26l-2.778 2.778H6.555L3.778 26z",
  ];
  // The segments that each digit lights.
  const DIGITS = ["012345", "12", "01346", "01236", "1256", "02356", "023456", "012", "0123456", "012356"];
  const UNLIT = "hsla(75, 13.8%, 61.8%, 0.15)";

  // A seven-segment display. `show("05.0")` shows a number.
  function display(id) {
    const root = byId(id);
    const scale = Number(root.dataset.size) / 42;
    root.className = "daq-leddisplay--light";
    root.innerHTML = `<div class="daq-wrap"><label></label><div style="background: ${LCD}"></div></div>`;
    const digits = root.querySelector("label + div");
    const segment = (d, fill) =>
      `<g><path fill="${fill}" fill-rule="evenodd" d="${d}" clip-rule="evenodd"></path>` +
      `<path stroke="${LCD}" stroke-width=".75" d="${d}"></path></g>`;
    const point =
      `<g transform="translate(29 46)"><circle cx="3" cy="3" r="3" fill="${LCD_INK}"></circle>` +
      `<circle cx="3" cy="3" r="3" stroke="${LCD}" stroke-width=".75"></circle></g>`;

    // Each cell holds a digit and the point after it. A cell has every segment twice,
    // unlit and lit, and shows the lit ones that its digit needs.
    const cell =
      `<div class="daq-leddisplay--light__digit"><svg xmlns="${SVG}" width="${36 * scale}" height="${54 * scale}">` +
      `<g fill="none" style="transform: scale(${scale});">` +
      SEGMENTS.map((d) => segment(d, UNLIT)).join("") +
      SEGMENTS.map((d) => segment(d, LCD_INK)).join("") +
      point +
      `</g></svg></div>`;

    let shown = null;
    function show(text) {
      if (text === shown) return;
      shown = text;
      const characters = [...text.matchAll(/(\d)(\.?)/g)];
      if (digits.children.length !== characters.length) {
        digits.innerHTML = cell.repeat(characters.length);
      }
      characters.forEach(([, digit, dot], i) => {
        const parts = digits.children[i].querySelector("g").children;
        for (let segment = 0; segment < 7; segment++) {
          parts[7 + segment].style.display = DIGITS[digit].includes(segment) ? "" : "none";
        }
        parts[14].style.display = dot ? "" : "none";
      });
    }
    return { show };
  }

  // A round lamp. `light(true)` lights it.
  function lamp(id, color) {
    const root = byId(id);
    root.className = "daq-indicator--light";
    root.innerHTML = `<div class="daq-wrap"><label></label><div></div></div>`;
    const dot = root.querySelector("label + div");
    function light(on) {
      dot.className = `daq-indicator--light__indicator--${on ? "on" : "off"}`;
      dot.style.background = on ? color : "";
    }
    light(false);
    return { light };
  }

  // The output button. It calls `changed(on)` when the reader presses it.
  function powerButton(id, on, changed) {
    const root = byId(id);
    root.className = "daq-powerbutton--light";
    root.innerHTML = `<div class="daq-wrap daq-powerbutton--light__label"><label></label>
      <div class="daq-powerbutton--light__container">
        <button class="daq-powerbutton--light__button" aria-label="Output" aria-pressed="${on}">
          <svg xmlns="${SVG}" width="16.8" height="16.8" viewBox="0 0 14 14">
            <path fill-rule="evenodd" transform="translate(-13 -13)" d="M24.5173333,14.68 C25.2764482,15.3271143 25.8799978,16.1111065 26.328,17.032 C26.7760022,17.9777825 27,18.9671059 27,20 C27,21.2693397 26.6826698,22.4453279 26.048,23.528 C25.4257747,24.5857831 24.5857831,25.4257747 23.528,26.048 C22.4453279,26.6826698 21.2693397,27 20,27 C18.7306603,27 17.5546721,26.6826698 16.472,26.048 C15.4142169,25.4257747 14.5742253,24.5857831 13.952,23.528 C13.3173302,22.4453279 13,21.2693397 13,20 C13,18.9671059 13.2302199,17.9777825 13.6906667,17.032 C14.1262244,16.1111065 14.7235518,15.3271143 15.4826667,14.68 L16.5653333,15.7626667 C15.9555525,16.2728914 15.4764462,16.8888853 15.128,17.6106667 C14.7546648,18.3697816 14.568,19.1662181 14.568,20 C14.568,20.9955605 14.8106642,21.9102181 15.296,22.744 C15.7813358,23.5653374 16.4346626,24.2186642 17.256,24.704 C18.0897819,25.1893358 19.0044395,25.432 20,25.432 C20.9955605,25.432 21.9102181,25.1893358 22.744,24.704 C23.5653374,24.2186642 24.2186642,23.5653374 24.704,22.744 C25.1893358,21.9102181 25.432,20.9955605 25.432,20 C25.432,19.1537735 25.2546684,18.3666703 24.9,17.6386667 C24.5453316,16.910663 24.056892,16.2977803 23.4346667,15.8 L24.5173333,14.68 Z M20.7653333,13 L20.7653333,20.7653333 L19.2346667,20.7653333 L19.2346667,13 L20.7653333,13 Z"></path>
          </svg></button>
        <div class="daq-powerbutton--light__indicator"></div>
      </div></div>`;
    const button = root.querySelector("button");
    const dot = root.querySelector(".daq-powerbutton--light__indicator");
    function show() {
      dot.classList.toggle("is-lit", on);
      button.setAttribute("aria-pressed", on);
      changed(on);
    }
    button.addEventListener("click", () => {
      on = !on;
      show();
    });
    show();
    return { get on() { return on; } };
  }

  // -- The chart -----------------------------------------------------------------
  // The same traces and layout as the Dash app's draw_chart().
  const TRACES = [
    { key: "setpoint", label: "setpoint", row: 1, line: { color: ORANGE, width: 1.5, dash: "dot" }, shift: 12 },
    { key: "psu", label: "supply", row: 1, line: { color: INK, width: 2 }, shift: 0 },
    { key: "dmm", label: "dmm", row: 1, line: { color: GREEN, width: 2 }, shift: -12 },
    { key: "limit", label: "limit", row: 2, line: { color: ORANGE, width: 1.5, dash: "dot" }, shift: 8 },
    { key: "amps", label: "supply", row: 2, line: { color: INK, width: 2 }, shift: -8 },
  ];
  const axis = { gridcolor: GRID, linecolor: GRID, zeroline: false };
  const time = { ...axis, domain: [0, 1], tickformat: "%H:%M:%S", nticks: 6 };
  const LAYOUT = {
    xaxis: { ...time, anchor: "y", matches: "x2", showticklabels: false },
    yaxis: { ...axis, anchor: "x", domain: [0.4112, 1], range: [0, 13], dtick: 4, ticksuffix: " V" },
    xaxis2: { ...time, anchor: "y2" },
    yaxis2: { ...axis, anchor: "x2", domain: [0, 0.3312], range: [0, 2.2], dtick: 1, ticksuffix: " A" },
    font: { color: "#6f6e68", family: "Helvetica Neue, Helvetica, Arial, sans-serif", size: 10 },
    margin: { l: 44, r: 62, t: 14, b: 28 },
    paper_bgcolor: "rgba(0, 0, 0, 0)", // the stylesheet colors the screen behind the chart
    plot_bgcolor: "rgba(0, 0, 0, 0)",
    showlegend: false,
    uirevision: "live", // keep the reader's zoom and pan across updates
  };

  function drawChart(samples) {
    const times = samples.map((sample) => sample.time);
    const data = [];
    const annotations = [];
    for (const { key, label, row, line, shift } of TRACES) {
      const values = samples.map((sample) => sample[key]);
      const axes = row === 1 ? { xaxis: "x", yaxis: "y" } : { xaxis: "x2", yaxis: "y2" };
      data.push({ type: "scatter", mode: "lines", x: times, y: values, line, ...axes });
      annotations.push({
        x: times.at(-1),
        y: values.at(-1),
        xref: axes.xaxis,
        yref: axes.yaxis,
        text: label,
        font: { color: line.color },
        xanchor: "left",
        xshift: 6,
        yshift: shift,
        showarrow: false,
      });
    }
    Plotly.react(plot, data, { ...LAYOUT, annotations }, { displayModeBar: false, responsive: true });
  }

  // -- The panel -----------------------------------------------------------------
  const panel = byId("panel");
  const plot = byId("chart").appendChild(build(`<div style="height: 100%; width: 100%"></div>`));
  const controls = {
    output: powerButton("output", START.on, (on) => panel.classList.toggle("is-off", !on)),
    volts: knob("volts", START.volts),
    limit: knob("limit", START.limit),
    load: knob("load", START.load),
  };
  const displays = Object.fromEntries(
    ["set-volts", "set-limit", "set-load", "psu-volts", "psu-amps", "dmm-volts"].map((id) => [id, display(id)]),
  );
  const lamps = { OFF: lamp("off", INK), CV: lamp("cv", GREEN), CC: lamp("cc", ORANGE) };
  const samples = []; // the last 120 samples: one minute at one sample every 500 ms

  // What the Dash app's update() callback does every 500 ms: take the controls'
  // settings, read both instruments, and redraw.
  function update() {
    const settings = {
      on: controls.output.on,
      volts: Math.round(controls.volts.value * 10) / 10,
      limit: Math.round(controls.limit.value * 100) / 100,
      load: Math.round(controls.load.value * 10) / 10,
    };
    const point = operatingPoint(settings);
    const psuVolts = reading(point.volts);
    const psuAmps = reading(point.amps);
    const dmmVolts = reading(5); // the 5 V rail
    samples.push({
      time: new Date(),
      setpoint: settings.volts,
      limit: settings.limit,
      psu: psuVolts,
      amps: psuAmps,
      dmm: dmmVolts,
    });
    if (samples.length > 120) samples.shift();

    displays["set-volts"].show(settings.volts.toFixed(1).padStart(4, "0"));
    displays["set-limit"].show(settings.limit.toFixed(2));
    displays["set-load"].show(settings.load.toFixed(1).padStart(4, "0"));
    displays["psu-volts"].show(psuVolts.toFixed(3).padStart(6, "0"));
    displays["psu-amps"].show(psuAmps.toFixed(3));
    displays["dmm-volts"].show(dmmVolts.toFixed(3).padStart(6, "0"));
    for (const [mode, each] of Object.entries(lamps)) each.light(mode === point.mode);
    drawChart(samples);
  }

  for (const each of Object.values(displays)) each.show("0.000");
  setInterval(update, 500);

  // Inside a frame on another page, keep the frame as tall as the panel.
  if (window.frameElement) {
    document.documentElement.classList.add("framed");
    new ResizeObserver(() => {
      window.frameElement.style.height = `${document.querySelector(".page").offsetHeight}px`;
    }).observe(document.querySelector(".page"));
  }
})();
