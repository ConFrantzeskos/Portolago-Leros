"""Fill a copy of the page with its pictures.

python pack.py renders out    makes the pictures and brings the page up to date
python pack.py out            brings the page and its list of files up to date, after films or pictures were added by hand

renders holds keys/<shot>/NN.npz from the walks, stills/<shot>@<time>.npz and views/<site>-<view>.npz, all written by pipeline/vision.
out becomes the folder to upload. It holds the page, what PAGE names, media/ and media/files.js, the list of finished pictures and films
that the page goes by. A picture that exists already is kept if it was made from the same render with the same settings and all of its
sizes can still be read. What each was made from is written down in out.pack.json, beside the folder and not in it.

Renders older than SINCE in pictures.py show a town that has been corrected since. They are passed over, and pictures and films already made from
them them are moved to out.older, beside the folder. So is a picture that somebody has sent back (looks.py), until it is drawn again.
"""

import json
import os
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "pipeline" / "vision")]
import lightcheck
import reel
from develop import develop, meter, room
from looks import everybody, sent_back
from pictures import ALIVE, COMPARE, FILM, SINCE, STORY, WALKS, called, drawn, first

# What goes to the server besides media/.
PAGE = ("index.html", "index.??.html", "style.css", "site.js", "places.json", "town.html", "library.html", "everything.html", "grow.css", "town.js", "library.js", "everything.js", "data/*.js", "fonts/*", "captions/*.vtt", "archive/*.jpg", "archive/list.csv", "island/*.jpg")
FAILED = []
SIZES = ((2880, "", 90), (1600, "-1600", 88), (800, "-800", 86))

# Parts of a picture to keep, as shares of its width and height: left, top, right, bottom.
CROP = {}
FIRST = datetime.fromisoformat(SINCE).timestamp()


class Record:
    """What every picture was made from, and the width of every file that has been read to its end."""

    def __init__(self, out):
        self.out, self.path = out, out.with_name(out.name + ".pack.json")
        try:
            self.made, self.read = (json.loads(self.path.read_text())[k] for k in ("made", "read"))
        except (OSError, ValueError, KeyError, TypeError):
            self.made, self.read = {}, {}

    def keep(self):
        self.read = {k: v for k, v in self.read.items() if (self.out / k).exists()}
        swap(self.path, lambda new: new.write_text(json.dumps({"made": self.made, "read": self.read}, indent=0, sort_keys=True)))

    def width(self, path):
        """The width of a picture, or 0 if it is missing or cannot be read to its end."""
        try:
            at = path.stat()
            key, mark = path.relative_to(self.out).as_posix(), [at.st_size, at.st_mtime_ns]
            if self.read.get(key, [])[:2] != mark:
                self.read.pop(key, None)
                self.read[key] = [*mark, decoded(path)]
            return self.read[key][2]
        except (OSError, SyntaxError, ValueError):
            return 0


def decoded(path):
    with Image.open(path) as im:
        im.load()
        return im.width


def swap(to, write):
    """Write under another name, and only when that has gone well put it in the place of what was there."""
    new = to.with_name(to.name + ".new")
    try:
        write(new)
        os.replace(new, to)
    finally:
        new.unlink(missing_ok=True)


def save(im, folder, name):
    """Make the three sizes. Returns the width of each."""
    if name in CROP:
        w, h = im.size
        a, b, c, d = CROP[name]
        im = im.crop((round(a * w), round(b * h), round(c * w), round(d * h)))
    widths = {}
    for width, end, quality in SIZES:
        size = (width, round(width * im.height / im.width))
        small = im if width >= im.width else im.resize(size, Image.LANCZOS)

        def write(new):
            small.save(new, "JPEG", quality=quality, subsampling=0 if width > 800 else 2, optimize=True, progressive=True)
            if decoded(new) != small.width:
                raise ValueError(f"{name}{end}.jpg came out {decoded(new)} wide and not {small.width}")
        swap(folder / f"{name}{end}.jpg", write)
        widths[end] = small.width
    print("PICTURE", name, flush=True)
    return widths


def listed(out, record):
    """Write media/files.js: the widths of every picture, the widest last, and the length of every film in seconds."""
    media, pictures, films = out / "media", {}, {}

    def broken(p, why):
        print("BROKEN", p.relative_to(media).as_posix(), why, flush=True)
        FAILED.append(p.relative_to(media).as_posix())
    for p in sorted(media.rglob("*.jpg")):
        whole = p.with_name(re.sub(r"-(800|1600)$", "", p.stem) + ".jpg")
        if whole != p:
            if not whole.exists():
                broken(p, "has no full size beside it")
            continue
        width = record.width(p)
        if not width:
            broken(p, "cannot be read")
            continue
        sizes = []
        for w in (800, 1600):
            q = p.with_name(f"{p.stem}-{w}.jpg")
            if w < width and q.exists():
                got = record.width(q)
                if got == w:
                    sizes.append(w)
                else:
                    broken(q, f"is {got} wide" if got else "cannot be read")
        pictures[p.relative_to(media).with_suffix("").as_posix()] = [*sizes, width]
    for p in sorted(media.rglob("*.mp4")):
        film = cv2.VideoCapture(str(p))
        seconds = round(film.get(cv2.CAP_PROP_FRAME_COUNT) / (film.get(cv2.CAP_PROP_FPS) or 24))
        film.release()
        if seconds > 0:
            films[p.relative_to(media).with_suffix("").as_posix()] = seconds
        else:
            broken(p, "cannot be read")
    media.mkdir(parents=True, exist_ok=True)
    swap(media / "files.js", lambda new: new.write_text("window.portolagoFiles = " + json.dumps({"pictures": pictures, "films": films}, separators=(",", ":")) + "\n"))
    print(len(pictures), "PICTURES AND", len(films), "FILMS LISTED")
    return pictures


