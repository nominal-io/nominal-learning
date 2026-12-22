"""Draws the guide maps of page_graph.py as SVG mind maps, in the manner of the HyperPhysics concept maps.

Every concept is a shape with its title, and thin straight lines join a shape to its children. A shape that
leads to another map is an ellipse, and one that leads to a document (a guide or a glossary page) is a
rectangle. There are three kinds of view, each a page of its own:

- the hub: "Learning" in the middle, with one ellipse for each category around it;
- a category's map: the category at the top, its guides as a tree of rectangles below it, and an ellipse for
  each series;
- a series' map: the series at the top, its parts in order along a winding path.

The big ellipse at the top of a map links one level up, as in HyperPhysics: a series to its category, a
category to the hub, and the hub to the guides page. Guides that don't exist yet (placeholders from
`_data/graph-stubs.yml`) are dashed rectangles with muted text, and aren't linked.

The layout is computed here, at build time, and is deterministic, with no force simulation: the tree is laid
out in rows, each shape centred over its children, and shapes that still touch are pushed apart. The SVG has
no colors or font of its own: _static/page-graph.css colors it with the theme's variables, so it follows the
light and dark toggle, and the text takes the brand's monospace label font in small tracked capitals.
"""

import math
from html import escape

from docutils import nodes as docutils_nodes

SIZE, LINE_H = 13, 17  # type size and line height of a shape's title, in the SVG's units
ROOT_SIZE = 18
CHAR = 0.66  # width of a character in ems: the monospace font's 0.6, and 0.06 of letter-spacing
DOC_W = 148  # widest line of a document, in units: 17 characters
GAP = 26  # least space between two ellipses on a row
ROW = 112  # distance between rows of a tree
ROOT_CAP, CAP = 3, 2  # most children of the root, and of any other ellipse
MARGIN = 30
MIN_W, MIN_H = 900, 460


def text_width(text, size, bold=False):
    """A text's width in px in the monospace label font, whose characters are about 0.6 em wide. Bold is no wider."""
    return len(text) * size * CHAR + 1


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


