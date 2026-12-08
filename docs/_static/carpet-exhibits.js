// Animations for the carpet plot guide, drawn as SVG above a Plotly carpet. Plotly can't animate a
// figure that holds a carpet without redrawing it on every frame, which makes it flash. So the moving
// airfoil and airplanes are drawn here, and the markers on the carpet are layout shapes, which
// Plotly moves without redrawing the traces.
//
// Each <div class="carpet-lab" data-carpet-exhibit="pitch|fly"> holds its data as JSON, written by
// the notebook, and drives the first Plotly figure in the same cell's output.

const NS = "http://www.w3.org/2000/svg";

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

function arrowhead(svg, id, color) {
  const marker = el("marker", { id, viewBox: "0 0 10 10", refX: 8, refY: 5, markerWidth: 5, markerHeight: 5, orient: "auto-start-reverse" }, el("defs", {}, svg));
  el("path", { d: "M0 0L10 5L0 10Z", fill: color }, marker);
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
  points.forEach(([x, y], i) => {
    update[`shapes[${i}].xanchor`] = x;
    update[`shapes[${i}].yanchor`] = y;
  });
  if (level !== undefined) {
    update[`shapes[${points.length}].y0`] = level;
    update[`shapes[${points.length}].y1`] = level;
  }
  window.Plotly.relayout(plot, update);
}

