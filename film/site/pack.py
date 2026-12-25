"""Fill a copy of the page with its pictures.

python pack.py renders out

renders holds keys/<shot>/NN.npz from the film and views/<site>-<view>.npz, both written by pipeline/vision.
out becomes the folder to upload. Pictures that exist already are kept unless their render is newer.
"""

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "pipeline" / "vision"))
import moves
import reel
from develop import develop, meter

# Film shot, time in seconds, and the picture on the page that it becomes.
FILM = {
    "customs-corner": ("film-07", 1.0), "villas-a-front": ("film-08", 2.5), "palazzine-3-stair": ("film-09", 3.0),
    "regina-front": ("film-11", 3.5), "querini-canopy": ("film-12", 4.0), "market-tower": ("film-13", 3.5), "market-court": ("film-14", 5.0),
    "hotel-portico": ("film-15", 0.5), "cinema-hall": ("film-16", 1.0), "school-court": ("film-17", 1.0), "palazzine-3-passage": ("film-18", 1.0),
    "workers-2-kitchen": ("film-19", 1.0), "market-clock": ("film-21", 4.0), "townhall-sea": ("film-22", 0.5), "workers-a-door": ("film-23", 1.0),
    "church-quarter": ("film-24", 1.0), "church-bells": ("film-25", 5.0), "barracks-along": ("film-26", 0.5), "barracks-dormitory": ("film-27", 4.0),
    "gonia-flank": ("film-28", 5.0), "barracks-corridor": ("film-29", 1.0), "ginnasio-prow": ("film-30", 0.5), "airmen-command": ("film-31", 2.5),
    "club-evening": ("film-32", 4.0), "school-dusk": ("film-33", 10.0), "hotel-dusk": ("film-34", 4.0), "market-arches": ("film-35", 4.0), "cinema-front": ("film-36", 2.5),
}
# The same from the walks round each building.
WALKS = {
    "market-square": ("market-1-tower", 0.0), "market-shops": ("market-1-tower", 9.0), "market-ring": ("market-3-ring", 5.0),
    "cinema-corner": ("cinema-1-approach", 3.0), "cinema-steps": ("cinema-2-steps", 2.0), "cinema-portico": ("cinema-3-portico", 3.0), "cinema-foyer": ("cinema-4-foyer", 2.0),
    "hotel-square": ("hotel-1-square", 5.0), "hotel-lobby": ("hotel-6-lobby", 2.0), "hotel-salone": ("hotel-4-salone", 2.0), "hotel-restaurant": ("hotel-5-restaurant", 2.0),
    "school-street": ("school-1-street", 3.0), "school-portico": ("school-2-portico", 2.0), "school-fan": ("school-3-fan", 3.0), "school-hall": ("school-6-hall", 2.0), "school-ring": ("school-4-ring", 2.0), "school-row": ("school-5-row", 3.0),
    "townhall-piazza": ("townhall-1-piazza", 3.0), "townhall-portico": ("townhall-2-portico", 3.0), "townhall-front": ("townhall-3-wing", 3.0), "townhall-court": ("townhall-5-court", 3.0),
    "church-front": ("church-1-approach", 3.0), "church-entrance": ("church-4-door", 3.0), "church-nave": ("church-5-nave", 3.0),
    "customs-avenue": ("customs-1-approach", 3.0), "customs-entrance": ("customs-3-entrance", 3.0), "customs-sea": ("customs-2-sea-front", 3.0), "customs-hall": ("customs-5-hall", 3.0),
    "barracks-front": ("barracks-1-quay", 3.0), "barracks-door": ("barracks-2-door", 5.0),
    "hospital-front": ("hospital-1-approach", 3.0), "hospital-entrance": ("hospital-2-doors", 3.0), "hospital-stair": ("hospital-3-stair", 2.0), "hospital-court": ("hospital-4-court", 3.0),
    "regina-corner": ("regina-1-approach", 3.0), "regina-portal": ("regina-2-portal", 5.0), "regina-curve": ("regina-3-curve", 3.0),
    "gonia-gate": ("store-1-gate", 3.0), "gonia-mansion": ("casarossa-1-front", 4.0), "gonia-porch": ("casarossa-2-porch", 3.0), "gonia-customs": ("gonia-1-customs", 3.0), "gonia-nave": ("store-2-inside", 2.0), "gonia-ice": ("iceworks-1", 3.0), "gonia-tower": ("mattantou-1", 3.0),
    "villas-a-corner": ("villa-03-street", 3.0), "villas-a-living": ("villa-03-living", 2.0), "villas-a1-corner": ("villa-01-corner", 3.0), "villas-b-front": ("villa-02-street", 3.0), "villas-b1-door": ("villa-04-street", 5.0),
    "palazzine-12-front": ("palazzina-05-walk", 3.0), "palazzine-3-bay": ("palazzina-06-bay", 3.0), "palazzine-1-curve": ("palazzina-09-curve", 3.0), "palazzine-13-ribbon": ("palazzina-10-ribbon", 3.0),
    "workers-a-front": ("workers-15-sea", 3.0), "workers-2-front": ("workers-13-walk", 3.0), "workers-1-stair": ("workers-11-walk", 5.0), "workers-a2-porch": ("workers-12-porch", 3.0), "club-corner": ("club-1-landing", 3.0), "club-doors": ("club-2-doors", 3.0),
    "ginnasio-front": ("ginnasio-2-long-side", 3.0), "airmen-front": ("airmen-2-officers", 3.0), "balilla-front": ("balilla-1-arches", 3.0),
    "querini-street": ("querini-1-street", 3.0), "querini-row": ("querini-2-under-the-canopy", 3.0), "querini-sea": ("querini-3-sea-front", 3.0), "querini-round": ("querini-4-round-corner", 3.0),
}
NAMES = {"balilla-facade": "balilla-front"}
GROUP = {"villa": "villas", "palazzina": "palazzine", "workers": "workers", "warehouse": "gonia", "gonia": "gonia", "casarossa": "gonia", "iceworks": "gonia", "mattantou": "gonia"}


