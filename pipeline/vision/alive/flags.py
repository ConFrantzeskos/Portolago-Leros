"""Which of the town's flags a moving shot can see, so that they fly in it.

A still photograph shows them as dress.py hung them. In a clip a still flag would give the picture away, so there the cloth is left out of the
key pictures and one that moves is laid in afterwards, on the same staff, like the cars and the boats. The staff stays in the town.
"""

import json
from math import degrees

import numpy as np

from place import OUT  # first: it says where the others are
import dress
import lago
import moves
import reel

SMALL = 10          # a cloth never this many pixels wide, in a picture 1920 wide, is left as it is
NOTES = OUT / "alive" / "scenes"


def shots():
    """Every moving shot in which the town keeps the holiday."""
    return [n for names in moves.WALKS.values() for n in names] + [s["shot"] for s in lago.FILM if s["shot"] not in dress.LATER.split()]


def find(table, flags):
    """Write down, for every shot, the flags that ever come into its frame large enough to be read as cloth."""
    NOTES.mkdir(parents=True, exist_ok=True)
    for name in shots():
        spec, to = table.get(name), NOTES / f"{name}.json"
        if spec is None or to.exists():
            continue
        note = dict(cast=[], flags={}, hide=[])
        for i, f in enumerate(flags):
            x, y, z = f["at"]
            middle, big = np.array([x, y, z + f["pole"] * (0.45 if f["lean"] else 0.75)]), 0.0
            for t in np.linspace(0, spec["seconds"], 25):
                c = np.array(reel.camera(spec, t), float)
                u, v, d = reel.pixel(c, 1920, 1080, *middle)
                wide = c[12] * 1920 * f["wide"] / max(d, 0.3)
                if d > 0.3 and -2.4 * wide < u < 1920 + 2.4 * wide and -2.4 * wide < v < 1080 + 2.4 * wide:
                    big = max(big, wide)
            if big < SMALL:
                continue
            clip = f"{name}_flag{i:02d}"
            note["hide"].append(i)
            note["cast"].append(dict(clip=clip, air=True, big=big))
            note["flags"][clip] = dict(path=[[x, y]], ground=z, mast=f["pole"], kind=f["kind"], wide=f["wide"], high=f["high"], wind=max(f["wind"], 0.18), seed=f["seed"], lean=f["lean"], skin=f.get("skin", 0.0), turn=f["turn"],
                                       bearing=90 - degrees(f["turn"]), pole=False, frames=round(spec["seconds"] * 24) + 2)
        to.write_text(json.dumps(note))


def hidden(name):
    """The flags whose still cloth must be left out of a shot's key pictures."""
    f = NOTES / f"{name}.json"
    return set(json.loads(f.read_text())["hide"]) if f.exists() else set()


def left(name):
    """The key pictures hold distances: strike out every flag that something stands in front of in all of them. True if any is left."""
    f = NOTES / f"{name}.json"
    note = json.loads(f.read_text()) if f.exists() else dict(cast=[])
    if note["cast"] and not note.get("struck"):
        import flag

        keys = json.loads((OUT / "keys" / name / "keys.json").read_text())
        points = {c["clip"]: flag.flag(**{**note["flags"][c["clip"]], "frames": 1})["p0"][0][::23] for c in note["cast"]}
        seen = set()
        for k, c in enumerate(keys["cams"]):
            with np.load(OUT / "keys" / name / f"{k:02d}.npz") as q:
                z = q["z"]
            h, w = z.shape
            for clip, p in points.items():
                for x, y, e in p:
                    u, v, d = reel.pixel(np.array(c, float), w, h, float(x), float(y), float(e))
                    if d > 0 and 0 <= u < w and 0 <= v < h and z[int(v), int(u)] > d - 0.05 - 0.01 * d:
                        seen.add(clip)
                        break
        note["cast"], note["struck"] = [c for c in note["cast"] if c["clip"] in seen], True
        note["flags"] = {c: j for c, j in note["flags"].items() if c in seen}
        f.write_text(json.dumps(note))
    return bool(note["cast"])