def filled(page, pictures):
    """The page with the sizes that there are written into its pictures. A browser starts to load them before site.js has run."""
    def one(m):
        tag = m[0]
        found = re.search(r' src="media/([^"]*?)(?:-800|-1600)?\.jpg"', tag)
        name = "stills/cover" if 'id="cover-picture"' in tag else found and found[1]
        if name not in pictures:
            return tag
        files = [(f"media/{name}{'' if w == pictures[name][-1] else f'-{w}'}.jpg", w) for w in pictures[name]]
        tag = re.sub(r' (?:src|srcset)="[^"]*"', "", tag)
        return tag.replace("<img", f'<img src="{files[0][0]}" srcset="{", ".join(f"{f} {w}w" for f, w in files)}"', 1)
    return re.sub(r"<img\b[^>]*>", one, page)


def picture(path, note, t=0.0):
    """A finished still, developed as its shot or view asks. Some shots brighten or darken as they go."""
    a, trim = np.load(path)["rgb"].astype(np.float32), note.get("trim") or 0
    if isinstance(trim, list):
        trim = trim[0] + (trim[1] - trim[0]) * t / note["seconds"]
    if lightcheck.kind(a, note) == "room":
        return Image.fromarray(develop(room(a), 0.0, colour=note.get("colour") or 0.95))
    stops = meter(a) + trim
    return Image.fromarray(develop(a, stops, note.get("warmth", 0.0), colour=note.get("colour", 0.95)))


def moment(clip, t):
    """One frame of a finished clip."""
    film = cv2.VideoCapture(str(clip))
    try:
        last = film.get(cv2.CAP_PROP_FRAME_COUNT) - 1
        for f in (min(round(t * film.get(cv2.CAP_PROP_FPS)), last), last - 1, last - 3):      # a file may name a frame or two more than it holds
            film.set(cv2.CAP_PROP_POS_FRAMES, max(0, f))
            ok, a = film.read()
            if ok:
                break
    finally:
        film.release()
    if not ok:
        raise ValueError(f"no frame at {t} s in {clip}")
    return Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB))


def attempt(name, make, folder):
    """Make one picture. One that cannot be made is named, and the rest go on. Returns its widths, or nothing."""
    try:
        return save(make(), folder, name)
    except Exception as e:
        print("FAILED", name, repr(e), flush=True)
        FAILED.append(name)


def main():
    *renders, out = [Path(a).resolve() for a in sys.argv[1:]]
    for p in {p for name in PAGE for p in HERE.glob(name)}:
        q = out / p.relative_to(HERE)
        q.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, q)
    record = Record(out)
    set_aside(out, record)
    try:
        if renders:
            develop_all(renders[0], out, record)
            compare_all(renders[0], out)
        pictures = listed(out, record)
    finally:
        record.keep()
    for page in sorted(HERE.glob("index*.html")):                 # the English page and its sisters in other languages
        swap(out / page.name, lambda new: new.write_text(filled(page.read_text(encoding="utf-8"), pictures), encoding="utf-8"))
    have = {n.removeprefix("stills/") for n in pictures if n.startswith("stills/")}
    places = json.loads((HERE / "places.json").read_text())["places"]
    for x in places:
        found = [s["view"] for s in x["stills"] if f"{x['key']}-{s['view']}" in have]
        print(f"{x['key']:10s} {len(found)} pictures", " ".join(found))
    known = {f"{x['key']}-{s['view']}" for x in places for s in x["stills"]} | set(STORY)
    print("STORY WITHOUT", " ".join(n for n in STORY if n not in have))
    print("NOT ON THE PAGE", sorted(have - known))
    if FAILED:
        sys.exit(f"{len(FAILED)} FAILED: {' '.join(FAILED)}")


