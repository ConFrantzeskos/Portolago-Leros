"""The record: every claim about the town in one form, joined from the files where each is kept. It changes none of them.

    python3 research/record.py                 what is wrong: a claim without a source, a source or a thing that doesn't exist
    python3 research/record.py gaps            what is missing, building by building
    python3 research/record.py about <thing>   everything claimed of one thing, e.g. market or edge.town_wall
    python3 research/record.py on <source>     everything that rests on one source, e.g. X0183
    python3 research/record.py write           work/record/claims.csv, things.csv, sources.csv and record.json

The form, and why it is this one, is in record.md.
"""
import csv
import json
import re
import sys
import tomllib
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

import catalogue

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CANON = ROOT / "pipeline" / "vision" / "canon"
OUT = ROOT / "work" / "record"
FIELDS = ["id", "about", "asks", "says", "unit", "out_by", "period", "grade", "basis", "limits", "words", "sources", "roots", "judged", "part", "item", "chain", "in_chain", "kept_in"]
ASKS = ["was it there", "where", "how high", "what shape", "what surface", "what room", "when", "who made it", "what for", "what happened"]
BASIS = ["source", "inferred", "not known"]
NUMBER = re.compile(r"\b[A-Z]\d{4}\b")
ALIAS = {"town-hall": "townhall", "flats": "palazzine", "senior-villa": "comandante-16", "1940-flats": "palazzina-10", "warehouse": "warehouse-25", "iceworks": "iceworks-28", "gonia-old": "gonia-26", "temi": "querini.temi", "island-east": "querini.east"}
GROUPS = {"villas": "villa-", "palazzine": "palazzina-", "workers": "workers-", "gonia": ("warehouse-", "gonia-", "casarossa-", "iceworks-", "mattantou-", "comandante-")}
SAYS = ("observation", "what_is_visible_or_written", "observed", "key_fact_or_figure", "key_fact_or_event", "key_fact_or_statute", "action_or_finding", "trade_or_use", "role_or_content", "evidence_detail")
LAYERS = {"edge": 2, "streets": 3, "land": 1, "frame": 0}


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def toml(name):
    return tomllib.loads((CANON / f"{name}.toml").read_text(encoding="utf-8"))


def address(url):
    """One web address, whatever its ending. A page of a book is an address of its own."""
    return unquote(re.sub(r"^https?://(www\.)?", "", url or "")).rstrip("/").lower()


class Record:
    def __init__(self):
        self.things, self.claims, self.sources = {}, [], {}
        self.by_address, self.named, self.partly = {}, {}, set()

    def thing(self, key, name, kind, layer, state="built", part_of=""):
        self.things[key] = dict(id=key, name=name, kind=kind, layer=layer, state=state, part_of=part_of)

    def numbers(self, words):
        """The library's numbers behind a source given in words, by number, by web address or by canon-sources.csv."""
        out = []
        for w in words:
            # An explicit item in one clause must not swallow the next photograph.
            # A reviewed entry can also withhold a known bad number.
            for part in ([w] if w in self.named else re.split(r";\s+", w)):
                if part in self.named:
                    found = self.named[part]
                else:
                    found = NUMBER.findall(part)
                    if not found:
                        for u in re.findall(r"https?://[^\s,)]+", part):
                            found.extend(self.at(u))
                for n in found:
                    if n not in out:
                        out.append(n)
        return out

    def at(self, url):
        """The record of exactly this address, or of the whole book that it is a page of. An address that many records share names none of them."""
        for a in (address(url), address(url.split("#")[0])):
            here = [n for n in self.by_address.get(a, []) if not self.sources[n]["same_as"]] or self.by_address.get(a, [])
            if len(here) > 1:
                whole = [n for n in here if self.sources[n]["kind"] in ("book", "article", "web page", "document") and "#" not in self.sources[n]["page"]]
                books = [n for n in whole if self.sources[n]["kind"] == "book"]
                here = books if len(books) == 1 else whole if len(whole) == 1 else []
            if here:
                return here
        return []

    def claim(self, about, asks, says, words=(), sources=(), kept_in="", part="", **more):
        words = [str(w) for w in words if str(w).strip()]
        row = dict.fromkeys(FIELDS, "") | {"about": about, "asks": asks, "says": says, "basis": "source", "words": words, "kept_in": kept_in, "roots": [], "judged": []} | more
        row["sources"] = list(dict.fromkeys([*sources, *self.numbers(words)]))
        row["part"] = "yes" if row["sources"] and words and all(w in self.partly or not self.numbers([w]) for w in words) else ""
        row["id"] = more.get("id") or f"{about}:{asks.replace(' ', '-')}" + (f":{part}" if part else "")
        self.claims.append(row)


