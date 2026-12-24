"""Generate the terminal-style SVG panels used by the profile READMEs.

GitHub strips <style> and web fonts from Markdown, but SVGs loaded through <img> keep
their CSS/SMIL animations and @font-face rules with data: URIs. Every panel embeds a
subset of the fonts it uses: Geist Mono and Funnel Display (both variable, pinned to a
few instances, SIL OFL). Icons come from assets/icons (see LICENSES.md).

Usage: python scripts/build_assets.py   (needs: pip install fonttools brotli)
"""
from __future__ import annotations

import base64
import html
import io
import math
import pathlib
import random
import re
from collections import defaultdict

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
ICONS = OUT / "icons"
W = 1200

MONO = "geist-mono-latin-wght-normal.woff2"
DISPLAY = "funnel-display-latin-wght-normal.woff2"
FONTS = {  # key: (css family, file, axis pins)
    "mono": ("Geist Mono", MONO, {"wght": 400}),
    "mono-b": ("Geist Mono Semi", MONO, {"wght": 600}),
    "body": ("Geist Mono Light", MONO, {"wght": 300}),
    "title": ("Funnel Display", DISPLAY, {"wght": 700}),
    "display": ("Funnel Display Extra", DISPLAY, {"wght": 800}),
}
MONO_ADV = 0.6

# palette: Alvorada, Noite theme. Purple is structure, crimson is signal (now, live, here).
BG, PANEL, BAR = "#07060d", "#0f0d1a", "#0c0a16"  # fundo, superficie, superficie-baixa
LINE, DOTS = "#241f3a", "#1a1630"  # linha, pontilhado
TEXT, SOFT, DIM = "#ece8f5", "#b4aecb", "#9c96b3"  # texto, texto-2, texto-3
BRAND, ACCENT, SIGNAL = "#7c3aed", "#a07bff", "#f23d5c"  # marca, acento, sinal
TAG, TAG_LINE = "#b89bff", "#3a2e66"  # tag-texto, tag-borda
BRIDGE, ON_BRAND = "#a3348f", "#ffffff"  # ponte (artwork only), sobre-marca


# ------------------------------------------------------------------ fonts ---
_CACHE: dict[str, TTFont] = {}


def _font(key: str) -> TTFont:
    if key not in _CACHE:
        _, file, axes = FONTS[key]
        f = TTFont(ROOT / "assets" / "fonts" / file)
        _CACHE[key] = instancer.instantiateVariableFont(f, axes) if axes else f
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
    _font(key).save(buf)
    buf.seek(0)
    f = TTFont(buf)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern"]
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

    def runs(self, parts: list[tuple[str, str, str]], x: float, y: float, size: float) -> None:
        """A line of (font, text, colour) runs laid out left to right."""
        for font, s, color in parts:
            self.add(self.text(font, s, x, y, size, color, 'xml:space="preserve"'))
            x += measure(font, s, size)

    def render(self, title: str) -> str:
        faces = [f"@font-face{{font-family:'{FONTS[k][0]}';src:url(data:font/woff2;base64,"
                 f"{subset_font(k, c)}) format('woff2');}}" for k, c in self.chars.items()]
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{html.escape(title)}">'
                f"<title>{html.escape(title)}</title><style>{''.join(faces + self.css)}</style>"
                + "".join(self.parts) + "</svg>\n")


def sheet(svg: Svg) -> None:
    """Night background with a faint dot matrix."""
    svg.add(f'<defs><pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">'
            f'<circle cx="1" cy="1" r="1" fill="{DOTS}"/></pattern>'
            f'<clipPath id="win"><rect width="{svg.w}" height="{svg.h}"/></clipPath></defs>'
            f'<rect width="{svg.w}" height="{svg.h}" fill="{BG}"/>'
            f'<rect width="{svg.w}" height="{svg.h}" fill="url(#dots)"/>')


def frame(svg: Svg, arm: int = 16) -> None:
    """Alvorada border: thin rail, corner brackets, the bottom-right one in crimson."""
    r, b = svg.w - 1, svg.h - 1
    svg.add(f'<rect x=".5" y=".5" width="{svg.w - 1}" height="{svg.h - 1}" fill="none" stroke="{LINE}"/>'
            f'<path d="M1 {arm}V1H{arm}M{r - arm + 1} 1H{r}V{arm}M1 {b - arm + 1}V{b}H{arm}" fill="none" stroke="{ACCENT}" stroke-width="2"/>'
            f'<path d="M{r - arm + 1} {b}H{r}V{b - arm + 1}" fill="none" stroke="{SIGNAL}" stroke-width="2"/>')


