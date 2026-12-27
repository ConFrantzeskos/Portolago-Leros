"""Check named photographic landmarks under the two rejected overlays in 56daa89.

Only pixel readings. No model, projection or geometric adjustment. Run with
python3.12 from a checkout containing the named commit, Pillow and NumPy.
"""

from io import BytesIO
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
REV = "56daa89524a33cef892a3d255cdb2b1522b66c80"


def scan(path):
    raw = subprocess.check_output(
        ["git", "show", f"{REV}:film/site/{path}.jpg"], cwd=ROOT
    )
    with Image.open(BytesIO(raw)) as im:
        return np.asarray(im.convert("L")), np.asarray(im.convert("RGB"), dtype=np.int16)


def crossing(profile, start, threshold, rising, scale):
    # First sample on the new side. Row k maps to the centre of its block.
    light = profile >= threshold
    hits = np.flatnonzero((light[1:] != light[:-1]) & (light[1:] == rising))
    if len(hits) != 1:
        raise ValueError(f"{len(hits)} crossings in window at row {start}")
    return (start + int(hits[0]) + 1) * scale + (scale - 1) / 2


def clean(rgb):
    if red_excess(rgb).max() > 24:
        raise ValueError("Red line in sample")


def controls():
    ink = np.zeros((60, 5, 3), dtype=np.int16)
    for i in (6, 26, 46):
        ink[i:i+2, :, 0] = 180
    ink[53, :, 0] = 180  # An isolated dot is not a fourth rail.
    if stripe_centres(ink, 2, 0, 60, 100) != [6.5, 26.5, 46.5]:
        raise AssertionError("rail centres")
    raw = np.array([240, 240, 22, 22, 240])
    for rising, first in [(False, 2), (True, 4)]:
        if crossing(raw, 0, 128, rising, 2) != first * 2 + 0.5:
            raise AssertionError("pixel convention")
        for shift in (-9, 0, 12):
            y = crossing(raw.repeat(2), 14 + shift, 128, rising, 1)
            if y != 14 + shift + 2 * first:
                raise AssertionError("shift control")
    for fn in [lambda: clean(np.array([[[235, 40, 30]]])),
               lambda: crossing(np.array([200, 4, 202, 5]), 0, 128, False, 1)]:
        try:
            fn()
        except ValueError:
            continue
        raise AssertionError("failed to exclude ambiguous sample")


def compare(original, overlay, marks):
    photo, _ = scan("archive/" + original)
    sheet, rgb = scan("review/evidence/overlay-" + overlay)
    if sheet.shape != tuple(n * 2 for n in photo.shape):
        raise ValueError("not double size")
    print(overlay, "x / source doubled / sheet / difference / range")
    for label, x, src, dst, rising, level, delta in marks:
        a, b = src
        c, d = dst
        clean(rgb[c:d, x - 3:x + 4])
        left = np.median(photo[a:b, x // 2 - 1:x // 2 + 2], axis=1)
        right = np.median(sheet[c:d, x - 3:x + 4], axis=1)
        pairs = []
        for cutoff in (level, level - delta, level + delta):
            u = crossing(left, a, cutoff, rising, 2)
            v = crossing(right, c, cutoff, rising, 1)
            pairs.append((u, v, v - u))
        gaps = [p[2] for p in pairs]
        print(label, x, *pairs[0], (min(gaps), max(gaps)))


def red_excess(rgb):
    return rgb[:, :, 0] - rgb[:, :, 1:].max(axis=2)


def stripe_centres(rgb, x, start, stop, cutoff):
    profile = np.median(red_excess(rgb[start:stop, x-2:x+3]), axis=1)
    rows = np.flatnonzero(profile >= cutoff) + start
    bands = np.split(rows, np.flatnonzero(np.diff(rows) > 1) + 1)
    return [float(np.mean(band)) for band in bands if band.size >= 2]


def check_e67():
    # Read outer arcs above any inner detail. At each named column take the
    # photograph first, in an ink-free region. Row numbers increase downwards.
    grey, rgb = scan("review/evidence/overlay-hotel-1938")
    for x, a, b, end in [(3809, 1230, 1250, 1268), (4033, 1258, 1278, 1292)]:
        clean(rgb[a:b, x-3:x+4])
        profile = np.median(grey[a:b, x-3:x+4], axis=1)
        photo = [crossing(profile, a, k, False, 1) for k in (112, 128, 144)]
        ink = red_excess(rgb[a:end, x-1:x+2]).max(axis=1)
        red = [int(np.flatnonzero(ink >= k)[0]) + a for k in (32, 48, 64)]
        print("hotel crown", x, "photo", photo, "red", red,
              "red minus photo", (min(red)-max(photo), max(red)-min(photo)))

    # Use the clean print for obscured white rails at the hotel. The scanned
    # Mercato print differs from its sheet, so report both sets of white peaks.
    for market in (False, True):
        if market:
            grey, rgb = scan("review/evidence/overlay-mercato-1936")
            samples = [(850, 504, 558), (874, 504, 558), (918, 504, 558)]
        else:
            samples = [(1450, 1178, 1270), (1570, 1168, 1260), (1700, 1160, 1250)]
        src, _ = scan("archive/" + ("market-1936" if market else "albergo-roma"))
        for x, a, b in samples:
            bands = [stripe_centres(rgb, x, a, b, k) for k in (90, 100, 110)]
            if any(len(rows) != 3 for rows in bands):
                raise ValueError(f"rail count varies or differs at {x}: {bands}")
            # All three bands on the balcony, ending before the slab lip.
            windows = [(260, 269), (269, 278), (278, 286)] if market else [
                (a//2 + i*15, a//2 + i*15 + 12) for i in range(3)]
            peaks = [(y + int(np.argmax(np.median(src[y:z, x//2-1:x//2+2], axis=1)))) * 2 + .5
                     for y, z in windows]
            print("market" if market else "hotel", x, "red", bands[1], "doubled print", peaks)
            if market:
                for y, z in [(512, 525), (532, 544), (552, 559)]:
                    patch = grey[y:z, x-2:x+3]
                    peak = y + int(np.argmax(np.median(patch, axis=1)))
                    try:
                        clean(rgb[peak:peak+1, x-2:x+3])
                    except ValueError:
                        print("  sheet white obscured")
                        continue
                    print("  sheet white", peak)


if __name__ == "__main__":
    controls()
    # A source window is in original rows. A sheet window is in sheet rows.
    # All stops are exclusive. Separate windows avoid red ink and nearby marks.
    market = [("cap light", 1100, (68, 81), (120, 141), True, 200, 5)]
    for col, src, dst in [(730, (856, 890), (1720, 1778)),
                          (1250, (822, 853), (1644, 1705)),
                          (1815, (785, 808), (1570, 1617)),
                          (2020, (768, 791), (1537, 1580))]:
        for edge, rise in [("kerb top", False), ("kerb bottom", True)]:
            market.append((edge, col, src, dst, rise, 128, 16))
    compare("market-1936", "mercato-1936", market)
    compare("albergo-roma", "hotel-1938", [
        ("mast mark", 43, (39, 46), (79, 92), False, 150, 5),
        ("door light", 150, (956, 967), (1912, 1934), True, 128, 16),
        ("first circle", 3805, (617, 626), (1234, 1251), False, 128, 16),
        ("last circle", 4037, (628, 639), (1256, 1278), False, 128, 16),
    ])
    check_e67()