def library(rec):
    for r in catalogue.records():
        rec.sources[r["id"]] = r
        for a in {address(r["page"]), address(r["file"])} - {""}:
            rec.by_address.setdefault(a, []).append(r["id"])
    named = HERE / "canon-sources.csv"
    for r in rows(named) if named.exists() else []:
        numbers = NUMBER.findall(r["number"])
        if rec.named.setdefault(r["words"], numbers) != numbers:
            raise ValueError(f"canon-sources.csv: conflicting identifiers for {r['words']}")
        if r["sure"] == "partial":
            rec.partly.add(r["words"])


def places(rec):
    roots = {k: v.get("root", "") for k, v in toml("frame")["surveys"].items()}
    shells = toml("shells")
    for key, p in toml("places").items():
        rec.thing(key, p["name"], "building", 4, p["state"])
        about = dict(grade=p.get("grade", ""), period="1938", kept_in="canon/places.toml")
        # A surviving roof and a coloured parcel do not date a wall.
        if "in_1938" in p:
            rec.claim(key, "was it there", p["in_1938"], p["sources"], basis="inferred", **about)
            rec.claim(key, "how high", p["storeys_2015"], ["O0754 map A2, p. 95"], unit="storeys",
                      period="2015", part="survey", limits="For the property as surveyed, not an elevation in metres.", kept_in=about["kept_in"])
            about["period"] = p["roof_period"]
            if p["state"] == "proposed":
                rec.claim(key, "where", p["roof_grid"], p["sources"], unit="m east, m north",
                          part="roof", basis="inferred", limits="Apparent roof centres only. No position at street level.",
                          out_by=p["roof_out_by"], **about)
                continue
            rec.claim(key, "how high", p["high"], ["O0616 hill view"], part="roof", basis="inferred",
                      period="hill panorama, undated", unit="m above local grade", out_by=p["high_out_by"], kept_in=about["kept_in"])
        if p["state"] == "never built":
            if p["sources"] == ["None for the place"]:
                # Dossier 02 carries the separate evidence for unbuilt designs.
                rec.claim(key, "where", "No location established", basis="not known", **about)
            else:
                rec.claim(key, "was it there", "never built", p["sources"], **about)
            continue
        seen = sorted({roots.get(k, "") for k in p.get("measured", {})} - {""})
        rec.claim(key, "where", [*p["grid"], p["turn"]], p["sources"], unit="m east, m north, degrees", out_by=p.get("allowed", ""), roots=seen, basis="inferred" if "roof_period" in p else "source", **about)
        said = p.get("level_from", "")
        rec.claim(key, "how high", p["level"], [said], unit="m above the sea", out_by=p.get("level_may_be_out", ""), basis="inferred" if said.startswith("Inferred") or "Not measured" in said else "source", **about)
        if p.get("not_known"):
            rec.claim(key, "where", p["not_known"], part="not-known", basis="not known", **about)
        s = shells.get(key)
        if s:
            rec.claim(key, "what shape", s["solved"], s["pictures"], period="1938", out_by=s["off"], kept_in="canon/shells.toml",
                      judged=[f"{who} {what}" for who, what in s.get("judged", {}).items()])
            for n, words in enumerate(s["inferred"], 1):
                rec.claim(key, "what shape", words, part=f"inferred-{n}", basis="inferred", period="1938", kept_in="canon/shells.toml")
    for key in set(shells) - set(rec.things):
        raise ValueError(f"shells.toml: {key} has no place")


def lines(rec):
    for name, kind in (("edge", "water's edge"), ("streets", "street")):
        for key, v in toml(name)["lines"].items():
            about = f"{name}.{key}"
            rec.thing(about, v.get("name", key), kind, LAYERS[name], v.get("state", "built"))
            rec.claim(about, "where", v.get("measured") or v.get("note") or f"a line of {len(v.get('parts', []))} pieces", v.get("sources", []), out_by=v.get("may_be_out", ""), period="1938", grade=v.get("grade", ""),
                      roots=v.get("roots", []), kept_in=f"canon/{name}.toml")