def titlebar(svg: Svg, path: str) -> None:
    svg.add(f'<rect width="{svg.w}" height="42" fill="{BAR}"/>'
            f'<line x1="0" y1="42" x2="{svg.w}" y2="42" stroke="{LINE}"/>')
    svg.add(svg.text("mono", path, 24, 27, 14, DIM))
    svg.add(svg.text("mono", "zsh", svg.w - 24, 27, 14, DIM, 'text-anchor="end"'))


def tmux(svg: Svg, lang: str, current: int | None, right: str | None = None) -> None:
    """tmux status line: session name, window list with the current one lit."""
    y0 = svg.h - 36
    svg.add(f'<rect y="{y0}" width="{svg.w}" height="36" fill="{BAR}"/>'
            f'<line x1="0" y1="{y0}" x2="{svg.w}" y2="{y0}" stroke="{LINE}"/>')
    x, base = 20, y0 + 23
    svg.add(f'<rect x="{x - 6}" y="{y0 + 7}" width="{measure("mono-b", "[jp]", 14) + 12:.1f}" height="22" fill="{BRAND}"/>')
    svg.add(svg.text("mono-b", "[jp]", x, base, 14, ON_BRAND))
    x += measure("mono-b", "[jp]", 14) + 22
    for i, name in enumerate(COPY[lang]["windows"]):
        label = f"{i}:{name}" + ("*" if i == current else "")
        w = measure("mono", label, 14)
        svg.add(svg.text("mono-b" if i == current else "mono", label, x, base, 14, SIGNAL if i == current else DIM))
        x += w + 18
    svg.add(svg.text("mono", right or COPY[lang]["tmux_right"], svg.w - 20, base, 14, DIM, 'text-anchor="end"'))


def prompt(svg: Svg, cmd: str, x: float, y: float, size: float = 16) -> None:
    svg.runs([("mono", "jp@goiania", ACCENT), ("mono", ":~$ ", DIM), ("mono", cmd, TEXT)], x, y, size)


def comment(svg: Svg, s: str, x: float, y: float, size: float = 15) -> None:
    svg.add(svg.text("mono", f"# {s}", x, y, size, DIM))


def icon(path: pathlib.Path, x: float, y: float, size: float, color: str, stroke: bool) -> str:
    """Inline a 24x24 icon (Lucide = stroked, Simple Icons = filled)."""
    raw = path.read_text()
    raw = re.sub(r"<(path|circle|rect|line|polyline)([^>]*?)\s*>\s*</\1>", r"<\1\2/>", raw)
    inner = "".join(re.findall(r"<path[^>]*/>|<circle[^>]*/>|<rect[^>]*/>|<line[^>]*/>|<polyline[^>]*/>", raw))
    inner = re.sub(r"\s+", " ", inner)
    vb = re.search(r'viewBox="[\d.\s-]*?([\d.]+)\s+[\d.]+"', raw)
    k = size / (float(vb.group(1)) if vb else 24)
    inner = re.sub(r'\sfill="[^"]*"', "", inner)
    style = (f'fill="none" stroke="{color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"'
             if stroke else f'fill="{color}"' + (' fill-rule="evenodd"' if 'fill-rule="evenodd"' in raw else ""))
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.3f})" {style}>{inner}</g>'


def flow(path_d: str, dur: float, begin: float, color: str = ACCENT) -> str:
    return (f'<circle r="3" fill="{color}"><animateMotion path="{path_d}" dur="{dur}s" begin="{begin}s" '
            f'repeatCount="indefinite"/></circle>')


# ------------------------------------------------------- animated backdrop ---
def particles(svg: Svg, n: int, box: tuple[float, float, float, float], seed: int, rise: float = 110) -> None:
    """Motes drifting upward and fading, already mid-flight when the image loads."""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    out = []
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        dur = rnd.uniform(7, 15)
        r = rnd.choice([.8, 1.1, 1.4, 1.8])
        color = rnd.choices([DIM, ACCENT, SIGNAL], [80, 16, 4])[0]
        peak = rnd.uniform(.35, .85)
        out.append(f'<circle cx="{x:.1f}" r="{r}" fill="{color}" opacity="0">'
                   f'<animate attributeName="cy" values="{y:.1f};{y - rise:.1f}" dur="{dur:.1f}s" begin="-{rnd.uniform(0, dur):.1f}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="opacity" values="0;{peak:.2f};0" dur="{dur:.1f}s" begin="-{rnd.uniform(0, dur):.1f}s" repeatCount="indefinite"/></circle>')
    svg.add("".join(out))


