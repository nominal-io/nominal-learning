// Animations for the carpet plot guide, drawn as SVG above a Plotly carpet. Plotly can't animate a
// figure that holds a carpet without redrawing it on every frame, which makes it flash. So the moving
// airfoil and airplanes are drawn here, and the markers on the carpet are layout shapes, which
// Plotly moves without redrawing the traces.
//
// Each <div class="carpet-lab" data-carpet-exhibit="pitch|fly|climb"> holds its data as JSON, written by
// the notebook, and drives the first Plotly figure in the same cell's output. The words on screen
// come from that data too, so the notebook is the one place to edit them.

const NS = "http://www.w3.org/2000/svg";
const KNOT = 1852 / 3600; // metres per second

function el(name, attrs = {}, parent) {
  const node = document.createElementNS(NS, name);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  if (parent) parent.append(node);
  return node;
}

function html(name, attrs = {}, parent, text) {
  const node = document.createElement(name);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  if (text !== undefined) node.textContent = text;
  if (parent) parent.append(node);
  return node;
}

// Linear interpolation of ys at x, for ascending xs. Clamps at the ends.
function interp(x, xs, ys) {
  if (x <= xs[0]) return ys[0];
  for (let i = 1; i < xs.length; i++) {
    if (x <= xs[i]) return ys[i - 1] + ((x - xs[i - 1]) / (xs[i] - xs[i - 1])) * (ys[i] - ys[i - 1]);
  }
  return ys[ys.length - 1];
}

const outlinePath = (points, sx, sy) =>
  points.map(([x, y], i) => `${i ? "L" : "M"}${(x * sx).toFixed(1)} ${(y * sy).toFixed(1)}`).join("") + "Z";

const signed = (value, digits = 1) => `${value < 0 ? "−" : "+"}${Math.abs(value).toFixed(digits)}`;

function arrowhead(defs, id, color) {
  const marker = el("marker", { id, viewBox: "0 0 10 10", refX: 8, refY: 5, markerWidth: 5, markerHeight: 5, orient: "auto-start-reverse" }, defs);
  el("path", { d: "M0 0L10 5L0 10Z", fill: color }, marker);
}

// A sky that is light at the horizon, as a gradient the stylesheet colours for each theme
function sky(defs, id) {
  const gradient = el("linearGradient", { id, x1: 0, x2: 0, y1: 0, y2: 1 }, defs);
  el("stop", { offset: "0", class: "carpet-sky-top" }, gradient);
  el("stop", { offset: "1", class: "carpet-sky-bottom" }, gradient);
}

// The title and one-line description at the top of an exhibit
function header(lab, data) {
  const head = html("div", { class: "carpet-head" }, lab);
  html("strong", {}, head, data.title);
  html("span", {}, head, data.caption);
}

// A number with its label, in the row of readouts
function gauge(parent, label) {
  const box = html("div", { class: "carpet-gauge" }, parent);
  html("span", {}, box, label);
  return html("b", {}, box, "");
}

// The Plotly figure in the same cell's output, once Plotly has drawn it
function whenPlotted(lab, callback) {
  const scope = lab.closest(".cell_output") || lab.parentElement;
  const timer = setInterval(() => {
    const plot = scope.querySelector(".plotly-graph-div");
    if (plot && plot._fullLayout && window.Plotly) {
      clearInterval(timer);
      callback(plot);
    }
  }, 200);
}

// Move the carpet's markers. Shapes are pixel-sized circles anchored at a data point.
function moveMarkers(plot, points, level) {
  if (!plot) return;
  const update = {};
  points.forEach(([x, y, hollow], i) => {
    update[`shapes[${i}].xanchor`] = x;
    update[`shapes[${i}].yanchor`] = y;
    if (hollow !== undefined) update[`shapes[${i}].opacity`] = hollow ? 0.35 : 1;
  });
  if (level !== undefined) {
    update[`shapes[${points.length}].y0`] = level;
    update[`shapes[${points.length}].y1`] = level;
  }
  window.Plotly.relayout(plot, update);
}