def levels(rec):
    written = toml("land")["written"]
    for group, marks in written.items():
        if not isinstance(marks, list):
            continue
        for n, m in enumerate(marks, 1):
            if not (isinstance(m, list) and len(m) >= 6):
                continue
            key = f"land.{group}.{n}"
            rec.thing(key, m[0], "level", 1)
            # Keep the observation separate from the level constructed from it.
            period = {"plan-1934": "about 1934", "O0696": "26 February 1935"}.get(m[5], "") or next((rec.sources[n]["date"] for n in rec.numbers([m[5]])), "")
            derived = m[5] in ("O0696", "quay-photographs")
            rec.claim(key, "how high", m[3], [m[5]], unit="m above the sea", out_by=m[4],
                      period=period, grade="C", kept_in="canon/land.toml",
                      basis="inferred" if derived else "source", limits=m[0] if derived else "")


def facts(rec):
    rec.thing("town", "Portolago, now Lakki", "town", 0)
    sure = {"high": "firm", "medium": "fair", "low": "weak", "disputed": "disputed"}
    for f in rows(ROOT / "film" / "short" / "facts.csv"):
        rec.claim("town", "what happened", f["claim"], [w for w in (f["source"], f["url"]) if w], id=f["id"], period=f["date"], grade=sure.get(f["confidence"], "can't tell"), kept_in="film/short/facts.csv")


def guide(rec):
    for p in json.loads((ROOT / "film" / "site" / "places.json").read_text(encoding="utf-8"))["places"]:
        words = [f"{s['text']} {s.get('url', '')}".strip() for s in p.get("sources", [])]
        if p["key"] not in rec.things:
            rec.thing(p["key"], p["en"], "building", 4, "")
        for asks, field in (("when", "dates"), ("who made it", "architect"), ("what for", "en")):
            if p.get(field):
                rec.claim(p["key"], asks, p[field], words, kept_in="film/site/places.json")


def outside(rec):
    """Places that the ground of the canon doesn't reach and the guide doesn't have."""
    for r in rows(HERE / "record" / "things.csv"):
        if r["key"] in rec.things:
            raise ValueError(f"things.csv: {r['key']} is there already")
        rec.thing(r["key"], r["name"], r["kind"], int(r["layer"]), r["state"])


def dossiers(rec):
    """The files of the mission: number 1 and 2 by building, and every other row that record/links.csv ties to a thing."""
    def key(words):
        k = re.sub(r"^\d+[a-z]?-", "", words)
        return ALIAS.get(k, k)
    for k, name in (("querini.temi", "The T.E.M.I. building"), ("querini.east", "The eastern island of shops")):
        rec.thing(k, name, "part", 5, "built", "querini")
    for r in rows(HERE / "dossiers" / "01-the-nineteen-buildings.csv"):
        for asks, field in (("when", "dates"), ("who made it", "architect_contractor"), ("how high", "written_heights_m")):
            if r[field] and not r[field].startswith("See "):               # a pointer to another page is no claim
                rec.claim(key(r["board_id"]), asks, r[field], [r["primary_drawings"], r["evidence_file"]], kept_in="dossiers/01", part="dossier-01")
    for r in rows(HERE / "dossiers" / "02-what-stood-on-21-april-1938.csv"):
        rec.claim(key(r["group_id"]), "was it there", r["verdict_1938_04_21"], [r["earliest_finished_proof"], r["latest_missing_or_unfinished_proof"]], period="21 April 1938",
                  grade=r["state"], kept_in="dossiers/02", part="dossier-02")
    files = {"readings": {r["id"]: [r] for r in rows(HERE / "readings.csv")}}
    for link in rows(HERE / "record" / "links.csv"):
        if link["file"] not in files:
            path = next((HERE / "dossiers").glob(link["file"] + "-*.csv"))
            files[link["file"]] = {}
            for r in rows(path):
                files[link["file"]].setdefault(next(iter(r.values())), []).append(r)
        found = files[link["file"]].get(link["row"], [])
        if len(found) != 1:
            raise ValueError(f"links.csv: {link['file']} has {len(found)} rows called {link['row']}")
        r = found[0]
        words = [" ".join(r.get(f, "") for f in ("item", "source", "primary_source", "library_id", "page_or_detail", "locator", "source_link") if r.get(f))]
        rec.claim(link["thing"], link["asks"], next(r[f] for f in SAYS if r.get(f)), words, period=r.get("period") or r.get("date_or_period") or r.get("date_window") or r.get("refers_to", ""),
                  limits=r.get("limit") or r.get("limits") or r.get("notes", ""), kept_in=f"{link['file']}/{link['row']}", part=f"{link['file']}-{link['row']}")


