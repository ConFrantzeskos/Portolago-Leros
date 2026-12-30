"""The sound of the walk-through films of single buildings, from the makers of sound.py. There is no music.

    python walks.py out.wav seconds key

seconds is any length from 15 to 150. key is one of the places below: it picks the seed and what is heard there.
"""

import sys
import time

import numpy as np

import sound as S

# the air of each place with its level, and what else is heard there
PLACES = {
    "school": dict(
        air=[("wind", -50), ("leaves", -45)], swifts=(-45, "court"), steps=(-39, "court")
    ),
    "townhall": dict(
        air=[("surf", -43), ("wind", -46)], halyard=(-45, 0.96), steps=(-42, "stone")
    ),
    "cinema": dict(air=[("indoors", -55)], projector=-41, steps=(-38, "cinema")),
    "hotel": dict(
        air=[("surf", -42), ("wind", -51)],
        halyard=(-44, 1.09),
        once="balls",
        steps=(-41, "loggia"),
    ),
    "church": dict(air=[("pines", -41), ("wind", -48)], steps=(-41, "stone")),
    "customs": dict(air=[("surf", -40)], halyard=(-42, 0.93)),
    "barracks": dict(air=[("wind", -43), ("surf", -47)], steps=(-41, "passage")),
    "villas": dict(air=[("leaves", -42), ("pines", -47)], once="shutter"),
    "palazzine": dict(
        air=[("leaves", -43), ("wind", -51)], once="door", steps=(-41, "stairs")
    ),
    "workers": dict(
        air=[("surf", -41), ("wind", -50)], once="tile", steps=(-40, "bare room")
    ),
    "hospital": dict(air=[("indoors", -54), ("pines", -51)], steps=(-38, "corridor")),
    "regina": dict(air=[("wind", -41)], halyard=(-47, 1.03)),
    "gonia": dict(air=[("leaves", -42), ("surf", -48)]),
    "market": dict(air=[("wind", -50)], swifts=(-43, "ring"), steps=(-39, "ring"), tick=-43),
    "club": dict(air=[("surf", -38), ("wind", -52)], once="shutter"),
    "querini": dict(air=[("leaves", -47), ("surf", -49)], swifts=(-46, "court"), once="shutter", steps=(-41, "stone")),
    "balilla": dict(air=[("leaves", -43), ("wind", -50)], halyard=(-46, 1.0)),
    "ginnasio": dict(air=[("wind", -44), ("leaves", -46)], swifts=(-47, "court")),
    "airmen": dict(air=[("wind", -42), ("surf", -48)]),
}

def room(name):
    if name in ("ring", "court", "passage"):
        return {"ring": S.market_ring, "court": S.court, "passage": S.passage}[name]()
    size, tail, away, level = {
        "cinema": ((13, 26, 8), 1.1, 4, -3), "stairs": ((2.8, 6, 11), 1.3, 3, -3), "corridor": ((2.6, 38, 3.5), 2.2, 2.2, -4),
        "bare room": ((4, 5, 3), 0.9, 2.5, -3), "loggia": ((3.2, 30, 4), 0.8, 2.5, -8), "billiard room": ((7, 9, 4), 0.9, 4, -2),
    }[name]  # fmt: skip
    return S.chamber("walk " + name, size, tail, away=away, bright=0.5, level=level)


