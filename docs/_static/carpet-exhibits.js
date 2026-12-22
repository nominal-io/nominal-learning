// Animations for the carpet plot guide, drawn as SVG above a Plotly carpet. Plotly can't animate a
// figure that holds a carpet without redrawing it on every frame, which makes it flash. So the moving
// airfoil and airplanes are drawn here, and the markers on the carpet are layout shapes, which
// Plotly moves without redrawing the traces.
//
// Each <div class="carpet-lab" data-carpet-exhibit="…"> holds its data as JSON, written by
// the notebook, and drives the first Plotly figure in the same cell's output, if there is one. The words on screen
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

// -- Helios in three dimensions -----------------------------------------------------------------------
// three.js, loaded only when the Helios animation comes near the screen, and only once the reader has
// scrolled, moved the pointer, touched the page or pressed a key. The flat drawing stays until then, and
// if three.js can't load or the browser has no WebGL.
//
// The wait for the reader is for crawlers. Google's renderer lays a page out in one very tall window, so
// everything is "near the screen" at once, and it draws WebGL in software. The scene then ran for over 20 s
// there ("GPU stall due to ReadPixels" in its console), and Search Console's live test of the page failed.
const THREE_URL = "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js";
const READER_EVENTS = ["scroll", "pointermove", "pointerdown", "touchstart", "keydown", "wheel"];
const readerIsHere = new Promise((resolve) => {
  const done = () => {
    for (const name of READER_EVENTS) removeEventListener(name, done, true);
    resolve();
  };
  for (const name of READER_EVENTS) addEventListener(name, done, { capture: true, passive: true });
});
const EARTH = 6371; // km

// A square picture drawn with the 2D canvas, as a repeating texture
function painted(T, size, paint) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = size;
  paint(canvas.getContext("2d"), size);
  const texture = new T.CanvasTexture(canvas);
  texture.wrapS = texture.wrapT = T.RepeatWrapping;
  texture.colorSpace = T.SRGBColorSpace;
  return texture;
}

// Smooth noise that repeats at its edges, as size × size values from 0 to 1. Clouds and sea are made of it.
function noise(size, octaves, seed) {
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const out = new Float32Array(size * size);
  let strength = 1;
  let total = 0;
  for (let octave = 0; octave < octaves; octave++) {
    const cells = 4 << octave;
    const lattice = Float32Array.from({ length: cells * cells }, random);
    const at = (x, y) => lattice[(y % cells) * cells + (x % cells)];
    for (let j = 0; j < size; j++) {
      const y = (j / size) * cells;
      const y0 = Math.floor(y);
      const fy = (y - y0) ** 2 * (3 - 2 * (y - y0));
      for (let i = 0; i < size; i++) {
        const x = (i / size) * cells;
        const x0 = Math.floor(x);
        const fx = (x - x0) ** 2 * (3 - 2 * (x - x0));
        const top = at(x0, y0) + (at(x0 + 1, y0) - at(x0, y0)) * fx;
        const bottom = at(x0, y0 + 1) + (at(x0 + 1, y0 + 1) - at(x0, y0 + 1)) * fx;
        out[j * size + i] += strength * (top + (bottom - top) * fy);
      }
    }
    total += strength;
    strength *= 0.55;
  }
  return out.map((value) => value / total);
}

const smooth = (low, high, value) => {
  const t = Math.min(Math.max((value - low) / (high - low), 0), 1);
  return t * t * (3 - 2 * t);
};

// A repeating picture whose pixels come from noise: colour(n) gives [red, green, blue, alpha], each 0 to 255
function fromNoise(T, size, octaves, seed, colour) {
  const values = noise(size, octaves, seed);
  return painted(T, size, (c) => {
    const image = c.createImageData(size, size);
    values.forEach((value, i) => image.data.set(colour(value), i * 4));
    c.putImageData(image, 0, 0);
  });
}

