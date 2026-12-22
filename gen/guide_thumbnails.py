"""Draw the thumbnails on the guides' cards, as SVGs in ``docs/_static/thumbnails/``.

Run with ``just gen-thumbnails``. Every plot and diagram is drawn as vector graphics, so it is sharp
at any size. Spectrograms are rendered at 1600 x 1000 pixels (twice a card's width on a high-density
screen) and embedded in their SVG, with their axes and traces drawn over them as vectors. The data
is made up and seeded, so rerunning the script reproduces the files. Only NumPy is needed.

Two thumbnails are SVGs drawn by hand and kept as they are: bus-protocols and what-is-a-plc.
Three thumbnails are photographs, not drawings, and are PNG files kept as they are: bench-bringup,
leak-check and telemetry-ingestion. Each article has one thumbnail, used by the guides page and by
its category page alike.

Each thumbnail has a light-theme version, ``<name>-light.svg`` or ``<name>-light.png``. A drawing is
made in the dark palette, then its colors are remapped for a light page (see ``light_color``), and
its spectrograms use a light colormap. A photograph is lightened (see ``light_photo``). The script also
writes ``docs/_static/thumbnails-light.css``, which shows the light file on a light page.
"""

from __future__ import annotations

import base64
import colorsys
import html
import re
import struct
import zlib
from collections.abc import Callable
from pathlib import Path

import numpy as np

OUT = Path(__file__).parent.parent / "docs" / "_static" / "thumbnails"
LIGHT_CSS = OUT.parent / "thumbnails-light.css"
HAND_DRAWN = (
    "bus-protocols",
    "what-is-a-plc",
    "voltage-current-resistance",
    "series-and-parallel-circuits",
    "circuit-analysis",
    "capacitors-and-inductors",
    "ac-circuits-and-phasors",
    "impedance-and-resonance",
    "diodes-and-rectifiers",
    "transistors",
    "operational-amplifiers",
    "logic-gates",
    "instrumentation-diagrams",
    "pressure-measurement",
    "level-measurement",
    "temperature-measurement",
    "flow-measurement",
    "control-valves",
    "vibration-measurement",
    "conductivity-and-ph",
)  # SVGs drawn by hand, not by this script; it only lightens them
PHOTOS = ("bench-bringup", "leak-check", "telemetry-ingestion")
W, H = 800, 500  # 16:10

INK = "#f2f5fb"
MUTE = "#8e9ab5"
EDGE = "#c5cbd8"
CYAN = "#12e6ff"
YELLOW = "#ffe01a"
AMBER = "#ffb000"
GREEN = "#4cff5c"
MAGENTA = "#d56bff"
RED = "#ff4a3d"
BLUE = "#27b5f5"
SANS = "Inter, system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

JET = [
    (0, (5, 12, 92)),
    (0.3, (16, 48, 205)),
    (0.5, (12, 140, 240)),
    (0.66, (28, 214, 218)),
    (0.8, (255, 228, 40)),
    (1, (255, 64, 24)),
]


# The spectrogram colormap on a light page: the floor is near white instead of navy.
LIGHT_JET = [
    (0, (236, 241, 249)),
    (0.3, (150, 185, 235)),
    (0.5, (40, 130, 225)),
    (0.66, (20, 190, 180)),
    (0.8, (250, 190, 20)),
    (1, (225, 40, 20)),
]


def _rng(name: str) -> np.random.Generator:
    return np.random.default_rng(sum(map(ord, name)))


def _map(v, lo, hi, a, b):
    """Map values from [lo, hi] to [a, b]."""
    return a + (np.asarray(v, dtype=float) - lo) / (hi - lo) * (b - a)


def indexed_png_uri(index: np.ndarray, palette: np.ndarray) -> str:
    """Encode an (h, w) array of palette indices as an 8-bit PNG data URI, with no imaging library."""
    h, w = index.shape
    raw = b"".join(b"\x00" + index[y].astype(np.uint8).tobytes() for y in range(h))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 3, 0, 0, 0))
        + chunk(b"PLTE", palette.astype(np.uint8).tobytes())
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )
    return "data:image/png;base64," + base64.b64encode(png).decode()


def jet_palette(light: bool = False) -> np.ndarray:
    """Return a 256-entry RGB palette that follows the classic jet colormap, or its light version."""
    stops = LIGHT_JET if light else JET
    pos = [p for p, _ in stops]
    cols = np.array([c for _, c in stops], dtype=float)
    v = np.linspace(0, 1, 256)
    return np.stack([np.interp(v, pos, cols[:, k]) for k in range(3)], axis=-1)


def light_color(hex_color: str) -> str:
    """Remap a color of the dark panels for a light panel.

    A dark color (a panel, its edge) becomes a light one, and a light neutral (text, lines) becomes
    dark. A bright color keeps its hue but gets darker, so it holds against white.
    """
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))
    hue, lum, sat = colorsys.rgb_to_hls(r, g, b)
    vivid = colorsys.rgb_to_hsv(r, g, b)[1]  # HLS saturation is high for near-white, so ask HSV
    if lum < 0.3:
        lum, sat = 1 - 0.9 * lum, sat * 0.6
    elif vivid < 0.35:
        lum = 1 - lum
    else:
        lum = min(0.42, max(0.3, lum - 0.22))
    r, g, b = colorsys.hls_to_rgb(hue, lum, sat)
    return f"#{round(r * 255):02x}{round(g * 255):02x}{round(b * 255):02x}"


def lighten_svg(svg: str) -> str:
    """Remap every color in an SVG's markup with ``light_color``."""
    # embedded spectrograms are base64, which has no "#", so only colors match
    return re.sub(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", lambda m: light_color(m.group()), svg)


class Svg:
    """A small SVG builder: a dark panel with a faint dashed grid, and helpers for drawing on it."""

    def __init__(self, grid: bool = True, scale: float = 1.0, light: bool = False) -> None:
        self.scale = scale
        self.light = light
        self.defs: list[str] = []
        self.body: list[str] = []
        self.back: list[str] = []
        self._n = 0
        gw, gh = W / scale, H / scale
        if grid:
            step = 80 / scale
            x = step
            while x < gw:
                self.back.append(
                    f'<path d="M{x:.1f} 0V{gh:.1f}" stroke="#fff" stroke-opacity=".07" stroke-dasharray="3 7"/>'
                )
                x += step
            y = step
            while y < gh:
                self.back.append(
                    f'<path d="M0 {y:.1f}H{gw:.1f}" stroke="#fff" stroke-opacity=".07" stroke-dasharray="3 7"/>'
                )
                y += step

    def uid(self, prefix: str = "u") -> str:
        """Draw or emit a uid element."""
        self._n += 1
        return f"{prefix}{self._n}"

    def add(self, markup: str) -> None:
        """Draw or emit a add element."""
        self.body.append(markup)

    def rect(self, x, y, w, h, stroke=MUTE, fill="none", r=10, sw=2.5, op=1.0) -> None:
        """Draw or emit a rect element."""
        self.add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>'
        )

    def circle(self, x, y, r, fill="none", stroke="none", sw=2, op=1.0) -> None:
        """Draw or emit a circle element."""
        self.add(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}" opacity="{op}"/>'
        )

    def line(self, x1, y1, x2, y2, color=MUTE, sw=2.5, dash="", op=1.0, arrow=False) -> None:
        """Draw or emit a line element."""
        d = f' stroke-dasharray="{dash}"' if dash else ""
        m = ' marker-end="url(#arrow)"' if arrow else ""
        self.add(
            f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{color}" stroke-width="{sw}" fill="none" '
            f'opacity="{op}" stroke-linecap="round"{d}{m}/>'
        )

    def text(self, x, y, s, size=26, color=INK, anchor="start", weight=500, op=1.0) -> None:
        """Draw or emit a text element."""
        s = s.replace("&", "&amp;")
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{SANS}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}" opacity="{op}">{s}</text>'
        )

    def poly(self, xs, ys, color=CYAN, sw=4, op=1.0, dash="", fill="none") -> None:
        """Draw or emit a poly element."""
        pts = " L".join(f"{x:.1f} {y:.1f}" for x, y in zip(xs, ys, strict=True))
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<path d="M{pts}" fill="{fill}" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round" '
            f'stroke-linecap="round" opacity="{op}"{d}/>'
        )

    def path(self, d: str, fill="none", stroke="none", sw=2, op=1.0, extra="") -> None:
        """Draw or emit a path element."""
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}" {extra}/>')

    def raster(self, index: np.ndarray, x, y, w, h) -> None:
        """Embed a picture of palette indices (see jet_palette), drawn into a box of w x h."""
        self.add(
            f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none" '
            f'href="{indexed_png_uri(index, jet_palette(self.light))}"/>'
        )

    def vgrad(self, top: str, bottom: str) -> str:
        """Draw or emit a vgrad element."""
        i = self.uid("v")
        self.defs.append(
            f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{bottom}"/></linearGradient>'
        )
        return f"url(#{i})"

    def render(self) -> str:
        """Draw or emit a render element."""
        sc = f' transform="scale({self.scale})"' if self.scale != 1 else ""
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>'
            f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0e1626"/>'
            f'<stop offset="1" stop-color="#070b14"/></linearGradient>'
            f'<marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" '
            f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="{INK}"/></marker>'
            f'{"".join(self.defs)}</defs><rect width="{W}" height="{H}" fill="url(#bg)"/>'
            f"<g{sc}>{''.join(self.back)}{''.join(self.body)}</g></svg>\n"
        )
        if self.light:
            svg = lighten_svg(svg)
        return svg


def _frame(s: Svg) -> None:
    """The thin rounded edge that the diagrams' panels have."""
    s.rect(5, 5, W - 10, H - 10, "#1c2740", "none", 14, 2)


# -- Plots ------------------------------------------------------------------------------------------
def introduction_to_measurement(s: Svg) -> None:
    """A sine wave on a grid."""
    x = np.linspace(-10, 800, 500)
    s.poly(x, 240 - 95 * np.sin((x - 80) / 170 * 2 * np.pi + np.pi / 2), YELLOW, 7)


def alarms(s: Svg) -> None:
    """A signal rising past its limit, a steady one, and a digital state, with a warning icon."""
    g = _rng("alarms")
    x = np.linspace(24, 790, 380)
    hump = 172 - 100 * np.exp(-(((x - 548) / 62) ** 2)) - 30 * np.exp(-(((x - 362) / 22) ** 2))
    s.poly(np.r_[x, x[::-1]], np.r_[hump, np.full(x.size, 188.0)], "none", 0, fill="#7a1f1a", op=0.55)
    s.poly(x, hump + g.normal(0, 3.5, x.size), RED, 5)
    s.poly(x, 300 + 13 * np.sin(x / 55) + g.normal(0, 5, x.size), GREEN, 5)
    s.poly([24, 182, 182, 626, 626, 706, 706, 790], [456, 456, 410, 410, 456, 456, 410, 410], AMBER, 7)
    s.path("M726 52L778 142H674Z", fill=RED, stroke=RED, sw=8, extra='stroke-linejoin="round"')
    s.text(726, 128, "!", 62, INK, "middle", 800)
    s.line(34, 40, 34, 470, INK, 2, op=0.25)


def can_bus(s: Svg) -> None:
    """A digital waveform: a green square wave."""
    xs = [24, 150, 280, 365, 445, 525, 600, 680, 790]
    ys = [432, 345, 432, 345, 432, 345, 432, 345]
    px, py = [xs[0]], [ys[0]]
    for k, y in enumerate(ys):
        px += [xs[k], xs[k + 1]]
        py += [y, y]
    s.poly(px[1:], py[1:], GREEN, 7)
    _frame(s)


def frequency_domain(s: Svg) -> None:
    """A spectrum: a noise floor under one strong peak."""
    g = _rng("fft")
    x = np.linspace(30, 800, 700)
    y = 412 + g.normal(0, 7, x.size) - 360 * np.exp(-(((x - 332) / 7.5) ** 2)) - 30 * np.exp(-(((x - 332) / 22) ** 2))
    s.poly(x, y, CYAN, 6)
    _frame(s)


def smith_chart(s: Svg) -> None:
    """A Smith chart: resistance circles and reactance arcs, with a sweep curving through the center."""
    cx, cy, radius = 400, 250, 205

    def draw(z, color, sw, op=1.0):
        g = (z - 1) / (z + 1)  # the reflection coefficient of each normalized impedance
        s.poly(cx + radius * g.real, cy - radius * g.imag, color, sw, op)

    x = np.tan(np.linspace(-np.pi / 2, np.pi / 2, 201)[1:-1])
    for r in (0.2, 0.5, 1, 2, 5):
        draw(r + 1j * x, MUTE, 2, 0.55)
    for b in (0.2, 0.5, 1, 2, 5):
        for sign in (1, -1):
            draw(np.geomspace(1e-3, 1e3, 200) + sign * 1j * b, MUTE, 2, 0.55)
    s.line(cx - radius, cy, cx + radius, cy, MUTE, 2, op=0.55)
    s.circle(cx, cy, radius, stroke=EDGE, sw=3)
    # A matched load swept in frequency: a loop that passes through the center
    w = np.linspace(0.8, 1.2, 200)
    load = 0.4 + 1j * (2.5 * w - 3.2 / w)
    draw(1 / (1 / (load + 0.9j * w) + 1.22j * w), CYAN, 6)
    s.circle(cx, cy, 9, fill=YELLOW)
    _frame(s)


