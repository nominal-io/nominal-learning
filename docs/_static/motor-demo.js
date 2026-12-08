// In this example the full-speed operating point is 1,800 RPM at 3.2 bar.
const ratedRpm = 1800;
const ratedPressure = 3.2;
const rpmPerHz = ratedRpm / 60;
const historySeconds = 30;
const sampleSeconds = 0.1;

function approach(value, target, step) {
  return value + Math.sign(target - value) * Math.min(Math.abs(target - value), step);
}

class SimulatedPump {
  running = false;
  speedSetting = 900;
  pressureRequest = null;
  outputHz = 0;
  actualRpm = 0;
  shaftTurns = 0;
  elapsed = 0;
  history = [{ time: 0, rpm: 0 }];

  get commandHz() {
    return this.running ? this.speedSetting / rpmPerHz : 0;
  }

  get pressure() {
    return ratedPressure * (this.actualRpm / ratedRpm) ** 2;
  }

  get status() {
    if (!this.running) return this.actualRpm === 0 ? "Stopped" : "Stopping";
    return this.actualRpm === this.speedSetting ? "Running" : "Ramping";
  }

  get pressureReady() {
    if (this.pressureRequest === null) return "No request";
    return Math.abs(this.pressure - this.pressureRequest) <= 0.03 ? "Ready" : "Waiting";
  }

  advance(seconds) {
    // Browsers suspend timers in background tabs. Rebuild the visible trace
    // on the same clock, skipping settled motion older than the plot window.
    while (seconds > 2 * sampleSeconds) {
      const settled = this.outputHz === this.commandHz && this.actualRpm === this.commandHz * rpmPerHz;
      const step = settled ? Math.max(sampleSeconds, seconds - historySeconds) : sampleSeconds;
      this.step(step);
      seconds -= step;
    }

    this.step(seconds);
  }

  step(seconds) {
    const previousRpm = this.actualRpm;
    this.outputHz = approach(this.outputHz, this.commandHz, 20 * seconds);
    this.actualRpm = approach(previousRpm, this.outputHz * rpmPerHz, 450 * seconds);

    // Slow-motion end view: one displayed revolution per second at rated speed.
    this.shaftTurns += (previousRpm + this.actualRpm) / (2 * ratedRpm) * seconds;
    this.elapsed += seconds;
    this.history.push({ time: this.elapsed, rpm: this.actualRpm });
    while (this.history[0].time < this.elapsed - historySeconds) this.history.shift();
  }
}

function driveWord(hz) {
  const word = Math.round(hz * 100);
  return `${word} · ${(word / 100).toFixed(2)} Hz`;
}

const rpmFormat = new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 });

function writeText(element, text) {
  if (element.textContent !== text) element.textContent = text;
}

function startPumpDemo(drive, plc, hmi) {
  const pump = new SimulatedPump();
  const panels = [drive, plc, hmi];
  const readouts = selector => panels.flatMap(panel => [...panel.querySelectorAll(selector)]);
  const actualSpeeds = readouts("[data-actual-rpm]");
  const speedSettings = readouts("[data-speed-setting]");
  const runStates = readouts("[data-run-status]");
  const pressures = readouts("[data-pressure]");

  const controls = drive.querySelector(".motor-controls");
  const radios = [...controls.querySelectorAll("input[name='motor-command']")];
  const motion = drive.querySelector(".motor-motion");
  const shaft = motion.querySelector(".motor-spindle");
  const commandWord = controls.querySelector("[data-command]");
  const feedbackWord = controls.querySelector("[data-feedback]");

  const request = plc.querySelector("[data-request-pressure]");
  const requestedPressure = plc.querySelector("[data-pressure-target]");
  const readyFlag = plc.querySelector("[data-pressure-ready]");

  const targetSelect = hmi.querySelector("[data-target-rpm]");
  const start = hmi.querySelector("[data-start]");
  const stop = hmi.querySelector("[data-stop]");
  const flow = hmi.querySelector("[data-flow-status]");
  const trace = hmi.querySelector(".pump-line");
  const chart = trace.ownerSVGElement;

  function render() {
    const speed = `${rpmFormat.format(pump.actualRpm)} RPM`;
    const setting = `${rpmFormat.format(pump.speedSetting)} RPM`;
    const pressure = `${pump.pressure.toFixed(2)} bar`;
    const status = pump.status;

    for (const field of actualSpeeds) writeText(field, speed);
    for (const field of speedSettings) writeText(field, setting);
    for (const field of pressures) writeText(field, pressure);
    for (const field of runStates) {
      writeText(field, status);
      field.dataset.state = status.toLowerCase();
    }

    for (const radio of radios) radio.checked = Number(radio.value) === pump.commandHz;
    writeText(commandWord, driveWord(pump.commandHz));
    writeText(feedbackWord, driveWord(pump.outputHz));
    shaft.style.transform = `rotate(${pump.shaftTurns}turn)`;

    writeText(requestedPressure, pump.pressureRequest === null ? "—" : `${pump.pressureRequest.toFixed(2)} bar`);
    writeText(readyFlag, pump.pressureReady);
    readyFlag.dataset.state = pump.pressureReady.toLowerCase();

    if (Number(targetSelect.value) !== pump.speedSetting) targetSelect.value = String(pump.speedSetting);
    start.disabled = pump.running;
    stop.disabled = !pump.running;
    const flowing = pump.actualRpm > 0;
    hmi.dataset.flowing = String(flowing);
    writeText(flow, flowing ? "Flow" : "No flow");

    let minimum = pump.actualRpm;
    let maximum = pump.actualRpm;
    const points = pump.history.map(({ time, rpm }) => {
      minimum = Math.min(minimum, rpm);
      maximum = Math.max(maximum, rpm);
      const x = 400 * (1 - (pump.elapsed - time) / historySeconds);
      const y = 85 - 80 * rpm / ratedRpm;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    });

    trace.setAttribute("points", points.join(" "));
    const range = `${rpmFormat.format(minimum)} to ${rpmFormat.format(maximum)} RPM`;
    chart.setAttribute("aria-label", `Actual shaft speed over the last 30 seconds. Range ${range}. Now ${speed}.`);
  }

  let lastTick = performance.now();
  let timer;

  function advance() {
    const now = performance.now();
    pump.advance((now - lastTick) / 1000);
    lastTick = now;
  }

  function command(changes) {
    advance();
    Object.assign(pump, changes);
    render();
  }

  controls.addEventListener("change", event => {
    const hz = Number(event.target.value);
    if (hz === 0) command({ running: false });
    else command({ running: true, speedSetting: hz * rpmPerHz });
  });

  request.addEventListener("click", () => {
    command({ pressureRequest: ratedPressure, speedSetting: ratedRpm, running: true });
  });

  targetSelect.addEventListener("change", () => command({ speedSetting: Number(targetSelect.value) }));
  start.addEventListener("click", () => command({ running: true }));
  stop.addEventListener("click", () => command({ running: false }));

  function tick() {
    advance();
    render();
  }

  function syncClock() {
    clearInterval(timer);
    if (!document.hidden) {
      tick();
      timer = setInterval(tick, sampleSeconds * 1000);
    }
  }

  document.addEventListener("visibilitychange", syncClock);
  for (const element of [controls, motion, plc, hmi]) element.hidden = false;
  render();
  syncClock();
}

const drive = document.querySelector(".motor-demo");
const plcPanel = document.querySelector(".pump-process");
const hmi = document.querySelector(".pump-hmi");
if (drive && plcPanel && hmi) startPumpDemo(drive, plcPanel, hmi);
