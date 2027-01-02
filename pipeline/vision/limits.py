"""The list that the owner reads before the ground is sealed: every item in layers 0 to 4, how far it may be from the truth, and how we know. Written from the acceptance
sheet, never by hand.

    python limits.py            write canon/limits.md
"""
import csv
from collections import Counter
from pathlib import Path

import accept
import canon

HERE = Path(__file__).parent / "canon"
NAMES = {
    "frame": dict(microsoft="Outlines of today's houses, from Microsoft", esri_2021="Satellite picture of 2021", openstreetmap="OpenStreetMap", plan_1934="Town plan of 1934",
                  oblique_1940="Air photograph of 1940", oblique_1933="Air photograph from the south-west, mid-1930s", mosaic_1943="Air mosaic of August 1943"),
    "land": dict(zero="Level of the sea, from which all heights count", ground="Height of the open ground", quay="Top of the sea wall",
                 punta_cazzuni_to_merikia_rock="Rocks, Punta Cazzuni to Merikia", merikia_beach_and_rocks="Merikia, beach and rocks", merikia_to_gonia_rock="Rocks, Merikia to Gonia",
                 gonia_west_quay="Gonia, west quay", gonia_north_quay="Gonia, north quay", town_mole_on_the_east_horn="Root of the town mole", temenia_bight="The bight at Temenia",
                 east_shore_rock="Rocks on the east shore", lepida_head_of_the_bay="Lepida, head of the bay", lepida_north_quay="Lepida, north quay",
                 lepida_point_to_san_giorgio="Lepida point to San Giorgio", san_giorgio_quays="San Giorgio, quays", san_giorgio_to_punta_angistro_rock="Rocks, San Giorgio to Punta Angistro"),
    "edge": dict(town_wall="Sea wall of the town", mole_end="End of the town mole", naval_quay="Naval quay", main="Main jetty", short="Short jetty", thin="Thin jetty",
                 mooring="Mooring jetty", south="South jetty"),
    "streets": dict(north_block="Kerb of the north block", upper_shops="Upper shops", lower_shops="Lower shops", market="Mercato", hotel_and_cinema="Hotel and cinema",
                    post_office="Post office", customs_north="Customs house, north", side_street_south="Side street, south kerb", side_street_north="Side street, north kerb",
                    customs_sea="Customs house, seaward", planted_island="The planted island", north_street="North street", north_street_west="North street, west side"),
}
HEADS = dict(frame="Pictures and plans on the grid", land="Land, heights and shore", edge="Water’s edge", streets="Kerbs",
             places="Building positions", floors="Building levels and approaches")
QUANTITIES = {"drawing zero": "drawing reference", "type zero": "reference on the standard plan", "drum foot": "base of cinema tower",
              "trial terrace": "possible terrace", "avenue foot": "avenue approach", "portal grade": "entrance path",
              "trial entrance": "estimated entrance", "trial platform": "estimated platform", "trial door": "estimated doorway",
              "trial ground": "estimated ground", "mouth": "shelter entrance"}


def group(r):
    return "floors" if r["layer"] == "places" and r["item"].endswith(accept.FLOOR) else r["layer"]


def decision(r):
    if any(r[field] == "no" for field in accept.ASKS):
        return "open"
    return {"yes": "within target", "assumed": "assumption", "conceded": "concession"}[r["exact"]]


def place(r):
    return canon.settled(r["item"].removesuffix(accept.FLOOR)) if r["layer"] == "places" else {}


def word(r):
    """Keep the method of checking separate from the decision. A source alone cannot establish a measurement."""
    status = decision(r)
    if status == "open":
        return "unresolved"
    if status == "assumption":
        if group(r) == "places" and any(place(r).get("measured", {}).values()):
            return "one reader, margin assumed"
        return "working estimate"
    how = "inferred" if r["agreed"] == "inferred" else "checked"
    return how + (", one source" if r["researched"] == "one source" else "")


def title(r):
    key = r["item"].removesuffix(accept.FLOOR).removeprefix("shore ")
    if r["layer"] == "places":
        return f"{place(r).get('name', key)} (`{key}`)"
    return NAMES[r["layer"]].get(key) or key.replace("_", " ").capitalize()


def most(r):
    """A signed position can be wider than the computed fit. Carry both and show the larger one."""
    signed = place(r).get("level_beyond_to" if group(r) == "floors" else "beyond_to")
    margin = float(r["margin"]) if r["margin"] else None
    if margin is None:
        return None
    return max(margin, signed) if signed is not None else margin


def degrees(r):
    turn = place(r).get("beyond_turn") if group(r) == "places" else None
    return f"{turn:.2f}°" if turn is not None else "unknown"


def level(r):
    v = place(r)
    q = v.get("level_quantity")
    name = QUANTITIES.get(q, q or "point unknown")
    return name, v.get("level")


