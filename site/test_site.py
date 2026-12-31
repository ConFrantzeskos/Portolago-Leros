"""Everything that has gone wrong on the three old sites, as a test: python site/test_site.py <live> <out>"""

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
live, out = Path(sys.argv[1]), Path(sys.argv[2])
bad = []
pages = {p.relative_to(out).as_posix(): p.read_text(encoding="utf-8") for p in out.rglob("*.html")}
ids = {k: set(re.findall(r'\bid="([^"]+)"', v)) for k, v in pages.items()}


def words(t):
    t = re.sub(r"<(script|style|noscript)\b.*?</\1>", " ", t, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()


# Links and pictures lead somewhere, and every picture says what it shows.
for name, text in pages.items():
    here = (out / name).parent
    plain = re.sub(r"<(script)\b.*?</\1>", "", text, flags=re.S)
    for a in re.findall(r'(?:href|src|poster|data-big)="([^"]+)"', plain):
        a = html.unescape(a)
        if re.match(r"(https?:|data:|mailto:)", a):
            if "github.io/Portolago-Leros" in a:
                bad.append(f"{name}: still leads to the old guide: {a}")
            continue
        path, _, at = a.partition("#")
        to = (here / path.split("?")[0]).resolve() if path else out.resolve() / name
        if not to.exists():
            bad.append(f"{name}: nothing at {a}")
        elif at and to.suffix == ".html" and to.name != "map.html" and at not in ids[to.relative_to(out.resolve()).as_posix()]:
            bad.append(f"{name}: no #{at} in {to.name}")
    for img in re.findall(r"<img\b[^>]*>", plain):
        if "alt=" not in img:
            bad.append(f"{name}: a picture without words: {img[:90]}")
        if "live/" in img and "github" in img:
            bad.append(f"{name}: {img[:90]}")
    if name.count("/") == 0 or "/" in name:
        menu = re.findall(r'<nav id="menu"[^>]*>(.*?)</nav>', text)
        if len(menu) != 1 or words(menu[0]) != "Buildings Map Story Films Leros Archive":
            bad.append(f"{name}: another menu")
    if text.count("<h1") != 1:
        bad.append(f"{name}: {text.count('<h1')} main titles")
    if re.search(r"/Users/|/home/|scratchpad", text):
        bad.append(f"{name}: a private path")

# The owner's words: every sentence of the live front page and of the essay, in the same order.
source = (live / "embed.html").read_text(encoding="utf-8")
split = source.index('<div id="market-edition"')
front = source[source.index('<div class="pc-display">'):source.index('<div class="pc-footer')]
essay = source[source.index('<section id="film"'):source.index('<script src=', split)]
essay = re.sub(r"<header>.*?</header>", " ", essay, count=1, flags=re.S)
essay = re.sub(r"<footer>.*?</footer>|<a class=\"lab-back\".*?</a>", " ", essay, flags=re.S)
for name, want in (("index.html", front), ("market.html", essay)):
    have = words(pages[name])
    at = 0
    for bit in re.findall(r">([^<>]+)<", re.sub(r"<(script|style|noscript)\b.*?</\1>", "", want, flags=re.S)):
        bit = re.sub(r"\s+", " ", html.unescape(bit)).strip()
        if len(bit) < 3:
            continue
        i = have.find(bit, at)
        if i < 0:
            bad.append(f"{name}: words changed or moved: {bit[:80]}")
        else:
            at = i

# One set of facts: dates and architects on the cards and on the pages are those of places.json.
places = json.loads((ROOT / "film/site/places.json").read_text(encoding="utf-8"))["places"]
index = words(pages["buildings.html"])
for p in places:
    page = words(pages[f"buildings/{p['key']}.html"])
    for k in ("it", "en", "dates"):
        for where, t in (("the list", index), ("its page", page)):
            if p.get(k) and re.sub(r"\s+", " ", p[k]) not in t:
                bad.append(f"{p['key']}: {k} is missing from {where}")
for name, text in pages.items():
    for fig in re.findall(r'<figure class="(?:model|dream)[^"]*".*?</figure>', text, re.S):
        wall = name.startswith("buildings/") and 'class="mark first-mark"' in text
        if 'class="mark"' not in fig and not wall and name != "films.html":
            bad.append(f"{name}: a picture from the model without its mark: {words(fig)[:60]}")
    n = len(places)
    for m in re.findall(r"\b(eight|nine|ten) chapters", words(text)):
        if m != "nine":
            bad.append(f"{name}: {m} chapters")

print("\n".join(bad[:60]) or f"ALL RIGHT: {len(pages)} pages")
print(len(bad), "faults")
sys.exit(bool(bad))
