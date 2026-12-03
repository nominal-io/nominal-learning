// The SCPI cheat sheet's interactive parts: the command search, the register decoder and the
// simulated power supply. The page's own tables are the data, so the page reads the same without
// JavaScript, and a change to a table shows up here with no second copy to keep in step.

import { createSupply } from "./scpi-sim.js";

// Shortens each SCPI keyword in a line of text: `MEASure:VOLTage?` gives `MEAS:VOLT?`. A keyword is
// two or more capitals and then lowercase letters, which leaves Python names and parameters alone.
const shortForm = (text) => text.replace(/(?<![A-Za-z])([A-Z]{2,})[a-z]+/g, "$1");

const escapeHtml = (text) => text.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const escapeRegExp = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

// -- Command search -------------------------------------------------------------------------------

function mountFinder(finder) {
  const tables = [...document.querySelectorAll(".scpi-ref table")];
  if (!tables.length) return;

  // A group is one table and the section it sits in; its heading names the filter chip.
  const groups = tables.map((table) => {
    const section = table.closest("section");
    const heading = section.querySelector("h2, h3, h4");
    const name = [...heading.childNodes].filter((n) => n.nodeType === Node.TEXT_NODE).map((n) => n.data).join("").trim();
    const rows = [...table.tBodies[0].rows].map((row) => {
      const cells = [...row.cells].map((cell) => ({ cell, html: cell.innerHTML }));
      const text = row.textContent;
      return { row, cells, index: `${text} ${shortForm(text)}`.toLowerCase() };
    });
    return { table, section, name, rows };
  });
  const total = groups.reduce((sum, group) => sum + group.rows.length, 0);

  finder.innerHTML = `
    <div class="scpi-search">
      <label class="scpi-visually-hidden" for="scpi-q">Search the commands</label>
      <input id="scpi-q" type="search" autocomplete="off" spellcheck="false"
        placeholder="Search ${total} commands and errors: try opc, -113 or waveform">
      <button type="button" class="scpi-form" aria-pressed="false" title="Show each command in its short form">Short form</button>
    </div>
    <div class="scpi-chips" role="group" aria-label="Filter by section">
      <button type="button" data-group="" aria-pressed="true">All</button>
      ${groups.map((group, i) => `<button type="button" data-group="${i}" aria-pressed="false">${escapeHtml(group.name)}</button>`).join("")}
    </div>
    <p class="scpi-count" role="status"></p>`;
  const input = finder.querySelector("input");
  const form = finder.querySelector(".scpi-form");
  const chips = [...finder.querySelectorAll("[data-group]")];
  const count = finder.querySelector(".scpi-count");
  const state = { query: new URLSearchParams(location.search).get("q") ?? "", group: "", short: false };
  input.value = state.query;

  // Rewrites the text inside an element's code, leaving its markup alone.
  function eachText(root, selector, change) {
    for (const element of selector ? root.querySelectorAll(selector) : [root]) {
      const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
      const nodes = [];
      while (walker.nextNode()) nodes.push(walker.currentNode);
      nodes.forEach(change);
    }
  }

  function mark(node, pattern) {
    const parts = node.data.split(pattern);
    if (parts.length < 2) return;
    const fragment = document.createDocumentFragment();
    parts.forEach((part, i) => {
      if (!part) return;
      if (i % 2) fragment.append(Object.assign(document.createElement("mark"), { textContent: part }));
      else fragment.append(part);
    });
    node.replaceWith(fragment);
  }

  function addCopy(code) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "scpi-copy";
    button.title = "Copy";
    button.setAttribute("aria-label", `Copy ${code.textContent}`);
    button.dataset.copy = code.textContent;
    code.after(button);
  }

  function render() {
    const terms = state.query.toLowerCase().split(/\s+/).filter(Boolean);
    const pattern = terms.length ? new RegExp(`(${terms.map(escapeRegExp).join("|")})`, "gi") : null;
    let shown = 0;
    groups.forEach((group, i) => {
      const inGroup = state.group === "" || state.group === String(i);
      let visible = 0;
      for (const { row, cells, index } of group.rows) {
        const match = inGroup && terms.every((term) => index.includes(term));
        row.hidden = !match;
        if (!match) continue;
        visible += 1;
        for (const { cell, html } of cells) {
          cell.innerHTML = html;
          if (state.short) eachText(cell, "code", (node) => (node.data = shortForm(node.data)));
          // A cell that is one command or one line of Python gets a copy button.
          const code = cell.querySelector("code");
          if (code && code.textContent.trim() === cell.textContent.trim() && !group.table.closest(".scpi-errors")) {
            cell.classList.add("scpi-code-cell");
            addCopy(code);
          }
          if (pattern) eachText(cell, "", (node) => mark(node, pattern));
        }
      }
      shown += visible;
      // While a search or a chip narrows the list, sections with no match fold away.
      group.section.classList.toggle("scpi-empty", visible === 0 && (terms.length > 0 || state.group !== ""));
    });
    chips.forEach((chip) => chip.setAttribute("aria-pressed", String(chip.dataset.group === state.group)));
    form.setAttribute("aria-pressed", String(state.short));
    const narrowed = terms.length > 0 || state.group !== "";
    count.innerHTML = !narrowed
      ? ""
      : shown
        ? `Showing ${shown} of ${total}. <button type="button" data-clear>Clear</button>`
        : `Nothing matches. Instruments add their own commands, so check the programming manual. <button type="button" data-clear>Clear</button>`;
    const url = new URL(location.href);
    if (state.query) url.searchParams.set("q", state.query);
    else url.searchParams.delete("q");
    history.replaceState(null, "", url);
  }

  input.addEventListener("input", () => {
    state.query = input.value;
    render();
  });
  input.addEventListener("keydown", (event) => {
    if (event.key !== "Escape" || !input.value) return;
    input.value = state.query = "";
    render();
  });
  finder.addEventListener("click", (event) => {
    const chip = event.target.closest("[data-group]");
    if (chip) state.group = chip.dataset.group;
    else if (event.target.closest(".scpi-form")) state.short = !state.short;
    else if (event.target.closest("[data-clear]")) {
      input.value = state.query = state.group = "";
      input.focus();
    } else return;
    render();
  });
  document.addEventListener("click", async (event) => {
    const button = event.target.closest(".scpi-copy");
    if (!button) return;
    await navigator.clipboard.writeText(button.dataset.copy);
    button.dataset.copied = "true";
    setTimeout(() => delete button.dataset.copied, 1200);
  });

  finder.hidden = false;
  render();
  if (state.query) finder.scrollIntoView({ block: "start" });
}

