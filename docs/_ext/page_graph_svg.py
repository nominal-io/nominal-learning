"""Draws the guide maps of page_graph.py as SVG mind maps, in the manner of the HyperPhysics concept maps.

Every concept is an ellipse with its title in italic, and thin straight lines join an ellipse to its children. There
are four kinds of view, each a page of its own:

- the hub: "Learning" in the middle, with one ellipse for each category around it;
- a category's map: the category at the top, its guides as a tree below it;
- a series' map: the series at the top, its parts in order along a winding path;
- the index: every guide and glossary term in alphabetical order, with a link for each letter.

Guides that don't exist yet (placeholders from `_data/graph-stubs.yml`) are dashed ellipses with a "planned" tag,
and aren't linked.

The layout is computed here, at build time, and is deterministic, with no force simulation: the tree is laid
out in rows, each ellipse centred over its children, and ellipses that still touch are pushed apart. The SVG
has no colors of its own: _static/page-graph.css colors it with the theme's variables, so it follows the
light and dark toggle.
"""

import math
from html import escape

from docutils import nodes as docutils_nodes

SIZE, LINE_H = 17, 20  # type size and line height of an ellipse's title, in the SVG's units
ROOT_SIZE = 26
GAP = 26  # least space between two ellipses on a row
ROW = 112  # distance between rows of a tree
ROOT_CAP, CAP = 3, 2  # most children of the root, and of any other ellipse
MARGIN = 30
MIN_W, MIN_H = 900, 460
FONT = "Arial, Helvetica, sans-serif"
_NARROW = set("iljtfI.,:;'|! ()[]/-")
_WIDE = set("mwMW")


def text_width(text, size, bold=False):
    """A close upper estimate of a text's width in px, for fitting labels without measuring a font."""
    total = 0.0
    for ch in text:
        if ch in _NARROW:
            total += 0.30
        elif ch in _WIDE:
            total += 0.86
        elif ch.isupper():
            total += 0.68
        else:
            total += 0.56
    return total * size * (1.07 if bold else 1.0) + 1


def wrap(text, size, width, bold=False, lines=2):
    """The text split into at most `lines` lines that fit `width`, ending in an ellipsis if it doesn't all fit."""
    out, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if text_width(trial, size, bold) <= width or not line:
            line = trial
        else:
            out.append(line)
            line = word
    out.append(line)
    if len(out) > lines:
        out = out[:lines]
        last = out[-1]
        while last and text_width(last + "…", size, bold) > width:
            last = last[:-1].rstrip()
        out[-1] = last + "…"
    while text_width(out[-1], size, bold) > width and len(out[-1]) > 1:  # one long word
        out[-1] = out[-1][:-2] + "…"
    return out


def slug(name):
    return docutils_nodes.make_id(name)


class Ellipse:
    """One concept: its lines of text, size and place, and where it links (nothing, for a placeholder)."""

    def __init__(self, ident, label, href=None, planned=False, size=SIZE, bold=False, width=190, lines=3):
        self.ident, self.label, self.href, self.planned = ident, label, href, planned
        self.size, self.bold = size, bold
        self.lines = wrap(label, size, width, bold, lines)
        half_h = len(self.lines) * size * 1.18 / 2
        half_w = max(text_width(line, size, bold) for line in self.lines) / 2
        self.ry = half_h + size * 0.85
        self.rx = half_w / math.sqrt(1 - (half_h / self.ry) ** 2) + 6
        self.x = self.y = 0.0
        self.root = False

    def overlaps(self, other, gap):
        dx = (self.x - other.x) / (self.rx + other.rx + gap)
        dy = (self.y - other.y) / (self.ry + other.ry + gap)
        return dx * dx + dy * dy < 1

    def hits(self, x, y, margin=4):
        return ((x - self.x) / (self.rx + margin)) ** 2 + ((y - self.y) / (self.ry + margin)) ** 2 < 1


def _tidy(root, children):
    """Place a tree in rows: each ellipse centred over its children, siblings side by side, leaves apart."""
    span = {}

    def measure(e):
        kids = children.get(e.ident, [])
        own = e.rx * 2 + GAP
        span[e.ident] = max(own, sum(measure(k) for k in kids))
        return span[e.ident]

    stagger = [0, 18, -6, 12, 4]

    def place(e, left, depth, index):
        kids = children.get(e.ident, [])
        total = sum(span[k.ident] for k in kids)
        start = left + (span[e.ident] - total) / 2
        centres = []
        for i, kid in enumerate(kids):
            place(kid, start, depth + 1, i)
            start += span[kid.ident]
            centres.append(kid.x)
        e.x = (centres[0] + centres[-1]) / 2 if centres else left + span[e.ident] / 2
        e.y = root.ry + 14 + depth * ROW + (stagger[index % len(stagger)] if depth else 0)

    measure(root)
    place(root, 0, 0, 0)


