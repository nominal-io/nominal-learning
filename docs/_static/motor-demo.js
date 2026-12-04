// All four instruments read the same pump. The historian keeps its own last received sample.
function startPumpDemo(drive, processPanel, hmi, scada) {
  const controls = drive.querySelector(".motor-controls");
  const motion = drive.querySelector(".motor-motion");
  const driveInputs = [...controls.querySelectorAll("input[name='motor-command']")];
  const commandWord = controls.querySelector("[data-command]");
  const feedbackWord = controls.querySelector("[data-feedback]");

  const request = processPanel.querySelector("[data-request-pressure]");
  const targetPressure = processPanel.querySelector("[data-pressure-target]");
  const measuredPressure = processPanel.querySelector("[data-pressure]");
  const readyFlag = processPanel.querySelector("[data-pressure-ready]");

  const targetSelect = hmi.querySelector("[data-target-rpm]");
  const start = hmi.querySelector("[data-start]");
  const stop = hmi.querySelector("[data-stop]");
  const runStatus = hmi.querySelector("[data-run-status]");
  const speed = hmi.querySelector("[data-actual-rpm]");
  const trace = hmi.querySelector(".pump-line");

  const link = scada.querySelector("[data-link]");
  const lastPressure = scada.querySelector("[data-sample-pressure]");
  const lastTime = scada.querySelector("[data-sample-time]");
  const quality = scada.querySelector("[data-quality]");

  // Calibration and slew rates belong to this simulated pump.
  const ratedRpm = 1800;
  const ratedPressure = 3.2;
  const rpmPerHz = ratedRpm / 60;
  const historySeconds = 30;
  const pump = {
    running: false,
    targetRpm: Number(targetSelect.value),
    outputHz: 0,
    actualRpm: 0,
    pressureTarget: null,
  };
  const historian = { connected: true, pressure: 0, time: new Date() };
  const history = [{ time: 0, rpm: 0 }];
  let elapsed = 0;
  let lastTick = performance.now();
  let lastSample = 0;
  let timer;

  function commandHz() {
    return pump.running ? pump.targetRpm / rpmPerHz : 0;
  }

  function pressure() {
    return ratedPressure * (pump.actualRpm / ratedRpm) ** 2;
  }

  function sampleHistorian() {
    historian.pressure = pressure();
    historian.time = new Date();
    lastSample = elapsed;
  }

  function moveToward(current, target, maxChange) {
    return current + Math.sign(target - current) * Math.min(Math.abs(target - current), maxChange);
  }

  function advance() {
    const now = performance.now();
    const seconds = (now - lastTick) / 1000;
    lastTick = now;
    elapsed += seconds;
    pump.outputHz = moveToward(pump.outputHz, commandHz(), 20 * seconds);
    pump.actualRpm = moveToward(pump.actualRpm, pump.outputHz * rpmPerHz, 450 * seconds);
    if (historian.connected && elapsed - lastSample >= 1) sampleHistorian();
  }

  function recordTrend() {
    history.push({ time: elapsed, rpm: pump.actualRpm });
    while (history[0].time < elapsed - historySeconds) history.shift();
    const points = history.map(({ time, rpm }) => {
      const x = 400 * (1 - (elapsed - time) / historySeconds);
      const y = 88 - 86 * rpm / ratedRpm;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    });
    trace.setAttribute("points", points.join(" "));
  }

  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const rotation = motion.querySelector(".motor-spindle").animate(
    [{ transform: "rotate(0turn)" }, { transform: "rotate(1turn)" }],
    { duration: 1000, iterations: Infinity },
  );
  rotation.pause();

  function reading(hz) {
    const word = Math.round(hz * 100);
    return `${word} · ${(word / 100).toFixed(2)} Hz`;
  }

  function write(element, value) {
    if (element.textContent !== value) element.textContent = value;
  }

  function renderDrive() {
    const hz = commandHz();
    const activeInput = driveInputs.find(input => Number(input.value) === hz);
    if (!activeInput.checked) activeInput.checked = true;
    write(commandWord, reading(hz));
    write(feedbackWord, reading(pump.outputHz));

    if (reducedMotion.matches || pump.actualRpm === 0) {
      if (rotation.playState !== "paused") rotation.pause();
    } else {
      const rate = pump.actualRpm / ratedRpm;
      if (rotation.playbackRate !== rate) rotation.updatePlaybackRate(rate);
      if (rotation.playState !== "running") rotation.play();
    }
  }

  function renderProcess() {
    const target = pump.pressureTarget;
    const measured = pressure();
    write(targetPressure, target === null ? "—" : `${target.toFixed(2)} bar`);
    write(measuredPressure, `${measured.toFixed(2)} bar`);
    const ready = target !== null && Math.abs(measured - target) <= 0.03;
    const status = target === null ? "No request" : (ready ? "Ready" : "Waiting");
    write(readyFlag, status);
    readyFlag.dataset.state = status.toLowerCase().replace(" ", "-");
  }

  function renderHmi() {
    if (Number(targetSelect.value) !== pump.targetRpm) targetSelect.value = String(pump.targetRpm);
    start.disabled = pump.running;
    stop.disabled = !pump.running;
    const target = pump.running ? pump.targetRpm : 0;
    let status = pump.running ? "Running" : "Stopped";
    if (pump.actualRpm !== target) status = pump.running ? "Ramping" : "Stopping";
    write(runStatus, status);
    runStatus.dataset.state = status.toLowerCase();
    write(speed, Math.round(pump.actualRpm).toLocaleString("en-US"));
  }

  function renderHistorian() {
    write(lastPressure, `${historian.pressure.toFixed(2)} bar`);
    const iso = historian.time.toISOString();
    write(lastTime, `${iso.slice(11, 19)} UTC`);
    write(quality, historian.connected ? "GOOD" : "STALE");
    quality.dataset.state = historian.connected ? "good" : "stale";
    write(link, historian.connected ? "Disconnect telemetry" : "Reconnect telemetry");
  }

  function render() {
    renderDrive();
    renderProcess();
    renderHmi();
    renderHistorian();
  }

  function configure(rpm, running) {
    advance();
    pump.targetRpm = rpm;
    pump.running = running;
    render();
  }

  controls.addEventListener("change", event => {
    const hz = Number(event.target.value);
    configure(hz === 0 ? pump.targetRpm : hz * rpmPerHz, hz !== 0);
  });
  request.addEventListener("click", () => {
    pump.pressureTarget = ratedPressure;
    configure(ratedRpm, true);
  });
  targetSelect.addEventListener("change", () => configure(Number(targetSelect.value), pump.running));
  start.addEventListener("click", () => configure(pump.targetRpm, true));
  stop.addEventListener("click", () => configure(pump.targetRpm, false));
  link.addEventListener("click", () => {
    advance();
    historian.connected = !historian.connected;
    if (historian.connected) sampleHistorian();
    render();
  });
  reducedMotion.addEventListener("change", renderDrive);

  function tick() {
    advance();
    recordTrend();
    render();
  }

  function syncClock() {
    clearInterval(timer);
    if (!document.hidden) {
      lastTick = performance.now();
      timer = setInterval(tick, 125);
    }
  }

  document.addEventListener("visibilitychange", syncClock);
  for (const panel of [controls, motion, processPanel, hmi, scada]) panel.hidden = false;
  render();
  syncClock();
}

const drive = document.querySelector(".motor-demo");
const processPanel = document.querySelector(".pump-process");
const hmi = document.querySelector(".pump-hmi");
const scada = document.querySelector(".pump-scada");
if (drive && processPanel && hmi && scada) startPumpDemo(drive, processPanel, hmi, scada);
