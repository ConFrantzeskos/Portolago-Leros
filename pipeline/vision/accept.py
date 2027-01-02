"""The acceptance sheet: every single thing in layers 0 to 4, held against the four conditions of standards/layers.md.

    python accept.py                  count, layer by layer
    python accept.py write            the same, and every item into canon/acceptance.csv

A layer is accepted when every item in it meets all four. Nothing is averaged: one item that fails keeps its layer open.

  researched   two sources or more that don't share a root, both named
  agreed       a second reader who isn't its maker measured it from the source, and it is written down who and where (`read_by` and `read_at`, or the survey's own `by` and `read_at`)
  exact        its margin at 19 chances in 20 lies inside the table of layers.md: for a building every corner of it, offset and turn and all, in one solution of every source. What no surviving source can place so well is locked at the margin reached, with the reason
               (`beyond`) and a second reader who agrees to it (`beyond_read_by`): that is a concession, counted apart and never called exact
  clean        the machine finds nothing wrong with it, and no open job of canon/closing.md touches it (`job`)
"""
import csv
import sys
from math import isfinite
from pathlib import Path

import canon

MOST = dict(frame=0.5, land=2.0, edge=0.5, streets=0.5, places=0.5)    # the table of layers.md, in metres. Shore 2 m, heights in town apart
HEIGHT = dict(land=0.3, places=0.15)
OUT = Path(__file__).parent / "canon" / "acceptance.csv"
ROOT = Path(__file__).resolve().parents[2]
ASKS = ("researched", "agreed", "exact", "clean")


def clean(names):
    """Names as they count: a blank, a stray space or another way of writing it is no second source and no second reader."""
    return sorted({str(n).strip().lower() for n in names if str(n).strip()})


def found(places):
    """The file and row of a reading, `film/site/review/survey/x.csv#row`. It counts when the file is there. What it supports, a person has to look up."""
    return [p for p in places if str(p).strip() and (ROOT / str(p).split("#")[0].strip()).is_file()]


def item(layer, name, roots, readers, margin, most, v, wrong):
    """One row. `readers`: (name, where the reading is written) pairs. A margin that nobody has written down fails, and so does a concession without its reason and
    a second reader who has agreed to it (`beyond_read_by`)."""
    roots, beyond = clean(roots), str(v.get("beyond", "")).strip()
    others = clean(n for n, at in readers if found(at) and str(n).strip().lower() != "builder")
    fit = margin is not None and isfinite(margin) and margin >= 0
    granted = beyond and [n for n in clean(v.get("beyond_read_by", [])) if n != "builder"]
    exact = "yes" if fit and margin <= most + 1e-6 else "conceded" if fit and granted else "no"
    return dict(layer=layer, item=name, researched="yes" if len(roots) > 1 else "no", agreed="yes" if others else "no", exact=exact,
                clean="no" if wrong or v.get("job") else "yes", margin="" if margin is None else f"{margin:.2f}", most=f"{most:.2f}",
                roots="; ".join(roots), readers="; ".join(clean(n for n, _ in readers)), why="; ".join([*wrong, *([v["job"]] if v.get("job") else []), *([beyond] if beyond else [])]))


def readers(v, surveys=(), used=()):
    """Who measured it, and where that is written. Only what is written down counts: on the thing itself, or on the survey that read it."""
    return [(n, v.get("read_at", [])) for n in v.get("read_by", [])] + [(n, surveys.get(s, {}).get("read_at", [])) for s in used for n in surveys.get(s, {}).get("by", [])]


