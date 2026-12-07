"""A concept map of the guides and the glossary, built from the links already in the pages.

The nodes are the pages and the glossary's terms. The edges are the links between them, read from the
build environment, so no list is kept by hand:

- `link`: a page links to another page, or a glossary entry links to a page or another term.
- `gloss`: a page uses a term with {gloss}.
- `listing`: a category's landing page or the guides page links to a page. Those pages link to every
  guide in their category, so the maps leave these edges out.

A page's category is the caption of the toctree in the root page that lists it, such as "Control &
Automation", and its order is its place in that toctree. Pages no toctree lists get "Guides".

Placeholders for guides that don't exist yet come from `_data/graph-stubs.yml` (`page_graph_data`): they
are nodes of kind `stub`, with `planned` edges to the pages and terms they connect to and `series` edges
that chain a series in order.

The `{page-graph}` directive puts the maps on a page, as SVG written at build time by page_graph_svg.py, so
they work without JavaScript. The same data is written to `_static/graph.json` for anything else that
wants it. Pages are read in parallel, so the graph is built after reading, when the writer resolves the page
that has the directive; that page is rebuilt on every build, so it never goes stale.
"""

import json
import posixpath
import re
from pathlib import Path

import yaml
from docutils import nodes
from docutils.parsers.rst import Directive
from page_graph_svg import render_maps
from sphinx import addnodes
from sphinx.util import logging

logger = logging.getLogger(__name__)

_GLOSS = "nominal-gloss"  # the reftype link_titles.py gives {gloss} cross-references
_SUFFIX = re.compile(r"\.(md|rst|ipynb)$")


class page_graph(nodes.General, nodes.Element):
    """Placeholder that the writer replaces with the maps."""


class PageGraphDirective(Directive):
    def run(self):
        env = self.state.document.settings.env
        env.note_dependency(str(Path(env.srcdir) / env.config.page_graph_data))
        return [page_graph()]


def _docname(env, refdoc, target):
    """The docname a link's target points at, or None when it points elsewhere."""
    target = target.split("#", 1)[0]
    if not target or ":" in target.split("/", 1)[0]:
        return None
    target = _SUFFIX.sub("", target)
    # MyST gives a link to another page as written: from the root, or from the linking page's folder
    for base in ("", posixpath.dirname(refdoc)) if not target.startswith("/") else ("",):
        name = posixpath.normpath(posixpath.join(base, target.lstrip("/")))
        if name in env.found_docs:
            return name
    return None


def _categories(env):
    """Docname -> (category, order), from the captions of the root page's toctrees, and the captions."""
    categories = {}
    captions = []
    for toctree in env.get_doctree(env.config.root_doc).findall(addnodes.toctree):
        caption = toctree.get("caption")
        if caption:
            captions.append(caption)
            for _title, docname in toctree["entries"]:
                categories.setdefault(docname, (caption, len(categories)))
    return categories, captions


def _owner(node):
    """The id of the glossary term whose entry holds a node, or None."""
    while node is not None:
        parent = node.parent
        if isinstance(node, nodes.section) and isinstance(parent, nodes.section) and node["ids"]:
            return node["ids"][0]
        node = parent
    return None


def _stubs(app, graph_nodes, edges, captions):
    """Add the placeholders in the data file as nodes, with edges. Returns the short names and quiet categories."""
    path = Path(app.srcdir) / app.config.page_graph_data
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    terms = {n["title"].lower(): n["id"] for n in graph_nodes.values() if n["kind"] == "term"}
    previous = {}  # series -> the last stub added to it
    for i, stub in enumerate(data["stubs"]):
        if stub["category"] not in captions:
            logger.warning("%s: unknown category %r in a stub", path.name, stub["category"])
            continue
        sid = f"stub-{nodes.make_id(stub['title'])}"
        graph_nodes[sid] = {
            "id": sid,
            "title": stub["title"],
            "kind": "stub",
            "category": stub["category"],
            "order": 1000 + i,
            "series": stub.get("series"),
        }
        for target in stub.get("connects", []):
            found = target if target in graph_nodes else terms.get(target.lower())
            if found is None:
                logger.warning(
                    "%s: %r connects to %r, which is neither a page nor a term", path.name, stub["title"], target
                )
            else:
                edges[(sid, found)] = "planned"
        series = stub.get("series")
        if series:
            if series in previous:
                edges[(previous[series], sid)] = "series"
            previous[series] = sid
    return data["categories"], data.get("quiet", [])


