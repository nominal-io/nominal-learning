"""Merge the page agents' registration files into the nominal-learning repo (the coordinator runs it once).

Reference copy, written for the instrument-control series. For a new series, edit the constants at the top: the
repo paths, the category folder (CAT), the series folder (SERIES_DIR), the docs key (KEY), the slugs in reading
order (SLUGS), their titles without numbers (TITLES), and the lead text of the series' index page further down.
Run it with `python3 -I`, then run `just gen-thumbnails`, wrap the long `_SEARCH` strings that `ruff` reports in
docs/conf.py to 120 columns, check that every link in docs/reference/glossary.md starts with `../guides/`, and
run the checks.

It tolerates the layouts agents produced: fields as `- Title: x`, `**Card title:** x` or a heading followed by the
value, a `## Search` or `## _SEARCH` heading, glossary entries as `##` or `###` headings with optional `Summary:`
and `Detail:` labels. It skips a glossary entry whose heading is already in the glossary.
"""

import re
from pathlib import Path

REPO = Path("/Users/aarsenov/code/nominal-learning")
REG = Path("/Users/aarsenov/code/_sources/registration")
CAT = REPO / "docs/guides/test-and-measurement"
SERIES_DIR = CAT / "instrument-control"
KEY = "guides/test-and-measurement/instrument-control"
SLUGS = [
    "instrument-control-landscape",
    "serial-ports-pyserial",
    "visa-and-pyvisa",
    "instrument-drivers",
    "experiments-and-datasets",
    "test-sequencing-openhtf",
    "instro-overview",
]
TITLES = {  # H1 text without the number
    "instrument-control-landscape": "The Python instrument control ecosystem",
    "serial-ports-pyserial": "Serial ports and pySerial",
    "visa-and-pyvisa": "VISA, SCPI and PyVISA",
    "instrument-drivers": "Instrument drivers: PyMeasure and QCoDeS",
    "experiments-and-datasets": "Procedures, sweeps and datasets",
    "test-sequencing-openhtf": "Test sequencing with OpenHTF",
    "instro-overview": "instro: one maintained library for instruments",
}


def field(text: str, label: str) -> str:
    """Return the value of a labeled field in a registration block, inline or under a heading."""
    m = re.search(rf"^[\s\-*]*{label}[^:\n]*:\**\s*(.+)$", text, re.M | re.I)
    if m:
        return m.group(1).strip()
    m = re.search(rf"^#+\s*{label}[^\n]*\n+([^\n#].*)$", text, re.M | re.I)
    if m:
        return m.group(1).strip()
    raise SystemExit(f"missing {label} in: {text[:200]!r}")


def clean(body: str) -> str:
    """Drop the Summary and Detail labels from a glossary entry's body."""
    return re.sub(r"(?m)^\*\*(Summary|Detail):\*\*\s*", "", body).strip()


info = {}
for slug in SLUGS:
    t = (REG / f"{slug}.md").read_text()
    card, rest = re.split(r"(?m)^## Glossary[^\n]*\n", t, maxsplit=1)
    gl, rest2 = re.split(r"(?m)^## (?:_SEARCH|Search)[^\n]*\n", rest, maxsplit=1)
    search, thumb = rest2.split("```python", 1)
    code = thumb.split("```", 1)[0].strip("\n")
    entries = [e.strip() for e in re.split(r"(?m)^#{2,3} ", gl) if e.strip()]
    info[slug] = dict(
        desc=field(card, "(?:card )?description"),
        alt=field(card, "(?:card )?(?:image )?alt text"),
        search_title=field(search, "(?:_SEARCH )?title"),
        search_desc=field(search, "(?:_SEARCH )?description"),
        code=code,
        gloss=[(e.split("\n", 1)[0].strip(), clean(e.split("\n", 1)[1])) for e in entries if "\n" in e],
        fn=re.search(r"def (\w+)\(", code).group(1),
    )

# 1. thumbnails
p = REPO / "gen/guide_thumbnails.py"
s = p.read_text()
if info[SLUGS[0]]["fn"] not in s:
    marker = "# -- Guides without a picture from the mock"
    funcs = "\n\n".join(info[k]["code"] for k in SLUGS)
    s = s.replace(marker, "# -- Series: instrument control in Python " + "-" * 40 + "\n" + funcs + "\n\n\n" + marker, 1)
    entries = "".join(f'    "{k}": ({info[k]["fn"]}, False, 1.0),\n' for k in SLUGS)
    i = s.index("\n}\n\n\ndef main")
    s = s[: i + 1] + entries + s[i + 1 :]
    p.write_text(s)

