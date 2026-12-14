"""{youtube-short}: a YouTube Short on a guide's page, as a card with the video's picture.

    ```{youtube-short} iigdy2egs6A
    :title: Carpet plots, explained
    :length: 2:17
    ```

The argument is the video's id, from its URL. The picture is `_static/shorts/<id>.jpg`, 540×960, a copy of
YouTube's `https://i.ytimg.com/vi/<id>/oar2.jpg`. The page loads nothing from YouTube until the reader presses
play: `_static/shorts.js` then puts the player in the picture's place. Without JavaScript, the picture links to
the video on YouTube. `_static/shorts.css` styles the card.
"""

from html import escape
from pathlib import Path

from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective
from sphinx.util.osutil import relative_uri

logger = logging.getLogger(__name__)


class short_node(nodes.General, nodes.Element):
    pass


class YouTubeShort(SphinxDirective):
    required_arguments = 1
    option_spec = {"title": directives.unchanged_required, "length": directives.unchanged}

    def run(self):
        video = self.arguments[0]
        if not (Path(self.env.srcdir) / "_static" / "shorts" / f"{video}.jpg").exists():
            logger.warning("no picture _static/shorts/%s.jpg for this short", video, location=self.get_location())
        if "title" not in self.options:
            logger.warning("a {youtube-short} needs a :title:", location=self.get_location())
        return [short_node(video=video, title=self.options.get("title", ""), length=self.options.get("length", ""))]


def _visit_html(self, node):
    video, title = escape(node["video"], quote=True), escape(node["title"], quote=True)
    picture = relative_uri(self.builder.get_target_uri(self.builder.current_docname), f"_static/shorts/{video}.jpg")
    url = f"https://www.youtube.com/shorts/{video}"
    kicker = "Video" + (f" · {escape(node['length'])}" if node["length"] else "")
    self.body.append(
        f'<div class="yt-short" data-yt-short="{video}" data-title="{title}">'
        f'<a class="yt-short-thumb" href="{url}" aria-label="Play the video: {title}">'
        f'<img src="{picture}" alt="" width="540" height="960" loading="lazy">'
        '<span class="yt-short-play" aria-hidden="true"></span></a>'
        f'<div class="yt-short-text"><p class="yt-short-kicker">{kicker}</p>'
        f'<p class="yt-short-title">{title}</p>'
        f'<p>Watch the short version of this guide here, or <a href="{url}">on YouTube</a>.</p></div></div>'
    )
    raise nodes.SkipNode


def _visit_other(self, node):
    raise nodes.SkipNode


def setup(app):
    app.add_node(
        short_node,
        html=(_visit_html, None),
        latex=(_visit_other, None),
        text=(_visit_other, None),
        man=(_visit_other, None),
        texinfo=(_visit_other, None),
    )
    app.add_directive("youtube-short", YouTubeShort)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
