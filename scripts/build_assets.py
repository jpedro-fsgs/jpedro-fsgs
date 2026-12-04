"""Generate the blueprint-style SVG sheets used by the profile READMEs.

GitHub strips <style> and web fonts from Markdown, but SVGs loaded through <img> keep
their CSS/SMIL animations and @font-face rules with data: URIs. Every sheet embeds a
subset of the fonts it uses: Archivo (variable, pinned to a few width/weight instances)
and IBM Plex Mono, both under the SIL OFL. Icons come from assets/icons (see LICENSES.md).

Usage: python scripts/build_assets.py   (needs: pip install fonttools brotli)
"""
from __future__ import annotations

import base64
import html
import io
import pathlib
import re
from collections import defaultdict

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
ICONS = OUT / "icons"
W = 1200

ARCHIVO = "archivo-latin-wdth-normal.woff2"
# key: (css family, file, axis pins)
FONTS = {
    "display": ("Archivo Expanded", ARCHIVO, {"wdth": 125, "wght": 700}),
    "body": ("Archivo Text", ARCHIVO, {"wdth": 100, "wght": 400}),
    "strong": ("Archivo Semibold", ARCHIVO, {"wdth": 100, "wght": 600}),
    "cond": ("Archivo Condensed", ARCHIVO, {"wdth": 72, "wght": 500}),
    "mono": ("Plex Mono", "ibm-plex-mono-latin-400-normal.woff2", None),
    "mono-m": ("Plex Mono Medium", "ibm-plex-mono-latin-500-normal.woff2", None),
}

# palette: cyanotype sheet, paper linework, cable-tag yellow
PRUSSIAN, DEEP = "#12304d", "#0d2540"
GRID = "#8fb3d9"
PAPER, SOFT, DIM = "#eef2f0", "#b8c7d6", "#7f9bb8"
YELLOW, RED = "#f2c230", "#e5533d"


# ------------------------------------------------------------------ fonts ---
_CACHE: dict[str, TTFont] = {}


def _font(key: str) -> TTFont:
    if key not in _CACHE:
        _, file, axes = FONTS[key]
        f = TTFont(ROOT / "assets" / "fonts" / file)
        if axes:
            f = instancer.instantiateVariableFont(f, axes)
        _CACHE[key] = f
    return _CACHE[key]


def measure(key: str, s: str, size: float) -> float:
    f = _font(key)
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    return sum(hmtx[cmap.get(ord(ch), cmap[32])][0] for ch in s) * size / upm


def wrap(key: str, s: str, size: float, width: float) -> list[str]:
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if cur and measure(key, trial, size) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur] if cur else lines


def subset_font(key: str, chars: set[str]) -> str:
    buf = io.BytesIO()
    f = TTFont()
    _font(key).save(buf)
    buf.seek(0)
    f = TTFont(buf)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga", "calt"]
    sub = subset.Subsetter(opts)
    sub.populate(text="".join(chars) + " ")
    sub.subset(f)
    out = io.BytesIO()
    f.flavor = "woff2"
    f.save(out)
    return base64.b64encode(out.getvalue()).decode()


# -------------------------------------------------------------------- svg ---
class Svg:
    """Collects text per font so each file only embeds the glyphs it uses."""

    def __init__(self, width: int, height: int):
        self.w, self.h = width, height
        self.parts: list[str] = []
        self.chars: dict[str, set[str]] = defaultdict(set)
        self.css: list[str] = []

    def add(self, s: str) -> None:
        self.parts.append(s)

    def text(self, font: str, s: str, x: float, y: float, size: float, fill: str, extra: str = "") -> str:
        self.chars[font].update(s)
        return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONTS[font][0]}" font-size="{size}" '
                f'fill="{fill}" {extra}>{html.escape(s)}</text>')

    def render(self, title: str) -> str:
        faces = [f"@font-face{{font-family:'{FONTS[k][0]}';src:url(data:font/woff2;base64,"
                 f"{subset_font(k, c)}) format('woff2');}}" for k, c in self.chars.items()]
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{html.escape(title)}">'
                f"<title>{html.escape(title)}</title><style>{''.join(faces + self.css)}</style>"
                + "".join(self.parts) + "</svg>\n")


def sheet(svg: Svg, rx: int = 10) -> None:
    """Cyanotype paper with a minor/major drafting grid and a drawing border."""
    w, h = svg.w, svg.h
    svg.add(f'<defs><pattern id="g1" width="12" height="12" patternUnits="userSpaceOnUse">'
            f'<path d="M12 0H0V12" fill="none" stroke="{GRID}" stroke-opacity=".07"/></pattern>'
            f'<pattern id="g2" width="60" height="60" patternUnits="userSpaceOnUse">'
            f'<path d="M60 0H0V60" fill="none" stroke="{GRID}" stroke-opacity=".16"/></pattern></defs>'
            f'<rect width="{w}" height="{h}" rx="{rx}" fill="{PRUSSIAN}"/>'
            f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#g1)"/>'
            f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#g2)"/>'
            f'<rect x="10" y="10" width="{w - 20}" height="{h - 20}" fill="none" stroke="{PAPER}" stroke-opacity=".55"/>')