// -- Tilt the airfoil --------------------------------------------------------------------------------
function pitchExhibit(lab, data) {
  header(lab, data);
  const controls = html("div", { class: "carpet-controls" }, lab);
  const play = html("button", { type: "button" }, controls, "▶ Play");
  const label = html("label", {}, controls, "Tilt it yourself ");
  const slider = html("input", { type: "range", min: data.alphas[0], max: data.alphas[data.alphas.length - 1], step: 0.5, value: 4 }, label);
  const gauges = html("div", { class: "carpet-gauges" }, lab);
  const angle = gauge(gauges, "Angle of attack");
  const liftOut = gauge(gauges, "Lift coefficient");
  const dragOut = gauge(gauges, "Drag coefficient");
  const ratioOut = gauge(gauges, "Lift ÷ drag");

  const ratios = data.cl.map((cl, i) => cl / data.cd[i]);
  const best = ratios.indexOf(Math.max(...ratios));

  const CHORD = 400;
  const PIVOT = [330, 200];
  const svg = el("svg", { viewBox: "0 0 800 310", role: "img", "aria-label": "An airfoil tilting in an airflow, with its lift and drag as arrows" }, lab);
  const defs = el("defs", {}, svg);
  sky(defs, "carpet-sky-pitch");
  arrowhead(defs, "carpet-lift", data.colors.lift);
  arrowhead(defs, "carpet-drag", data.colors.drag);
  el("rect", { width: 800, height: 310, fill: "url(#carpet-sky-pitch)" }, svg);
  // The air's paths around the airfoil, worked out by the notebook for each angle
  const toPage = ([x, y]) => `${(PIVOT[0] + (x - 0.25) * CHORD).toFixed(1)} ${(PIVOT[1] - y * CHORD).toFixed(1)}`;
  const flows = data.flow.map((lines) => lines.map((line) => "M" + line.map(toPage).join("L")));
  const air = Array.from({ length: Math.max(...flows.map((lines) => lines.length)) }, () => el("path", { class: "carpet-air" }, svg));
  el("text", { x: 16, y: 300, class: "carpet-note" }, svg).textContent = "The moving dashes are the air, coming from the left";
  const foil = el("path", { class: "carpet-foil", d: outlinePath(data.outline.map(([x, y]) => [x - 0.25, -y]), CHORD, CHORD) }, svg);
  const lift = el("line", { x1: PIVOT[0], y1: PIVOT[1], x2: PIVOT[0], stroke: data.colors.lift, class: "carpet-force", "marker-end": "url(#carpet-lift)" }, svg);
  const drag = el("line", { x1: PIVOT[0], y1: PIVOT[1], y2: PIVOT[1], stroke: data.colors.drag, class: "carpet-force", "marker-end": "url(#carpet-drag)" }, svg);
  const liftLabel = el("text", { x: PIVOT[0] + 14, fill: data.colors.lift }, svg);
  liftLabel.textContent = "Lift";
  const dragLabel = el("text", { y: PIVOT[1] - 12, fill: data.colors.drag }, svg);
  dragLabel.textContent = "Drag, drawn 30× too long";
  const verdict = el("text", { x: 784, y: 300, "text-anchor": "end", class: "carpet-note" }, svg);

  let plot = null;
  let playing = false;
  let last = 0;
  let drift = 0;

  function show(alpha) {
    const cl = interp(alpha, data.alphas, data.cl);
    const cd = interp(alpha, data.alphas, data.cd);
    foil.setAttribute("transform", `translate(${PIVOT[0]} ${PIVOT[1]}) rotate(${alpha})`);
    const lines = flows[Math.round((alpha - data.alphas[0]) / data.flow_step)] || [];
    air.forEach((path, i) => path.setAttribute("d", lines[i] || ""));
    const top = PIVOT[1] - 105 * cl;
    lift.setAttribute("y2", top);
    liftLabel.setAttribute("y", Math.min(top + 6, PIVOT[1] - 14));
    liftLabel.setAttribute("visibility", Math.abs(cl) < 0.3 ? "hidden" : "visible");
    const reach = PIVOT[0] + 105 * 30 * cd;
    drag.setAttribute("x2", reach);
    dragLabel.setAttribute("x", reach + 12);
    angle.textContent = `${signed(alpha)}°`;
    liftOut.textContent = cl.toFixed(2).replace("-", "−");
    dragOut.textContent = cd.toFixed(4);
    ratioOut.textContent = (cl / cd).toFixed(0).replace("-", "−");
    const nearBest = Math.abs(alpha - data.alphas[best]) < 0.75;
    ratioOut.parentElement.classList.toggle("carpet-best", nearBest);
    verdict.textContent = nearBest
      ? `Most lift for the drag: about ${signed(data.alphas[best], 0)}°`
      : cl < 0
        ? "Pointing down: the lift pushes down"
        : "";
    moveMarkers(plot, [[(alpha - data.x.a0) / data.x.da + data.x.offset, cl]]);
  }

  function frame(now) {
    drift = (now / 12) % 60; // the air always streams past
    for (const line of air) line.setAttribute("stroke-dashoffset", -drift);
    if (playing && now - last > 60) {
      last = now;
      const span = data.alphas[data.alphas.length - 1] - data.alphas[0];
      const phase = ((now / 9000) % 1) * 2; // up in 4.5 s, and back down
      const alpha = data.alphas[0] + span * (phase < 1 ? phase : 2 - phase);
      slider.value = alpha;
      show(alpha);
    }
    requestAnimationFrame(frame);
  }

  play.addEventListener("click", () => {
    playing = !playing;
    play.textContent = playing ? "❚❚ Pause" : "▶ Play";
  });
  slider.addEventListener("input", () => {
    playing = false;
    play.textContent = "▶ Play";
    show(Number(slider.value));
  });
  whenPlotted(lab, (found) => {
    plot = found;
    show(Number(slider.value));
  });
  show(Number(slider.value));
  requestAnimationFrame(frame);
}

