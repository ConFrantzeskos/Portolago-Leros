"""The site as GitHub Pages serves it: python site/golive.py <built> <pages> <commit>

built   what build.py wrote, tested
pages   a new folder, the whole of docs/ on main
commit  a pushed commit of this repository: sources that are not on main are linked there

What changes on the way:
  the owner's photographs and the two films stay on thefrant.com and are shown from there; no copy enters this repository
  links into the repository are checked, and lead to a commit that holds the file
  every address of the old guide leads to the page that took its place
  each page gets its address and a picture for whoever shares it
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build

OUT, TO, COMMIT = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
HOST, HOME = build.LIVE_AT, build.OLD
THERE = re.compile(r"(?:\.\./)*live/([\w.-]+\.(?:jpg|mp4|m4a))")
REPO = "https://github.com/ConFrantzeskos/Portolago-Leros/"


def holds(ref, path):
    return subprocess.run(["git", "cat-file", "-e", f"{ref}:{path}"], cwd=build.ROOT, capture_output=True).returncode == 0


REFS = [("main", "origin/main"), (COMMIT, COMMIT)]
other = subprocess.run(["git", "rev-parse", "origin/codex/review"], cwd=build.ROOT, capture_output=True, text=True).stdout.strip()
REFS += [(other, other)] if other else []
lost = set()


def source(m):
    path = m[2].rstrip("/")
    for name, ref in REFS:
        if holds(ref, path):
            return f"{REPO}{m[1]}/{name}/{m[2]}"
    lost.add(path)
    return m[0]


def old_addresses():
    """Every address the old guide had, with what stands there now."""
    places = {n: f"buildings/{k}.html" for n, k in build.PLACE.items()}
    keyed = {"buildings.html": {**{f"plate-{n}": a for n, a in places.items()}}, "drawings.html": {**{f"{w}-{n}": a for n, a in places.items() for w in ("site", "view")}}}
    for a, b in build.OLD_PAGES.items():
        page, _, mark = a.partition("#")
        if mark:
            keyed.setdefault(page or "index.html", {})[mark] = b
    return {a: b for a, b in build.OLD_PAGES.items() if a and "#" not in a} | {"el.html": "index.html", "it.html": "index.html"}, keyed


def main():
    if TO.exists():
        raise SystemExit(f"{TO} is there already")
    plain = (".html", ".js", ".css", ".csv")
    shutil.copytree(OUT, TO, copy_function=lambda a, b: shutil.copy(a, b) if a.endswith(plain) else os.link(a, b), ignore=lambda d, names: [n for n in names if Path(d).name == "live" and re.search(r"\.(jpg|mp4|m4a)$", n)])
    (TO / ".nojekyll").write_text("")
    pages, keyed = old_addresses()
    jump = lambda marks: "<script>(function(){var m=" + json.dumps(marks) + ",h=location.hash.slice(1);if(m[h])location.replace(m[h])})()</script>"
    for f in [*TO.rglob("*.html"), *TO.rglob("*.js"), *TO.rglob("*.css"), *TO.rglob("*.csv")]:
        text = was = f.read_text(encoding="utf-8")
        if f.name not in ("inside-3d.js", "leros-3d.js"):
            text = THERE.sub(lambda m: HOST + m[1] if (OUT / "live" / m[1]).exists() else m[0], text)
            if f.parent.name == "live":                                                                        # beside the photographs, so named without a folder
                text = re.sub(r"(?<![\w/.-])([\w-]+\.(?:jpg|mp4|m4a))(?=[?\"')])", lambda m: HOST + m[1] if (OUT / "live" / m[1]).exists() else m[0], text)
            text = re.sub(re.escape(REPO) + r"(blob|tree)/main/([^\"'<>#?\s\\)]+)", source, text)
        if f.suffix == ".html":
            at = f.relative_to(TO).as_posix()
            title = re.search(r"<title>(.*?)</title>", text, re.S)[1]
            said = re.search(r'<meta name="description" content="([^"]*)"', text)
            url = HOME + ("" if at == "index.html" else at)
            more = f'<link rel="canonical" href="{url}"><meta property="og:title" content="{title}"><meta property="og:url" content="{url}"><meta property="og:type" content="website"><meta property="og:image" content="{HOST}Poster.jpg">'
            more += f'<meta property="og:description" content="{said[1]}">' if said else ""
            text = text.replace("</head>", more + (jump(keyed[at]) if at in keyed else "") + "</head>", 1)
        if text != was:
            f.write_text(text, encoding="utf-8")
    for a, b in pages.items():
        if not (TO / a).exists():
            (TO / a).write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Portolago, Leros</title><script>var m={json.dumps(keyed.get(a, {}))},p=/[?&]place=(\\w+)/.exec(location.search);location.replace(m[location.hash.slice(1)]||(p?"map.html#3d-"+p[1]:{json.dumps(b)}))</script>'
                                f'<meta http-equiv="refresh" content="1; url={html.escape(b)}"><link rel="canonical" href="{HOME}{html.escape(b.split("#")[0])}"></head><body><a href="{html.escape(b)}">This page has moved.</a></body></html>\n', encoding="utf-8")
    every = sorted(p.relative_to(OUT).as_posix() for p in OUT.rglob("*.html"))
    (TO / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{HOME}{'' if p == 'index.html' else p}</loc></url>\n" for p in every) + "</urlset>\n", encoding="utf-8")
    big = [p for p in TO.rglob("*") if p.is_file() and p.stat().st_size > 95e6]
    print(len(every), "pages;", sum(p.stat().st_size for p in TO.rglob("*") if p.is_file()) >> 20, "MB;", len(big), "files too large;", len(lost), "sources nowhere", sorted(lost)[:5])
    sys.exit(bool(big or lost))


main()