def _separate(ells, gap=8):
    """Push ellipses that still touch apart, the one lower on the map moving down."""
    for _ in range(40):
        moved = False
        for i, a in enumerate(ells):
            for b in ells[i + 1 :]:
                if a.overlaps(b, gap):
                    upper, lower = (a, b) if a.y <= b.y else (b, a)
                    dx = (lower.x - upper.x) / (upper.rx + lower.rx + gap)
                    need = math.sqrt(max(0.0, 1 - dx * dx)) * (upper.ry + lower.ry + gap)
                    lower.y = upper.y + need + 1
                    moved = True
        if not moved:
            break


def _render(ells, lines, label, extra=()):
    """The SVG of a map: lines first, so they run behind the ellipses. `lines` is (a, b, kind) triples."""
    left = min(e.x - e.rx for e in ells) - MARGIN
    right = max(e.x + e.rx for e in ells) + MARGIN
    top = min(e.y - e.ry for e in ells) - MARGIN
    bottom = max(e.y + e.ry for e in ells) + MARGIN
    width, height = max(right - left, MIN_W), max(bottom - top, MIN_H)
    left -= (width - (right - left)) / 2
    top -= (height - (bottom - top)) / 2
    out = [f'<rect class="pg-bg" x="{left:.1f}" y="{top:.1f}" width="{width:.1f}" height="{height:.1f}" rx="10"/>']
    for a, b, kind in lines:
        cls = {"planned": "pg-line pg-dash", "cross": "pg-line pg-cross"}.get(kind, "pg-line")
        out.append(f'<line class="{cls}" x1="{a.x:.1f}" y1="{a.y:.1f}" x2="{b.x:.1f}" y2="{b.y:.1f}"/>')
    for e in ells:
        out.append(_ellipse(e))
    out.extend(extra)
    return (
        f'<svg class="pg-svg" xmlns="http://www.w3.org/2000/svg" viewBox="{left:.1f} {top:.1f} {width:.1f} {height:.1f}" '
        f'font-family="{FONT}" role="group" aria-label="{escape(label)}">{"".join(out)}</svg>'
    )


def _ellipse(e):
    cls = "pg-ell" + (" pg-root" if e.root else "") + (" pg-planned" if e.planned else "")
    shape = f'<ellipse cx="{e.x:.1f}" cy="{e.y:.1f}" rx="{e.rx:.1f}" ry="{e.ry:.1f}"/>'
    first = e.y - (len(e.lines) - 1) * LINE_H / 2 * (e.size / SIZE) + e.size * 0.34
    step = LINE_H * e.size / SIZE
    text = "".join(
        f'<text x="{e.x:.1f}" y="{first + i * step:.1f}" font-size="{e.size}" text-anchor="middle">{escape(line)}</text>'
        for i, line in enumerate(e.lines)
    )
    tag = ""
    if e.planned:
        tag = f'<text class="pg-tag" x="{e.x + e.rx * 0.6:.1f}" y="{e.y - e.ry - 4:.1f}" font-size="11">planned</text>'
    title = f"<title>{escape(e.label)}{' (planned)' if e.planned else ''}</title>"
    body = f'<g class="{cls}">{title}{shape}{text}{tag}</g>'
    if e.href:
        return f'<a href="{escape(e.href)}" aria-label="{escape(e.label)}">{body}</a>'
    return f'<g role="group" aria-label="{escape(e.label)}, planned">{body}</g>'


