"""Does a picture have the light and colour of a photograph taken at that hour?

    python3 lightcheck.py high   picture.jpg …                     whole-picture measures against genuine photographs of the same light
    python3 lightcheck.py low    picture.jpg white_sun=.42,.31 …   the same, and the colour of a material at a place, in fractions of width and height

The lights: high (sun over 45 degrees), day (20 to 45, judged as high), low (3 to 20), dusk (the sun just gone, no lamps yet), blue (the half hour in which lamps
and sky are level), night, shade (under a roof, looking out), room (indoors by day). The ranges are in standards/light.json, and standards/light.md says what they
rest on. Needs numpy and Pillow. It says OUTSIDE where a measure falls beyond what genuine photographs do. One such measure may be the subject's doing.
Three, or any one marked with a star, send the picture back."""

import json
import sys
from datetime import date
from math import asin, cos, degrees, radians, sin
from pathlib import Path

import numpy as np
from PIL import Image

LUM = np.array([0.2126, 0.7152, 0.0722])
RANGES = Path(__file__).with_name("standards") / "light.json"


def lin(a):
    a = np.asarray(a, float) / 255
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def load(path, side=640):
    im = Image.open(path).convert("RGB")
    im.thumbnail((side, side), Image.LANCZOS)
    return np.asarray(im, float)


def heaven(a):
    """The open sky: from the top edge down each column for as long as nothing stands in the way."""
    g = np.log(lin(a) @ LUM + 1e-3)
    step = np.abs(np.diff(g, axis=0, prepend=g[:1]))
    blue = (a[..., 2] > a[..., 0] * 0.98) | (g > np.log(0.45))
    return np.logical_and.accumulate(blue & (step < 0.10), axis=0)


