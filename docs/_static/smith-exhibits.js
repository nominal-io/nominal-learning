// Interactive exhibits for the Smith chart guide: a radio, a cable and an antenna, with the waves in
// the cable animated beside a Smith chart. Each <div data-smith-exhibit="echo|match"> gets one.

const Z0 = 50; // ohms
const F0 = 2.45e9; // Hz, for the matching exhibit
const ANTENNA = { re: 20 / Z0, im: -10 / Z0 }; // the guide's example antenna, 20 − j10 Ω
const NS = "http://www.w3.org/2000/svg";

// Complex numbers as {re, im}
const add = (a, b) => ({ re: a.re + b.re, im: a.im + b.im });
const div = (a, b) => {
  const d = b.re * b.re + b.im * b.im;
  return { re: (a.re * b.re + a.im * b.im) / d, im: (a.im * b.re - a.re * b.im) / d };
};
const inv = (a) => div({ re: 1, im: 0 }, a);
const mag = (a) => Math.hypot(a.re, a.im);
const reflection = (z) => div(add(z, { re: -1, im: 0 }), add(z, { re: 1, im: 0 }));
const impedance = (g) => div({ re: 1 + g.re, im: g.im }, { re: 1 - g.re, im: -g.im });

function ohms(z) {
  const re = z.re * Z0;
  const im = z.im * Z0;
  if (!Number.isFinite(re) || Math.abs(re) > 5000 || Math.abs(im) > 5000) return "very high";
  const fmt = (v) => (Math.abs(v) >= 100 ? v.toFixed(0) : Math.abs(v) >= 10 ? v.toFixed(1) : v.toFixed(2)).replace(/\.?0+$/, "");
  if (Math.abs(im) < 0.05) return `${fmt(re)} Ω`;
  return `${fmt(re)} ${im > 0 ? "+" : "−"} j${fmt(Math.abs(im))} Ω`;
}

function el(name, attrs = {}, parent) {
  const node = document.createElementNS(NS, name);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  if (parent) parent.append(node);
  return node;
}

// -- The Smith chart ---------------------------------------------------------------------------------
// Drawn in the reflection coefficient's own coordinates: the chart is the unit circle, and y points down.
function drawChart(svg, id) {
  svg.setAttribute("viewBox", "-1.5 -1.2 3 2.4");
  const clip = el("clipPath", { id }, el("defs", {}, svg));
  el("circle", { r: 1 }, clip);
  const grid = el("g", { class: "smith-grid", "clip-path": `url(#${id})` }, svg);
  for (const r of [0.2, 0.5, 1, 2, 5]) el("circle", { cx: r / (1 + r), r: 1 / (1 + r) }, grid);
  for (const x of [0.2, 0.5, 1, 2, 5]) {
    el("circle", { cx: 1, cy: -1 / x, r: 1 / x }, grid);
    el("circle", { cx: 1, cy: 1 / x, r: 1 / x }, grid);
  }
  el("path", { d: "M-1 0H1" }, grid);
  el("circle", { class: "smith-rim", r: 1 }, svg);
  const labels = el("g", { class: "smith-labels" }, svg);
  const label = (x, y, text, anchor = "middle") => {
    el("text", { x, y, "text-anchor": anchor }, labels).textContent = text;
  };
  label(0, -0.045, "no echo");
  label(-1.04, 0.03, "short", "end");
  label(1.04, 0.03, "open", "start");
  label(0, -1.06, "coil-like");
  label(0, 1.14, "capacitor-like");
  return svg;
}

const point = (g) => `${g.re.toFixed(4)} ${(-g.im).toFixed(4)}`;

// -- The cable and its waves -------------------------------------------------------------------------
const SCENE = { left: 78, right: 512, lanes: [118, 196, 290], half: [26, 26, 44] };