class Maps:
    def __init__(self, data, uri, names):
        """`uri` turns a docname into a URL from this page; `names` is page_graph.view_names()."""
        self.data = data
        self.uri = uri
        self.names = names
        self.byid = {n["id"]: n for n in data["nodes"]}
        self.cats = data["categories"]
        self.links = {}  # page -> pages it links to or is linked from, and planned guides it connects to
        for e in data["edges"]:
            s, t = e["source"], e["target"]
            if e["kind"] in ("link", "planned", "series") and self.byid[s]["kind"] in ("page", "stub"):
                if self.byid[t]["kind"] in ("page", "stub"):
                    self.links.setdefault(s, set()).add(t)
                    self.links.setdefault(t, set()).add(s)

    # ---- the hub ----

    def hub(self):
        root = Ellipse("root", "Learning", self.uri(self.names["home"]), size=36, bold=True, width=400)
        root.root = True
        root.x, root.y = 480, 320
        ells, lines = [root], []
        count = len(self.cats)
        radius_x, radius_y = 372, 236
        for i, cat in enumerate(self.cats):
            angle = math.radians(-90 + 360 * i / count + (7 if i % 2 else -5))
            scale = 1.0 if i % 2 == 0 else 0.86
            e = Ellipse(slug(cat), cat, self.uri(self.names["category"][cat]), size=21, width=190, lines=2)
            e.x = root.x + radius_x * scale * math.cos(angle)
            e.y = root.y + radius_y * scale * math.sin(angle)
            ells.append(e)
            lines.append((root, e, "tree"))
        _separate(ells[1:], 12)
        return _render(ells, lines, "Categories of guides: pick one")

    # ---- a category ----

    def _members(self, cat):
        nodes = [n for n in self.data["nodes"] if n["category"] == cat and n["kind"] in ("page", "stub")]
        return sorted(nodes, key=lambda n: n["order"])

    def category(self, cat):
        root = Ellipse("root", cat, size=ROOT_SIZE, bold=True, width=300, lines=2)
        root.root = True
        members = self._members(cat)
        ells = {}
        affinity = {}  # ellipse id -> ids of the other ellipses it links to
        series_of = {}
        for n in members:
            if n["kind"] == "stub" and n.get("series"):
                series_of[n["id"]] = f"series-{slug(n['series'])}"
        for n in members:
            if n["id"] in series_of:
                sid = series_of[n["id"]]
                if sid not in ells:
                    name = n["series"]
                    ells[sid] = Ellipse(sid, name, self.uri(self.names["series"][name]), planned=True, width=168)
                    affinity[sid] = set()
                for other in self.links.get(n["id"], ()):
                    if other not in series_of:
                        affinity[sid].add(other)
            elif n["kind"] == "stub":
                ells[n["id"]] = Ellipse(n["id"], n["title"], planned=True)
                affinity[n["id"]] = set(self.links.get(n["id"], ()))
            else:
                ells[n["id"]] = Ellipse(n["id"], n["title"], n["url"])
                affinity[n["id"]] = set(self.links.get(n["id"], ()))
        if cat == self.names["reference"]:
            index = Ellipse("a-z", "Index of guides and terms", self.uri(self.names["index_page"]))
            ells["a-z"] = index
            affinity["a-z"] = set()
        order = list(ells)

        # attach each ellipse to the tree: the first few to the root, then to a linked ellipse, or any with room
        children = {"root": []}
        depth = {"root": 0}
        parent = {}
        placed = ["root"]
        for ident in order:
            room = [p for p in placed if len(children.get(p, [])) < (ROOT_CAP if p == "root" else CAP)]
            linked = [p for p in room if p in affinity[ident] or ident in affinity.get(p, ())]
            loose = not affinity[ident] and not any(ident in affinity.get(p, ()) for p in placed)
            if len(children["root"]) < ROOT_CAP or (loose and len(children["root"]) < ROOT_CAP + 2):
                choice = "root"
            elif linked:
                choice = min(linked, key=lambda p: (depth[p], placed.index(p)))
            else:
                choice = min(room, key=lambda p: (depth[p], placed.index(p)))
            children.setdefault(choice, []).append(ells[ident])
            parent[ident] = choice
            depth[ident] = depth[choice] + 1
            placed.append(ident)
        root_ellipse = root
        everyone = {"root": root_ellipse, **ells}
        _tidy(root_ellipse, {k: v for k, v in children.items()})
        all_ells = list(everyone.values())
        _separate(all_ells)
        lines = [(everyone[parent[i]], everyone[i], "planned" if ells[i].planned else "tree") for i in order]
        lines += self._cross(everyone, parent, affinity, order)
        return _render(all_ells, lines, f"Map of {cat}"), any(e.planned for e in ells.values())

    def _cross(self, everyone, parent, affinity, order):
        """A few more lines, between linked guides that aren't parent and child, where nothing is in the way."""
        picks = []
        for i in order:
            for j in affinity[i]:
                a, b = everyone[i], everyone.get(j)
                if b is None or a.planned or b.planned or parent.get(i) == j or parent.get(j) == i or i >= j:
                    continue
                picks.append((math.hypot(a.x - b.x, a.y - b.y), a, b))
        out = []
        for _dist, a, b in sorted(picks, key=lambda p: (p[0], p[1].ident, p[2].ident)):
            if len(out) >= max(2, len(order) // 4):
                break
            clear = all(
                not any(
                    c.hits(a.x + (b.x - a.x) * t / 30, a.y + (b.y - a.y) * t / 30)
                    for c in everyone.values()
                    if c is not a and c is not b
                )
                for t in range(1, 30)
            )
            if clear:
                out.append((a, b, "cross"))
        return out

    # ---- a series ----

    def series(self, name):
        parts = sorted((n for n in self.data["nodes"] if n.get("series") == name), key=lambda n: n["order"])
        root = Ellipse("root", name, size=ROOT_SIZE, bold=True, width=300, lines=2)
        root.root = True
        root.x, root.y = 450, root.ry + 20
        ells, lines = [root], []
        per_row, xs = 3, [170, 450, 730]
        previous = root
        for i, n in enumerate(parts):
            e = Ellipse(n["id"], f"{i + 1}. {n['title']}", n.get("url"), planned=n["kind"] == "stub", width=190)
            row, col = divmod(i, per_row)
            if row % 2:
                col = per_row - 1 - col
            e.x = xs[col]
            e.y = 190 + row * 118 + (14 if col == 1 else 0)
            ells.append(e)
            lines.append((previous, e, "planned" if e.planned else "tree"))
            previous = e
        _separate(ells[1:])
        return _render(ells, lines, f"Parts of {name}, in order")

    # ---- the index ----

    def index(self):
        entries = []
        for n in self.data["nodes"]:
            if n["kind"] == "page" and n["category"] not in ("Reference",) or n["kind"] == "term":
                entries.append((n["title"], n["url"], "glossary" if n["kind"] == "term" else n["category"]))
        letters = {}
        for title, url, note in sorted(entries, key=lambda e: e[0].lower()):
            first = title.lstrip("0123456789. ")[:1].upper()
            letters.setdefault(first if first.isalpha() else "#", []).append((title, url, note))
        bar = " ".join(f'<a href="#letter-{k.lower() if k != "#" else "num"}">{k}</a>' for k in letters)
        body = "".join(
            f'<h2 id="letter-{k.lower() if k != "#" else "num"}">{k}</h2><ul>'
            + "".join(
                f'<li><a href="{escape(u)}">{escape(t)}</a> <span class="pg-note">{escape(n)}</span></li>'
                for t, u, n in items
            )
            + "</ul>"
            for k, items in letters.items()
        )
        return f'<p class="pg-letters">{bar}</p><div class="pg-az">{body}</div>'


def _nav(maps, view):
    """The links beside a map: back to the hub, up one level, the index, and the reference."""
    names = maps.names
    items = []
    if view != "hub":
        items.append(("Learning", names["hub"]))
    if view.startswith("series:"):
        cat = maps.byid[next(n["id"] for n in maps.data["nodes"] if n.get("series") == view[7:])]["category"]
        items.append((f"Back to {cat}", names["category"][cat]))
    if view != "index":
        items.append(("Index", names["index_page"]))
    items.append(("Reference", names["glossary"]))
    links = "".join(f'<li><a href="{escape(maps.uri(doc))}">{escape(text)}</a></li>' for text, doc in items)
    return f'<nav class="pg-nav" aria-label="Guide map"><ul>{links}</ul></nav>'


def _list(maps, cat):
    items = "".join(
        f'<li><a href="{escape(n["url"])}">{escape(n["title"])}</a></li>'
        if n["kind"] == "page"
        else f"<li>{escape(n['title'])} (planned)</li>"
        for n in maps._members(cat)
    )
    return f'<details class="pg-list"><summary>List of pages</summary><ul>{items}</ul></details>'


def render_view(data, view, uri, names):
    """The HTML of one view: "hub", "cat:<category>", "series:<name>" or "index"."""
    maps = Maps(data, uri, names)
    caption = ""
    if view == "hub":
        svg = maps.hub()
        extra = ""
    elif view == "index":
        return f'<div class="page-graph">{_nav(maps, view)}{maps.index()}</div>'
    elif view.startswith("cat:"):
        svg, planned = maps.category(view[4:])
        extra = _list(maps, view[4:])
        caption = "Dashed ellipses are planned, not written yet." if planned else ""
    else:
        svg = maps.series(view[7:])
        extra = ""
        caption = "Dashed ellipses are planned, not written yet." if "pg-planned" in svg else ""
    note = f'<p class="pg-caption">{caption}</p>' if caption else ""
    return f'<div class="page-graph">{_nav(maps, view)}{svg}{note}{extra}</div>'
