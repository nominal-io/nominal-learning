import pytest


def test_set_plotly_style_registers_the_template():
    pio = pytest.importorskip("plotly.io")
    from learning.style import TEMPLATE, set_plotly_style

    previous = pio.templates.default
    try:
        set_plotly_style()
        assert TEMPLATE in pio.templates
        assert pio.templates.default == f"plotly_white+{TEMPLATE}"
    finally:
        pio.templates.default = previous


def test_set_plotly_style_leaves_the_renderer_outside_a_docs_build(monkeypatch):
    pio = pytest.importorskip("plotly.io")
    from learning.style import DOCS_BUILD_VAR, set_plotly_style

    monkeypatch.delenv(DOCS_BUILD_VAR, raising=False)
    previous = (pio.templates.default, pio.renderers.default)
    try:
        set_plotly_style()
        assert pio.renderers.default == previous[1]
    finally:
        pio.templates.default, pio.renderers.default = previous


def test_docs_build_figures_load_plotly_without_mathjax(monkeypatch):
    pio = pytest.importorskip("plotly.io")
    go = pytest.importorskip("plotly.graph_objects")
    from learning.style import DOCS_BUILD_VAR, DOCS_RENDERER, set_plotly_style

    monkeypatch.setenv(DOCS_BUILD_VAR, "1")
    previous = (pio.templates.default, pio.renderers.default)
    try:
        set_plotly_style()
        assert pio.renderers.default == DOCS_RENDERER
        html = pio.renderers[DOCS_RENDERER].to_mimebundle(go.Figure(go.Scatter(y=[1, 2])).to_dict())["text/html"]
        assert "cdn.plot.ly" in html
        assert "tex-svg" not in html  # the MathJax 3 script plotly's notebook renderers add
    finally:
        pio.templates.default, pio.renderers.default = previous


def test_set_matplotlib_style_sets_the_colors():
    mpl = pytest.importorskip("matplotlib")
    from learning.style import COLORS, set_matplotlib_style

    with mpl.rc_context():
        set_matplotlib_style()
        assert mpl.rcParams["axes.prop_cycle"].by_key()["color"][0] == COLORS[0]
        assert mpl.rcParams["figure.facecolor"] == "none"
