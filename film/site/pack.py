"""Fill a copy of the page with its pictures.

python pack.py renders out    makes the pictures and brings the page up to date
python pack.py out            brings the page and its list of files up to date, after films or pictures were added by hand

renders holds keys/<shot>/NN.npz from the walks, stills/<shot>@<time>.npz and views/<site>-<view>.npz, all written by pipeline/vision.
out becomes the folder to upload. It holds the page, what PAGE names, media/ and media/files.js, the list of finished pictures and films
that the page goes by. Pictures that exist already are kept unless their render is newer or one of their sizes is missing.
"""

import json
import re
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "pipeline" / "vision")]
import reel
from develop import develop, meter
from pictures import ALIVE, FILM, STORY, WALKS, called

# What goes to the server besides media/.
PAGE = ("index.html", "style.css", "site.js", "places.json", "fonts/*", "captions/*.vtt", "archive/*.jpg", "archive/list.csv", "island/*.jpg")
FAILED = []
SIZES = ((2880, "", 90), (1600, "-1600", 88), (800, "-800", 86))

# Parts of a picture to keep, as shares of its width and height: left, top, right, bottom.
CROP = {}


def save(im, folder, name):
    if name in CROP:
        w, h = im.size
        a, b, c, d = CROP[name]
        im = im.crop((round(a * w), round(b * h), round(c * w), round(d * h)))
    for width, end, quality in SIZES:
        size = (width, round(width * im.height / im.width))
        small = im if width >= im.width else im.resize(size, Image.LANCZOS)
        small.save(folder / f"{name}{end}.jpg", quality=quality, subsampling=0 if width > 800 else 2, optimize=True, progressive=True)
    print("PICTURE", name, flush=True)


def fresh(source, folder, name):
    """The picture has to be made: its render is there, and one of its sizes is missing or older."""
    if not source.exists():
        return False
    made = [folder / f"{name}{end}.jpg" for _, end, _ in SIZES]
    return any(not p.exists() for p in made) or min(p.stat().st_mtime for p in made) < source.stat().st_mtime


def listed(out):
    """Write media/files.js: the widths of every picture, the widest last, and the length of every film in seconds."""
    media, pictures, films = out / "media", {}, {}
    for p in sorted(media.rglob("*.jpg")):
        if p.stem.endswith(("-800", "-1600")) and p.with_name(re.sub(r"-(800|1600)$", "", p.stem) + ".jpg").exists():
            continue
        with Image.open(p) as im:
            width = im.width
        smaller = [w for w in (800, 1600) if w < width and p.with_name(f"{p.stem}-{w}.jpg").exists()]
        pictures[p.relative_to(media).with_suffix("").as_posix()] = [*smaller, width]
    for p in sorted(media.rglob("*.mp4")):
        film = cv2.VideoCapture(str(p))
        films[p.relative_to(media).with_suffix("").as_posix()] = round(film.get(cv2.CAP_PROP_FRAME_COUNT) / (film.get(cv2.CAP_PROP_FPS) or 24))
    media.mkdir(parents=True, exist_ok=True)
    (media / "files.js").write_text("window.portolagoFiles = " + json.dumps({"pictures": pictures, "films": films}, separators=(",", ":")) + "\n")
    print(len(pictures), "PICTURES AND", len(films), "FILMS LISTED")
    return pictures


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
    try:
        film.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, a = film.read()
    finally:
        film.release()
    if not ok:
        raise ValueError(f"no frame at {t} s in {clip}")
    return Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB))


def attempt(name, make, folder):
    """Make one picture. One that cannot be made is named, and the rest go on."""
    try:
        save(make(), folder, name)
    except Exception as e:
        print("FAILED", name, repr(e), flush=True)
        FAILED.append(name)


def main():
    *renders, out = [Path(a).resolve() for a in sys.argv[1:]]
    for p in {p for name in PAGE for p in HERE.glob(name)}:
        q = out / p.relative_to(HERE)
        q.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, q)
    if renders:
        develop_all(renders[0], out)
    have = {n.removeprefix("stills/") for n in listed(out) if n.startswith("stills/")}
    places = json.loads((HERE / "places.json").read_text())["places"]
    for x in places:
        found = [s["view"] for s in x["stills"] if f"{x['key']}-{s['view']}" in have]
        print(f"{x['key']:10s} {len(found)} pictures", " ".join(found))
    known = {f"{x['key']}-{s['view']}" for x in places for s in x["stills"]} | set(STORY)
    print("STORY WITHOUT", " ".join(n for n in STORY if n not in have))
    print("NOT ON THE PAGE", sorted(have - known))
    if FAILED:
        sys.exit(f"{len(FAILED)} FAILED: {' '.join(FAILED)}")


def develop_all(renders, out):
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
            if fresh(clip, stills, name):
                attempt(name, lambda: moment(clip, t), stills)
            continue
        p = renders / "stills" / f"{shot}@{t}.npz"
        if p.exists():
            if fresh(p, stills, name):
                attempt(name, lambda: picture(p, json.loads(shots.read_text())[shot], t), stills)
        elif fresh(renders / "keys" / shot / "keys.json", stills, name):
            # No still of its own yet: take the frame from the finished walk.
            def walk():
                s = reel.load(shots, renders / "keys", shot)
                a, b = reel.expose(renders / "keys", s)
                return Image.fromarray(develop(reel.rebuild(renders / "keys", s, t, 1920), a + (b - a) * t / s["seconds"], s.get("warmth", 0.0), colour=s.get("colour", 0.95)))
            attempt(name, walk, stills)
    for name, p in views:
        note = p.with_suffix(".json")
        if note.exists() and fresh(p, stills, name):
            attempt(name, lambda: picture(p, json.loads(note.read_text())), stills)


if __name__ == "__main__":
    main()