def measurement_quality(s: Svg) -> None:
    """Readings on a straight line."""
    x = np.linspace(52, 756, 21)
    y = _map(x, 52, 756, 438, 70)
    s.line(52, 438, 756, 70, CYAN, 6)
    for xi, yi in zip(x, y, strict=True):
        s.circle(xi, yi, 13, CYAN, "#9ff6ff", 3)
    s.line(20, 472, 780, 472, EDGE, 3, op=0.7)


def network_performance(s: Svg) -> None:
    """A noisy throughput trace."""
    g = _rng("net")
    x = np.linspace(76, 786, 190)
    s.poly(x, 178 + 26 * np.sin(x / 36) + g.normal(0, 22, x.size), BLUE, 6)
    s.line(50, 40, 50, 450, INK, 2, op=0.25)
    _frame(s)


def pid_control(s: Svg) -> None:
    """Step responses of three controllers: one overshoots, two settle smoothly."""
    t = np.linspace(0, 10, 500)
    x = _map(t, 0, 10, 55, 780)

    def second_order(zeta: float, wn: float) -> np.ndarray:
        wd = wn * np.sqrt(1 - zeta**2)
        return 1 - np.exp(-zeta * wn * t) * (np.cos(wd * t) + zeta / np.sqrt(1 - zeta**2) * np.sin(wd * t))

    slow = 1 - np.exp(-0.62 * t) * (1 + 0.62 * t)  # critically damped
    for v, c in ((slow, YELLOW), (second_order(0.8, 1.15), AMBER), (second_order(0.4, 1.18), CYAN)):
        s.poly(x, _map(v, 0, 1, 455, 140), c, 8)
    _frame(s)


def pid_tuning(s: Svg) -> None:
    """A step response with dead time, and its steepest tangent down to the time axis."""
    t = np.linspace(0, 10, 400)
    y = np.where(t < 1.5, 0.0, 1 - np.exp(-(t - 1.5) / 2.6))
    x = _map(t, 0, 10, 90, 760)
    s.line(90, 400, 760, 400, INK, 2.5)
    s.line(90, 400, 90, 80, INK, 2.5)
    s.line(90, 130, 760, 130, MUTE, 3, "10 8")
    s.poly(x, _map(y, 0, 1, 400, 130), CYAN, 8)
    tangent = np.array([0.6, 4.1])
    s.poly(_map(tangent, 0, 10, 90, 760), _map((tangent - 1.5) / 2.6, 0, 1, 400, 130), AMBER, 5, dash="14 10")
    s.circle(float(_map(1.5, 0, 10, 90, 760)), 400, 11, AMBER, INK, 3)
    _frame(s)


def rtd_wiring(s: Svg) -> None:
    """Three RTD circuits, with two, three and four lead wires from an instrument to a resistor."""
    for row, wires in enumerate((2, 3, 4)):
        y = 95 + row * 155
        s.rect(60, y - 50, 150, 100, EDGE, "#1b2434", 12, 5)
        s.text(135, y + 14, f"{wires}-wire", 34, INK, "middle", 600)
        zig = np.arange(9)
        s.poly(680 + 22 * (zig % 2) - 11, y - 44 + 11 * zig, YELLOW, 6)
        offsets = {2: (-44, 44), 3: (-44, -22, 44), 4: (-44, -22, 22, 44)}[wires]
        for offset in offsets:
            end = y - 44 if offset < 0 else y + 44
            sense = abs(offset) == 22
            s.path(
                f"M210 {y + offset}H{620 if sense else 680}V{end}H680",
                stroke=MUTE if sense else CYAN,
                sw=4 if sense else 5,
            )
    _frame(s)


def cold_junction_compensation(s: Svg) -> None:
    """A thermocouple's two wires from a hot junction to a terminal block with its own sensor."""
    s.path("M150 250L560 150", stroke=YELLOW, sw=7)
    s.path("M150 250L560 350", stroke=CYAN, sw=7)
    s.circle(150, 250, 26, AMBER, INK, 4)
    s.rect(560, 90, 170, 320, EDGE, "#1b2434", 14, 6)
    for y in (150, 350):
        s.circle(600, y, 16, "#0f2a33", INK, 4)
    s.circle(690, 250, 18, GREEN, INK, 4)
    s.line(600, 150, 600, 350, MUTE, 3, "8 8")
    _frame(s)


def time_series_data(s: Svg) -> None:
    """Three channels on one time axis: two noisy signals above a stepped one."""
    g = _rng("tsd")
    x = np.linspace(6, 794, 330)
    spikes = np.where(np.sin(x / 7.5) > 0.55, 1.0, 0.0)
    s.poly(x, 118 + 20 * np.sin(x / 9) - 36 * spikes * (0.5 + g.random(x.size)) + g.normal(0, 8, x.size), CYAN, 5)
    s.line(0, 190, 800, 190, INK, 2, op=0.25)
    s.poly(x, 275 + 18 * np.sin(x / 8 + 2) + g.normal(0, 9, x.size), AMBER, 5)
    s.line(0, 356, 800, 356, INK, 2, op=0.25)
    xs = [8, 80, 80, 140, 140, 200, 200, 290, 290, 350, 350, 420, 420, 480, 480, 560, 560, 640, 640, 770]
    ys = [420, 420, 460, 460, 425, 425, 450, 450, 400, 400, 440, 440, 395, 395, 430, 430, 392, 392, 405, 405]
    s.poly(xs, ys, MAGENTA, 6)


# -- Diagrams ---------------------------------------------------------------------------------------
def data_provenance(s: Svg) -> None:
    """A dataset, with an arrow to the result it produces."""
    s.rect(26, 166, 350, 168, EDGE, "#14243a", 22, 5)
    s.text(201, 268, "Dataset", 50, INK, "middle", 500)
    s.line(412, 250, 502, 250, INK, 6, arrow=True)
    s.rect(526, 166, 280, 168, GREEN, "#10321c", 22, 5)
    s.text(666, 268, "Result", 50, INK, "middle", 500)
    _frame(s)


def _rack(s: Svg, x: float, y: float, w: float, h: float, lights: bool = False) -> None:
    """Four I/O modules in a rack, with status lights on two of them."""
    body = s.vgrad("#d3d8e2", "#8a91a0")
    s.rect(x, y, w, h, EDGE, body, 10, 4)
    mw = (w - 16) / 4
    for k in range(4):
        mx = x + 8 + k * mw
        s.rect(mx + 3, y + 10, mw - 6, h - 20, "#3b4453", "#252c38", 5, 2)
        s.rect(mx + mw / 2 - 7, y + 24, 14, h * 0.42, GREEN if (lights and k in (1, 3)) else "#3a4456", "none", 4, 0)
        for j in range(3):
            s.circle(mx + mw / 2, y + h * 0.72 + j * 13, 4, GREEN if (lights and (j + k) % 2) else "#8a98ae")


def distributed_control(s: Svg) -> None:
    """A panel PC above three controllers, each reached by its own link."""
    s.rect(290, 28, 240, 150, "#4b5568", "#262d3b", 14, 4)  # the bezel
    s.rect(306, 44, 208, 118, EDGE, "#0f2a33", 6, 2)  # the screen
    s.poly([318, 350, 382, 420, 470, 500], [140, 112, 126, 84, 98, 70], CYAN, 4)
    for k, c in enumerate((GREEN, GREEN, AMBER)):
        s.rect(322 + k * 34, 58, 24, 12, c, c, 3, 0)
    s.circle(410, 170, 3, "#8a98ae")  # the power light
    s.line(410, 178, 410, 236, CYAN, 7)
    s.line(160, 236, 660, 236, CYAN, 7)
    for cx in (160, 410, 660):
        s.line(cx, 236, cx, 290, CYAN, 7, arrow=True)
    _rack(s, 70, 318, 190, 128)
    _rack(s, 316, 318, 190, 128, lights=True)
    _rack(s, 562, 318, 190, 128)
    _frame(s)


def engineering_data(s: Svg) -> None:
    """A database with an arrow to a chart."""
    cx, top, w, h, ry = 170, 150, 190, 205, 32
    for d in (
        f"M{cx - w / 2} {top + ry}V{top + h - ry}A{w / 2} {ry} 0 0 0 {cx + w / 2} {top + h - ry}V{top + ry}",
        f"M{cx - w / 2} {top + h / 2}A{w / 2} {ry} 0 0 0 {cx + w / 2} {top + h / 2}",
    ):
        s.path(d, stroke=INK, sw=12, extra='stroke-linecap="round"')
    s.add(f'<ellipse cx="{cx}" cy="{top + ry}" rx="{w / 2}" ry="{ry}" fill="none" stroke="{INK}" stroke-width="12"/>')
    s.line(304, 250, 486, 250, INK, 7, arrow=True)
    s.rect(516, 150, 224, 206, EDGE, "#16233a", 16, 5)
    for k, v in enumerate((38, 74, 112, 112)):
        s.rect(556 + k * 42, 318 - v, 26, v, "#dfe4ee", "#dfe4ee", 3, 0)
    _frame(s)


def matlab_lakehouse(s: Svg) -> None:
    """A matrix, with an arrow to a database."""
    for d in ("M96 150H66V356H96", "M254 150H284V356H254"):
        s.path(d, stroke=INK, sw=10, extra='stroke-linecap="round" stroke-linejoin="round"')
    for row in range(3):
        for col, color in enumerate((CYAN, AMBER, MAGENTA)):
            s.rect(104 + col * 50, 180 + row * 54, 34, 34, color, color, 6, 0)
    s.line(324, 253, 486, 253, INK, 7, arrow=True)
    cx, top, w, h, ry = 630, 150, 190, 205, 32
    for d in (
        f"M{cx - w / 2} {top + ry}V{top + h - ry}A{w / 2} {ry} 0 0 0 {cx + w / 2} {top + h - ry}V{top + ry}",
        f"M{cx - w / 2} {top + h / 2}A{w / 2} {ry} 0 0 0 {cx + w / 2} {top + h / 2}",
    ):
        s.path(d, stroke=INK, sw=12, extra='stroke-linecap="round"')
    s.add(f'<ellipse cx="{cx}" cy="{top + ry}" rx="{w / 2}" ry="{ry}" fill="none" stroke="{INK}" stroke-width="12"/>')
    _frame(s)


def labview_lakehouse(s: Svg) -> None:
    """Two wired blocks of a block diagram, with an arrow to a database."""
    s.rect(60, 150, 96, 96, CYAN, "#0f2a3a", 12, 6)
    s.rect(196, 260, 96, 96, AMBER, "#33260a", 12, 6)
    s.poly([156, 244, 244], [198, 198, 260], MAGENTA, 6)
    s.poly([108, 108, 196], [246, 308, 308], GREEN, 6, dash="10 8")
    s.line(324, 253, 486, 253, INK, 7, arrow=True)
    cx, top, w, h, ry = 630, 150, 190, 205, 32
    for d in (
        f"M{cx - w / 2} {top + ry}V{top + h - ry}A{w / 2} {ry} 0 0 0 {cx + w / 2} {top + h - ry}V{top + ry}",
        f"M{cx - w / 2} {top + h / 2}A{w / 2} {ry} 0 0 0 {cx + w / 2} {top + h / 2}",
    ):
        s.path(d, stroke=INK, sw=12, extra='stroke-linecap="round"')
    s.add(f'<ellipse cx="{cx}" cy="{top + ry}" rx="{w / 2}" ry="{ry}" fill="none" stroke="{INK}" stroke-width="12"/>')
    _frame(s)


def communications(s: Svg) -> None:
    """A PLC and a switch, with a device on each of the three industrial Ethernet protocols."""
    s.rect(36, 186, 140, 128, CYAN, "#0f2a33", 14, 6)
    s.text(106, 262, "PLC", 44, INK, "middle", 600)
    s.line(176, 250, 256, 250, INK, 6)
    s.rect(256, 200, 120, 100, EDGE, "#1b2434", 12, 5)
    for k in range(4):
        s.rect(272 + k * 24, 262, 16, 16, GREEN, GREEN, 3, 0)
    s.text(316, 244, "Switch", 24, INK, "middle", 500)
    for y, proto, kind in ((44, "Modbus TCP", "Sensor"), (194, "EtherNet/IP", "Drive"), (344, "PROFINET", "I/O rack")):
        s.line(376, 250, 500, y + 56, INK, 5, arrow=True)
        s.rect(500, y, 270, 112, EDGE, "#161e2e", 16, 5)
        s.text(635, y + 56, proto, 36, INK, "middle", 500)
        s.text(635, y + 90, kind, 24, MUTE, "middle", 400)
    _frame(s)


