// The guide graph (reference/graph.md, data from _ext/page_graph.py). It draws one topic and what it links to,
// not the whole site: the centre, its neighbours on a ring, and with two hops their neighbours on an outer ring.
// Clicking a node, or its button in the list beside the picture, makes it the centre. The list holds every
// connection as plain links, so the graph can be used without seeing or pointing at it.
const root = document.querySelector(".page-graph");
if (root) {
  const data = JSON.parse(root.querySelector(".page-graph-data").textContent);
  const byId = new Map(data.nodes.map((n) => [n.id, n]));
  const SVG = "http://www.w3.org/2000/svg";
  const MAX_RING = 36; // nodes drawn on a ring; the list still has all of them
  const kindLabel = { page: "Guide", listing: "Category page", term: "Glossary term" };

  const categories = [...new Set(data.nodes.filter((n) => n.kind !== "term").map((n) => n.category))];
  const colorOf = (n) => (n.kind === "term" ? "term" : categories.indexOf(n.category) % 10);

  // undirected adjacency, with each edge's direction and kind kept for the list
  const edges = data.edges.map((e) => ({ ...e }));
  const adj = new Map(data.nodes.map((n) => [n.id, []]));
  for (const e of edges) {
    adj.get(e.source).push({ id: e.target, edge: e, out: true });
    adj.get(e.target).push({ id: e.source, edge: e, out: false });
  }

  const state = { center: null, hops: 1, terms: true, listing: false, hidden: new Set() };

  const el = (tag, attrs = {}, ...kids) => {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) node[k] = v;
    node.append(...kids);
    return node;
  };

  // ---- controls ----
  const search = el("input", { type: "text", id: "pg-search", autocomplete: "off", placeholder: "Start from a topic" });
  search.setAttribute("list", "pg-topics");
  const topics = el("datalist", { id: "pg-topics" });
  for (const n of [...data.nodes].sort((a, b) => a.title.localeCompare(b.title)))
    topics.append(el("option", { value: n.title }));
  const hops = el("select", { id: "pg-hops" }, el("option", { value: "1", textContent: "1 link away" }), el("option", { value: "2", textContent: "2 links away" }));
  const toggle = (id, label, key, checked) => {
    const box = el("input", { type: "checkbox", id, checked });
    box.addEventListener("change", () => ((state[key] = box.checked), render()));
    return el("label", { htmlFor: id }, box, " " + label);
  };
  const filters = el("fieldset", { className: "pg-filters" }, el("legend", { textContent: "Show categories" }));
  categories.forEach((c, i) => {
    const box = el("input", { type: "checkbox", checked: true });
    box.addEventListener("change", () => {
      box.checked ? state.hidden.delete(c) : state.hidden.add(c);
      render();
    });
    filters.append(el("label", { className: "pg-chip" }, box, el("span", { className: `pg-swatch pg-c${i % 10}` }), " " + c));
  });
  const controls = el(
    "div",
    { className: "pg-controls" },
    el("label", { htmlFor: "pg-search", textContent: "Topic" }), search, topics,
    el("label", { htmlFor: "pg-hops", textContent: "Show" }), hops,
    toggle("pg-terms", "Glossary terms", "terms", true),
    toggle("pg-listing", "Links from category pages", "listing", false),
  );

  const svg = document.createElementNS(SVG, "svg");
  svg.setAttribute("class", "pg-svg");
  svg.setAttribute("viewBox", "-380 -300 760 600");
  svg.setAttribute("role", "group");
  const status = el("p", { className: "pg-status" });
  status.setAttribute("role", "status");
  const side = el("div", { className: "pg-side" });
  root.querySelector(".page-graph-nojs").remove();
  root.append(controls, filters, status, el("div", { className: "pg-body" }, svg, side));

  const visible = (n) => (n.kind === "term" ? state.terms : !state.hidden.has(n.category) || n.id === state.center);
  const usable = (link) => {
    const n = byId.get(link.id);
    return visible(n) && (state.listing || link.edge.kind !== "listing");
  };
  const degree = (id) => adj.get(id).filter(usable).length;

  function neighbours(id) {
    return adj.get(id).filter(usable);
  }

  function rings() {
    const seen = new Map([[state.center, 0]]);
    const parent = new Map();
    let frontier = [state.center];
    for (let depth = 1; depth <= state.hops; depth++) {
      const next = [];
      for (const id of frontier)
        for (const link of neighbours(id))
          if (!seen.has(link.id)) {
            seen.set(link.id, depth);
            parent.set(link.id, id);
            next.push(link.id);
          }
      frontier = next;
    }
    return { seen, parent };
  }

  const cmp = (a, b) => byId.get(a).category.localeCompare(byId.get(b).category) || byId.get(a).title.localeCompare(byId.get(b).title);

  function render() {
    const { seen, parent } = rings();
    const shown = new Map();
    let omitted = 0;
    const angles = new Map([[state.center, 0]]);
    shown.set(state.center, [0, 0]);
    for (let depth = 1; depth <= state.hops; depth++) {
      let ids = [...seen].filter(([, d]) => d === depth).map(([id]) => id);
      ids.sort((a, b) => degree(b) - degree(a));
      const total = ids.length;
      ids = ids.filter((id) => depth === 1 || shown.has(parent.get(id))).slice(0, MAX_RING);
      omitted += total - ids.length;
      // a ring's order follows the parents' angles, then category, so related nodes sit together
      ids.sort((a, b) => (depth > 1 ? angles.get(parent.get(a)) - angles.get(parent.get(b)) : 0) || cmp(a, b));
      const radius = depth === 1 ? 150 : 255;
      ids.forEach((id, i) => {
        const angle = (2 * Math.PI * i) / ids.length - Math.PI / 2;
        angles.set(id, angle);
        shown.set(id, [radius * Math.cos(angle) * 1.25, radius * Math.sin(angle)]);
      });
    }

    svg.replaceChildren();
    const center = byId.get(state.center);
    svg.setAttribute("aria-label", `Graph of ${center.title} and what it links to`);
    const drawnEdges = edges.filter(
      (e) => shown.has(e.source) && shown.has(e.target) && usable({ id: e.target, edge: e }) && usable({ id: e.source, edge: e }),
    );
    for (const e of drawnEdges) {
      const [x1, y1] = shown.get(e.source);
      const [x2, y2] = shown.get(e.target);
      const touches = e.source === state.center || e.target === state.center;
      const line = document.createElementNS(SVG, "line");
      line.setAttribute("x1", x1); line.setAttribute("y1", y1); line.setAttribute("x2", x2); line.setAttribute("y2", y2);
      line.setAttribute("class", `pg-edge pg-${e.kind}${touches ? " pg-near" : ""}`);
      svg.append(line);
    }
    for (const [id, [x, y]] of shown) {
      const n = byId.get(id);
      const g = document.createElementNS(SVG, "g");
      g.setAttribute("class", `pg-node pg-c${colorOf(n)}${id === state.center ? " pg-center" : ""}`);
      g.setAttribute("transform", `translate(${x},${y})`);
      g.setAttribute("tabindex", "0");
      g.setAttribute("role", "button");
      g.setAttribute("aria-label", `${n.title}, ${kindLabel[n.kind].toLowerCase()}${id === state.center ? ", current topic" : ". Make this the topic"}`);
      const shape = document.createElementNS(SVG, n.kind === "term" ? "rect" : "circle");
      if (n.kind === "term") {
        for (const [k, v] of Object.entries({ x: -6, y: -6, width: 12, height: 12 })) shape.setAttribute(k, v);
      } else shape.setAttribute("r", id === state.center ? 11 : n.kind === "listing" ? 9 : 7);
      const title = document.createElementNS(SVG, "title");
      title.textContent = `${n.title} (${n.category})`;
      const label = document.createElementNS(SVG, "text");
      const right = x > 4;
      label.setAttribute("x", id === state.center ? 0 : right ? 11 : -11);
      label.setAttribute("y", id === state.center ? -17 : 4);
      label.setAttribute("text-anchor", id === state.center ? "middle" : right ? "start" : "end");
      label.textContent = n.title.length > 26 ? n.title.slice(0, 25) + "…" : n.title;
      g.append(shape, title, label);
      g.addEventListener("click", () => go(id));
      g.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter" || ev.key === " ") {
          ev.preventDefault();
          go(id);
        }
      });
      svg.append(g);
    }

    status.textContent =
      `${center.title}: ${shown.size - 1} connected ${shown.size === 2 ? "node" : "nodes"} shown` +
      (omitted ? `, ${omitted} more not drawn (see the list)` : "") + ".";
    renderList(seen);
    search.value = center.title;
    hops.value = String(state.hops);
  }

  const listItem = (link) => {
    const n = byId.get(link.id);
    const open = el("a", { href: n.url, textContent: n.title });
    const center = el("button", { type: "button", className: "pg-go", textContent: "Show" });
    center.setAttribute("aria-label", `Make ${n.title} the topic`);
    center.addEventListener("click", () => go(link.id, true));
    return el("li", {}, open, " ", el("span", { className: "pg-meta", textContent: n.kind === "term" ? "term" : n.category }), " ", center);
  };

  function renderList() {
    const n = byId.get(state.center);
    side.replaceChildren(
      el("h2", { textContent: n.title }),
      el("p", {}, el("span", { className: "pg-meta", textContent: `${kindLabel[n.kind]}${n.kind === "term" ? "" : ", " + n.category}. ` }), el("a", { href: n.url, textContent: n.kind === "term" ? "Open the entry" : "Open the page" })),
    );
    const gloss = (l) => l.edge.kind === "gloss";
    const groups = [
      ["Links to", (l) => l.out && !gloss(l)],
      ["Linked from", (l) => !l.out && !gloss(l)],
      ["Uses these terms", (l) => l.out && gloss(l)],
      ["Used in", (l) => !l.out && gloss(l)],
    ];
    const links = neighbours(state.center);
    for (const [heading, test] of groups) {
      const items = links.filter(test).sort((a, b) => cmp(a.id, b.id));
      if (items.length) side.append(el("h3", { textContent: `${heading} (${items.length})` }), el("ul", {}, ...items.map(listItem)));
    }
    if (!links.length) side.append(el("p", { textContent: "Nothing links to or from this page with the current filters." }));
  }

  function go(id, keepFocus) {
    state.center = id;
    history.replaceState(null, "", `#${encodeURIComponent(id)}`);
    render();
    if (!keepFocus) svg.querySelector(".pg-center")?.focus();
  }

  search.addEventListener("change", () => {
    const hit = data.nodes.find((n) => n.title.toLowerCase() === search.value.trim().toLowerCase());
    if (hit) go(hit.id, true);
  });
  hops.addEventListener("change", () => ((state.hops = Number(hops.value)), render()));

  const wanted = decodeURIComponent(location.hash.slice(1));
  // the start is the page with the most links of its own, so the first view is a busy one
  const start = byId.has(wanted)
    ? wanted
    : data.nodes.filter((n) => n.kind === "page").sort((a, b) => adj.get(b.id).length - adj.get(a.id).length)[0].id;
  state.center = start;
  render();
  window.addEventListener("hashchange", () => {
    const id = decodeURIComponent(location.hash.slice(1));
    if (byId.has(id) && id !== state.center) ((state.center = id), render());
  });
}
