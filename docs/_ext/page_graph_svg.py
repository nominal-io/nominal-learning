"""Draws the concept maps of page_graph.py as SVG: a hub of the categories, and a map of each category.

The layout is computed here, at build time, and is deterministic, with no force simulation:

- A category's guides are placed in columns. A guide goes one column right of the earliest-listed guide it
  links to (the order is the toctree's), so a column reads as "builds on the column before". A column
  of more than `ROWS` guides is split. Each column's rows are ordered by the average row of their links in
  the neighbouring columns, which keeps lines from crossing.
- Planned guides of one series are a column of their own, top to bottom, joined by arrows.
- Glossary terms are pills under the guides that use them (the ones that two or more pages use, at most
  three), and links to other categories are tabs on the top edge of the guide.

The SVG has a dark panel of its own, so it reads the same in light and dark site themes. Hover and focus
highlighting, and switching views, are in _static/page-graph.css and page-graph.js.
"""

from html import escape

from docutils import nodes as docutils_nodes

BOX_W, BOX_H = 222, 46
TAB_H, PILL_H, ROW_GAP = 17, 20, 14
COL_GAP, MARGIN, HEADER_H = 76, 32, 78
ROWS = 6  # most guides in a column
MIN_WIDTH = 940  # wide enough for the legend on one line
FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"

# One color per category, in the order of the toctrees. White text reads on every one (contrast 4.9 or more).
COLORS = ["#0e7490", "#1d4ed8", "#7e22ce", "#b45309", "#0f766e", "#be123c", "#4d7c0f", "#475569"]
INK = "#eef1ff"  # text on the panel
LINE = "#93a5ea"  # links between guides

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
    words, out, line = text.split(), [], ""
    for word in words:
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


def lighten(color, amount):
    r, g, b = (int(color[i : i + 2], 16) for i in (1, 3, 5))
    return "#{:02x}{:02x}{:02x}".format(*(round(c + (255 - c) * amount) for c in (r, g, b)))


def slug(name):
    return docutils_nodes.make_id(name)


def _t(x, y, content, size=13, weight=400, fill=INK, anchor="start", extra=""):
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
        f'text-anchor="{anchor}"{extra}>{escape(content)}</text>'
    )


def _link(url, label, inner, cls=""):
    cls = f' class="{cls}"' if cls else ""
    return f'<a href="{escape(url)}" aria-label="{escape(label)}"{cls}>{inner}</a>'


def _panel(width, height, ident):
    return (
        f'<rect width="{width}" height="{height}" rx="16" fill="url(#bg-{ident})"/>'
        f'<defs><radialGradient id="bg-{ident}" cx="50%" cy="45%" r="75%">'
        '<stop offset="0" stop-color="#1b2878"/><stop offset="1" stop-color="#080c2a"/></radialGradient></defs>'
    )


