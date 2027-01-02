"""The acceptance sheet: every single thing in layers 0 to 4, held against the four conditions of standards/layers.md.

    python accept.py                  count, layer by layer
    python accept.py write            the same, and every item into canon/acceptance.csv

A layer is accepted when every item in it meets all four. Nothing is averaged: one item that fails keeps its layer open.

  researched   two sources or more that don't share a root, both named
  agreed       a second reader who isn't its maker measured it from the source, and it is written down who (`read_by`, or the survey's own `by`)
  exact        its margin lies inside the table of layers.md. What no surviving source can place so well is locked at the margin reached, with the reason
               (`beyond`): that is a concession, counted apart and never called exact
  clean        the machine finds nothing wrong with it, and no open job of canon/closing.md touches it (`job`)
"""
import csv
import sys
from math import hypot
from pathlib import Path

import canon

MOST = dict(frame=0.5, land=2.0, edge=0.5, streets=0.5, places=0.5)    # the table of layers.md, in metres. Shore 2 m, heights in town apart
HEIGHT = dict(land=0.3, places=0.15)
OUT = Path(__file__).parent / "canon" / "acceptance.csv"
ASKS = ("researched", "agreed", "exact", "clean")


def item(layer, name, roots, readers, margin, most, v, wrong):
    """One row. A margin that nobody has written down fails, and so does a concession without its reason."""
    beyond = v.get("beyond", "")
    exact = "yes" if margin is not None and margin <= most + 1e-6 else "conceded" if margin is not None and beyond else "no"
    return dict(layer=layer, item=name, researched="yes" if len(set(roots)) > 1 else "no", agreed="yes" if set(readers) - {"builder"} else "no", exact=exact,
                clean="no" if wrong or v.get("job") else "yes", margin="" if margin is None else f"{margin:.2f}", at95="", most=f"{most:.2f}",
                roots="; ".join(sorted(set(roots))), readers="; ".join(sorted(set(readers))), why="; ".join([*wrong, *([v["job"]] if v.get("job") else []), *([beyond] if beyond else [])]))


def readers(v, surveys=(), used=()):
    """Who measured it. Only what is written down counts: on the thing itself, or on the survey that read it."""
    return list(v.get("read_by", [])) + [r for s in used for r in surveys.get(s, {}).get("by", [])]


def reach(k, v, outline, surveys):
    """How far out a building may be: the finest source that gives a place both ways, its miss and its own doubt together."""
    best = []
    for who in v.get("measured", {}):
        s = surveys.get(who, {})
        if not s.get("root") or s.get("reads") or canon.step(k, s["root"]):
            continue
        off = canon.misses(k, v, who, outline)
        e, n = sum(m[1] for m in off) / len(off), sum(m[2] for m in off) / len(off)
        high = max((m[3] for m in v["measured"][who] if len(m) > 3), default=0.0)
        best.append(hypot(e, n) + hypot(s["reading"] / len(off) ** 0.5, s["common"], s.get("lean", 0.0) * high))
    if v.get("not_known"):                                                  # we have written down ourselves that its place isn't sure: that counts, not the best reading
        return max([v["allowed"], *best])
    return min(best) if best else None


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
    ours, far = canon.outlines(), adjust.margins(adjust.solve(adjust.table()))
    for k in canon.layer("places"):
        v = canon.settled(k)
        if not canon.stands(v):
            continue
        also = canon.against(k, v, ours[k])[2] if k in ours else set()
        rows.append(item("places", k, also, readers(v, surveys, v.get("measured", {})), reach(k, v, ours[k], surveys), MOST["places"], v,
                         about("places", k) + [f for f in faults["streets"] if f.startswith(k + " ")]))
        rows[-1]["at95"] = f"{far[k]:.2f}" if k in far else ""                   # every source in one solution, at 19 chances in 20. Told beside the margin, and not yet what decides
        high = v.get("level_may_be_out")
        rows.append(item("places", k + " · floor", v.get("level_roots", []), list(v.get("level_read_by", [])), high, HEIGHT["places"],
                         dict(beyond=v.get("level_beyond", ""), job=v.get("level_job", "")), []))
    return rows


def prove():
    """One good item, and one fault planted in it at a time. Each must be caught by its own question and by no other."""
    good = dict(roots=["a", "b"], readers=["builder", "codex"], margin=0.4, v={}, wrong=[])
    planted = {None: {}, "researched": dict(roots=["a", "a"]), "agreed": dict(readers=["builder"]), "exact": dict(margin=0.6), "clean": dict(wrong=["out"])}
    for asks, fault in planted.items():
        g = {**good, **fault}
        r = item("places", "planted", g["roots"], g["readers"], g["margin"], 0.5, g["v"], g["wrong"])
        if [a for a in ASKS if r[a] == "no"] != ([asks] if asks else []):
            raise SystemExit(f"accept.py is broken: a fault planted in '{asks}' came out as {r}")
    told = item("places", "planted", ["a", "b"], ["codex"], 2.0, 0.5, dict(beyond="lost"), [])["exact"], item("places", "planted", ["a", "b"], ["codex"], None, 0.5, dict(beyond="lost"), [])["exact"]
    if told != ("conceded", "no"):
        raise SystemExit("accept.py is broken: a concession needs a margin and a reason")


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