// -- Pitch the airfoil -------------------------------------------------------------------------------
function pitchExhibit(lab, data) {
  const controls = html("div", { class: "carpet-controls" }, lab);
  const play = html("button", { type: "button" }, controls, "▶ Play");
  const label = html("label", {}, controls, "Angle of attack ");
  const slider = html("input", { type: "range", min: data.alphas[0], max: data.alphas[data.alphas.length - 1], step: 0.5, value: data.alphas[0] }, label);
  const readout = html("output", {}, controls);

  const CHORD = 380;
  const PIVOT = [330, 185];
  const svg = el("svg", { viewBox: "0 0 800 290", role: "img", "aria-label": "An airfoil tilting in an airflow, with its lift and drag as arrows" }, lab);
  arrowhead(svg, "carpet-wind", "currentColor");
  arrowhead(svg, "carpet-lift", data.colors.lift);
  arrowhead(svg, "carpet-drag", data.colors.drag);
  for (const y of [65, 125, 185, 245]) {
    el("line", { x1: 30, x2: 130, y1: y, y2: y, class: "carpet-wind", "marker-end": "url(#carpet-wind)" }, svg);
  }
  const foil = el("path", { class: "carpet-foil", d: outlinePath(data.outline.map(([x, y]) => [x - 0.25, -y]), CHORD, CHORD) }, svg);
  const lift = el("line", { x1: PIVOT[0], y1: PIVOT[1], x2: PIVOT[0], stroke: data.colors.lift, class: "carpet-force", "marker-end": "url(#carpet-lift)" }, svg);
  const drag = el("line", { x1: PIVOT[0], y1: PIVOT[1], y2: PIVOT[1], stroke: data.colors.drag, class: "carpet-force", "marker-end": "url(#carpet-drag)" }, svg);
  el("text", { x: PIVOT[0] + 12, y: 22, fill: data.colors.lift }, svg).textContent = "Lift";
  const dragLabel = el("text", { y: PIVOT[1] - 10, fill: data.colors.drag }, svg);
  dragLabel.textContent = "Drag × 30";

  let plot = null;
  let playing = false;
  let last = 0;

  function show(alpha) {
    const cl = interp(alpha, data.alphas, data.cl);
    const cd = interp(alpha, data.alphas, data.cd);
    foil.setAttribute("transform", `translate(${PIVOT[0]} ${PIVOT[1]}) rotate(${alpha})`);
    lift.setAttribute("y2", PIVOT[1] - 100 * cl);
    const reach = PIVOT[0] + 100 * 30 * cd;
    drag.setAttribute("x2", reach);
    dragLabel.setAttribute("x", reach + 10);
    readout.textContent = `${signed(alpha)}°: lift coefficient ${cl.toFixed(2).replace("-", "−")}, drag coefficient ${cd.toFixed(4)}`;
    moveMarkers(plot, [[(alpha - data.x.a0) / data.x.da + data.x.offset, cl]]);
  }

  function frame(now) {
    if (!playing) return;
    if (now - last > 60) {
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
    if (playing) requestAnimationFrame(frame);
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
}

// -- Fly three airfoils ------------------------------------------------------------------------------
function flyExhibit(lab, data) {
  const controls = html("div", { class: "carpet-controls" }, lab);
  const buttons = Object.keys(data.paths).map((name) => html("button", { type: "button" }, controls, `▶ ${name}`));
  const readout = html("output", {}, controls);

  const SCALE = 50; // pixels for each unit of the airplane's outline
  const START = 120;
  const SPAN = 580;
  const strips = data.airfoils.map((airfoil, i) => {
    const svg = el("svg", { viewBox: "0 0 800 92", role: "img", "aria-label": `An airplane with a ${airfoil.name} wing in level flight` }, lab);
    el("path", { class: "carpet-foil", stroke: airfoil.color, fill: airfoil.color, d: outlinePath(airfoil.outline.map(([x, y]) => [x, -y]), 64, 64), transform: "translate(14 30)" }, svg);
    el("text", { x: 14, y: 62, fill: airfoil.color }, svg).textContent = airfoil.name;
    const angle = el("text", { x: 786, y: 24, "text-anchor": "end", fill: airfoil.color }, svg);
    const ground = el("line", { x1: 0, x2: 800, y1: 84, y2: 84, class: "carpet-ground" }, svg);
    const trail = el("line", { x1: START, y1: 44, y2: 44, stroke: airfoil.color, class: "carpet-trail" }, svg);
    // The outline has its nose on the left and y upward. Flip both, so the airplane flies to the right.
    const d = data.airplane.map((part) => outlinePath(part.map(([x, y]) => [-x, -y]), SCALE, SCALE)).join("");
    const plane = el("path", { class: "carpet-plane", stroke: airfoil.color, fill: airfoil.color, d }, svg);
    return { airfoil, angle, ground, trail, plane, i };
  });

  let plot = null;
  let path = null;
  let started = 0;
  let last = 0;
  let travelled = 0;

  function show(t) {
    const airspeed = path.airspeed[0] + (path.airspeed[1] - path.airspeed[0]) * t;
    const mass = path.mass[0] + (path.mass[1] - path.mass[0]) * t;
    const cl = (mass * data.g) / (0.5 * data.density * airspeed ** 2 * data.wing_area);
    const points = strips.map(({ airfoil, angle, trail, plane }) => {
      const alpha = interp(cl, airfoil.cl, airfoil.alphas);
      const x = START + SPAN * t;
      plane.setAttribute("transform", `translate(${x} 44) rotate(${-data.tilt * alpha})`);
      trail.setAttribute("x2", x - 58);
      angle.textContent = `${signed(alpha)}° angle of attack`;
      return [(alpha - data.x.a0) / data.x.da + (data.x.slope * airfoil.camber) / data.x.db, cl];
    });
    readout.textContent = `${airspeed.toFixed(0)} m/s at ${Math.round(mass).toLocaleString("en-US")} kg needs a lift coefficient of ${cl.toFixed(2)}`;
    moveMarkers(plot, points, cl);
    return airspeed;
  }

  function frame(now) {
    const t = Math.min((now - started) / 7000, 1);
    if (now - last > 50) {
      const airspeed = show(t);
      travelled += ((now - last) / 1000) * airspeed * 2.2; // the ground slides by faster at speed
      for (const { ground } of strips) ground.setAttribute("stroke-dashoffset", travelled);
      last = now;
    }
    if (t < 1) requestAnimationFrame(frame);
  }

  function fly(name) {
    path = data.paths[name];
    started = performance.now();
    last = started;
    requestAnimationFrame(frame);
  }

  Object.keys(data.paths).forEach((name, i) => buttons[i].addEventListener("click", () => fly(name)));
  path = Object.values(data.paths)[0];
  whenPlotted(lab, (found) => {
    plot = found;
    show(0);
  });
  show(0);
}

for (const lab of document.querySelectorAll(".carpet-lab[data-carpet-exhibit]")) {
  const data = JSON.parse(lab.querySelector("script[type='application/json']").textContent);
  lab.hidden = false;
  lab.parentElement.querySelector(".carpet-lab-fallback")?.remove();
  if (lab.dataset.carpetExhibit === "pitch") pitchExhibit(lab, data);
  else flyExhibit(lab, data);
}
