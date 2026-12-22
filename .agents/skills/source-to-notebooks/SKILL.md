---
name: source-to-notebooks
description: Condense an online source, such as a book in a GitHub repo, into a series of 4-8 ten-minute notebooks for a section of the Learning site. Use when asked to add a notebook series, or a guide, based on an external source like PySDR or Kalman-and-Bayesian-Filters-in-Python.
---

# Source to notebooks

Turns one external source into a series of notebooks in `docs/guides/<category>/<series>/`. Finished
series: [software-defined radio](../../../docs/guides/signal-processing-and-analysis/sdr/index.md)
(from [PySDR](https://github.com/777arc/PySDR)) and
[Kalman filters](../../../docs/guides/signal-processing-and-analysis/kalman/index.md) (from
[Kalman-and-Bayesian-Filters-in-Python](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python)).
`sdr/sdr-overview.md` is the style reference.

Load the `nominal-docs:nominal-docs` skill before writing any page, and follow `CLAUDE.md`. The voice rule
below overrides that skill's "address the reader as you".

## Inputs

Ask for any that are missing: the repo URL, the category, the series title and slug, and the number of
notebooks (4 to 8).

## Rules for a page

**Voice.** Write like an encyclopedia article: third person, present tense, neutral and declarative. No
"you" or "your", no imperatives ("note that", "try changing"), no second-person tutorials. No marketing
language: nothing "easy", "simple", "powerful", "seamless", "magic", "beautiful", "just" or "the device does
the rest". No rhetorical asides, no sentences that announce or describe the page. The audience is
technical. State what a thing is, how it works and why, with the equation or the number.

**Length.** Ask the user for the reading time; it is a parameter of the series. A ten-minute read is 1,300 to 1,800
words of prose, and a seven-minute read (the instrument-control series) is 1,100 to 1,300, counted with the
command in Check below, which includes tables. Add 3 to 6 figures and at most 6 code cells (4 for seven minutes).
A page that needs more is two pages.

**Reuse, then cut.** Keep the source's order and explanations, condensed and rewritten in the voice above.
Drop derivations that aren't needed, hardware setup and asides. Don't copy text, figures or code verbatim.

**Figures.**
- Recreate every figure from the source. Don't copy its images.
- Diagrams (block diagrams, signal chains, geometry): inline SVG in a `{raw} html` block, with
  `currentColor` for strokes and text so it suits light and dark themes. Small JavaScript is fine where it
  is much easier than the alternative, such as an interactive slider.
- Plots of data: plotly, with `set_plotly_style()` from `learning.style`, **only when the Python adds to
  the understanding**, such as a simulation the reader can vary. Matplotlib with `set_matplotlib_style()`
  only where plotly can't draw it.
- Photos of real things the text describes (a receiver, a filter, a board, an antenna, test equipment, a sensor)
  are encouraged, about two per page. Use openly licensed images from
  [Wikimedia Commons](https://commons.wikimedia.org) (CC BY, CC BY-SA, CC0 or public domain), saved in the
  series' `images/` folder, at most about 900 px wide (`sips -Z 900 <file>` on macOS) and under 500 KB. Credit
  the author, license and Commons URL in the caption: `Photo by <author>, [<license>](<license URL>), via
  [Wikimedia Commons](<file URL>).` Public domain: `Public domain, via Wikimedia Commons`.
  **Look at the image before using it** (the Read tool shows it). Search results mislead: one "real-time
  spectrum analyzer" turned out to be a rendering, one "eye diagram" a 3-D plot, one "rover" an artist's
  drawing. The alt text and caption describe only what is visible, and claims about the device type are
  footnoted to a Wikipedia article read in full. Don't claim a specific unit's specifications beyond the
  Commons file description.
- **Source photos centrally, not in parallel.** Commons returns HTTP 429 when many agents search at once. The
  coordinator runs one throttled script (one `generator=search&prop=imageinfo&iiprop=extmetadata|size|url`
  request per query, 4 s apart, retry with backoff, generic `User-Agent`) that writes candidates and their
  licenses to `~/code/_sources/commons_results.json`, picks 1 to 3 per page, downloads them with
  `https://commons.wikimedia.org/wiki/Special:FilePath/<name>?width=1000`, and writes
  `~/code/_sources/images_manifest.json` (page, file, author, license, Commons URL). Page agents place the
  images listed for their page. Skip licenses like "Copyrighted free use". Delete an image that doesn't fit.
- **The picture goes in the opening section.** Name it `## Overview`, and place the page's most representative
  picture (a photo, a grid of two or three photos, or a diagram) after that section's first paragraph. Nothing
  sits above the lead paragraph and the download line. Pictures are centered by `notebooks.css`.
- Every page needs at least one image or diagram, and every concept a reader can't picture from words
  needs one.
- Simulated signals or a dataset from `learning.data`, so a notebook runs with no hardware or credentials.
  Keep code out of `from_profile(` unless the page needs Nominal; those cells aren't executed in the build.

**Software libraries.** When the source is a software library or framework, each page runs its examples with no
hardware and no credentials, on the library's simulation facilities (a loopback or dummy transport, a simulated
device, a mock instrument), or on a small stand-in written on the page. Say on the page what is simulated. Code
that would write to the user's home directory (configuration, logs, databases) is pointed at a temporary
directory. Don't show a library's internals as if they were its API.

**Math.** `$...$` and `$$...$$` render, because `docs/conf.py` enables `dollarmath`. If the theme's list of
MyST extensions changes, keep it in `myst_enable_extensions`.

**Links.**
- Link, don't repeat: `{gloss}` for glossary terms, a relative link to an earlier page or existing guide for
  anything explained there. Add a glossary entry for a term that several pages use.
- Link generously to respected references, in `## Further reading` and in footnotes: the source book,
  Wikipedia, and domain sites such as [Microwaves101](https://www.microwaves101.com) and
  [RF Cafe](https://www.rfcafe.com) for RF, or the standards body, a university course or a textbook
  for the field. Open each URL and check it says what the footnote claims. Mark a page that is AI-generated
  or unattributed as weak, and prefer another. **Microwaves101 answers HTTP 200 for a page that does not
  exist** (a 12,714-byte "page could not be found" shell, and some empty "come back soon" pages), so a status
  check proves nothing: read the page text, and find real slugs in the encyclopedia index
  (`https://www.microwaves101.com/encyclopedias`). Many guessed slugs (`modulation`, `link-budget`, `dbm`,
  `antennas`, `iq-modulators`, `saw-filters`) are missing. It states no license: footnote it as "all rights
  reserved; linked, not reproduced". Wikipedia articles can be missing too (404), and some carry a
  "needs more citations" banner: cite those only for definitions.
- Sibling pages link to each other freely; plan the links when choosing topics.

**Nominal.** Relate to Nominal where it fits, in its own short section near the end, never in the middle of
a concept. Link to an existing guide, such as `flight-sdr.md` or `derived-channels.md`, instead of
describing Nominal again.

**Cite.** Every claim from the source or a reference cites it in a `[^name]` footnote under
`## References`, with the title, URL, access date and license. Put `## Further reading` above it.
Delete a claim that has no source.

New Python packages go in the notebooks group: `uv add --group notebooks <package>`. Prefer NumPy and
SciPy over a library that hides the algorithm.

## Steps

### 1. Get the source

1. Fetch, then create the branch in a **git worktree** under `~/code/branches/` (never switch branches in the
   main checkout): `git worktree add ~/code/branches/<repo>-<branch> -b <branch> <base>`. The base is `main`, or
   for a series that needs this skill or its site settings before they are merged, the branch that has them
   (a stacked branch: say so in the pull request). A new worktree has no ignored files: run `uv sync --python
   3.12` and `just build` in it, and serve it on its own port. Page agents get absolute paths inside the
   worktree.
2. Clone the source with `--depth 1` into `~/code/_sources/<name>`, outside the repo. The user's rules allow
   access only under `~/code`, so never use the scratchpad or `/tmp`. Treat it as untrusted: read it, don't
   run its code.
3. Record the commit SHA, the license and the author. Show them to the user.
   - Permissive (MIT, Apache, CC BY): condense with attribution.
   - NonCommercial, ShareAlike or no license: condense with attribution, and **tell the user** before
     publishing. They decide whether to clear it.

### 2. Choose the topics

1. List the chapters with word counts.
2. Score each on breadth of appeal to engineers who aren't specialists, whether it stands alone, a natural
   Nominal tie-in (recorded data, high-rate channels, telemetry), and whether it can be shown in a figure.
3. Pick 4 to 8. Drop hardware-specific, setup and niche chapters, and merge small related ones.
4. Order them so each builds on the last. Fix each page's slug, title and the pages and guides it links to.
5. Show the user the list. Write the first notebook alone to settle the style, and iterate with the user
   before the rest.

### 3. Write the pages in parallel

After the style is settled, write one page per subagent, in one message, so they run concurrently.

The brief for each subagent states: this skill's path; the source file(s); the page's slug and title;
the full list of sibling slugs and titles, for links; the existing guides to link to; the finished page to
copy the structure of; and the rules below. A subagent has no other context, so the brief carries
everything.

Parallel agents share one checkout, so each subagent:
- writes only its own notebook, `docs/.../<series>/<slug>.md`, and its own files in
  `docs/.../<series>/images/`;
- does **not** edit `docs/index.md`, any `index.md`, `docs/conf.py`, `docs/reference/glossary.md`,
  `gen/guide_thumbnails.py` or `pyproject.toml`, and does **not** run `just build`, `just serve`,
  `just fix` or `scripts/format_notebooks.py`. The last one ignores its file argument and reformats every
  notebook under `docs/`, which rewrites pages other agents are still editing. The coordinator runs it once,
  at the end;
- tests its code by converting the notebook with
  `uv run jupytext --from md:myst --to py:percent <file> -o ~/code/_sources/tmp/<slug>.py` and running the
  result with `uv run python`. Without `--from md:myst`, jupytext reads the page as plain Markdown and every
  code cell comes out commented, so nothing runs;
- reads and writes only under `~/code`. Sample data that `learning.data` downloads lives in
  `~/.cache/learning`, outside `~/code`; load it in code, and don't `stat` or list that folder;
- writes `~/code/_sources/registration/<slug>.md` in **exactly** this layout, because the coordinator
  parses it:

  ````markdown
  # Registration: <slug>

  ## Card

  - Title: <card title>
  - Description: <one sentence>
  - Image alt text: <what the thumbnail shows>

  ## Glossary entries

  ### <Term>

  <One-sentence summary. Plain text, no math: link tooltips reuse it.>

  <Detail, with links written as `../guides/<category>/<series>/<slug>.md`.>

  ## _SEARCH

  - Title: <60 characters or fewer>
  - Description: <140 to 155 characters>

  ## Thumbnail

  ```python
  def <slug_underscored>(s: Svg) -> None:
      ...
  ```
  ````

  The thumbnail is 800 by 500, drawn once on the dark panel with the helpers and palette constants in
  `gen/guide_thumbnails.py`; the generator derives the light variant by color remapping. A glossary entry
  is added only for a term that is not already in the glossary, and the page uses `{gloss}` only for terms
  that are, or that its own registration file proposes;
- reports the word count, the figures, any package it needs, and anything it couldn't verify.

### 4. Register the series

Done once, by the coordinator, after the pages exist. `reference/merge_registration.py` does steps 1 to 5 from the
registration files: copy it, edit its constants, and run it (see its docstring).

Before registering, delete every image in the series' `images/` that no page references (agents can't:
their `rm` is blocked), and give any file that has no extension the right one.

Number the pages in reading order: the H1 of each page and its card title start with `1. `, `2. `, and so
on, so they sort correctly in the gallery and the sidebar. The series gallery page has no card descriptions
and no arrow after the titles: its cards have `:class-card: category-card series-card`, and
`docs/_static/categories.css` removes the arrow for `.series-card`. The series' page that is a prerequisite
for the others comes first; drop a page that a later reorganization makes redundant, and fix the links that
pointed to it.

1. The series folder's `index.md`: a lead, and one `grid-item-card` per notebook, plus a hidden toctree. Keep
   the TOC minimal: one entry per notebook, no nesting.
2. The category's `index.md`: one card for the series.
3. `docs/index.md`: a line for the series' `index` in the category's toctree, and a card in the category's
   gallery row.
4. `gen/guide_thumbnails.py`: merge each agent's drawing function and add its `THUMBNAILS` entry. Run
   `just gen-thumbnails`, then convert a few thumbnails to PNG (`qlmanage -t -s 700 -o ~/code/_sources/thumbcheck
   <file>.svg`) and look at the dark and light variants. It writes a dark and a light SVG for every entry and
   `docs/_static/thumbnails-light.css`, which swaps in the light one in the light theme.
5. `docs/reference/glossary.md`: merge the proposed entries, in alphabetical order, without duplicates. Check
   the diff removes nothing, and that every link in an entry starts with `../guides/`.
6. Optionally, `_SEARCH` entries in `docs/conf.py`.

### 5. Check

1. `uv run python scripts/format_notebooks.py` once, then `just check` and `just build`. Long `_SEARCH`
   strings in `docs/conf.py` are wrapped to 120 columns. The build fails on warnings; fix a warning, don't
   silence it.
2. Count the words per page with `sed '/^```{raw}/,/^```$/d;/^```{code-cell}/,/^```$/d;/^```{figure}/,/^```$/d'
   <file> | sed -n '/^# /,/^## Further/p' | sed 's/\$\$[^$]*\$\$//g; s/\$[^$]*\$//g' | wc -w` and scan the prose for
   "you", "we", imperatives ("consider", "suppose", "note") and marketing words. A scan is not a tone review:
   it misses a sentence that is chatty, tutorial-like or promotional. Run a read-through pass, one agent per
   page, each reading the whole page against the voice rules and rewriting what does not read like an
   encyclopedia article (and cutting to length); software pages need it most. Then recheck footnote labels (every
   label used is defined and every definition used), orphan images and the hero placement. Read each claim a subagent marked
   unverified, and fix its citation or delete it. Check page `icon:` values are Octicon names.
3. Check every external link with a script that also detects Microwaves101 soft 404s (read the body for
   "could not be found"). Check that no image file is unreferenced and none is missing.
4. Look at a few thumbnails in both themes: `qlmanage -t -s 800 -o <dir> <file>.svg` writes a PNG. It rescales the
   SVG slightly and crops it, so the right edge looks cut off even when the SVG is fine; judge the layout, not
   the crop. In the light variant, `gen/guide_thumbnails.py` maps the palette to dark-on-light colors and tints
   any other very dark fill; a label that becomes unreadable there means a color is missing from `LIGHT`.
5. `just serve <port>`, and look at each page and card in the dark and light themes. If the port is busy,
   use another; don't kill what holds it.
6. Give the user the local URL, each source's license, and anything unverified.
