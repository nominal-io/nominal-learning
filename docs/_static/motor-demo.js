const demo = document.querySelector(".motor-demo");
if (demo) {
  const controls = demo.querySelector(".motor-controls");
  const motion = demo.querySelector(".motor-motion");
  const command = demo.querySelector("[data-command]");
  const feedback = demo.querySelector("[data-feedback]");
  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const rotation = motion.querySelector(".motor-spindle").animate(
    [{ transform: "rotate(0turn)" }, { transform: "rotate(1turn)" }],
    { duration: 1000, iterations: Infinity },
  );
  rotation.pause();

  // The simulated drive takes three seconds to ramp from 0 to 60 Hz.
  const rampHzPerSecond = 20;
  let startHz = 0;
  let targetHz = 0;
  let startedAt = performance.now();
  let frame;

  function outputHz(now) {
    const change = targetHz - startHz;
    const availableRamp = rampHzPerSecond * Math.max(0, now - startedAt) / 1000;
    return startHz + Math.sign(change) * Math.min(Math.abs(change), availableRamp);
  }

  function reading(hz) {
    const word = Math.round(hz * 100);
    return `${word} · ${(word / 100).toFixed(2)} Hz`;
  }

  function render() {
    const hz = outputHz(performance.now());
    feedback.textContent = reading(hz);
    if (reducedMotion.matches || hz === 0) {
      rotation.pause();
    } else {
      rotation.updatePlaybackRate(hz / 60);
      if (rotation.playState !== "running") rotation.play();
    }
    if (hz !== targetHz) frame = requestAnimationFrame(render);
  }

  function selectCommand() {
    cancelAnimationFrame(frame);
    const now = performance.now();
    startHz = outputHz(now);
    startedAt = now;
    targetHz = Number(controls.querySelector("input:checked").value);
    command.textContent = reading(targetHz);
    render();
  }

  controls.addEventListener("change", selectCommand);
  reducedMotion.addEventListener("change", () => {
    cancelAnimationFrame(frame);
    render();
  });
  selectCommand();
  controls.hidden = false;
  motion.hidden = false;
}