def sheet():
    rows = []
    frame, land, edge, streets = (canon.layer(n) for n in ("frame", "land", "edge", "streets"))
    surveys = frame.get("surveys", {})
    faults = {n: canon.TESTS[n]() for n in MOST}
    about = lambda layer, key: [f for f in faults[layer] if f.startswith(key + ":") or f.startswith(key + " ") or f" and {key} stand" in f]

    for k, v in frame.get("sources", {}).items():
        rows.append(item("frame", k, [k, *v.get("roots", [])], readers(v), v.get("scatter"), v.get("allowed", MOST["frame"]), v, about("frame", k)))

    for k in ("zero", "ground", "quay"):
        v = land.get(k, {})
        rows.append(item("land", k, v.get("roots", [v["root"]] if "root" in v else []), readers(v), v.get("may_be_out"), HEIGHT["land"], v, about("land", k)))
    for k, v in land.get("shore", {}).items():
        rows.append(item("land", "shore " + k, [v[w] for w in ("taken_from", "checked_with") if v.get(w)], readers(v), v.get("may_be_out"), MOST["land"], v, about("land", k)))

    for layer, groups in (("edge", ("lines", "piers")), ("streets", ("lines",))):
        for g in groups:
            for k, v in canon.layer(layer).get(g, {}).items():
                rows.append(item(layer, k, v.get("roots", []), readers(v), v.get("may_be_out"), MOST[layer], v, about(layer, k)))

    import adjust
    net = adjust.solve(adjust.table())
    ours, far = canon.outlines(), adjust.margins(net)
    for k in canon.layer("places"):
        v = canon.settled(k)
        if not canon.stands(v):
            continue
        region = far.get(k)    # every corner at 19 in 20, offset and turn included, inside the circle (agreed 2 January, before either had seen who passes)
        if region and v.get("not_known"):
            region = max(region, v["allowed"])
        also = canon.against(k, v, ours[k])[2] if k in ours else set()
        rows.append(item("places", k, also, readers(v, surveys, v.get("measured", {})), region, MOST["places"], v,
                         about("places", k) + [f for f in faults["streets"] if f.startswith(k + " ")]))
        high = v.get("level_may_be_out")
        rows.append(item("places", k + " · floor", v.get("level_roots", []), [(n, v.get("level_read_at", [])) for n in v.get("level_read_by", [])], high, HEIGHT["places"],
                         dict(beyond=v.get("level_beyond", ""), beyond_read_by=v.get("level_beyond_read_by", []), job=v.get("level_job", "")), []))
    return rows


def prove():
    """One good item, and one fault planted in it at a time. Each must be caught by its own question and by no other. Most of these are Codex's of 2 January."""
    here = ["pipeline/vision/accept.py#1"]
    good = dict(roots=["a", "b"], readers=[("builder", here), ("codex", here)], margin=0.4, v={}, wrong=[])
    lost = dict(beyond="lost", beyond_read_by=["codex"])
    planted = [(None, {}), ("researched", dict(roots=["a", "a"])), ("researched", dict(roots=["a", " "])), ("researched", dict(roots=["a", "a "])),
               ("agreed", dict(readers=[("builder", here)])), ("agreed", dict(readers=[("Builder ", here)])), ("agreed", dict(readers=[("", here)])), ("agreed", dict(readers=[("codex", [])])),
               ("agreed", dict(readers=[("codex", ["no/such/file.csv#4"])])), ("exact", dict(margin=0.6)), ("exact", dict(margin=-0.1)), ("exact", dict(margin=float("nan"))),
               ("exact", dict(margin=None, v=lost)), ("exact", dict(margin=2.0, v={**lost, "beyond": "  "})), ("exact", dict(margin=2.0, v=dict(beyond="lost"))),
               ("exact", dict(margin=2.0, v={**lost, "beyond_read_by": ["builder"]})), ("clean", dict(wrong=["out"])), ("clean", dict(v=dict(job="open")))]
    for asks, fault in planted:
        g = {**good, **fault}
        r = item("places", "planted", g["roots"], g["readers"], g["margin"], 0.5, g["v"], g["wrong"])
        if [a for a in ASKS if r[a] == "no"] != ([asks] if asks else []):
            raise SystemExit(f"accept.py is broken: {fault} planted in '{asks}' came out as {r}")
    if item("places", "planted", ["a", "b"], [("codex", here)], 2.0, 0.5, lost, [])["exact"] != "conceded":
        raise SystemExit("accept.py is broken: a concession with its margin, its reason and its second reader must stand")


def refused(layer):
    """What keeps this layer from its seal, item by item. canon.py asks."""
    prove()
    return [f"{r['item']}: not {', not '.join(a for a in ASKS if r[a] == 'no')}" for r in sheet() if r["layer"] == layer and any(r[a] == "no" for a in ASKS)]


def main(args):
    canon.prove()
    prove()
    rows = sheet()
    for layer in MOST:
        mine = [r for r in rows if r["layer"] == layer]
        yes = {a: sum(r[a] in ("yes", "conceded") for r in mine) for a in ASKS}
        done = sum(all(r[a] in ("yes", "conceded") for a in ASKS) for r in mine)
        print(f"{layer:8s} {len(mine):3d} items   " + "   ".join(f"{a} {yes[a]}" for a in ASKS) + f"   of these conceded {sum(r['exact'] == 'conceded' for r in mine)}   ACCEPTED {done}")
    if "write" in args:
        with open(OUT, "w", newline="", encoding="utf8") as f:
            w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    return rows


if __name__ == "__main__":
    main(sys.argv[1:])