// -- Register decoder -----------------------------------------------------------------------------

function mountDecoder(decoder) {
  const registers = [...document.querySelectorAll(".scpi-bits")].map((wrap) => {
    const rows = [...wrap.querySelector("table").tBodies[0].rows];
    const [query, label] = wrap.classList.contains("scpi-bits-stb") ? ["*STB?", "Status byte"] : ["*ESR?", "Standard event status register"];
    const bits = rows.map((row) => ({ row, bit: Number(row.cells[0].textContent), name: row.cells[2].textContent, meaning: row.cells[3].textContent }));
    return { query, label, bits };
  });
  if (!registers.length) return;

  decoder.innerHTML = `
    <div class="scpi-decoder-top">
      <label>Register
        <select>${registers.map((r, i) => `<option value="${i}">${r.label} (${r.query})</option>`).join("")}</select>
      </label>
      <label>Value
        <input type="text" inputmode="numeric" autocomplete="off" spellcheck="false" value="32" aria-describedby="scpi-decoder-hint">
      </label>
      <span id="scpi-decoder-hint">0 to 255, or hex such as 0x20</span>
    </div>
    <div class="scpi-bit-row" role="group" aria-label="Bits, most significant first"></div>
    <ul class="scpi-decoded" role="status"></ul>`;
  const select = decoder.querySelector("select");
  const input = decoder.querySelector("input");
  const bitRow = decoder.querySelector(".scpi-bit-row");
  const decoded = decoder.querySelector(".scpi-decoded");
  select.value = String(registers.findIndex((r) => r.query === "*ESR?"));
  let value = 32;

  function render() {
    const register = registers[Number(select.value)];
    const byBit = new Map(register.bits.map((bit) => [bit.bit, bit]));
    bitRow.innerHTML = [7, 6, 5, 4, 3, 2, 1, 0]
      .map((bit) => `<button type="button" data-bit="${bit}" aria-pressed="${Boolean(value & (1 << bit))}"><span>${bit}</span><b>${value & (1 << bit) ? 1 : 0}</b></button>`)
      .join("");
    const set = [7, 6, 5, 4, 3, 2, 1, 0].filter((bit) => value & (1 << bit));
    decoded.innerHTML = set.length
      ? set.map((bit) => {
          const known = byBit.get(bit);
          return `<li><code>${1 << bit}</code> <strong>bit ${bit}${known ? `, ${escapeHtml(known.name)}` : ""}</strong>${known ? `: ${escapeHtml(known.meaning)}` : ": not in the table below"}</li>`;
        }).join("")
      : `<li>${register.query} returned 0: no bit is set.</li>`;
    for (const r of registers) for (const bit of r.bits) bit.row.classList.toggle("scpi-bit-set", r === register && Boolean(value & (1 << bit.bit)));
  }

  input.addEventListener("input", () => {
    const text = input.value.trim();
    const parsed = /^0x[0-9a-f]+$/i.test(text) ? parseInt(text, 16) : /^\d+$/.test(text) ? Number(text) : NaN;
    input.setAttribute("aria-invalid", String(!(parsed >= 0 && parsed <= 255)));
    if (!(parsed >= 0 && parsed <= 255)) return;
    value = parsed;
    render();
  });
  select.addEventListener("change", render);
  bitRow.addEventListener("click", (event) => {
    const button = event.target.closest("[data-bit]");
    if (!button) return;
    value ^= 1 << Number(button.dataset.bit);
    input.value = String(value);
    input.setAttribute("aria-invalid", "false");
    render();
  });

  decoder.hidden = false;
  render();
  return (query, next) => {
    select.value = String(registers.findIndex((r) => r.query === query));
    value = next;
    input.value = String(next);
    render();
  };
}