def waves(svg: Svg, specs: list[tuple[float, float, float, float, str, float]]) -> None:
    """Oscilloscope traces: (y, amplitude, wavelength, seconds per wavelength, colour, opacity).
    Each path spans an extra wavelength and slides by exactly one, so the loop is seamless."""
    out = []
    for y, amp, lam, sec, color, op in specs:
        pts = []
        x = -lam
        while x <= svg.w + lam:
            ph = 2 * math.pi * x / lam
            pts.append(f"{x:.1f},{y + amp * math.sin(ph) + amp * .35 * math.sin(3 * ph):.1f}")
            x += 6
        out.append(f'<g clip-path="url(#win)"><polyline points="{" ".join(pts)}" fill="none" stroke="{color}" '
                   f'stroke-opacity="{op}" stroke-width="1.4"><animateTransform attributeName="transform" type="translate" '
                   f'values="0 0;{lam:.1f} 0" dur="{sec}s" repeatCount="indefinite"/></polyline></g>')
    svg.add("".join(out))


def icosahedron(svg: Svg, cx: float, cy: float, r: float, seconds: float = 26, steps: int = 90) -> None:
    """A wireframe icosahedron tumbling about a tilted axis (SMIL keyframes per edge)."""
    p = (1 + 5 ** .5) / 2
    verts = [(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p),
             (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)]
    norm = math.sqrt(1 + p * p)
    verts = [(x / norm, y / norm, z / norm) for x, y, z in verts]
    edges = [(i, j) for i in range(12) for j in range(i + 1, 12)
             if abs(math.dist(verts[i], verts[j]) - 2 / norm) < 1e-6]

    def project(v, t):
        a, b = 2 * math.pi * t, .45
        x, y, z = v
        x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)  # spin
        y, z = y * math.cos(b) - z * math.sin(b), y * math.sin(b) + z * math.cos(b)  # tilt
        x2, y2 = x * math.cos(.3) - y * math.sin(.3), x * math.sin(.3) + y * math.cos(.3)
        persp = 1 / (1 - .22 * z)
        return cx + r * x2 * persp, cy + r * y2 * persp, z

    frames = [[project(v, k / steps) for v in verts] for k in range(steps + 1)]
    vals = lambda seq: ";".join(f"{s:.1f}" for s in seq)  # noqa: E731
    out = [f'<g stroke="{ACCENT}" stroke-width="1.3" stroke-linecap="round">']
    for i, j in edges:
        attrs = "".join(
            f'<animate attributeName="{a}" values="{vals(f[idx][k] for f in frames)}" dur="{seconds}s" repeatCount="indefinite"/>'
            for a, idx, k in (("x1", i, 0), ("y1", i, 1), ("x2", j, 0), ("y2", j, 1)))
        depth = ";".join(f"{.25 + .6 * (1 + (f[i][2] + f[j][2]) / 2) / 2:.2f}" for f in frames)
        out.append(f'<line>{attrs}<animate attributeName="stroke-opacity" values="{depth}" dur="{seconds}s" repeatCount="indefinite"/></line>')
    out.append("</g>")
    for i in range(12):
        out.append(f'<circle r="2.6" fill="{SIGNAL}">'
                   f'<animate attributeName="cx" values="{vals(f[i][0] for f in frames)}" dur="{seconds}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="cy" values="{vals(f[i][1] for f in frames)}" dur="{seconds}s" repeatCount="indefinite"/></circle>')
    svg.add("".join(out))


