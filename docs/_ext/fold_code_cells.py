"""Fold every code cell's source in the HTML, so a reader sees the text and outputs first.

The source files stay unfolded: in JupyterLab and Jupytext a notebook's code is always visible. The
fold is the same `<details>` that myst-nb makes for a `hide-input` cell, with the same "Show code cell
source" prompt. A page or cell opts out:

- A page: add its docname to `fold_code_cells_exclude` in conf.py. Jupytext drops custom front matter
  keys when it formats a notebook, so the setting can't live in the page.
- A cell: tag it `show-input`.
"""

from __future__ import annotations

from docutils import nodes
from sphinx.transforms.post_transforms import SphinxPostTransform

# What the hide-input tag adds on top of a plain cell
_NEXT_MODE = {None: "input", "output": "input+output"}


class FoldCodeCells(SphinxPostTransform):
    """Give each code cell that shows its source a hide mode that hides the source."""

    # Before myst-nb's HideInputCells, which turns hide modes into <details>
    default_priority = 190
    formats = ("html",)

    def run(self, **kwargs):
        if self.env.docname in self.config.fold_code_cells_exclude:
            return
        config = self.env.mystnb_config
        for node in self.document.findall(nodes.container):
            if node.get("nb_element") != "cell_code" or "tag_show-input" in node["classes"]:
                continue
            if not node.children or node.children[0].get("nb_element") != "cell_code_source":
                continue
            mode = _NEXT_MODE.get(node.get("hide_mode"))
            if mode is None:  # already folds the source, or the whole cell
                continue
            node["hide_mode"] = mode
            node["prompt_show"] = config.code_prompt_show
            node["prompt_hide"] = config.code_prompt_hide


def setup(app):
    app.add_config_value("fold_code_cells_exclude", [], "env")
    app.add_post_transform(FoldCodeCells)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
