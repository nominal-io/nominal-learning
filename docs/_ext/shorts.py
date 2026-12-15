"""{youtube-short}: a YouTube Short on a guide's page, as a card with the video's picture.

    ```{youtube-short} iigdy2egs6A
    :title: Carpet plots, explained
    :length: 2:17
    :uploaded: 2026-12-14T06:40:04-08:00
    :description: How to read a carpet plot, with NASA's Helios solar aircraft as the example.
    ```

The argument is the video's id, from its URL. The picture is `_static/shorts/<id>.jpg`, 540×960, a copy of
YouTube's `https://i.ytimg.com/vi/<id>/oar2.jpg`. The page loads nothing from YouTube until the reader presses
play: `_static/shorts.js` then puts the player in the picture's place. Without JavaScript, the picture links to
the video on YouTube. `_static/shorts.css` styles the card.

With `:uploaded:` and `:description:`, the card also carries the video as schema.org `VideoObject` JSON-LD,
which search engines need to list the page as a video result. `:uploaded:` is the date and time YouTube
gives as the video's `uploadDate`, with its UTC offset.
"""

import json
import re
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
    option_spec = {
        "title": directives.unchanged_required,
        "length": directives.unchanged,
        "uploaded": directives.unchanged,
        "description": directives.unchanged,
    }

    def run(self):
        video = self.arguments[0]
        if not (Path(self.env.srcdir) / "_static" / "shorts" / f"{video}.jpg").exists():
            logger.warning("no picture _static/shorts/%s.jpg for this short", video, location=self.get_location())
        if "title" not in self.options:
            logger.warning("a {youtube-short} needs a :title:", location=self.get_location())
        options = {name: self.options.get(name, "") for name in self.option_spec}
        if options["uploaded"] and not re.fullmatch(_ISO_8601, options["uploaded"]):
            logger.warning(":uploaded: must look like 2026-01-01T12:00:00+00:00", location=self.get_location())
            options["uploaded"] = ""
        if options["length"] and not re.fullmatch(r"\d+:[0-5]\d", options["length"]):
            logger.warning(":length: must look like 2:17", location=self.get_location())
            options["length"] = ""
        return [short_node(video=video, **options)]


_ISO_8601 = r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(Z|[+-]\d\d:\d\d)"


def _json_ld(node) -> str:
    """The video as schema.org JSON-LD, or nothing without the upload date and description it needs."""
    if not (node["title"] and node["uploaded"] and node["description"]):
        return ""
    video = node["video"]
    data = {
        "@context": "https://schema.org",
        "@type": "VideoObject",
        "name": node["title"],
        "description": node["description"],
        "thumbnailUrl": [f"https://i.ytimg.com/vi/{video}/oar2.jpg", f"https://i.ytimg.com/vi/{video}/hqdefault.jpg"],
        "uploadDate": node["uploaded"],
        "contentUrl": f"https://www.youtube.com/shorts/{video}",
        "embedUrl": f"https://www.youtube-nocookie.com/embed/{video}",
        "publisher": {"@type": "Organization", "name": "Nominal", "url": "https://nominal.io"},
    }
    if node["length"]:
        minutes, seconds = node["length"].split(":")
        data["duration"] = f"PT{int(minutes)}M{int(seconds)}S"
    body = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/ld+json">{body}</script>'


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
        + _json_ld(node)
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