def parts(rec):
    """Parts of a building, one file each: record/market.csv and so on."""
    for path in sorted((HERE / "record").glob("*.csv")):
        for n, r in enumerate(rows(path) if path.stem not in ("links", "things") else []):
            if "about" in r:                                                 # claims about whole buildings, several to a file
                for about in r["about"].split("; "):
                    rec.claim(about, r["asks"], r["says"], [r["words"]], limits=r["limits"], period=r["period"], grade=r["grade"], basis=r["basis"], kept_in=f"research/record/{path.name}", part=f"{path.stem}-{n + 1}", roots=[x.strip() for x in r.get("roots", "").split(";") if x.strip()],
                              item=r.get("item", ""), unit=r.get("unit", ""), chain=r.get("chain", ""), in_chain=r.get("in_chain", ""), out_by="as written, the building may differ" if "item" in r else "")
                continue
            key = f"{path.stem}.{r['part']}"
            if key not in rec.things:
                rec.thing(key, r["name"], "part", int(r["layer"]), r["state"] or "built", path.stem)
            rec.claim(key, r["asks"], r["says"], [r["words"]], unit=r["unit"], out_by=r["out_by"], period=r["period"], grade=r["grade"], basis=r["basis"],
                      judged=[r["judged"]] if r["judged"] else [], roots=[x.strip() for x in r.get("roots", "").split(";") if x.strip()], kept_in=f"research/record/{path.name}", part=r["n"])


def gather():
    rec = Record()
    for step in (library, places, lines, levels, facts, guide, outside, dossiers, parts):
        step(rec)
    for group, heads in GROUPS.items():
        for t in rec.things.values():
            if t["kind"] == "building" and t["id"].startswith(heads) and t["id"] != group:
                t["part_of"] = group
    return rec


def faults(rec):
    out, seen = [], set()
    for c in rec.claims:
        k = c["id"]
        if k in seen:
            out.append(f"{k}: the name is taken")
        seen.add(k)
        if c["about"] not in rec.things:
            out.append(f"{k}: nothing is called {c['about']}")
        if c["asks"] not in ASKS:
            out.append(f"{k}: '{c['asks']}' isn't one of the questions")
        if c["basis"] not in BASIS:
            out.append(f"{k}: '{c['basis']}' isn't a basis")
        if c["says"] in ("", None, []):
            out.append(f"{k}: says nothing")
        if c["basis"] == "source" and not c["sources"] and not any(
                w.strip().casefold() not in {"none for the place", "none", "unknown", "not known"}
                for w in c["words"]):
            out.append(f"{k}: no source, and doesn't say that it is inferred")
        out += [f"{k}: the library has no {n}" for n in c["sources"] if n not in rec.sources]
    out += [f"{t['id']}: part of {t['part_of']}, which doesn't exist" for t in rec.things.values() if t["part_of"] and t["part_of"] not in rec.things]
    return out


def standing(c):
    """How far one claim has come: 0 nothing, 1 words only, 2 tied to the library, 3 candidate for blind confirmation, never a seal."""
    if c["basis"] != "source" or not (c["words"] or c["sources"]):
        return 0
    # Candidate count only. A note on a whole shell has no verdict on its parts.
    # An outstanding hold defeats either route. Independent blind confirmation
    # still has to be recorded before a candidate can support another claim.
    votes = [s.strip().casefold() for s in c["judged"]]
    held = any(re.search(r"\b(hold|held|reject|rejected|fails)\b", s) for s in votes)
    passed = any(re.fullmatch(r"(?!builder )\S+ passes", s) for s in votes)
    roots = {s.strip().casefold() for s in c["roots"] if s.strip()}
    return 3 if not held and (len(roots) > 1 or passed) else 2 if c["sources"] and not c["part"] else 1