def sources(renders):
    """For every picture the one render it is made from, how that is developed, and the call that does it.

    A moment named in pictures.py comes first: its own still, or until there is one the same moment of the finished walk. A view
    from a building's camera list is used where no moment is named, or while neither of those exists. This is settled by name,
    before any file is compared with another, so that the same renders always give the same pictures."""
    out, path, eyes = {}, renders / "shots.json", everybody()
    shots = json.loads(path.read_text()) if path.exists() else {}
    look = lambda note, t=0.0: {k: note.get(k) for k in ("trim", "warmth", "colour", "stops", "seconds", "day", "hour", "roof")} | {"t": t}

    def offer(name, source, how, make):
        if source.exists() and (t := drawn(source, renders)) >= first(name) and not sent_back(name, t, eyes):
            out.setdefault(name, (source, how, make))

    def view(name, p):
        try:
            note = json.loads(p.with_suffix(".json").read_text())
        except (OSError, ValueError):   # still being written, or never finished
            return
        offer(name, p, look(note), lambda: picture(p, note))

    def named(name, shot, t):
        clip = renders / "keys/clips" / f"{shot}.mp4"
        if shot in ALIVE:
            return offer(name, clip, {"t": t}, lambda: moment(clip, t))
        if shot not in shots:
            return
        still, note = renders / "stills" / f"{shot}@{t}.npz", shots[shot]
        offer(name, still, look(note, t), lambda: picture(still, note, t))
        # The walk's own pictures have no cloth on the staffs whose flags fly in it, so then only the finished clip will do.
        flown = renders / "alive/scenes" / f"{shot}.json"
        if flown.exists() and json.loads(flown.read_text()).get("hide"):
            return offer(name, clip, {"t": t}, lambda: moment(clip, t))

        def walk():
            s = reel.load(path, renders / "keys", shot)
            return Image.fromarray(reel.printer(renders / "keys", s)(reel.rebuild(renders / "keys", s, t, 1920), round(t * reel.FPS)))
        # Each key picture by its own name, size and time: a sum and a latest date can stay the same when one of them is made again.
        parts = [[p.name, p.stat().st_size, p.stat().st_mtime_ns] for p in sorted((renders / "keys" / shot).glob("*.npz"))]
        offer(name, renders / "keys" / shot / "keys.json", look(note, t) | {"keys": parts}, walk)

    for name, (shot, t) in (STORY | FILM | WALKS).items():
        if isinstance(t, str):
            view(name, renders / "views" / f"{shot}-{t}.npz")
        else:
            named(name, shot, t)
    for p in sorted((renders / "views").glob("*.npz")):
        if p.stem not in {f"{site}-{which}" for site, which, *_ in COMPARE.values()} or called(p.stem) in listed_views():
            view(called(p.stem), p)
    return out


def listed_views():
    return {f"{x['key']}-{s['view']}" for x in json.loads((HERE / "places.json").read_text())["places"] for s in x["stills"]}


def compare_all(renders, out):
    """An old photograph and our picture from the same place, cut to the part that both show, for the page to lay one over the other."""
    folder = out / "media" / "compare"
    for name, (site, which, old, theirs, ours) in COMPARE.items():
        p, made = renders / "views" / f"{site}-{which}.npz", folder / f"{name}-model.jpg"
        if not p.exists() or drawn(p, renders) < FIRST or not p.with_suffix(".json").exists() or (made.exists() and made.stat().st_mtime_ns > p.stat().st_mtime_ns):
            continue
        folder.mkdir(parents=True, exist_ok=True)
        part = lambda im, box: im.crop(tuple(round(v * (im.width, im.height)[i % 2]) for i, v in enumerate(box)))
        attempt(f"{name}-drawing", lambda: part(Image.open(HERE / "archive" / f"{old}.jpg").convert("RGB"), theirs), folder)
        attempt(f"{name}-model", lambda: part(picture(p, json.loads(p.with_suffix(".json").read_text())), ours), folder)


def set_aside(out, record):
    """Take from the page whatever was drawn before SINCE, or has been sent back. A picture goes by the time of its render, or by its own if that is not known."""
    media, older, n, eyes = out / "media", out.with_name(out.name + ".older"), 0, everybody()
    for p in [*media.rglob("*.jpg"), *media.rglob("*.mp4")]:
        made = record.made.get(re.sub(r"-(800|1600)$", "", p.stem), {}) if p.parent.name == "stills" else {}
        name = re.sub(r"-(800|1600)$", "", p.stem)
        t = made.get("drawn", made["key"]["time"] / 1e9) if made else p.stat().st_mtime
        if t < first(name) or (p.parent.name == "stills" and sent_back(name, t, eyes)):
            to = older / p.relative_to(media)
            to.parent.mkdir(parents=True, exist_ok=True)
            os.replace(p, to)
            n += 1
    if n:
        print(n, "FILES FROM BEFORE", SINCE, "OR SENT BACK, SET ASIDE IN", older.name, flush=True)


def develop_all(renders, out, record):
    stills = out / "media" / "stills"
    stills.mkdir(parents=True, exist_ok=True)
    for name, (source, how, make) in sources(renders).items():
        at = source.stat()
        key = {"from": source.relative_to(renders).as_posix(), "size": at.st_size, "time": at.st_mtime_ns, "how": how, "crop": CROP.get(name)}
        was = record.made.get(name, {})
        if was.get("key") == json.loads(json.dumps(key)) and all(w == record.width(stills / f"{name}{end}.jpg") for end, w in was["widths"].items()):
            continue
        widths = attempt(name, make, stills)
        if widths:
            record.made[name] = {"key": key, "widths": widths, "drawn": drawn(source, renders)}


if __name__ == "__main__":
    main()
