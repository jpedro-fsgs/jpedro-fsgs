"""Update the "recently watched" block of the profile READMEs from the Letterboxd RSS feed.

Usage: python scripts/letterboxd.py [feed_url_or_file]
Replaces the content between <!-- LETTERBOXD:START --> and <!-- LETTERBOXD:END -->
in README.md and README.pt.md. Leaves the files untouched if the feed can't be read.
"""
import html
import pathlib
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

USER = "MyouiYoo"
FEED = f"https://letterboxd.com/{USER}/rss/"
LIMIT = 6
NS = {"letterboxd": "https://letterboxd.com"}
ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = ["README.md", "README.pt.md"]
START, END = "<!-- LETTERBOXD:START -->", "<!-- LETTERBOXD:END -->"


def fetch(source: str) -> bytes:
    if not source.startswith("http"):
        return pathlib.Path(source).read_bytes()
    req = urllib.request.Request(source, headers={"User-Agent": "Mozilla/5.0 (profile-readme-bot)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def stars(rating: str | None) -> str:
    if not rating:
        return ""
    value = float(rating)
    return "★" * int(value) + ("½" if value % 1 else "")


def parse(data: bytes) -> list[dict]:
    films = []
    for item in ET.fromstring(data).iter("item"):
        title = item.findtext("letterboxd:filmTitle", namespaces=NS)
        if not title:  # lists and other non-diary entries
            continue
        desc = item.findtext("description") or ""
        poster = re.search(r'<img src="([^"]+)"', desc)
        films.append({
            "title": title,
            "year": item.findtext("letterboxd:filmYear", namespaces=NS) or "",
            "rating": stars(item.findtext("letterboxd:memberRating", namespaces=NS)),
            "liked": item.findtext("letterboxd:memberLike", namespaces=NS) == "Yes",
            "link": item.findtext("link") or f"https://letterboxd.com/{USER}/",
            "poster": poster.group(1) if poster else "",
        })
        if len(films) == LIMIT:
            break
    return films


def render(films: list[dict]) -> str:
    cells = []
    for f in films:
        name = html.escape(f"{f['title']} ({f['year']})" if f["year"] else f["title"])
        img = (f'<img src="{html.escape(f["poster"])}" width="110" alt="{name}" title="{name}" /><br/>'
               if f["poster"] else "")
        label = f["rating"] + (" ♥" if f["liked"] else "")
        cells.append(f'<td align="center" valign="top"><a href="{html.escape(f["link"])}">{img}'
                     f'<sub>{html.escape(f["title"])}</sub></a><br/><sub>{label or "&nbsp;"}</sub></td>')
    return "<table>\n  <tr>\n    " + "\n    ".join(cells) + "\n  </tr>\n</table>"


def main() -> int:
    source = sys.argv[1] if len(sys.argv) > 1 else FEED
    try:
        films = parse(fetch(source))
    except Exception as exc:  # network hiccup or Letterboxd blocking: keep the last good block
        print(f"::warning::Could not read Letterboxd feed: {exc}")
        return 0
    if not films:
        print("No films in feed; nothing to update.")
        return 0
    block = f"{START}\n{render(films)}\n{END}"
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    for name in FILES:
        path = ROOT / name
        text = path.read_text(encoding="utf-8")
        new = pattern.sub(lambda _: block, text)
        if new != text:
            path.write_text(new, encoding="utf-8")
            print(f"Updated {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
