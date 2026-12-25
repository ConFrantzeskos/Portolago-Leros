"""Fill a copy of the page with its pictures.

python pack.py renders out

renders holds keys/<shot>/NN.npz from the walks, stills/<shot>@<time>.npz and views/<site>-<view>.npz, all written by pipeline/vision.
out becomes the folder to upload. Pictures that exist already are kept unless their render is newer.
"""

import json
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "pipeline" / "vision")]
import moves
import reel
from develop import develop, meter
from pictures import ALIVE, FILM, STORY, WALKS, called

# Parts of a picture to keep, as shares of its width and height: left, top, right, bottom.
CROP = {}


def save(im, folder, name):
    if name in CROP:
        w, h = im.size
        a, b, c, d = CROP[name]
        im = im.crop((round(a * w), round(b * h), round(c * w), round(d * h)))
    for width, end, quality in ((2880, "", 90), (1600, "-1600", 88), (800, "-800", 86)):
        size = (width, round(width * im.height / im.width))
        small = im if width >= im.width else im.resize(size, Image.LANCZOS)
        small.save(folder / f"{name}{end}.jpg", quality=quality, subsampling=0 if width > 800 else 2, optimize=True, progressive=True)
    print("PICTURE", name, flush=True)


def fresh(source, target):
    return source.exists() and (not target.exists() or target.stat().st_mtime < source.stat().st_mtime)


def picture(path, note, t=0.0):
    """A finished still, developed as its shot or view asks. Some shots brighten or darken as they go."""
    a, trim = np.load(path)["rgb"].astype(np.float32), note.get("trim") or 0
    if isinstance(trim, list):
        trim = trim[0] + (trim[1] - trim[0]) * t / note["seconds"]
    stops = meter(a) + trim
    return Image.fromarray(develop(a, stops, note.get("warmth", 0.0), colour=note.get("colour", 0.95)))


def moment(clip, t):
    """One frame of a finished clip."""
    film = cv2.VideoCapture(str(clip))
    film.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, a = film.read()
    return Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)) if ok else None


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
    views = [(called(p.stem), p) for p in sorted((renders / "views").glob("*.npz"))]
    for name, (shot, t) in (STORY | FILM | WALKS).items():
        if isinstance(t, str):
            views.append((name, renders / "views" / f"{shot}-{t}.npz"))
            continue
        clip = renders / "keys/clips" / f"{shot}.mp4"
        if shot in ALIVE:
            if fresh(clip, stills / f"{name}.jpg"):
                save(moment(clip, t), stills, name)
            continue
        p = renders / "stills" / f"{shot}@{t}.npz"
        if p.exists():
            if fresh(p, stills / f"{name}.jpg"):
                save(picture(p, json.loads(shots.read_text())[shot], t), stills, name)
        elif fresh(renders / "keys" / shot / "keys.json", stills / f"{name}.jpg"):
            # No still of its own yet: take the frame from the finished walk.
            s = reel.load(shots, renders / "keys", shot)
            a, b = reel.expose(renders / "keys", s)
            save(Image.fromarray(develop(reel.rebuild(renders / "keys", s, t, 1920), a + (b - a) * t / s["seconds"], s.get("warmth", 0.0), colour=s.get("colour", 0.95))), stills, name)
    for name, p in views:
        note = p.with_suffix(".json")
        if note.exists() and fresh(p, stills / f"{name}.jpg"):
            save(picture(p, json.loads(note.read_text())), stills, name)
    page = json.loads((HERE / "places.json").read_text())
    have = {p.stem for p in stills.glob("*.jpg")}
    for x in page["places"]:
        found = [s["view"] for s in x["stills"] if f"{x['key']}-{s['view']}" in have]
        print(f"{x['key']:10s} {len(found)} pictures", " ".join(found))
    listed = {f"{x['key']}-{s['view']}" for x in page["places"] for s in x["stills"]} | set(STORY)
    print("STORY WITHOUT", " ".join(n for n in STORY if n not in have))
    print("NOT ON THE PAGE", sorted(n for n in have if not n.endswith(("-800", "-1600")) and n not in listed))


if __name__ == "__main__":
    main()
