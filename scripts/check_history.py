"""Check the drawing models, registrations and lost-site exports offline.

Run with Python 3.10+. Python 3.14 can also inspect the compressed Blender
blocks. Reopen all three files in Blender for camera, mesh and placement checks
as described in pipeline/atlas/README.md.
"""

import math
import struct
import sys
from collections import Counter
from pathlib import Path

from check_atlas import area_vector, read, require, vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline/atlas"))
import align
import balilla
import forms
import ginnasio
import lepida
import temenia
import door
import merikia
import rossetti
import mirror
import scuola
import poseidonio
import terrazzo

ROOT, DATA = align.ROOT, align.DATA


def check_alignment():
    controls = read(DATA / "controls.json")
    report = read(DATA / "alignment.json")
    require(report == align.compare(), "Rebuild alignment.json with align.py")
    for key in ("aerial", "plan", "later"):
        rows = controls[key]["controls"]
        roles = Counter(row["role"] for row in rows)
        count = 7 if key == "aerial" else 8
        require(
            roles == {"fit": count, "check": 9 - count}
            and len({r["label"] for r in rows}) == len(rows)
            and len({tuple(r["pixel"]) for r in rows}) == len(rows)
            and len({tuple(r["xy"]) for r in rows}) == len(rows),
            f"Missing, repeated or mislabelled control in {key}",
        )
        # The reported RMSE should exclude checks. Individual errors and
        # the combined figure were rounded independently to centimetres.
        fit = [report[key]["errors_m"][r["label"]] for r in rows if r["role"] == "fit"]
        rmse = math.sqrt(sum(x * x for x in fit) / count)
        require(
            abs(rmse - report[key]["fit_rmse_m"]) <= 0.011
            and vector(report[key]["leave_one_fit_out_m"], count),
            f"Residuals for {key}",
        )
    later = controls["later"]
    homes = report["later"]["housing"]
    require(
        len(later["housing"]) == len(set(later["labels"])) == len(later["labels"]) == 15
        and [h["plate"] for h in homes] == [f"{i:02}" for i in range(1, 16)],
        "Expected one comparison per housing plate, 01–15",
    )
    # Look up observations by name so changing JSON key order cannot
    # silently substitute another landmark in a regenerated comparison.
    a = report["aerial"]["observations"]
    p = report["plan"]["observations"]
    require(
        report["comparison"]
        == {
            "D3_centre_difference_m": round(
                math.dist(a["Casa approximate ground centre"], p["Casa symbol 59"]), 2
            ),
            "D3_rear_chord_m": round(
                math.dist(a["Casa southern rear foot"], a["Casa northern rear foot"]), 2
            ),
            "municipio_end_difference_m": round(
                math.dist(a["Municipio waterfront end"], p["Municipio south edge"]), 2
            ),
        },
        "Check the landmark pairs in align.compare",
    )
    print("Three fits, four check points and 15 housing comparisons reproduced")
    return {
        "D3": [a["Casa approximate ground centre"], p["Casa symbol 59"]],
        "22W": [a["Municipio waterfront end"], p["Municipio south edge"]],
    }


def check_sites(observations):
    data = read(DATA / "lost-sites.geojson")
    require(data == align.geo(), "Rebuild lost-sites.geojson with align.py")
    sites = {s["key"]: s for s in align.sites()}
    require(
        len(data["features"]) == 4 and set(sites) == {"D3", "X4", "22W", "T"},
        "Expected four lost sites",
    )
    for feature in data["features"]:
        key = feature["id"]
        site = sites[key]
        props, geom = feature["properties"], feature["geometry"]
        anchor, radius = site["xy"], site["radius_m"]
        require(
            props["status"] == "hypothesis"
            and props["evidence"].strip()
            and geom["type"] == "Point"
            and radius > 0
            and math.dist(align.utm(*geom["coordinates"]), anchor) < 0.01,
            f"Status, geometry or projection for {key}",
        )
        ring = align.shapes(site)
        if key == "T":
            require(not ring and site["scale"] is None, "TEMI is a search area only")
            continue
        require(
            len(ring) >= 3
            and site["scale"] > 0
            and all(
                math.dist(anchor, pt) <= radius
                for pt in ring + observations.get(key, [])
            ),
            f"Proposed outline or observation outside the search area at {key}",
        )
    print("Four hypothesis points and three indicative outlines checked")


def check_drawings():
    views = read(DATA / "drawings.json")
    builders = {
        "D1": ginnasio.school,
        "D3": balilla.build,
        "D4": lepida.officers,
        "D5": lepida.command,
        "D6": temenia.gate,
        "D7": temenia.chapel,
        "D8": ginnasio.balcony,
    }
    return check_plates(views, builders, {"D2": "D1", "D9": "D3"})