function drawScene(svg, matching) {
  svg.setAttribute("viewBox", "0 0 600 345");
  const { left, right } = SCENE;
  const g = el("g", { class: "smith-hardware" }, svg);
  el("rect", { x: 8, y: 22, width: 62, height: 40, rx: 4 }, g); // the radio
  el("path", { d: `M70 42H${matching ? 400 : right}` , class: "smith-cable" }, g);
  if (matching) {
    // A coil in series, then a capacitor from the line to ground, then the antenna
    el("path", { class: "smith-part", "data-part": "coil", d: "M400 42h8q4 -16 8 0q4 -16 8 0q4 -16 8 0q4 -16 8 0h8" }, g);
    el("path", { d: `M448 42H${right}`, class: "smith-cable" }, g);
    el("path", { class: "smith-part", "data-part": "cap", d: "M392 42v10M382 52h20M382 58h20M392 58v10M385 68h14" }, g);
  }
  el("path", { d: `M${right} 42h30V14M${right + 30} 14l-12 -12M${right + 30} 14l12 -12M${right + 30} 14V2` }, g); // the antenna
  const text = (x, y, s, anchor = "start") => {
    const t = el("text", { x, y, "text-anchor": anchor }, svg);
    t.textContent = s;
    return t;
  };
  text(39, 47, "radio", "middle");
  text(right + 30, 60, "antenna", "middle");
  text(240, 32, "cable", "middle");
  if (matching) text(420, 16, "matching parts", "middle");
  const names = ["Going out →", "← Bouncing back", "Both added together: what the cable carries"];
  const classes = ["smith-out", "smith-back", "smith-total"];
  const paths = SCENE.lanes.map((y, i) => {
    text(left, y - SCENE.half[i] - 7, names[i]).setAttribute("class", `smith-lane-name ${classes[i]}`);
    el("path", { d: `M${left} ${y}H${right}`, class: "smith-axis" }, svg);
    return el("path", { class: `smith-wave ${classes[i]}` }, svg);
  });
  const envelope = [el("path", { class: "smith-envelope" }, svg), el("path", { class: "smith-envelope" }, svg)];
  el("path", { d: `M${right} 80V338`, class: "smith-end" }, svg);
  return { paths, envelope };
}

// The cable shows two wavelengths. d is the distance back from the antenna, in wavelengths.
function drawWaves(scene, g, phase) {
  const { left, right, lanes, half } = SCENE;
  const size = mag(g);
  const angle = Math.atan2(g.im, g.re);
  const d = [["M"], ["M"], ["M"], ["M"], ["M"]];
  for (let i = 0; i <= 120; i++) {
    const x = left + ((right - left) * i) / 120;
    const turns = 2 * Math.PI * 2 * (1 - i / 120);
    const out = Math.cos(phase + turns);
    const back = size * Math.cos(phase - turns + angle);
    const env = Math.hypot(1 + size * Math.cos(angle - 2 * turns), size * Math.sin(angle - 2 * turns));
    const ys = [
      lanes[0] - half[0] * out,
      lanes[1] - half[1] * back,
      lanes[2] - (half[2] / 2) * (out + back),
      lanes[2] - (half[2] / 2) * env,
      lanes[2] + (half[2] / 2) * env,
    ];
    ys.forEach((y, k) => d[k].push(`${x.toFixed(1)} ${y.toFixed(1)}`));
  }
  const join = (parts) => parts[0] + parts.slice(1).join("L");
  scene.paths.forEach((path, k) => path.setAttribute("d", join(d[k])));
  scene.envelope.forEach((path, k) => path.setAttribute("d", join(d[3 + k])));
}

// What the reader is looking at, for each thing the buttons put on the end of the cable
const STORIES = {
  match: [
    "A perfect match",
    "The load is 50 Ω, the same as the cable, so it soaks up the whole wave. There's no echo: the middle wave is flat. The bottom wave slides steadily toward the antenna. The dot sits at the center of the chart.",
  ],
  antenna: [
    "An antenna that doesn't quite match",
    "This antenna is 20 − j10 Ω, and the cable is 50 Ω. A fifth of the power bounces back as the middle wave. The bottom wave still travels toward the antenna, but it swells and shrinks on the way. The dot sits away from the center.",
  ],
  short: [
    "A short circuit",
    "The cable's two wires are joined at the end. No power can be delivered, so the whole wave bounces back, flipped upside down. At the end of the cable the two waves cancel. The bottom wave stops traveling and only swings up and down in place. The dot is on the left edge of the chart.",
  ],
  open: [
    "Nothing connected",
    "The cable just ends. The wave has nowhere to go, so all of it bounces back, the same way up. At the end of the cable the two waves add to twice the height. The bottom wave swings up and down in place. The dot is on the right edge of the chart.",
  ],
};

function customStory(g) {
  const size = mag(g);
  const back = Math.round(100 * size * size);
  const z = impedance(g);
  const where = size < 0.03
    ? "The dot is at the center, so nothing bounces back."
    : size > 0.97
      ? "The dot is on the edge of the chart, so everything bounces back and the bottom wave stands in place."
      : `The dot is ${Math.round(100 * size)}% of the way from the center to the edge, and ${back}% of the power bounces back.`;
  const half = Math.abs(g.im) < 0.02
    ? "On the horizontal line, the load is a plain resistance."
    : g.im > 0
      ? "In the top half, the load acts partly like a coil."
      : "In the bottom half, the load acts partly like a capacitor.";
  return ["Your own load", `You've put ${ohms(z)} on the end of the cable. ${where} ${half}`];
}

