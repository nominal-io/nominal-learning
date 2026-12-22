# nominal-learning

The docs for Learning, Nominal's guides and notebooks on test and measurement: MyST Markdown
pages in `docs/`, built with Sphinx and
[nominal-sphinx-theme](https://github.com/nominal-io/nominal-sphinx-theme). The repo also holds
`learning.data`, the sample datasets that the notebooks use.

## Running locally

Needs Python 3.12+, [uv](https://docs.astral.sh/uv/) and [just](https://just.systems).

```bash
just install      # the docs toolchain, the notebooks' dependencies, JupyterLab and Jupytext
just build        # build into docs/_build/dirhtml; warnings fail it, as in CI
just serve        # live preview on http://127.0.0.1:8000 (`just serve 8001` for another port)
just notebook     # open the docs folder in JupyterLab, where .md files open as notebooks
just check        # lint and type-check the Python code, and check the notebooks' code formatting
just fix          # format the Python code and the notebooks' code
just test         # test learning.data; `just test -m network` also downloads real files
```

## Layout

```text
docs/                       the site: the guides and the reference
docs/guides/<category>/     a category's landing page and its notebooks
docs/guides/notebooks/      Running the notebooks, and the notebooks that fit no category
docs/reference/sample-data/ the learning.data docs
docs/_ext/                  the {gloss} role, {youtube-short}, a video card, and the maps on reference/graph.md
docs/_data/graph-stubs.yml  the placeholder guides on those maps
docs/_templates/            the page template that writes a page's search title
docs/_static/thumbnails/    the card pictures, each with a -light version; gen/guide_thumbnails.py draws them
src/learning/data/          the sample datasets: `from learning.data.rf import sigmf_synthetic`
gen/                        scripts that generate datasets and thumbnails, for traceability
tests/                      tests of learning.data
.jupyter/                   makes JupyterLab open .md files as notebooks
```

## Search titles and descriptions

A page's `<title>` is "<heading> - Learning", and docs.nominal.io takes its description from its
lead paragraph. `_SEARCH` in `docs/conf.py` sets both for the pages listed there.

- The title is the whole `<title>`, so it doesn't get " - Learning". Keep it to 60 characters, with
  the search term the page answers first.
- The description is 140 to 155 characters, says what question the page answers, and doesn't repeat
  the lead paragraph.
- Both say only what the page covers.

## Notebooks

A notebook is a MyST Markdown file with a `kernelspec` in its front matter, edited in JupyterLab
through Jupytext. Most guides in `docs/guides/` are notebooks: their prose is Markdown, and code cells
work through what the prose explains, plotting with `learning.style.set_matplotlib_style()`. A notebook
that isn't a guide goes in its category's folder under `docs/guides/`. Add a new page to the category's
toctree in `docs/index.md`, and add a card for it to the category's `index.md`. A card's picture is a
screenshot from the notebook, or a thumbnail that `gen/guide_thumbnails.py` draws (`just gen-thumbnails`).
The script also writes each picture's `-light` version, and `docs/_static/thumbnails-light.css`, which shows it on a light page. Add a hand-drawn SVG to `HAND_DRAWN` there so it gets one too.
Add its dependencies with `uv add --group notebooks <package>`.

The built pages fold every code cell behind a "Show code cell source" toggle, so a reader sees the
prose and outputs first. The `.md` files stay unfolded in JupyterLab. `docs/_ext/fold_code_cells.py`
does the folding. The notebooks that connect to Nominal stay expanded, since they teach the client's code. To keep
another page expanded, add its docname to `fold_code_cells_exclude` in `docs/conf.py`; to keep one cell
expanded, tag it `show-input`.

`just build` runs every notebook, so the published pages show their outputs. The exception is a
notebook whose code cells connect to Nominal with a profile: it creates resources in that profile's
workspace, so the build runs it only when `LEARNING_RUN_NOTEBOOKS=1` is set, and otherwise renders it
with its code and no outputs. Keep a guide's code cells free of Nominal connections, so it always runs;
show Nominal code there as a plain `python` block.

## Structured Text highlighting

The PLC guide reads its Structured Text example from a generated HTML file. After editing
`tray-indicator.st`, regenerate the HTML from the repository root. This uses Highlight.js and
the [Structured Text grammar](https://github.com/highlightjs/highlightjs-structured-text) (both
BSD-3-Clause). Node.js and npm are only needed to regenerate the HTML, not to build the docs.

```sh
deps="$(mktemp -d)"
npm install --prefix "$deps" --ignore-scripts --no-save --no-package-lock \
  highlight.js@11.12.0 highlightjs-structured-text@1.7.11
example=docs/guides/control-and-automation/plc-examples/tray-indicator
NODE_PATH="$deps/node_modules" node gen/highlight_structured_text.cjs "$example.st" > "$example.html"
```

## Sample data

`learning.data` holds sample datasets, grouped by domain (`aero`, `auto`, `med`, `rf`). It has no
dependencies of its own; install the extras for the formats you read, such as
`nominal-learning[med]`. `docs/reference/sample-data/` documents it.

```bash
just gen-flight   # regenerate the simulated flight telemetry
just hash-files src/learning/data/aero/flight_dc   # print its [[files]] manifest entries
```

## Workflows

| Workflow | Runs | Does |
|---|---|---|
| `deploy-docs.yml` | Pushes to `main`, and by hand | Builds the docs and deploys them to this repo's GitHub Pages |
| `docs.yml` | Pull requests | Checks the code, tests `learning.data`, builds the docs with warnings as errors, links a preview, and runs `docs-gate / gate` |
| `bump-theme.yml` | Daily, and by hand | Opens a PR that moves the theme pin in `uv.lock` to the theme's newest commit |

The theme's README, "CI", has how the bump, the gate and the preview work.

## Publishing on docs.nominal.io

docs.nominal.io pulls the docs from this repo's latest GitHub Pages upload. To publish them there,
add a `[[project]]` to its `sites.toml`, and the project to its `[groups]`:

```toml
[[project]]
project = "learning"                # the URL, /learning/
repo = "nominal-io/nominal-learning"
workflow = "deploy-docs.yml"
```