def gaps(rec):
    real = [k for k, t in rec.things.items() if t["kind"] == "building" and t["state"]]
    print("3 = candidate for independent confirmation, 2 = tied to a number of the library, 1 = source in words only, i = some of it is inferred, ? = some of it is said to be not known, . = nothing\n")
    print(f"{'':15}" + "".join(f"{a:>13}" for a in ASKS))
    for k in real:
        group = rec.things[k]["part_of"]
        best = {a: max([standing(c) for c in rec.claims if c["asks"] == a and (c["about"] == k or c["about"].startswith(k + ".") or a not in ("where", "how high", "what shape") and c["about"] == group)], default=0) for a in ASKS}
        ours = {c["asks"] for c in rec.claims if c["basis"] == "inferred" and (c["about"] == k or c["about"].startswith(k + ".") or c["about"] == group)}
        said = {c["asks"] for c in rec.claims if c["basis"] == "not known" and (c["about"] == k or c["about"].startswith(k + ".") or c["about"] == group)}
        mark = lambda a: (str(best[a]) if best[a] else "") + ("i" if a in ours else "") + ("?" if a in said else "") or "."
        print(f"{k:15}" + "".join(f"{mark(a):>13}" for a in ASKS))
    print()
    summary(rec)


def summary(rec):
    based = [c for c in rec.claims if c["basis"] == "source"]
    at = Counter(standing(c) for c in based)
    words = {w for c in based for w in c["words"] if not rec.numbers([w])}
    print(f"{len(rec.things)} things, {len(rec.claims)} claims: {len(based)} from sources, {sum(c['basis'] == 'inferred' for c in rec.claims)} inferred, {sum(c['basis'] == 'not known' for c in rec.claims)} said to be not known")
    print(f"of those from sources: {at[3]} candidates for independent confirmation, {at[2]} tied to the library, {at[1]} in words only ({len(words)} different phrases without a number)")
    print(f"{sum(c['asks'] in ('where', 'how high', 'what shape') and c['out_by'] == '' for c in based)} measured claims don't say how far they may be out")
    used = {n for c in rec.claims for n in c["sources"]}
    print(f"{len(used)} of the library's {len(rec.sources)} sources carry a claim")


def write(rec):
    OUT.mkdir(parents=True, exist_ok=True)
    flat = [{k: json.dumps(v, ensure_ascii=False) if isinstance(v, list) else v for k, v in c.items()} for c in rec.claims]
    used = {n for c in rec.claims for n in c["sources"]}
    sources = [rec.sources[n] for n in sorted(used)]
    for name, table in (("claims", flat), ("things", list(rec.things.values())), ("sources", sources)):
        with open(OUT / f"{name}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, list(table[0]))
            w.writeheader()
            w.writerows(table)
    (OUT / "record.json").write_text(json.dumps({"things": rec.things, "claims": rec.claims, "sources": sources}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("written to", OUT.relative_to(ROOT))


def show(claims):
    for c in claims:
        says = f"{c['item']}: {c['says']} {c['unit']}" if c["item"] else str(c["says"])
        print(f"{c['id']}\n   {says[:160]}{'…' if len(says) > 160 else ''}\n   {c['basis']} · {c['grade'] or 'no grade'} · out by {str(c['out_by'])[:40] or '?'} · {' '.join(c['sources']) or '; '.join(c['words'])[:110] or 'no source'}")


def main(argv):
    rec = gather()
    wrong = faults(rec)
    mode = argv[0] if argv else ""
    if mode == "gaps":
        gaps(rec)
    elif mode == "about" and len(argv) > 1:
        show(c for c in rec.claims if c["about"] == argv[1] or c["about"].startswith(argv[1] + "."))
    elif mode == "on" and len(argv) > 1:
        show(c for c in rec.claims if argv[1] in c["sources"])
    elif mode == "write" and not wrong:
        write(rec)
    elif not mode:
        summary(rec)
    for w in wrong:
        print("WRONG", w)
    return bool(wrong)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except BrokenPipeError:                      # somebody piped it into head
        sys.stderr.close()