// -- Simulated power supply -----------------------------------------------------------------------

const EXAMPLES = ["*IDN?", "VOLT 12;CURR 2", "OUTP ON", "MEAS:VOLT?;CURR?", "CURR 0.5", "VOTL 5", "SYST:ERR?", "*ESR?", "*RST"];

function mountConsole(lab, decode) {
  const supply = createSupply();
  lab.innerHTML = `
    <div class="scpi-panel" aria-live="off">
      <div class="scpi-readout"><b data-volts>0.000</b><span>V</span></div>
      <div class="scpi-readout"><b data-amps>0.000</b><span>A</span></div>
      <div class="scpi-lamps"><span data-lamp="OUT">Output</span><span data-lamp="CV">CV</span><span data-lamp="CC">CC</span><span data-lamp="ERR">Error</span></div>
      <p class="scpi-set">Set <span data-set></span> into a 10 Ω resistor</p>
    </div>
    <div class="scpi-term">
      <div class="scpi-log" role="log" aria-label="Commands sent and answers received" tabindex="0"></div>
      <form class="scpi-entry">
        <label class="scpi-visually-hidden" for="scpi-cmd">SCPI command</label>
        <span aria-hidden="true">→</span>
        <input id="scpi-cmd" type="text" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="Type a command, such as VOLT 12">
        <button type="submit">Send</button>
      </form>
      <div class="scpi-examples" role="group" aria-label="Commands to try">
        ${EXAMPLES.map((example) => `<button type="button" data-example="${escapeHtml(example)}">${escapeHtml(example)}</button>`).join("")}
      </div>
    </div>`;
  const log = lab.querySelector(".scpi-log");
  const input = lab.querySelector("#scpi-cmd");
  const history = [];
  let cursor = 0;

  function panel() {
    const { volts, amps, mode } = supply.reading();
    const set = supply.setpoint();
    lab.querySelector("[data-volts]").textContent = volts.toFixed(3);
    lab.querySelector("[data-amps]").textContent = amps.toFixed(3);
    lab.querySelector("[data-set]").textContent = `${set.voltage} V, ${set.current} A limit,`;
    const lit = { OUT: set.output, CV: mode === "CV", CC: mode === "CC", ERR: set.errors > 0 };
    for (const lamp of lab.querySelectorAll("[data-lamp]")) lamp.dataset.on = String(lit[lamp.dataset.lamp]);
  }

  function line(className, text, extra = "") {
    const row = document.createElement("div");
    row.className = className;
    row.innerHTML = `${escapeHtml(text)}${extra}`;
    log.append(row);
    log.scrollTop = log.scrollHeight;
  }

  function send(message) {
    if (!message.trim()) return;
    history.push(message);
    cursor = history.length;
    const response = supply.send(message);
    const isQuery = /\?/.test(message);
    line("scpi-sent", `→ ${message}`);
    if (response) {
      const register = /^\*(ESR|STB)\?$/i.exec(message.trim());
      const link = register && decode ? ` <button type="button" data-decode="*${register[1].toUpperCase()}?" data-value="${response}">Decode</button>` : "";
      line("scpi-got", `← ${response}`, link);
    }
    line("scpi-py", `psu.${isQuery ? "query" : "write"}(${JSON.stringify(message)})`);
    panel();
  }

  lab.querySelector("form").addEventListener("submit", (event) => {
    event.preventDefault();
    send(input.value);
    input.value = "";
  });
  input.addEventListener("keydown", (event) => {
    if (event.key !== "ArrowUp" && event.key !== "ArrowDown") return;
    event.preventDefault();
    cursor = Math.max(0, Math.min(history.length, cursor + (event.key === "ArrowUp" ? -1 : 1)));
    input.value = history[cursor] ?? "";
  });
  lab.addEventListener("click", (event) => {
    const example = event.target.closest("[data-example]");
    if (example) return send(example.dataset.example);
    const button = event.target.closest("[data-decode]");
    if (!button) return;
    decode(button.dataset.decode, Number(button.dataset.value));
    document.querySelector("[data-scpi-decoder]").scrollIntoView({ behavior: "smooth", block: "center" });
  });

  lab.hidden = false;
  panel();
}

const finder = document.querySelector("[data-scpi-finder]");
if (finder) mountFinder(finder);
const decoder = document.querySelector("[data-scpi-decoder]");
const decode = decoder && mountDecoder(decoder);
const lab = document.querySelector("[data-scpi-console]");
if (lab) mountConsole(lab, decode);
