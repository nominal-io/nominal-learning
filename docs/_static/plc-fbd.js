import { editName } from "./plc-name-editor.js";

const gates = {
  AND: (a, b) => a && b,
  OR: (a, b) => a || b,
  XOR: (a, b) => a !== b,
  NOT: (a) => !a,
  NAND: (a, b) => !(a && b),
  NOR: (a, b) => !(a || b),
};
const reading = (value) => value == null ? "—" : value ? "TRUE" : "FALSE";
const isVariable = (kind) => kind === "Input" || kind === "Output";

function identifier(node) {
  const label = document.createElement("span");
  label.className = "plc-identifier";
  label.dataset.nodeName = node.id;
  label.textContent = node.name;
  return label;
}

class FeedbackLoop extends Error {
  constructor(node) {
    super("Feedback loop");
    this.node = node;
  }
}

function evaluate(nodes) {
  const values = new Map();
  const visiting = new Set();
  function read(id) {
    if (values.has(id)) return values.get(id);
    const node = nodes.get(id);
    if (visiting.has(id)) throw new FeedbackLoop(node);
    visiting.add(id);
    const inputs = node.inputs.map((source) => source === null ? null : read(source));
    const value = node.kind === "Input" ? node.value
      : inputs.includes(null) ? null
      : node.kind === "Output" ? inputs[0]
      : gates[node.kind](...inputs);
    visiting.delete(id);
    values.set(id, value);
    return value;
  }
  for (const id of nodes.keys()) read(id);
  return values;
}