def check_field():
    builders = {
        "F1": door.build,
        "F2": rossetti.build,
        "F3": merikia.build,
        "F4": mirror.build,
        "F5": scuola.build,
        "F6": poseidonio.build,
        "F7": terrazzo.gallery,
        "F8": terrazzo.inlays,
    }
    return check_plates(read(DATA / "field.json"), builders, {})


def check_plates(views, builders, repeat):
    require(set(views) == set(builders) | set(repeat), "Study or view missing")
    seen = set()
    for key, view in views.items():
        ref = repeat.get(key, key)
        require(
            view["frame"] == 1 + (int(key[1:]) - 1) * 96
            and 0.035 < view["margin"] < 0.5
            and view["study"].startswith(ref + "  ")
            and all(view[k] == views[ref][k] for k in ("study", "parts", "size")),
            f"Camera or shared study mismatch for {key}",
        )
        plate = (ROOT / "docs" / f"study-{key}.jpg").read_bytes()
        require(
            plate.startswith(b"\xff\xd8\xff")
            and plate.endswith(b"\xff\xd9")
            and len(plate) > 1024
            and plate not in seen,
            f"Invalid or repeated plate {key}",
        )
        seen.add(plate)
    total = 0
    for key, build in builders.items():
        forms.parts.clear()
        build()
        points = []
        for (name, material), (vs, fs) in forms.parts.items():
            where = f"{key} / {name}"
            require(
                name and material and vs and fs and all(vector(v, 3) for v in vs),
                f"Invalid part {where}",
            )
            points.extend(vs)
            for face in fs:
                require(
                    len(face) >= 3 and all(0 <= i < len(vs) for i in face),
                    f"Invalid indices in {where}",
                )
                poly = [tuple(vs[i]) for i in face]
                require(
                    len(set(poly)) == len(poly)
                    and math.hypot(*area_vector(poly)) > 1e-10,
                    f"Collapsed polygon in {where}",
                )
        # Blender stores vertices in single precision at display-strip offsets.
        size = [max(axis) - min(axis) for axis in zip(*points)]
        require(
            len(forms.parts) == views[key]["parts"]
            and abs(min(p[2] for p in points)) < 0.01
            and math.dist(size, views[key]["size"]) < 0.001,
            f"Rebuilt geometry differs from the report for {key}",
        )
        total += len(forms.parts)
    print(
        f"{len(builders)} studies regenerated, {total} parts and {len(views)} plates checked"
    )
    return total


def check_scene(name, cameras, parts=None):
    path = ROOT / "blender" / f"Portolago_{name}.blend"
    with path.open("rb") as raw:
        header = raw.read(12)
    compressed = header.startswith(b"\x28\xb5\x2f\xfd")
    require(
        path.stat().st_size > 1024 and (compressed or header.startswith(b"BLENDER")),
        f"Missing scene or invalid header in {path.name}",
    )
    if compressed:
        try:
            from compression import zstd
        except ImportError:
            print(f"{path.name} header checked. Use Python 3.14+ for block checks.")
            return
        stream = zstd.open(path, "rb")
    else:
        stream = path.open("rb")
    # Blender 4.5, 64-bit pointers, little-endian 24-byte block headers.
    counts = Counter()
    with stream:
        require(
            stream.read(12) == b"BLENDER-v405", f"Check Blender version in {path.name}"
        )
        while True:
            code, size = struct.unpack("<4sI16x", stream.read(24))
            require(
                size < 128 * 1024**2 and len(stream.read(size)) == size, "Invalid block"
            )
            counts[code.rstrip(b"\0")] += 1
            if code == b"ENDB":
                require(not stream.read(1), "Unexpected bytes after ENDB")
                break
    require(
        counts[b"CA"] == cameras
        and counts[b"SC"] == counts[b"DNA1"] == 1
        and not counts[b"LI"]
        and not counts[b"TX"]
        and counts[b"ME"] > 0
        and (parts is None or counts[b"ME"] == parts),
        f"Unexpected scene contents in {path.name}",
    )
    print(f"{path.name} contains {counts[b'ME']} meshes and {cameras} cameras")


if __name__ == "__main__":
    try:
        check_sites(check_alignment())
        check_scene("Drawings", 9, check_drawings())
        check_scene("Lost_Sites", 5)
        check_scene("Field", 8, check_field())
    except (OSError, EOFError, KeyError, TypeError, ValueError, struct.error) as exc:
        raise SystemExit(f"History check failed: {exc}")
