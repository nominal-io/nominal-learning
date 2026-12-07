"""Sphinx config for the Nominal Learning docs."""

import json
import os
import re
import sys
from html import escape
from pathlib import Path

from docutils import nodes
from jupyter_cache.cache.db import create_db
from nominal_sphinx_theme import intersphinx, theme_options
from sphinx import addnodes

HERE = Path(__file__).resolve().parent

# _ext holds link_titles, copied from the docs hub's projects/_ext/ for its {gloss} role
sys.path.insert(0, str(HERE / "_ext"))

project = "Learning"
copyright = "Nominal, Inc."

# link_titles makes {gloss} terms, and shows Markdown link titles and card image alt text on hover
extensions = [
    "myst_nb",
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.intersphinx",
    "sphinx_design",
    "sphinx_copybutton",
    "nominal_sphinx_theme",
    "link_titles",
]

# {gloss} terms link to reference/glossary.md, styled by gloss.css, with the popup from gloss.js.
# Citations are MyST footnotes ([^name]); cite.js shows each one's source in a popup, styled by cite.css.
nominal_glossary = "reference/glossary"
# The theme's extensions, and dollarmath: $...$ and $$...$$ are math, drawn by MathJax
myst_enable_extensions = ["attrs_block", "attrs_inline", "colon_fence", "deflist", "dollarmath", "fieldlist"]
# _templates/base.html writes the search titles in _SEARCH, below.
templates_path = ["_templates"]
html_static_path = ["_static"]
html_css_files = ["gloss.css", "cite.css", "notebooks.css", "categories.css", "breadcrumbs.css", "thumbnails-light.css"]
html_js_files = [("gloss.js", {"defer": "defer"}), ("cite.js", {"defer": "defer"}), "image-zoom.js"]

exclude_patterns = ["_build", "**/.ipynb_checkpoints", "**/rf_radio_data"]

# -- Notebooks: MyST Markdown files with a kernelspec in their front matter ----------------------
# The cache re-runs only notebooks whose code changed.
nb_execution_mode = "cache"
nb_execution_cache_path = str(HERE / "_build" / ".jupyter_cache")
nb_execution_raise_on_error = True
nb_execution_show_tb = True  # print a failing cell's traceback, not only the log file's path
nb_execution_timeout = 600  # per cell; uploads wait for Nominal to ingest the data
nb_render_image_options = {"align": "center"}  # images that code cells output are centered, like figures
# Create the cache's database here, once, before a parallel build's workers start: each worker
# creates it if it's missing, and on a fresh checkout two of them can try at the same moment.
Path(nb_execution_cache_path).mkdir(parents=True, exist_ok=True)
create_db(nb_execution_cache_path)


def _connects_to_nominal(path: Path) -> bool:
    """Whether a page's code cells connect to Nominal with a profile. Plain ```python blocks don't run."""
    cells = re.findall(r"^```\{code-cell\}[^\n]*\n(.*?)^```", path.read_text(encoding="utf-8"), re.M | re.S)
    return any("from_profile(" in cell for cell in cells)


# Notebooks that connect to Nominal create resources in the workspace of the "default" profile, so a
# build runs them only when asked: set LEARNING_RUN_NOTEBOOKS=1. Otherwise they render with their code
# and no outputs. Every other notebook, such as the guides and the sample data pages, always runs.
if not os.environ.get("LEARNING_RUN_NOTEBOOKS"):
    nb_execution_excludepatterns = [
        path.relative_to(HERE).as_posix()
        for path in HERE.rglob("*.md")
        if "_build" not in path.parts and _connects_to_nominal(path)
    ]

# Run the notebooks in this environment's kernel. A `python3` kernel in the user's own Jupyter folder
# would otherwise win, and it can point at another project's environment.
os.environ["JUPYTER_PATH"] = str(Path(sys.prefix) / "share" / "jupyter")
# Plotly figures as HTML (plotly.js from its CDN), so they render on the page and stay interactive.
# The kernels that run the notebooks inherit this; interactive Jupyter is unaffected.
os.environ["PLOTLY_RENDERER"] = "notebook_connected"
# The sample data pages download into a folder of their own, so a build never depends on what is cached.
os.environ["LEARNING_CACHE"] = str(HERE / "_build" / "samples-cache")

