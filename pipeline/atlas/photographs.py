"""Refresh the inline photo index, map and housing comparisons on drawings.html."""

from pathlib import Path
from html import escape
import csv
import json
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from align import sites, shapes, coordinates, ROOT, DATA

DOCS = ROOT / "docs"
PAGE = DOCS / "drawings.html"
SHIFTS = {
    "01": (-44, -25),
    "02": (32, -22),
    "03": (-55, 11),
    "04": (-58, -6),
    "11": (28, -44),
    "12": (-38, -28),
    "13": (-40, 13),
    "H": (34, -7),
    "P": (0, -45),
    "X4": (50, 12),
    "22W": (-39, 21),
    "T": (37, -24),
    "D3": (40, -20),
    "05": (46, -36),
    "06": (47, -9),
    "07": (47, 20),
    "09": (-49, -14),
    "16": (-42, -27),
    "17": (32, 43),
    "18": (30, 40),
    "19": (-42, -11),
    "21": (26, 40),
    "23": (-27, 45),
    "24": (-44, 16),
}


def point(x, y):
    # Same grid and north-up origin as atlas-map.svg.
    return round(x - 2048, 1), round(-3518 - y, 1)


def overlay():
    with (DOCS / "photographs.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    lost = {s["key"]: s for s in sites()}
    subset = {r["key"]: r for r in reversed(rows)}
    views = json.loads((DATA / "views.json").read_text())
    raw = (DOCS / "atlas-map.svg").read_text()
    base = raw[
        raw.index('<rect width="1080"') : raw.index(
            '<g font-family="Helvetica Neue,Arial,sans-serif" text-anchor="middle">'
        )
    ]
    assert base.count("data-ms=") == 329
    land, footprints = base.split('<g stroke-linejoin="round">')
    footprints = re.sub(r'fill="#[0-9a-f]{6}"', 'fill="#a2b3aa"', footprints)
    mapdata = [
        '<svg id="shore" viewBox="242 32 750 578" xmlns="http://www.w3.org/2000/svg" role="group" aria-label="Photographs of Lakki, north up">',
        land,
        '<g id="today" stroke-linejoin="round">',
        footprints,
        '<g id="former">',
    ]
    for k, s in lost.items():
        x, y = point(*s["xy"])
        mapdata.append(f'<circle cx="{x}" cy="{y}" r="{s["radius_m"]}"/>')
        pts = " ".join("%s,%s" % point(*p) for p in shapes(s))
        if pts:
            mapdata.append(f'<polygon points="{pts}"/>')
    mapdata.append('</g><g id="residuals">')
    table = []
    for r in json.loads((DATA / "alignment.json").read_text())["later"]["housing"]:
        k = r["plate"]
        label = r["plan_label"]
        x, y = point(*r["reading"])
        a, b = point(*r["model"])
        d = f"{r['offset_m']:.2f} m"
        mapdata.append(
            f'<g><title>Plate {k} · label {label} · {d}</title><path d="M{x},{y}L{a},{b}"/><circle cx="{x}" cy="{y}" r="4"/><rect x="{a - 2.5:.1f}" y="{b - 2.5:.1f}" width="5" height="5"/></g>'
        )
        who = "Officers" if int(k) <= 4 else ("NCOs" if int(k) <= 10 else "Workers")
        table.append(
            f'<tr><th scope="row"><a href="buildings.html#plate-{k}">{k} · {who}</a></th><td>{label}</td><td>{d}</td></tr>'
        )
    mapdata.append("""</g>
<g fill="#173334" font-family="Georgia,serif" font-size="23">
<text x="633" y="531" font-style="italic" letter-spacing="3">Lakki Bay</text>
<path d="M279,87l-8,24 8,-6 8,6Z"/><text x="270" y="79">N</text>
<path d="M830,579h100v5H830Z" fill="white" stroke="#173334"/><path d="M830,579h50v5h-50Z"/>
<text x="853" y="570" font-family="Arial,sans-serif" font-size="16">100 m</text></g>""")
    options, cards = [], []
    assert subset.keys() == SHIFTS.keys()
    for k in sorted(subset, key=lambda k: (k not in lost, k)):
        record = subset[k]
        name = escape(record["subject"])
        if k in lost:
            xy = lost[k]["xy"]
        elif k == "P":
            xy = [2763, -3826]
        elif k == "H":
            xy = [2726, -3745]
        else:
            xy = [round(sum(t) / 2) for t in list(zip(*views[k]["bounds"]))[:2]]
        x, y = point(*xy)
        u, v = SHIFTS[k]
        dot = "past" if k in lost else "present"
        mapdata.append(f'''<g id="photo-{k}" class="photo-pin {dot}" data-pin="{k}" role="button" aria-label="{k} · {name}" tabindex="0" transform="translate({x} {y})">
<path d="M0,0L{u},{v}"/><circle r="3.7"/><circle class="face" cx="{u}" cy="{v}" r="18"/>
<text x="{u}" y="{v + 5}" text-anchor="middle">{k}</text></g>''')
        options.append(f'<option value="{k}">{k} · {name}</option>')
        link = f"#site-{k}" if k in lost else f"buildings.html#plate-{k}"
        action = "Read the evidence" if k in lost else "Open the model plate"
        if k == "P":
            link, action = "#piperis", "About this shop"
        if k == "H":
            link, action = "#hotel", "About this landmark"
        cards.append(
            f'<section data-panel="{k}"><h3>{name}</h3><a href="{link}">{action}</a><ul>'
        )
        for t in rows:
            if t["key"] != k:
                continue
            assert [int(t["east_m"]), int(t["north_m"])] == xy
            assert all(
                abs(float(t[f]) - n) <= 0.0000051
                for f, n in zip(("subject_lon", "subject_lat"), coordinates(*xy))
            )
            assert t["url"].startswith("https://") and t["source_group"]
            fields = [
                t["panorama_east_m"],
                t["panorama_north_m"],
                t["view_heading_deg"],
            ]
            if any(fields):
                east, north, heading = map(int, fields)
                assert (
                    2048 < east < 3128 and -4240 < north < -3518 and 0 <= heading < 360
                )
                assert (
                    "heading=" + str(heading) in t["url"]
                    and "map_action=pano" in t["url"]
                )
            cards.append(
                '<li data-x="{panorama_east_m}" data-y="{panorama_north_m}" data-angle="{view_heading_deg}"><a href="{url}">{source}</a><small>{date_label} · {view}</small>{observation}</li>'.format(
                    **{a: escape(b) for a, b in t.items()}
                )
            )
        cards.append("</ul></section>")
    mapdata.append('<g id="rays"></g></svg>')
    return {"plan": mapdata, "comparisons": table, "options": options, "cards": cards}


def update(text):
    for name, parts in overlay().items():
        start, end = f"<!-- {name} -->", f"<!-- /{name} -->"
        assert text.count(start) == text.count(end) == 1
        text = (
            text[: text.index(start) + len(start)]
            + "\n"
            + "\n".join(parts)
            + "\n"
            + text[text.index(end) :]
        )
    return text


if __name__ == "__main__":
    src = PAGE.read_text()
    result = update(src)
    if "--check" in sys.argv:
        if src != result:
            raise SystemExit("Refresh drawings.html with photographs.py")
        print("Photo locations, source panels, atlas geometry and housing table agree.")
    else:
        PAGE.write_text(result)
