/* The bench panel's sounds, made with the Web Audio API: a tick for each step of a
   knob, and a click for the output button. "sound on" in the panel's header turns
   them off. */
(() => {
  const STEP = 12; // degrees a knob turns between ticks
  const lastStep = new WeakMap(); // each knob's last step
  let audio = null;
  let enabled = true;

  // Play a short burst of noise. `hz` sets its pitch, and `ms` its length.
  function burst(hz, ms, gain) {
    if (!enabled || !audio) return;
    const length = Math.ceil((audio.sampleRate * ms) / 1000);
    const buffer = audio.createBuffer(1, length, audio.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < length; i++) {
      data[i] = (Math.random() * 2 - 1) * (1 - i / length) ** 2; // fades out
    }
    const source = audio.createBufferSource();
    source.buffer = buffer;
    const filter = audio.createBiquadFilter();
    filter.type = "bandpass";
    filter.frequency.value = hz;
    const level = audio.createGain();
    level.gain.value = gain;
    source.connect(filter).connect(level).connect(audio.destination);
    source.start();
  }

  const tick = () => burst(3800, 12, 0.5);

  // A button's click: the press, then the softer release.
  function click() {
    burst(1400, 35, 0.9);
    setTimeout(() => burst(700, 45, 0.6), 70);
  }

  // Dash DAQ turns a knob by changing the rotation in its SVG's transform.
  new MutationObserver((records) => {
    for (const record of records) {
      const knob = record.target.closest?.("g.knob");
      const turn = /rotate\(([-\d.]+)/.exec(record.target.getAttribute("transform"));
      if (!knob || !turn) continue;
      const step = Math.round(parseFloat(turn[1]) / STEP);
      if (lastStep.has(knob) && lastStep.get(knob) !== step) tick();
      lastStep.set(knob, step);
    }
  }).observe(document.body, {
    subtree: true,
    attributes: true,
    attributeFilter: ["transform"],
  });

  // A browser lets a page play sound only once the reader has used the page, so
  // start the audio at the first press. The knobs' ticks come later, from the observer.
  document.addEventListener(
    "pointerdown",
    () => {
      audio ??= new AudioContext();
      if (audio.state !== "running") audio.resume();
    },
    true,
  );

  document.addEventListener("click", (event) => {
    if (event.target.closest('[class*="daq-powerbutton"] button')) click();
    if (event.target.closest("#sound")) {
      enabled = !enabled;
      event.target.textContent = enabled ? "sound on" : "sound off";
      click();
    }
  });
})();