class Shape:
    """One concept: an ellipse if it leads to another map, a rectangle if it leads to a document.

    `rx` and `ry` are half the width and height of the shape's bounds.
    """

    def __init__(
        self,
        ident,
        label,
        href=None,
        planned=False,
        size=SIZE,
        bold=False,
        width=DOC_W,
        lines=4,
        up=None,
        ellipse=False,
    ):
        self.ident, self.label, self.href, self.planned = ident, label, href, planned
        self.up = up  # the name of the map above, for a title ellipse that links up
        self.size, self.bold, self.ellipse = size, bold, ellipse
        self.lines = wrap(label.upper(), size, width, bold, lines)  # small tracked capitals, as on nominal.io
        half_h = len(self.lines) * size * 1.2 / 2
        half_w = max(text_width(line, size, bold) for line in self.lines) / 2
        if ellipse:
            self.ry = half_h + size * 0.9
            self.rx = half_w / math.sqrt(1 - (half_h / self.ry) ** 2) + 10
        else:
            self.ry = half_h + size * 0.6
            self.rx = half_w + size * 0.9
        self.x = self.y = 0.0
        self.root = False

    def overlaps(self, other, gap):
        if self.ellipse and other.ellipse:
            dx = (self.x - other.x) / (self.rx + other.rx + gap)
            dy = (self.y - other.y) / (self.ry + other.ry + gap)
            return dx * dx + dy * dy < 1
        return abs(self.x - other.x) < self.rx + other.rx + gap and abs(self.y - other.y) < self.ry + other.ry + gap

    def clearance(self, other, gap):
        """How far below `self` the centre of `other` must be for the two not to touch."""
        if self.ellipse and other.ellipse:
            dx = (other.x - self.x) / (self.rx + other.rx + gap)
            return math.sqrt(max(0.0, 1 - dx * dx)) * (self.ry + other.ry + gap)
        return self.ry + other.ry + gap

    def hits(self, x, y, margin=4):
        if self.ellipse:
            return ((x - self.x) / (self.rx + margin)) ** 2 + ((y - self.y) / (self.ry + margin)) ** 2 < 1
        return abs(x - self.x) < self.rx + margin and abs(y - self.y) < self.ry + margin

    def edge(self, x, y):
        """Where the line from this shape's centre towards (x, y) crosses the shape's outline."""
        dx, dy = x - self.x, y - self.y
        if not dx and not dy:
            return self.x, self.y
        if self.ellipse:
            t = 1 / math.sqrt((dx / self.rx) ** 2 + (dy / self.ry) ** 2)
        else:
            t = 1 / max(abs(dx) / self.rx, abs(dy) / self.ry)
        return self.x + dx * t, self.y + dy * t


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
                    lower.y = upper.y + upper.clearance(lower, gap) + 1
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
    out = [f'<rect class="pg-bg" x="{left:.1f}" y="{top:.1f}" width="{width:.1f}" height="{height:.1f}" rx="4"/>']
    for a, b, kind in lines:
        cls = {"planned": "pg-line pg-dash", "cross": "pg-line pg-cross"}.get(kind, "pg-line")
        (x1, y1), (x2, y2) = a.edge(b.x, b.y), b.edge(a.x, a.y)
        out.append(f'<line class="{cls}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
    for e in ells:
        out.append(_shape(e))
    out.extend(extra)
    return (
        f'<svg class="pg-svg" xmlns="http://www.w3.org/2000/svg" viewBox="{left:.1f} {top:.1f} {width:.1f} {height:.1f}" '
        f'role="group" aria-label="{escape(label)}">{"".join(out)}</svg>'
    )


def shape_id(e):
    """The id of a shape in the page, which the page's table of contents links to."""
    return f"pg-{slug(e.ident)}"


def _shape(e):
    cls = "pg-ell" + (" pg-root" if e.root else "") + (" pg-planned" if e.planned else "")
    if e.ellipse:
        shape = f'<ellipse class="pg-shape" cx="{e.x:.1f}" cy="{e.y:.1f}" rx="{e.rx:.1f}" ry="{e.ry:.1f}"/>'
    else:
        shape = (
            f'<rect class="pg-shape" x="{e.x - e.rx:.1f}" y="{e.y - e.ry:.1f}" width="{e.rx * 2:.1f}" '
            f'height="{e.ry * 2:.1f}" rx="3"/>'
        )
    first = e.y - (len(e.lines) - 1) * LINE_H / 2 * (e.size / SIZE) + e.size * 0.33
    step = LINE_H * e.size / SIZE
    text = "".join(
        f'<text x="{e.x:.1f}" y="{first + i * step:.1f}" font-size="{e.size}" text-anchor="middle">{escape(line)}</text>'
        for i, line in enumerate(e.lines)
    )
    title = f"<title>{escape(('Up to ' + e.up) if e.up else e.label)}{' (planned)' if e.planned else ''}</title>"
    body = f'<g class="{cls}">{title}{shape}{text}</g>'
    ident = f' id="{shape_id(e)}"' if not e.root else ""
    if e.href:
        label = f"Up to {e.up}" if e.up else e.label
        return f'<a{ident} href="{escape(e.href)}" aria-label="{escape(label)}">{body}</a>'
    return f'<g{ident} role="group" aria-label="{escape(e.label)}, planned">{body}</g>'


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
        root = Shape(
            "root",
            "Learning",
            self.uri(self.names["home"]),
            size=24,
            bold=True,
            width=400,
            lines=2,
            ellipse=True,
            up=self.byid[self.names["home"]]["title"],
        )
        root.root = True
        root.x, root.y = 480, 320
        ells, lines = [root], []
        count = len(self.cats)
        radius_x, radius_y = 372, 236
        for i, cat in enumerate(self.cats):
            angle = math.radians(-90 + 360 * i / count + (7 if i % 2 else -5))
            scale = 1.0 if i % 2 == 0 else 0.86
            e = Shape(slug(cat), cat, self.uri(self.names["category"][cat]), size=14, width=200, lines=3, ellipse=True)
            e.x = root.x + radius_x * scale * math.cos(angle)
            e.y = root.y + radius_y * scale * math.sin(angle)
            ells.append(e)
            lines.append((root, e, "tree"))
        _separate(ells[1:], 12)
        self.dests = ells[1:]
        return _render(ells, lines, "Categories of guides: pick one")

    # ---- a category ----

    def _members(self, cat):
        nodes = [n for n in self.data["nodes"] if n["category"] == cat and n["kind"] in ("page", "stub")]
        return sorted(nodes, key=lambda n: n["order"])

    def category(self, cat):
        root = Shape(
            "root",
            cat,
            self.uri(self.names["hub"]),
            size=ROOT_SIZE,
            bold=True,
            width=300,
            lines=2,
            up="Learning",
            ellipse=True,
        )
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
                    ells[sid] = Shape(
                        sid, name, self.uri(self.names["series"][name]), planned=True, width=190, lines=3, ellipse=True
                    )
                    affinity[sid] = set()
                for other in self.links.get(n["id"], ()):
                    if other not in series_of:
                        affinity[sid].add(other)
            elif n["kind"] == "stub":
                ells[n["id"]] = Shape(n["id"], n["title"], planned=True)
                affinity[n["id"]] = set(self.links.get(n["id"], ()))
            else:
                ells[n["id"]] = Shape(n["id"], n["title"], n["url"])
                affinity[n["id"]] = set(self.links.get(n["id"], ()))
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
        self.dests = list(ells.values())
        return _render(all_ells, lines, f"Map of {cat}")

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
        cat = parts[0]["category"]
        root = Shape(
            "root",
            name,
            self.uri(self.names["category"][cat]),
            size=ROOT_SIZE,
            bold=True,
            width=300,
            lines=2,
            up=cat,
            ellipse=True,
        )
        root.root = True
        root.x, root.y = 450, root.ry + 20
        ells, lines = [root], []
        per_row, xs = 3, [170, 450, 730]
        previous = root
        for i, n in enumerate(parts):
            e = Shape(n["id"], f"{i + 1}. {n['title']}", n.get("url"), planned=n["kind"] == "stub", width=DOC_W + 24)
            row, col = divmod(i, per_row)
            if row % 2:
                col = per_row - 1 - col
            e.x = xs[col]
            e.y = 190 + row * 118 + (14 if col == 1 else 0)
            ells.append(e)
            lines.append((previous, e, "planned" if e.planned else "tree"))
            previous = e
        _separate(ells[1:])
        self.dests = ells[1:]
        return _render(ells, lines, f"Parts of {name}, in order")


def _build(data, view, uri, names):
    maps = Maps(data, uri, names)
    if view == "hub":
        svg = maps.hub()
    elif view.startswith("cat:"):
        svg = maps.category(view[4:])
    else:
        svg = maps.series(view[7:])
    return maps.dests, svg


def destinations(data, view, names):
    """The (id, title) of each shape a view leads to, in map order, for the page's table of contents."""
    data = {**data, "nodes": [{"url": "", **n} for n in data["nodes"]]}
    dests, _svg = _build(data, view, lambda _doc: "", names)
    return [(shape_id(e), e.label + (" (planned)" if e.planned else "")) for e in dests]


def render_view(data, view, uri, names):
    """The HTML of one view: "hub", "cat:<category>" or "series:<name>".

    Each destination also has a heading that only screen readers see, so the page has a heading per destination.
    """
    dests, svg = _build(data, view, uri, names)
    headings = "".join(
        f'<h2 class="pg-sr">{f"""<a href="{escape(e.href)}">{escape(e.label)}</a>""" if e.href else escape(e.label) + " (planned)"}</h2>'
        for e in dests
    )
    return f'<div class="page-graph">{headings}{svg}</div>'