def choosing_an_industrial_communication_protocol(s: Svg) -> None:
    """A drive, a PLC, an HMI and a SCADA system in a chain, with the kind of exchange under each."""
    stages = (("Drive", "cyclic I/O"), ("PLC", "setpoints"), ("HMI", "operator"), ("SCADA", "trends"))
    for k, (name, job) in enumerate(stages):
        x = 34 + k * 190
        if k:
            s.line(x - 34, 230, x - 8, 230, INK, 5, arrow=True)
        s.rect(x, 170, 156, 120, CYAN if k == 0 else EDGE, "#0f2a33" if k == 0 else "#161e2e", 14, 5)
        s.text(x + 78, 243, name, 36, INK, "middle", 600)
        s.text(x + 78, 334, job, 24, MUTE, "middle", 400)
    _frame(s)


def systems_engineering(s: Svg) -> None:
    """Two subsystems that meet at an interface control document."""
    for x, name in ((44, "A"), (556, "B")):
        s.rect(x, 170, 200, 160, EDGE, "#1b2434", 16, 6)
        s.text(x + 100, 276, name, 80, INK, "middle", 600)
    s.line(244, 250, 330, 250, CYAN, 6, arrow=True)
    s.line(556, 250, 470, 250, CYAN, 6, arrow=True)
    s.rect(330, 120, 140, 260, CYAN, "#0f2a33", 12, 6)
    for k in range(4):
        s.line(352, 156 + k * 26, 448 - (k % 2) * 22, 156 + k * 26, MUTE, 5)
    s.text(400, 330, "ICD", 46, INK, "middle", 600)
    _frame(s)


def introduction_to_control(s: Svg) -> None:
    """A feedback loop: r(t) meets the measurement at a sum, and drives C(s) then G(s)."""
    s.text(46, 192, "r(t)", 46, INK, weight=600)
    s.line(40, 244, 148, 244, INK, 5, arrow=True)
    s.circle(190, 244, 38, "none", INK, 5)
    s.text(96, 222, "+", 34, INK)
    s.text(150, 298, "−", 44, INK)
    s.line(230, 244, 252, 244, INK, 5)
    s.rect(260, 176, 186, 130, CYAN, "#0f2a33", 14, 7)
    s.text(353, 258, "C(s)", 48, INK, "middle", 500)
    s.line(446, 244, 504, 244, INK, 5, arrow=True)
    s.rect(512, 176, 180, 130, EDGE, "#1b2434", 14, 6)
    s.text(602, 258, "G(s)", 48, INK, "middle", 500)
    s.line(692, 244, 790, 244, INK, 5, arrow=True)
    s.path("M742 244V404H190V288", stroke=INK, sw=5, extra='marker-end="url(#arrow)"')
    s.circle(742, 244, 8, INK)
    _frame(s)


def opc_ua(s: Svg) -> None:
    """An OPC UA address space as a tree of folders and variables."""
    s.circle(92, 70, 33, "#28c4e6")
    s.path("M76 62L92 84L110 54", stroke="#0b2a38", sw=6, extra='stroke-linecap="round" stroke-linejoin="round"')
    s.text(158, 90, "OPC UA", 52, INK, weight=500)
    for x, y, name in ((84, 170, "Objects"), (162, 262, "TestStand")):
        s.path(
            f"M{x - 16} {y - 14}l12 12l12 -12", stroke=INK, sw=6, extra='stroke-linecap="round" stroke-linejoin="round"'
        )
        s.path(f"M{x + 22} {y - 22}h30l9 12h38v52h-77z", fill="#ffd24d")
        s.text(x + 124, y + 22, name, 50, INK, weight=500)
    for y in (330, 430):
        s.rect(262, y, 52, 52, GREEN, GREEN, 8, 0)


def scpi_cheat_sheet(s: Svg) -> None:
    """A SCPI exchange: commands sent to an instrument, and its answers."""
    s.rect(60, 60, 680, 380, MUTE, "#0f1a30", 16, 2.5)
    lines = (
        ("→", "*IDN?", INK),
        ("←", "ACME,PSU-30,0,1.0", GREEN),
        ("→", "VOLT 12;:OUTP ON", INK),
        ("→", "MEAS:VOLT?", INK),
        ("←", "11.998", GREEN),
        ("→", "SYST:ERR?", INK),
        ("←", '0,"No error"', GREEN),
    )
    for i, (arrow, text, color) in enumerate(lines):
        y = 122 + i * 48
        s.add(
            f'<text x="96" y="{y}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" '
            f'font-size="34" font-weight="600" fill="{color}">{arrow} {html.escape(text)}</text>'
        )


def live_dashboard_dash(s: Svg) -> None:
    """A front panel: a chart where a trace follows a dashed setpoint until it limits, above two knobs."""
    # (time, volts): the setpoint steps, and the supply follows it up to its 10 V limit.
    steps = [(0, 5), (2, 5), (2, 8), (4.5, 8), (4.5, 12), (7, 12), (7, 3), (8.8, 3), (8.8, 6), (10, 6)]
    t = np.array([p[0] for p in steps], dtype=float)
    v = np.array([p[1] for p in steps], dtype=float)
    x = _map(t, 0, 10, 80, 720)
    s.rect(60, 50, 680, 250, MUTE, "#0f1a30", 12, 2.5)
    s.poly([80, 720], _map(np.array([5.0, 5.0]), 0, 13, 285, 65), GREEN, 5)
    s.poly(x, _map(v, 0, 13, 285, 65), YELLOW, 4, dash="12 10")
    s.poly(x, _map(np.minimum(v, 10), 0, 13, 285, 65), CYAN, 7)
    # Two knobs, each with its pointer dot, and a lit lamp.
    for cx, color, angle in ((170, CYAN, -0.6), (350, MUTE, -1.9)):
        s.circle(cx, 385, 52, "none", MUTE, 3)
        s.circle(cx, 385, 38, color)
        s.circle(cx + 24 * np.cos(angle), 385 + 24 * np.sin(angle), 6, "#0e1626")
    s.rect(480, 355, 150, 60, MUTE, "#0f1a30", 8, 2.5)
    s.circle(690, 385, 12, YELLOW)
    _frame(s)


# -- Spectrograms, with traces over them ------------------------------------------------------------
def _spectrogram(
    rows: int, cols: int, floor: float, bands: list[tuple[float, float, float, float]], name: str
) -> np.ndarray:
    """Power over time (rows) and frequency (columns), as palette indices.

    A band is (center, width, strength, beading): its center and width as shares of the columns, how
    far it rises above the floor, and how much each row's strength varies, in beads along it.
    """
    g = _rng(name)
    x = np.linspace(0, 1, cols)
    t = np.arange(rows)
    power = floor + 0.06 * g.standard_normal((rows, cols))
    for center, width, strength, beading in bands:
        beads = 1 - beading + beading * (0.5 + 0.5 * np.cos(t / rows * 2 * np.pi * 13 + g.random() * 6))
        beads = beads * (0.75 + 0.25 * g.random(rows))
        power += strength * beads[:, None] * np.exp(-(((x - center) / width) ** 2))[None, :]
    return np.clip(power * 255, 0, 255).astype(np.uint8)


def flight_sdr(s: Svg) -> None:
    """A waterfall above a spectrum, around an air-band signal."""
    bands = [
        (0.482, 0.02, 0.7, 0.5),
        (0.45, 0.012, 0.36, 0.6),
        (0.515, 0.012, 0.4, 0.6),
        (0.43, 0.04, 0.12, 0.3),
        (0.55, 0.04, 0.1, 0.3),
        (0.31, 0.0018, 0.2, 0.0),
        (0.64, 0.0018, 0.2, 0.0),
        (0.075, 0.0018, 0.16, 0.0),
        (0.93, 0.0018, 0.16, 0.0),
    ]
    s.raster(_spectrogram(750, 1600, 0.34, bands, "sdr"), 0, 0, W, 375)
    s.add(f'<rect x="0" y="375" width="{W}" height="125" fill="#04070d"/>')
    s.line(0, 376, W, 376, "#8a93a6", 3)
    g = _rng("sdr2")
    x = np.linspace(0, W, 320)
    y = 468 + g.normal(0, 4.5, x.size) - 78 * np.exp(-(((x - 404) / 15) ** 2)) - 20 * np.exp(-(((x - 404) / 48) ** 2))
    s.poly(x, y, INK, 4)


def sigmf_stream(s: Svg) -> None:
    """Streamed I and Q samples above a spectrogram of the same signal."""
    g = _rng("sigmf")
    x = np.linspace(0, W, 400)
    spikes = np.where(np.sin(x / 6.0) > 0.7, 1.0, 0.0)
    q = 122 + 12 * np.sin(x / 6) + g.normal(0, 7, x.size) + (-1) ** np.arange(x.size) * 62 * spikes * g.random(x.size)
    i = 122 + 22 * np.sin(x / 15 + 1) * np.cos(x / 41) + g.normal(0, 9, x.size)
    s.poly(x, q, CYAN, 4)
    s.poly(x, i, AMBER, 4)
    s.add(f'<rect x="0" y="244" width="{W}" height="14" fill="#6c7385"/>')
    bands = [
        (0.5, 0.1, 0.5, 0.0),
        (0.5, 0.05, 0.34, 0.0),
        (0.5, 0.014, 0.16, 0.0),
        (0.08, 0.004, 0.15, 0.0),
        (0.2, 0.003, 0.08, 0.0),
    ]
    s.raster(_spectrogram(470, 1600, 0.14, bands, "sig"), 0, 258, W, 242)


def rf_radio(s: Svg) -> None:
    """A spectrogram of two radios' bands, with a burst across the middle."""
    g = _rng("rfburst")
    bands = [
        (0.27, 0.016, 0.8, 0.9),
        (0.27, 0.05, 0.3, 0.8),
        (0.495, 0.012, 0.95, 0.25),
        (0.495, 0.04, 0.25, 0.35),
        (0.69, 0.012, 0.16, 0.5),
    ]
    idx = _spectrogram(1000, 1600, 0.28, bands, "rf").astype(float)
    burst = np.exp(-(((np.arange(1000) - 540) / 22) ** 2))[:, None] * (0.4 + 0.2 * g.random(1600))[None, :] * 255 * 0.22
    s.raster(np.clip(idx + burst, 0, 255).astype(np.uint8), 0, 0, W, H)


def sdr_overview(s: Svg) -> None:
    """An antenna feeding a receiver chain, and the IQ constellation it hands to software."""
    g = _rng("sdr")
    # antenna: a mast with a V on top, and waves
    s.add('<g transform="translate(0 50)">')
    s.line(100, 330, 100, 190, EDGE, 5)
    s.line(100, 190, 62, 130, EDGE, 5)
    s.line(100, 190, 138, 130, EDGE, 5)
    for r, op in ((46, 0.9), (78, 0.55), (110, 0.25)):
        s.path(
            f"M{100 - r * 0.7:.1f} {100 - r * 0.7:.1f}A{r} {r} 0 0 1 {100 + r * 0.7:.1f} {100 - r * 0.7:.1f}",
            stroke=CYAN,
            sw=5,
            op=op,
        )
    s.add("</g>")
    # receiver chain: RF -> ADC -> computer
    x0 = 190
    for k, label in enumerate(("RF", "ADC", "PC")):
        x = x0 + k * 130
        s.rect(x, 205, 100, 90, EDGE, "none", 12, 3.5)
        s.text(x + 50, 261, label, 32, INK, "middle", 700)
        if k < 2:
            s.line(x + 104, 250, x + 126, 250, MUTE, 4, arrow=True)
    s.line(122, 250, 186, 250, MUTE, 4, arrow=True)
    # IQ plane with QPSK points and noise, on the right
    cx, cy, half = 660, 250, 100
    s.line(cx - half, cy, cx + half, cy, MUTE, 3)
    s.line(cx, cy - half, cx, cy + half, MUTE, 3)
    s.text(cx + half, cy + 30, "I", 26, MUTE, "end", 600)
    s.text(cx + 14, cy - half + 24, "Q", 26, MUTE, "start", 600)
    pts = g.integers(0, 4, 110)
    ang = np.pi / 4 + pts * np.pi / 2
    px = cx + 62 * np.cos(ang) + g.normal(0, 11, pts.size)
    py = cy + 62 * np.sin(ang) + g.normal(0, 11, pts.size)
    for x, y, c in zip(px, py, pts, strict=True):
        s.circle(float(x), float(y), 6, fill=(CYAN, AMBER, GREEN, MAGENTA)[int(c)], op=0.85)
    # a sine pair along the bottom: I and Q are the same wave a quarter cycle apart
    xs = np.linspace(40, W - 40, 300)
    s.poly(xs, 448 + 28 * np.sin(xs / 20), CYAN, 4)
    s.poly(xs, 448 + 28 * np.cos(xs / 20), AMBER, 4)


