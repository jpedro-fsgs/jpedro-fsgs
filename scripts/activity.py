"""Show the activity sheet only when recent activity is worth showing.

Reads a contribution calendar (GitHub GraphQL `contributionCalendar` JSON), decides
whether the last weeks are relevant, and either renders assets/activity-{pt,en}.svg
and fills the ACTIVITY block of both READMEs, or empties that block.

Usage: python scripts/activity.py calendar.json
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import re
import sys

from build_assets import AMBER, LINE, OUT, PANEL, ROOT, SOFT, TEXT, Svg, frame, prompt, sheet, titlebar

MIN_STREAK = 7       # consecutive days with contributions, ending today or yesterday
MIN_MONTH = 60       # contributions in the last 30 days
WEEKS = 16
START, END = "<!-- ACTIVITY:START -->", "<!-- ACTIVITY:END -->"
RAMP = [PANEL, "#4a3a12", "#8a6410", "#c98a00", AMBER]

COPY = {
    "pt": dict(title="Atividade recente", path="~/atividade", cmd="git log --since=30.days --shortstat",
               streak="dias seguidos", month="contribuições em 30 dias", best="melhor dia",
               alt="Atividade recente", file="README.pt.md",
               snake="Cobra percorrendo o gráfico de contribuições"),
    "en": dict(title="Recent activity", path="~/activity", cmd="git log --since=30.days --shortstat",
               streak="days in a row", month="contributions in 30 days", best="best day",
               alt="Recent activity", file="README.md",
               snake="Snake moving through the contribution graph"),
}
SNAKE = ('<picture>\n'
         '  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jpedro-fsgs/jpedro-fsgs/output/github-snake-dark.svg" />\n'
         '  <img alt="{alt}" src="https://raw.githubusercontent.com/jpedro-fsgs/jpedro-fsgs/output/github-snake.svg" />\n'
         '</picture>')


def load_days(path: str) -> list[tuple[dt.date, int]]:
    data = json.loads(pathlib.Path(path).read_text())
    cal = data
    for key in ("data", "user", "contributionsCollection", "contributionCalendar"):
        cal = cal.get(key, cal)
    days = [(dt.date.fromisoformat(d["date"]), d["contributionCount"])
            for w in cal["weeks"] for d in w["contributionDays"]]
    return sorted(days)


def stats(days: list[tuple[dt.date, int]]) -> dict:
    counts = dict(days)
    today = days[-1][0]
    day = today if counts.get(today) else today - dt.timedelta(days=1)  # today may still be empty
    streak = 0
    while counts.get(day, 0) > 0:
        streak += 1
        day -= dt.timedelta(days=1)
    month = sum(c for d, c in days if (today - d).days < 30)
    best = max(days[-WEEKS * 7:], key=lambda x: x[1])
    return dict(streak=streak, month=month, best=best, today=today)


def relevant(s: dict) -> bool:
    return s["streak"] >= MIN_STREAK or s["month"] >= MIN_MONTH


def render(lang: str, days: list[tuple[dt.date, int]], s: dict) -> str:
    c = COPY[lang]
    svg = Svg(1200, 306)
    sheet(svg)
    titlebar(svg, c["path"])
    prompt(svg, c["cmd"], 40, 86)
    for i, (value, label) in enumerate([(str(s["streak"]), c["streak"]), (str(s["month"]), c["month"]),
                                         (str(s["best"][1]), c["best"])]):
        y = 156 + i * 46
        svg.add(svg.text("mono-x", value, 40, y, 30, AMBER if i == 0 else TEXT))
        svg.add(svg.text("mono", label, 120, y - 3, 15, SOFT))
    # heatmap, one column per week, Sunday first like GitHub
    recent = days[-WEEKS * 7:]
    peak = max(1, max(n for _, n in recent))
    first = recent[0][0]
    x0, y0, cell = 560, 116, 19
    for d, n in recent:
        col = (d - first).days // 7
        row = (d.weekday() + 1) % 7
        level = 0 if n == 0 else min(4, 1 + int(3 * n / peak + .5))
        stroke = f' stroke="{LINE}"' if n == 0 else ""
        svg.add(f'<rect x="{x0 + col * (cell + 5)}" y="{y0 + row * (cell + 5)}" width="{cell}" height="{cell}" rx="3" fill="{RAMP[level]}"{stroke}/>')
    frame(svg)
    return svg.render(c["title"])


def block(lang: str) -> str:
    c = COPY[lang]
    return (f'<img src="assets/activity-{lang}.svg" width="100%" alt="{c["alt"]}" />\n\n'
            + SNAKE.format(alt=c["snake"]))


def main() -> int:
    days = load_days(sys.argv[1])
    s = stats(days)
    show = relevant(s)
    print(f"streak={s['streak']} month={s['month']} relevant={show}")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    for lang, c in COPY.items():
        svg_path = OUT / f"activity-{lang}.svg"
        if show:
            svg_path.write_text(render(lang, days, s), encoding="utf-8")
        elif svg_path.exists():
            svg_path.unlink()
        readme = ROOT / c["file"]
        text = readme.read_text(encoding="utf-8")
        inner = f"\n{block(lang)}\n" if show else "\n"
        readme.write_text(pattern.sub(lambda _: START + inner + END, text), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
