"""Render a turning, spinning Rubik's cube as animated ASCII art (assets/cube.svg).

A tiny software rasterizer: the 27 cubies are projected orthographically onto a
character grid with a z-buffer; each sticker cell gets a glyph from its shading and
the sticker's colour. Layer turns are real: the cube plays R U R' U' and then its
inverse, so the loop returns to the solved state and repeats without a seam.

Usage: python scripts/build_cube.py   (needs numpy, fonttools, brotli)
"""
from __future__ import annotations

import html
import math

import numpy as np

from build_assets import ACCENT, BRAND, BRIDGE, DIM, FONTS, OUT, SIGNAL, TEXT, Svg, frame, sheet

COLS, ROWS = 52, 26
FRAMES, FPS = 72, 12
SIZE, ADV, LINE = 14, 14 * 0.6, 15.5
SCALE = 4.1  # rows per cube unit
RAMP = " .:-=+*#%@"
FAMILY = FONTS["mono"][0]

STICKER = {  # face normal -> colour (Rubik faces in the Alvorada palette: no green)
    (1, 0, 0): SIGNAL, (-1, 0, 0): BRIDGE,
    (0, 1, 0): TEXT, (0, -1, 0): DIM,
    (0, 0, 1): ACCENT, (0, 0, -1): BRAND,
}
BODY = None  # cube body: drawn in the group's default fill, no tag needed
CLASS = {}
LIGHT = np.array([-.45, .7, .55]) / np.linalg.norm([-.45, .7, .55])

# (label, axis, layer, quarter turns): R U R' U' then the inverse, U R U' R'
MOVES = [("R", 0, 1, -1), ("U", 1, 1, -1), ("R'", 0, 1, 1), ("U'", 1, 1, 1),
         ("U", 1, 1, -1), ("R", 0, 1, -1), ("U'", 1, 1, 1), ("R'", 0, 1, 1)]
TURN, HOLD = 6, 3  # frames per move


def rot(axis: int, ang: float) -> np.ndarray:
    c, s = math.cos(ang), math.sin(ang)
    m = np.eye(3)
    i, j = [(1, 2), (2, 0), (0, 1)][axis]
    m[i, i], m[i, j], m[j, i], m[j, j] = c, -s, s, c
    return m


class Cubie:
    def __init__(self, pos):
        self.pos = np.array(pos, float)
        self.R = np.eye(3)
        self.home = tuple(pos)

    def quads(self, extra: np.ndarray):
        """World-space quads: (corners 4x3, normal, colour) for the 6 faces."""
        out = []
        for n, color in STICKER.items():
            n0 = np.array(n, float)
            outer = self.home[[0, 1, 2][np.argmax(np.abs(n0))]] == n0[np.argmax(np.abs(n0))]
            u = np.roll(n0, 1)
            v = np.cross(n0, u)
            for half, off, col in ((.5, .5, "body"), (.41, .505, color if outer else None)):
                if col is None:
                    continue
                corners = np.array([off * n0 + a * half * u + b * half * v for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                world = (extra @ (self.R @ corners.T)).T + extra @ self.pos
                out.append((world, extra @ self.R @ n0, col))
        return out


def ease(t: float) -> float:
    return .5 - .5 * math.cos(math.pi * t)


def frame_state():
    """Yield (cubies, active move index, partial rotation) for each frame."""
    cubies = [Cubie((x, y, z)) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)]
    per = TURN + HOLD
    for f in range(FRAMES):
        k, t = divmod(f, per)
        k %= len(MOVES)
        label, axis, layer, q = MOVES[k]
        ang = q * math.pi / 2 * ease(min(t / TURN, 1))
        yield cubies, k, (axis, layer, ang)
        if t == per - 1:  # commit the finished turn
            m = rot(axis, q * math.pi / 2)
            for c in cubies:
                if round(c.pos[axis]) == layer:
                    c.pos = np.round(m @ c.pos)
                    c.R = np.round(m @ c.R)


def rasterize(cubies, turn, f):
    axis, layer, ang = turn
    yaw = 2 * math.pi * f / FRAMES + .6
    cam = rot(0, .5) @ rot(1, yaw)  # pitch down, spin around the vertical axis
    bob = .5 * math.sin(2 * math.pi * f / FRAMES * 2)
    depth = np.full((ROWS, COLS), -np.inf)
    chars = np.full((ROWS, COLS), " ", dtype="<U1")
    colors = np.full((ROWS, COLS), "", dtype=object)
    cy, cx = np.mgrid[0:ROWS, 0:COLS]
    px = (cx + .5 - COLS / 2) / (2 * SCALE)
    py = -((cy + .5 - ROWS / 2) / SCALE) + bob / SCALE * 2
    for c in cubies:
        extra = rot(axis, ang) if round(c.pos[axis]) == layer else np.eye(3)
        for world, normal, col in c.quads(extra):
            v = (cam @ world.T).T
            nv = cam @ normal
            if nv[2] <= 1e-3:
                continue
            pos_side = np.ones_like(px, dtype=bool)
            neg_side = np.ones_like(px, dtype=bool)
            for i in range(4):
                a, b = v[i], v[(i + 1) % 4]
                cross = (b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0])
                pos_side &= cross >= 0
                neg_side &= cross <= 0
            inside = pos_side | neg_side
            if not inside.any():
                continue
            # plane depth at each pixel
            z = v[0][2] - (nv[0] * (px - v[0][0]) + nv[1] * (py - v[0][1])) / nv[2]
            hit = inside & (z > depth)
            depth[hit] = z[hit]
            shade = .3 + .7 * max(0., float(np.dot(nv, LIGHT)))
            if col == "body":
                ch = "."
            else:
                ch = RAMP[min(len(RAMP) - 1, 4 + int(shade * 5.99))]
            chars[hit] = ch
            colors[hit] = None if col == "body" else col
    return chars, colors


