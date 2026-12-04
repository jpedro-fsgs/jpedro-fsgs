"""Generate the animated SVG panels used by the profile READMEs.

GitHub strips <style> and web fonts from Markdown, but SVGs loaded through <img> keep
their CSS/SMIL animations and @font-face rules with data: URIs. So every panel here
embeds a subset of its fonts (Instrument Serif + IBM Plex Mono, both OFL).

Usage: python scripts/build_assets.py   (needs: pip install fonttools brotli)
"""
from __future__ import annotations

import base64
import html
import io
import math
import pathlib
import random
from collections import defaultdict

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
FONTS = {
    "serif": ("Instrument Serif", "normal", 400, "instrument-serif-latin-400-normal.woff2"),
    "serif-i": ("Instrument Serif", "italic", 400, "instrument-serif-latin-400-italic.woff2"),
    "mono": ("Plex Mono", "normal", 400, "ibm-plex-mono-latin-400-normal.woff2"),
    "mono-b": ("Plex Mono", "normal", 600, "ibm-plex-mono-latin-600-normal.woff2"),
}

# palette
BG, BG2, GRID, EDGE, NODE = "#0b0f14", "#10161e", "#18202b", "#1f2a38", "#3a4a60"
PAPER, MUTED, DIM = "#ece6da", "#8a93a1", "#566070"
ORANGE, MINT = "#ff7a3d", "#5eead4"

W = 1200


class Svg:
    """Collects text per font so each file only embeds the glyphs it uses."""

    def __init__(self, width: int, height: int):
        self.w, self.h = width, height
        self.parts: list[str] = []
        self.chars: dict[str, set[str]] = defaultdict(set)

    def add(self, s: str) -> None:
        self.parts.append(s)

    def text(self, font: str, s: str, x: float, y: float, size: float, fill: str, extra: str = "") -> str:
        self.chars[font].update(s)
        fam, style, weight, _ = FONTS[font]
        return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-style="{style}" '
                f'font-weight="{weight}" font-size="{size}" fill="{fill}" {extra}>{html.escape(s)}</text>')

    def render(self, title: str) -> str:
        faces = []
        for key, chars in self.chars.items():
            fam, style, weight, file = FONTS[key]
            faces.append(f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};"
                         f"src:url(data:font/woff2;base64,{subset_font(file, chars)}) format('woff2');}}")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{html.escape(title)}">'
                f"<title>{html.escape(title)}</title><style>{''.join(faces)}</style>"
                + "".join(self.parts) + "</svg>\n")


def subset_font(file: str, chars: set[str]) -> str:
    font = TTFont(ROOT / "assets" / "fonts" / file)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga", "calt"]
    sub = subset.Subsetter(opts)
    sub.populate(text="".join(chars) + " ")
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


MONO_ADV = 0.6  # Plex Mono advance width, in em
_METRICS: dict[str, TTFont] = {}


def measure(font: str, s: str, size: float) -> float:
    """Width of s in px, from the font's own advance widths."""
    f = _METRICS.setdefault(font, TTFont(ROOT / "assets" / "fonts" / FONTS[font][3]))
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    return sum(hmtx[cmap.get(ord(ch), "space")][0] for ch in s) * size / upm


def card(svg: Svg, rx: int = 18) -> None:
    svg.add(f'<defs><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">'
            f'<circle cx="1" cy="1" r="1" fill="{GRID}"/></pattern></defs>'
            f'<rect width="{svg.w}" height="{svg.h}" rx="{rx}" fill="{BG}"/>'
            f'<rect width="{svg.w}" height="{svg.h}" rx="{rx}" fill="url(#dots)"/>'
            f'<rect x=".5" y=".5" width="{svg.w - 1}" height="{svg.h - 1}" rx="{rx}" fill="none" stroke="{EDGE}"/>')