def measure(a):
    """Whole-picture measures of an sRGB picture, 0 to 255."""
    y, l = a @ LUM, lin(a) @ LUM
    high, low = a.max(-1), a.min(-1)
    colour = (high - low) / np.maximum(high, 8)
    sky = heaven(a)
    land = ~sky
    out = {f"tone {p}": float(np.percentile(y, p)) for p in (1, 5, 25, 50, 75, 95, 99)}
    out["black share"], out["burnt share"] = float((y < 20).mean()), float((low >= 250).mean())
    out["colour"], out["colour of the strongest tenth"] = float(colour.mean()), float(np.percentile(colour, 90))
    if land.mean() > 0.2:
        t = l[land]
        lit, dim = land & (l >= np.percentile(t, 80)) & (low < 250), land & (l <= np.percentile(t, 35)) & (y > 12)
        warm = lambda m: float(np.log2((a[m][:, 0].mean() + 1) / (a[m][:, 2].mean() + 1)))
        if lit.sum() > 50 and dim.sum() > 50:
            out["warmth of the lights"], out["warmth of the shadows"] = warm(lit), warm(dim)
    if sky.mean() > 0.06:
        white = np.percentile(l[land], 97) if land.any() else 1.0
        out["sky against white"] = float(np.median(l[sky]) / max(white, 0.05))
        out["sky colour"] = float(np.median(colour[sky]))
        rows = np.where(sky.any(1))[0]
        cut = rows[len(rows) // 3]
        top, foot = sky.copy(), sky.copy()
        top[cut:], foot[:rows[-max(len(rows) // 3, 1)]] = False, False
        if top.sum() > 50 and foot.sum() > 50:
            out["sky foot against top"] = float(np.median(l[foot]) / max(np.median(l[top]), 1e-3))
    return out


def spot(a, x, y):
    """The colour of a material at one place: the middle of a small square, its brightness, red and blue against green."""
    h, w = a.shape[:2]
    r = max(2, round(w * 0.006))
    X, Y = int(x * w), int(y * h)
    q = a[max(Y - r, 0):Y + r + 1, max(X - r, 0):X + r + 1].reshape(-1, 3)
    m = np.median(q, 0)
    return m, float((lin(q) @ LUM).mean()), float(m[0] / max(m[1], 1)), float(m[2] / max(m[1], 1))


def hour(up, middle):
    """Which light a picture is to be held to: the sun's height in degrees, and the middle brightness of the scene in the renderer's own light. Under a roof by
    day the middle lies far below anything the open air gives. Measured on twenty-six pictures of rooms, porches, streets and squares."""
    if up > 3 and middle < (0.12 if up > 20 else 0.06):
        return "room"
    return "high" if up > 20 else "low" if up > 3 else "dusk" if up > -3 else "blue" if up > -9 else "night"


def kind(a, note):
    """The same for a picture as rendered, from the day and hour (local solar time) that its camera asks for. Farm and page both go by this. A view may say roof=True:
    a hall that a low sun looks into can be as bright as a street at that hour."""
    d = radians(23.45) * sin(radians(360 * (284 + date.fromisoformat(note.get("day") or "1939-03-28").timetuple().tm_yday) / 365))
    lat, h = radians(37.13), radians(15 * ((note["hour"] if note.get("hour") is not None else 16.25) - 12))
    up = degrees(asin(sin(lat) * sin(d) + cos(lat) * cos(d) * cos(h)))
    return hour(up, 0.0 if note.get("roof") else float(np.median(a[..., :3].astype(np.float32).mean(-1))))


def judge(a, light, std=None):
    """(sent back, how many measures were taken, [(measure, value, lowest, highest, starred)] for those outside) of an sRGB picture, 0 to 255."""
    std = std or json.loads(RANGES.read_text())
    want, got, out = std["lights"][light], measure(a), []
    for k, v in got.items():
        if k in want and not want[k][0] <= v <= want[k][1]:
            out.append((k, v, *want[k], k in std["must"].get(light, [])))
    return len(out) >= 3 or any(q[4] for q in out), sum(k in want for k in got), out


def main():
    std = json.loads(RANGES.read_text())
    light, rest = {"day": "high"}.get(sys.argv[1], sys.argv[1]), sys.argv[2:]
    if light not in std["lights"]:
        raise SystemExit(f"{light}: the lights are {', '.join(std['lights'])}")
    spots = std["materials"].get(light, {})
    pictures, places = [p for p in rest if "=" not in p], [p.split("=") for p in rest if "=" in p]
    bad = 0
    for p in pictures:
        star, n, miss = judge(load(p), light, std)
        out = [f"   {'* ' if must else '  '}{k:32s} {v:7.2f}   photographs {lo:.2f} to {hi:.2f}" for k, v, lo, hi, must in miss]
        big = load(p, 1600)
        seen = {}
        for name, at in places:
            m, l, rg, bg = spot(big, *map(float, at.split(",")))
            seen[name] = l
            r = spots.get(name)
            line = f"      {name:14s} {m.astype(int)}  light {l:.3f}  red {rg:.2f}  blue {bg:.2f}"
            if r:
                miss = [f"{k} {q[0]:.2f} to {q[1]:.2f}" for k, v, q in (("light", l, r["light"]), ("red", rg, r["red"]), ("blue", bg, r["blue"])) if not q[0] <= v <= q[1]]
                star |= bool(miss)
                line += "   * photographs: " + ", ".join(miss) if miss else "   as photographed"
            print(line)
        for s in ("pave", "white", "cream", "road"):
            if f"{s}_sun" in seen and f"{s}_shade" in seen and "shade" in std["ratios"].get(light, {}):
                lo, hi = std["ratios"][light]["shade"]
                q = seen[f"{s}_shade"] / seen[f"{s}_sun"]
                star |= not lo <= q <= hi
                print(f"      {s}: shade is {q:.2f} of the sun, photographs {lo:.2f} to {hi:.2f}")
        back = star
        bad += back
        print(("BACK   " if back else "PASSES ") + f"{Path(p).name}   {len(out)} of {n} measures outside")
        print("\n".join(out), end="\n" if out else "")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