# The theme replaces the UUIDs in executed outputs with stand-ins, so published pages show no real IDs.
# Local builds keep the real ones, so you can follow a card's link to the resource; CI, which
# publishes, scrambles them. Set CI=1 to scramble locally.
nominal_scramble_output_ids = bool(os.environ.get("CI"))

# -- Autodoc: the learning.data reference pages, written from its docstrings --------------------
autodoc_member_order = "bysource"
autodoc_preserve_defaults = True
python_use_unqualified_type_names = True
add_module_names = False
napoleon_google_docstring = True
napoleon_numpy_docstring = False
napoleon_use_rtype = False

# References such as {py:class}`~nominal.core.Asset` and [assets](inv:nominal:std:doc#guides/assets),
# and the names in code cells, link to the Python client's and instro's docs.
intersphinx_mapping = {
    **intersphinx("nominal", "instro"),
    "python": ("https://docs.python.org/3", None),
    "pandas": ("https://pandas.pydata.org/docs", None),
}

# each captioned sidebar group folds under its caption, starting open
nominal_sidebar_open = True

html_theme = "shibuya"
html_theme_options = theme_options(
    youtube_url="https://www.youtube.com/@nominal-io/shorts",
    nav_links=[
        {"title": "Guides", "url": "index"},
        {"title": "Reference", "url": "reference/glossary"},
    ],
)


# Pages with interactive parts of their own, and the stylesheet and script each one loads.
_PAGE_ASSETS = {
    "guides/control-and-automation/what-is-a-plc": ("plc-exhibits.css", "plc-exhibits.js"),
    "guides/test-and-measurement/scpi-cheat-sheet": ("scpi-cheat-sheet.css", "scpi-cheat-sheet.js"),
    "guides/signal-processing-and-analysis/smith-chart": ("smith-exhibits.css", "smith-exhibits.js"),
}