# -- Series: software-defined radio, Kalman filters ----------------------------------------
def iq_files_and_sigmf(s: Svg) -> None:
    """A row of interleaved I and Q sample blocks, with a JSON metadata card above."""
    # metadata card
    s.rect(120, 70, 560, 140, EDGE, "none", 14, 3)
    s.text(150, 112, "sample_rate", 26, MUTE)
    s.text(650, 112, "480000", 26, YELLOW, "end", 700)
    s.text(150, 152, "datatype", 26, MUTE)
    s.text(650, 152, "cf32_le", 26, YELLOW, "end", 700)
    s.text(150, 192, "frequency", 26, MUTE)
    s.text(650, 192, "8486285000", 26, YELLOW, "end", 700)
    s.line(400, 210, 400, 290, EDGE, 3, arrow=True)
    # interleaved samples
    for k in range(8):
        x = 60 + k * 85
        s.rect(x, 300, 77, 70, CYAN if k % 2 == 0 else AMBER, "none", 8, 4)
        s.text(x + 38.5, 346, "I" if k % 2 == 0 else "Q", 30, CYAN if k % 2 == 0 else AMBER, "middle", 700)
    s.text(400, 424, "raw bytes: I, Q, I, Q, ...", 26, MUTE, "middle")
    _frame(s)


def filtering_and_decimation(s: Svg) -> None:
    """A spectrum with a wanted band and an interferer, the low-pass filter's response, and decimated samples."""
    g = _rng("filtering")
    x0, x1, base = 60, W - 60, 330
    xs = np.linspace(x0, x1, 240)
    u = (xs - x0) / (x1 - x0)  # 0..1 across the span
    wanted = 150 * np.exp(-(((u - 0.35) / 0.07) ** 2))
    interf = 110 * np.exp(-(((u - 0.82) / 0.06) ** 2))
    floor = 14 + 5 * g.random(xs.size)
    ys = base - (wanted + interf + floor)
    s.line(x0, base, x1, base, MUTE, 3)
    s.poly(xs, ys, CYAN, 4)
    # the low-pass filter's response, over the wanted band
    resp = 1 / (1 + np.exp((u - 0.55) / 0.015))
    s.poly(xs, base - 20 - 200 * resp, AMBER, 4, dash="10 8")
    s.text(x0 + 6, 80, "low-pass", 26, AMBER, "start", 600)
    s.text(x1 - 6, 190, "interferer", 24, MUTE, "end", 500)
    # every fourth sample, marked along the bottom
    for k in range(0, 40, 1):
        x = x0 + k * (x1 - x0) / 39
        s.circle(x, 410, 5, fill=MUTE, op=0.5)
        if k % 4 == 0:
            s.circle(x, 410, 9, fill=GREEN)
    s.text(x0, 460, "keep every 4th sample", 24, MUTE, "start", 500)


def noise_snr_and_link_budgets(s: Svg) -> None:
    """A noisy spectrum with a signal above its dashed floor, and two antennas on a dashed path."""
    g = _rng("noisesnr")
    xs = np.linspace(40, W - 40, 220)
    floor_y = 330
    # spectrum: a noise floor with jitter, and a raised signal band
    bump = 120 * np.exp(-(((xs - 540) / 90) ** 8))
    ys = floor_y - bump + g.normal(0, 7, xs.size) - 14 * np.exp(-(((xs - 540) / 90) ** 8))
    s.poly(xs, ys, CYAN, 4)
    s.line(40, floor_y, W - 40, floor_y, AMBER, 3, dash="10 8")
    s.text(60, floor_y + 34, "noise floor", 24, AMBER, "start", 600)
    # SNR arrow
    s.line(690, floor_y - 6, 690, floor_y - 126, INK, 3, arrow=True)
    s.text(702, floor_y - 66, "SNR", 28, INK, "start", 700)
    # antennas and the path between them
    for x in (110, 330):
        s.line(x, 190, x, 100, EDGE, 5)
        s.line(x, 100, x - 24, 62, EDGE, 5)
        s.line(x, 100, x + 24, 62, EDGE, 5)
    s.line(150, 130, 290, 130, GREEN, 4, dash="12 8", arrow=True)
    s.text(220, 108, "Lp", 26, GREEN, "middle", 700)


def digital_modulation(s: Svg) -> None:
    """A noisy 16-QAM constellation beside an eye diagram."""
    g = _rng("digital-modulation")
    # 16-QAM: noisy clouds on a 4 x 4 grid, left
    cx, cy, step = 235, 250, 78
    s.line(cx - 170, cy, cx + 170, cy, MUTE, 2.5, op=0.6)
    s.line(cx, cy - 170, cx, cy + 170, MUTE, 2.5, op=0.6)
    for i in (-1.5, -0.5, 0.5, 1.5):
        for q in (-1.5, -0.5, 0.5, 1.5):
            px = cx + i * step + g.normal(0, 11, 14)
            py = cy + q * step + g.normal(0, 11, 14)
            for x, y in zip(px, py, strict=True):
                s.circle(float(x), float(y), 4.5, fill=CYAN, op=0.75)
    # eye diagram, right: overlaid raised-cosine-shaped BPSK pulses with a little noise
    ex, ey, ew, eh = 520, 250, 240, 90
    t = np.linspace(-1, 1, 80)
    beta = 0.5
    for _ in range(40):
        a = g.choice([-1.0, 1.0], 5)
        y = np.zeros_like(t)
        for k, ak in zip(range(-2, 3), a, strict=True):
            u = t - k
            den = 1 - (2 * beta * u) ** 2
            den = np.where(np.abs(den) < 1e-6, 1e-6, den)
            y += ak * np.sinc(u) * np.cos(np.pi * beta * u) / den
        y += g.normal(0, 0.03, t.size)
        s.poly(ex + (t + 1) / 2 * ew, ey - np.clip(y, -1.4, 1.4) * eh, AMBER, 2.5, op=0.35)
    s.line(ex + ew / 2, ey - 1.5 * eh, ex + ew / 2, ey + 1.5 * eh, MUTE, 2, dash="6 8", op=0.6)


def synchronization(s: Svg) -> None:
    """A smeared ring of constellation points, an arrow, and four clean clusters on IQ axes."""
    g = _rng("synchronization")
    # left: points smeared around a circle, as a rotating constellation looks
    cx, cy, r = 190, 250, 100
    th = g.uniform(0, 2 * np.pi, 160)
    rad = r + g.normal(0, 6, th.size)
    for a, rr in zip(th, rad, strict=True):
        s.circle(cx + float(rr * np.cos(a)), cy + float(rr * np.sin(a)), 5, fill=MUTE, op=0.8)
    # a rotation arrow along the ring
    s.path(f"M{cx + 140} {cy - 40}A150 150 0 0 0 {cx + 40} {cy - 142}", stroke=AMBER, sw=5)
    s.line(cx + 40, cy - 142, cx + 62, cy - 148, AMBER, 5)
    s.line(cx + 40, cy - 142, cx + 52, cy - 122, AMBER, 5)
    # center: arrow from before to after
    s.line(340, 250, 450, 250, CYAN, 6, arrow=True)
    s.text(395, 225, "lock", 26, CYAN, "middle", 600)
    # right: IQ axes with four tight clusters
    px, py, half = 620, 250, 120
    s.line(px - half, py, px + half, py, MUTE, 3)
    s.line(px, py - half, px, py + half, MUTE, 3)
    s.text(px + half, py + 30, "I", 26, MUTE, "end", 600)
    s.text(px + 14, py - half + 24, "Q", 26, MUTE, "start", 600)
    colors = (CYAN, AMBER, GREEN, MAGENTA)
    for k in range(4):
        ang = np.pi / 4 + k * np.pi / 2
        mx, my = px + 70 * np.cos(ang), py + 70 * np.sin(ang)
        for dx, dy in g.normal(0, 7, (22, 2)):
            s.circle(float(mx + dx), float(my + dy), 5, fill=colors[k], op=0.85)
    # bottom: a loop arrow, the feedback that does it
    s.path("M250 420H550", stroke=EDGE, sw=4)
    s.line(550, 420, 550, 395, EDGE, 4, arrow=True)
    s.line(250, 420, 250, 445, EDGE, 4)
    s.text(400, 460, "PLL", 26, MUTE, "middle", 600)
# -- Series: software-defined radio, Kalman filters ----------------------------------------


def discrete_bayes(s: Svg) -> None:
    """A rail of cells with doors and a cart, under a belief histogram that peaks over the cart."""
    n, x0, cw = 16, 60, 45
    hall = [1, 1, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0]
    belief = np.array([0.5, 0.9, 0.08, 0.06, 0.45, 0.05, 0.05, 0.04, 0.4, 0.06, 0.35, 0.05, 0.04, 0.3, 0.05, 0.05])
    # belief bars
    for i in range(n):
        h = 230 * belief[i]
        s.rect(x0 + i * cw + 6, 310 - h, cw - 12, h, CYAN, CYAN, 3, 2, op=0.85 if belief[i] > 0.2 else 0.5)
    s.text(x0, 70, "belief", 30, MUTE, "start", 600)
    # cells and doors
    s.line(x0, 320, x0 + n * cw, 320, EDGE, 4)
    s.line(x0, 400, x0 + n * cw, 400, EDGE, 4)
    for i in range(n + 1):
        s.line(x0 + i * cw, 320, x0 + i * cw, 400, MUTE, 2)
    for i, d in enumerate(hall):
        if d:
            s.rect(x0 + i * cw + 8, 345, cw - 16, 55, AMBER, AMBER, 3, 2, op=0.9)
    # cart on cell 1, with an arrow showing its motion
    cx = x0 + 1 * cw + cw / 2
    s.rect(cx - 17, 425, 34, 22, GREEN, "none", 5, 3.5)
    s.circle(cx - 9, 454, 6, fill=GREEN)
    s.circle(cx + 9, 454, 6, fill=GREEN)
    s.line(cx + 26, 436, cx + 90, 436, GREEN, 4, arrow=True)


def kalman_filter_1d(s: Svg) -> None:
    """Three Gaussians on one axis: a wide prior, a measurement, and the narrower posterior."""
    x = np.linspace(60, 740, 200)

    def bell(mu: float, sd: float, peak: float) -> np.ndarray:
        return 400 - peak * np.exp(-0.5 * ((x - mu) / sd) ** 2)

    s.line(60, 400, 740, 400, MUTE, 3)
    s.poly(x, bell(300, 95, 130), AMBER, 5)
    s.poly(x, bell(520, 60, 205), CYAN, 5)
    s.poly(x, bell(455, 42, 285), GREEN, 6, fill="none")
    for mu, c in ((300, AMBER), (520, CYAN), (455, GREEN)):
        s.line(mu, 400, mu, 412, c, 4)
    s.text(300, 440, "prior", 24, AMBER, "middle", 600)
    s.text(550, 440, "sensor", 24, CYAN, "middle", 600)
    s.text(440, 100, "estimate", 24, GREEN, "middle", 700)
    s.line(440, 112, 455, 150, GREEN, 3, arrow=True)


def multivariate_kalman(s: Svg) -> None:
    """A tilted covariance ellipse that shrinks after an update, and a track with noisy points."""
    g = _rng("mvkf")
    # prior and posterior ellipses, tilted by the same angle
    for rx, ry, col, op, dash in ((120, 46, MUTE, 0.9, "8 8"), (70, 30, CYAN, 1.0, "")):
        a = np.linspace(0, 2 * np.pi, 80)
        ang = -0.62
        ex = 230 + rx * np.cos(a) * np.cos(ang) - ry * np.sin(a) * np.sin(ang)
        ey = 250 + rx * np.cos(a) * np.sin(ang) + ry * np.sin(a) * np.cos(ang)
        s.poly(ex, ey, col, 4, op, dash)
    s.line(110, 250, 350, 250, MUTE, 2, op=0.5)
    s.line(230, 110, 230, 390, MUTE, 2, op=0.5)
    s.circle(230, 250, 8, fill=CYAN)
    s.text(350, 285, "position", 24, MUTE, "end", 600)
    s.text(244, 126, "velocity", 24, MUTE, "start", 600)
    # a noisy track with its filtered estimate, on the right
    xs = np.linspace(430, 760, 40)
    truth = 380 - 0.45 * (xs - 430) + 12 * np.sin((xs - 430) / 45)
    s.poly(xs, truth, AMBER, 4)
    for x, y in zip(xs, truth + g.normal(0, 22, xs.size), strict=True):
        s.circle(float(x), float(y), 5, fill=GREEN, op=0.8)
    # block labels along the bottom
    s.text(430, 450, "x = Fx", 24, INK, "start", 600)
    s.text(520, 450, "K = PHᵀ(HPHᵀ+R)⁻¹", 22, INK, "start", 600)