# ----------------------------------------------------------------- header ---
def typing(svg: Svg, phrases: list[str], x: float, y: float, size: float, slot: float, uid: str) -> None:
    """Type / hold / erase each phrase in turn, char by char, with a block cursor."""
    adv = size * MONO_ADV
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
        out.append(f'<g clip-path="url(#{uid}{i})">{svg.text("mono", p, x, y, size, TEXT)}</g>')
        cur += [(t, x + c * adv) for t, c in keys if s <= t <= s + L]
    pairs = dedupe(sorted(cur) + [(1.0, x)])
    out.append(f'<rect y="{y - size * .82}" width="{adv:.1f}" height="{size * 1.05:.1f}" fill="{SIGNAL}">'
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


SPACING = 'letter-spacing="-.02em"'


def signed(svg: Svg, s: str, x: float, y: float, size: float) -> str:
    """A display line whose closing punctuation is the crimson full stop."""
    svg.chars["display"].update(s)
    return (f'<text x="{x}" y="{y}" font-family="{FONTS["display"][0]}" font-size="{size}" fill="{TEXT}" {SPACING}>'
            f'{html.escape(s[:-1])}<tspan fill="{SIGNAL}">{html.escape(s[-1])}</tspan></text>')


def glitch_name(svg: Svg, lines: list[str], x: float, ys: list[float], size: float) -> None:
    """The one orchestrated moment: every few seconds the name tears into purple/crimson ghosts."""
    shake = "0 0;0 0;-3 1;4 -1;0 0;0 0"
    kt = "0;.9;.92;.95;.97;1"
    for color, dx in ((ACCENT, -3), (SIGNAL, 3)):
        g = "".join(svg.text("display", s, x + dx, y, size, color, SPACING) for s, y in zip(lines, ys))
        svg.add(f'<g opacity="0">{g}<animate attributeName="opacity" values="0;0;.75;.55;0;0" keyTimes="{kt}" dur="7s" repeatCount="indefinite"/>'
                f'<animateTransform attributeName="transform" type="translate" values="{shake}" keyTimes="{kt}" dur="7s" repeatCount="indefinite"/></g>')
    for s, y in zip(lines[:-1], ys):
        svg.add(svg.text("display", s, x, y, size, TEXT, SPACING))
    svg.add(signed(svg, lines[-1], x, ys[-1], size))


def header(lang: str) -> str:
    c = COPY[lang]
    svg = Svg(W, 450)
    sheet(svg)
    waves(svg, [(318, 22, 340, 9, ACCENT, .34), (338, 14, 230, 6, SIGNAL, .4), (360, 30, 520, 14, BRAND, .3)])
    particles(svg, 70, (20, 60, 1180, 420), 5)
    icosahedron(svg, 960, 190, 128)
    # keep the text side legible over the backdrop
    svg.add(f'<defs><linearGradient id="veil" x1="0" x2="1"><stop offset=".3" stop-color="{BG}" stop-opacity=".85"/>'
            f'<stop offset=".62" stop-color="{BG}" stop-opacity="0"/></linearGradient></defs>'
            f'<rect width="{W}" height="450" fill="url(#veil)"/>')
    prompt(svg, "whoami", 56, 72)
    glitch_name(svg, ["joão pedro", "gonçalves."], 54, [148, 222], 76)
    for k, line in enumerate(c["role"]):
        svg.add(svg.text("body", line, 58, 276 + k * 27, 17, SOFT))
    svg.add(svg.text("mono", "$", 58, 368, 18, DIM))
    typing(svg, c["typing"], 80, 368, 18, 4.6, "t")
    tmux(svg, lang, 0)
    frame(svg)
    return svg.render("João Pedro Gonçalves")


# ----------------------------------------------------------------- status ---
def sparkline(svg: Svg, x: float, y: float, w: float, h: float, seed: int, color: str, uid: str) -> None:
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
    top, rh = 126, 48
    h = top + rh * len(rows) + 70
    svg = Svg(W, h)
    sheet(svg)
    titlebar(svg, "~/status")
    prompt(svg, "status --now", 40, 86)
    svg.add(f'<circle cx="{W - 96}" cy="80" r="5" fill="{SIGNAL}"><animate attributeName="opacity" values="1;.2;1" dur="1.4s" repeatCount="indefinite"/></circle>')
    svg.add(svg.text("mono-b", "rec", W - 84, 86, 15, SIGNAL))
    for i, (unit, state, desc) in enumerate(rows):
        y = top + rh * i + 18
        active = state == "on"
        color = ACCENT if active else DIM
        svg.add(f'<circle cx="45" cy="{y - 5.5}" r="4" ' + (f'fill="{SIGNAL}"/>' if active else f'fill="none" stroke="{DIM}" stroke-width="1.4"/>'))
        svg.add(svg.text("mono-b", unit, 66, y, 16, TEXT))
        svg.add(svg.text("mono", c["states"][state], 206, y, 15, color))
        svg.add(svg.text("body", desc, 320, y, 14.5, SOFT))
        sparkline(svg, 950, y - 22, 206, 26, 40 + i * 7, color, f"s{i}")
    tmux(svg, lang, 1, c["status_foot"])
    frame(svg)
    return svg.render(c["status_title"])


# --------------------------------------------------------------- projects ---
def projects_matrix(lang: str) -> str:
    """One column per project, one row per layer, wired top-down with live packets."""
    c = COPY[lang]
    projects, layers = c["projects"], c["layers"]
    left, top, colw, rowh = 184, 172, 163, 66
    h = top + rowh * len(layers) + 66
    svg = Svg(W, h)
    sheet(svg)
    titlebar(svg, c["proj_path"])
    prompt(svg, c["proj_cmd"], 40, 86)
    for r, name in enumerate(layers):
        y = top + r * rowh
        svg.add(svg.text("mono", name, 40, y + 38, 14, DIM))
        if r:
            svg.add(f'<line x1="40" y1="{y}" x2="{W - 40}" y2="{y}" stroke="{LINE}"/>')
    for i, p in enumerate(projects):
        cx = left + i * colw + colw / 2
        svg.add(svg.text("mono-b", f"[{i + 1}]", cx, top - 40, 15, ACCENT, 'text-anchor="middle"'))
        svg.add(svg.text("mono-b", p["short"], cx, top - 16, 14, TEXT, 'text-anchor="middle"'))
        ys = []
        bw = colw - 16
        for r, label in enumerate(p["stack"]):
            y = top + r * rowh + rowh / 2
            if label:
                ys.append(y)
                svg.add(f'<rect x="{cx - bw / 2}" y="{y - 16}" width="{bw}" height="32" fill="{PANEL}" stroke="{LINE}"/>')
                size = 13
                while measure("mono", label, size) > bw - 12:
                    size -= .5
                svg.add(svg.text("mono", label, cx, y + 4.5, size, TEXT, 'text-anchor="middle"'))
            else:
                svg.add(svg.text("mono", "-", cx, y + 4.5, 13, DIM, 'text-anchor="middle"'))
        for a, b in zip(ys, ys[1:]):
            svg.add(f'<line x1="{cx}" y1="{a + 16}" x2="{cx}" y2="{b - 16}" stroke="{LINE}" stroke-width="1.5"/>')
        if len(ys) > 1:
            svg.add(flow(f"M{cx} {ys[0] + 16}V{ys[-1] - 16}", 1.4 + .25 * len(ys), i * .45, SIGNAL if i % 2 else ACCENT))
    tmux(svg, lang, 2)
    frame(svg)
    return svg.render(c["proj_title"])


def project_card(lang: str, i: int) -> str:
    c = COPY[lang]
    p = c["projects"][i]
    svg = Svg(600, 300)
    sheet(svg)
    titlebar(svg, f"{c['proj_path']}/{p['slug']}")
    svg.add(svg.text("mono", f"[{i + 1}]", 34, 92, 19, ACCENT))
    svg.add(svg.text("title", p["title"], 80, 92, 26, TEXT, 'letter-spacing="-.01em"'))
    svg.add(icon(ICONS / "lucide" / f"{p['icon']}.svg", 536, 66, 32, ACCENT, True))
    for k, line in enumerate(wrap("body", p["desc"], 15.5, 532)):
        svg.add(svg.text("body", line, 34, 130 + k * 25, 15.5, SOFT))
    x = 34
    for tag in p["tags"]:
        label = tag
        w = measure("mono", label, 13) + 18
        svg.add(f'<rect x="{x}" y="250" width="{w:.1f}" height="26" fill="{PANEL}" stroke="{TAG_LINE}"/>')
        svg.add(svg.text("mono", label, x + 9, 267.5, 13, TAG))
        x += w + 8
    frame(svg)
    return svg.render(p["title"])


# ---------------------------------------------------------------- toolbox ---
def toolbox(lang: str) -> str:
    c = COPY[lang]
    layers = c["toolbox"]
    top, rh, per = 126, 86, 8
    lines = [-(-len(t) // per) for _, _, t in layers]
    h = top + rh * sum(lines) + 56
    svg = Svg(W, h)
    sheet(svg)
    titlebar(svg, "~/stack")
    prompt(svg, "stack --layers", 40, 86)
    y = top
    for r, (name, ai, tools) in enumerate(layers):
        color = ACCENT if ai else TEXT
        if r:
            svg.add(f'<line x1="40" y1="{y}" x2="{W - 40}" y2="{y}" stroke="{LINE}"/>')
        svg.add(svg.text("mono", f"{len(layers) - r}", 40, y + 44, 14, DIM))
        svg.add(svg.text("mono-b", name, 66, y + 44, 15, ACCENT if ai else SOFT))
        for j, (slug, label) in enumerate(tools):
            x = 300 + (j % per) * 104
            if j and j % per == 0:
                y += rh
            cell = 104
            cx = x + cell / 2
            f = next((d / f"{slug}.svg" for d in (ICONS / "simple", ICONS / "lobe", ICONS / "devicon") if (d / f"{slug}.svg").exists()),
                     ICONS / "simple" / f"{slug}.svg")
            if f.exists():
                svg.add(icon(f, cx - 16, y + 14, 32, color, False))
            else:  # brand without a public icon: lettered box
                svg.add(f'<rect x="{cx - 19}" y="{y + 12}" width="38" height="36" fill="none" stroke="{color}" stroke-width="1.6"/>')
                svg.add(svg.text("mono-b", slug, cx, y + 35, 13 if len(slug) < 4 else 11, color, 'text-anchor="middle"'))
            size = 12.5
            while measure("mono", label, size) > cell - 6:
                size -= .5
            svg.add(svg.text("mono", label, cx, y + 70, size, DIM, 'text-anchor="middle"'))
        y += rh
    tmux(svg, lang, 3, c["tool_legend"])
    frame(svg)
    return svg.render(c["tool_title"])


# ----------------------------------------------------------------- footer ---
def footer(lang: str) -> str:
    c = COPY[lang]
    svg = Svg(W, 172)
    sheet(svg)
    waves(svg, [(146, 9, 300, 8, ACCENT, .3), (154, 6, 200, 5, SIGNAL, .35)])
    particles(svg, 40, (20, 30, 1180, 162), 9, rise=70)
    prompt(svg, f'echo "{c["footer_msg"]}"', 40, 56)
    svg.add(signed(svg, c["footer_msg"], 40, 112, 38))
    frame(svg)
    return svg.render(c["footer_msg"])


# ------------------------------------------------------------------- copy ---
BASE = [
    dict(slug="agente-regulatorio", icon="scale", tags=["FastAPI", "LlamaIndex", "Qdrant", "Docker"]),
    dict(slug="assistente", icon="headset", tags=["Python", "Qdrant", "Redis", "Cloud Run"]),
    dict(slug="untrivial", icon="key-round", tags=["Fastify", "TypeScript", "Prisma", "Zod"]),
    dict(slug="matriz-curricular", icon="graduation-cap", tags=["Next.js", "React", "Tailwind"]),
    dict(slug="gerenciador", icon="folder-kanban", tags=["Spring Boot", "PostgreSQL", "VPS"]),
    dict(slug="codice-florae", icon="flower-2", tags=[]),
]

COPY = {
    "pt": {
        "windows": ["jp", "status", "projetos", "stack"],
        "tmux_right": "goiânia, br",
        "role": ["Infraestrutura, redes, machine learning e agentes de IA.", "Sistemas de Informação na UFG."],
        "typing": [
            "subindo infra que não cai às 3h da manhã",
            "agentes que pensam antes de chamar a ferramenta",
            "LLMs rodando local, sem pedir licença à nuvem",
            "pacotes, sockets e o que acontece entre eles",
            "nem tudo precisa de LLM: às vezes uma árvore resolve",
            "abrindo a caixa: pesos, gradientes e atenção",
            "do notebook pro container, do container pro cluster",
        ],
        "status_title": "O que está rodando agora",
        "states": {"on": "ativo", "study": "estudando"},
        "units": [
            ("agents", "on", "agentes que planejam, usam ferramentas e se corrigem"),
            ("ml", "on", "ML clássico em dados tabulares: features, validação e o porquê do erro"),
            ("neural", "study", "a matemática por trás das redes: álgebra linear, gradientes, atenção"),
            ("local-llm", "on", "modelos abertos na minha máquina: quantização e inferência"),
            ("infra", "on", "Linux, containers, redes e deploys em nuvem"),
            ("devops", "on", "CI/CD, infraestrutura como código e observabilidade"),
            ("mlops", "study", "do notebook à produção: servir e monitorar modelos"),
            ("distsys", "study", "concorrência, service discovery e mensageria"),
            ("embedded", "on", "sensores, microcontroladores e MQTT"),
        ],
        "status_foot": "9 carregadas, 6 ativas, 3 estudando, 0 falhas",
        "proj_title": "Projetos",
        "proj_path": "~/projetos",
        "proj_cmd": "ls -l projetos/ --por-camada",
        "layers": ["interface", "serviço", "lógica", "dados", "roda em"],
        "projects": [
            dict(BASE[0], short="agente", title="Agente regulatório",
                 stack=["interface web", "FastAPI", "agente + tools", "Qdrant", "Docker Compose"],
                 desc="Agente que pesquisa e cita a regulação do setor elétrico. Quando encontra uma norma revogada, "
                      "vai atrás da sucessora por conta própria. Ferramentas com schemas rígidos limitam o que o modelo pode inventar."),
            dict(BASE[1], short="assistente", title="Assistente de atendimento",
                 stack=["chat em streaming", "API Python", "busca híbrida", "Qdrant + Redis", "Cloud Run"],
                 desc="Assistente de IA para o atendimento ao público de uma agência estadual. Busca semântica e por "
                      "palavra-chave, rerank com fallback por timeout e respostas em streaming, com escala a zero."),
            dict(BASE[2], short="untrivial", title="untrivial",
                 stack=["API REST", "Fastify + Zod", "OAuth2 + tokens", "Prisma", "Node.js"],
                 desc="API de quizzes com login Google via OAuth2, rotação de refresh tokens e validação de contrato "
                      "em todas as rotas. As decisões de arquitetura estão documentadas no repositório."),
            dict(BASE[3], short="matriz UFG", title="Matriz Curricular UFG",
                 stack=["Next.js", "grafo de matérias", "travessia em DFS", "localStorage", "web"],
                 desc="Grade interativa dos cursos de computação da UFG. Bloqueia disciplinas pelos pré-requisitos "
                      "e mostra quais matérias seguram o resto do curso."),
            dict(BASE[4], short="gerenciador", title="Gerenciador de Projetos",
                 stack=["web", "Spring Boot", "projetos e prazos", "PostgreSQL", "VPS própria"],
                 desc="Gestão de projetos com prazos e descrições. Backend Spring Boot com PostgreSQL em VPS própria "
                      "e frontend publicado separadamente."),
            dict(BASE[5], short="códice florae", title="Códice Florae",
                 tags=["jogo 2D", "cartas", "equipe de 4", "itch.io"],
                 stack=["jogo 2D", "game design", "turnos e cartas", "cenas e recursos", "itch.io"],
                 desc="Jogo de cartas PvE num jardim mágico em apuros, com desafios baseados na linguagem das flores. "
                      "Feito por uma equipe de quatro, com arte e trilha sonora próprias."),
        ],
        "tool_title": "Ferramentas",
        "tool_legend": "camadas de IA em púrpura",
        "toolbox": [
            ("ML clássico e numérico", True, [("scikitlearn", "scikit-learn"), ("numpy", "NumPy"), ("pandas", "pandas"),
                                               ("scipy", "SciPy"), ("jupyter", "Jupyter"), ("onnx", "ONNX")]),
            ("modelos e inferência", True, [("ollama", "Ollama"), ("vllm", "vLLM"), ("huggingface", "Hugging Face"),
                                            ("pytorch", "PyTorch"), ("nvidia", "NVIDIA"), ("qwen", "Qwen"), ("mistralai", "Mistral")]),
            ("agentes e protocolos", True, [("anthropic", "Anthropic"), ("claudecode", "Claude Code"), ("openai", "OpenAI"), ("modelcontextprotocol", "MCP"), ("langchain", "LangChain"),
                                            ("llamaindex", "LlamaIndex"), ("n8n", "n8n")]),
            ("operação de modelos", True, [("mlflow", "MLflow"), ("prometheus", "Prometheus"), ("grafana", "Grafana")]),
            ("dados e vetores", False, [("qdrant", "Qdrant"), ("redis", "Redis"), ("postgresql", "PostgreSQL"), ("supabase", "Supabase"), ("sqlite", "SQLite")]),
            ("backend e APIs", False, [("nodedotjs", "Node.js"), ("fastify", "Fastify"), ("fastapi", "FastAPI"),
                                  ("springboot", "Spring Boot"), ("prisma", "Prisma")]),
            ("interfaces web", False, [("react", "React"), ("nextdotjs", "Next.js"), ("vite", "Vite"),
                                  ("tailwindcss", "Tailwind"), ("threedotjs", "Three.js")]),
            ("plataforma", False, [("linux", "Linux"), ("docker", "Docker"), ("kubernetes", "Kubernetes"),
                                   ("terraform", "Terraform"), ("githubactions", "Actions"), ("nginx", "Nginx")]),
            ("nuvem", False, [("aws", "AWS"), ("googlecloud", "Google Cloud"), ("cloudflare", "Cloudflare"), ("vercel", "Vercel")]),
            ("linguagens", False, [("python", "Python"), ("typescript", "TypeScript"), ("javascript", "JavaScript"), ("java", "Java"),
                                ("go", "Go"), ("c", "C"), ("cplusplus", "C++"), ("gnubash", "Bash"), ("html5", "HTML"), ("css", "CSS"),
                                ("latex", "LaTeX")]),
            ("embarcados e jogos", False, [("espressif", "ESP32"), ("arduino", "Arduino"), ("mqtt", "MQTT"), ("godotengine", "Godot")]),
        ],
        "footer_msg": "bora conversar sobre sistemas?",
    },
    "en": {
        "windows": ["jp", "status", "projects", "stack"],
        "tmux_right": "goiânia, br",
        "role": ["Infrastructure, networking, machine learning and AI agents.", "Information Systems at UFG."],
        "typing": [
            "shipping infra that won't page me at 3 a.m.",
            "agents that think before they call a tool",
            "running LLMs locally, no cloud permission slip",
            "packets, sockets and what happens between them",
            "not everything needs an LLM: sometimes a tree will do",
            "opening the box: weights, gradients and attention",
            "notebook to container, container to cluster",
        ],
        "status_title": "What's running right now",
        "states": {"on": "active", "study": "learning"},
        "units": [
            ("agents", "on", "agents that plan, call tools and fix their own mistakes"),
            ("ml", "on", "classical ML on tabular data: features, validation, reading the errors"),
            ("neural", "study", "the math under the networks: linear algebra, gradients, attention"),
            ("local-llm", "on", "open models on my own machine: quantization, inference"),
            ("infra", "on", "Linux, containers, networking and cloud deploys"),
            ("devops", "on", "CI/CD, infrastructure as code and observability"),
            ("mlops", "study", "notebook to production: serving and monitoring models"),
            ("distsys", "study", "concurrency, service discovery and messaging"),
            ("embedded", "on", "sensors, microcontrollers and MQTT"),
        ],
        "status_foot": "9 loaded, 6 active, 3 learning, 0 failed",
        "proj_title": "Projects",
        "proj_path": "~/projects",
        "proj_cmd": "ls -l projects/ --by-layer",
        "layers": ["interface", "service", "logic", "data", "runs on"],
        "projects": [
            dict(BASE[0], short="agent", title="Regulatory agent",
                 stack=["web interface", "FastAPI", "agent + tools", "Qdrant", "Docker Compose"],
                 desc="An agent that researches and cites electricity-sector regulation. When it hits a revoked rule, "
                      "it goes after the successor on its own. Strict tool schemas limit what the model can make up."),
            dict(BASE[1], short="assistant", title="Public-service assistant",
                 stack=["streaming chat", "Python API", "hybrid search", "Qdrant + Redis", "Cloud Run"],
                 desc="AI assistant for the public help desk of a state agency. Semantic and keyword search, reranking "
                      "with a timeout fallback and streamed answers, scaling to zero."),
            dict(BASE[2], short="untrivial", title="untrivial",
                 stack=["REST API", "Fastify + Zod", "OAuth2 + tokens", "Prisma", "Node.js"],
                 desc="Quiz API with Google sign-in over OAuth2, refresh-token rotation and contract validation on "
                      "every route. Architecture decisions are documented in the repository."),
            dict(BASE[3], short="UFG matrix", title="UFG Curriculum Tracker",
                 stack=["Next.js", "course graph", "DFS traversal", "localStorage", "web"],
                 desc="Interactive curriculum for UFG's computing programs. Locks courses behind their prerequisites "
                      "and shows which ones hold up the rest of the degree."),
            dict(BASE[4], short="manager", title="Project Manager",
                 stack=["web", "Spring Boot", "projects + dates", "PostgreSQL", "own VPS"],
                 desc="Project management with deadlines and descriptions. Spring Boot backend with PostgreSQL on my "
                      "own VPS, frontend deployed separately."),
            dict(BASE[5], short="codice florae", title="Códice Florae",
                 tags=["2D game", "cards", "team of 4", "itch.io"],
                 stack=["2D game", "game design", "turns and cards", "scenes + assets", "itch.io"],
                 desc="PvE card game set in a magical garden in trouble, with challenges based on the language of "
                      "flowers. Made by a team of four, with original art and soundtrack."),
        ],
        "tool_title": "Toolbox",
        "tool_legend": "AI layers in purple",
        "toolbox": [
            ("classical + numeric ML", True, [("scikitlearn", "scikit-learn"), ("numpy", "NumPy"), ("pandas", "pandas"),
                                              ("scipy", "SciPy"), ("jupyter", "Jupyter"), ("onnx", "ONNX")]),
            ("models + inference", True, [("ollama", "Ollama"), ("vllm", "vLLM"), ("huggingface", "Hugging Face"),
                                          ("pytorch", "PyTorch"), ("nvidia", "NVIDIA"), ("qwen", "Qwen"), ("mistralai", "Mistral")]),
            ("agents + protocols", True, [("anthropic", "Anthropic"), ("claudecode", "Claude Code"), ("openai", "OpenAI"), ("modelcontextprotocol", "MCP"), ("langchain", "LangChain"),
                                          ("llamaindex", "LlamaIndex"), ("n8n", "n8n")]),
            ("model operations", True, [("mlflow", "MLflow"), ("prometheus", "Prometheus"), ("grafana", "Grafana")]),
            ("data + vectors", False, [("qdrant", "Qdrant"), ("redis", "Redis"), ("postgresql", "PostgreSQL"), ("supabase", "Supabase"), ("sqlite", "SQLite")]),
            ("backend + APIs", False, [("nodedotjs", "Node.js"), ("fastify", "Fastify"), ("fastapi", "FastAPI"),
                                  ("springboot", "Spring Boot"), ("prisma", "Prisma")]),
            ("web interfaces", False, [("react", "React"), ("nextdotjs", "Next.js"), ("vite", "Vite"),
                                  ("tailwindcss", "Tailwind"), ("threedotjs", "Three.js")]),
            ("platform", False, [("linux", "Linux"), ("docker", "Docker"), ("kubernetes", "Kubernetes"),
                                 ("terraform", "Terraform"), ("githubactions", "Actions"), ("nginx", "Nginx")]),
            ("cloud", False, [("aws", "AWS"), ("googlecloud", "Google Cloud"), ("cloudflare", "Cloudflare"), ("vercel", "Vercel")]),
            ("languages", False, [("python", "Python"), ("typescript", "TypeScript"), ("javascript", "JavaScript"), ("java", "Java"),
                                ("go", "Go"), ("c", "C"), ("cplusplus", "C++"), ("gnubash", "Bash"), ("html5", "HTML"), ("css", "CSS"),
                                ("latex", "LaTeX")]),
            ("embedded + games", False, [("espressif", "ESP32"), ("arduino", "Arduino"), ("mqtt", "MQTT"), ("godotengine", "Godot")]),
        ],
        "footer_msg": "let's talk systems?",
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
            f"projects-{lang}.svg": projects_matrix(lang),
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