def dim_line(svg: Svg, x1: float, x2: float, y: float, label: str) -> None:
    """Engineering dimension: extension ticks, arrowheads and a centred label."""
    tw = measure("cond", label, 14) + 16
    mid = (x1 + x2) / 2
    a = 7
    svg.add(f'<g stroke="{SOFT}" stroke-width="1" fill="none">'
            f'<path d="M{x1} {y - 9}V{y + 9}M{x2} {y - 9}V{y + 9}"/>'
            f'<path d="M{x1} {y}H{mid - tw / 2}M{mid + tw / 2} {y}H{x2}"/></g>'
            f'<path d="M{x1} {y}l{a} -3v6zM{x2} {y}l-{a} -3v6z" fill="{SOFT}"/>')
    svg.add(svg.text("cond", label, mid, y + 5, 14, SOFT, 'text-anchor="middle"'))


def title_block(svg: Svg, x: float, y: float, cells: list[tuple[str, str, float, str]], h: float = 64) -> None:
    """A drawing title block: boxed cells with a small caption over each value.
    cells: (caption, value, width, value_font)"""
    total = sum(c[2] for c in cells)
    svg.add(f'<rect x="{x}" y="{y}" width="{total}" height="{h}" fill="{DEEP}" stroke="{PAPER}" stroke-opacity=".7"/>')
    cx = x
    for i, (cap, val, w, font) in enumerate(cells):
        if i:
            svg.add(f'<line x1="{cx}" y1="{y}" x2="{cx}" y2="{y + h}" stroke="{PAPER}" stroke-opacity=".45"/>')
        svg.add(svg.text("cond", cap, cx + 12, y + 20, 13, DIM))
        size = 26 if font == "display" else 17
        svg.add(svg.text(font, val, cx + 12, y + h - 15, size, PAPER))
        cx += w


def icon(path: pathlib.Path, x: float, y: float, size: float, color: str, stroke: bool) -> str:
    """Inline a 24x24 icon (Lucide = stroked, Simple Icons = filled)."""
    raw = path.read_text()
    inner = "".join(re.findall(r"<path[^>]*/>|<circle[^>]*/>|<rect[^>]*/>|<line[^>]*/>|<polyline[^>]*/>", raw))
    inner = re.sub(r"\s+", " ", inner)
    k = size / 24
    if stroke:
        style = f'fill="none" stroke="{color}" stroke-width="{1.7 / k * k:.2f}" stroke-linecap="round" stroke-linejoin="round"'
    else:
        style = f'fill="{color}"'
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.3f})" {style}>{inner}</g>'


def flow(path_d: str, dur: float, begin: float, color: str = YELLOW) -> str:
    return (f'<circle r="3" fill="{color}"><animateMotion path="{path_d}" dur="{dur}s" begin="{begin}s" '
            f'repeatCount="indefinite"/></circle>')