def tuning_kalman_filters(s: Svg) -> None:
    """Noisy measurements and three estimates of a step: one lags, one tracks, one is noisy."""
    g = _rng("tuning-kalman")
    x = np.linspace(60, 780, 260)
    truth = np.where(x < 330, 380.0, 150.0)
    meas = truth + g.normal(0, 26, x.size)
    s.poly(x, meas, MUTE, 3, 0.55)
    lag = 380 - 230 * (1 - np.exp(-np.clip(x - 330, 0, None) / 150))
    s.poly(x, np.where(x < 330, 380.0, lag), AMBER, 6)
    good = 380 - 230 * (1 - np.exp(-np.clip(x - 330, 0, None) / 22))
    s.poly(x, np.where(x < 330, 380.0, good), CYAN, 7)
    noisy = truth + 0.7 * (meas - truth)
    s.poly(x, noisy - 90, MAGENTA, 4, 0.9)
    _frame(s)


def nonlinear_filters(s: Svg) -> None:
    """A curved arc of samples, the ellipse of a Gaussian fitted to it, and five sigma points on the arc."""
    g = _rng("nonlinear")
    r = g.normal(1.0, 0.04, 260)
    a = g.normal(0.0, 0.42, 260)
    px = _map(r * np.sin(a), -0.9, 0.9, 150, 650)
    py = _map(r * np.cos(a), 0.4, 1.1, 440, 80)
    for x, y in zip(px, py, strict=True):
        s.circle(x, y, 4.5, fill=CYAN, op=0.45)
    t = np.linspace(0, 2 * np.pi, 120)
    s.poly(400 + 215 * np.cos(t), 330 + 105 * np.sin(t), YELLOW, 5, dash="14 10")
    for ang, size in ((0.0, 17), (-0.8, 10), (0.8, 10), (-0.4, 10), (0.4, 10)):
        s.circle(
            float(_map(np.sin(ang), -0.9, 0.9, 150, 650)),
            float(_map(np.cos(ang), 0.4, 1.1, 440, 80)),
            size,
            fill=MAGENTA,
            stroke=INK,
            sw=3,
        )
    _frame(s)


def particle_filters(s: Svg) -> None:
    """Weighted particles clustered around a vehicle, with beacons at the corners."""
    g = _rng("particle-filters")
    vx, vy = 430, 260
    beacons = [(90, 70), (710, 70), (710, 430), (90, 430)]
    # range arcs from two beacons that cross at the vehicle
    for bx, by in beacons[:2]:
        r = float(np.hypot(vx - bx, vy - by))
        s.circle(bx, by, r, stroke=MUTE, sw=2, op=0.35)
    # particles: a broad cloud, with heavier (larger, brighter) ones nearer the vehicle
    px = vx + g.normal(0, 95, 170)
    py = vy + g.normal(0, 70, 170)
    for x, y in zip(px, py, strict=True):
        d = float(np.hypot(x - vx, y - vy))
        w = float(np.exp(-((d / 70) ** 2)))
        s.circle(float(x), float(y), 3 + 8 * w, fill=CYAN if w > 0.35 else MUTE, op=0.35 + 0.55 * w)
    # the vehicle and its estimate
    s.line(vx - 14, vy - 14, vx + 14, vy + 14, AMBER, 5)
    s.line(vx - 14, vy + 14, vx + 14, vy - 14, AMBER, 5)
    # beacons
    for bx, by in beacons:
        s.path(f"M{bx} {by - 16}L{bx + 16} {by}L{bx} {by + 16}L{bx - 16} {by}Z", fill=EDGE)
    s.text(W / 2, 478, "predict, weight, resample", 26, MUTE, "middle", 600)