# Search titles and descriptions: page -> (title, description). The title replaces the page's whole
# <title>, which is otherwise "<heading> - Learning". The description replaces the lead paragraph that
# dev.nominal.io would otherwise use. They're here, not in front matter, because Jupytext drops front
# matter it doesn't know when it formats a notebook. README.md, "Search titles and descriptions", has
# the rules.
_SEARCH = {
    "guides/test-and-measurement/instrument-control/instrument-control-landscape": (
        "The Python instrument control ecosystem",
        "Layers from instrument to data platform, and where pySerial, PyVISA, PyMeasure, QCoDeS, OpenHTF and "
        "instro fit, with licenses and simulation options.",
    ),
    "guides/test-and-measurement/instrument-control/serial-ports-pyserial": (
        "Serial ports and pySerial: UART, timeouts, loopback",
        "How a UART serial link frames bytes (8N1, baud rate, RS-232), and how pySerial opens a port, sets "
        "timeouts and reads replies, with a no-hardware loopback.",
    ),
    "guides/test-and-measurement/instrument-control/visa-and-pyvisa": (
        "VISA, SCPI and PyVISA",
        "VISA resource names, PyVISA's write, read and query, termination characters, timeouts, ASCII and "
        "binary arrays, GPIB, and the pyvisa-sim backend.",
    ),
    "guides/test-and-measurement/instrument-control/instrument-drivers": (
        "Instrument drivers: PyMeasure and QCoDeS",
        "How PyMeasure properties and adapters and QCoDeS parameters and stations model an instrument driver,"
        " with one simulated voltmeter written in both.",
    ),
    "guides/test-and-measurement/instrument-control/experiments-and-datasets": (
        "Procedures, sweeps and datasets",
        "PyMeasure procedures and CSV results versus QCoDeS stations, dond sweeps and SQLite runs, with a "
        "simulated I-V sweep, plus what each record holds.",
    ),
    "guides/test-and-measurement/instrument-control/test-sequencing-openhtf": (
        "Test sequencing with OpenHTF",
        "A test sequencer runs fixed steps on every unit, judges each measurement against its limits and "
        "keeps a record. Run OpenHTF offline on a simulated bench.",
    ),
    "guides/test-and-measurement/instrument-control/instro-overview": (
        "instro: one library to rule them all",
        "instro's category interfaces over vendor drivers, virtual instruments, publishers, and how it "
        "relates to PyVISA, pySerial, PyMeasure, QCoDeS and OpenHTF.",
    ),
    "guides/signal-processing-and-analysis/sdr/iq-files-and-sigmf": (
        "IQ files and SigMF: storing radio recordings",
        "How IQ samples are stored in binary files, with data types, interleaving and endianness, read in "
        "NumPy, and described by SigMF metadata and a spectrogram.",
    ),
    "guides/signal-processing-and-analysis/sdr/filtering-and-decimation": (
        "Filtering and decimation",
        "How FIR filters pass or block frequencies, how to design a low-pass filter with SciPy, and why a "
        "filter must precede decimation to avoid aliasing.",
    ),
    "guides/signal-processing-and-analysis/sdr/noise-snr-and-link-budgets": (
        "Noise, SNR and link budgets: thermal noise, NF and path loss",
        "Thermal noise kTB, dBm arithmetic, SNR from a spectrum, noise figure and the Friis cascade, and a "
        "link budget with free-space path loss and link margin.",
    ),
    "guides/signal-processing-and-analysis/sdr/digital-modulation": (
        "Digital modulation: constellations and pulse shaping",
        "How ASK, PSK, FSK and QAM map bits to symbols on the IQ plane, and how raised-cosine pulse shaping "
        "limits bandwidth and intersymbol interference.",
    ),
    "guides/signal-processing-and-analysis/sdr/synchronization": (
        "Synchronization: timing, frequency and phase recovery",
        "How an SDR receiver recovers symbol timing and carrier frequency and phase: fourth-power coarse "
        "correction, Mueller and Muller timing, and a Costas loop.",
    ),
    "guides/signal-processing-and-analysis/kalman/discrete-bayes": (
        "Discrete Bayes filter: belief, predict and update",
        "How a discrete Bayes filter tracks a state with a histogram belief: multiply by the measurement "
        "likelihood, convolve to predict, repeat.",
    ),
    "guides/signal-processing-and-analysis/kalman/kalman-filter-1d": (
        "One-dimensional Kalman filter",
        "How a one-dimensional Kalman filter fuses a prediction and a noisy measurement as Gaussians, with "
        "the Kalman gain and a simulated sensor run.",
    ),
    "guides/signal-processing-and-analysis/kalman/multivariate-kalman": (
        "Multivariate Kalman filter: state, covariance, predict, update",
        "How a multivariate Kalman filter estimates a vehicle's position and velocity from noisy position "
        "data, with the covariance matrix, the predict and update equations, and a Python run.",
    ),
    "guides/signal-processing-and-analysis/kalman/tuning-kalman-filters": (
        "Designing and Tuning Kalman Filters: Q, R and NIS",
        "How to pick a Kalman filter's state, process noise Q and measurement noise R, set the initial "
        "covariance, and tune with innovations and the NIS test.",
    ),
    "guides/signal-processing-and-analysis/kalman/nonlinear-filters": (
        "Nonlinear filtering: extended and unscented Kalman filters",
        "The extended Kalman filter linearizes a nonlinear model with a Jacobian; the unscented filter passes"
        " sigma points through it. Range-bearing tracking example.",
    ),
    "guides/signal-processing-and-analysis/kalman/particle-filters": (
        "Particle filters: weighted samples for nonlinear state estimation",
        "Particle filters track a state with weighted samples: the predict and update steps, resampling, "
        "effective sample size, and a range-based localization example.",
    ),
    "guides/signal-processing-and-analysis/kalman/smoothing": (
        "Smoothing: Kalman filter vs RTS smoother",
        "Filtering versus smoothing, the fixed-interval, fixed-lag and fixed-point smoothers, and the RTS "
        "smoother compared with a Kalman filter in NumPy.",
    ),
    "guides/test-design": (
        "Design Testing vs Production Testing: V-Model and HiL",
        "How design testing differs from production testing, where EVT, DVT and PVT fit, and how MiL, SiL, "
        "PiL and HiL let you test before hardware exists.",
    ),
    "guides/introduction-to-control": (
        "Feedback Control Basics: Open Loop, On/Off, Proportional",
        "What is feedback control, and why close the loop? Compares open-loop, on/off and proportional "
        "control of one simulated heater, with runnable Python.",
    ),
    "guides/control": (
        "Control Loops in Practice: Step Response and Loop Rate",
        "How do you run a control loop on a real machine? Covers reading a step response, ramps and "
        "limits, loop rates, and sequences, on a dynamometer.",
    ),
    "guides/distributed-control": (
        "Central vs Distributed Control: Where Control Lives",
        "Should one controller run everything, or several share the work? Compares central and "
        "distributed control, and how separate controllers coordinate.",
    ),
    "guides/safety": (
        "Machine Safety vs Equipment Protection: E-Stops and LOTO",
        "Safety protects people; equipment protection protects machines. Learn the hierarchy of controls, "
        "fail-safe design, E-stops, interlocks and lockout/tagout.",
    ),
    "guides/engineering-data": (
        "Engineering Data Management: Warehouses, Lakes, Historians",
        "How do you store engineering and test data so you can find and trust it later? Compares file "
        "formats, historians, time-series databases and data lakes.",
    ),
    "guides/telemetry-ingestion": (
        "Telemetry Ingestion: Pipeline Steps and Batching",
        "What happens between a data source and a data store? The four steps of a telemetry pipeline, how "
        "batching trades delay for requests, and surviving outages.",
    ),
    "reference/glossary": (
        "Test and Measurement Glossary: 150+ Terms for Engineers",
        "Plain-English definitions of test, measurement, control and data terms, with the other names you "
        "may hear for each, from accuracy to zero offset.",
    ),
    "guides/test-data-file-formats": (
        "MCAP vs HDF5 vs TDMS vs CSV for Test Data",
        "Which file format should a hardware team use for test and telemetry data? Compares CSV, TDMS, HDF5, "
        "Parquet and MCAP, and what you give up with each.",
    ),
    "guides/data-lake-vs-test-data-platform": (
        "Data Lake vs Test Data Platform: Layer or Replace?",
        "Can a test data platform sit on top of a data lake instead of replacing it? What each layer owns, "
        "where the boundary sits, and three ways to connect them.",
    ),
    "guides/replacing-a-historian": (
        "Replacing a Historian for Engineering Test Data",
        "When does a plant historian stop fitting engineering test data? How deadbands decide what is "
        "stored, what a test needs instead, and how to migrate.",
    ),
    "guides/derived-channels": (
        "Derived Channels: Define a Calculation Once, Reuse It",
        "How do teams define a filtered or unit-converted channel once and apply it to every run? Covers "
        "units, time alignment, gaps, versions and recomputing.",
    ),
    "guides/self-serve-telemetry-access": (
        "Self-Serve Telemetry Access Without a Data-Team Ticket",
        "How can test engineers query raw telemetry without filing a ticket? Consistent names and units, "
        "searchable runs, a query interface and permissions.",
    ),
    "guides/live-monitoring-vs-post-test-review": (
        "Live Monitoring vs Post-Test Review in a Test Lab",
        "How do live monitoring and post-test review differ? Covers delay, who acts, alarms, trips and "
        "events, safety functions, and where AI assistance fits.",
    ),
}