# Parts of a picture to keep, as shares of its width and height: left, top, right, bottom.
CROP = {}


def save(im, folder, name):
    if name in CROP:
        w, h = im.size
        a, b, c, d = CROP[name]
        im = im.crop((round(a * w), round(b * h), round(c * w), round(d * h)))
    im.save(folder / f"{name}.jpg", quality=92, subsampling=0, optimize=True, progressive=True)
    im.resize((800, 450), Image.LANCZOS).save(folder / f"{name}-800.jpg", quality=86, optimize=True, progressive=True)
    print("PICTURE", name, flush=True)


def fresh(source, target):
    return source.exists() and (not target.exists() or target.stat().st_mtime < source.stat().st_mtime)


def main():
    renders, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    for p in HERE.rglob("*"):
        q = out / p.relative_to(HERE)
        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".py" and p.name != "README.md":
            q.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, q)
    stills = out / "media" / "stills"
    stills.mkdir(parents=True, exist_ok=True)
    shots = renders / "shots.json"
    for name, (shot, t) in {**FILM, **WALKS}.items():
        if fresh(renders / "keys" / shot / "keys.json", stills / f"{name}.jpg"):
            s = reel.load(shots, renders / "keys", shot)
            a, b = reel.expose(renders / "keys", s)
            save(Image.fromarray(develop(reel.rebuild(renders / "keys", s, t, 1920), a + (b - a) * t / s["seconds"], s.get("warmth", 0.0))), stills, name)
    for p in sorted((renders / "views").glob("*.npz")):
        note = p.with_suffix(".json")
        site = next(k for k in GROUP if p.stem.startswith(k)) if any(p.stem.startswith(k) for k in GROUP) else None
        if site:
            head, view = p.stem.split("-", 2)[0], p.stem.split("-", 2)[2]
            name = NAMES.get(f"{GROUP[head]}-{view}", f"{GROUP[head]}-{view}")
        else:
            name = NAMES.get(p.stem, p.stem)
        if note.exists() and fresh(p, stills / f"{name}.jpg"):
            a = np.load(p)["rgb"].astype(np.float32)
            trim = json.loads(note.read_text())["trim"]
            save(Image.fromarray(develop(a, meter(a) + (trim if isinstance(trim, (int, float)) else 0))), stills, name)
    page = json.loads((HERE / "places.json").read_text())
    have = {p.stem for p in stills.glob("*.jpg")}
    for x in page["places"]:
        found = [s["view"] for s in x["stills"] if f"{x['key']}-{s['view']}" in have]
        print(f"{x['key']:10s} {len(found)} pictures", " ".join(found))
    listed = {f"{x['key']}-{s['view']}" for x in page["places"] for s in x["stills"]}
    print("NOT ON THE PAGE", sorted(n for n in have if not n.endswith("-800") and n not in listed))


if __name__ == "__main__":
    main()