// -- Fly three wings ---------------------------------------------------------------------------------
function flyExhibit(lab, data) {
  header(lab, data);
  const cards = html("div", { class: "carpet-cards" }, lab);
  const names = Object.keys(data.paths);
  const buttons = names.map((name) => {
    const card = html("button", { type: "button", class: "carpet-card" }, cards);
    html("strong", {}, card, `▶ ${name}`);
    html("span", {}, card, data.paths[name].about);
    return card;
  });
  const gauges = html("div", { class: "carpet-gauges" }, lab);
  const speedOut = gauge(gauges, "Airspeed");
  const massOut = gauge(gauges, "Mass");
  const liftOut = gauge(gauges, "Lift coefficient every wing must make");

  const SCALE = 52; // pixels for each unit of the airplane's outline
  const START = 250;
  const SPAN = 470;
  const LEVEL = 50;
  const GROUND = 100;
  const strips = data.airfoils.map((airfoil, i) => {
    const svg = el("svg", { viewBox: "0 0 800 112", role: "img", "aria-label": `An airplane with a ${airfoil.name} wing` }, lab);
    const defs = el("defs", {}, svg);
    sky(defs, `carpet-sky-${i}`);
    el("rect", { width: 800, height: GROUND, fill: `url(#carpet-sky-${i})` }, svg);
    el("rect", { y: GROUND, width: 800, height: 12, class: "carpet-runway" }, svg);
    const ground = el("line", { x1: 0, x2: 800, y1: GROUND + 6, y2: GROUND + 6, class: "carpet-ground" }, svg);
    el("path", { class: "carpet-foil", stroke: airfoil.color, fill: airfoil.color, d: outlinePath(airfoil.outline.map(([x, y]) => [x, -y]), 70, 70), transform: "translate(14 28)" }, svg);
    el("text", { x: 14, y: 60, fill: airfoil.color }, svg).textContent = airfoil.name;
    el("text", { x: 14, y: 80, class: "carpet-note" }, svg).textContent = airfoil.note;
    const angle = el("text", { x: 786, y: 24, "text-anchor": "end", fill: airfoil.color }, svg);
    const trail = el("line", { x1: START - 40, y1: LEVEL, y2: LEVEL, stroke: airfoil.color, class: "carpet-trail" }, svg);
    // The outline has its nose on the left and y upward. Flip both, so the airplane flies to the right.
    const d = data.airplane.map((part) => outlinePath(part.map(([x, y]) => [-x, -y]), SCALE, SCALE)).join("");
    const plane = el("path", { class: "carpet-plane", stroke: airfoil.color, fill: airfoil.color, d }, svg);
    return { airfoil, angle, ground, trail, plane, svg, lost: null, sink: 0 };
  });
  const story = html("p", { class: "carpet-story" }, lab, data.idle);

  let plot = null;
  let path = data.paths[names[0]];
  let started = 0;
  let last = 0;
  let travelled = 0;
  let running = false;

  function show(t, dt = 0) {
    const airspeed = path.airspeed[0] + (path.airspeed[1] - path.airspeed[0]) * t;
    const mass = path.mass[0] + (path.mass[1] - path.mass[0]) * t;
    const cl = (mass * data.g) / (0.5 * data.density * airspeed ** 2 * data.wing_area);
    const x = START + SPAN * t;
    const points = strips.map((strip) => {
      const { airfoil, angle, trail, plane, svg } = strip;
      const limit = airfoil.cl[airfoil.cl.length - 1]; // the most lift on this wing's line of the carpet
      const top = airfoil.alphas[airfoil.alphas.length - 1];
      if (cl > limit && strip.lost === null) strip.lost = airspeed;
      const off = strip.lost !== null;
      const alpha = off ? top : interp(cl, airfoil.cl, airfoil.alphas);
      if (off) strip.sink = Math.min(strip.sink + dt * 40, GROUND - LEVEL - 14);
      const tilt = off ? data.tilt * top - strip.sink * 0.9 : data.tilt * alpha;
      plane.setAttribute("transform", `translate(${x} ${LEVEL + strip.sink}) rotate(${-tilt})`);
      trail.setAttribute("x2", x - 62);
      svg.classList.toggle("carpet-off", off);
      angle.textContent = off
        ? `Off the carpet at ${(strip.lost / KNOT).toFixed(0)} knots: it needs more than ${top}°`
        : `${signed(alpha)}° angle of attack`;
      return [(alpha - data.x.a0) / data.x.da + (data.x.slope * airfoil.camber) / data.x.db, off ? limit : cl, off];
    });
    speedOut.textContent = `${(airspeed / KNOT).toFixed(0)} knots (${airspeed.toFixed(0)} m/s)`;
    massOut.textContent = `${Math.round(mass).toLocaleString("en-US")} kg`;
    liftOut.textContent = cl.toFixed(2);
    moveMarkers(plot, points, cl);
    return airspeed;
  }

  function frame(now) {
    if (!running) return;
    const t = Math.min((now - started) / path.seconds / 1000, 1);
    if (now - last > 45) {
      const dt = (now - last) / 1000;
      const airspeed = show(t, dt);
      travelled += dt * airspeed * 2.4; // the runway slides by faster at speed
      for (const { ground } of strips) ground.setAttribute("stroke-dashoffset", travelled);
      last = now;
    }
    if (t < 1) requestAnimationFrame(frame);
    else {
      running = false;
      story.textContent = path.after;
    }
  }

  function fly(name, button) {
    path = data.paths[name];
    for (const strip of strips) Object.assign(strip, { lost: null, sink: 0 });
    for (const other of buttons) other.classList.toggle("carpet-active", other === button);
    story.textContent = path.during;
    started = performance.now();
    last = started;
    if (!running) {
      running = true;
      requestAnimationFrame(frame);
    }
  }

  names.forEach((name, i) => buttons[i].addEventListener("click", () => fly(name, buttons[i])));
  whenPlotted(lab, (found) => {
    plot = found;
    show(0);
  });
  show(0);
}