def main() -> None:
    svg = Svg(int(COLS * ADV + 64), int(ROWS * LINE + 96))
    sheet(svg)
    dt = 1 / FPS
    total = FRAMES * dt
    svg.css.append(f".f{{opacity:0;animation:a {total:.3f}s steps(1,end) infinite}}"
                   f"@keyframes a{{0%{{opacity:1}}{100 / FRAMES:.4f}%{{opacity:0}}100%{{opacity:0}}}}"
                   "@media (prefers-reduced-motion:reduce){.f{animation:none}.f0{opacity:1}}")
    ox, oy = 32, 40
    moves_line = " ".join(m[0] for m in MOVES)
    for f, (cubies, k, turn) in enumerate(frame_state()):
        chars, colors = rasterize(cubies, turn, f)
        rows = []
        for r in range(ROWS):
            spans, run, rc = [], "", None
            for col in range(COLS):
                ch, cc = chars[r, col], colors[r, col] or None
                if ch == " ":
                    cc = rc  # spaces join any run
                if cc != rc and run:
                    spans.append((run, rc))
                    run = ""
                run += ch
                rc = cc
            spans.append((run, rc))
            body = "".join(
                html.escape(t) if c is None else f'<tspan class="{CLASS.setdefault(c, "c" + str(len(CLASS)))}">{html.escape(t)}</tspan>' for t, c in spans
            ).rstrip()
            if body.strip():
                svg.chars["mono"].update(chars[r].tolist())
                rows.append(f'<text x="{ox}" y="{oy + r * LINE:.1f}" xml:space="preserve">{body}</text>')
        # move notation under the cube, current move highlighted
        notes, x = [], ox
        for i, (label, *_ ) in enumerate(MOVES):
            notes.append(f'<tspan fill="{SIGNAL if i == k else DIM}">{html.escape(label)}</tspan> ')
        svg.chars["mono"].update(moves_line)
        rows.append(f'<text x="{ox}" y="{oy + ROWS * LINE + 22:.1f}" xml:space="preserve" font-size="15">{"".join(notes)}</text>')
        style = f'animation-delay:{f * dt:.3f}s'
        svg.add(f'<g class="f f{f}" style="{style}" font-family="{FAMILY}" font-size="{SIZE}" fill="{DIM}">{"".join(rows)}</g>')
    svg.css.append("".join(f".{k}{{fill:{c}}}" for c, k in CLASS.items()))
    frame(svg)
    data = svg.render("ASCII Rubik's cube turning")
    (OUT / "cube.svg").write_text(data, encoding="utf-8")
    print(f"cube.svg {len(data) / 1024:.1f} KB, {FRAMES} frames")


if __name__ == "__main__":
    main()
