import { mountFbd } from "./plc-fbd.js";
import { editName } from "./plc-name-editor.js";

const boolean = (value) => value === null ? "—" : value ? "TRUE" : "FALSE";

function mountLadder(lab) {
  const contacts = [
    { name: "LeftPart", value: false },
    { name: "RightPart", value: false },
  ];
  let nextInput = 3;
  let result = [];
  let cycling = false;
  let pointerPress = null;
  lab.setAttribute("role", "region");
  lab.setAttribute("aria-label", "Interactive ladder rung");
  lab.innerHTML = `
    <div class="plc-toolbar">
      <button type="button" data-add>Add contact</button>
      <button type="button" data-cycle>Cycle</button>
    </div>
    <div class="plc-scroll" role="region" aria-label="Ladder rung" tabindex="0">
      <div class="plc-rung" data-rung></div>
    </div>
    <p class="plc-status" role="status">Ready to cycle.</p>`;
  const rung = lab.querySelector("[data-rung]");
  const status = lab.querySelector(".plc-status");
  const add = lab.querySelector("[data-add]");
  const cycle = lab.querySelector("[data-cycle]");
  const segment = (drawing, rail = "") => `
    <svg viewBox="0 0 120 38" aria-hidden="true">
      <path class="plc-in" d="M0 19H51"/>
      <path class="plc-symbol" d="${drawing}"/>
      <path class="plc-out" d="M69 19H120"/>
      <path d="${rail}"/>
    </svg>`;

  function draw() {
    rung.innerHTML = contacts.map(({ value }, index) => `
      <div class="plc-contact" data-contact>
        <button type="button" class="plc-identifier" data-input="${index}" aria-keyshortcuts="F2" aria-pressed="${value}"><span class="plc-toggle-mark" aria-hidden="true"></span><span class="plc-name"></span></button>
        ${segment("M51 8V30 M69 8V30", index === 0 ? "M1 3V35" : "")}
        <output class="plc-state">Not run</output>
        <button type="button" class="plc-remove" data-remove="${index}" ${contacts.length === 1 ? "disabled" : ""}>×</button>
      </div>`).join("") + `
      <div class="plc-contact plc-coil" data-coil>
        <span class="plc-identifier">FullLamp</span>
        ${segment("M53 8Q43 19 53 30 M67 8Q77 19 67 30", "M119 3V35")}
        <output class="plc-state" aria-label="FullLamp">—</output>
      </div>`;
    rung.querySelectorAll("[data-input]").forEach((button, index) => setName(button, contacts[index].name));
    paint();
  }

  function setName(button, name) {
    button.querySelector(".plc-name").textContent = name;
    button.title = `${name}: double-click or press F2 to rename`;
    button.parentElement.querySelector("output").setAttribute("aria-label", `${name} path`);
    button.parentElement.querySelector("[data-remove]").setAttribute("aria-label", `Remove ${name}`);
  }

  function setPressed(button, value) {
    contacts[Number(button.dataset.input)].value = value;
    button.setAttribute("aria-pressed", String(value));
  }

  function beginRename(button) {
    pointerPress = null;
    const contact = contacts[Number(button.dataset.input)];
    editName(button, contact.name, (name) => {
      contact.name = name;
      setName(button, name);
    });
  }

  function paint() {
    rung.querySelectorAll("[data-contact], [data-coil]").forEach((step, index) => {
      const incoming = index === 0 ? true : result[index - 1];
      const outgoing = result[index];
      step.dataset.incoming = incoming === true ? "true" : "false";
      step.dataset.outgoing = outgoing === true ? "true" : "false";
      step.querySelector("output").textContent = index === contacts.length
        ? boolean(outgoing ?? null)
        : outgoing === undefined ? "Not run" : outgoing ? "Passing" : contacts[index].value ? "No power" : "Open";
    });
  }

  function reset() {
    result = [];
    status.textContent = "Inputs ready. Press Cycle.";
    paint();
  }

  rung.addEventListener("click", (event) => {
    const button = event.target.closest("[data-input], [data-remove]");
    if (!button || cycling) return;
    if (button.matches("[data-input]")) {
      if (event.detail > 1 && pointerPress?.button === button) return;
      const before = contacts[Number(button.dataset.input)].value;
      pointerPress = event.detail ? { button, before } : null;
      // Pressed announces the input change; status and trace describe the last Cycle.
      setPressed(button, !before);
      return;
    }
    if (contacts.length === 1) return;
    pointerPress = null;
    const index = Number(button.dataset.remove);
    contacts.splice(index, 1);
    reset();
    draw();
    rung.querySelectorAll("[data-input]")[Math.min(index, contacts.length - 1)].focus();
  });
  rung.addEventListener("dblclick", (event) => {
    const button = event.target.closest("[data-input]");
    if (!button || cycling) return;
    if (pointerPress?.button === button) setPressed(button, pointerPress.before);
    beginRename(button);
  });
  rung.addEventListener("keydown", (event) => {
    const button = event.target.closest("[data-input]");
    if (event.key === "F2" && button && !cycling) {
      event.preventDefault();
      beginRename(button);
    }
  });
  add.addEventListener("click", () => {
    pointerPress = null;
    contacts.push({ name: `Input${nextInput++}`, value: false });
    reset();
    draw();
    rung.querySelectorAll("[data-input]")[contacts.length - 1].focus();
  });
  cycle.addEventListener("click", async () => {
    if (cycling) return;
    pointerPress = null;
    cycling = true;
    add.disabled = true;
    cycle.setAttribute("aria-disabled", "true");
    const controls = [...rung.querySelectorAll("button:not(:disabled)")];
    controls.forEach((control) => { control.disabled = true; });
    result = [];
    status.textContent = "Cycling…";
    paint();
    const delay = Math.min(170, 750 / contacts.length);
    const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
    let power = true;
    for (const { value } of contacts) {
      power = power && value;
      result.push(power);
      paint();
      if (!reducedMotion) await new Promise((resolve) => setTimeout(resolve, delay));
    }
    result.push(power);
    paint();
    const lampName = rung.querySelector("[data-coil] .plc-identifier").cloneNode(true);
    status.replaceChildren("Cycle complete. ", lampName, `: ${boolean(power)}.`);
    controls.forEach((control) => { control.disabled = false; });
    add.disabled = false;
    cycle.removeAttribute("aria-disabled");
    cycling = false;
  });
  draw();
}

for (const lab of document.querySelectorAll("[data-plc-exhibit]")) {
  if (lab.dataset.plcExhibit === "ladder") mountLadder(lab);
  else if (lab.dataset.plcExhibit === "fbd") mountFbd(lab);
  else continue;
  const fallback = lab.nextElementSibling;
  if (fallback?.classList.contains("plc-fallback")) fallback.hidden = true;
  lab.hidden = false;
}
