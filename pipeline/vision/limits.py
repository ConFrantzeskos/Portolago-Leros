"""The list that the owner reads before the ground is sealed: every item in layers 0 to 4, how far it may be from the truth, and how we know. Written from the acceptance
sheet, never by hand.

    python limits.py            write canon/limits.md
"""
import csv
import re
import sys
from pathlib import Path

import canon

HERE = Path(__file__).parent / "canon"
NAMES = {
    "frame": dict(microsoft="Outlines of today's houses, from Microsoft", esri_2021="Satellite picture of 2021", openstreetmap="OpenStreetMap", plan_1934="Town plan of 1934",
                  oblique_1940="Air photograph of 1940", oblique_1933="Air photograph, labelled 1933", mosaic_1943="Air mosaic of August 1943"),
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
HEADS = dict(frame="Pictures and plans on the grid", land="Land, heights and shore", edge="Water's edge", streets="Kerbs", places="Houses", floors="Ground at the door")


def word(r):
    if "no" in (r["researched"], r["agreed"], r["exact"], r["clean"]):
        return "**open**"
    if r["exact"] == "assumed":
        return "measured once" if r["layer"] == "places" and "floor" not in r["item"] and r["roots"] else "assumed"
    return "within the target" if r["exact"] == "yes" else "inferred" if r["agreed"] == "inferred" else "read twice, on one source" if r["researched"] == "one source" else "read twice"


def title(r):
    key = r["item"].removesuffix(" · floor").removeprefix("shore ")
    if r["layer"] == "places":
        return f"{canon.layer('places')[key].get('name', key)} (`{key}`)"
    return NAMES[r["layer"]].get(key) or key.replace("_", " ").capitalize()


def most(r):
    """The signed limit where a house has one: what the sources give together can be less than what the second reader found."""
    signed = canon.layer("places").get(r["item"], {}).get("beyond_to", 0) if r["layer"] == "places" else 0
    return max(float(r["margin"] or 0), signed)


def degrees(r):
    v = canon.layer("places").get(r["item"], {}) if r["layer"] == "places" else {}
    return f"{v['beyond_turn']:.2f}°" if "beyond_turn" in v else ""


def page(rows):
    groups = {h: [r for r in rows if (r["layer"] if r["layer"] != "places" else "floors" if "floor" in r["item"] else "places") == h] for h in HEADS}
    words = [word(r) for r in rows]
    n = {w: words.count(w) for w in dict.fromkeys(words)}
    out = ["# How exact the ground is, item by item", "", "Written by `limits.py` from the acceptance sheet. Don't edit it by hand.", "",
           f"{len(rows)} items: " + ", ".join(f"{c} {w.strip('*')}" for w, c in sorted(n.items(), key=lambda x: -x[1])) + ".", "",
           "- **Read twice**: two people measured it, and the limit covers the difference between them.",
           "- **Measured once**: one person measured it, from one or two pictures. The second reader looked and couldn't find a clear edge to check. The limit is the worst miss "
           "found at any house that could be checked.",
           "- **Inferred**: worked out from a drawing or a photograph. The second reader agreed to the limit and didn't measure the spot.",
           "- **Assumed**: nobody has measured it, and the search for a source found none. It's a working figure.",
           "- **Open**: not agreed yet.", "",
           "The limit is how far the thing may lie from its true place, at 19 chances in 20 or at the worst miss a second reader found, whichever is more."]
    for h, mine in groups.items():
        turned = h == "places"
        out += ["", f"## {HEADS[h]}", "", "| | may be out by |" + (" turned by |" if turned else "") + " how we know |", "|---|---|" + ("---|" if turned else "") + "---|"]
        for r in sorted(mine, key=lambda r: -(most(r) or 1e9)):
            far = most(r)
            limit = f"{far:.2f} m" if far else "not known"
            if (r["layer"], r["item"]) == ("land", "ground"):
                limit += f", and {canon.layer('land')['ground']['may_be_out_west_hill']:.2f} m on the west hill"
            out.append(f"| {title(r)} | {limit} |" + (f" {degrees(r)} |" if turned else "") + f" {word(r)} |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    rows = list(csv.DictReader(open(HERE / "acceptance.csv", encoding="utf8")))
    text = page(rows)
    if len(re.findall(r"^\| [^|]+ \| (?:[\d.]+ m[^|]*|not known) \|", text, re.M)) != len(rows):
        sys.exit("an item is missing from the list")
    (HERE / "limits.md").write_text(text, "utf8")
    print(len(rows), "items written")
