// The concept maps on reference/graph.md: hovering or focusing a guide dims the rest of its map, leaving
// the guide, its links and the guides they lead to. The maps work without this script.
for (const svg of document.querySelectorAll(".page-graph .pg-svg")) {
  const guides = [...svg.querySelectorAll(".pg-n")];
  const edges = [...svg.querySelectorAll(".pg-e")];
  const show = (guide) => {
    const on = new Set([guide.id, ...guide.dataset.near.split(" ").filter(Boolean)]);
    svg.classList.add("pg-dim");
    for (const g of guides) g.classList.toggle("pg-on", on.has(g.id));
    for (const e of edges) e.classList.toggle("pg-on", e.dataset.ends.split(" ").includes(guide.id));
  };
  const clear = () => {
    svg.classList.remove("pg-dim");
    for (const el of [...guides, ...edges]) el.classList.remove("pg-on");
  };
  for (const guide of guides) {
    guide.addEventListener("mouseenter", () => show(guide));
    guide.addEventListener("mouseleave", clear);
    guide.addEventListener("focusin", () => show(guide));
    guide.addEventListener("focusout", clear);
  }
}