def _search_tags(app, pagename, _templatename, context, _doctree):
    if pagename in _SEARCH:
        title, description = _SEARCH[pagename]
        context["seo_title"] = title
        context["metatags"] = (
            context.get("metatags", "") + f'<meta content="{escape(description)}" name="description" />\n'
        )


def _faq_json_ld(doctree, context) -> str:
    """The page's "Questions" section as schema.org JSON-LD: each subsection is a question and its answer.

    Search engines and answer engines read it.
    """
    faq = next(s for s in doctree.findall(nodes.section) if "questions" in s["ids"])
    questions = []
    for section in faq.findall(nodes.section, include_self=False):
        for reference in list(section.findall(nodes.footnote_reference)):
            reference.parent.remove(reference)
        answer = " ".join(p.astext().replace("\n", " ") for p in section.findall(nodes.paragraph))
        questions.append(
            {"@type": "Question", "name": section[0].astext(), "acceptedAnswer": {"@type": "Answer", "text": answer}}
        )
    page = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "TechArticle",
                "headline": context["title"],
                "description": context["meta"]["description"],
                "author": {"@type": "Organization", "name": "Nominal", "url": "https://nominal.io"},
            },
            {"@type": "FAQPage", "mainEntity": questions},
        ],
    }
    return json.dumps(page, ensure_ascii=False).replace("</", "<\\/")


