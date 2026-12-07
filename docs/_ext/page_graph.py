"""A graph of the guides and the glossary, built from the links already in the pages.

The nodes are the pages and the glossary's terms. The edges are the links between them, read from the
build environment, so no list is kept by hand:

- `link`: a page links to another page, or a glossary entry links to a page or another term.
- `gloss`: a page uses a term with {gloss}.
- `listing`: a category's landing page or the guides page links to a page. Those pages link to every
  guide in their category, so the graph page hides these edges until a reader asks for them.

A page's category is the caption of the toctree in the root page that lists it, such as "Control &
Automation". Pages no toctree lists, such as the reference, get the category of their top folder.

The `{page-graph}` directive puts the graph on a page: the data as JSON in the page, and the picture drawn
from it by _static/page-graph.js. The same data is written to `_static/graph.json` for anything else
that wants it. Pages are read in parallel, so the graph is built after reading, when the writer
resolves the page that has the directive; that page is rebuilt on every build, so it never goes stale.
"""

import json
import posixpath
import re
from pathlib import Path

from docutils import nodes
from docutils.parsers.rst import Directive
from sphinx import addnodes
from sphinx.util import logging

logger = logging.getLogger(__name__)

_GLOSS = "nominal-gloss"  # the reftype link_titles.py gives {gloss} cross-references
_SUFFIX = re.compile(r"\.(md|rst|ipynb)$")
_PAGE_FOLDERS = {"reference": "Reference"}


class page_graph(nodes.General, nodes.Element):
    """Placeholder that the writer replaces with the graph."""


class PageGraphDirective(Directive):
    def run(self):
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
    """Docname -> category, from the captions of the root page's toctrees."""
    categories = {}
    for toctree in env.get_doctree(env.config.root_doc).findall(addnodes.toctree):
        caption = toctree.get("caption")
        if caption:
            for _title, docname in toctree["entries"]:
                categories.setdefault(docname, caption)
    return categories


def _owner(node):
    """The glossary term whose entry holds a node, or None."""
    while node is not None:
        parent = node.parent
        if isinstance(node, nodes.section) and isinstance(parent, nodes.section) and node["ids"]:
            return node["ids"][0]
        node = parent
    return None


def build_graph(app, skip=()):
    """The graph as a dict: `nodes` (id, title, kind, category, url) and `edges` (source, target, kind)."""
    env = app.env
    glossary = env.config.nominal_glossary
    categories = _categories(env)
    root = env.config.root_doc

    def is_listing(docname):
        return docname == root or posixpath.basename(docname) == "index"

    graph_nodes = {}
    for docname in sorted(env.found_docs):
        if docname in skip or docname == glossary:
            continue
        top = docname.split("/", 1)[0]
        category = categories.get(docname) or _PAGE_FOLDERS.get(top, "Guides")
        graph_nodes[docname] = {
            "id": docname,
            "title": env.titles[docname].astext(),
            "kind": "listing" if is_listing(docname) else "page",
            "category": category,
        }

    edges = {}

    def add(source, target, kind):
        if source != target and source in graph_nodes and target in graph_nodes:
            edges.setdefault((source, target), kind)

    # the glossary's terms: each "##" section of the glossary page
    glossary_tree = env.get_doctree(glossary)
    for section in glossary_tree.findall(nodes.section):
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
            if "#" in target and _docname(env, xref.get("refdoc", docname), target) == glossary:
                add(source, target.split("#", 1)[1], "link")
                continue
            linked = _docname(env, xref.get("refdoc", docname), target)
            if linked and linked != glossary:
                add(source, linked, "listing" if is_listing(docname) and not in_glossary else "link")

    return {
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
        else:
            node["url"] = app.builder.get_relative_uri(docname, node["id"])
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    guides = app.builder.get_relative_uri(docname, app.env.config.root_doc)
    html = (
        f'<div class="page-graph"><script type="application/json" class="page-graph-data">{payload}</script>'
        f'<p class="page-graph-nojs">The graph needs JavaScript. The <a href="{guides}">guides page</a> lists '
        "every guide by category.</p></div>"
    )
    for placeholder in placeholders:
        placeholder.replace_self(nodes.raw("", html, format="html"))


def _write_json(app, exception):
    if exception or app.builder.format != "html":
        return
    data = build_graph(app)
    out = Path(app.outdir) / "_static" / "graph.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def setup(app):
    app.add_config_value("page_graph_doc", "reference/graph", "env")
    app.add_node(page_graph)
    app.add_directive("page-graph", PageGraphDirective)
    app.connect("env-get-outdated", _outdated)
    app.connect("doctree-resolved", _fill)
    app.connect("build-finished", _write_json)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