// -- Climb with a solar airplane ---------------------------------------------------------------------
function climbExhibit(lab, data) {
  header(lab, data);
  const controls = html("div", { class: "carpet-controls" }, lab);
  const play = html("button", { type: "button" }, controls, "▶ Climb to the record");
  const altitudeLabel = html("label", {}, controls, "Altitude ");
  const altitudeIn = html("input", { type: "range", min: 0, max: data.record, step: 100, value: 0 }, altitudeLabel);
  const massLabel = html("label", {}, controls, "Payload on board ");
  const massIn = html("input", { type: "range", min: data.masses[0], max: data.masses[1], step: 10, value: data.masses[0] }, massLabel);
  const gauges = html("div", { class: "carpet-gauges" }, lab);
  const altitudeOut = gauge(gauges, "Altitude");
  const airOut = gauge(gauges, "Air, compared with sea level");
  const speedOut = gauge(gauges, "Airspeed it needs");
  const powerOut = gauge(gauges, "Power it needs");

  const H = 300;
  const svg = el("svg", { viewBox: `0 0 800 ${H}`, role: "img", "aria-label": "A solar-powered flying wing climbing into a darkening sky" }, lab);
  sky(el("defs", {}, svg), "carpet-sky-climb");
  el("rect", { width: 800, height: H, fill: "url(#carpet-sky-climb)" }, svg);
  const dark = el("rect", { width: 800, height: H, class: "carpet-space" }, svg);
  el("circle", { cx: 720, cy: 120, r: 24, class: "carpet-sun" }, svg);
  for (let km = 0; km <= 30; km += 5) {
    const y = H - 30 - (km / 30) * (H - 70);
    el("line", { x1: 0, x2: 14, y1: y, y2: y, class: "carpet-tick" }, svg);
    el("text", { x: 20, y: y + 4, class: "carpet-note" }, svg).textContent = `${km} km`;
  }
  const record = H - 30 - (data.record / 30000) * (H - 70);
  el("line", { x1: 90, x2: 800, y1: record, y2: record, class: "carpet-record" }, svg);
  el("text", { x: 96, y: record - 7, class: "carpet-note" }, svg).textContent = data.record_label;
  // The flying wing from in front: a long, slightly bowed wing with its motor pods
  const wing = el("g", { class: "carpet-wing" }, svg);
  el("path", { d: "M-170 -6Q0 12 170 -6" }, wing);
  for (let i = 0; i < data.motors; i++) {
    const x = -150 + (300 * i) / (data.motors - 1);
    el("circle", { cx: x, cy: 4.5 - 10.5 * (x / 170) ** 2 + 3, r: 3 }, wing);
  }
  // The payload hangs under the middle of the wing, and grows with the mass slider
  const payload = el("rect", { class: "carpet-payload", rx: 3 }, wing);
  const payloadText = el("text", { y: 16, "text-anchor": "start", class: "carpet-note" }, wing);
  const note = el("text", { x: 784, y: H - 12, "text-anchor": "end", class: "carpet-note" }, svg);

  let plot = null;
  let playing = false;

  function show() {
    const altitude = Number(altitudeIn.value);
    const mass = Number(massIn.value);
    const density = interp(altitude, data.altitudes, data.density);
    const speed = Math.sqrt((2 * mass * data.g) / (density * data.wing_area * data.lift_coefficient));
    const power = ((mass * data.g) / data.lift_to_drag) * speed / 1000;
    wing.setAttribute("transform", `translate(420 ${H - 30 - (altitude / 30000) * (H - 70)})`);
    const carried = mass - data.masses[0];
    const side = 6 + 26 * Math.sqrt(carried / (data.masses[1] - data.masses[0]));
    payload.setAttribute("x", -side / 2);
    payload.setAttribute("y", 8);
    payload.setAttribute("width", side);
    payload.setAttribute("height", carried > 0 ? side * 0.7 : 0);
    payloadText.setAttribute("x", side / 2 + 8);
    payloadText.setAttribute("y", 8 + side * 0.5);
    payloadText.textContent = carried > 0 ? `${data.payload_label}: ${Math.round(carried)} kg` : "";
    dark.setAttribute("opacity", Math.min(altitude / 32000, 0.92));
    altitudeOut.textContent = `${Math.round(altitude / 0.3048 / 100) * 100 === 0 ? 0 : (Math.round(altitude / 0.3048 / 100) * 100).toLocaleString("en-US")} ft (${(altitude / 1000).toFixed(1)} km)`;
    airOut.textContent = `${((density / data.density[0]) * 100).toFixed(density / data.density[0] < 0.1 ? 1 : 0)}%`;
    speedOut.textContent = `${(speed / KNOT).toFixed(0)} knots (${speed.toFixed(0)} m/s)`;
    powerOut.textContent = `${power.toFixed(1)} kW`;
    note.textContent = `${Math.round(mass).toLocaleString("en-US")} kg, flying ${(speed / data.sea_level_speed).toFixed(1)}× as fast as it would at sea level`;
    moveMarkers(plot, [[altitude / data.x.da + (data.x.slope * (mass - data.x.b0)) / data.x.db, power]]);
  }

  function frame() {
    if (!playing) return;
    const next = Math.min(Number(altitudeIn.value) + 150, data.record);
    altitudeIn.value = next;
    show();
    if (next >= data.record) {
      playing = false;
      play.textContent = "↺ Climb again";
    } else requestAnimationFrame(frame);
  }

  play.addEventListener("click", () => {
    if (playing) {
      playing = false;
      play.textContent = "▶ Climb to the record";
      return;
    }
    if (Number(altitudeIn.value) >= data.record) altitudeIn.value = 0;
    playing = true;
    play.textContent = "❚❚ Pause";
    requestAnimationFrame(frame);
  });
  for (const input of [altitudeIn, massIn]) input.addEventListener("input", show);
  whenPlotted(lab, (found) => {
    plot = found;
    show();
  });
  show();
}

for (const lab of document.querySelectorAll(".carpet-lab[data-carpet-exhibit]")) {
  const data = JSON.parse(lab.querySelector("script[type='application/json']").textContent);
  lab.hidden = false;
  lab.parentElement.querySelector(".carpet-lab-fallback")?.remove();
  const exhibits = { pitch: pitchExhibit, fly: flyExhibit, climb: climbExhibit };
  exhibits[lab.dataset.carpetExhibit](lab, data);
}