def surroundings(seconds, place, key):
    """Yields (name, sound, level) for each thing that is heard."""
    makers = {
        "wind": lambda r: S.wind(seconds, r, 0.5, 0.45),
        "surf": lambda r: S.surf(seconds, r, 0.8),
        "pines": lambda r: S.pines(seconds, r, 0.55),
        "leaves": lambda r: S.eucalyptus(seconds, r, 0.7, 0.5),
        "indoors": lambda r: S.lowpass(S.wind(seconds, r, 0.0, 0.25), 240, 1),
    }
    for name, level in place["air"]:
        yield name, makers[name](S.seeded(f"walk {key} {name}")), level
    r = S.seeded(f"walk {key} things")
    if "swifts" in place:
        level, where = place["swifts"]
        passes, t = [], r.uniform(2.5, 5)
        while t < seconds - 2.5:
            passes.append((t, int(r.integers(1, 4)), int(r.choice([-1, 1]))))
            t += r.uniform(6, 17)
        yield "swifts", S.swifts(seconds, r, passes, room(where), 0.7, 30), level
    if "halyard" in place:
        level, scale = place["halyard"]
        groups, t = [], r.uniform(1.5, 4)
        while t < seconds - 2:
            groups.append((t, int(r.integers(2, 4)), r.uniform(0.5, 1)))
            t += r.uniform(3.5, 12)
        yield "halyard", S.halyards(seconds, r, groups, scale, r.choice([-0.45, 0.45]), 12), level
    if "steps" in place:
        level, where = place["steps"]
        bed, t = S.Bed(seconds), r.uniform(1.2, 2.2)
        while t < seconds - 3.5:
            end = min(t + r.uniform(5, 13), seconds - 2.6)
            a, b = np.sort(r.uniform(-0.45, 0.45, 2))[:: r.choice([-1, 1])]
            S.walk(
                bed,
                r,
                t,
                end,
                (a, b),
                r.uniform(88, 97),
                "stone" if where == "stone" else "tile",
                1.0,
                1.0,
                (r.uniform(0.7, 1), r.uniform(0.6, 1)),
            )
            t = end + r.uniform(3.5, 9)
        yield "steps", S.nearby(bed.dry, 7, 0.4, 0.3) if where == "stone" else bed.heard(room(where), 0.9), level
    if "projector" in place:
        x = S.tone(S.projector(seconds, r), [(90, 0), (400, 0), (900, -9), (2000, -24), (6000, -50)])
        yield "projector", x + 1.2 * S.within(x, room("cinema")), place["projector"]
    if "tick" in place:
        bed = S.Bed(seconds)
        for k in range(int(seconds / 2)):
            bed.put(2 * k + 0.8, S.tick(r, k % 2 == 1, 0.3), -0.3, r.uniform(0.86, 1.08))
        x = S.lowpass(bed.dry, 2600, 1)
        yield "tick", x + S.within(x, room("ring")), place["tick"]
    if "once" in place:
        bed = S.Bed(seconds)
        when = seconds * r.uniform(0.42, 0.6)
        if place["once"] == "shutter":
            bed.put(when, S.shutter(r, True), 0.35)
            yield "shutter", S.nearby(bed.dry, 11, 0.4, -0.4), -41
        elif place["once"] == "door":
            bed.put(when, S.door(r, 0.95), -0.2)
            yield "door", bed.heard(room("stairs")), -41
        elif place["once"] == "balls":
            bed.put(when, S.ball(r), 0.3)
            yield "balls", bed.heard(room("billiard room")), -42
        elif place["once"] == "tile":
            bed.put(when, S.roof_tile(r), 0.3)
            yield "tile", bed.heard(room("bare room")), -41


def make(seconds, key, report=print):
    place = PLACES[key]
    n = round(seconds * S.FS)
    mix = np.zeros((2, n), "f")
    for name, x, level in surroundings(seconds, place, key):
        if np.max(np.abs(x)) == 0:
            continue
        x = S.settle(x[:, :n], name, 0, level, (0.01, 0.01) if name == "tick" else (0.9, 0.01))
        report(f"{name:10s} {S.active(x):6.1f} dBFS, peak {20 * np.log10(np.max(np.abs(x))):6.1f}")
        mix[:, : x.shape[1]] += x
    mix *= 1.55
    mix *= S.hold_back(mix, 0.33)
    s = np.arange(n) / S.FS
    return (mix * S.ramp((seconds - s) / 2.0)).astype("f")


def main(words):
    if len(words) != 3 or words[2] not in PLACES or not 15 <= float(words[1]) <= 150:
        sys.exit(__doc__ + "\nplaces: " + ", ".join(PLACES))
    began = time.time()
    x = make(float(words[1]), words[2])
    S.save(words[0], x, S.zlib.crc32(words[2].encode()))
    rms, peak = S.loudness(x)
    print(f"{words[2]}: {x.shape[1] / S.FS:.3f} s, RMS {rms:.1f} dBFS, peak {peak:.1f} dBFS, made in {time.time() - began:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