class Maps:
    def __init__(self, data, home_url):
        self.data = data
        self.home = home_url
        self.byid = {n["id"]: n for n in data["nodes"]}
        self.cats = [c["name"] for c in data["categories"]]
        self.quiet = set(data.get("quiet", []))
        self.short = {c["name"]: c["short"] for c in data["categories"]}
        self.color = {c: COLORS[i % len(COLORS)] for i, c in enumerate(self.cats)}
        self.usage = {}  # term -> number of pages that use it
        self.terms_of = {}  # page -> terms it uses
        self.links = {}  # page -> {page: kind}, over links between guides and planned guides
        for e in data["edges"]:
            s, t, kind = e["source"], e["target"], e["kind"]
            if kind == "gloss":
                self.usage[t] = self.usage.get(t, 0) + 1
                self.terms_of.setdefault(s, []).append(t)
            elif kind in ("link", "planned", "series") and self.byid[s]["kind"] in ("page", "stub"):
                if self.byid[t]["kind"] in ("page", "stub"):
                    self.links.setdefault(s, {})[t] = kind
                    self.links.setdefault(t, {})[s] = kind
                elif self.byid[t]["kind"] == "term" and kind == "planned":
                    self.terms_of.setdefault(s, []).append(t)

    # ---- the pieces of a map ----

    def pills(self, node):
        """The terms to hang under a guide: the planned guide's own, or the page's most used ones."""
        terms = sorted(
            set(self.terms_of.get(node["id"], [])), key=lambda t: (-self.usage.get(t, 0), self.byid[t]["title"])
        )
        if node["kind"] == "page":
            terms = [t for t in terms if self.usage[t] >= 2]
        chosen, used = [], 0
        for term in terms[:3]:
            label = self.byid[term]["title"]
            label = wrap(label, 11, 120, lines=1)[0] if text_width(label, 11) > 120 else label
            width = text_width(label, 11) + 16
            if used + width > BOX_W - 22:
                break
            chosen.append((term, label, width))
            used += width + 6
        return chosen

    def tabs(self, node):
        """Other categories this guide links to: the two it links to most, as (category, width)."""
        counts = {}
        for other in self.links.get(node["id"], {}):
            n = self.byid[other]
            if n["kind"] == "page" and n["category"] != node["category"] and n["category"] not in self.quiet:
                counts[n["category"]] = counts.get(n["category"], 0) + 1
        top = sorted(counts, key=lambda c: (-counts[c], self.cats.index(c)))[:2]
        return [(c, text_width("→ " + self.short[c], 10, True) + 14) for c in top]

    def category_nodes(self, cat):
        return sorted(
            (n for n in self.data["nodes"] if n["category"] == cat and n["kind"] in ("page", "stub")),
            key=lambda n: n["order"],
        )

    # ---- one category's map ----

    def layout(self, cat):
        """Items with their columns and positions: a dict per guide, and the width and height of the map."""
        nodes = self.category_nodes(cat)
        real = [n for n in nodes if n["kind"] == "page"]
        stubs = [n for n in nodes if n["kind"] == "stub"]
        index = {n["id"]: i for i, n in enumerate(real)}
        layer, parent = {}, {}
        for n in real:
            earlier = [o for o in self.links.get(n["id"], {}) if o in index and index[o] < index[n["id"]]]
            if earlier:
                parent[n["id"]] = min(earlier, key=lambda o: (layer[o], index[o]))
            layer[n["id"]] = min(layer[parent[n["id"]]] + 1 if earlier else 0, 3)
        self.parent = parent
        columns = []
        for depth in range(4):
            members = [n for n in real if layer[n["id"]] == depth]
            if not members:
                continue
            parts = -(-len(members) // ROWS)
            size = -(-len(members) // parts)
            columns += [members[i : i + size] for i in range(0, len(members), size)]
        columns = [[n["id"] for n in col] for col in columns]
        self._order_rows(columns)
        groups = [(None, col, False) for col in columns]
        series = {}
        for stub in stubs:
            series.setdefault(stub["series"], []).append(stub["id"])
        groups += [(name, ids, True) for name, ids in series.items() if name]
        if None in series:
            groups.append(("Planned guides", series[None], False))

        items = {}
        headers = any(g[0] for g in groups)
        top = HEADER_H + 12 + (14 if headers else 0)
        extra = 0
        for c, (name, ids, chain) in enumerate(groups):
            if name and (c == len(columns) or not groups[c - 1][0]):
                extra += 24  # a gap before the first planned column
            x = MARGIN + c * (BOX_W + COL_GAP) + extra
            y = top
            for nid in ids:
                node = self.byid[nid]
                tabs = self.tabs(node)
                pills = self.pills(node)
                pad = TAB_H if tabs else 0
                height = pad + BOX_H + (PILL_H + 5 if pills else 0)
                items[nid] = {
                    "node": node,
                    "x": x,
                    "y": y + pad,
                    "tabs": tabs,
                    "pills": pills,
                    "col": c,
                    "bottom": y + height,
                }
                y += height + (ROW_GAP + 14 if chain else ROW_GAP)
            if name:
                items.setdefault("_headers", []).append((x, top - 16, name, chain))
        content = MARGIN * 2 + len(groups) * BOX_W + (len(groups) - 1) * COL_GAP + extra
        bottom = max([i["bottom"] for k, i in items.items() if k != "_headers"] or [top])
        return items, groups, max(content, MIN_WIDTH), bottom, content

    def _order_rows(self, columns):
        """Reorder each column by the average position of its links in the other columns, a few sweeps."""
        where = {nid: (c, r) for c, col in enumerate(columns) for r, nid in enumerate(col)}

        def centre(nid, wanted):
            rows = []
            for other in self.links.get(nid, {}):
                if other in where and wanted(where[other][0], where[nid][0]):
                    c, r = where[other]
                    rows.append(r / max(1, len(columns[c]) - 1))
            return sum(rows) / len(rows) if rows else None

        for sweep in range(4):
            cols = range(1, len(columns)) if sweep % 2 == 0 else range(len(columns) - 2, -1, -1)
            for c in cols:
                before = {nid: r for r, nid in enumerate(columns[c])}
                wanted = (lambda oc, mc: oc < mc) if sweep % 2 == 0 else (lambda oc, mc: oc > mc)
                key = {
                    nid: (
                        centre(nid, wanted)
                        if centre(nid, wanted) is not None
                        else before[nid] / max(1, len(columns[c]) - 1)
                    )
                    for nid in columns[c]
                }
                columns[c].sort(key=lambda nid: (key[nid], before[nid]))
                for r, nid in enumerate(columns[c]):
                    where[nid] = (c, r)

    def category_svg(self, cat):
        items, groups, width, bottom, content = self.layout(cat)
        headers = items.pop("_headers", [])
        shift = (width - content) / 2
        ident = slug(cat)
        color, accent = self.color[cat], lighten(self.color[cat], 0.55)
        ids = {nid: f"{ident}-{i}" for i, nid in enumerate(items)}
        out = []

        # links between guides and from planned guides, and the arrows of a series
        drawn = []
        brackets = {}
        for nid, item in items.items():
            for other, kind in sorted(self.links.get(nid, {}).items()):
                if other not in items or (other, nid) in drawn or nid == other:
                    continue
                drawn.append((nid, other))
                a, b = item, items[other]
                if kind == "series":
                    first, second = (a, b) if a["y"] < b["y"] else (b, a)
                    x = first["x"] + shift + 14
                    y1 = first["y"] + BOX_H
                    y2 = second["y"] - 2
                    d = f"M{x:.1f},{y1 + (PILL_H + 5 if first['pills'] else 0):.1f} V{y2:.1f}"
                    out.append(
                        f'<path class="pg-e pg-series" data-ends="{ids[nid]} {ids[other]}" d="{d}" fill="none" stroke="{INK}" stroke-width="2.2" marker-end="url(#arrow-{ident})"/>'
                    )
                    continue
                primary = kind != "link" or self.parent.get(nid) == other or self.parent.get(other) == nid
                if a["col"] == b["col"]:
                    if not primary:
                        continue  # peers' other links show when a guide is hovered, not as clutter
                    left, right = sorted((a, b), key=lambda i: i["y"])
                    x = left["x"] + shift + BOX_W
                    n = brackets.get(a["col"], 0)
                    brackets[a["col"]] = n + 1
                    gx = x + 12 + 7 * (n % 4)
                    y1, y2 = left["y"] + BOX_H / 2, right["y"] + BOX_H / 2
                    d = f"M{x:.1f},{y1:.1f} H{gx:.1f} V{y2:.1f} H{x:.1f}"
                else:
                    left, right = sorted((a, b), key=lambda i: i["col"])
                    x1, y1 = left["x"] + shift + BOX_W, left["y"] + BOX_H / 2
                    x2, y2 = right["x"] + shift, right["y"] + BOX_H / 2
                    dx = max(30.0, (x2 - x1) / 2)
                    d = f"M{x1:.1f},{y1:.1f} C{x1 + dx:.1f},{y1:.1f} {x2 - dx:.1f},{y2:.1f} {x2:.1f},{y2:.1f}"
                dash = ' stroke-dasharray="5 4"' if kind == "planned" else ""
                look = 'stroke-opacity=".8" stroke-width="1.8"' if primary else 'stroke-opacity=".3" stroke-width="1.1"'
                out.append(
                    f'<path class="pg-e" data-ends="{ids[nid]} {ids[other]}" d="{d}" fill="none" stroke="{LINE}" {look}{dash}/>'
                )

        # guides
        for item in items.values():
            out.append(self._guide(item, shift, ids, items, color, accent, ident))
        for x, y, name, _chain in headers:
            out.append(_t(x + shift, y, name.upper(), 11, 700, accent, extra=' letter-spacing="1.2"'))

        # title, back link and counts
        pages = [i for i in items.values() if i["node"]["kind"] == "page"]
        planned = len(items) - len(pages)
        sub = f"{len(pages)} {'page' if len(pages) == 1 else 'pages'}" + (f", {planned} planned" if planned else "")
        listing = next(
            (n for n in self.data["nodes"] if n["category"] == cat and n["kind"] == "listing" and "url" in n), None
        )
        head = [
            _link(
                "#hub",
                "Back to all categories",
                f'<rect x="{MARGIN}" y="20" width="132" height="24" rx="12" fill="none" stroke="{accent}" stroke-width="1.5"/>'
                + _t(MARGIN + 66, 36.5, "← All categories", 12, 600, INK, "middle"),
                "pg-btn",
            ),
            _t(MARGIN, 70, cat, 24, 700, INK),
        ]
        x = MARGIN + text_width(cat, 24, True) + 18
        head.append(_t(x, 70, sub, 13, 400, accent))
        if listing:
            bx = x + text_width(sub, 13) + 16
            head.append(
                _link(
                    listing["url"],
                    f"{cat}: overview page",
                    f'<rect x="{bx:.1f}" y="52" width="104" height="24" rx="12" fill="{color}" stroke="{accent}" stroke-width="1.5"/>'
                    + _t(bx + 52, 68.5, "Overview →", 12, 600, "#ffffff", "middle"),
                    "pg-btn",
                )
            )

        has = {
            "stub": planned > 0,
            "arrow": any(k == "series" for i in items for k in self.links.get(i, {}).values()),
            "tab": any(i["tabs"] for i in items.values()),
        }
        legend, lh = self._legend(width, bottom + 26, color, accent, ident, has)
        height = bottom + 26 + lh + 10
        defs = (
            f'<defs><marker id="arrow-{ident}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="10" markerHeight="10" markerUnits="userSpaceOnUse" orient="auto">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>'
            f'<pattern id="hatch-{ident}" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="8" height="8" fill="#10194a"/><rect width="2.5" height="8" fill="{color}" fill-opacity=".55"/></pattern></defs>'
        )
        body = _panel(width, height, ident) + defs + "".join(head) + "".join(out) + legend
        return self._svg(width, height, body, f"Map of {cat}: its guides and how they link", ident)

    def _guide(self, item, shift, ids, items, color, accent, ident):
        node = item["node"]
        x, y = item["x"] + shift, item["y"]
        stub = node["kind"] == "stub"
        lines = wrap(node["title"], 13, BOX_W - 18, bold=True)
        mid = y + BOX_H / 2
        first = mid + 4.5 - (7.5 if len(lines) == 2 else 0)
        text = "".join(
            _t(x + BOX_W / 2, first + 15 * i, ln, 13, 600, "#ffffff" if not stub else INK, "middle")
            for i, ln in enumerate(lines)
        )
        if stub:
            box = f'<rect x="{x:.1f}" y="{y:.1f}" width="{BOX_W}" height="{BOX_H}" rx="10" fill="url(#hatch-{ident})" stroke="{accent}" stroke-width="1.8" stroke-dasharray="6 4"/>'
            tag = (
                f'<rect x="{x + BOX_W - 62:.1f}" y="{y - 8:.1f}" width="58" height="16" rx="8" fill="#0b1030" stroke="{accent}" stroke-width="1.2"/>'
                + _t(x + BOX_W - 33, y + 3.5, "PLANNED", 9.5, 700, accent, "middle", ' letter-spacing=".6"')
            )
            inner = box + text + tag
            label = f"{node['title']}, planned"
        else:
            inner = (
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{BOX_W}" height="{BOX_H}" rx="10" fill="{color}" stroke="{accent}" stroke-width="1.5"/>'
                + text
            )
            label = node["title"]
        title = f"<title>{escape(node['title'])}{' (planned)' if stub else ''}</title>"
        shape = inner if stub else _link(node["url"], label, title + inner, "pg-box")
        if stub:
            shape = f'<g role="group" aria-label="{escape(label)}">{title}{inner}</g>'
        parts = [shape]
        tx = x
        for cat, width in item["tabs"]:
            c = self.color[cat]
            tab = (
                f'<path d="M{tx:.1f},{y:.1f} v-{TAB_H - 5} q0,-5 5,-5 h{width - 10:.1f} q5,0 5,5 v{TAB_H - 5} z" fill="{c}" stroke="{lighten(c, 0.55)}" stroke-width="1.2"/>'
                + _t(tx + width / 2, y - 5.5, "→ " + self.short[cat], 10, 700, "#ffffff", "middle")
            )
            parts.append(
                _link(
                    f"#cat-{slug(cat)}",
                    f"{node['title']} also links to {cat}",
                    f"<title>Links to {escape(cat)}</title>" + tab,
                    "pg-tab",
                )
            )
            tx += width + 4
        px = x + (26 if stub else 4)
        for term, label, width in item["pills"]:
            py = y + BOX_H + 5
            pill = (
                f'<rect x="{px:.1f}" y="{py:.1f}" width="{width:.1f}" height="{PILL_H}" rx="10" fill="#222f78" stroke="#8da2f0" stroke-width="1"/>'
                + _t(px + width / 2, py + 14, label, 11, 500, INK, "middle")
            )
            parts.append(
                _link(
                    self.byid[term]["url"],
                    f"Glossary: {self.byid[term]['title']}",
                    f"<title>{escape(self.byid[term]['title'])} (glossary)</title>" + pill,
                    "pg-term",
                )
            )
            px += width + 6
        near = [ids[o] for o in self.links.get(node["id"], {}) if o in ids]
        return f'<g class="pg-n" id="{ids[node["id"]]}" data-near="{" ".join(near)}">{"".join(parts)}</g>'

    def _legend(self, width, y, color, accent, ident, has):
        entries = [
            ("guide", "Guide", 40),
            ("stub", "Planned: a placeholder, not written", 40),
            ("term", "Glossary term", 46),
            ("tab", "Links to another category", 46),
            ("link", "Link between guides", 38),
            ("arrow", "Next in a series", 38),
        ]
        entries = [e for e in entries if e[0] not in ("stub", "arrow", "tab") or has.get(e[0])]
        out = [
            f'<line x1="{MARGIN}" x2="{width - MARGIN}" y1="{y - 12}" y2="{y - 12}" stroke="{LINE}" stroke-opacity=".35"/>'
        ]
        x, row = MARGIN, 0
        for kind, label, icon in entries:
            need = icon + 8 + text_width(label, 12) + 22
            if x + need > width - MARGIN and x > MARGIN:
                x, row = MARGIN, row + 1
            cy = y + 12 + row * 28
            ix = x
            if kind == "guide":
                out.append(
                    f'<rect x="{ix}" y="{cy - 9}" width="{icon - 6}" height="18" rx="5" fill="{color}" stroke="{accent}"/>'
                )
            elif kind == "stub":
                out.append(
                    f'<rect x="{ix}" y="{cy - 9}" width="{icon - 6}" height="18" rx="5" fill="url(#hatch-{ident})" stroke="{accent}" stroke-dasharray="4 3" stroke-width="1.4"/>'
                )
            elif kind == "term":
                out.append(
                    f'<rect x="{ix}" y="{cy - 8}" width="{icon - 6}" height="16" rx="8" fill="#222f78" stroke="#8da2f0"/>'
                )
            elif kind == "tab":
                out.append(
                    f'<rect x="{ix}" y="{cy - 8}" width="{icon - 6}" height="16" rx="4" fill="{self.color[self.cats[0]]}" stroke="{lighten(self.color[self.cats[0]], 0.55)}"/>'
                )
            elif kind == "link":
                out.append(
                    f'<line x1="{ix}" x2="{ix + icon - 6}" y1="{cy}" y2="{cy}" stroke="{LINE}" stroke-opacity=".8" stroke-width="1.6"/>'
                )
            else:
                out.append(
                    f'<line x1="{ix}" x2="{ix + icon - 6}" y1="{cy}" y2="{cy}" stroke="{INK}" stroke-width="2.2" marker-end="url(#arrow-{ident})"/>'
                )
            out.append(_t(x + icon + 2, cy + 4.5, label, 12, 400, INK))
            x += need
        return "".join(out), 12 + row * 28 + 20

    # ---- the hub ----

    def hub_svg(self):
        width, height = 1000, 660
        cx, cy = 500, 330
        slots = [(160, 560), (160, 110), (500, 110), (840, 110), (160, 330), (840, 330), (500, 560), (840, 560)]
        out = [_panel(width, height, "hub")]
        boxes = []
        w, h = 270, 112
        for i, cat in enumerate(self.cats):
            x, y = slots[i]
            pages = [n for n in self.category_nodes(cat) if n["kind"] == "page"]
            planned = [n for n in self.category_nodes(cat) if n["kind"] == "stub"]
            sub = f"{len(pages)} {'page' if len(pages) == 1 else 'pages'}" + (
                f" · {len(planned)} planned" if planned else ""
            )
            color, accent = self.color[cat], lighten(self.color[cat], 0.5)
            out.append(
                f'<line x1="{cx}" y1="{cy}" x2="{x}" y2="{y}" stroke="{accent}" stroke-opacity=".55" stroke-width="3"/>'
            )
            lines = wrap(cat, 22, w - 36, bold=True)
            ty = y - (8 if len(lines) == 1 else 20) + 8
            body = f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="22" fill="{color}" stroke="{accent}" stroke-width="3"/>'
            body += "".join(_t(x, ty + 26 * j, ln, 22, 700, "#ffffff", "middle") for j, ln in enumerate(lines))
            body += _t(x, y + h / 2 - 16, sub, 14, 500, "#ffffff", "middle")
            boxes.append(
                _link(f"#cat-{slug(cat)}", f"{cat}: {sub}", f"<title>{escape(cat)}</title>" + body, "pg-hubbox")
            )
        center = (
            f'<rect x="{cx - 140}" y="{cy - 52}" width="280" height="104" rx="52" fill="#0b1030" stroke="#eef1ff" stroke-width="4"/>'
            + _t(cx, cy + 4, "Learning", 34, 700, "#ffffff", "middle")
            + _t(cx, cy + 30, "Guides on test and measurement", 12, 400, INK, "middle")
        )
        out += boxes
        out.append(_link(self.home, "Learning: all the guides", "<title>All guides</title>" + center, "pg-hubbox"))
        return self._svg(width, height, "".join(out), "Categories of guides: pick one to see its map", "hub")

    @staticmethod
    def _svg(width, height, body, label, ident):
        return (
            f'<div class="pg-scroll"><svg class="pg-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}" font-family="{FONT}" role="group" aria-label="{escape(label)}">{body}</svg></div>'
        )

    def text_list(self, cat):
        items = "".join(
            f'<li><a href="{escape(n["url"])}">{escape(n["title"])}</a></li>'
            if n["kind"] == "page"
            else f"<li>{escape(n['title'])} (planned)</li>"
            for n in self.category_nodes(cat)
        )
        return f'<details class="pg-list"><summary>List of pages</summary><ul>{items}</ul></details>'


def render_maps(data, home_url):
    """The HTML of the graph page's maps: the hub, then a section for each category."""
    maps = Maps(data, home_url)
    hub = (
        '<section class="pg-view pg-hub" id="hub"><p class="pg-hint">Pick a category to see its guides and how they link.</p>'
        + maps.hub_svg()
        + "</section>"
    )
    views = "".join(
        f'<section class="pg-view" id="cat-{slug(c)}">{maps.category_svg(c)}{maps.text_list(c)}</section>'
        for c in maps.cats
    )
    return f'<div class="page-graph">{hub}{views}</div>'