# ---------------------------------------------------------------- network ---
def network(svg: Svg, box: tuple[int, int, int, int], n: int, seed: int, packets: int, uid: str) -> None:
    """Random topology with packets travelling along its links."""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    nodes: list[tuple[float, float]] = []
    while len(nodes) < n:
        p = (rnd.uniform(x0, x1), rnd.uniform(y0, y1))
        if all(math.dist(p, q) > 58 for q in nodes):
            nodes.append(p)
    edges = set()
    for i, p in enumerate(nodes):
        near = sorted(range(n), key=lambda j: math.dist(p, nodes[j]))[1:3]
        for j in near:
            edges.add(tuple(sorted((i, j))))
    edges = sorted(edges)
    out = [f'<g stroke="{EDGE}" stroke-width="1">']
    out += [f'<line x1="{nodes[a][0]:.1f}" y1="{nodes[a][1]:.1f}" x2="{nodes[b][0]:.1f}" y2="{nodes[b][1]:.1f}"/>'
            for a, b in edges]
    out.append("</g>")
    # packets
    for k, (a, b) in enumerate(rnd.sample(edges, min(packets, len(edges)))):
        if rnd.random() < .5:
            a, b = b, a
        (ax, ay), (bx, by) = nodes[a], nodes[b]
        dur = math.dist(nodes[a], nodes[b]) / rnd.uniform(38, 70)
        gap = rnd.uniform(.6, 3.5)
        total = dur + gap
        color = ORANGE if k % 3 else MINT
        out.append(
            f'<circle r="2.4" fill="{color}" opacity="0">'
            f'<animateMotion path="M{ax:.1f},{ay:.1f} L{bx:.1f},{by:.1f}" dur="{total:.2f}s" '
            f'keyPoints="0;1;1" keyTimes="0;{dur / total:.3f};1" calcMode="linear" '
            f'begin="{rnd.uniform(0, 4):.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.08;{dur / total * .9:.3f};{dur / total:.3f};1" '
            f'dur="{total:.2f}s" begin="{rnd.uniform(0, 4):.2f}s" repeatCount="indefinite"/></circle>')
    # nodes; a few hubs pulse
    hubs = set(rnd.sample(range(n), max(2, n // 6)))
    for i, (x, y) in enumerate(nodes):
        if i in hubs:
            d = rnd.uniform(2.4, 4)
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="none" stroke="{MINT}" opacity="0">'
                       f'<animate attributeName="r" values="4;18" dur="{d:.1f}s" repeatCount="indefinite"/>'
                       f'<animate attributeName="opacity" values=".7;0" dur="{d:.1f}s" repeatCount="indefinite"/></circle>'
                       f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{BG}" stroke="{MINT}" stroke-width="1.5"/>')
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{BG}" stroke="{NODE}" stroke-width="1.2"/>')
    svg.add("".join(out))


def typing(svg: Svg, phrases: list[str], x: float, y: float, size: float, slot: float, uid: str) -> None:
    """Type / hold / erase each phrase in turn, char by char, with a block cursor."""
    adv = size * MONO_ADV
    total = slot * len(phrases)
    out = []
    cur_t, cur_x = [0.0], [x]
    for i, p in enumerate(phrases):
        s = i / len(phrases)
        L = 1 / len(phrases)
        n = len(p)
        type_end, hold_end, erase_end = s + .5 * L, s + .84 * L, s + .96 * L
        keys = [(0.0, 0)]
        for c in range(n + 1):
            keys.append((s + (type_end - s) * c / n, c))
        for c in range(n, -1, -1):
            keys.append((hold_end + (erase_end - hold_end) * (n - c) / n, c))
        keys.append((1.0, 0))
        keys = dedupe(keys)
        kt = ";".join(f"{t:.4f}" for t, _ in keys)
        widths = ";".join(f"{c * adv:.1f}" for _, c in keys)
        out.append(f'<clipPath id="{uid}c{i}"><rect x="{x}" y="{y - size}" height="{size * 1.5}" width="0">'
                   f'<animate attributeName="width" values="{widths}" keyTimes="{kt}" calcMode="discrete" '
                   f'dur="{total}s" repeatCount="indefinite"/></rect></clipPath>')
        out.append(f'<g clip-path="url(#{uid}c{i})">{svg.text("mono", p, x, y, size, PAPER)}</g>')
        for t, c in keys:
            if s <= t <= s + L:
                cur_t.append(t)
                cur_x.append(x + c * adv)
    pairs = dedupe(sorted(zip(cur_t, cur_x)) + [(1.0, x)])
    out.append(f'<rect y="{y - size * .82}" width="{adv:.1f}" height="{size * 1.05:.1f}" fill="{ORANGE}">'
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


# ---------------------------------------------------------------- panels ----
def header(lang: str) -> str:
    c = COPY[lang]
    svg = Svg(W, 440)
    card(svg, 20)
    svg.add(f'<defs><radialGradient id="glow" cx="78%" cy="45%" r="45%">'
            f'<animate attributeName="cx" values="78%;66%;84%;78%" dur="16s" repeatCount="indefinite"/>'
            f'<animate attributeName="cy" values="45%;62%;30%;45%" dur="16s" repeatCount="indefinite"/>'
            f'<stop offset="0" stop-color="{ORANGE}" stop-opacity=".16"/><stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/>'
            f'</radialGradient><linearGradient id="fade" x1="0" x2="1">'
            f'<stop offset=".38" stop-color="{BG}"/><stop offset=".62" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="scan" x1="0" x2="1"><stop offset="0" stop-color="{MINT}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{MINT}" stop-opacity=".05"/><stop offset="1" stop-color="{MINT}" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="cardclip"><rect width="{W}" height="440" rx="20"/></clipPath></defs>')
    svg.add(f'<rect width="{W}" height="440" rx="20" fill="url(#glow)"/>')
    network(svg, (420, 34, 1170, 408), 30, 7, 22, "h")
    svg.add(f'<rect width="{W}" height="440" rx="20" fill="url(#fade)"/>')
    svg.add(f'<g clip-path="url(#cardclip)"><rect y="0" width="260" height="440" fill="url(#scan)">'
            f'<animate attributeName="x" values="160;1200" dur="11s" repeatCount="indefinite"/></rect></g>')
    # eyebrow
    svg.add(f'<circle cx="64" cy="73" r="4" fill="{MINT}"><animate attributeName="opacity" values="1;.25;1" dur="2s" repeatCount="indefinite"/></circle>')
    svg.add(svg.text("mono", c["eyebrow"], 78, 78, 15, MUTED, 'letter-spacing=".5"'))
    svg.add(svg.text("serif", "João Pedro", 56, 182, 96, PAPER, 'letter-spacing="-1.5"'))
    svg.add(svg.text("serif-i", "Gonçalves", 56, 268, 96, ORANGE, 'letter-spacing="-1.5"'))
    svg.add(svg.text("mono", "$", 58, 336, 19, MINT))
    typing(svg, c["typing"], 82, 336, 19, 4.6, "t")
    # chips
    x = 58
    for tag in c["tags"]:
        w = len(tag) * 13 * MONO_ADV + 20
        svg.add(f'<rect x="{x}" y="372" width="{w:.1f}" height="26" rx="13" fill="{BG2}" stroke="{EDGE}"/>')
        svg.add(svg.text("mono", tag, x + 10, 390, 13, MUTED))
        x += w + 8
    return svg.render("João Pedro Gonçalves")


def sparkline(svg: Svg, x: float, y: float, w: float, h: float, seed: int, color: str, uid: str) -> None:
    rnd = random.Random(seed)
    step, n = 6, int(w / 6) + 1
    v, vals = .5, []
    for _ in range(n):
        v = min(.95, max(.08, v + rnd.uniform(-.22, .22)))
        vals.append(v)
    vals[-1] = vals[0]
    pts = [(i * step, h - vals[i % n] * h) for i in range(n)]
    pts += [((n - 1) * step + i * step, h - vals[i] * h) for i in range(1, n)]
    period = (n - 1) * step
    line = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    area = f"0,{h} " + line + f" {pts[-1][0]:.1f},{h}"
    svg.add(f'<clipPath id="{uid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
            f'<g clip-path="url(#{uid})"><g transform="translate({x} {y})"><g>'
            f'<polygon points="{area}" fill="{color}" opacity=".10"/>'
            f'<polyline points="{line}" fill="none" stroke="{color}" stroke-width="1.4" stroke-linejoin="round"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;-{period} 0" '
            f'dur="{rnd.uniform(7, 12):.1f}s" repeatCount="indefinite"/></g></g></g>')


def now_panel(lang: str) -> str:
    c = COPY[lang]
    rows = c["units"]
    top, rh = 92, 46
    h = top + rh * len(rows) + 66
    svg = Svg(W, h)
    card(svg)
    # title bar
    svg.add(f'<line x1="0" y1="58" x2="{W}" y2="58" stroke="{EDGE}"/>')
    svg.add(svg.text("mono", "jp@goiania", 40, 36, 15, MINT) + svg.text("mono", ":~$", 130, 36, 15, MUTED)
            + svg.text("mono", c["cmd"], 170, 36, 15, PAPER))
    svg.add(f'<circle cx="{W - 98}" cy="31" r="4" fill="{ORANGE}"><animate attributeName="opacity" values="1;.2;1" dur="1.4s" repeatCount="indefinite"/></circle>')
    svg.add(svg.text("mono-b", "LIVE", W - 86, 36, 12, ORANGE, 'letter-spacing="2"'))
    # column heads
    for label, x in zip(c["cols"], (70, 214, 330, 940)):
        svg.add(svg.text("mono", label, x, 84, 12, DIM, 'letter-spacing="1.5"'))
    for i, (unit, state, desc) in enumerate(rows):
        y = top + rh * i + 28
        running = state == "running"
        color = MINT if running else ORANGE
        if i:
            svg.add(f'<line x1="40" y1="{y - 28}" x2="{W - 40}" y2="{y - 28}" stroke="{GRID}"/>')
        svg.add(f'<circle cx="50" cy="{y - 5}" r="4.5" fill="{color}">'
                + (f'<animate attributeName="opacity" values="1;.35;1" dur="{1.6 + i * .23:.2f}s" repeatCount="indefinite"/>' if running else "")
                + "</circle>")
        svg.add(svg.text("mono-b", unit, 70, y, 16, PAPER))
        label = c["states"][state]
        pw = len(label) * 12 * MONO_ADV + 22
        svg.add(f'<rect x="214" y="{y - 17}" width="{pw:.1f}" height="22" rx="4" fill="{color}" fill-opacity=".12" stroke="{color}" stroke-opacity=".5"/>')
        svg.add(svg.text("mono", label, 225, y - 1.5, 12, color, 'letter-spacing=".5"'))
        svg.add(svg.text("mono", desc, 330, y, 16, "#c3c9d2"))
        sparkline(svg, 940, y - 22, 216, 26, 40 + i * 7, color, f"s{i}")
    fy = h - 26
    svg.add(f'<line x1="0" y1="{fy - 30}" x2="{W}" y2="{fy - 30}" stroke="{EDGE}"/>')
    svg.add(svg.text("mono", c["footer"], 40, fy, 14, MUTED))
    return svg.render(c["now_title"])


def section(lang: str, key: str) -> str:
    num, title, sub = COPY[lang]["sections"][key]
    svg = Svg(W, 104)
    card(svg, 16)
    svg.add(svg.text("mono", num, 40, 61, 16, ORANGE, 'letter-spacing="1"'))
    svg.add(svg.text("serif-i", title, 84, 67, 46, PAPER, 'letter-spacing="-.5"'))
    tx = 84 + measure("serif-i", title, 46) + 26
    sx = W - 40 - len(sub) * 15 * MONO_ADV
    svg.add(svg.text("mono", sub, sx, 62, 15, MUTED))
    x1, x2 = tx, sx - 24
    if x2 - x1 > 80:
        svg.add(f'<line x1="{x1:.0f}" y1="56" x2="{x2:.0f}" y2="56" stroke="{EDGE}" stroke-dasharray="2 6"/>'
                f'<circle cx="{x1:.0f}" cy="56" r="3" fill="{BG}" stroke="{NODE}"/>'
                f'<circle cx="{x2:.0f}" cy="56" r="3" fill="{BG}" stroke="{MINT}"/>'
                f'<circle cy="56" r="2.6" fill="{ORANGE}"><animate attributeName="cx" values="{x1:.0f};{x2:.0f}" '
                f'dur="{(x2 - x1) / 120:.1f}s" repeatCount="indefinite"/></circle>')
    return svg.render(title)


def footer(lang: str) -> str:
    svg = Svg(W, 150)
    card(svg, 20)
    network(svg, (30, 24, 1170, 126), 34, 21, 26, "f")
    svg.add(f'<defs><radialGradient id="mid" cx="50%" cy="50%" r="50%">'
            f'<stop offset=".5" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></radialGradient></defs>'
            f'<ellipse cx="600" cy="75" rx="420" ry="90" fill="url(#mid)"/>')
    msg = COPY[lang]["footer_msg"]
    svg.add(svg.text("serif-i", msg, 600, 84, 30, PAPER, 'text-anchor="middle"'))
    return svg.render(msg)


# ---------------------------------------------------------------- copy ------
COPY = {
    "pt": {
        "eyebrow": "GOIÂNIA, BR  ·  SISTEMAS DE INFORMAÇÃO @ UFG",
        "typing": [
            "subindo infra que não cai às 3h da manhã",
            "agentes que pensam antes de chamar a ferramenta",
            "LLMs rodando local, sem pedir licença à nuvem",
            "pacotes, sockets e o que acontece entre eles",
            "do notebook pro container, do container pro cluster",
        ],
        "tags": ["infra", "redes", "devops", "mlops", "agentes", "llms locais", "sist. distribuídos", "iot"],
        "now_title": "O que está rodando agora",
        "cmd": "status --now",
        "cols": ["UNIDADE", "ESTADO", "O QUE ESTÁ RODANDO", "CARGA"],
        "states": {"running": "ATIVO", "learning": "ESTUDANDO"},
        "units": [
            ("agents", "running", "agentes que planejam, usam ferramentas e se corrigem"),
            ("local-llm", "running", "LLMs na minha máquina: quantização e inferência"),
            ("infra", "running", "Linux, Docker, redes e deploys em AWS, GCP e Vercel"),
            ("devops", "running", "CI/CD com GitHub Actions, containers e observabilidade"),
            ("mlops", "learning", "do notebook à produção: servir e monitorar modelos"),
            ("distsys", "learning", "concorrência, service discovery, sockets e Go"),
            ("firmware", "running", "ESP32, MQTT, sensores e telas e-paper"),
        ],
        "footer": "7 unidades carregadas  ·  5 ativas  ·  2 estudando  ·  0 falhas (por enquanto)",
        "sections": {
            "projects": ("01", "projetos", "coisas que saíram do papel"),
            "stack": ("02", "ferramentas", "o que está na bancada"),
            "activity": ("03", "atividade", "commits, sequências e uma cobra"),
        },
        "footer_msg": "bora conversar sobre sistemas?",
    },
    "en": {
        "eyebrow": "GOIÂNIA, BR  ·  INFORMATION SYSTEMS @ UFG",
        "typing": [
            "shipping infra that won't page me at 3 a.m.",
            "agents that think before they call a tool",
            "running LLMs locally, no cloud permission slip",
            "packets, sockets and what happens between them",
            "notebook to container, container to cluster",
        ],
        "tags": ["infra", "networking", "devops", "mlops", "agents", "local llms", "distributed sys", "iot"],
        "now_title": "What's running right now",
        "cmd": "status --now",
        "cols": ["UNIT", "STATE", "WHAT'S RUNNING", "LOAD"],
        "states": {"running": "ACTIVE", "learning": "LEARNING"},
        "units": [
            ("agents", "running", "agents that plan, call tools and fix their own mistakes"),
            ("local-llm", "running", "LLMs on my own machine: quantization and inference"),
            ("infra", "running", "Linux, Docker, networking, deploys on AWS, GCP, Vercel"),
            ("devops", "running", "CI/CD with GitHub Actions, containers, observability"),
            ("mlops", "learning", "notebook to production: serving and monitoring models"),
            ("distsys", "learning", "concurrency, service discovery, sockets and Go"),
            ("firmware", "running", "ESP32, MQTT, sensors and e-paper displays"),
        ],
        "footer": "7 units loaded  ·  5 active  ·  2 learning  ·  0 failed (so far)",
        "sections": {
            "projects": ("01", "projects", "things that left the drawing board"),
            "stack": ("02", "toolbox", "what's on the workbench"),
            "activity": ("03", "activity", "commits, streaks and a snake"),
        },
        "footer_msg": "let's talk systems?",
    },
}


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for lang in COPY:
        files = {
            f"header-{lang}.svg": header(lang),
            f"now-{lang}.svg": now_panel(lang),
            f"footer-{lang}.svg": footer(lang),
        }
        for key in COPY[lang]["sections"]:
            files[f"section-{key}-{lang}.svg"] = section(lang, key)
        for name, data in files.items():
            (OUT / name).write_text(data, encoding="utf-8")
            print(f"{name:32} {len(data) / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
