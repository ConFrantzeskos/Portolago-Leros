"""The data behind town.html and library.html, written from the project's own records.

    python film/site/grow.py

town-data.js     every building's outline, dates and what is known of it, from canon, when.csv, places.json and the board
rooms-data.js    everything the site has or will have, from data/rooms.csv
library-data.js  every work in research/bibliography/builder.csv and every public record in research/catalogue

Needs shapely. Nothing here is typed in by hand: change the records and run it again.
"""
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "pipeline" / "vision"))

import canon  # noqa: E402
import shapely  # noqa: E402

# The page's map (OpenStreetMap, in index.html) and canon's grid share scale and north. Fitted on 32 buildings, median 0.8 m.
EAST, NORTH = -2050.34, -3517.81

BOARD = {"market": "market", "cinema": "cinema", "hotel": "hotel", "town-hall": "townhall", "villas": "villas", "flats": "palazzine",
         "workers": "workers", "hospital": "hospital", "regina": "regina", "school": "school", "querini": "querini",
         "customs": "customs", "church": "church", "barracks": "barracks", "gonia": "gonia", "club": "club",
         "ginnasio": "ginnasio", "balilla": "balilla", "airmen": "airmen"}

SPEECH = {"english": "en", "italian": "it", "greek": "el", "german": "de", "dutch": "nl", "french": "fr", "spanish": "es", "polish": "pl", "portuguese": "pt",
          "turkish": "tr", "russian": "ru", "swedish": "sv", "finnish": "fi", "danish": "da", "romanian": "ro", "arabic": "ar"}


def speech(text):
    """'Italian/English', 'it, en' and 'Greek and Italian' as codes."""
    names = re.findall(r"[a-z]+", text.lower())
    return " ".join(dict.fromkeys(SPEECH.get(n, n) for n in names if n in SPEECH or n in SPEECH.values()))


STATE = {"read": "read", "held": "read", "opened in part": "part", "snippet only": "part", "book, not online": "book"}


def rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def path(shape):
    out = ""
    for poly in getattr(shape.simplify(0.15), "geoms", [shape.simplify(0.15)]):
        for ring in (poly.exterior, *poly.interiors):
            out += "M" + " ".join(f"{e + EAST:.1f},{-n + NORTH:.1f}" for e, n in list(ring.coords)[:-1]) + "Z"
    return out


def line(points):
    return "M" + " ".join(f"{e + EAST:.1f},{-n + NORTH:.1f}" for e, n in points)


def passed():
    """Which stages somebody other than the maker has passed, from the board."""
    names = ["place", "shell", "rooms", "light", "photographs", "words", "walk"]
    out = {}
    for row in (HERE.parents[1] / "pipeline/vision/canon/board.md").read_text(encoding="utf-8").splitlines():
        cell = [c.strip() for c in row.strip("|").split("|")]
        name = cell[0].strip("* ")
        if name in BOARD and len(cell) == 11:
            out[BOARD[name]] = [n for n, c in zip(names, cell[4:]) if c]
    return out


def base():
    page = (HERE / "index.html").read_text(encoding="utf-8")
    import shore
    out = {"before": path(shore.land().intersection(shapely.box(1850, -4350, 3250, -3430)))}
    for name in ("land", "streets", "roofs", "named"):
        out[name] = re.search(rf'<g id="{name}">(.*?)</g>', page, re.S).group(1).strip()
    return out


def town():
    shape = canon.outlines()
    done = passed()
    parts = []
    for r in rows(HERE / "data" / "when.csv"):
        outline = shape[r["key"]]
        if r["only"]:  # a row may stand for some of a block's houses
            outline = shapely.MultiPolygon([outline.geoms[int(i)] for i in r["only"].split()])
        parts.append({"key": r["key"], "site": r["site"], "label": r["label"], "begun": float(r["begun"] or r["from"]), "from": float(r["from"]),
                      "to": float(r["to"]) if r["to"] else None, "sure": r["sure"], "how": r["how"], "d": path(outline)})
    missing = set(shape) - {p["key"] for p in parts}
    if missing:
        sys.exit(f"no dates in data/when.csv for: {', '.join(sorted(missing))}")
    caption = {r["file"]: r for r in rows(HERE / "archive" / "list.csv")}
    pictures = {}
    for r in rows(HERE / "data" / "pictures.csv"):
        a = caption[r["file"]]
        pictures.setdefault(r["site"], []).append([r["file"], a["caption"], a["source"]])
    places = []
    for p in json.loads((HERE / "places.json").read_text(encoding="utf-8"))["places"]:
        places.append({k: p.get(k) for k in ("key", "part", "it", "en", "architect", "dates", "today", "text", "rests", "sources", "pairs", "map")}
                      | {"passed": done.get(p["key"], []), "pictures": pictures.get(p["key"], [])})
    wall = [line(canon.line(v)) for v in canon.layer("edge")["lines"].values()]
    kerbs = [line(canon.line(v)) + ("Z" if v.get("closed") else "") for v in canon.layer("streets")["lines"].values()]
    return {"base": base(), "wall": wall, "kerbs": kerbs, "parts": parts, "places": places}


def library():
    works = []
    for r in rows(ROOT / "research/bibliography/builder.csv"):
        year = re.search(r"1[5-9]\d\d|20[0-2]\d", r["year"] or "")
        link = r["where_to_read"].split()[0].rstrip(";,") if r["where_to_read"].startswith("http") else ""
        works.append([r["author"], year.group(0) if year else "", r["title"], r["published_in"], speech(r["language"]), r["about"], r["pages"],
                      link, STATE.get(r["state"], "closed"), r["kind"][:1]])
    works.sort(key=lambda w: (w[1] or "9999", w[2].lower()))
    records = []
    for name in ("builder", "codex", "antigravity"):
        for r in rows(ROOT / f"research/catalogue/{name}.csv"):
            page = r.get("page") or ""
            records.append([r["id"], r["kind"], r["title"], r["shows"], r["date"], r["holder"] or r["maker"], page if page.startswith("http") else ""])
    return {"works": works, "records": records}


if __name__ == "__main__":
    rooms = [[r[k] for k in ("group", "title", "what", "state", "link", "have", "missing")] for r in rows(HERE / "data" / "rooms.csv")]
    for name, what in (("town", town()), ("library", library()), ("rooms", {"rooms": rooms})):
        text = json.dumps(what, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        (HERE / "data" / f"{name}-data.js").write_text(f"window.{name.upper()}={text};\n", encoding="utf-8")
        print(name, f"{len(text) / 1000:.0f} kB", {k: len(v) for k, v in what.items()})