export function mountFbd(lab) {
  let nextId = 1;
  const nodes = new Map();
  const counts = new Map();
  function add(kind, x, y, name, sources) {
    const count = (counts.get(kind) ?? 0) + 1;
    counts.set(kind, count);
    const inputs = sources ?? Array(kind === "Input" ? 0 : ["Output", "NOT"].includes(kind) ? 1 : 2).fill(null);
    const id = nextId++;
    nodes.set(id, { id, kind, name: name ?? `${kind} ${count}`, x, y, inputs, value: false });
    return id;
  }

  add("Input", 14, 32, "LeftPart");
  add("Input", 14, 175, "RightPart");
  add("AND", 175, 100, "AND", [1, 2]);
  add("Output", 336, 100, "FullLamp", [3]);

  let values = new Map();
  let selected = null;
  let drag = null;
  let draggedHandle = null;
  let needsCentering = true;
  lab.setAttribute("role", "region");
  lab.setAttribute("aria-label", "Interactive Function Block Diagram");
  lab.innerHTML = `
    <div class="plc-toolbar">
      <label>Node <select data-kind>${["Input", ...Object.keys(gates), "Output"].map((kind) => `<option>${kind}</option>`).join("")}</select></label>
      <button type="button" data-add>Add node</button>
      <button type="button" data-cycle>Cycle</button>
    </div>
    <div class="plc-scroll" role="region" aria-label="Function block canvas" tabindex="0">
      <div class="plc-board">
        <svg class="plc-wires" aria-hidden="true"></svg>
        <div data-nodes></div>
      </div>
    </div>
    <p class="plc-status" role="status">Ready to cycle.</p>`;

  const board = lab.querySelector(".plc-board");
  const cards = lab.querySelector("[data-nodes]");
  const wires = lab.querySelector(".plc-wires");
  const status = lab.querySelector(".plc-status");
  const getCard = (id) => cards.querySelector(`[data-node="${id}"]`);
  const pin = (id, selector) => getCard(id).querySelector(selector);
  const portName = (index) => index === 0 ? "A" : "B";
  const place = (node) => {
    const card = getCard(node.id);
    card.style.left = `${node.x}px`;
    card.style.top = `${node.y}px`;
  };

  function centerInitialGraph() {
    if (!needsCentering || !board.clientWidth) return;
    needsCentering = false;
    const boxes = [...cards.children].map((card) => [card.offsetLeft, card.offsetTop, card.offsetWidth, card.offsetHeight]);
    const left = Math.min(...boxes.map(([x]) => x));
    const top = Math.min(...boxes.map(([, y]) => y));
    const width = Math.max(...boxes.map(([x, , w]) => x + w)) - left;
    const height = Math.max(...boxes.map(([, y, , h]) => y + h)) - top;
    const dx = width <= board.parentElement.clientWidth ? (board.clientWidth - width) / 2 - left : 0;
    const dy = height <= board.parentElement.clientHeight ? (board.clientHeight - height) / 2 - top : 0;
    for (const node of nodes.values()) {
      node.x += dx;
      node.y += dy;
      place(node);
    }
  }

  function setName(node) {
    const card = getCard(node.id);
    const handle = card.querySelector("[data-move]");
    handle.textContent = node.name;
    handle.setAttribute("aria-label", `Move or rename ${node.name}`);
    handle.classList.toggle("plc-identifier", node.renamed || isVariable(node.kind));
    handle.title = `${node.kind}: drag or use arrow keys to move; double-click or press F2 to rename`;
    card.querySelector("[data-remove]").setAttribute("aria-label", `Remove ${node.name}`);
    card.querySelector("output").setAttribute("aria-label", `${node.name} result`);
    pin(node.id, "[data-out]")?.setAttribute("aria-label", `${node.name} output`);
    const inputLabel = card.querySelector(".plc-visually-hidden");
    if (inputLabel) inputLabel.textContent = `${node.name} value`;
  }

  function beginRename(handle) {
    const id = Number(handle.closest("[data-node]").dataset.node);
    const node = nodes.get(id);
    editName(handle, node.name, (name) => {
      node.name = name;
      node.renamed = true;
      setName(node);
      for (const label of status.querySelectorAll(`[data-node-name="${id}"]`)) label.textContent = name;
      paint();
    });
  }

  function tell(...parts) {
    status.replaceChildren(...parts);
    status.dataset.error = "false";
  }

  function position(element, origin) {
    const box = element.getBoundingClientRect();
    return [(box.left + box.right) / 2 - origin.left, (box.top + box.bottom) / 2 - origin.top];
  }

  function drawWires() {
    if (!board.clientWidth) return;
    const origin = board.getBoundingClientRect();
    function line(from, to, value) {
      const [x1, y1] = from;
      const [x2, y2] = to;
      const bend = Math.max(22, Math.abs(x1 - x2) / 2);
      return `<path data-value="${value}" d="M${x1} ${y1} C${x1 + bend} ${y1} ${x2 - bend} ${y2} ${x2} ${y2}"/>`;
    }
    const paths = [];
    for (const node of nodes.values()) {
      node.inputs.forEach((source, index) => {
        if (source === null) return;
        paths.push(line(
          position(pin(source, "[data-out]"), origin),
          position(pin(node.id, `[data-in="${index}"]`), origin),
          reading(values.get(source)),
        ));
      });
    }
    if (drag?.wire && drag.moved) {
      paths.push(line(position(pin(drag.id, "[data-out]"), origin), [drag.x, drag.y], "pending"));
    }
    wires.innerHTML = paths.join("");
  }

  function paint() {
    for (const node of nodes.values()) {
      const card = getCard(node.id);
      const output = card.querySelector("output");
      const value = reading(values.get(node.id));
      output.textContent = value;
      output.dataset.value = value;
      card.querySelector("[data-out]")?.setAttribute("aria-pressed", String(selected === node.id));
      node.inputs.forEach((source, index) => {
        const port = pin(node.id, `[data-in="${index}"]`);
        port.dataset.connected = String(source !== null);
        port.setAttribute("aria-label", `${node.name} input ${portName(index)}, ${source === null ? "unconnected" : `from ${nodes.get(source).name}`}`);
      });
    }
    drawWires();
  }

  function render() {
    board.style.minHeight = `${Math.max(320, ...Array.from(nodes.values(), ({ y }) => y + 136))}px`;
    cards.innerHTML = Array.from(nodes.values(), (node) => `
      <div class="plc-node" data-node="${node.id}">
        <div class="plc-node-header">
          <button type="button" data-move aria-keyshortcuts="F2"></button>
          <button type="button" class="plc-remove" data-remove>×</button>
        </div>
        <div class="plc-node-ports">
          <div class="plc-node-inputs">
            ${node.inputs.map((_, i) => `<button type="button" class="plc-port" data-in="${i}">${portName(i)}</button>`).join("")}
            ${node.kind === "Input" ? `<label class="plc-bit-toggle"><input type="checkbox" data-value-toggle ${node.value ? "checked" : ""}><span class="plc-toggle-mark" aria-hidden="true"></span><span class="plc-visually-hidden"></span></label>` : ""}
          </div>
          <output class="plc-state">—</output>
          ${node.kind === "Output" ? "" : `<button type="button" class="plc-port" data-out aria-pressed="false">OUT</button>`}
        </div>
      </div>`).join("");
    for (const node of nodes.values()) {
      place(node);
      setName(node);
    }
    paint();
  }

  function invalidate(...parts) {
    values = new Map();
    tell(...parts);
    paint();
  }

  function connect(source, target, index) {
    const to = nodes.get(target);
    to.inputs[index] = source;
    selected = null;
    invalidate("Connected ", identifier(nodes.get(source)), " to ", identifier(to), ` ${portName(index)}. Press Cycle.`);
  }

  lab.querySelector("[data-add]").addEventListener("click", () => {
    const columns = [14, 175, 336];
    for (let y = 32; ; y += 143) {
      const x = columns.find((left) => !Array.from(nodes.values()).some((node) =>
        Math.abs(node.x - left) < 136 && Math.abs(node.y - y) < 132));
      if (x === undefined) continue;
      const id = add(lab.querySelector("[data-kind]").value, x, y);
      render();
      invalidate("Added ", identifier(nodes.get(id)), ".");
      pin(id, "[data-move]").focus();
      break;
    }
  });

  lab.querySelector("[data-cycle]").addEventListener("click", () => {
    try {
      values = evaluate(nodes);
      const outputs = Array.from(nodes.values()).filter(({ kind }) => kind === "Output");
      const summary = ["Cycle complete."];
      if (outputs.length) {
        for (const [index, node] of outputs.entries()) {
          summary.push(index ? " · " : " ", identifier(node), `: ${reading(values.get(node.id))}`);
        }
        summary.push(".");
      } else {
        summary.push(" No output nodes.");
      }
      if (Array.from(values.values()).includes(null)) summary.push(" Unwired inputs leave dependent values blank.");
      tell(...summary);
    } catch (error) {
      values = new Map();
      if (error instanceof FeedbackLoop) {
        tell("Feedback loop at ", identifier(error.node), ". Remove a wire before cycling.");
      } else {
        tell(error.message);
      }
      status.dataset.error = "true";
    }
    paint();
  });

  board.addEventListener("change", (event) => {
    if (!event.target.matches("[data-value-toggle]")) return;
    const id = Number(event.target.closest("[data-node]").dataset.node);
    nodes.get(id).value = event.target.checked;
    tell("Input changed. Press Cycle to update the result.");
  });

  board.addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    if (button === draggedHandle && event.detail > 0) {
      return;
    }
    const id = Number(button.closest("[data-node]").dataset.node);
    const node = nodes.get(id);
    if (button.matches("[data-out]")) {
      selected = selected === id ? null : id;
      if (selected === null) tell("Connection canceled.");
      else tell("Selected ", identifier(node), " output. Select an input.");
      paint();
    } else if (button.matches("[data-in]")) {
      const index = Number(button.dataset.in);
      if (selected !== null) connect(selected, id, index);
      else if (node.inputs[index] !== null) {
        node.inputs[index] = null;
        invalidate("Disconnected ", identifier(node), ` ${portName(index)}. Press Cycle.`);
      } else {
        tell("Select an OUT port first.");
      }
    } else if (button.matches("[data-remove]")) {
      nodes.delete(id);
      for (const other of nodes.values()) {
        other.inputs = other.inputs.map((source) => source === id ? null : source);
      }
      if (selected === id) selected = null;
      render();
      invalidate("Removed ", identifier(node), " and its wires.");
      lab.querySelector("[data-add]").focus();
    }
  });

  board.addEventListener("dblclick", (event) => {
    const handle = event.target.closest("[data-move]");
    if (handle && handle !== draggedHandle && !drag) beginRename(handle);
  });

  function move(id, x, y) {
    const node = nodes.get(id);
    const card = getCard(id);
    node.x = Math.max(0, Math.min(board.clientWidth - card.offsetWidth, x));
    node.y = Math.max(0, Math.min(board.clientHeight - card.offsetHeight, y));
    place(node);
    drawWires();
  }

  board.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && selected !== null) {
      selected = null;
      tell("Connection canceled.");
      paint();
    }
    if (!event.target.matches("[data-move]")) return;
    if (event.key === "F2") {
      event.preventDefault();
      beginRename(event.target);
      return;
    }
    const delta = { ArrowLeft: [-12, 0], ArrowRight: [12, 0], ArrowUp: [0, -12], ArrowDown: [0, 12] }[event.key];
    if (!delta) return;
    event.preventDefault();
    const id = Number(event.target.closest("[data-node]").dataset.node);
    const { x, y } = nodes.get(id);
    move(id, x + delta[0], y + delta[1]);
    event.target.scrollIntoView({ block: "nearest", inline: "nearest" });
  });

  board.addEventListener("pointerdown", (event) => {
    draggedHandle = null;
    const handle = event.target.closest("[data-move], [data-out]");
    if (!handle || !event.isPrimary || event.button !== 0) return;
    const id = Number(handle.closest("[data-node]").dataset.node);
    const { x, y } = nodes.get(id);
    drag = { id, handle, wire: handle.matches("[data-out]"), x, y, startX: event.clientX, startY: event.clientY, moved: false };
    handle.setPointerCapture(event.pointerId);
  });

  board.addEventListener("pointermove", (event) => {
    if (!drag || !event.isPrimary) return;
    const dx = event.clientX - drag.startX;
    const dy = event.clientY - drag.startY;
    if (!drag.moved && Math.hypot(dx, dy) < 4) return;
    drag.moved = true;
    if (drag.wire) {
      const origin = board.getBoundingClientRect();
      drag.x = event.clientX - origin.left;
      drag.y = event.clientY - origin.top;
      drawWires();
    } else {
      move(drag.id, drag.x + dx, drag.y + dy);
    }
  });

  function endDrag(event) {
    if (!drag || !event.isPrimary) return;
    const { id, handle, wire, moved } = drag;
    drag = null;
    if (!moved) return;
    // A captured drag may generate a click on its starting button, not the drop target.
    draggedHandle = event.type === "pointerup" ? handle : null;
    const target = event.type === "pointerup"
      ? document.elementFromPoint(event.clientX, event.clientY)?.closest("[data-in]")
      : null;
    if (wire && target && board.contains(target)) {
      connect(id, Number(target.closest("[data-node]").dataset.node), Number(target.dataset.in));
    } else {
      drawWires();
    }
  }
  board.addEventListener("pointerup", endDrag);
  board.addEventListener("pointercancel", endDrag);
  render();
  new ResizeObserver(() => {
    centerInitialGraph();
    drawWires();
  }).observe(board);
}
