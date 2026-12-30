"""Which of the town's flags a moving shot can see, so that they fly in it.

A still photograph shows them as dress.py hung them. In a clip a still flag would give the picture away, so there the cloth is left out of the
key pictures and one that moves is laid in afterwards, on the same staff, like the cars and the boats. The staff stays in the town.
"""

import hashlib
import json
import tempfile
from math import degrees
from pathlib import Path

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


def settled(o):
    """Numbers and arrays in the plainest form, so that two runs write the same thing the same way."""
    return json.loads(json.dumps(o, default=lambda q: q.tolist() if hasattr(q, "tolist") else float(q)), parse_float=lambda s: round(float(s), 5))


def mark(o):
    return hashlib.sha1(json.dumps(settled(o), sort_keys=True).encode()).hexdigest()[:10]


def wanted(name, spec, flags):
    """The flags that ever come into a shot's frame large enough to be read as cloth. Each is named after its staff, never after its place in the list."""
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
        clip = f"{name}_flag{mark([round(x, 2), round(y, 2), round(z, 2), round(f['lean'], 2), round(f['turn'], 2)])[:6]}"
        note["hide"].append(i)
        note["cast"].append(dict(clip=clip, air=True, big=big))
        note["flags"][clip] = dict(path=[[x, y]], ground=z, mast=f["pole"], kind=f["kind"], wide=f["wide"], high=f["high"], wind=max(f["wind"], 0.18), seed=f["seed"], lean=f["lean"], skin=f.get("skin", 0.0), turn=f["turn"],
                                   bearing=90 - degrees(f["turn"]), pole=False, frames=round(spec["seconds"] * 24) + 2)
    note["all"] = dict(cast=note["cast"], flags=note["flags"])
    return note


def aside(name, old):
    """Put away everything drawn for a shot with other flags or another camera, so that nothing of it is taken up again. Nothing is deleted:
    each time has a folder of its own, because a shot can go back to flags it has had before."""
    made = [OUT / "keys" / name, OUT / "keys/clips" / f"{name}.mp4", OUT / "layers" / name, *(OUT / "probes").glob(f"{name}.*"), *(OUT / "alive").glob(f"{name}_*.npz"), *(OUT / "stills").glob(f"{name}@*")]
    there, base = [p for p in made if p.exists()], OUT / "set aside"
    if there:
        base.mkdir(parents=True, exist_ok=True)
        root = Path(tempfile.mkdtemp(prefix=f"{name} {old} ", dir=base))
        for p in there:
            to = root / p.relative_to(OUT)
            to.parent.mkdir(parents=True, exist_ok=True)
            p.rename(to)


def find(table, flags):
    """Write down, for every shot, the flags that fly in it. A note from an earlier run holds only if staffs, cloths and camera are all as they were."""
    NOTES.mkdir(parents=True, exist_ok=True)
    for name in shots():
        spec, to = table.get(name), NOTES / f"{name}.json"
        if spec is None:
            continue
        note = settled(wanted(name, spec, flags))
        cloths = lambda q: sorted(json.dumps(f, sort_keys=True) for f in q.get("all", q)["flags"].values())
        note["mark"] = mark([cloths(note), {k: spec[k] for k in ("keys", "matrix", "seconds", "level", "path", "times") if k in spec}])
        if to.exists():
            old = json.loads(to.read_text())
            if old.get("mark") == note["mark"]:
                if old["hide"] != note["hide"]:           # the same flags, in another order
                    to.write_text(json.dumps(old | dict(hide=note["hide"])))
                continue
            if "mark" in old or cloths(settled(old)) != cloths(note):
                aside(name, old.get("mark", "before"))
        to.write_text(json.dumps(note))


def pixels(c, w, h, p):
    """reel.pixel for many points at once."""
    q = p - c[9:12]
    d = -(q @ c[6:9])
    z = np.where(d > 1e-3, d, np.inf)
    return c[12] * w * (q @ c[0:3]) / z + w / 2 - 0.5, h / 2 + c[13] * w - c[12] * w * (q @ c[3:6]) / z - 0.5, d


def hidden(name):
    """The flags whose still cloth must be left out of a shot's key pictures."""
    f = NOTES / f"{name}.json"
    return set(json.loads(f.read_text())["hide"]) if f.exists() else set()


def left(name):
    """The key pictures hold distances: leave out every flag that something stands in front of in all of them, however it blows. True if any is left."""
    f = NOTES / f"{name}.json"
    note = json.loads(f.read_text()) if f.exists() else dict(cast=[])
    every, file = note.get("all", note), OUT / "keys" / name / "keys.json"
    # Every distance picture is named with its size and time, so that one of them made again is noticed whatever its date.
    stamp = 0
    if every["cast"]:
        parts = [file, *(file.parent / f"{k:02d}.npz" for k in range(len(json.loads(file.read_text())["cams"])))]
        stamp = [[p.name, p.stat().st_size, p.stat().st_mtime_ns] for p in parts]
    if every["cast"] and note.get("struck") != stamp:
        import flag

        keys, points = json.loads(file.read_text()), {}
        for c in every["cast"]:
            q = every["flags"][c["clip"]]
            p = flag.flag(**q)["p0"][:: max(1, q["frames"] // 24)]
            # All the room the cloth sweeps through, and a little more: a flag is left out only when none of it could ever show.
            a, b = p.reshape(-1, 3).min(0) - 0.05, p.reshape(-1, 3).max(0) + 0.05
            box = np.stack(np.meshgrid(*(np.linspace(a[k], b[k], 9) for k in range(3))), -1).reshape(-1, 3)
            points[c["clip"]] = np.concatenate([p[:, ::5].reshape(-1, 3), box])
        seen = set()
        for k, c in enumerate(keys["cams"]):
            with np.load(OUT / "keys" / name / f"{k:02d}.npz") as q:
                z = q["z"].astype(np.float32)
            h, w = z.shape
            for clip, p in points.items():
                if clip in seen:
                    continue
                u, v, d = pixels(np.array(c, float), w, h, p)
                on = (d > 0.05) & (u >= 0) & (u < w) & (v >= 0) & (v < h)
                if (z[v[on].astype(int), u[on].astype(int)] > d[on] * 0.99 - 0.05).any():
                    seen.add(clip)
        note["cast"], note["struck"] = [c for c in every["cast"] if c["clip"] in seen], stamp
        note["flags"] = {c: j for c, j in every["flags"].items() if c in seen}
        f.write_text(json.dumps(note))
    return bool(note["cast"])