def build_graph(app, skip=()):
    """The graph as a dict: `categories`, `nodes` and `edges`, where a node has an id, title, kind, category."""
    env = app.env
    glossary = env.config.nominal_glossary
    categories, captions = _categories(env)
    root = env.config.root_doc

    def is_listing(docname):
        return docname == root or posixpath.basename(docname) == "index"

    graph_nodes = {}
    for docname in sorted(env.found_docs):
        if docname in skip:
            continue
        category, order = categories.get(docname, ("Guides", 0))
        graph_nodes[docname] = {
            "id": docname,
            "title": env.titles[docname].astext(),
            "kind": "listing" if is_listing(docname) else "page",
            "category": category,
            "order": order,
        }

    edges = {}

    def add(source, target, kind):
        if source != target and source in graph_nodes and target in graph_nodes:
            edges.setdefault((source, target), kind)

    # the glossary's terms: each "##" section of the glossary page
    for section in env.get_doctree(glossary).findall(nodes.section):
        if isinstance(section.parent, nodes.section) and section["ids"]:
            term = section["ids"][0]
            graph_nodes[term] = {
                "id": term,
                "title": section[0].astext(),
                "kind": "term",
                "category": "Glossary",
                "anchor": term,
            }

    for docname in env.found_docs:
        if docname in skip:
            continue
        tree = env.get_doctree(docname)
        in_glossary = docname == glossary
        if in_glossary:  # a link to another entry, as in [precision](#precision), is a reference to its id
            for ref in tree.findall(nodes.reference):
                if ref.get("refid") and _owner(ref):
                    add(_owner(ref), ref["refid"], "link")
        for xref in tree.findall(addnodes.pending_xref):
            source = _owner(xref) if in_glossary else docname
            if xref.get("reftype") == _GLOSS:
                add(source, xref["reftarget"], "gloss")
                continue
            target = xref.get("reftarget") or ""
            if xref.get("refdomain") not in ("doc", "myst", "std", None, ""):
                continue
            if target.startswith("#"):  # a link to a heading on the same page
                if in_glossary:
                    add(source, target[1:], "link")
                continue
            linked = _docname(env, xref.get("refdoc", docname), target)
            if linked == glossary and "#" in target:  # a link to one entry
                add(source, target.split("#", 1)[1], "link")
            elif linked:
                add(source, linked, "listing" if is_listing(docname) and not in_glossary else "link")

    short, quiet = _stubs(app, graph_nodes, edges, captions)
    return {
        "categories": [{"name": c, "short": short.get(c, c)} for c in captions],
        "quiet": quiet,
        "nodes": list(graph_nodes.values()),
        "edges": [{"source": s, "target": t, "kind": k} for (s, t), k in sorted(edges.items())],
    }


def _outdated(app, env, added, changed, removed):
    """The graph page shows every page's links, so it's outdated whenever any page is."""
    graph_page = env.config.page_graph_doc
    return [graph_page] if graph_page in env.found_docs and (added or changed or removed) else []


def _fill(app, doctree, docname):
    placeholders = list(doctree.findall(page_graph))
    if not placeholders:
        return
    data = build_graph(app, skip=(docname,))
    glossary = app.env.config.nominal_glossary
    for node in data["nodes"]:
        if node["kind"] == "term":
            node["url"] = app.builder.get_relative_uri(docname, glossary) + "#" + node.pop("anchor")
        elif node["kind"] != "stub":
            node["url"] = app.builder.get_relative_uri(docname, node["id"])
    html = render_maps(data, app.builder.get_relative_uri(docname, app.env.config.root_doc))
    for placeholder in placeholders:
        placeholder.replace_self(nodes.raw("", html, format="html"))


def _write_json(app, exception):
    if exception or app.builder.format != "html":
        return
    out = Path(app.outdir) / "_static" / "graph.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(build_graph(app), ensure_ascii=False, indent=1), encoding="utf-8")


def setup(app):
    app.add_config_value("page_graph_doc", "reference/graph", "env")
    app.add_config_value("page_graph_data", "_data/graph-stubs.yml", "env")
    app.add_node(page_graph)
    app.add_directive("page-graph", PageGraphDirective)
    app.connect("env-get-outdated", _outdated)
    app.connect("doctree-resolved", _fill)
    app.connect("build-finished", _write_json)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