def smoothing(s: Svg) -> None:
    """Noisy readings, a lagging filter estimate, and a smoother estimate on the true track."""
    g = _rng("smoothing")
    xs = np.linspace(60, W - 60, 60)
    speed = np.interp(xs, [60, 240, 360, 520, 600, W - 60], [0, 0, 1, 1, 0, 0])
    truth = np.cumsum(speed) / speed.sum()
    y_true = 400 - 260 * truth
    z = y_true + g.normal(0, 26, xs.size)
    # filter estimate: exponential smoothing, which lags and wanders
    kf = np.empty_like(z)
    kf[0] = z[0]
    for i in range(1, z.size):
        kf[i] = kf[i - 1] + 0.3 * (z[i] - kf[i - 1])
    kf += 10
    s.line(60, 440, W - 60, 440, MUTE, 3)
    s.line(60, 440, 60, 80, MUTE, 3)
    for x, y in zip(xs, z, strict=True):
        s.circle(float(x), float(y), 6, fill=MUTE, op=0.8)
    s.poly(xs, kf, AMBER, 4)
    s.poly(xs, y_true, CYAN, 6)
    # backward arrow along the bottom: the smoother's second pass
    s.line(W - 120, 470, 140, 470, GREEN, 4, arrow=True)
    s.text(W // 2, 74, "filter  ->  smoother", 26, INK, "middle", 600)


# -- Series: instrument control in Python ----------------------------------------
def instrument_control_landscape(s: Svg) -> None:
    """Eight stacked layers from a data platform down to an instrument, with the top and bottom highlighted."""
    labels = ("Data", "Sequencing", "Experiments", "Drivers", "Messages", "Libraries", "Bus", "Instrument")
    for i, label in enumerate(labels):
        y = 40 + i * 54
        edge = CYAN if i in (0, 7) else EDGE
        s.rect(150, y, 500, 44, edge, "none", 10, 3.5 if i in (0, 7) else 2.5)
        s.text(400, y + 31, label, 26, INK, "middle", 600)
    s.line(100, 50, 100, 460, MUTE, 4, arrow=True)


def serial_ports_pyserial(s: Svg) -> None:
    """A UART frame: idle, start bit, eight data bits and a stop bit as a green digital waveform."""
    bits = [1, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1]  # idle, start, D0..D7 of 0x4B, stop, idle
    x0, w, hi, lo = 40, 60, 190, 310
    px, py = [x0], [hi]
    prev = bits[0]
    for i, b in enumerate(bits):
        x = x0 + i * w
        if b != prev:
            px.append(x)
            py.append(hi if prev else lo)
            px.append(x)
            py.append(hi if b else lo)
        px.append(x + w)
        py.append(hi if b else lo)
        prev = b
    for x in (x0 + w, x0 + 2 * w, x0 + 10 * w, x0 + 11 * w):
        s.line(x, 140, x, 360, MUTE, 1.5, dash="5 7", op=0.6)
    s.poly(px, py, GREEN, 7)
    s.text(x0 + 1.5 * w, 400, "start", 24, MUTE, "middle")
    s.text(x0 + 6 * w, 400, "8 data bits", 24, MUTE, "middle")
    s.text(x0 + 10.5 * w, 400, "stop", 24, MUTE, "middle")
    _frame(s)


def visa_and_pyvisa(s: Svg) -> None:
    """A Python box, a VISA resource name, and an instrument, over four buses."""
    s.rect(30, 170, 170, 120, CYAN, "#0f2a33", 14, 5)
    s.text(115, 242, "Python", 36, INK, "middle", 600)
    s.line(200, 230, 260, 230, INK, 5, arrow=True)
    s.rect(260, 190, 290, 80, YELLOW, "#2a2508", 12, 4)
    s.add(
        '<text x="405" y="243" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" '
        'font-size="26" font-weight="600" fill="#ffe01a" text-anchor="middle">GPIB0::12::INSTR</text>'
    )
    s.line(550, 230, 600, 230, INK, 5, arrow=True)
    s.rect(600, 170, 150, 120, EDGE, "#161e2e", 14, 5)
    s.text(675, 242, "Instrument", 24, INK, "middle", 600)
    for i, name in enumerate(("GPIB", "Serial", "USB", "LAN")):
        x = 70 + i * 170
        s.rect(x, 360, 140, 54, MUTE, "#161e2e", 10, 3)
        s.text(x + 70, 396, name, 24, INK, "middle", 500)
    s.text(400, 120, "VISA", 48, GREEN, "middle", 700)
    _frame(s)


def instrument_drivers(s: Svg) -> None:
    """Two driver models sending the same command to one instrument."""
    mono = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
    for x, name, line, color in (
        (60, "PyMeasure", "dmm.voltage_range = 10", CYAN),
        (440, "QCoDeS", "dmm.voltage_range(10)", AMBER),
    ):
        s.rect(x, 50, 300, 130, color, "#0f1a30", 14, 2.5)
        s.text(x + 150, 98, name, 30, color, "middle", 700)
        s.add(
            f'<text x="{x + 150}" y="147" font-family="{mono}" font-size="21" font-weight="600" '
            f'fill="{INK}" text-anchor="middle">{html.escape(line)}</text>'
        )
        s.line(x + 150, 180, 400, 290, color, 2.5, arrow=True)
    s.rect(220, 300, 360, 130, MUTE, "#0f1a30", 14, 2.5)
    s.add(
        f'<text x="400" y="352" font-family="{mono}" font-size="30" font-weight="600" '
        f'fill="{GREEN}" text-anchor="middle">VOLT:RANG 10</text>'
    )
    s.text(400, 400, "instrument", 22, MUTE, "middle", 500)


def experiments_and_datasets(s: Svg) -> None:
    """A swept curve in the middle, a CSV file on the left and a database of runs on the right."""
    x = np.linspace(300, 500, 80)
    t = (x - 400) / 100
    s.poly(x, 250 - 90 * (0.8 * t + 0.35 * t**3) / 1.15, YELLOW, 6)
    s.line(300, 250, 500, 250, MUTE, 2.5, op=0.6)
    s.line(400, 150, 400, 350, MUTE, 2.5, op=0.6)
    # a CSV file: commented header lines, then rows
    s.path("M50 120H150L200 170V380H50Z", fill="#14243a", stroke=CYAN, sw=5)
    s.path("M150 120V170H200", stroke=CYAN, sw=5)
    for k in range(2):
        s.line(70, 200 + k * 20, 150 - k * 20, 200 + k * 20, MUTE, 4)
    for k in range(5):
        s.line(70, 270 + k * 20, 175, 270 + k * 20, CYAN, 4, op=0.8)
    # a database: a cylinder with three stacked runs
    for k in range(3):
        y = 150 + k * 70
        s.path(f"M590 {y}V{y + 55}A90 24 0 0 0 770 {y + 55}V{y}", fill="#2a2210", stroke=AMBER, sw=5)
        s.path(f"M590 {y}A90 24 0 0 1 770 {y}A90 24 0 0 1 590 {y}Z", fill="#2a2210", stroke=AMBER, sw=5)
    s.line(300, 250, 205, 250, INK, 4, arrow=True)
    s.line(500, 250, 585, 250, INK, 4, arrow=True)
    s.text(125, 430, "CSV", 26, INK, "middle", 600)
    s.text(680, 430, "SQLite", 26, INK, "middle", 600)
    _frame(s)


def test_sequencing_openhtf(s: Svg) -> None:
    """A checklist of test steps, each with a value bar inside its limits; the third fails."""
    rows = [("connect", 0.0, True), ("vout", 0.55, True), ("load reg.", 0.92, False), ("current", 0.4, True)]
    for i, (name, val, ok) in enumerate(rows):
        y = 70 + i * 100
        color = GREEN if ok else RED
        s.rect(40, y, 720, 76, EDGE, "#0b1a2c", 14, 3)
        s.circle(92, y + 38, 26, "none", color, 5)
        if ok:
            s.poly([78, 90, 108], [y + 38, y + 50, y + 26], color, 6)
        else:
            s.line(80, y + 26, 104, y + 50, color, 6)
            s.line(104, y + 26, 80, y + 50, color, 6)
        s.text(140, y + 47, name, 28, INK, "start", 500)
        if name != "connect":
            s.rect(360, y + 28, 340, 20, MUTE, "none", 10, 2, 0.8)  # the limits
            s.circle(360 + 340 * val, y + 38, 11, color)


def instro_overview(s: Svg) -> None:
    """Separate layers on the left, instro's three layers on the right, joined by a dashed arrow."""
    for i in range(3):
        y = 70 + i * 120
        s.rect(40, y, 230, 90, MUTE, "none", 12, 3, 0.7)
        s.rect(400, y, 230, 90, CYAN, "#0f2a33", 12, 5)
        if i < 2:
            s.line(155, y + 90, 155, y + 120, MUTE, 3, arrow=True, op=0.7)
            s.line(515, y + 90, 515, y + 120, CYAN, 3, arrow=True)
    s.line(400, 190, 270, 190, YELLOW, 4, dash="10 8", arrow=True)
    s.rect(670, 70, 100, 90, GREEN, "#0f2a14", 12, 4)
    s.line(630, 115, 670, 115, GREEN, 4, arrow=True)
    s.text(155, 125, "PyMeasure", 26, INK, "middle", 600, 0.8)
    s.text(155, 245, "drivers", 26, INK, "middle", 600, 0.8)
    s.text(155, 365, "PyVISA", 26, INK, "middle", 600, 0.8)
    s.text(515, 125, "Interface", 28, INK, "middle", 600)
    s.text(515, 245, "drivers", 28, INK, "middle", 600)
    s.text(515, 365, "VISA", 28, INK, "middle", 600)
    s.text(720, 125, "out", 26, INK, "middle", 600)


# -- Guides without a picture from the mock ---------------------------------------------------------
def sensors_and_instrumentation(s: Svg) -> None:
    """A 4-20 mA transmitter's output rising with pressure, between its fault bands."""
    x0, x1, y0, y1 = 70, 600, 330, 60

    def yc(i: float) -> float:
        return float(_map(i, 3, 21, y0, y1))

    s.rect(x0, yc(4), x1 - x0, y0 - yc(4), RED, RED, 0, 0, op=0.14)
    s.rect(x0, y1, x1 - x0, yc(20) - y1, RED, RED, 0, 0, op=0.14)
    for i in (4, 20):
        s.line(x0, yc(i), x1, yc(i), YELLOW, 3, "10 8")
    x = np.linspace(x0 + 40, x1 - 40, 30)
    s.poly(x, _map(np.linspace(4, 20, 30), 3, 21, y0, y1), CYAN, 6)
    s.circle(x[0], yc(4), 11, CYAN, INK, 3)
    s.circle(x[-1], yc(20), 11, CYAN, INK, 3)
    s.text(x0 + 14, yc(20) + 40, "20 mA", 32, YELLOW, weight=600)
    s.text(x1 - 14, yc(4) - 16, "4 mA", 32, YELLOW, "end", 600)
    s.line(x0, y0, x0, y1 - 10, INK, 2.5)
    s.line(x0, y0, x1, y0, INK, 2.5)


def test_design(s: Svg) -> None:
    """The V-model: design levels down the left, test levels up the right, joined across."""
    left = ["Requirements", "Design", "Build"]
    right = ["Acceptance", "Integration", "Unit test"]
    w, h, step, gap = 170, 62, 108, 56

    def lx(i: int) -> float:
        return 24 + gap * i

    def rx(i: int) -> float:
        return 446 - gap * i

    for i, (a, b) in enumerate(zip(left, right, strict=True)):
        y = 50 + i * step
        s.rect(lx(i), y, w, h, CYAN, "#0b1a2c", 12, 4)
        s.rect(rx(i), y, w, h, GREEN, "#0b2418", 12, 4)
        s.text(lx(i) + w / 2, y + 40, a, 24, INK, "middle", 500)
        s.text(rx(i) + w / 2, y + 40, b, 24, INK, "middle", 500)
        s.line(lx(i) + w, y + h / 2, rx(i), y + h / 2, MUTE, 2.5, "6 8", op=0.8)
        if i < 2:
            s.line(lx(i) + w / 2, y + h, lx(i + 1) + w / 2, y + step, CYAN, 3.5, arrow=True)
            s.line(rx(i + 1) + w / 2, y + step, rx(i) + w / 2, y + h, GREEN, 3.5, arrow=True)


def safety(s: Svg) -> None:
    """An emergency stop button: a red mushroom head on a yellow collar."""
    cx, cy = 320, 205
    collar = s.vgrad("#ffe082", "#ff8f00")
    s.circle(cx, cy, 158, "#1b1604", collar, 18)
    s.circle(cx, cy, 138, "#120e02", "#3a2d06", 3)
    cap = s.vgrad("#ff8a80", "#9e0f0f")
    s.circle(cx, cy, 116, cap, "#ffd0cb", 4)
    s.circle(cx - 38, cy - 46, 34, "#fff", op=0.2)
    s.text(cx, cy + 18, "STOP", 50, INK, "middle", 800)


def control(s: Svg) -> None:
    """A closed-loop step response that overshoots the setpoint and settles on it."""
    t = np.linspace(0, 10, 400)
    x = _map(t, 0, 10, 60, 600)
    sp = np.where(t < 1, 0.0, 1.0)
    tau = np.clip(t - 1, 0, None)
    zeta, wn = 0.35, 2.2
    wd = wn * np.sqrt(1 - zeta**2)
    resp = np.where(
        t < 1, 0, 1 - np.exp(-zeta * wn * tau) * (np.cos(wd * tau) + zeta / np.sqrt(1 - zeta**2) * np.sin(wd * tau))
    )
    s.poly(x, _map(sp, 0, 1.45, 330, 50), YELLOW, 4, dash="12 10")
    s.poly(x, _map(resp, 0, 1.45, 330, 50), CYAN, 7)
    s.line(60, 330, 60, 40, INK, 2.5)
    s.line(60, 330, 610, 330, INK, 2.5)


def statistical_analysis(s: Svg) -> None:
    """A control chart: points about a centerline between control limits, with one point out."""
    g = _rng("spc")
    n = 24
    x = _map(np.arange(n), 0, n - 1, 70, 590)
    y = g.normal(0, 0.8, n)
    y[16] = 3.6
    ypix = _map(y, -4.4, 4.4, 340, 50)
    for lvl, c, d in ((0, INK, "10 8"), (3, YELLOW, "12 9"), (-3, YELLOW, "12 9")):
        yy = float(_map(lvl, -4.4, 4.4, 340, 50))
        s.line(60, yy, 610, yy, c, 3, d, op=0.9 if lvl else 0.5)
    s.poly(x, ypix, CYAN, 5)
    for i, (xi, yi) in enumerate(zip(x, ypix, strict=True)):
        s.circle(xi, yi, 13 if i == 16 else 8, RED if i == 16 else CYAN)
    s.line(60, 40, 60, 350, INK, 2.5)


# -- The guides on storing and reviewing data ---------------------------------------------------------
def test_data_file_formats(s: Svg) -> None:
    """Four files, labeled CSV, TDMS, HDF5 and MCAP."""
    for k, (label, color) in enumerate((("CSV", EDGE), ("TDMS", AMBER), ("HDF5", CYAN), ("MCAP", GREEN))):
        x = 44 + k * 188
        s.path(f"M{x} 130H{x + 104}L{x + 148} 174V370H{x}Z", fill="#14243a", stroke=color, sw=5)
        s.path(f"M{x + 104} 130V174H{x + 148}", stroke=color, sw=5)
        s.text(x + 74, 290, label, 40, INK, "middle", 600)
    _frame(s)


def mcap_video_lakehouse(s: Svg) -> None:
    """A video frame with a play button, above a trace on the same time axis."""
    s.rect(150, 60, 500, 250, CYAN, "#0f2a3a", 18, 6)
    s.path("M365 135L465 185L365 235Z", fill=INK)
    x = np.linspace(150, 650, 200)
    y = 420 - 70 / (1 + np.exp(-(x - 430) / 12))
    s.poly(x, y, AMBER, 6)
    s.line(430, 60, 430, 450, GREEN, 4, dash="10 8")
    _frame(s)


def carpet_plot(s: Svg) -> None:
    """Two families of crossing lines that form a slanted grid, with one point marked on it."""
    u = np.linspace(0, 1, 5)

    def at(a: float, b: float) -> tuple[float, float]:
        return 150 + 170 * a + 400 * b, 420 - 250 * a**1.4 - 50 * b - 50 * a * b

    for b in u:  # lines along the first input
        xs, ys = zip(*(at(a, b) for a in np.linspace(0, 1, 30)), strict=True)
        s.poly(xs, ys, AMBER, 5)
    for a in u:  # lines along the second input
        xs, ys = zip(*(at(a, b) for b in np.linspace(0, 1, 30)), strict=True)
        s.poly(xs, ys, CYAN, 5)
    x, y = at(0.62, 0.38)
    s.line(70, y, x, y, MAGENTA, 4, dash="10 8")
    s.circle(x, y, 13, fill=MAGENTA)
    _frame(s)


def vn_diagram(s: Svg) -> None:
    """A closed outline with a curved left side and a flat top, crossed by a dashed line, with one point inside."""

    def at(v: float, n: float) -> tuple[float, float]:
        return 90 + 3.6 * v, 330 - 62 * n

    up = np.linspace(0, 99, 30)  # the stall line, up to the corner
    back = np.linspace(80, 0, 20)  # the stall line with the wing lifting downward
    v = np.concatenate([up, [173, 173, 124], back])
    n = np.concatenate([(up / 51) ** 2, [3.8, 0, -1.52], -((back / 64.5) ** 2)])
    xs, ys = zip(*(at(a, b) for a, b in zip(v, n, strict=True)), strict=True)
    s.poly(xs, ys, AMBER, 6)
    s.line(90, at(0, 1)[1], 740, at(0, 1)[1], CYAN, 4, dash="12 10")  # level flight, a load factor of 1
    x, y = at(120, 2.4)
    s.circle(x, y, 13, fill=MAGENTA)
    _frame(s)


def airfoil_carpet_plot(s: Svg) -> None:
    """An airfoil tilted into the air, above a slanted grid of crossing lines with one point marked on it."""
    u = np.linspace(0, 1, 4)

    def at(a: float, b: float) -> tuple[float, float]:
        return 250 + 130 * a + 260 * b, 440 - 170 * a - 40 * b

    for b in u:  # one line for each camber
        s.poly(*zip(at(0, b), at(1, b), strict=True), AMBER, 5)
    for a in u:  # one line for each angle of attack
        s.poly(*zip(at(a, 0), at(a, 1), strict=True), CYAN, 5)
    x, y = at(0.6, 0.4)
    s.circle(x, y, 13, fill=MAGENTA)
    # A cambered airfoil, nose to the left and tilted up: thickness on a curved middle line
    t = np.linspace(0, 1, 40)
    half = 0.6 * (0.2969 * np.sqrt(t) - 0.126 * t - 0.3516 * t**2 + 0.2843 * t**3 - 0.1036 * t**4)
    middle = 0.32 * t * (1 - t)
    xs = np.concatenate([t, t[::-1]]) - 0.5
    ys = np.concatenate([middle + half, (middle - half)[::-1]])
    tilt = np.radians(-10)
    px = 400 + 420 * (xs * np.cos(tilt) - ys * np.sin(tilt))
    py = 150 - 420 * (xs * np.sin(tilt) + ys * np.cos(tilt))
    s.poly(px, py, AMBER, 5, fill="#3a2a14")
    s.line(400, 150, 400, 55, CYAN, 6, arrow=True)  # the lift
    _frame(s)


def mavlink(s: Svg) -> None:
    """A drone and a ground station joined by a row of bytes."""
    for cx, cy in ((95, 150), (205, 150), (95, 250), (205, 250)):  # the drone's four rotors
        s.circle(cx, cy, 34, stroke=CYAN, sw=5)
        s.line(cx, cy, 150, 200, CYAN, 5)
    s.rect(125, 180, 50, 40, CYAN, "#0f2a3a", 8, 5)
    s.rect(590, 150, 150, 100, EDGE, "#14243a", 10, 5)  # the ground station's screen
    s.line(620, 280, 710, 280, EDGE, 6)
    s.line(665, 250, 665, 280, EDGE, 6)
    for k, color in enumerate((GREEN, MAGENTA, AMBER, AMBER, AMBER, BLUE)):  # one packet
        s.rect(268 + k * 50, 180, 40, 40, color, "#14243a", 6, 5)
    s.text(400, 390, "FD 09 00 00 2A 01", 40, MUTE, "middle", 500)
    _frame(s)


def quaternions(s: Svg) -> None:
    """A paper airplane turned about an axis through it, above four boxes labeled w, x, y and z."""
    s.poly([540, 300, 340, 380, 540], [130, 170, 230, 290, 130], CYAN, 6, fill="#0f2a3a")  # the airplane
    s.line(540, 130, 340, 230, CYAN, 5)
    s.line(170, 120, 650, 300, GREEN, 6)  # the axis of the turn, through the airplane
    t = np.linspace(-2.6, 1.6, 40)  # an arc around the axis
    s.poly(606 + 22 * np.cos(t), 284 + 56 * np.sin(t), AMBER, 5)
    for k, name in enumerate("wxyz"):
        color = GREEN if k == 0 else EDGE
        s.rect(92 + k * 160, 350, 136, 96, color, "#14243a", 10, 5)
        s.text(160 + k * 160, 414, name, 48, color, "middle", 500)
    _frame(s)


def quaternions_python(s: Svg) -> None:
    """Four boxes labeled w, x, y and z, an arrow, and a line of Python that reads them with SciPy."""
    for k, name in enumerate("wxyz"):
        color = GREEN if k == 0 else EDGE
        s.rect(92 + k * 160, 70, 136, 96, color, "#14243a", 10, 5)
        s.text(160 + k * 160, 134, name, 48, color, "middle", 500)
    s.line(400, 190, 400, 262, INK, 6, arrow=True)
    s.rect(60, 290, 680, 110, CYAN, "#0f2a3a", 14, 5)
    s.text(400, 362, "Rotation.from_quat(q)", 44, CYAN, "middle", 500)
    _frame(s)


def gimbal_lock(s: Svg) -> None:
    """Three nested rings, two of them lying in the same plane, with a line through their shared axis."""
    t = np.linspace(0, 2 * np.pi, 80)
    s.poly(400 + 62 * np.cos(t), 250 + 185 * np.sin(t), EDGE, 6)  # the ring that still turns freely
    s.poly(400 + 190 * np.cos(t), 250 + 70 * np.sin(t), AMBER, 6)  # two rings, lying flat together
    s.poly(400 + 150 * np.cos(t), 250 + 55 * np.sin(t), GREEN, 6)
    s.line(400, 40, 400, 460, CYAN, 5, dash="12 10")  # the one axis the two rings now share
    _frame(s)


def rotation_matrix(s: Svg) -> None:
    """A three by three grid of numbers, with an arrow turned to a new direction beside it."""
    values = (("0.87", "-0.5", "0"), ("0.5", "0.87", "0"), ("0", "0", "1"))
    for row, line in enumerate(values):
        for col, value in enumerate(line):
            color = (CYAN, AMBER, GREEN)[col]  # one color a column: where each axis ends up
            s.rect(60 + col * 132, 76 + row * 120, 116, 104, color, "#14243a", 10, 5)
            s.text(118 + col * 132, 144 + row * 120, value, 38, color, "middle", 500)
    s.line(520, 380, 740, 380, EDGE, 6, arrow=True)  # a vector, before
    s.line(520, 380, 710, 270, INK, 6, arrow=True)  # and after a turn of 30 degrees
    _frame(s)


def chapter_10(s: Svg) -> None:
    """A file drawn as a row of packets of different sizes, each starting with a header."""
    y = 110
    for row in ((90, 230, 150, 190), (310, 120, 230), (160, 280, 220)):
        x = 60
        for k, w in enumerate(row):
            color = (CYAN, AMBER, MAGENTA, GREEN)[(k + len(row)) % 4]
            s.rect(x, y, w - 14, 76, color, "#14243a", 8, 5)
            s.rect(x, y, 34, 76, color, color, 8, 5)  # the packet's header
            x += w
        y += 104
    _frame(s)


def fpga_explained(s: Svg) -> None:
    """A grid of small squares joined by lines, with a few squares lit."""
    xs = [130 + c * 135 for c in range(5)]
    ys = [100 + r * 150 for r in range(3)]
    for y in ys:  # the wires between the cells
        s.line(xs[0], y, xs[-1], y, EDGE, 3, op=0.5)
    for x in xs:
        s.line(x, ys[0], x, ys[-1], EDGE, 3, op=0.5)
    lit = {(0, 1), (1, 1), (1, 2), (1, 3), (2, 3)}  # the cells one circuit uses
    for r, y in enumerate(ys):
        for c, x in enumerate(xs):
            on = (r, c) in lit
            s.rect(x - 34, y - 34, 68, 68, GREEN if on else EDGE, "#10321c" if on else "#14243a", 10, 5)
    s.poly([xs[1], xs[1], xs[3], xs[3]], [ys[0], ys[1], ys[1], ys[2]], GREEN, 7)  # the path joining them
    for r, c in lit:
        s.rect(xs[c] - 34, ys[r] - 34, 68, 68, GREEN, "#10321c", 10, 5)
    _frame(s)


def fpga_hello_world(s: Svg) -> None:
    """A chip with a row of eight LEDs, some lit, and a serial waveform leaving it."""
    s.rect(250, 70, 300, 200, EDGE, "#14243a", 14, 5)
    for k in range(6):  # the chip's pins, on its left and right sides
        y = 96 + k * 30
        s.line(214, y, 250, y, EDGE, 5)
        s.line(550, y, 586, y, EDGE, 5)
    for k, lit in enumerate((1, 0, 1, 1, 0, 0, 1, 0)):  # the count on the LEDs
        s.circle(288 + k * 32, 170, 11, GREEN if lit else "none", GREEN, 3, 1.0 if lit else 0.45)
    # the serial line: idle high, a start bit, then data bits
    xs = [60, 170, 170, 230, 230, 350, 350, 410, 410, 530, 530, 590, 590, 740]
    ys = [360, 360, 440, 440, 440, 440, 360, 360, 440, 440, 360, 360, 360, 360]
    s.poly(xs, ys, CYAN, 7)
    _frame(s)


def fpga_counting_leds(s: Svg) -> None:
    """Eight LEDs in a row showing a binary number, with the count rising below them."""
    bits = (0, 1, 0, 1, 1, 0, 1, 0)
    for k, lit in enumerate(bits):
        x = 120 + k * 80
        s.circle(x, 170, 26, GREEN if lit else "none", GREEN, 4, 1.0 if lit else 0.45)
        s.text(x, 262, str(lit), 44, INK if lit else MUTE, "middle", 600)
    xs, ys = [80.0], [420.0]  # the count as a rising staircase
    for k in range(8):
        xs += [80 + (k + 1) * 80, 80 + (k + 1) * 80]
        ys += [420 - k * 12, 420 - (k + 1) * 12]
    s.poly(xs, ys, CYAN, 6)
    _frame(s)


def fpga_open_source_stack(s: Svg) -> None:
    """A file passing through three tool stages into a grid of logic cells, a few of them lit."""
    s.rect(60, 180, 100, 140, EDGE, "#14243a", 8, 5)  # the Verilog file
    for k in range(4):
        s.line(80, 212 + k * 26, 140 - (k % 2) * 22, 212 + k * 26, CYAN, 5)
    for k in range(3):  # synthesis, place and route, bitstream
        x = 210 + k * 96
        s.line(x - 38, 250, x - 12, 250, EDGE, 5, arrow=True)
        s.rect(x, 216, 46, 68, AMBER, "#3a2c10", 10, 5)
    s.line(460, 250, 486, 250, EDGE, 5, arrow=True)
    s.rect(500, 110, 250, 280, EDGE, "#14243a", 14, 5)  # the chip
    lit = {(0, 1), (1, 1), (1, 2), (2, 2), (3, 0)}
    for r in range(4):
        for c in range(4):
            on = (r, c) in lit
            s.rect(528 + c * 52, 146 + r * 56, 36, 40, GREEN, GREEN if on else "none", 6, 3, 1.0 if on else 0.45)


def fpga_adc_to_nominal(s: Svg) -> None:
    """An analog curve entering a chip, and a row of sampled points leaving it."""
    s.rect(300, 130, 200, 200, EDGE, "#14243a", 14, 5)
    for k in range(5):  # the chip's pins, on its left and right sides
        y = 160 + k * 35
        s.line(264, y, 300, y, EDGE, 5)
        s.line(500, y, 536, y, EDGE, 5)
    s.text(400, 246, "ADC", 46, INK, "middle", 500)
    x = np.linspace(30, 250, 80)  # the analog input
    s.poly(x, 230 - 90 * np.sin((x - 30) / 220 * 2 * np.pi), AMBER, 7)
    xs = np.linspace(560, 770, 9)  # its samples
    for px, py in zip(xs, 230 - 90 * np.sin((xs - 560) / 210 * 2 * np.pi), strict=True):
        s.line(px, 230, px, py, CYAN, 4)
        s.circle(px, py, 9, CYAN, CYAN, 3)
    _frame(s)


def legacy_vs_purpose_built_lakehouse(s: Svg) -> None:
    """A dimmed, dashed legacy lakehouse below, with one arrow up to the purpose-built lakehouse."""
    s.rect(120, 96, 560, 120, GREEN, "#10321c", 22, 5)
    s.text(400, 172, "Purpose-built", 46, INK, "middle", 500)
    s.path(
        "M142 290H658a22 22 0 0 1 22 22V388a22 22 0 0 1 -22 22H142a22 22 0 0 1 -22 -22V312a22 22 0 0 1 22 -22Z",
        "#14243a",
        EDGE,
        4,
        0.55,
        'stroke-dasharray="16 12"',
    )
    s.text(400, 366, "Legacy lakehouse", 46, INK, "middle", 500, 0.55)
    s.line(400, 280, 400, 228, INK, 6, arrow=True)
    _frame(s)


def replacing_a_historian(s: Svg) -> None:
    """A noisy raw trace with one spike, and the flat line a deadband stores."""
    g = _rng("historian")
    x = np.linspace(20, 780, 380)
    raw = 300 + g.normal(0, 9, x.size)
    raw[188:192] -= 190
    s.poly(x, raw, CYAN, 4)
    s.poly([20, 780], [300, 300], AMBER, 7)
    s.line(20, 250, 780, 250, AMBER, 2, dash="10 10", op=0.6)
    s.line(20, 350, 780, 350, AMBER, 2, dash="10 10", op=0.6)


def derived_channels(s: Svg) -> None:
    """A noisy channel, an arrow through a function, and the smooth channel it makes."""
    g = _rng("derived")
    x = np.linspace(30, 300, 140)
    s.poly(x, 250 - 60 * np.sin((x - 30) / 86) + g.normal(0, 12, x.size), CYAN, 4)
    s.line(322, 250, 372, 250, INK, 6, arrow=True)
    s.rect(390, 196, 110, 108, EDGE, "#14243a", 18, 5)
    s.text(445, 268, "f(x)", 44, INK, "middle", 500)
    s.line(512, 250, 562, 250, INK, 6, arrow=True)
    x2 = np.linspace(580, 770, 100)
    s.poly(x2, 250 - 60 * np.sin((x2 - 580) / 60.5), GREEN, 6)
    _frame(s)


def self_serve_telemetry_access(s: Svg) -> None:
    """A query box above the rows it returns."""
    s.rect(70, 70, 660, 92, CYAN, "#14243a", 18, 5)
    s.text(104, 132, "SELECT ... FROM runs", 40, INK, "start", 500)
    for k in range(4):
        y = 214 + k * 62
        s.rect(70, y, 200, 40, EDGE, "#16233a", 8, 3)
        s.rect(290, y, 200, 40, EDGE, "#16233a", 8, 3)
        s.rect(510, y, 220, 40, GREEN if k == 0 else EDGE, "#16233a", 8, 3)
    _frame(s)


def live_monitoring_vs_post_test_review(s: Svg) -> None:
    """A trace up to a "now" line, with the part already recorded shaded."""
    g = _rng("live")
    x = np.linspace(20, 560, 280)
    y = 270 - 70 * np.sin(x / 70) + g.normal(0, 7, x.size)
    s.poly([20, 560, 560, 20], [90, 90, 430, 430], "none", 0, fill="#14243a", op=0.8)
    s.poly(x, y, CYAN, 5)
    s.line(560, 60, 560, 450, AMBER, 5)
    s.circle(560, float(y[-1]), 11, fill=AMBER)
    s.text(580, 100, "now", 40, AMBER, "start", 600)


# name: (drawing, whether the panel has its dashed grid, scale of a drawing made on a 640 x 400 panel)
def state_space_models(s: Svg) -> None:
    """A pendulum phase portrait: closed orbits around the origin, and rotation curves above and below."""
    cx, cy = 400, 250
    s.line(80, cy, 720, cy, MUTE, 2.5, op=0.6)
    s.line(cx, 70, cx, 430, MUTE, 2.5, op=0.6)
    a = np.linspace(0, 2 * np.pi, 120)
    for rx, ry in ((70, 50), (140, 100)):
        s.poly(cx + rx * np.cos(a), cy + ry * np.sin(a), CYAN, 5)
    x = np.linspace(80, 720, 160)
    omega = np.sqrt(2 * (1.6 + np.cos((x - cx) / 100)))  # rotation: the pendulum never stalls
    s.poly(x, cy - 30 - 50 * omega, AMBER, 5)
    s.poly(x, cy + 30 + 50 * omega, AMBER, 5)
    s.circle(cx, cy, 10, fill=GREEN)
    s.text(716, cy - 14, "θ", 24, MUTE, "end", 600)
    s.text(cx + 14, 92, "ω", 24, MUTE, "start", 600)


def stability(s: Svg) -> None:
    """A path that winds into an equilibrium, inside the dashed ring that bounds it."""
    cx, cy = 400, 250
    a = np.linspace(0, 2 * np.pi, 160)
    s.poly(cx + 200 * np.cos(a), cy + 200 * np.sin(a), CYAN, 4, dash="12 10")
    s.poly(cx + 78 * np.cos(a), cy + 78 * np.sin(a), MUTE, 4, op=0.8)
    th = np.linspace(0, 6.2 * np.pi, 360)
    rad = 170 * np.exp(-th / 4.4)
    s.poly(cx + rad * np.cos(th + 0.6), cy + rad * np.sin(th + 0.6), AMBER, 6)
    s.circle(cx, cy, 12, fill=GREEN)


def linear_systems(s: Svg) -> None:
    """A damped oscillation inside a dashed exponential envelope, above a time axis."""
    x0, x1, cy = 80, 720, 250
    s.line(x0, cy, x1, cy, MUTE, 2.5, op=0.6)
    s.line(x0, 70, x0, 430, MUTE, 2.5, op=0.6)
    x = np.linspace(x0, x1, 240)
    decay = np.exp(-(x - x0) / 230)
    s.poly(x, cy - 150 * decay, AMBER, 4, dash="10 8")
    s.poly(x, cy + 150 * decay, AMBER, 4, dash="10 8")
    s.poly(x, cy - 150 * decay * np.cos((x - x0) / 34), CYAN, 6)
    s.circle(x0, cy - 150, 10, fill=GREEN)
    s.text(x1, cy + 32, "t", 24, MUTE, "end", 600)


def input_output_behavior(s: Svg) -> None:
    """A dashed step input and a solid output that overshoots, rings and settles."""
    s.line(100, 420, 730, 420, MUTE, 2.5, op=0.6)
    s.line(100, 80, 100, 420, MUTE, 2.5, op=0.6)
    s.poly([100, 180, 180, 720], [420, 420, 240, 240], AMBER, 5, dash="12 10")
    t = np.linspace(0, 8, 200)
    zeta, w0 = 0.2, 2.0
    wd = w0 * np.sqrt(1 - zeta**2)
    decay = np.exp(-zeta * w0 * t)
    y = 1 - decay * (np.cos(wd * t) + zeta / np.sqrt(1 - zeta**2) * np.sin(wd * t))
    s.poly(180 + 68 * t, 420 - 180 * y, CYAN, 6)
    s.text(716, 446, "t", 24, MUTE, "end", 600)
    s.text(112, 100, "u, y", 24, MUTE, "start", 600)


def controllability(s: Svg) -> None:
    """Reachable states: dots that fill a region on the left and collapse onto a line on the right."""
    g = _rng("controllability")
    for ox, color, on_line in ((60, CYAN, False), (430, AMBER, True)):
        s.line(ox, 420, ox + 310, 420, MUTE, 2.5, op=0.6)
        s.line(ox, 420, ox, 90, MUTE, 2.5, op=0.6)
        cx, cy = ox + 160, 255
        n = 90
        if on_line:
            t = np.clip(g.normal(0, 55, n), -105, 105)
            xs, ys = cx + t, cy - t
            s.line(ox + 40, 385, ox + 290, 135, MUTE, 2, dash="8 8", op=0.5)
        else:
            xs = cx + np.clip(g.normal(0, 55, n), -110, 110)
            ys = cy + np.clip(g.normal(0, 55, n), -110, 110)
        for x, y in zip(xs, ys, strict=True):
            s.circle(float(x), float(y), 5, fill=color, op=0.85)
    _frame(s)


def state_feedback(s: Svg) -> None:
    """A plant block whose output returns through a triangular gain block to its own input."""
    s.rect(250, 120, 300, 130, CYAN, "#0f2a33", 14, 7)
    s.text(400, 198, "ẋ = Ax + Bu", 40, INK, "middle", 500)
    s.line(550, 185, 690, 185, INK, 5, arrow=True)
    s.path("M620 185V370H520", stroke=INK, sw=5)
    s.circle(620, 185, 8, INK)
    s.path("M520 320V420L400 370Z", fill="#1b2434", stroke=AMBER, sw=6)
    s.text(478, 382, "−K", 34, AMBER, "middle", 600)
    s.path("M400 370H150V185H244", stroke=INK, sw=5, extra='marker-end="url(#arrow)"')
    s.text(200, 165, "u", 40, MUTE, "middle", 600)
    s.text(716, 170, "x", 40, MUTE, "middle", 600)


def optimal_control(s: Svg) -> None:
    """Three U-shaped cost curves of different widths, with the minimum of the middle one marked."""
    x = np.linspace(100, 700, 240)
    u = (x - 400) / 300
    for k, color, op in ((2.2, AMBER, 0.9), (0.5, MAGENTA, 0.9), (1.0, CYAN, 1.0)):
        y = 395 - 270 * k * u**2
        keep = y >= 80
        s.poly(x[keep], y[keep], color, 6, op)
    s.line(100, 450, 700, 450, MUTE, 2.5, op=0.6)
    s.line(400, 395, 400, 450, MUTE, 2.5, dash="6 8", op=0.6)
    s.circle(400, 395, 11, fill=YELLOW)
    s.text(400, 486, "K", 26, MUTE, "middle", 600)
    s.text(112, 120, "J", 26, MUTE, "start", 600)


def observers(s: Svg) -> None:
    """A true signal and an observer estimate that starts at zero and converges to it."""
    s.line(80, 400, 730, 400, MUTE, 2.5, op=0.6)
    s.line(80, 90, 80, 410, MUTE, 2.5, op=0.6)
    x = np.linspace(80, 730, 180)
    truth = 230 - 95 * np.sin((x - 80) / 105)
    estimate = truth + (400 - truth[0]) * np.exp(-(x - 80) / 85)  # starts at zero, closes the gap
    s.poly(x, truth, AMBER, 5, dash="12 10")
    s.poly(x, estimate, CYAN, 6)
    s.circle(80, 400, 10, fill=GREEN)
    s.text(716, 440, "t", 24, MUTE, "end", 600)
    s.text(160, 345, "x̂", 28, CYAN, "start", 700)
    s.text(380, 128, "x", 26, AMBER, "middle", 700)


THUMBNAILS: dict[str, tuple[Callable[[Svg], None], bool, float]] = {
    "introduction-to-measurement": (introduction_to_measurement, True, 1.0),
    "alarms": (alarms, True, 1.0),
    "can-bus": (can_bus, True, 1.0),
    "frequency-domain": (frequency_domain, True, 1.0),
    "smith-chart": (smith_chart, False, 1.0),
    "measurement-quality": (measurement_quality, True, 1.0),
    "network-performance": (network_performance, True, 1.0),
    "pid-control": (pid_control, True, 1.0),
    "pid-tuning": (pid_tuning, True, 1.0),
    "rtd-wiring": (rtd_wiring, False, 1.0),
    "cold-junction-compensation": (cold_junction_compensation, True, 1.0),
    "time-series-data": (time_series_data, False, 1.0),
    "data-provenance": (data_provenance, False, 1.0),
    "distributed-control": (distributed_control, False, 1.0),
    "engineering-data": (engineering_data, False, 1.0),
    "matlab-lakehouse": (matlab_lakehouse, False, 1.0),
    "labview-lakehouse": (labview_lakehouse, False, 1.0),
    "systems-engineering": (systems_engineering, False, 1.0),
    "communications": (communications, False, 1.0),
    "choosing-an-industrial-communication-protocol": (
        choosing_an_industrial_communication_protocol,
        False,
        1.0,
    ),
    "introduction-to-control": (introduction_to_control, False, 1.0),
    "opc-ua": (opc_ua, False, 1.0),
    "scpi-cheat-sheet": (scpi_cheat_sheet, False, 1.0),
    "live-dashboard-dash": (live_dashboard_dash, False, 1.0),
    "flight-sdr": (flight_sdr, False, 1.0),
    "sigmf-stream": (sigmf_stream, False, 1.0),
    "rf-radio": (rf_radio, False, 1.0),
    "sensors-and-instrumentation": (sensors_and_instrumentation, True, 1.25),
    "test-design": (test_design, True, 1.25),
    "safety": (safety, True, 1.25),
    "control": (control, True, 1.25),
    "statistical-analysis": (statistical_analysis, True, 1.25),
    "test-data-file-formats": (test_data_file_formats, False, 1.0),
    "mcap-video-lakehouse": (mcap_video_lakehouse, False, 1.0),
    "carpet-plot": (carpet_plot, False, 1.0),
    "airfoil-carpet-plot": (airfoil_carpet_plot, False, 1.0),
    "vn-diagram": (vn_diagram, False, 1.0),
    "quaternions": (quaternions, False, 1.0),
    "quaternions-python": (quaternions_python, False, 1.0),
    "gimbal-lock": (gimbal_lock, False, 1.0),
    "rotation-matrix": (rotation_matrix, False, 1.0),
    "mavlink": (mavlink, False, 1.0),
    "chapter-10": (chapter_10, False, 1.0),
    "fpga-explained": (fpga_explained, False, 1.0),
    "fpga-hello-world": (fpga_hello_world, False, 1.0),
    "fpga-counting-leds": (fpga_counting_leds, False, 1.0),
    "fpga-open-source-stack": (fpga_open_source_stack, False, 1.0),
    "fpga-adc-to-nominal": (fpga_adc_to_nominal, False, 1.0),
    "legacy-vs-purpose-built-lakehouse": (legacy_vs_purpose_built_lakehouse, False, 1.0),
    "replacing-a-historian": (replacing_a_historian, True, 1.0),
    "derived-channels": (derived_channels, False, 1.0),
    "self-serve-telemetry-access": (self_serve_telemetry_access, False, 1.0),
    "live-monitoring-vs-post-test-review": (live_monitoring_vs_post_test_review, True, 1.0),
    "sdr-overview": (sdr_overview, True, 1.0),
    "iq-files-and-sigmf": (iq_files_and_sigmf, False, 1.0),
    "filtering-and-decimation": (filtering_and_decimation, False, 1.0),
    "noise-snr-and-link-budgets": (noise_snr_and_link_budgets, False, 1.0),
    "digital-modulation": (digital_modulation, False, 1.0),
    "synchronization": (synchronization, False, 1.0),
    "discrete-bayes": (discrete_bayes, False, 1.0),
    "kalman-filter-1d": (kalman_filter_1d, False, 1.0),
    "multivariate-kalman": (multivariate_kalman, False, 1.0),
    "tuning-kalman-filters": (tuning_kalman_filters, False, 1.0),
    "nonlinear-filters": (nonlinear_filters, False, 1.0),
    "particle-filters": (particle_filters, False, 1.0),
    "smoothing": (smoothing, False, 1.0),
    "instrument-control-landscape": (instrument_control_landscape, False, 1.0),
    "serial-ports-pyserial": (serial_ports_pyserial, False, 1.0),
    "visa-and-pyvisa": (visa_and_pyvisa, False, 1.0),
    "instrument-drivers": (instrument_drivers, False, 1.0),
    "experiments-and-datasets": (experiments_and_datasets, False, 1.0),
    "test-sequencing-openhtf": (test_sequencing_openhtf, False, 1.0),
    "instro-overview": (instro_overview, False, 1.0),
    "state-space-models": (state_space_models, False, 1.0),
    "stability": (stability, False, 1.0),
    "linear-systems": (linear_systems, False, 1.0),
    "input-output-behavior": (input_output_behavior, False, 1.0),
    "controllability": (controllability, False, 1.0),
    "state-feedback": (state_feedback, False, 1.0),
    "optimal-control": (optimal_control, False, 1.0),
    "observers": (observers, False, 1.0),
}


def light_photo(name: str) -> None:
    """Write ``<name>-light.png``: the photograph with its shadows lifted toward white."""
    import matplotlib.image as mpimg  # only needed here; matplotlib is in the gen group

    img = mpimg.imread(OUT / f"{name}.png")[..., :3].astype(float)
    # a gamma below 1 brightens the shadows most, and a blend with white softens the contrast
    lit = 0.78 * img**0.6 + 0.22
    mpimg.imsave(OUT / f"{name}-light.png", np.clip(lit, 0, 1))


def light_css() -> str:
    """CSS that swaps each thumbnail for its light file when the theme is light."""
    names = [(n, "svg") for n in (*THUMBNAILS, *HAND_DRAWN)] + [(n, "png") for n in PHOTOS]
    head = (
        "/* Generated by gen/guide_thumbnails.py; do not edit. On a light page (Shibuya sets html.light,\n"
        "   also when the system setting is light), each thumbnail shows its -light file. Sphinx copies\n"
        "   the pictures to _images/, so the rules match on the file name. */\n"
    )
    rules = [
        f'html.light img[src$="/{n}.{ext}"] {{\n  content: url("thumbnails/{n}-light.{ext}");\n}}\n'
        for n, ext in sorted(names)
    ]
    return head + "".join(rules)


def main() -> None:
    """Draw every thumbnail, in its dark and light versions."""
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (draw, grid, scale) in THUMBNAILS.items():
        for light in (False, True):
            svg = Svg(grid=grid, scale=scale, light=light)
            draw(svg)
            suffix = "-light" if light else ""
            (OUT / f"{name}{suffix}.svg").write_text(svg.render(), encoding="utf-8")
    for name in HAND_DRAWN:
        dark = (OUT / f"{name}.svg").read_text(encoding="utf-8")
        (OUT / f"{name}-light.svg").write_text(lighten_svg(dark), encoding="utf-8")
    for name in PHOTOS:
        light_photo(name)
    LIGHT_CSS.write_text(light_css(), encoding="utf-8")


if __name__ == "__main__":
    main()