def margin_text(r):
    far = most(r)
    if far is None:
        return "unknown"
    value = f"{far:.2f} m"
    if (r["layer"], r["item"]) == ("land", "ground"):
        return f"{value} in town, {canon.layer('land')['ground']['may_be_out_west_hill']:.2f} m on the west hill"
    if (r["layer"], r["item"]) == ("edge", "mole_end"):
        refs = canon.layer("edge")["lines"]["mole_end"]["read_at"]
        mark, = [accept.row_at(ref, "readings-03/mole-east.csv") for ref in refs if ref.startswith(accept.CURRENT + "mole-east.csv#")]
        if mark.get("item") != "lines.mole_end" or accept.distance(mark, "doubt") <= 0:
            raise ValueError("missing reading uncertainty at the end of the mole")
        return f"{value} between readings, {float(mark['doubt']):g} m uncertainty in the [1943 reading](../../../film/site/review/survey/readings-03/mole-east.md)"
    return value


def page(rows):
    numbers = Counter(map(decision, rows))
    methods = Counter(map(word, rows))
    groups = {h: [r for r in rows if group(r) == h] for h in HEADS}
    if sum(map(len, groups.values())) != len(rows) or len({(r["layer"], r["item"]) for r in rows}) != len(rows):
        raise ValueError("duplicate or unrecognised item in the ground review")
    out = ["# How certain is the ground plan?", "",
           f"**{len(rows)} checks** · {numbers['within target']} within target · {numbers['concession']} concessions · "
           f"{numbers['assumption']} assumptions · {numbers['open']} open", "",
           f"Of the assumptions, {methods['one reader, margin assumed']} are positions that a second reader could not check. "
           f"The other {methods['working estimate']} are working estimates. The town and these allowances still need review.", "",
           "- **Within target** means both the measurement and the evidence met the test for that row.",
           "- **Concession** means we kept a working margin because the evidence fell short of the test. "
           "A small difference can still rely on a single picture. Two readers can share the same error.",
           "- **Assumption** means the value or its margin lacks an independent check. Where one reader located a building, "
           "the second could not identify a matching edge. For those positions we borrowed the [largest discrepancy on ten roofs]"
           "(../../../film/site/review/survey/readings-03/houses-codex.md#what-a-roof-can-tell-us). A hidden edge could be farther away.",
           "- **Checked** means a second reader compared the evidence for that feature. A check on one edge can leave other edges hidden.",
           "- **Inferred** means a drawing or photograph supports the estimate. Nobody measured that level on the ground.",
           "- **Open** means at least one required check is outstanding.", "",
           "The figures are working allowances. The statistical calculation aims for 95% coverage where it applies. "
           "A difference between readings or an allowance borrowed from another building cannot establish that probability. "
           "The true error can be larger.", "",
           "The [acceptance sheet](acceptance.csv) records the sources and reasons. "
           "The [closing list](closing.md) shows what remains before approval."]
    for h, mine in groups.items():
        if not mine:
            continue
        headings = ["Feature", "Working margin"]
        if h == "places":
            headings.append("Turn allowance")
        if h == "floors":
            headings.append("Point and height on the town grid")
        headings += ["Decision", "Evidence"]
        out += ["", f"## {HEADS[h]}", ""]
        if h == "floors":
            out += ["The height applies to the named point only. A drawing reference can be below the finished floor. "
                    "The [commander’s terrace](../../../film/site/review/survey/readings-03/houses-codex.md#the-commanders-terrace) "
                    "is a possible standing surface. The photograph does not locate the doorstep. "
                    "Allow for the shared sea reference once when converting to height above sea level.", ""]
        out += ["| " + " | ".join(headings) + " |", "|" + "---|" * len(headings)]
        for r in sorted(mine, key=lambda r: (most(r) is not None, -(most(r) or 0))):
            fields = [title(r), margin_text(r)]
            if h == "places":
                fields.append(degrees(r))
            if h == "floors":
                name, z = level(r)
                fields.append(f"{name}, {z:.2f} m" if z is not None else f"{name}, unknown")
            fields += [decision(r), word(r)]
            out.append("| " + " | ".join(fields) + " |")
    return "\n".join(out) + "\n"


def check(rows, text):
    """Check the published table and challenge the cases most likely to look more certain than they are."""
    lines = [line for line in text.splitlines() if line.startswith("| ") and not line.startswith("| Feature |")]
    if len(lines) != len(rows):
        raise ValueError("an item is missing from the list")
    for r in rows:
        if decision(r) != "open" and most(r) is None:
            raise ValueError(f"missing margin on {r['item']}")
        if group(r) == "floors" and decision(r) != "open" and (not place(r).get("level_quantity") or level(r)[1] is None):
            raise ValueError(f"missing point or height on {r['item']}")
    fault = dict(layer="places", item="rifugio", agreed="search only", exact="assumed", clean="yes", researched="search only", roots="a picture")
    if (not place(fault).get("measured") and word(fault) != "working estimate") or decision(dict(fault, clean="no")) != "open":
        raise ValueError("a source alone credited as a measured position, or a fault ignored")
    single = dict(fault, item="church" + accept.FLOOR, exact="conceded", agreed="inferred", researched="one source")
    if word(single) != "inferred, one source" or decision(single) != "concession":
        raise ValueError("single-source inference lost")


if __name__ == "__main__":
    with (HERE / "acceptance.csv").open(encoding="utf8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    text = page(rows)
    check(rows, text)
    (HERE / "limits.md").write_text(text, "utf8")
    print(len(rows), "items written")