// Returns { update(altitude, mass, airspeed) }, or throws if the scene can't be drawn
async function heliosScene(stage, data) {
  const T = await import(THREE_URL);
  const canvas = html("canvas", { role: "img", "aria-label": "A three-dimensional model of Helios in flight, which you can turn by dragging" }, stage);
  const renderer = new T.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.autoClear = false;
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  const SUN = new T.Vector3(-0.45, 0.42, 0.79).normalize();

  // The far scene, in kilometres: the sky, the sun, the sea and two layers of cloud
  const far = new T.Scene();
  const farCamera = new T.PerspectiveCamera(42, 2, 0.005, 6000);
  const skyShader = () =>
    new T.ShaderMaterial({
      side: T.BackSide,
      depthWrite: false,
      uniforms: { zenith: { value: new T.Color() }, haze: { value: new T.Color() }, dip: { value: 0 }, band: { value: 1 }, glare: { value: 0.5 }, sun: { value: SUN } },
      vertexShader: "varying vec3 vDir; void main() { vDir = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader:
        "uniform vec3 zenith; uniform vec3 haze; uniform vec3 sun; uniform float dip; uniform float band; uniform float glare; varying vec3 vDir;" +
        "void main() { vec3 dir = normalize(vDir); float up = asin(dir.y) + dip;" +
        "  vec3 colour = mix(haze, zenith, pow(clamp(up / band, 0.0, 1.0), 0.5));" +
        "  float toSun = max(dot(dir, sun), 0.0);" +
        "  colour += vec3(1.0, 0.86, 0.62) * (pow(toSun, 6.0) * 0.28 + pow(toSun, 90.0) * 0.7) * glare;" +
        "  gl_FragColor = vec4(colour, 1.0); }",
    });
  const sky = skyShader();
  const dome = new T.Mesh(new T.SphereGeometry(3000, 48, 32), sky);
  far.add(dome);
  far.fog = new T.Fog(0xffffff, 1, 100);
  const sunlight = new T.DirectionalLight(0xfff2d8, 3);
  sunlight.position.copy(SUN);
  far.add(sunlight, new T.AmbientLight(0xbfd9ff, 1.1));

  // A part of the Earth's sphere, `above` kilometres over the sea, with one copy of its picture every `tile` km
  function layer(above, tile, material, turn = 0) {
    const cap = new T.SphereGeometry(EARTH + above, 180, 180, 0, 2 * Math.PI, 0, 0.13);
    const spot = cap.attributes.position;
    const [cos, sin] = [Math.cos(turn), Math.sin(turn)];
    for (let i = 0; i < spot.count; i++) {
      const [x, z] = [spot.getX(i) / tile, spot.getZ(i) / tile];
      cap.attributes.uv.setXY(i, x * cos - z * sin, x * sin + z * cos);
    }
    const mesh = new T.Mesh(cap, material);
    far.add(mesh);
    return mesh;
  }
  const water = fromNoise(T, 256, 6, 11, (n) => [10 + 24 * n, 44 + 46 * n, 84 + 60 * n, 255]);
  layer(0, 9, new T.MeshPhongMaterial({ map: water, specular: 0xfff0d0, shininess: 22 }));
  const puffs = fromNoise(T, 512, 7, 5, (n) => [255, 255, 255, 235 * smooth(0.5, 0.68, n)]);
  const wisps = fromNoise(T, 512, 5, 23, (n) => [255, 255, 255, 150 * smooth(0.56, 0.8, n)]);
  for (const texture of [water, puffs, wisps]) texture.anisotropy = renderer.capabilities.getMaxAnisotropy();
  const cloud = (map) => new T.MeshLambertMaterial({ map, transparent: true, depthWrite: false, side: T.DoubleSide, emissive: 0x8fa3bd });
  const low = layer(1.6, 46, cloud(puffs)); // puffy clouds, 1.6 km up
  const high = layer(9, 170, cloud(wisps), 0.9); // thin clouds, 9 km up
  low.renderOrder = 1;
  high.renderOrder = 2;
  const glow = painted(T, 128, (c, size) => {
    const light = c.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
    light.addColorStop(0, "rgba(255, 255, 255, 1)");
    light.addColorStop(0.1, "rgba(255, 246, 214, 1)");
    light.addColorStop(0.28, "rgba(255, 220, 130, 0.3)");
    light.addColorStop(1, "rgba(255, 220, 130, 0)");
    c.fillStyle = light;
    c.fillRect(0, 0, size, size);
  });
  const sun = new T.Sprite(new T.SpriteMaterial({ map: glow, fog: false, depthTest: false, blending: T.AdditiveBlending }));
  sun.scale.setScalar(640);
  sun.renderOrder = 3;
  far.add(sun);

  // The near scene, in metres: the airplane
  const near = new T.Scene();
  const camera = new T.PerspectiveCamera(42, 2, 1, 2000);
  const daylight = new T.DirectionalLight(0xfff2d8, 3.2);
  daylight.position.copy(SUN);
  const ambient = new T.HemisphereLight(0xcfe4fb, 0x2a5d8f, 1.2);
  near.add(daylight, ambient);
  // What the airplane's shiny parts reflect: a small copy of the sky, redrawn as the airplane climbs
  const mirrored = new T.Scene();
  const mirroredSky = skyShader();
  mirrored.add(new T.Mesh(new T.SphereGeometry(50, 32, 16), mirroredSky));
  const reflector = new T.PMREMGenerator(renderer);
  let reflection = null;
  let reflectedAt = -1e9;

  const HALF = data.span / 2;
  const cells = painted(T, 64, (c, size) => {
    c.fillStyle = "#1a2f6e";
    c.fillRect(0, 0, size, size);
    c.strokeStyle = "#4a6cc0";
    c.lineWidth = 2;
    c.strokeRect(0, 0, size, size);
    c.strokeRect(0, 0, size / 2, size);
  });
  cells.repeat.set(2, 3);
  const ribs = painted(T, 64, (c, size) => {
    c.fillStyle = "#f6f3ea";
    c.fillRect(0, 0, size, size);
    c.fillStyle = "#b9b4a6";
    c.fillRect(0, 0, 5, size); // a rib
    c.fillRect(0, size * 0.72, size, 3); // the spar
  });
  ribs.repeat.set(3, 1);
  const skin = new T.MeshStandardMaterial({ color: 0xf3f1ea, roughness: 0.55 });
  const film = new T.MeshStandardMaterial({ map: ribs, roughness: 0.4, emissive: 0x4a4636, transparent: true, opacity: 0.9 }); // the clear skin under the wing
  const solar = new T.MeshPhysicalMaterial({ map: cells, roughness: 0.22, metalness: 0.35, clearcoat: 0.5, clearcoatRoughness: 0.1 });
  const dark = new T.MeshStandardMaterial({ color: 0x30343c, roughness: 0.6 });
  const airplane = new T.Group();
  near.add(airplane);
  // The wing is a row of short boxes, so it can bow. x is along the span, y is up, and z is forward.
  const PIECES = 60;
  const piece = new T.BoxGeometry(data.span / PIECES + 0.05, 0.28, data.chord);
  const wing = Array.from({ length: PIECES }, (_, i) => {
    const mesh = new T.Mesh(piece, [skin, skin, solar, film, skin, skin]);
    mesh.userData.x = -HALF + ((i + 0.5) * data.span) / PIECES;
    airplane.add(mesh);
    return mesh;
  });
  const blade = new T.BoxGeometry(2, 0.14, 0.04);
  const disc = new T.CircleGeometry(1, 24);
  const blur = new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.14, side: T.DoubleSide, depthWrite: false });
  const propellers = [];
  const motors = Array.from({ length: data.motors }, (_, i) => {
    const motor = new T.Group();
    motor.userData.x = -HALF * 0.92 + (data.span * 0.92 * i) / (data.motors - 1);
    const body = new T.Mesh(new T.CylinderGeometry(0.16, 0.1, 1.3, 10), skin);
    body.rotation.x = Math.PI / 2;
    body.position.z = data.chord / 2 + 0.3;
    const propeller = new T.Group();
    propeller.position.z = data.chord / 2 + 1;
    propeller.add(new T.Mesh(blade, dark), new T.Mesh(disc, blur));
    propeller.rotation.z = i; // so the blades don't all line up
    propellers.push(propeller);
    motor.add(body, propeller);
    airplane.add(motor);
    return motor;
  });
  const pods = Array.from({ length: data.pods }, (_, i) => {
    const pod = new T.Group();
    pod.userData.x = ((i - (data.pods - 1) / 2) * data.span) / (data.pods + 1); // at the joints of the six wing panels
    const body = new T.Mesh(new T.CapsuleGeometry(0.32, 2.2, 6, 12), skin);
    body.rotation.x = Math.PI / 2;
    body.position.y = -1.15;
    const strut = new T.Mesh(new T.BoxGeometry(0.12, 1, 1.4), skin);
    strut.position.y = -0.5;
    pod.add(body, strut);
    for (const z of [-0.8, 0.9]) {
      const wheel = new T.Mesh(new T.CylinderGeometry(0.28, 0.28, 0.16, 14), dark);
      wheel.rotation.z = Math.PI / 2;
      wheel.position.set(0, -1.6, z);
      pod.add(wheel);
    }
    airplane.add(pod);
    return pod;
  });
  const payload = new T.Mesh(new T.BoxGeometry(1, 1, 1), new T.MeshStandardMaterial({ color: 0x19d3f3, emissive: 0x0d7f92, roughness: 0.3 }));
  airplane.add(payload);

  // Streaks of air going past, at the airplane's true airspeed
  const STREAKS = 90;
  const BOX = [150, 50, 260]; // metres of air around the airplane that the streaks fill
  const streakAt = Float32Array.from({ length: STREAKS * 3 }, (_, i) => (Math.random() - 0.5) * BOX[i % 3]);
  const streakLine = new T.BufferGeometry();
  streakLine.setAttribute("position", new T.BufferAttribute(new Float32Array(STREAKS * 6), 3));
  near.add(new T.LineSegments(streakLine, new T.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.2, depthWrite: false })));

  // How far the wing tips rise above the middle, in metres. Drawn to show the idea, not measured.
  let bow = 2;
  function bend(tips) {
    const height = (x) => tips * (x / HALF) ** 2;
    const slope = (x) => Math.atan((2 * tips * x) / HALF ** 2);
    for (const part of [...wing, ...motors, ...pods]) {
      part.position.set(part.userData.x, height(part.userData.x), 0);
      part.rotation.z = slope(part.userData.x);
    }
  }

  // Turning the view: drag sideways and up or down, and it keeps turning for a moment when you let go.
  // Until the first drag it turns slowly by itself.
  const view = { around: 0.7, above: 0.16, spin: [0.1, 0], touched: false, from: null };
  canvas.addEventListener("pointerdown", (event) => {
    view.from = [event.clientX, event.clientY];
    view.touched = true;
    view.spin = [0, 0];
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener("pointermove", (event) => {
    if (!view.from) return;
    view.spin = [-(event.clientX - view.from[0]) * 0.5, (event.clientY - view.from[1]) * 0.36];
    view.around += view.spin[0] * 0.016;
    view.above += view.spin[1] * 0.016;
    view.from = [event.clientX, event.clientY];
  });
  for (const type of ["pointerup", "pointercancel"]) canvas.addEventListener(type, () => (view.from = null));

  const state = { altitude: 0, mass: data.masses[0], airspeed: 10 };
  const LOW = new T.Color(0x3f8fe6);
  const HIGH = new T.Color(0x01030a);
  const HAZE = new T.Color(0xdcecff);
  const RIM = new T.Color(0x5aa7ff);
  let visible = true;
  let last = performance.now();
  let time = 0;

  function resize() {
    const width = stage.clientWidth;
    const height = Math.round(width * 0.56);
    if (canvas.width !== Math.round(width * renderer.getPixelRatio())) renderer.setSize(width, height, false);
    canvas.style.height = `${height}px`;
    camera.aspect = farCamera.aspect = width / height;
    camera.updateProjectionMatrix();
    farCamera.updateProjectionMatrix();
  }

  function draw(now) {
    requestAnimationFrame(draw);
    const dt = Math.min((now - last) / 1000, 0.1);
    last = now;
    if (!visible || !stage.clientWidth) return;
    time += dt;
    resize();
    if (!view.from) {
      view.around += view.spin[0] * dt;
      view.above += view.spin[1] * dt;
      const keep = view.touched ? Math.exp(-dt * 3) : 1; // a drag's spin dies away
      view.spin = [view.spin[0] * keep, view.spin[1] * keep];
    }
    view.above = Math.min(Math.max(view.above, -0.5), 1.4);

    // The airplane: its wing bows more with more payload, flexes a little, and sways
    const carried = (state.mass - data.masses[0]) / (data.masses[1] - data.masses[0]);
    bow += (2 + 5 * carried - bow) * Math.min(dt * 5, 1);
    bend(bow + 0.3 * Math.sin(time * 1.3));
    const side = 0.35 + 1.5 * Math.sqrt(carried);
    payload.visible = carried > 0;
    payload.scale.setScalar(side);
    payload.position.set(0, -1.75 - side / 2, 0.2);
    airplane.rotation.z = Math.sin(time * 0.5) * 0.025;
    airplane.rotation.x = Math.sin(time * 0.37) * 0.014;
    airplane.position.y = Math.sin(time * 0.6) * 0.5;
    for (const propeller of propellers) propeller.rotation.z += dt * (5 + state.airspeed * 0.6);
    const ends = streakLine.attributes.position;
    const length = 0.5 + state.airspeed * 0.05;
    for (let i = 0; i < STREAKS; i++) {
      let z = streakAt[i * 3 + 2] - state.airspeed * dt;
      if (z < -BOX[2] / 2) z += BOX[2];
      streakAt[i * 3 + 2] = z;
      ends.setXYZ(i * 2, streakAt[i * 3], streakAt[i * 3 + 1], z);
      ends.setXYZ(i * 2 + 1, streakAt[i * 3], streakAt[i * 3 + 1], z + length);
    }
    ends.needsUpdate = true;

    const distance = 54;
    camera.position.set(Math.sin(view.around) * Math.cos(view.above) * distance, Math.sin(view.above) * distance, Math.cos(view.around) * Math.cos(view.above) * distance);
    camera.lookAt(0, 1.5, 0);

    // The far scene from the same angle, at the airplane's altitude
    const km = Math.max(state.altitude / 1000 + 0.08 + camera.position.y / 1000, 0.01);
    const share = Math.min(state.altitude / 30000, 1);
    const horizon = Math.sqrt(2 * EARTH * km + km * km);
    farCamera.position.set(0, EARTH + km, 0);
    farCamera.quaternion.copy(camera.quaternion);
    dome.position.copy(farCamera.position);
    for (const { uniforms } of [sky, mirroredSky]) {
      uniforms.zenith.value.copy(LOW).lerp(HIGH, share ** 0.65);
      uniforms.haze.value.copy(HAZE).lerp(RIM, share);
      uniforms.dip.value = Math.acos(EARTH / (EARTH + km));
      uniforms.band.value = 1.2 - 1.08 * share ** 0.55;
      uniforms.glare.value = 1 - 0.55 * share;
    }
    far.fog.color.copy(sky.uniforms.haze.value);
    far.fog.near = horizon * 0.1;
    far.fog.far = Math.max(horizon, 45) * 0.97;
    puffs.offset.y += (dt * 0.012) / 46; // the clouds drift on the wind
    wisps.offset.x += (dt * 0.03) / 170;
    sun.position.copy(farCamera.position).addScaledVector(SUN, 2500);
    ambient.intensity = 1.2 - 0.8 * share; // less light from the sky, high up
    if (Math.abs(state.altitude - reflectedAt) > 1500) {
      reflectedAt = state.altitude;
      reflection?.dispose();
      reflection = reflector.fromScene(mirrored, 0.03);
      near.environment = reflection.texture;
    }

    renderer.clear();
    renderer.render(far, farCamera);
    renderer.clearDepth();
    renderer.render(near, camera);
  }

  new IntersectionObserver(([entry]) => (visible = entry.isIntersecting)).observe(stage);
  requestAnimationFrame(draw);
  return { update: (altitude, mass, airspeed) => Object.assign(state, { altitude, mass, airspeed }) };
}

// -- Climb with a solar airplane ---------------------------------------------------------------------
function climbExhibit(lab, data) {
  header(lab, data);
  const controls = html("div", { class: "carpet-controls" }, lab);
  const play = html("button", { type: "button" }, controls, "▶ Climb to the record");
  const altitudeLabel = html("label", {}, controls, "Altitude ");
  const altitudeIn = html("input", { type: "range", min: 0, max: data.record, step: 100, value: 0 }, altitudeLabel);
  const massLabel = html("label", {}, controls, "Payload on board ");
  const massIn = html("input", { type: "range", min: data.masses[0], max: data.masses[1], step: 1, value: data.masses[0] }, massLabel);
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

  // The same airplane in three dimensions, which takes the drawing's place once it has loaded
  const stage = html("div", { class: "carpet-stage", hidden: "" }, lab);
  const stageNote = html("p", { class: "carpet-stage-note" }, stage);
  html("p", { class: "carpet-stage-hint" }, stage, data.hint);
  let model = null;
  const watcher = new IntersectionObserver(
    ([entry]) => {
      if (!entry.isIntersecting) return;
      watcher.disconnect();
      readerIsHere
        .then(() => {
          stage.hidden = false;
          return heliosScene(stage, data);
        })
        .then(
          (scene) => {
            model = scene;
            svg.remove();
            show();
          },
          () => stage.remove(), // no WebGL, or no network: keep the flat drawing
        );
    },
    { rootMargin: "600px" },
  );
  watcher.observe(lab);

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
    stageNote.textContent = `${Math.round(mass).toLocaleString("en-US")} kg${carried > 0 ? `, with ${Math.round(carried)} kg of payload in blue` : ", empty"} · ${(speed / data.sea_level_speed).toFixed(1)}× its sea-level airspeed`;
    model?.update(altitude, mass, speed);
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

// -- The small airplane's drag carpet -----------------------------------------------------------------
// Helpers for the animations of the small airplane. `airplane` holds the numbers of the notebook's
// drag() function, so the animations and the carpets agree.
function dragParts(airplane, airspeed, mass, density) {
  const q = (density * airspeed ** 2) / 2;
  const cl = (mass * airplane.g) / (q * airplane.wing_area);
  const body = airplane.cd0 * q * airplane.wing_area;
  const lift = (cl ** 2 / (Math.PI * airplane.aspect_ratio * airplane.efficiency)) * q * airplane.wing_area;
  return { body, lift, total: body + lift };
}

const planeSize = (mass) => 44 * (mass / 1000) ** 1.3; // heavier is drawn bigger
// The outline has its nose on the left and y upward. Flip both, so the airplane flies to the right.
const planePath = (airplane, size) => airplane.outline.map((part) => outlinePath(part.map(([x, y]) => [-x, -y]), size, size)).join("");
const knots = (airspeed) => `${(airspeed / KNOT).toFixed(0)} knots (${airspeed.toFixed(0)} m/s)`;
const whole = (value, unit) => `${Math.round(value).toLocaleString("en-US")} ${unit}`;
const cheaterX = (x, airspeed, mass, slope = x.slope) => (airspeed - x.v0) / x.dv + (slope * (mass - x.m0)) / x.dm;
const sliderStep = (plot) => plot?.layout?.sliders?.[0]?.active ?? 0;

function range(parent, text, min, max, step, value) {
  const label = html("label", {}, parent, `${text} `);
  return html("input", { type: "range", min, max, step, value }, label);
}

// Level dashes that stream past, faster at a higher airspeed
function streaks(svg, heights) {
  const lines = heights.map((y) => el("line", { x1: 0, x2: 800, y1: y, y2: y, class: "carpet-air" }, svg));
  let travelled = 0;
  return (dt, airspeed) => {
    travelled += dt * airspeed * 3;
    for (const line of lines) line.setAttribute("stroke-dashoffset", travelled);
  };
}

// Run `step(dt)` on every frame, with dt in seconds
function everyFrame(step) {
  let last = performance.now();
  const frame = (now) => {
    step(Math.min((now - last) / 1000, 0.1));
    last = now;
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
}

// -- Five airplanes at one airspeed -------------------------------------------------------------------
function lineupExhibit(lab, data) {
  header(lab, data);
  const controls = html("div", { class: "carpet-controls" }, lab);
  const play = html("button", { type: "button" }, controls, "▶ Speed up and slow down");
  const speedIn = range(controls, "Airspeed", data.speeds[0], data.speeds[1], 0.5, data.speeds[0]);
  const gauges = html("div", { class: "carpet-gauges" }, lab);
  const speedOut = gauge(gauges, "Airspeed, the same for all five");
  const lightOut = gauge(gauges, `Drag of the ${whole(data.masses[0], "kg")} airplane`);
  const heavyOut = gauge(gauges, `Drag of the ${whole(data.masses[data.masses.length - 1], "kg")} airplane`);

  const LANE = 60;
  const NOSE = 620;
  const H = LANE * data.masses.length + 34;
  const svg = el("svg", { viewBox: `0 0 800 ${H}`, role: "img", "aria-label": "Five airplanes of different masses flying side by side, each with its drag as an arrow" }, lab);
  const defs = el("defs", {}, svg);
  sky(defs, "carpet-sky-lineup");
  arrowhead(defs, "carpet-lineup-lift", data.colors.lift);
  el("rect", { width: 800, height: H, fill: "url(#carpet-sky-lineup)" }, svg);
  const stream = streaks(svg, data.masses.map((_, i) => LANE * i + 58));
  const lanes = data.masses.map((mass, i) => {
    const y = LANE * i + 34;
    const size = planeSize(mass);
    const tail = NOSE - size - 12;
    el("path", { class: "carpet-plane", stroke: data.colors.plane, fill: data.colors.plane, d: planePath(data.airplane, size), transform: `translate(${NOSE} ${y})` }, svg);
    el("text", { x: 786, y: y + 5, "text-anchor": "end", fill: data.colors.plane }, svg).textContent = whole(mass, "kg");
    const body = el("line", { x1: tail, y1: y, y2: y, stroke: data.colors.body, class: "carpet-force" }, svg);
    const lift = el("line", { y1: y, y2: y, stroke: data.colors.lift, class: "carpet-force", "marker-end": "url(#carpet-lineup-lift)" }, svg);
    const text = el("text", { y: y + 5, "text-anchor": "end", class: "carpet-note" }, svg);
    return { mass, tail, body, lift, text };
  });
  const key = el("text", { x: 16, y: H - 10, class: "carpet-note" }, svg);
  el("tspan", { fill: data.colors.body, "font-weight": 600 }, key).textContent = "■ ";
  el("tspan", {}, key).textContent = "drag the airplane has with no lift   ";
  el("tspan", { fill: data.colors.lift, "font-weight": 600 }, key).textContent = "■ ";
  el("tspan", {}, key).textContent = "extra drag from making lift";
  const story = html("p", { class: "carpet-story" }, lab);

  let plot = null;
  let playing = false;
  let clock = 0;
  let step = 0;

  function show() {
    const airspeed = Number(speedIn.value);
    const drags = lanes.map((lane) => {
      const parts = dragParts(data.airplane, airspeed, lane.mass, data.density);
      const split = lane.tail - parts.body / 11;
      const tip = split - Math.max(parts.lift / 11, 4);
      lane.body.setAttribute("x2", split);
      lane.lift.setAttribute("x1", split);
      lane.lift.setAttribute("x2", tip);
      lane.text.setAttribute("x", tip - 16);
      lane.text.textContent = whole(parts.total, "N");
      return parts.total;
    });
    const extra = (drags[drags.length - 1] / drags[0] - 1) * 100;
    speedOut.textContent = knots(airspeed);
    lightOut.textContent = whole(drags[0], "N");
    heavyOut.textContent = whole(drags[drags.length - 1], "N");
    story.textContent =
      `At ${airspeed.toFixed(0)} m/s, the heaviest airplane has ${extra.toFixed(0)}% more drag than the lightest. ` +
      (extra > 12
        ? "Flying slowly, a wing has to work hard to make lift, so the extra weight costs a lot, and the five dots on the carpet are spread apart."
        : extra < 5
          ? "Flying fast, almost none of the drag comes from making lift, so the extra weight costs little, and the five dots on the carpet are close together."
          : "The faster the airplanes fly, the less the extra weight costs.");
    step = sliderStep(plot);
    moveMarkers(plot, lanes.map((lane, i) => [cheaterX(data.x, airspeed, lane.mass, data.slopes[step]), drags[i]]));
  }

  everyFrame((dt) => {
    stream(dt, Number(speedIn.value));
    if (playing) {
      clock += dt;
      const phase = ((clock / 10) % 1) * 2; // up in 5 s, and back down
      speedIn.value = data.speeds[0] + (data.speeds[1] - data.speeds[0]) * (phase < 1 ? phase : 2 - phase);
      show();
    } else if (sliderStep(plot) !== step) show(); // the chart's own slider replaced the dots
  });
  play.addEventListener("click", () => {
    playing = !playing;
    play.textContent = playing ? "❚❚ Pause" : "▶ Speed up and slow down";
  });
  speedIn.addEventListener("input", () => {
    playing = false;
    play.textContent = "▶ Speed up and slow down";
    show();
  });
  whenPlotted(lab, (found) => {
    plot = found;
    show();
  });
  show();
}

// -- Look up one airplane's drag ----------------------------------------------------------------------
function cruiseExhibit(lab, data) {
  header(lab, data);
  const controls = html("div", { class: "carpet-controls" }, lab);
  const play = html("button", { type: "button" }, controls, "▶ Look up five airplanes");
  const speedIn = range(controls, "Airspeed", data.speeds[0], data.speeds[1], 0.5, data.queries[0][0]);
  const massIn = range(controls, "Mass", data.masses[0], data.masses[1], 5, data.queries[0][1]);
  const gauges = html("div", { class: "carpet-gauges" }, lab);
  const speedOut = gauge(gauges, "Airspeed");
  const massOut = gauge(gauges, "Mass");
  const dragOut = gauge(gauges, "Drag, read from the carpet");

  const CENTRE = [400, 96];
  const svg = el("svg", { viewBox: "0 0 800 200", role: "img", "aria-label": "An airplane in level flight, with its drag and the thrust it needs as arrows" }, lab);
  const defs = el("defs", {}, svg);
  sky(defs, "carpet-sky-cruise");
  arrowhead(defs, "carpet-cruise-drag", data.colors.drag);
  arrowhead(defs, "carpet-cruise-thrust", data.colors.thrust);
  el("rect", { width: 800, height: 200, fill: "url(#carpet-sky-cruise)" }, svg);
  const stream = streaks(svg, [28, 150, 178]);
  const plane = el("path", { class: "carpet-plane", stroke: data.colors.plane, fill: data.colors.plane, transform: `translate(${CENTRE[0]} ${CENTRE[1]})` }, svg);
  const dragArrow = el("line", { y1: CENTRE[1], y2: CENTRE[1], stroke: data.colors.drag, class: "carpet-force", "marker-end": "url(#carpet-cruise-drag)" }, svg);
  const thrustArrow = el("line", { y1: CENTRE[1], y2: CENTRE[1], stroke: data.colors.thrust, class: "carpet-force", "marker-end": "url(#carpet-cruise-thrust)" }, svg);
  const dragText = el("text", { y: CENTRE[1] - 16, "text-anchor": "end", fill: data.colors.drag }, svg);
  const thrustText = el("text", { y: CENTRE[1] - 16, fill: data.colors.thrust }, svg);
  thrustText.textContent = "Thrust to hold this speed";
  const massText = el("text", { x: CENTRE[0], y: 190, "text-anchor": "middle", class: "carpet-note" }, svg);

  let plot = null;
  let tour = null; // { index, from, clock } while the five airplanes are being looked up

  // A line across the carpet, as the path of a layout shape
  const across = (points) => "M" + points.map(([airspeed, mass]) => `${cheaterX(data.x, airspeed, mass).toFixed(3)},${dragParts(data.airplane, airspeed, mass, data.density).total.toFixed(1)}`).join("L");
  const steps = (from, to) => Array.from({ length: 21 }, (_, i) => from + ((to - from) * i) / 20);

  function show() {
    const airspeed = Number(speedIn.value);
    const mass = Number(massIn.value);
    const drag = dragParts(data.airplane, airspeed, mass, data.density).total;
    const size = planeSize(mass);
    plane.setAttribute("d", planePath(data.airplane, size));
    const reach = drag / 10;
    dragArrow.setAttribute("x1", CENTRE[0] - size - 12);
    dragArrow.setAttribute("x2", CENTRE[0] - size - 12 - reach);
    thrustArrow.setAttribute("x1", CENTRE[0] + size + 12);
    thrustArrow.setAttribute("x2", CENTRE[0] + size + 12 + reach);
    dragText.setAttribute("x", CENTRE[0] - size - 12);
    dragText.textContent = `Drag: ${whole(drag, "N")}`;
    thrustText.setAttribute("x", CENTRE[0] + size + 12);
    massText.textContent = `${whole(mass, "kg")}: the heavier the airplane, the bigger it's drawn`;
    speedOut.textContent = knots(airspeed);
    massOut.textContent = whole(mass, "kg");
    dragOut.textContent = whole(drag, "N");
    if (!plot) return;
    const x = cheaterX(data.x, airspeed, mass);
    // The second label sits to the dot's right, and moves to its left where the chart's edge would cut it off
    const bottom = plot._fullLayout?.xaxis;
    const roomRight = !bottom?._length || bottom.l2p(x) + 170 < bottom._length;
    window.Plotly.relayout(plot, {
      "shapes[0].path": across(steps(data.masses[0], data.masses[1]).map((m) => [airspeed, m])),
      "shapes[1].path": across(steps(data.speeds[0], data.speeds[1]).map((v) => [v, mass])),
      "shapes[2].x1": x,
      "shapes[2].y0": drag,
      "shapes[2].y1": drag,
      "shapes[3].xanchor": x,
      "shapes[3].yanchor": drag,
      "annotations[0].text": `Drag at the dotted line: ${whole(drag, "N")}`,
      "annotations[1].x": x,
      "annotations[1].y": drag,
      "annotations[1].text": `${airspeed.toFixed(0)} m/s meets ${whole(mass, "kg")}`,
      "annotations[1].ax": roomRight ? 90 : -90,
    });
  }

  everyFrame((dt) => {
    stream(dt, Number(speedIn.value));
    if (!tour) return;
    tour.clock += dt;
    const target = data.queries[tour.index];
    const t = Math.min(tour.clock / 1.2, 1);
    const ease = t * t * (3 - 2 * t);
    if (tour.clock <= 1.3) {
      speedIn.value = tour.from[0] + (target[0] - tour.from[0]) * ease;
      massIn.value = tour.from[1] + (target[1] - tour.from[1]) * ease;
      show();
    }
    if (tour.clock > 3) {
      if (tour.index + 1 < data.queries.length) tour = { index: tour.index + 1, from: target, clock: 0 };
      else stop();
    }
  });
  function stop() {
    tour = null;
    play.textContent = "▶ Look up five airplanes";
  }
  play.addEventListener("click", () => {
    if (tour) return stop();
    tour = { index: 0, from: [Number(speedIn.value), Number(massIn.value)], clock: 0 };
    play.textContent = "❚❚ Stop";
  });
  for (const input of [speedIn, massIn]) {
    input.addEventListener("input", () => {
      stop();
      show();
    });
  }
  whenPlotted(lab, (found) => {
    plot = found;
    show();
  });
  show();
}

// -- Open the throttle until drag catches up with thrust ----------------------------------------------
function throttleExhibit(lab, data) {
  header(lab, data);
  const controls = html("div", { class: "carpet-controls" }, lab);
  const play = html("button", { type: "button" }, controls, "▶ Full throttle");
  const massIn = range(controls, "Mass", data.masses[0], data.masses[1], 10, 1000);
  const gauges = html("div", { class: "carpet-gauges" }, lab);
  const altitudeOut = gauge(gauges, "Altitude");
  const speedOut = gauge(gauges, "Airspeed");
  const dragOut = gauge(gauges, "Drag");
  const spareOut = gauge(gauges, "Thrust left over");

  const CENTRE = [400, 96];
  const svg = el("svg", { viewBox: "0 0 800 200", role: "img", "aria-label": "An airplane speeding up, with a fixed thrust arrow and a growing drag arrow" }, lab);
  const defs = el("defs", {}, svg);
  sky(defs, "carpet-sky-throttle");
  arrowhead(defs, "carpet-throttle-drag", data.colors.drag);
  arrowhead(defs, "carpet-throttle-thrust", data.colors.thrust);
  el("rect", { width: 800, height: 200, fill: "url(#carpet-sky-throttle)" }, svg);
  const stream = streaks(svg, [28, 150, 178]);
  const plane = el("path", { class: "carpet-plane", stroke: data.colors.plane, fill: data.colors.plane, transform: `translate(${CENTRE[0]} ${CENTRE[1]})` }, svg);
  const dragArrow = el("line", { y1: CENTRE[1], y2: CENTRE[1], stroke: data.colors.drag, class: "carpet-force", "marker-end": "url(#carpet-throttle-drag)" }, svg);
  const thrustArrow = el("line", { y1: CENTRE[1], y2: CENTRE[1], stroke: data.colors.thrust, class: "carpet-force", "marker-end": "url(#carpet-throttle-thrust)" }, svg);
  const dragText = el("text", { y: CENTRE[1] - 16, "text-anchor": "end", fill: data.colors.drag }, svg);
  const thrustText = el("text", { y: CENTRE[1] - 16, fill: data.colors.thrust }, svg);
  thrustText.textContent = `Thrust: ${whole(data.thrust, "N")}, the engine's limit`;
  const story = html("p", { class: "carpet-story" }, lab, data.idle);

  let plot = null;
  let airspeed = data.speeds[0];
  let running = false;
  let level = 0;

  function show() {
    const mass = Number(massIn.value);
    level = sliderStep(plot);
    const drag = dragParts(data.airplane, airspeed, mass, data.density[level]).total;
    const size = planeSize(mass);
    plane.setAttribute("d", planePath(data.airplane, size));
    dragArrow.setAttribute("x1", CENTRE[0] - size - 12);
    dragArrow.setAttribute("x2", CENTRE[0] - size - 12 - drag / 10);
    thrustArrow.setAttribute("x1", CENTRE[0] + size + 12);
    thrustArrow.setAttribute("x2", CENTRE[0] + size + 12 + data.thrust / 10);
    dragText.setAttribute("x", CENTRE[0] - size - 12);
    dragText.textContent = `Drag: ${whole(drag, "N")}`;
    thrustText.setAttribute("x", CENTRE[0] + size + 12);
    altitudeOut.textContent = whole(data.altitudes[level], "m");
    speedOut.textContent = knots(airspeed);
    dragOut.textContent = whole(drag, "N");
    spareOut.textContent = whole(Math.max(data.thrust - drag, 0), "N");
    moveMarkers(plot, [[cheaterX(data.x, airspeed, mass), drag]]);
    return drag;
  }

  function reset(text = data.idle) {
    running = false;
    airspeed = data.speeds[0];
    play.textContent = "▶ Full throttle";
    story.textContent = text;
    show();
  }

  everyFrame((dt) => {
    stream(dt, airspeed);
    if (!running) {
      if (sliderStep(plot) !== level) reset();
      return;
    }
    const mass = Number(massIn.value);
    const spare = data.thrust - show();
    airspeed += (spare / mass) * dt * data.time_scale; // Newton's second law, run faster than life
    const where = `at ${whole(data.altitudes[level], "m")} and ${whole(mass, "kg")}`;
    if (airspeed >= data.speeds[1]) {
      airspeed = data.speeds[1];
      running = false;
      story.textContent = `Still speeding up at ${knots(airspeed)}, the right-hand edge of the carpet. The dot never reached the pink line: ${where}, the top speed is off this chart.`;
    } else if (spare < 12) {
      running = false;
      story.textContent = `Drag has caught up with thrust, so the airplane stops speeding up. Its top speed ${where} is ${knots(airspeed)}, where its orange line crosses the pink line.`;
    }
    if (!running) {
      play.textContent = "↺ Again";
      show();
    }
  });
  play.addEventListener("click", () => {
    reset(data.during);
    running = true;
    play.textContent = "❚❚ Stop";
  });
  massIn.addEventListener("input", () => reset());
  whenPlotted(lab, (found) => {
    plot = found;
    show();
  });
  show();
}

// -- Glide with the engine off ------------------------------------------------------------------------
function glideExhibit(lab, data) {
  header(lab, data);
  const controls = html("div", { class: "carpet-controls" }, lab);
  const play = html("button", { type: "button" }, controls, "▶ Slow down from 90 to 50 m/s");
  const speedIn = range(controls, "Airspeed", data.speeds[0], data.speeds[1], 0.5, 70);
  const massIn = range(controls, "Mass", data.masses[0], data.masses[1], 10, 1000);
  const gauges = html("div", { class: "carpet-gauges" }, lab);
  const speedOut = gauge(gauges, "Airspeed");
  const powerOut = gauge(gauges, "Engine on: power to fly level");
  const ratioOut = gauge(gauges, "Lift-to-drag ratio");
  const glideOut = gauge(gauges, "Engine off: glide from 1 km up");

  const LEFT = 70;
  const TOP = 40;
  const GROUND = 196;
  const KM = (800 - LEFT - 40) / data.reach; // pixels for each kilometre along the ground
  const svg = el("svg", { viewBox: "0 0 800 236", role: "img", "aria-label": "An airplane gliding down to the ground from one kilometre up" }, lab);
  sky(el("defs", {}, svg), "carpet-sky-glide");
  el("rect", { width: 800, height: GROUND, fill: "url(#carpet-sky-glide)" }, svg);
  el("rect", { y: GROUND, width: 800, height: 40, class: "carpet-runway" }, svg);
  for (let km = 0; km <= data.reach; km += 2) {
    el("line", { x1: LEFT + km * KM, x2: LEFT + km * KM, y1: GROUND, y2: GROUND + 8, class: "carpet-tick" }, svg);
    el("text", { x: LEFT + km * KM, y: GROUND + 26, "text-anchor": "middle", class: "carpet-note" }, svg).textContent = `${km} km`;
  }
  el("line", { x1: LEFT, x2: LEFT, y1: TOP, y2: GROUND, class: "carpet-tick" }, svg);
  el("text", { x: LEFT - 10, y: TOP + 4, "text-anchor": "end", class: "carpet-note" }, svg).textContent = "1 km up";
  const path = el("line", { x1: LEFT, y1: TOP, y2: GROUND, stroke: data.colors.plane, class: "carpet-trail" }, svg);
  const plane = el("path", { class: "carpet-plane", stroke: data.colors.plane, fill: data.colors.plane }, svg);
  const landing = el("text", { x: 784, y: 30, "text-anchor": "end", fill: data.colors.plane }, svg);

  let plot = null;
  let along = 0;
  let sweep = null;
  let reach = LEFT;

  function show() {
    const airspeed = Number(speedIn.value);
    const mass = Number(massIn.value);
    const drag = dragParts(data.airplane, airspeed, mass, data.density).total;
    const ratio = (mass * data.airplane.g) / drag;
    const power = (drag * airspeed) / 1000;
    reach = LEFT + ratio * KM;
    path.setAttribute("x2", reach);
    plane.setAttribute("d", planePath(data.airplane, planeSize(mass) * 0.6));
    landing.textContent = `Glides ${ratio.toFixed(1)} km before it lands`;
    speedOut.textContent = knots(airspeed);
    powerOut.textContent = `${power.toFixed(0)} kW (${(power / 0.7457).toFixed(0)} hp)`;
    ratioOut.textContent = ratio.toFixed(1);
    glideOut.textContent = `${ratio.toFixed(1)} km`;
    moveMarkers(plot, [[power, ratio]]);
  }

  everyFrame((dt) => {
    if (sweep !== null) {
      sweep += dt / 6;
      speedIn.value = data.speeds[1] + (data.speeds[0] - data.speeds[1]) * Math.min(sweep, 1);
      show();
      if (sweep >= 1) {
        sweep = null;
        play.textContent = "↺ Again";
      }
    }
    along = (along + dt / 5) % 1.15; // glide down in 5 s, then rest on the ground for a moment
    const t = Math.min(along, 1);
    const tilt = (Math.atan2(GROUND - TOP, reach - LEFT) * 180) / Math.PI;
    plane.setAttribute("transform", `translate(${LEFT + (reach - LEFT) * t} ${TOP + (GROUND - TOP - 10) * t}) rotate(${t < 1 ? tilt : 0})`);
  });
  play.addEventListener("click", () => {
    sweep = 0;
    play.textContent = "Slowing down…";
  });
  for (const input of [speedIn, massIn]) {
    input.addEventListener("input", () => {
      sweep = null;
      play.textContent = "▶ Slow down from 90 to 50 m/s";
      show();
    });
  }
  whenPlotted(lab, (found) => {
    plot = found;
    show();
  });
  show();
}

// -- Fly the test flight, one test point at a time ----------------------------------------------------
function surveyExhibit(lab, data) {
  header(lab, data);
  const count = data.points.length;
  const controls = html("div", { class: "carpet-controls" }, lab);
  const play = html("button", { type: "button" }, controls, "▶ Fly the test flight");
  const pointIn = range(controls, "Test point", 1, count, 1, 1);
  const gauges = html("div", { class: "carpet-gauges" }, lab);
  const timeOut = gauge(gauges, "Time (UTC)");
  const speedOut = gauge(gauges, "Airspeed");
  const massOut = gauge(gauges, "Mass, falling as fuel burns");
  const measuredOut = gauge(gauges, "Measured drag");
  const errorOut = gauge(gauges, "Above the prediction by");

  const LEFT = 70;
  const BASE = 190;
  const STEP = (800 - LEFT - 50) / (count - 1);
  const PIXELS = 100 / Math.max(...data.points.map((point) => point.error)); // the tallest stem is 100 px
  const svg = el("svg", { viewBox: "0 0 800 228", role: "img", "aria-label": "An airplane flying along a timeline, leaving a bar for the error at each test point" }, lab);
  sky(el("defs", {}, svg), "carpet-sky-survey");
  el("rect", { width: 800, height: 228, fill: "url(#carpet-sky-survey)" }, svg);
  el("line", { x1: LEFT - 20, x2: 780, y1: BASE, y2: BASE, class: "carpet-tick" }, svg);
  el("text", { x: 16, y: 84, class: "carpet-note" }, svg).textContent = "Error";
  const stems = data.points.map((point, i) => {
    const x = LEFT + STEP * i;
    el("line", { x1: x, x2: x, y1: BASE, y2: BASE + 7, class: "carpet-tick" }, svg);
    if (i % 3 === 0) el("text", { x, y: BASE + 26, "text-anchor": "middle", class: "carpet-note" }, svg).textContent = point.time;
    const stem = el("g", { class: "carpet-stem", stroke: data.colors.point, fill: data.colors.point }, svg);
    el("line", { x1: x, x2: x, y1: BASE, y2: BASE - point.error * PIXELS }, stem);
    el("circle", { cx: x, cy: BASE - point.error * PIXELS, r: 5 }, stem);
    return stem;
  });
  const plane = el("path", { class: "carpet-plane", stroke: data.colors.plane, fill: data.colors.plane }, svg);
  const tag = el("text", { y: 62, "text-anchor": "middle", class: "carpet-note" }, svg);

  let plot = null;
  let playing = false;
  let clock = 0;
  let x = LEFT;

  function show() {
    const index = Number(pointIn.value) - 1;
    const point = data.points[index];
    stems.forEach((stem, i) => stem.setAttribute("visibility", i <= index ? "visible" : "hidden"));
    plane.setAttribute("d", planePath(data.airplane, planeSize(point.mass) * 0.62));
    tag.textContent = `Point ${index + 1} of ${count}: ${point.airspeed.toFixed(0)} m/s`;
    timeOut.textContent = point.time;
    speedOut.textContent = knots(point.airspeed);
    massOut.textContent = whole(point.mass, "kg");
    measuredOut.textContent = whole(point.drag, "N");
    errorOut.textContent = `${whole(point.error, "N")} (${((point.error / point.predicted) * 100).toFixed(1)}%)`;
    moveMarkers(plot, [[point.x, point.drag]]);
  }

  everyFrame((dt) => {
    const target = LEFT + STEP * (Number(pointIn.value) - 1);
    x += (target - x) * Math.min(dt * 6, 1); // the airplane glides on to each test point
    plane.setAttribute("transform", `translate(${x} 30)`);
    tag.setAttribute("x", Math.min(Math.max(x, 110), 690));
    if (!playing) return;
    clock += dt;
    if (clock < 0.9) return;
    clock = 0;
    if (Number(pointIn.value) >= count) {
      playing = false;
      play.textContent = "↺ Fly it again";
    } else {
      pointIn.value = Number(pointIn.value) + 1;
      show();
    }
  });
  play.addEventListener("click", () => {
    playing = !playing;
    if (playing && Number(pointIn.value) >= count) {
      pointIn.value = 1;
      show();
    }
    clock = 0;
    play.textContent = playing ? "❚❚ Pause" : "▶ Fly the test flight";
  });
  pointIn.addEventListener("input", () => {
    playing = false;
    play.textContent = "▶ Fly the test flight";
    show();
  });
  whenPlotted(lab, (found) => {
    plot = found;
    show();
  });
  show();
}

// -- Reshape a cylinder into an airfoil ---------------------------------------------------------------
function morphExhibit(lab, data) {
  header(lab, data);
  const controls = html("div", { class: "carpet-controls" }, lab);
  const play = html("button", { type: "button" }, controls, "▶ Reshape the cylinder");
  const shapeIn = range(controls, "Cylinder → airfoil", 0, 1, 0.01, 0);
  const gauges = html("div", { class: "carpet-gauges" }, lab);
  const shapeOut = gauge(gauges, "The shape in the air");
  const mapOut = gauge(gauges, "The mapping in use");

  const W = 800;
  const H = 380;
  const UNIT = W / 9.2; // pixels for each unit of the mapped plane
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Air flowing around a cylinder that reshapes into an airfoil" }, lab);
  sky(el("defs", {}, svg), "carpet-sky-morph");
  el("rect", { width: W, height: H, fill: "url(#carpet-sky-morph)" }, svg);

  // The net around the cylinder: rings and spokes, as points [re, im] before the mapping
  const [cx, cy] = data.centre;
  const ring = (radius) => Array.from({ length: 121 }, (_, i) => [cx + radius * Math.cos((i * Math.PI) / 60), cy + radius * Math.sin((i * Math.PI) / 60)]);
  const radii = Array.from({ length: 9 }, (_, i) => data.radius * 4.6 ** (i / 8));
  const spokes = Array.from({ length: 24 }, (_, i) => {
    const angle = (i * Math.PI) / 12;
    return Array.from({ length: 24 }, (_, j) => {
      const r = data.radius * 4.6 ** (j / 23);
      return [cx + r * Math.cos(angle), cy + r * Math.sin(angle)];
    });
  });
  const net = [...radii.slice(1).map(ring), ...spokes].map((points) => ({ points, node: el("path", { class: "carpet-net" }, svg) }));
  const air = data.flow.map((points) => ({ points, node: el("path", { class: "carpet-air" }, svg) }));
  const body = { points: ring(data.radius), node: el("path", { class: "carpet-foil" }, svg) };
  el("text", { x: 16, y: H - 12, class: "carpet-note" }, svg).textContent = data.note;

  const turn = [Math.cos((-data.alpha * Math.PI) / 180), Math.sin((-data.alpha * Math.PI) / 180)];
  // Joukowski's mapping, z + t/z, turned so that the oncoming air is level. t = 0 leaves the cylinder as it is.
  function place([re, im], t) {
    const size = re * re + im * im;
    const x = re + (t * re) / size;
    const y = im - (t * im) / size;
    return `${(W / 2 + (x * turn[0] - y * turn[1]) * UNIT).toFixed(1)} ${(H / 2 - (x * turn[1] + y * turn[0]) * UNIT).toFixed(1)}`;
  }

  let playing = false;
  let direction = 1;
  let drawn = -1;

  function show() {
    const t = Number(shapeIn.value);
    if (t === drawn) return;
    drawn = t;
    for (const { points, node } of [...net, ...air]) node.setAttribute("d", "M" + points.map((point) => place(point, t)).join("L"));
    body.node.setAttribute("d", "M" + body.points.map((point) => place(point, t)).join("L") + "Z");
    shapeOut.textContent = t === 0 ? "A spinning cylinder" : t === 1 ? "An airfoil" : "Part way between";
    mapOut.textContent = `z + ${t.toFixed(2)} ÷ z`;
  }

  let drift = 0;
  everyFrame((dt) => {
    drift += dt * 80;
    for (const { node } of air) node.setAttribute("stroke-dashoffset", -drift);
    if (!playing) return;
    const next = Math.min(Math.max(Number(shapeIn.value) + (direction * dt) / 3, 0), 1);
    shapeIn.value = next;
    show();
    if (next === 0 || next === 1) {
      playing = false;
      direction = next === 1 ? -1 : 1;
      play.textContent = next === 1 ? "▶ Back to a cylinder" : "▶ Reshape the cylinder";
    }
  });
  play.addEventListener("click", () => {
    playing = !playing;
    if (playing) play.textContent = "❚❚ Pause";
  });
  shapeIn.addEventListener("input", () => {
    playing = false;
    direction = Number(shapeIn.value) === 1 ? -1 : 1;
    play.textContent = direction === 1 ? "▶ Reshape the cylinder" : "▶ Back to a cylinder";
    show();
  });
  show();
}

// -- Bend an airfoil ----------------------------------------------------------------------------------
function bendExhibit(lab, data) {
  header(lab, data);
  const last = data.cambers[data.cambers.length - 1];
  const controls = html("div", { class: "carpet-controls" }, lab);
  const play = html("button", { type: "button" }, controls, "▶ Add camber");
  const camberIn = range(controls, "Camber", data.cambers[0], last, 0.1, 2);
  const alphaIn = range(controls, "Angle of attack", data.alphas[0], data.alphas[data.alphas.length - 1], 0.5, 2);
  const gauges = html("div", { class: "carpet-gauges" }, lab);
  const camberOut = gauge(gauges, "Camber");
  const alphaOut = gauge(gauges, "Angle of attack");
  const liftOut = gauge(gauges, "Lift coefficient, read from the carpet");
  const carryOut = gauge(gauges, data.carry_label);

  const CHORD = 430;
  const PIVOT = [300, 190];
  const svg = el("svg", { viewBox: "0 0 800 300", role: "img", "aria-label": "An airfoil whose curve changes, with its lift as an arrow" }, lab);
  const defs = el("defs", {}, svg);
  sky(defs, "carpet-sky-bend");
  arrowhead(defs, "carpet-bend-lift", data.colors.lift);
  el("rect", { width: 800, height: 300, fill: "url(#carpet-sky-bend)" }, svg);
  const stream = streaks(svg, [36, 270]);
  const wing = el("g", {}, svg);
  const draw = (points) => outlinePath(points.map(([x, y]) => [x - 0.25, -y]), CHORD, CHORD);
  el("path", { class: "carpet-ghost", d: draw(data.outlines[0]) }, wing);
  const foil = el("path", { class: "carpet-foil" }, wing);
  const middle = el("path", { class: "carpet-ghost", stroke: data.colors.lift }, wing);
  const lift = el("line", { x1: PIVOT[0], y1: PIVOT[1], x2: PIVOT[0], stroke: data.colors.lift, class: "carpet-force", "marker-end": "url(#carpet-bend-lift)" }, svg);
  const liftText = el("text", { x: PIVOT[0] + 14, fill: data.colors.lift }, svg);
  liftText.textContent = "Lift";
  el("text", { x: 16, y: 290, class: "carpet-note" }, svg).textContent = data.note;

  let plot = null;
  let playing = false;
  let clock = 0;

  function show() {
    const camber = Number(camberIn.value);
    const alpha = Number(alphaIn.value);
    // Blend the two outlines on either side of this camber, and the two rows of the carpet's table
    const row = Math.min(Math.floor((camber - data.cambers[0]) / data.x.db), data.cambers.length - 2);
    const share = (camber - data.cambers[row]) / data.x.db;
    const blend = (a, b) => a + (b - a) * share;
    const outline = data.outlines[row].map(([x, y], i) => [blend(x, data.outlines[row + 1][i][0]), blend(y, data.outlines[row + 1][i][1])]);
    const cl = blend(interp(alpha, data.alphas, data.cl[row]), interp(alpha, data.alphas, data.cl[row + 1]));
    foil.setAttribute("d", draw(outline));
    // The camber line runs halfway between the top and the bottom of the airfoil
    const half = Math.floor(outline.length / 2);
    const line = Array.from({ length: half + 1 }, (_, i) => [(outline[i][0] + outline[outline.length - 1 - i][0]) / 2, (outline[i][1] + outline[outline.length - 1 - i][1]) / 2]);
    middle.setAttribute("d", draw(line).slice(0, -1));
    wing.setAttribute("transform", `translate(${PIVOT[0]} ${PIVOT[1]}) rotate(${alpha})`);
    const top = PIVOT[1] - 95 * cl;
    lift.setAttribute("y2", top);
    liftText.setAttribute("y", Math.min(top + 6, PIVOT[1] - 14));
    liftText.setAttribute("visibility", Math.abs(cl) < 0.3 ? "hidden" : "visible");
    camberOut.textContent = `${camber.toFixed(1)}%`;
    alphaOut.textContent = `${signed(alpha)}°`;
    liftOut.textContent = cl.toFixed(2).replace("-", "−");
    const carried = (cl * data.pressure * data.wing_area) / data.g;
    carryOut.textContent = carried > 0 ? whole(Math.round(carried / 10) * 10, "kg") : "Nothing: the lift pushes down";
    moveMarkers(plot, [[(alpha - data.x.a0) / data.x.da + (data.x.slope * camber) / data.x.db, cl]]);
  }

  everyFrame((dt) => {
    stream(dt, 51);
    if (!playing) return;
    clock += dt;
    const phase = ((clock / 8) % 1) * 2; // more camber for 4 s, then less
    camberIn.value = data.cambers[0] + (last - data.cambers[0]) * (phase < 1 ? phase : 2 - phase);
    show();
  });
  play.addEventListener("click", () => {
    playing = !playing;
    play.textContent = playing ? "❚❚ Pause" : "▶ Add camber";
  });
  for (const input of [camberIn, alphaIn]) {
    input.addEventListener("input", () => {
      if (input === camberIn) {
        playing = false;
        play.textContent = "▶ Add camber";
      }
      show();
    });
  }
  whenPlotted(lab, (found) => {
    plot = found;
    show();
  });
  show();
}

// -- One flight, as a path across the carpet ----------------------------------------------------------
function flightExhibit(lab, data) {
  header(lab, data);
  const end = data.minutes.length - 1;
  const controls = html("div", { class: "carpet-controls" }, lab);
  const play = html("button", { type: "button" }, controls, "▶ Fly the flight");
  const timeIn = range(controls, "Time since takeoff", 0, end, 1, 0);
  const gauges = html("div", { class: "carpet-gauges" }, lab);
  const timeOut = gauge(gauges, "Time since takeoff");
  const speedOut = gauge(gauges, "Airspeed");
  const massOut = gauge(gauges, "Mass");
  const dragOut = gauge(gauges, "Drag");

  const LEFT = 70;
  const RIGHT = 660;
  const svg = el("svg", { viewBox: "0 0 800 170", role: "img", "aria-label": "An airplane flying from takeoff to landing, with a fuel gauge that empties" }, lab);
  sky(el("defs", {}, svg), "carpet-sky-flight");
  el("rect", { width: 800, height: 118, fill: "url(#carpet-sky-flight)" }, svg);
  el("rect", { y: 118, width: 800, height: 52, class: "carpet-runway" }, svg);
  const stream = streaks(svg, [22, 100]);
  const trail = el("line", { x1: LEFT, y1: 62, y2: 62, stroke: data.colors.plane, class: "carpet-trail" }, svg);
  const plane = el("path", { class: "carpet-plane", stroke: data.colors.plane, fill: data.colors.plane }, svg);
  el("text", { x: LEFT, y: 112, "text-anchor": "middle", class: "carpet-note" }, svg).textContent = "Takeoff";
  el("text", { x: RIGHT, y: 112, "text-anchor": "middle", class: "carpet-note" }, svg).textContent = "Landing";
  el("text", { x: LEFT, y: 149, "text-anchor": "end", class: "carpet-note", dx: -10 }, svg).textContent = "Fuel";
  el("rect", { x: LEFT, y: 136, width: RIGHT - LEFT, height: 18, fill: "none", class: "carpet-tick" }, svg);
  const fuel = el("rect", { x: LEFT, y: 136, height: 18, fill: data.colors.fuel, "fill-opacity": 0.75 }, svg);
  const fuelText = el("text", { x: RIGHT + 10, y: 149, class: "carpet-note" }, svg);
  const story = html("p", { class: "carpet-story" }, lab);

  let plot = null;
  let playing = false;
  let clock = 0;
  const drags = data.minutes.map((_, i) => dragParts(data.airplane, data.airspeed[i], data.mass[i], data.density).total);
  const xs = data.minutes.map((_, i) => cheaterX(data.x, data.airspeed[i], data.mass[i]));

  function show() {
    const i = Number(timeIn.value);
    const x = LEFT + ((RIGHT - LEFT) * i) / end;
    plane.setAttribute("d", planePath(data.airplane, planeSize(data.mass[i]) * 0.7));
    plane.setAttribute("transform", `translate(${x} 62)`);
    trail.setAttribute("x2", Math.max(x - 50, LEFT));
    const left = (data.mass[i] - data.mass[end]) / (data.mass[0] - data.mass[end]);
    fuel.setAttribute("width", (RIGHT - LEFT) * left);
    fuelText.textContent = `${whole(data.mass[0] - data.mass[i], "kg")} burned`;
    timeOut.textContent = `${Math.floor(data.minutes[i] / 60)} h ${String(data.minutes[i] % 60).padStart(2, "0")} min`;
    speedOut.textContent = knots(data.airspeed[i]);
    massOut.textContent = whole(data.mass[i], "kg");
    dragOut.textContent = whole(drags[i], "N");
    story.textContent = data.phases.find((phase) => data.minutes[i] <= phase.until).text;
    if (!plot) return;
    window.Plotly.relayout(plot, {
      "shapes[0].path": "M" + xs.slice(0, Math.max(i, 1) + 1).map((px, k) => `${px.toFixed(4)},${drags[k].toFixed(1)}`).join("L"),
      "shapes[1].xanchor": xs[i],
      "shapes[1].yanchor": drags[i],
    });
  }

  everyFrame((dt) => {
    stream(dt, data.airspeed[Number(timeIn.value)]);
    if (!playing) return;
    clock += dt;
    if (clock < 0.06) return;
    clock = 0;
    if (Number(timeIn.value) >= end) {
      playing = false;
      play.textContent = "↺ Fly it again";
    } else {
      timeIn.value = Number(timeIn.value) + 1;
      show();
    }
  });
  play.addEventListener("click", () => {
    playing = !playing;
    if (playing && Number(timeIn.value) >= end) timeIn.value = 0;
    play.textContent = playing ? "❚❚ Pause" : "▶ Fly the flight";
    show();
  });
  timeIn.addEventListener("input", () => {
    playing = false;
    play.textContent = "▶ Fly the flight";
    show();
  });
  whenPlotted(lab, (found) => {
    plot = found;
    show();
  });
  show();
}

// -- Read the carpet: click where an airplane is --------------------------------------------------------
function challengeExhibit(lab, data) {
  header(lab, data);
  const controls = html("div", { class: "carpet-controls" }, lab);
  const next = html("button", { type: "button" }, controls, "Next airplane ▶");
  const gauges = html("div", { class: "carpet-gauges" }, lab);
  const targetOut = gauge(gauges, "Find this airplane");
  const missOut = gauge(gauges, "Your miss");
  const scoreOut = gauge(gauges, "Average miss so far");
  const story = html("p", { class: "carpet-story" }, lab);
  (lab.closest(".cell_output") || lab.parentElement).classList.add("carpet-challenge");

  const dragOf = (airspeed, mass) => dragParts(data.airplane, airspeed, mass, data.density).total;
  const across = (points) => "M" + points.map(([airspeed, mass]) => `${cheaterX(data.x, airspeed, mass).toFixed(3)},${dragOf(airspeed, mass).toFixed(1)}`).join("L");
  const steps = (from, to) => Array.from({ length: 21 }, (_, i) => from + ((to - from) * i) / 20);

  // The airspeed and mass at a place on the chart. Walk the upright line through it, across the carpet only,
  // and stop where the drag matches. The drag can dip along that line, so look for a crossing step by step.
  function locate(x, y) {
    const massAt = (airspeed) => data.x.m0 + ((x - (airspeed - data.x.v0) / data.x.dv) * data.x.dm) / data.x.slope;
    const onCarpet = (airspeed) => massAt(airspeed) >= data.masses[0] - 40 && massAt(airspeed) <= data.masses[1] + 40;
    const miss = (airspeed) => dragOf(airspeed, massAt(airspeed)) - y;
    const STEP = 0.25; // m/s
    for (let low = data.speeds[0] - 2; low < data.speeds[1] + 2; low += STEP) {
      let high = low + STEP;
      if (!onCarpet(low) || !onCarpet(high) || miss(low) * miss(high) > 0) continue;
      const rising = miss(high) > miss(low);
      for (let i = 0; i < 30; i++) {
        const middle = (low + high) / 2;
        if (miss(middle) > 0 === rising) high = middle;
        else low = middle;
      }
      const airspeed = (low + high) / 2;
      return { airspeed, mass: massAt(airspeed) };
    }
    return null;
  }

  let plot = null;
  let target = data.first;
  let answered = false;
  let total = 0;
  let count = 0;

  function ask() {
    answered = false;
    targetOut.textContent = `${target[0]} m/s, ${whole(target[1], "kg")}`;
    missOut.textContent = "–";
    story.textContent = `Where on the carpet is an airplane flying at ${target[0]} m/s with a mass of ${whole(target[1], "kg")}? Click the spot on the chart below.`;
    if (!plot) return;
    const hide = { "annotations[0].visible": false };
    for (let i = 0; i < 5; i++) hide[`shapes[${i}].visible`] = false;
    window.Plotly.relayout(plot, hide);
  }

  function answer(x, y) {
    const where = locate(x, y);
    if (!where) {
      story.textContent = `That's off the carpet. Click inside the grid, where ${target[0]} m/s and ${whole(target[1], "kg")} cross.`;
      return;
    }
    answered = true;
    const truth = dragOf(...target);
    const miss = Math.abs(y - truth);
    const squares = Math.hypot((where.airspeed - target[0]) / 5, (where.mass - target[1]) / 100); // in squares of the grid
    total += miss;
    count += 1;
    missOut.textContent = whole(miss, "N");
    scoreOut.textContent = `${whole(total / count, "N")} over ${count}`;
    story.textContent =
      `You clicked ${where.airspeed.toFixed(0)} m/s and ${whole(Math.round(where.mass / 10) * 10, "kg")}, where the drag is ${whole(y, "N")}. ` +
      `The answer is ${whole(truth, "N")}, so you missed by ${whole(miss, "N")}, or ${((miss / truth) * 100).toFixed(1)}%. ` +
      (squares < 0.15 ? "Bullseye." : squares < 0.4 ? "Close: within half a square of the grid." : "Find the two lines either side of each value, and picture a line between them.");
    const tx = cheaterX(data.x, ...target);
    window.Plotly.relayout(plot, {
      "shapes[0].path": across(steps(data.masses[0], data.masses[1]).map((mass) => [target[0], mass])),
      "shapes[1].path": across(steps(data.speeds[0], data.speeds[1]).map((airspeed) => [airspeed, target[1]])),
      "shapes[2].x1": tx,
      "shapes[2].y0": truth,
      "shapes[2].y1": truth,
      "shapes[3].xanchor": tx,
      "shapes[3].yanchor": truth,
      "shapes[4].xanchor": x,
      "shapes[4].yanchor": y,
      "annotations[0].y": truth,
      "annotations[0].text": `The answer: ${whole(truth, "N")}`,
      "annotations[0].visible": true,
      ...Object.fromEntries(Array.from({ length: 5 }, (_, i) => [`shapes[${i}].visible`, true])),
    });
  }

  next.addEventListener("click", () => {
    // An airspeed and a mass that aren't on a line of the grid
    target = [data.speeds[0] + 5 * Math.floor(Math.random() * 8) + 1 + Math.floor(Math.random() * 4), data.masses[0] + 100 * Math.floor(Math.random() * 4) + 10 * (1 + Math.floor(Math.random() * 9))];
    ask();
  });
  whenPlotted(lab, (found) => {
    plot = found;
    plot.addEventListener("click", (event) => {
      if (answered) return;
      const { xaxis, yaxis, _size: size } = plot._fullLayout;
      const box = plot.getBoundingClientRect();
      const [px, py] = [event.clientX - box.left - size.l, event.clientY - box.top - size.t];
      if (px < 0 || py < 0 || px > size.w || py > size.h) return;
      answer(xaxis.p2d(px), yaxis.p2d(py));
    });
    ask();
  });
  ask();
  scoreOut.textContent = "–";
}

// -- A mock-up of a workbook --------------------------------------------------------------------------
function workbookExhibit(lab, data) {
  header(lab, data);
  lab.querySelector(".carpet-head strong").prepend(html("span", { class: "carpet-badge" }, null, data.badge));
  const count = data.points.length;
  const controls = html("div", { class: "carpet-controls" }, lab);
  const cursorIn = range(controls, "Time cursor", 1, count, 1, 1);
  const gauges = html("div", { class: "carpet-gauges" }, lab);
  const timeOut = gauge(gauges, "Time (UTC)");
  const speedOut = gauge(gauges, "airspeed");
  const dragOut = gauge(gauges, "drag");
  const errorOut = gauge(gauges, "error");
  (lab.closest(".cell_output") || lab.parentElement).classList.add("carpet-workbook");

  let plot = null;
  function show() {
    const point = data.points[Number(cursorIn.value) - 1];
    timeOut.textContent = point.time.slice(11, 16);
    speedOut.textContent = `${point.airspeed.toFixed(1)} m/s`;
    dragOut.textContent = whole(point.drag, "N");
    errorOut.textContent = `${signed(point.error, 0)} N`;
    if (!plot) return;
    window.Plotly.relayout(plot, {
      "shapes[0].xanchor": point.x,
      "shapes[0].yanchor": point.drag,
      "shapes[1].x0": point.time,
      "shapes[1].x1": point.time,
      "shapes[2].x0": point.time,
      "shapes[2].x1": point.time,
    });
  }
  cursorIn.addEventListener("input", show);
  whenPlotted(lab, (found) => {
    plot = found;
    // Hovering on a test point in any panel moves the time cursor to it
    plot.on("plotly_hover", (event) => {
      const hit = event.points[0];
      if (hit.data.x?.length !== count || Number(cursorIn.value) === hit.pointIndex + 1) return;
      cursorIn.value = hit.pointIndex + 1;
      show();
    });
    show();
  });
  show();
}

// -- Phone-sized screens --------------------------------------------------------------------------------
// Plotly doesn't wrap titles or shrink a three-dimensional scene to a narrow chart, so do it here.
const NARROW = 520; // px

function wrapTitle(text, width) {
  if (typeof text !== "string" || text.includes("<br>")) return text;
  const most = Math.max(Math.floor(width / 7.4), 20); // characters on a line
  const lines = [""];
  for (const word of text.split(" ")) {
    const line = lines[lines.length - 1];
    if (line && line.length + word.length + 1 > most) lines.push(word);
    else lines[lines.length - 1] = line ? `${line} ${word}` : word;
  }
  return lines.join("<br>");
}

function fitNarrow(plot) {
  const width = plot.getBoundingClientRect().width;
  const layout = plot.layout;
  const update = { ...(layout.meta?.narrow || {}) }; // a chart can bring its own changes for a narrow screen
  let lines = 1;
  const wrap = (text) => {
    const wrapped = wrapTitle(text, width);
    if (typeof wrapped === "string") lines = Math.max(lines, wrapped.split("<br>").length);
    return wrapped;
  };
  if (layout.title?.text) update["title.text"] = wrap(layout.title.text);
  // The title of the bottom axis is wrapped as well, and a slider under it moves down to make room
  const below = (text) => {
    const wrapped = wrapTitle(text, width * 0.72); // the axis is narrower than the chart
    if (typeof wrapped === "string" && wrapped.includes("<br>")) deep = true;
    return wrapped;
  };
  let deep = false;
  if (layout.xaxis?.title?.text) update["xaxis.title.text"] = below(layout.xaxis.title.text);
  (layout.sliders || []).forEach((slider, i) => {
    // Each step of a slider sets the title again, so wrap those too, and keep the end labels on the chart
    // A chart can bring layout changes for each step of its first slider too, in meta.narrow_steps
    const own = (i === 0 && layout.meta?.narrow_steps) || [];
    Object.assign(update, own[slider.active ?? 0]);
    update[`sliders[${i}].steps`] = slider.steps.map((step, k) => ({
      ...step,
      args: (step.args || []).map((changes, place) => {
        if (!changes || typeof changes !== "object" || Array.isArray(changes)) return changes;
        const wrapped = { ...changes, ...(place === 1 ? own[k] : {}) };
        if ("title.text" in changes) wrapped["title.text"] = wrap(changes["title.text"]);
        if ("xaxis.title.text" in changes) wrapped["xaxis.title.text"] = below(changes["xaxis.title.text"]);
        return wrapped;
      }),
    }));
    update[`sliders[${i}].x`] = 0.16;
    update[`sliders[${i}].len`] = 0.68;
  });
  if (deep && layout.sliders?.length) {
    layout.sliders.forEach((slider, i) => (update[`sliders[${i}].pad.t`] = (slider.pad?.t ?? 0) + 22));
    update.height = (layout.height ?? 450) + 22;
  }
  if (lines > 1) {
    update["title.yref"] = "container";
    update["title.y"] = 0.98;
    update["title.yanchor"] = "top";
    update["margin.t"] = (layout.margin?.t ?? 60) + 17 * (lines - 1);
  }
  const ratio = layout.scene?.aspectratio;
  if (ratio) {
    const scale = Math.min(width / 600, 1); // a scene is sized by the chart's height, so shrink it to the width
    update["scene.aspectratio"] = { x: ratio.x * scale, y: ratio.y * scale, z: ratio.z * scale };
  }
  const carpets = plot.data.map((trace, i) => (trace.type === "carpet" ? i : -1)).filter((i) => i >= 0);
  // A carpet with labels along its far edge needs room at the sides for the ones at its corners
  const wide = carpets.filter((i) => plot.data[i].baxis?.showticklabels === "end" && !plot.data[i].aaxis?.showticklabels);
  for (const i of wide) {
    const name = `xaxis${(plot.data[i].xaxis || "x").slice(1)}`;
    const bottom = plot._fullLayout[name];
    // Only on a cheater axis, which has no scale to keep
    if (!bottom?.range || bottom.showticklabels || `${name}.range` in update) continue;
    const span = bottom.range[1] - bottom.range[0];
    update[`${name}.range`] = [bottom.range[0] - 0.05 * span, bottom.range[1] + 0.05 * span];
  }
  const small = { "aaxis.tickfont.size": 10, "baxis.tickfont.size": 10, "aaxis.title.font.size": 11, "baxis.title.font.size": 11 };
  // A chart can bring changes for its carpets too, in meta.narrow_carpet
  Object.assign(small, layout.meta?.narrow_carpet);
  const done = carpets.length ? window.Plotly.restyle(plot, small, carpets) : Promise.resolve();
  if (update.height) {
    // The chart's box and the box around it each have a fixed height of their own
    plot.style.height = `${update.height}px`;
    if (plot.parentElement.style.height) plot.parentElement.style.height = `${update.height}px`;
  }
  done.then(() => window.Plotly.relayout(plot, update));
}

if (window.matchMedia(`(max-width: ${NARROW}px)`).matches) {
  // Charts are drawn as the page loads them, so keep looking for new ones
  setInterval(() => {
    for (const plot of document.querySelectorAll(".plotly-graph-div:not([data-carpet-narrow])")) {
      if (!plot._fullLayout || !window.Plotly) continue;
      plot.dataset.carpetNarrow = "";
      fitNarrow(plot);
    }
  }, 300);
}

for (const lab of document.querySelectorAll(".carpet-lab[data-carpet-exhibit]")) {
  const data = JSON.parse(lab.querySelector("script[type='application/json']").textContent);
  lab.hidden = false;
  lab.parentElement.querySelector(".carpet-lab-fallback")?.remove();
  const exhibits = {
    pitch: pitchExhibit,
    fly: flyExhibit,
    climb: climbExhibit,
    lineup: lineupExhibit,
    cruise: cruiseExhibit,
    throttle: throttleExhibit,
    glide: glideExhibit,
    survey: surveyExhibit,
    morph: morphExhibit,
    bend: bendExhibit,
    flight: flightExhibit,
    workbook: workbookExhibit,
    challenge: challengeExhibit,
  };
  exhibits[lab.dataset.carpetExhibit](lab, data);
}