# 2. glossary
gp = REPO / "docs/reference/glossary.md"
g = gp.read_text()
head, *blocks = re.split(r"(?m)^## ", g)
existing = {b.split("\n", 1)[0].strip().lower() for b in blocks}


def norm(x: str) -> str:
    """Sort key of a glossary heading."""
    return re.sub(r"[^a-z0-9]+", " ", x.lower())


out = list(blocks)
for k in SLUGS:
    for name, body in info[k]["gloss"]:
        if name.lower() in existing:
            print("glossary: skip duplicate", name)
            continue
        existing.add(name.lower())
        text = f"{name}\n\n{body}\n\n"
        idx = next((i for i, b in enumerate(out) if norm(b.split("\n", 1)[0]) > norm(name)), len(out))
        out.insert(idx, text)
gp.write_text(head + "".join("## " + b.rstrip("\n") + "\n\n" for b in out).rstrip("\n") + "\n")

# 3. _SEARCH
cp = REPO / "docs/conf.py"
c = cp.read_text()
lines = ""
for k in SLUGS:
    key = f"{KEY}/{k}"
    if key in c:
        continue
    lines += f'    "{key}": (\n        "{info[k]["search_title"]}",\n        "{info[k]["search_desc"]}",\n    ),\n'
c = c.replace("_SEARCH = {\n", "_SEARCH = {\n" + lines, 1)
cp.write_text(c)

# 4. series index
cards = "\n".join(
    f":::{{grid-item-card}} {n}. {TITLES[k]}\n:link: {k}\n:link-type: doc\n:img-top: /_static/thumbnails/{k}.svg\n"
    f":img-alt: {info[k]['alt']}\n:class-card: category-card series-card\n:::\n"
    for n, k in enumerate(SLUGS, 1)
)
(SERIES_DIR / "index.md").write_text(
    "{.category-title .category-pulse}\n# Instrument control in Python\n\n{.lead}\n"
    "What exists for controlling instruments from Python, how the libraries fit together, and how instro "
    "combines them. "
    "Read in order; each page takes about ten minutes and runs on simulated instruments. "
    "Condensed from the documentation of pySerial, PyVISA, PyMeasure, QCoDeS, OpenHTF and instro.\n\n"
    "::::{grid} 1 2 4 4\n:gutter: 4\n:margin: 4 0 0 0\n\n" + cards + "::::\n\n"
    "```{toctree}\n:hidden:\n\n" + "\n".join(SLUGS) + "\n```\n"
)

# 5. category index and home page
ip = CAT / "index.md"
t = ip.read_text()
if "instrument-control/index" not in t:
    first = SLUGS[0]
    card = (
        ":::{grid-item-card} Instrument control in Python\n:link: instrument-control/index\n:link-type: doc\n"
        f":img-top: /_static/thumbnails/{first}.svg\n:img-alt: {info[first]['alt']}\n:class-card: category-card\n\n"
        "The Python libraries for talking to instruments, from serial ports and VISA to drivers, experiments, "
        "test sequencing and instro, in short notebooks that run on simulated instruments.\n:::\n\n"
    )
    anchor = ":::{grid-item-card} Production leak check"
    assert anchor in t
    t = t.replace(anchor, card + anchor, 1)
    ip.write_text(t)

hp = REPO / "docs/index.md"
h = hp.read_text()
if "instrument-control/index" not in h:
    h = h.replace(
        "guides/test-and-measurement/scpi-cheat-sheet\n",
        "guides/test-and-measurement/scpi-cheat-sheet\n"
        "Instrument control in Python <guides/test-and-measurement/instrument-control/index>\n",
        1,
    )
    first = SLUGS[0]
    g_card = (
        f"[![{info[first]['alt']}](/_static/thumbnails/{first}.svg)Instrument control in Python]"
        "(guides/test-and-measurement/instrument-control/index.md)\n\n"
    )
    anchor = "[![SCPI commands sent to an instrument, and its answers]"
    assert anchor in h
    h = h.replace(anchor, g_card + anchor, 1)
    hp.write_text(h)
print("merged", len(info), "pages")