# ----------------------------------------------------------------- header ---
def typing(svg: Svg, phrases: list[str], x: float, y: float, size: float, slot: float, uid: str) -> None:
    """Type / hold / erase each phrase in turn, char by char, with a block cursor."""
    adv = size * 0.6
    total = slot * len(phrases)
    out, cur = [], [(0.0, x)]
    for i, p in enumerate(phrases):
        L = 1 / len(phrases)
        s, n = i * L, len(p)
        type_end, hold_end, erase_end = s + .5 * L, s + .84 * L, s + .96 * L
        keys = [(0.0, 0)] + [(s + (type_end - s) * c / n, c) for c in range(n + 1)]
        keys += [(hold_end + (erase_end - hold_end) * (n - c) / n, c) for c in range(n, -1, -1)] + [(1.0, 0)]
        keys = dedupe(keys)
        out.append(f'<clipPath id="{uid}{i}"><rect x="{x}" y="{y - size}" height="{size * 1.5}" width="0">'
                   f'<animate attributeName="width" values="{";".join(f"{c * adv:.1f}" for _, c in keys)}" '
                   f'keyTimes="{";".join(f"{t:.4f}" for t, _ in keys)}" calcMode="discrete" dur="{total}s" '
                   f'repeatCount="indefinite"/></rect></clipPath>')
        out.append(f'<g clip-path="url(#{uid}{i})">{svg.text("mono", p, x, y, size, PAPER)}</g>')
        cur += [(t, x + c * adv) for t, c in keys if s <= t <= s + L]
    pairs = dedupe(sorted(cur) + [(1.0, x)])
    out.append(f'<rect y="{y - size * .82}" width="{adv:.1f}" height="{size * 1.05:.1f}" fill="{YELLOW}">'
               f'<animate attributeName="x" values="{";".join(f"{v:.1f}" for _, v in pairs)}" '
               f'keyTimes="{";".join(f"{t:.4f}" for t, _ in pairs)}" calcMode="discrete" dur="{total}s" repeatCount="indefinite"/>'
               f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" repeatCount="indefinite"/></rect>')
    svg.add("".join(out))


def dedupe(keys):
    out = []
    for t, v in keys:
        if out and abs(out[-1][0] - t) < 1e-6:
            out[-1] = (t, v)
        else:
            out.append((t, v))
    return out


def header(lang: str) -> str:
    c = COPY[lang]
    svg = Svg(W, 440)
    sheet(svg, 12)
    svg.add(svg.text("display", "João Pedro", 56, 128, 66, PAPER, 'letter-spacing="-1"'))
    svg.add(svg.text("display", "Gonçalves", 56, 200, 66, PAPER, 'letter-spacing="-1"'))
    for k, line in enumerate(c["role"]):
        svg.add(svg.text("body", line, 58, 248 + k * 28, 20, SOFT))
    svg.add(svg.text("mono", "$", 58, 342, 18, YELLOW))
    typing(svg, c["typing"], 80, 342, 18, 4.6, "t")

    # topology drawn as a schematic: labelled boxes, orthogonal wiring, packets
    bw, bh = 118, 36
    nodes = c["topology"]
    pos = {k: (x, y) for k, (x, y, _) in nodes.items()}

    def port(k, side):
        x, y = pos[k]
        return {"l": (x - bw / 2, y), "r": (x + bw / 2, y), "t": (x, y - bh / 2), "b": (x, y + bh / 2)}[side]

    wires = [  # (from, side, to, side, via)
        ("client", "r", "gateway", "l", None),
        ("gateway", "r", "agent", "l", None),
        ("agent", "r", "llm", "l", None),
        ("gateway", "b", "queue", "t", None),
        ("agent", "b", "tools", "t", None),
        ("tools", "r", "vectors", "l", None),
        ("llm", "b", "vectors", "t", None),
        ("sensors", "r", "queue", "l", None),
        ("queue", "b", "cluster", "l", "corner"),
        ("tools", "b", "cluster", "t", None),
    ]
    paths = []
    for a, sa, b, sb, via in wires:
        (x1, y1), (x2, y2) = port(a, sa), port(b, sb)
        if via == "corner":
            d = f"M{x1:.0f} {y1:.0f}V{y2:.0f}H{x2:.0f}"
        elif x1 == x2 or y1 == y2:
            d = f"M{x1:.0f} {y1:.0f}L{x2:.0f} {y2:.0f}"
        else:
            d = f"M{x1:.0f} {y1:.0f}V{(y1 + y2) / 2:.0f}H{x2:.0f}V{y2:.0f}"
        paths.append(d)
    svg.add("".join(f'<path d="{d}" fill="none" stroke="{SOFT}" stroke-width="1.3"/>' for d in paths))
    for k, (x, y) in pos.items():
        hot = k == "llm"
        svg.add(f'<rect x="{x - bw / 2}" y="{y - bh / 2}" width="{bw}" height="{bh}" fill="{DEEP}" '
                f'stroke="{YELLOW if hot else PAPER}" stroke-opacity="{1 if hot else .8}"/>')
        svg.add(svg.text("strong", nodes[k][2], x, y + 5.5, 15, YELLOW if hot else PAPER, 'text-anchor="middle"'))
    timing = [(2.2, 0), (2.2, .7), (2.2, 1.4), (2.6, .3), (2.4, 1.1), (2.4, 1.9), (2.6, .5), (2.8, 1.6), (3.0, .9), (2.6, 2.3)]
    svg.add("".join(flow(d, dur, b) for d, (dur, b) in zip(paths, timing)))
    xs = [x for x, _ in pos.values()]
    dim_line(svg, min(xs) - bw / 2, max(xs) + bw / 2, 52, c["dim"])

    title_block(svg, W - 10 - 560, 440 - 10 - 64, [
        (c["tb"][0], "jp-fsgs", 140, "strong"),
        (c["tb"][1], "Goiânia, GO", 160, "strong"),
        (c["tb"][2], "1:1", 90, "strong"),
        (c["tb"][3], c["sheet"].format(1), 170, "strong"),
    ])
    return svg.render("João Pedro Gonçalves")


# ----------------------------------------------------------------- status ---
def sparkline(svg: Svg, x: float, y: float, w: float, h: float, seed: int, color: str, uid: str) -> None:
    import random
    rnd = random.Random(seed)
    step, n = 6, int(w / 6) + 1
    v, vals = .5, []
    for _ in range(n):
        v = min(.95, max(.08, v + rnd.uniform(-.22, .22)))
        vals.append(v)
    vals[-1] = vals[0]
    pts = [(i * step, h - vals[i] * h) for i in range(n)] + [((n - 1 + i) * step, h - vals[i] * h) for i in range(1, n)]
    line = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    svg.add(f'<clipPath id="{uid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
            f'<g clip-path="url(#{uid})"><g transform="translate({x} {y})"><g>'
            f'<polyline points="{line}" fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;-{(n - 1) * step} 0" '
            f'dur="{rnd.uniform(8, 13):.1f}s" repeatCount="indefinite"/></g></g></g>')


def status(lang: str) -> str:
    c = COPY[lang]
    rows = c["units"]
    top, rh = 108, 50
    h = top + rh * len(rows) + 90
    svg = Svg(W, h)
    sheet(svg)
    svg.add(svg.text("mono", "jp@goiania:~$ ", 40, 58, 17, YELLOW) + svg.text("mono", "status --now", 40 + 14 * 17 * .6, 58, 17, PAPER))
    svg.add(f'<circle cx="{W - 128}" cy="52" r="5" fill="{RED}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>')
    svg.add(svg.text("strong", c["live"], W - 114, 58, 16, PAPER))
    svg.add(f'<line x1="10" y1="80" x2="{W - 10}" y2="80" stroke="{PAPER}" stroke-opacity=".45"/>')
    for i, (unit, state, desc) in enumerate(rows):
        y = top + rh * i + 24
        active = state == "on"
        color = YELLOW if active else GRID
        if i:
            svg.add(f'<line x1="40" y1="{y - 30}" x2="{W - 40}" y2="{y - 30}" stroke="{GRID}" stroke-opacity=".18"/>')
        svg.add(f'<rect x="40" y="{y - 12}" width="10" height="10" fill="{color if active else "none"}" stroke="{color}"/>')
        svg.add(svg.text("mono-m", unit, 66, y, 17, PAPER))
        svg.add(svg.text("cond", c["states"][state], 206, y, 16, color))
        svg.add(svg.text("body", desc, 310, y, 18, SOFT))
        sparkline(svg, 950, y - 24, 206, 28, 40 + i * 7, color, f"s{i}")
    fy = h - 44
    svg.add(f'<line x1="10" y1="{fy - 36}" x2="{W - 10}" y2="{fy - 36}" stroke="{PAPER}" stroke-opacity=".45"/>')
    svg.add(svg.text("body", c["status_foot"], 40, fy, 15, DIM))
    svg.add(svg.text("cond", c["sheet"].format(2), W - 40, fy, 15, DIM, 'text-anchor="end"'))
    return svg.render(c["status_title"])


# --------------------------------------------------------- projects sheet ---
def projects_banner(lang: str) -> str:
    """Architecture matrix: one column per project, one row per layer, wired top-down."""
    c = COPY[lang]
    projects, layers = c["projects"], c["layers"]
    left, top, colw, rowh = 196, 196, 160, 74
    h = top + rowh * len(layers) + 104
    svg = Svg(W, h)
    sheet(svg)
    svg.add(svg.text("display", c["proj_title"], 40, 72, 34, PAPER))
    svg.add(svg.text("body", c["proj_sub"], 40, 104, 17, SOFT))
    for r, name in enumerate(layers):
        y = top + r * rowh
        svg.add(svg.text("cond", name, 40, y + 42, 16, DIM))
        svg.add(f'<line x1="40" y1="{y + rowh}" x2="{W - 40}" y2="{y + rowh}" stroke="{GRID}" stroke-opacity=".18"/>')
    for i, p in enumerate(projects):
        cx = left + i * colw + colw / 2
        # cable tag with the project number, matching the cards below
        svg.add(f'<path d="M{cx - 16} {top - 30}h32v18l-16 8l-16 -8z" fill="{YELLOW}"/>')
        svg.add(svg.text("strong", str(i + 1), cx, top - 15, 15, PRUSSIAN, 'text-anchor="middle"'))
        svg.add(svg.text("strong", p["short"], cx, top - 40, 15, PAPER, 'text-anchor="middle"'))
        cells = p["stack"]
        ys = []
        for r, label in enumerate(cells):
            y = top + r * rowh + rowh / 2
            bw = colw - 22
            if label:
                ys.append(y)
                svg.add(f'<rect x="{cx - bw / 2}" y="{y - 17}" width="{bw}" height="34" fill="{DEEP}" stroke="{PAPER}" stroke-opacity=".75"/>')
                size = 15
                while measure("cond", label, size) > bw - 12:
                    size -= .5
                svg.add(svg.text("cond", label, cx, y + 5, size, PAPER, 'text-anchor="middle"'))
            else:
                svg.add(f'<rect x="{cx - bw / 2}" y="{y - 17}" width="{bw}" height="34" fill="none" stroke="{GRID}" stroke-opacity=".35" stroke-dasharray="3 4"/>')
        for a, b in zip(ys, ys[1:]):
            svg.add(f'<line x1="{cx}" y1="{a + 17}" x2="{cx}" y2="{b - 17}" stroke="{SOFT}" stroke-width="1.3"/>')
        if len(ys) > 1:
            d = f"M{cx} {ys[0] + 17}V{ys[-1] - 17}"
            svg.add(flow(d, 1.4 + .25 * len(ys), i * .45))
    fy = h - 34
    dim_line(svg, left, left + colw * len(projects), fy - 34, c["proj_dim"])
    svg.add(svg.text("cond", c["sheet"].format(3), W - 40, fy + 4, 15, DIM, 'text-anchor="end"'))
    return svg.render(c["proj_title"])


def project_card(lang: str, i: int) -> str:
    p = COPY[lang]["projects"][i]
    c = COPY[lang]
    svg = Svg(600, 290)
    sheet(svg, 10)
    svg.add(f'<path d="M34 34h40v24l-20 10l-20 -10z" fill="{YELLOW}"/>')
    svg.add(svg.text("strong", str(i + 1), 54, 56, 18, PRUSSIAN, 'text-anchor="middle"'))
    svg.add(icon(ICONS / "lucide" / f"{p['icon']}.svg", 528, 34, 36, SOFT, True))
    svg.add(svg.text("display", p["title"], 92, 60, 24, PAPER))
    for k, line in enumerate(wrap("body", p["desc"], 19, 520)[:4]):
        svg.add(svg.text("body", line, 36, 112 + k * 28, 19, SOFT))
    x = 36
    for tag in p["tags"]:
        w = measure("cond", tag, 15) + 20
        svg.add(f'<rect x="{x}" y="228" width="{w:.1f}" height="28" fill="none" stroke="{PAPER}" stroke-opacity=".6"/>')
        svg.add(svg.text("cond", tag, x + 10, 247, 15, PAPER))
        x += w + 8
    live = p.get("live")
    label = c["live_label"] if live else c["code_label"]
    svg.add(f'<circle cx="{564 - measure("strong", label, 15) - 14:.1f}" cy="242" r="5" fill="{RED if live else "none"}" stroke="{RED if live else DIM}"/>')
    svg.add(svg.text("strong", label, 564, 247, 15, PAPER if live else DIM, 'text-anchor="end"'))
    return svg.render(p["title"])


# ---------------------------------------------------------------- toolbox ---
def toolbox(lang: str) -> str:
    c = COPY[lang]
    layers = c["toolbox"]
    top, rh = 130, 92
    h = top + rh * len(layers) + 70
    svg = Svg(W, h)
    sheet(svg)
    svg.add(svg.text("display", c["tool_title"], 40, 72, 34, PAPER))
    svg.add(svg.text("body", c["tool_sub"], 40, 104, 17, SOFT))
    # stack bracket on the left
    svg.add(f'<path d="M262 {top}h-10V{top + rh * len(layers)}h10" fill="none" stroke="{SOFT}"/>')
    for r, (name, ai, tools) in enumerate(layers):
        y = top + r * rh
        color = YELLOW if ai else PAPER
        if r:
            svg.add(f'<line x1="276" y1="{y}" x2="{W - 40}" y2="{y}" stroke="{GRID}" stroke-opacity=".2"/>')
        for k, line in enumerate(wrap("strong", name, 17, 200)):
            svg.add(svg.text("strong", line, 40, y + 44 + k * 21 - (10 if len(wrap("strong", name, 17, 200)) > 1 else 0), 17, YELLOW if ai else PAPER))
        x = 300
        for slug, label in tools:
            cell = 104
            cx = x + cell / 2
            f = ICONS / "simple" / f"{slug}.svg"
            if f.exists():
                svg.add(icon(f, cx - 17, y + 16, 34, color, False))
            else:  # brand without a public icon: drafted as a lettered box
                svg.add(f'<rect x="{cx - 20}" y="{y + 14}" width="40" height="38" fill="none" stroke="{color}" stroke-width="1.6"/>')
                svg.add(svg.text("strong", slug, cx, y + 39, 14 if len(slug) < 4 else 11, color, 'text-anchor="middle"'))
            size = 14
            while measure("cond", label, size) > cell - 8:
                size -= .5
            svg.add(svg.text("cond", label, cx, y + 74, size, SOFT, 'text-anchor="middle"'))
            x += cell
    svg.add(svg.text("cond", c["sheet"].format(4), W - 40, h - 30, 15, DIM, 'text-anchor="end"'))
    svg.add(f'<rect x="40" y="{h - 44}" width="12" height="12" fill="{YELLOW}"/>')
    svg.add(svg.text("body", c["tool_legend"], 62, h - 33, 15, DIM))
    return svg.render(c["tool_title"])


# ----------------------------------------------------------------- footer ---
def footer(lang: str) -> str:
    c = COPY[lang]
    svg = Svg(W, 150)
    sheet(svg, 12)
    svg.add(svg.text("display", c["footer_msg"], 40, 86, 30, PAPER))
    svg.add(svg.text("body", c["footer_sub"], 40, 116, 17, SOFT))
    title_block(svg, W - 10 - 430, 150 - 10 - 64, [
        (c["tb"][4], c["rev"], 260, "strong"),
        (c["tb"][3], c["sheet_end"], 170, "strong"),
    ])
    return svg.render(c["footer_msg"])


# ------------------------------------------------------------------- copy ---
PROJECTS_BASE = [
    dict(icon="scale", tags=["FastAPI", "LlamaIndex", "Qdrant", "Docker"], live=False),
    dict(icon="landmark", tags=["Python", "Qdrant", "Redis", "Cloud Run"], live=True),
    dict(icon="key-round", tags=["Fastify", "TypeScript", "Prisma", "Zod"], live=False),
    dict(icon="graduation-cap", tags=["Next.js", "React", "Tailwind"], live=True),
    dict(icon="folder-kanban", tags=["Spring Boot", "PostgreSQL", "VPS"], live=True),
    dict(icon="chess-knight", tags=["React", "Ollama", "chess.js"], live=False),
]

COPY = {
    "pt": {
        "role": ["Infraestrutura, redes e agentes de IA.", "Sistemas de Informação na UFG, em Goiânia."],
        "typing": [
            "subindo infra que não cai às 3h da manhã",
            "agentes que pensam antes de chamar a ferramenta",
            "LLMs rodando local, sem pedir licença à nuvem",
            "pacotes, sockets e o que acontece entre eles",
            "do notebook pro container, do container pro cluster",
        ],
        "topology": {
            "client": (668, 108, "cliente"), "gateway": (810, 108, "gateway"),
            "agent": (952, 108, "agente"), "llm": (1094, 108, "llm local"),
            "sensors": (668, 216, "sensores"), "queue": (810, 216, "fila"),
            "tools": (952, 216, "ferramentas"), "vectors": (1094, 216, "vetores"),
            "cluster": (1022, 300, "cluster"),
        },
        "dim": "tudo dentro da rede local",
        "tb": ["desenho", "local", "escala", "folha", "revisão"],
        "sheet": "folha {} de 4",
        "live": "ao vivo",
        "status_title": "O que está rodando agora",
        "states": {"on": "ativo", "study": "em estudo"},
        "units": [
            ("agents", "on", "agentes que planejam, usam ferramentas e se corrigem"),
            ("local-llm", "on", "modelos abertos na minha máquina: quantização e inferência"),
            ("infra", "on", "Linux, containers, redes e deploys em nuvem"),
            ("devops", "on", "CI/CD, infraestrutura como código e observabilidade"),
            ("mlops", "study", "do notebook à produção: servir e monitorar modelos"),
            ("distsys", "study", "concorrência, service discovery e mensageria"),
            ("embedded", "on", "sensores, microcontroladores e MQTT"),
        ],
        "status_foot": "7 unidades carregadas, 5 ativas, 2 em estudo, nenhuma falha até agora",
        "proj_title": "Projetos",
        "proj_sub": "Seis projetos em uso ou publicados, desmontados por camada.",
        "proj_dim": "do clique do usuário até onde o código roda",
        "layers": ["interface", "serviço", "lógica", "dados e modelos", "onde roda"],
        "live_label": "no ar",
        "code_label": "código aberto",
        "projects": [
            dict(PROJECTS_BASE[0], short="ANEEL", title="Agente regulatório ANEEL",
                 stack=["interface web", "FastAPI", "agente + ferramentas", "Qdrant", "Docker Compose"],
                 desc="Agente que pesquisa e cita a regulação do setor elétrico. Quando encontra uma norma revogada, "
                      "vai atrás da sucessora por conta própria. Ferramentas com schemas rígidos limitam o que o modelo pode inventar."),
            dict(PROJECTS_BASE[1], short="GoiásFomento", title="Assistente GoiásFomento",
                 stack=["chat com streaming", "API Python", "busca híbrida + rerank", "Qdrant, Redis", "Cloud Run"],
                 desc="Assistente da agência de fomento de Goiás. Busca semântica e por palavra-chave, rerank com "
                      "fallback por timeout e respostas em streaming, rodando com escala a zero."),
            dict(PROJECTS_BASE[2], short="untrivial", title="untrivial",
                 stack=["API REST", "Fastify + Zod", "OAuth2, rotação de tokens", "Prisma", "Node.js"],
                 desc="API de quizzes com login Google via OAuth2, rotação de refresh tokens e validação de contrato "
                      "em todas as rotas. As decisões de arquitetura estão documentadas no repositório."),
            dict(PROJECTS_BASE[3], short="Matriz UFG", title="Matriz Curricular UFG",
                 stack=["Next.js", "", "grafo de pré-requisitos", "localStorage", "web"],
                 desc="Grade interativa dos cursos de computação da UFG. Bloqueia disciplinas pelos pré-requisitos "
                      "e mostra quais matérias seguram o resto do curso."),
            dict(PROJECTS_BASE[4], short="Gerenciador", title="Gerenciador de Projetos",
                 stack=["web", "Spring Boot", "projetos e prazos", "PostgreSQL", "VPS própria"],
                 desc="Gestão de projetos com prazos e descrições. Backend Spring Boot com PostgreSQL rodando em "
                      "VPS própria e frontend publicado separadamente."),
            dict(PROJECTS_BASE[5], short="ollama-chess", title="ollama-chess",
                 stack=["React", "", "chess.js", "modelo local (Ollama)", "máquina local"],
                 desc="Tabuleiro de xadrez em que um modelo rodando na própria máquina comenta cada jogada. "
                      "Nenhuma API externa: o comportamento do modelo vem de um Modelfile."),
        ],
        "tool_title": "Ferramentas",
        "tool_sub": "A pilha de cima a baixo, do modelo ao silício.",
        "tool_legend": "camadas de IA destacadas",
        "toolbox": [
            ("modelos e inferência", True, [("ollama", "Ollama"), ("vllm", "vLLM"), ("huggingface", "Hugging Face"),
                                            ("pytorch", "PyTorch"), ("nvidia", "NVIDIA"), ("qwen", "Qwen"), ("mistralai", "Mistral")]),
            ("agentes e protocolos", True, [("anthropic", "Anthropic"), ("modelcontextprotocol", "MCP"), ("langchain", "LangChain"),
                                            ("LI", "LlamaIndex"), ("n8n", "n8n")]),
            ("operação de modelos", True, [("mlflow", "MLflow"), ("prometheus", "Prometheus"), ("grafana", "Grafana")]),
            ("dados e vetores", False, [("qdrant", "Qdrant"), ("redis", "Redis"), ("postgresql", "PostgreSQL")]),
            ("plataforma", False, [("linux", "Linux"), ("docker", "Docker"), ("kubernetes", "Kubernetes"),
                                   ("terraform", "Terraform"), ("githubactions", "Actions"), ("nginx", "Nginx")]),
            ("nuvem", False, [("AWS", "AWS"), ("googlecloud", "Google Cloud"), ("cloudflare", "Cloudflare"), ("vercel", "Vercel")]),
            ("linguagens", False, [("python", "Python"), ("typescript", "TypeScript"), ("openjdk", "Java"), ("c", "C"), ("go", "Go")]),
            ("embarcados e jogos", False, [("espressif", "ESP32"), ("arduino", "Arduino"), ("godotengine", "Godot")]),
        ],
        "footer_msg": "Bora conversar sobre sistemas?",
        "footer_sub": "LinkedIn, Instagram ou e-mail, nos links lá em cima.",
        "rev": "3, perfil redesenhado",
        "sheet_end": "fim",
    },
    "en": {
        "role": ["Infrastructure, networking and AI agents.", "Information Systems at UFG, in Goiânia."],
        "typing": [
            "shipping infra that won't page me at 3 a.m.",
            "agents that think before they call a tool",
            "running LLMs locally, no cloud permission slip",
            "packets, sockets and what happens between them",
            "notebook to container, container to cluster",
        ],
        "topology": {
            "client": (668, 108, "client"), "gateway": (810, 108, "gateway"),
            "agent": (952, 108, "agent"), "llm": (1094, 108, "local llm"),
            "sensors": (668, 216, "sensors"), "queue": (810, 216, "queue"),
            "tools": (952, 216, "tools"), "vectors": (1094, 216, "vectors"),
            "cluster": (1022, 300, "cluster"),
        },
        "dim": "all inside the local network",
        "tb": ["drawing", "location", "scale", "sheet", "revision"],
        "sheet": "sheet {} of 4",
        "live": "live",
        "status_title": "What's running right now",
        "states": {"on": "active", "study": "learning"},
        "units": [
            ("agents", "on", "agents that plan, call tools and fix their own mistakes"),
            ("local-llm", "on", "open models on my own machine: quantization, inference"),
            ("infra", "on", "Linux, containers, networking and cloud deploys"),
            ("devops", "on", "CI/CD, infrastructure as code and observability"),
            ("mlops", "study", "notebook to production: serving and monitoring models"),
            ("distsys", "study", "concurrency, service discovery and messaging"),
            ("embedded", "on", "sensors, microcontrollers and MQTT"),
        ],
        "status_foot": "7 units loaded, 5 active, 2 learning, no failures so far",
        "proj_title": "Projects",
        "proj_sub": "Six projects in use or published, taken apart layer by layer.",
        "proj_dim": "from the user's click to where the code runs",
        "layers": ["interface", "service", "logic", "data and models", "runs on"],
        "live_label": "live",
        "code_label": "open source",
        "projects": [
            dict(PROJECTS_BASE[0], short="ANEEL", title="ANEEL regulatory agent",
                 stack=["web interface", "FastAPI", "agent + tools", "Qdrant", "Docker Compose"],
                 desc="An agent that researches and cites Brazil's electricity regulation. When it hits a revoked "
                      "rule, it goes after the successor on its own. Strict tool schemas limit what the model can make up."),
            dict(PROJECTS_BASE[1], short="GoiásFomento", title="GoiásFomento assistant",
                 stack=["streaming chat", "Python API", "hybrid search + rerank", "Qdrant, Redis", "Cloud Run"],
                 desc="Assistant for Goiás's state development agency. Semantic and keyword search, reranking with a "
                      "timeout fallback and streamed answers, scaling to zero."),
            dict(PROJECTS_BASE[2], short="untrivial", title="untrivial",
                 stack=["REST API", "Fastify + Zod", "OAuth2, token rotation", "Prisma", "Node.js"],
                 desc="Quiz API with Google sign-in over OAuth2, refresh-token rotation and contract validation on "
                      "every route. Architecture decisions are documented in the repository."),
            dict(PROJECTS_BASE[3], short="UFG curriculum", title="UFG Curriculum Tracker",
                 stack=["Next.js", "", "prerequisite graph", "localStorage", "web"],
                 desc="Interactive curriculum for UFG's computing programs. Locks courses behind their prerequisites "
                      "and shows which ones hold up the rest of the degree."),
            dict(PROJECTS_BASE[4], short="Project manager", title="Project Manager",
                 stack=["web", "Spring Boot", "projects and deadlines", "PostgreSQL", "own VPS"],
                 desc="Project management with deadlines and descriptions. Spring Boot backend with PostgreSQL on "
                      "my own VPS, frontend deployed separately."),
            dict(PROJECTS_BASE[5], short="ollama-chess", title="ollama-chess",
                 stack=["React", "", "chess.js", "local model (Ollama)", "local machine"],
                 desc="A chessboard where a model running on the same machine comments on every move. No external "
                      "API: the model's behaviour comes from a Modelfile."),
        ],
        "tool_title": "Toolbox",
        "tool_sub": "The stack from top to bottom, from the model down to the silicon.",
        "tool_legend": "AI layers highlighted",
        "toolbox": [
            ("models and inference", True, [("ollama", "Ollama"), ("vllm", "vLLM"), ("huggingface", "Hugging Face"),
                                            ("pytorch", "PyTorch"), ("nvidia", "NVIDIA"), ("qwen", "Qwen"), ("mistralai", "Mistral")]),
            ("agents and protocols", True, [("anthropic", "Anthropic"), ("modelcontextprotocol", "MCP"), ("langchain", "LangChain"),
                                            ("LI", "LlamaIndex"), ("n8n", "n8n")]),
            ("model operations", True, [("mlflow", "MLflow"), ("prometheus", "Prometheus"), ("grafana", "Grafana")]),
            ("data and vectors", False, [("qdrant", "Qdrant"), ("redis", "Redis"), ("postgresql", "PostgreSQL")]),
            ("platform", False, [("linux", "Linux"), ("docker", "Docker"), ("kubernetes", "Kubernetes"),
                                 ("terraform", "Terraform"), ("githubactions", "Actions"), ("nginx", "Nginx")]),
            ("cloud", False, [("AWS", "AWS"), ("googlecloud", "Google Cloud"), ("cloudflare", "Cloudflare"), ("vercel", "Vercel")]),
            ("languages", False, [("python", "Python"), ("typescript", "TypeScript"), ("openjdk", "Java"), ("c", "C"), ("go", "Go")]),
            ("embedded and games", False, [("espressif", "ESP32"), ("arduino", "Arduino"), ("godotengine", "Godot")]),
        ],
        "footer_msg": "Let's talk systems?",
        "footer_sub": "LinkedIn, Instagram or email, in the links up top.",
        "rev": "3, profile redrawn",
        "sheet_end": "end",
    },
}


def main() -> None:
    for old in OUT.glob("*.svg"):
        if not old.name.startswith(("activity-", "cube")):
            old.unlink()
    for lang in COPY:
        files = {
            f"header-{lang}.svg": header(lang),
            f"status-{lang}.svg": status(lang),
            f"projects-{lang}.svg": projects_banner(lang),
            f"toolbox-{lang}.svg": toolbox(lang),
            f"footer-{lang}.svg": footer(lang),
        }
        for i in range(len(COPY[lang]["projects"])):
            files[f"project-{i + 1}-{lang}.svg"] = project_card(lang, i)
        for name, data in files.items():
            (OUT / name).write_text(data, encoding="utf-8")
            print(f"{name:28} {len(data) / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