function matchStory(coil, cap, afterCoil, g) {
  const size = mag(g);
  if (size < 0.03) return ["Matched", "The dot is at the center. The cable now sees 50 Ω, so the echo is gone and all the power goes into the antenna."];
  if (coil === 0 && cap === 0) return ["The antenna on its own", "The antenna is 20 − j10 Ω, so a fifth of the power bounces back. Add some coil first, and watch the dot climb."];
  const onCircle = Math.abs(inv(afterCoil).re - 1) < 0.06;
  if (cap === 0) {
    return onCircle
      ? ["On the dotted circle", "The coil has brought the dot onto the dotted circle. Now add the capacitor to carry it along that circle to the center."]
      : ["Adding the coil", "The coil slides the dot along its resistance circle. Keep going until the dot reaches the dotted circle."];
  }
  return onCircle
    ? ["Adding the capacitor", "The capacitor carries the dot along the dotted circle. Stop when it reaches the center."]
    : ["Off the dotted circle", "The capacitor moves the dot along a circle that misses the center. Change the coil until the green path ends on the dotted circle, then adjust the capacitor."];
}

// -- An exhibit --------------------------------------------------------------------------------------
let count = 0;

function mount(lab) {
  const matching = lab.dataset.smithExhibit === "match";
  const id = `smith-clip-${count++}`;
  lab.setAttribute("role", "region");
  lab.setAttribute("aria-label", matching ? "Interactive antenna matching" : "Interactive echo in a cable");
  lab.innerHTML = `
    <div class="smith-controls">${
      matching
        ? `<label>Coil in series <output data-out="coil"></output>
             <input type="range" data-coil min="0" max="5" step="0.01" value="0"></label>
           <label>Capacitor to ground <output data-out="cap"></output>
             <input type="range" data-cap min="0" max="3" step="0.01" value="0"></label>
           <button type="button" data-answer>Show the answer</button>
           <button type="button" data-reset>Reset</button>`
        : `<span>Put on the end of the cable:</span>
           <button type="button" data-load="match">A perfect match</button>
           <button type="button" data-load="antenna">An antenna</button>
           <button type="button" data-load="short">A short circuit</button>
           <button type="button" data-load="open">Nothing (open)</button>`
    }
      <button type="button" data-pause aria-pressed="false">Pause</button>
    </div>
    <p class="smith-story" aria-live="polite"><b></b> <span></span></p>
    <svg class="smith-scene" role="img" aria-label="Waves in the cable between the radio and the antenna"></svg>
    <div class="smith-body">
      <div class="smith-chart-side">
        <svg class="smith-chart" role="img" aria-label="Smith chart"></svg>
        <p class="smith-hint">${matching ? "Bring the dot to the center." : "Drag the dot, or use the arrow keys."}</p>
      </div>
      <p class="smith-readout" role="status"></p>
    </div>`;

  const chart = drawChart(lab.querySelector(".smith-chart"), id);
  const scene = drawScene(lab.querySelector(".smith-scene"), matching);
  const readout = lab.querySelector(".smith-readout");
  const story = lab.querySelector(".smith-story");
  const tell = ([title, text]) => {
    story.firstElementChild.textContent = `${title}.`;
    story.lastElementChild.textContent = text;
  };
  let trail = null;
  if (matching) {
    el("circle", { class: "smith-guide", cx: -0.5, r: 0.5 }, chart); // where conductance is 1
    trail = [el("path", { class: "smith-trail smith-out" }, chart), el("path", { class: "smith-trail smith-back" }, chart)];
    const start = reflection(ANTENNA);
    el("circle", { class: "smith-start", cx: start.re, cy: -start.im, r: 0.035 }, chart);
  }
  const dot = el("circle", { class: "smith-dot", r: 0.06, tabindex: matching ? -1 : 0 }, chart);

  let g = reflection(ANTENNA);
  let phase = 0;
  let paused = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let visible = true;

  function show() {
    dot.setAttribute("cx", g.re);
    dot.setAttribute("cy", -g.im);
    const size = mag(g);
    const reflected = size * size;
    const z = impedance(g);
    const vswr = size > 0.995 ? "very high" : ((1 + size) / (1 - size)).toFixed(2);
    readout.innerHTML =
      `<span>The cable sees <b>${ohms(z)}</b></span>` +
      `<span>Echo size |Γ| <b>${size.toFixed(2)}</b></span>` +
      `<span>Power into the antenna <b>${(100 * (1 - reflected)).toFixed(0)}%</b></span>` +
      `<span>Power bounced back <b>${(100 * reflected).toFixed(0)}%</b></span>` +
      `<span>VSWR <b>${vswr}</b></span>`;
    lab.classList.toggle("smith-matched", size < 0.03);
    drawWaves(scene, g, phase);
  }

  function frame(time) {
    if (!paused && visible) {
      phase = (time / 1000) * 2 * Math.PI * 0.6; // 0.6 cycles a second, slowed down to watch
      drawWaves(scene, g, phase);
    }
    requestAnimationFrame(frame);
  }

  const pause = lab.querySelector("[data-pause]");
  const paintPause = () => {
    pause.textContent = paused ? "Play" : "Pause";
    pause.setAttribute("aria-pressed", String(paused));
  };
  pause.addEventListener("click", () => {
    paused = !paused;
    paintPause();
  });
  paintPause();
  new IntersectionObserver(([entry]) => (visible = entry.isIntersecting)).observe(lab);

  if (matching) {
    const coil = lab.querySelector("[data-coil]");
    const cap = lab.querySelector("[data-cap]");
    const update = () => {
      const w = 2 * Math.PI * F0;
      const x = (w * coil.value * 1e-9) / Z0; // the coil's reactance, normalized
      const b = w * cap.value * 1e-12 * Z0; // the capacitor's susceptance, normalized
      const path = (steps) => "M" + steps.map((z) => point(reflection(z))).join("L");
      const series = Array.from({ length: 31 }, (_, i) => add(ANTENNA, { re: 0, im: (x * i) / 30 }));
      const afterCoil = series[30];
      const shunt = Array.from({ length: 31 }, (_, i) => inv(add(inv(afterCoil), { re: 0, im: (b * i) / 30 })));
      trail[0].setAttribute("d", path(series));
      trail[1].setAttribute("d", path(shunt));
      g = reflection(shunt[30]);
      lab.querySelector('[data-out="coil"]').textContent = `${Number(coil.value).toFixed(2)} nH`;
      lab.querySelector('[data-out="cap"]').textContent = `${Number(cap.value).toFixed(2)} pF`;
      lab.querySelector('[data-part="coil"]').classList.toggle("smith-part-on", coil.value > 0);
      lab.querySelector('[data-part="cap"]').classList.toggle("smith-part-on", cap.value > 0);
      tell(matchStory(Number(coil.value), Number(cap.value), afterCoil, g));
      show();
    };
    const set = (l, c) => {
      coil.value = l;
      cap.value = c;
      update();
    };
    coil.addEventListener("input", update);
    cap.addEventListener("input", update);
    lab.querySelector("[data-answer]").addEventListener("click", () => set(2.24, 1.59));
    lab.querySelector("[data-reset]").addEventListener("click", () => set(0, 0));
    update();
  } else {
    const LOADS = { match: { re: 0, im: 0 }, antenna: reflection(ANTENNA), short: { re: -1, im: 0 }, open: { re: 1, im: 0 } };
    const buttons = lab.querySelectorAll("[data-load]");
    // Show a load. `preset` names the button that chose it, or is null when the reader placed the dot.
    const move = (next, preset = null) => {
      const size = mag(next);
      g = size > 1 ? { re: next.re / size, im: next.im / size } : next; // the rim: everything bounces back
      buttons.forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.load === preset)));
      tell(preset ? STORIES[preset] : customStory(g));
      show();
    };
    const fromPointer = (event) => {
      const at = new DOMPoint(event.clientX, event.clientY).matrixTransform(chart.getScreenCTM().inverse());
      move({ re: at.x, im: -at.y });
    };
    chart.addEventListener("pointerdown", (event) => {
      event.preventDefault(); // no text selection while dragging
      chart.setPointerCapture(event.pointerId);
      fromPointer(event);
    });
    chart.addEventListener("pointermove", (event) => {
      if (chart.hasPointerCapture(event.pointerId)) fromPointer(event);
    });
    dot.addEventListener("keydown", (event) => {
      const step = { ArrowLeft: [-0.05, 0], ArrowRight: [0.05, 0], ArrowUp: [0, 0.05], ArrowDown: [0, -0.05] }[event.key];
      if (!step) return;
      event.preventDefault();
      move({ re: g.re + step[0], im: g.im + step[1] });
    });
    buttons.forEach((button) => button.addEventListener("click", () => move(LOADS[button.dataset.load], button.dataset.load)));
    move(LOADS.antenna, "antenna");
  }
  lab.hidden = false;
  requestAnimationFrame(frame);
}

document.querySelectorAll("[data-smith-exhibit]").forEach(mount);
