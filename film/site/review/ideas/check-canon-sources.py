"""Compare the source table with the exact phrases and catalogue in a checkout.
Run with Python 3.11+. Pass a checkout and table as arguments to compare two branches.
"""
import csv
import json
import re
import sys
import tomllib
from collections import Counter
from pathlib import Path

FIELDS = "file entry words number page sure".split()


def phrases(canon):
    def read(name):
        return tomllib.loads((canon / name).read_text(encoding="utf-8"))

    f = "frame.toml"
    data = read(f)
    yield f, "reference.name", data["reference"]["name"]
    for group in ("surveys", "sources", "steps"):
        for key, v in data[group].items():
            yield f, f"{group}.{key}.name", v["name"]

    f = "land.toml"
    data = read(f)
    for group, field in (("zero", "name"), ("zero", "why"), ("ground", "satellite"),
                         ("ground", "west_hill_test")):
        yield f, f"{group}.{field}", data[group][field]
    for s in data["quay"]["sources"]:
        yield f, "quay.sources", s
    for group, marks in data["written"].items():
        for n, mark in enumerate(marks, 1):
            yield f, f"written.{group}.{n}", mark[5]
    for key, v in data["shore"].items():
        for field in ("taken_from", "checked_with"):
            yield f, f"shore.{key}.{field}", v[field]
    # These two sources are in comments over the coordinates.
    source = (canon / f).read_text(encoding="utf-8")
    if "# INCIS 29." not in source or "# OSM, across the roots of today's E2707 pier." not in source:
        raise ValueError("Recheck land.toml coordinate annotations")
    for key in data["flat_gardens"]:
        yield f, f"flat_gardens.{key}", "INCIS 29"
    yield f, "later.square_pier", "OSM, across the roots of today's E2707 pier."

    for f in ("edge.toml", "streets.toml"):
        data = read(f)
        for group in ("lines", "piers"):
            for key, v in data.get(group, {}).items():
                for s in v["sources"]:
                    yield f, f"{group}.{key}.sources", s
        if f == "edge.toml":
            for s in data["rock"]["sources"]:
                yield f, "rock.sources", s
            if "O0693 supplies the shape of the eastern walk." not in (canon / f).read_text(encoding="utf-8"):
                raise ValueError("Recheck edge.toml promenade annotation")
            yield f, "promenade.east_widths", "O0693 supplies the shape of the eastern walk."
        else:
            yield f, "shore_road.source", data["shore_road"]["source"]

    for f, field in (("places.toml", "sources"), ("shells.toml", "pictures")):
        for key, v in read(f).items():
            for s in v[field]:
                yield f, f"{key}.{field}", s
            if v.get("level_from"):
                yield f, f"{key}.level_from", v["level_from"]

    f = "cameras.json"
    for key, v in json.loads((canon / f).read_text(encoding="utf-8")).items():
        yield f, key, v["shows"]


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check(root, table):
    canon = root / "pipeline/vision/canon"
    live = Counter(phrases(canon))
    data = rows(table)
    listed = Counter(tuple(r[k] for k in FIELDS[:3]) for r in data)
    errors = []
    for tag, diff in (("missing", live - listed), ("stale", listed - live)):
        for f, entry, words in diff:
            errors.append(f"{tag} {f} {entry} {words[:55]}")
    catalogue = {r["id"] for file in (root / "research/catalogue").glob("*.csv") for r in rows(file)}
    cameras = json.loads((canon / "cameras.json").read_text(encoding="utf-8"))
    known = {}
    for n, r in enumerate(data, 2):
        if list(r) != FIELDS or None in r.values() or not r["page"]:
            errors.append(f"{n} columns or missing locator")
            continue
        numbers = r["number"].split()
        if len(numbers) != len(set(numbers)) or any(k not in catalogue for k in numbers):
            errors.append(f"{n} invalid numbers")
        if r["sure"] not in ("yes", "partial", "no") or bool(numbers) != (r["sure"] != "no"):
            errors.append(f"{n} inconsistent certainty")
        if known.setdefault(r["words"], numbers) != numbers:
            errors.append(f"{n} ambiguous lookup by words")
        if r["file"] == "cameras.json" and r["sure"] == "yes":
            k = cameras.get(r["entry"], {}).get("library")
            if k and k not in numbers:
                errors.append(f"{n} different camera record")
        if re.search(r"/Users/|/home/|file://", str(r)):
            errors.append(f"{n} local path")
    print(len(data), "rows,", len(known), "phrases,", len({v for vs in known.values() for v in vs}), "numbers")
    print(Counter(r["sure"] for r in data), Counter(r["file"] for r in data))
    if errors:
        raise SystemExit("\n".join(errors))


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[4]
    check(root, Path(sys.argv[2]) if len(sys.argv) > 2 else root / "research/canon-sources.csv")