def _page_assets(app, pagename, _templatename, context, doctree):
    if pagename in _PAGE_ASSETS:
        css, js = _PAGE_ASSETS[pagename]
        app.add_css_file(css)
        app.add_js_file(js, type="module")
    if pagename == "guides/test-and-measurement/scpi-cheat-sheet":
        app.add_js_file(None, body=_faq_json_ld(doctree.deepcopy(), context), type="application/ld+json")


# -- Breadcrumbs and series navigation, from the toctrees -----------------------------------------
# A page's trail is home > category > series > page, from the toctrees' parents. Which toctree is a
# page's parent, when it's in several? The first one that lists it, in a depth-first walk from the
# home page that reads each toctree top to bottom. So a page's primary trail is the one its first
# listing gives. In the home page's captioned toctrees, a first entry that is an index page, such as
# "Overview <guides/<category>/index>", is the category: the group's other pages sit under it.
# A page's own toctree, such as a series' index.md listing its notebooks, makes it their parent.
# A page whose parent is a series, not home or a category, gets previous and next links to its
# siblings in the series.


def _toctree_entries(env, docname):
    """The captioned toctrees in a page, each as (caption, [docname, ...]), without external links."""
    groups = []
    for node in env.get_doctree(docname).findall(addnodes.toctree):
        groups.append((node.get("caption"), [ref for _title, ref in node["entries"] if ref in env.found_docs]))
    return groups


def _build_tree(env):
    """Map each page to its primary parent, and each parent to its children in toctree order."""
    root = env.config.root_doc
    parent, children = {}, {}

    def adopt(owner, docname):
        if docname != root and docname not in parent:
            parent[docname] = owner
            children.setdefault(owner, []).append(docname)
            return True
        return False

    def walk(docname, seen):
        seen.add(docname)
        for caption, refs in _toctree_entries(env, docname) if docname in env.toctree_includes else []:
            owner = docname
            if docname == root and caption and refs and refs[0].rsplit("/", 1)[-1] == "index":
                adopt(root, refs[0])
                owner, refs = refs[0], refs[1:]
            for ref in refs:
                adopt(owner, ref)
        # descend after the whole toctree is assigned, so a listing here beats one deeper down
        for child in children.get(docname, []):
            if child not in seen:
                walk(child, seen)

    walk(root, set())
    return parent, children


def _trail_and_series(app, pagename, _templatename, context, _doctree):
    env = app.env
    root = app.config.root_doc
    if pagename == root or pagename not in env.titles:
        return
    tree = getattr(env, "_nominal_tree", None)
    if tree is None or tree[0] != env.toctree_includes:
        tree = env._nominal_tree = (dict(env.toctree_includes), *_build_tree(env))
    _, parent, children = tree
    ancestors = []
    docname = parent.get(pagename)
    while docname and docname != root:
        ancestors.insert(0, docname)
        docname = parent.get(docname)
    pathto = context["pathto"]
    title = lambda doc: escape(env.titles[doc].astext())  # noqa: E731
    crumbs = [(escape(app.config.project), pathto(root)), *((title(d), pathto(d)) for d in ancestors)]
    # Shibuya's own bar, shown on narrow screens, reads `parents`
    context["parents"] = [{"link": pathto(doc), "title": env.titles[doc].astext()} for doc in ancestors]
    items = "".join(f'<li><a href="{escape(link)}">{name}</a></li>' for name, link in crumbs)
    current = f'<li aria-current="page">{title(pagename)}</li>'
    trail = f'<nav class="nominal-trail" aria-label="Breadcrumb"><ol>{items}{current}</ol></nav>'
    context["body"] = trail + context["body"]
    series = parent.get(pagename)
    if series and series != root and parent.get(series) not in (None, root):
        siblings = children[series]
        i = siblings.index(pagename)
        links = []
        if i > 0:
            links.append(("prev", "Previous", siblings[i - 1]))
        if i < len(siblings) - 1:
            links.append(("next", "Next", siblings[i + 1]))
        items = "".join(
            f'<a class="nominal-series-{rel}" rel="{rel}" href="{escape(pathto(d))}"><span>{label}</span>{title(d)}</a>'
            for rel, label, d in links
        )
        context["body"] += f'<nav class="nominal-series" aria-label="{title(series)}">{items}</nav>'


def setup(app):
    app.connect("html-page-context", _trail_and_series)
    app.connect("html-page-context", _page_assets)
    app.connect("html-page-context", _search_tags)
