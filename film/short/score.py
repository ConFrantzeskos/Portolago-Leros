"""Portolago: the sounds of the film, 48 kHz, 24-bit stereo. There is no music.

    python score.py out.wav            everything
    python score.py out.wav --stems    also out-nature.wav and out-effects.wav
    python score.py out.wav --part 50 70    only those seconds, for tuning

Only what could be heard by someone standing there: water, wind, birds, feet, engines, a door. Times are given from
the start of a shot, so the sound follows the cut in pipeline/vision/lago.py. The makers are those of sound.py.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pipeline/vision"))

import lago  # noqa: E402
import sound as s  # noqa: E402
from sound import FS, TAU, Bed, chamber, clock, distance, drift, lowpass, nearby, ramp, seeded, within  # noqa: E402

AT, LONG = {}, {}
_now = 0.0
for _spec in lago.FILM:
    if _spec.get("under"):
        continue
    _join = _spec.get("join", 0)
    _now -= 0 if _join == "dip" else _join
    AT[_spec["shot"]], LONG[_spec["shot"]] = _now, _spec["seconds"]
    _now += _spec["seconds"]
END = _now  # of the pictures
LENGTH = END + 10.0


def at(shot, seconds=0.0):
    return AT[f"lago-{shot:02d}"] + seconds


SILENCE = at(30), at(30, 1.78)  # the bay with nothing on it: the only silence in the film


# What is heard ----------------------------------------------------------------------------------------------------


def score():
    cue = s.cue

    def air(name, start, end, make, level, edge=(0.5, 0.5)):
        cue(name, "nature", start, end, lambda rng: make(end - start, rng), level, edge)

    def do(name, start, end, make, level, edge=(0.02, 0.2)):
        cue(name, "effects", start, end, make, level, edge)

    def steps(name, shot, t0, t1, level, pan=(0.0, 0.0), floor="tile", room=None, near=(1.0, 1.0), pace=104, weight=0.8):
        """Someone walking through a shot."""

        def make(rng):
            bed = Bed(t1 - t0 + 0.6)
            s.walk(bed, rng, 0.15, t1 - t0, pan, pace, floor, weight, 1.0, near)
            return bed.dry + within(bed.dry, room()) if room else nearby(bed.dry, 7, 0.35, 0.2)

        do(name, at(shot, t0), at(shot, t1 + 0.6), make, level)

    loggia = lambda: chamber("loggia", (3.4, 24, 4.2), 0.9, away=3, bright=0.5, level=-4)
    corridor = lambda: chamber("corridor", (2.6, 30, 4), 1.7, away=5, bright=0.45, level=-1)

    # Before: water, reeds, and the frogs of the marsh
    air("the bay before light", 0, at(4, 9), lambda n, r: s.surf(n, r, 0.8), [(0, -40), (at(2), -41), (at(2, 3), -50), (at(3, 6), -52), (at(4, 1), -40), (at(4, 8), -44), (at(4, 9), -60)], (0.5, 0.8))
    do("a boat at its rope", 1.0, at(2), lambda r: hull(at(2) - 1.0, r), -44, (1.5, 0.5))
    do("a boat at its rope, again", at(4), at(5, 0.4), lambda r: hull(at(5, 0.4) - at(4), r), -43, (0.8, 0.5))
    air("reeds", at(2) - 1, at(3, 1.5), lambda n, r: s.grass(n, r), [(at(2) - 1, -62), (at(2, 1.5), -39), (at(3, 0), -43), (at(3, 1.5), -70)], (0.6, 0.8))
    air("water among the reeds", at(2) - 0.5, at(3, 0.8), lambda n, r: s.slipway(n, r), -44, (0.8, 0.8))
    air("frogs of the marsh", at(2) - 1.5, at(4, 1), lambda n, r: frogs(n, r, 9), [(at(2) - 1.5, -60), (at(2, 1), -36), (at(3, 1), -38), (at(3, 6), -46), (at(4, 1), -70)], (0.8, 1.0))
    # The first eucalyptus is heard only when it is seen: the Italians brought it to drain the marsh.
    air("eucalyptus", at(3), at(4, 2), lambda n, r: s.eucalyptus(n, r, 1.0), [(at(3), -64), (at(3, 1.6), -38), (at(3, 6.5), -39), (at(4, 2), -72)], (0.6, 0.9))

    # Ambition
    air("slipway at Lepida", at(5), at(6, 0.4), lambda n, r: s.surf(n, r, 0.6), -43, (0.5, 0.5))

    def flying(rng):
        """An inline engine of about a thousand horsepower going over: the beat of its airscrew, falling in pitch as it passes."""
        n = LONG["lago-05"] + 5.0
        t = clock(n)
        close = 6.8  # seconds in, when it is nearest
        along = (t - close) * 27.0
        away = np.sqrt(along**2 + 26.0**2)
        speed = along * 27.0 / away
        f = 27.3 * (1 + 0.004 * drift(t, 0.5, rng)) * 340 / (340 + speed)
        phase = np.cumsum(f) / FS
        y = np.zeros(len(t))
        for h in range(1, 60):
            y += np.cos(TAU * h * 3 * phase + rng.uniform(0, TAU)) * h**-0.72 * np.exp(-h * 82 / 2100) * (1 + 0.3 * drift(t, 6, rng))
            y += 0.35 * np.cos(TAU * h * 1.0 * phase + rng.uniform(0, TAU)) * h**-0.9
        wash = lowpass(rng.standard_normal(len(t), dtype="f"), 900, 1) * (0.7 + 0.3 * np.cos(TAU * 3 * phase))
        y = (y / np.std(y) + 0.9 * wash / np.std(wash)) * (26.0 / away) ** 1.05
        far = lowpass(y.astype("f"), 420, 1)
        k = np.clip(26.0 / away * 1.3, 0, 1) ** 1.2
        y = far * (1 - k) + y * k
        pan = np.clip(-along / 90, -0.8, 0.8) * -1
        return np.stack([y * np.sqrt(0.5 - 0.5 * pan), y * np.sqrt(0.5 + 0.5 * pan)]).astype("f")

    do("flying boat", at(5), at(6, 5), flying, [(at(5), -34), (at(5, 6.8), -24), (at(6, 1), -33), (at(6, 5), -58)], (0.6, 1.5))
    air("water going by", at(6), at(43, 0.5), lambda n, r: s.surf(n, r, 1.1, 0.5, (2.4, 3.8)), [(at(6), -36), (at(6, 8), -36), (at(6, 13), -50), (at(43, 0.5), -60)], (0.3, 0.5))
    air("wind over the water", at(6), at(7, 11), lambda n, r: s.wind(n, r, 0.15, 0.4), [(at(6), -46), (at(6, 9), -40), (at(6, 14), -44), (at(7, 11), -52)], (0.4, 0.6))
    do("work across the town", at(6, 9), at(7, 10.8), lambda r: s.building(at(7, 10.8) - at(6, 9), r), [(at(6, 9), -60), (at(43, 1), -45), (at(43, 7), -43), (at(7, 2), -46), (at(7, 10.8), -56)], (0.8, 0.8))
    # A saw, nearer. Its last stroke falls on the cut to the ring from above.
    do("a saw in the field", at(43, 4.6), at(7, 0.3), lambda r: distance(s.sawing(at(7, 0.3) - at(43, 4.6), r, at(7) - at(43, 4.6)), 45, r), -36, (0.02, 0.1))
    air("dry grass", at(43), at(7), lambda n, r: s.grass(n, r), -46, (0.4, 0.05))
    air("swifts under the camera", at(7, 1), at(8, 0.2), lambda n, r: s.swifts(n, r, [(2.0, 3, 1), (6.5, 2, -1)], close=30), -43, (0.2, 0.4))
    do("ranks of boots", at(7, 0.3), at(7, 10.8), lambda r: distance(s.boots(10.5, r, 112), 55, r), -41, (0.6, 0.8))

    # The island itself, under everything: far water and moving air, so that no cut ever falls into a hole
    air("the island", at(7), at(26, 1.5), lambda n, r: s.tone(s.surf(n, r, 0.5, 0.3, (3.5, 7.0)), [(60, 0), (700, 0), (2500, -9), (9000, -24)]) + 1.4 * s.wind(n, r, 0.0, 0.35), -47, (3.0, 1.5))
    air("the island, later", at(30, 1.78), at(42, 1), lambda n, r: s.tone(s.surf(n, r, 0.5, 0.3, (3.5, 7.0)), [(60, 0), (700, 0), (2500, -9), (9000, -24)]) + 1.4 * s.wind(n, r, 0.0, 0.35), -47, (2.0, 1.5))

    # The town
    air("morning", at(8) - 0.5, at(12, 8), lambda n, r: s.wind(n, r, 0.08, 0.3), -52, (0.8, 0.5))
    steps("her steps in the loggia", 8, 0.6, 9.4, -30, (-0.05, 0.05), "tile", loggia, (1.0, 0.75), 108, 0.6)
    do("billiards", at(8, 5.6), at(8, 9.2), lambda r: _balls(3.6, r, loggia()), -41)
    do("cups in the arcade", at(8, 1.0), at(9), lambda r: within(cups(at(9) - at(8, 1.0), r), loggia()), -40, (0.05, 0.4))
    air("the quay by the square", at(9), at(10), lambda n, r: s.surf(n, r, 0.3), -48, (0.3, 0.3))
    do("a small car goes by", at(9, 0.2), at(10, 0.8), lambda r: _car(7.6, r, 3.4, 9.0), [(at(9), -44), (at(9, 3.4), -33), (at(10, 0.8), -50)], (0.5, 0.5))
    steps("two officers, off to the side", 9, 0.4, 6.8, -47, (-0.4, 0.1), "tile", None, (1, 1), 112, 1.0)
    steps("her steps in the street", 10, 0.3, 12.6, -31, (0.1, 0.0), "tile", lambda: chamber("street", (11, 60, 9), 0.6, away=5, bright=0.6, level=-9), (1, 0.8), 108, 0.6)
    steps("sailors round the corner", 10, 0.8, 9.0, -46, (-0.3, 0.5), "tile", None, (0.5, 1.0), 116, 1.0)
    do("a shutter goes up", at(10, 2.0), at(10, 6.0), lambda r: nearby(_one(4.0, 0.3, s.shutter(r, True), 0.4), 11, 0.4, 0.4), -38)
    do("work going on", at(10, 1), at(12, 7), lambda r: s.building(at(12, 7) - at(10, 1), r), [(at(10, 1), -58), (at(10, 5), -50), (at(12, 6), -52), (at(12, 7), -66)], (0.8, 0.8))
    air("swifts over the street", at(10, 6), at(12, 3), lambda n, r: s.swifts(n, r, [(2.1, 3, 1), (8.8, 2, -1)], close=40), -45, (0.1, 0.4))
    do("clock", at(12, 0.0), at(12, 8.0), lambda r: _clock(8.0, r), -36, (0.1, 0.6))
    ring = lambda: s.market_ring()
    steps("her steps in the ring", 13, 0.2, 11.8, -30, (0.05, -0.05), "tile", ring, (1, 0.9), 108, 0.6)
    do("crates and a shutter", at(13, 1.5), at(14, 6.0), lambda r: within(crates(at(14, 6.0) - at(13, 1.5), r), ring()), -39, (0.1, 0.4))
    do("clock over the ring", at(13), at(14, 6.8), lambda r: within(lowpass(_clock(at(14, 6.8) - at(13), r), 2200, 1), ring()), -50, (0.4, 0.4))
    air("swifts in the ring", at(13, 2), at(14, 7), lambda n, r: s.swifts(n, r, [(1.9, 3, 1), (7.2, 3, -1), (12.0, 3, 1)], ring(), 0.8, 15), -41, (0.1, 0.3))
    steps("sailors in the ring", 14, 0.1, 6.6, -36, (-0.5, 0.4), "tile", ring, (1, 1), 114, 1.0)
    do("children running", at(15, 0.4), at(15, 10.8), lambda r: s.running(10.4, r, [(0.2, 9.8, -0.5, 0.5, 208, 0.5, 1.0), (0.9, 10.0, 0.4, -0.5, 216, 0.4, 0.9), (1.6, 9.5, 0.0, 0.3, 200, 0.4, 0.8)], s.court()), -33)
    air("swifts over the court", at(15, 5), at(15, 11), lambda n, r: s.swifts(n, r, [(2.6, 4, 1)], s.court(), 0.6, 20), -41, (0.1, 0.3))
    air("afternoon", at(15), at(19, 6), lambda n, r: s.wind(n, r, 0.1, 0.3), -52, (0.5, 0.4))
    steps("boots on the square", 16, 0.3, 7.6, -42, (-0.2, 0.5), "tile", None, (0.7, 1.0), 110, 1.3)
    air("garden leaves", at(17), at(19, 0.5), lambda n, r: s.eucalyptus(n, r, 0.8, 0.45), -40, (0.4, 0.6))
    do("pigeons", at(17, 1.6), at(18, 5), lambda r: _two(9.0, s.pigeon(r), 0.4, 0.5, s.pigeon(r), 5.6, 0.3), -45)
    do("kitchen tap and a clock", at(19, 0.1), at(19, 5.9), lambda r: _kitchen(5.8, r), -42, (0.2, 0.2))

    # The evening walk
    do("the watch goes ashore", at(20), at(21, 1.0), lambda r: distance(s.boots(at(21, 1.0) - at(20), r, 116), 60, r), [(at(20), -43), (at(20, 3), -39), (at(20, 6), -42), (at(21, 1), -60)], (0.02, 0.8))
    air("air over the parade ground", at(20), at(21, 5), lambda n, r: s.wind(n, r, 0.1, 0.3), -50, (0.4, 0.5))
    air("evening quay", at(22), at(24, 0.6), lambda n, r: s.surf(n, r, 0.8), -41, (0.6, 0.6))
    do("many feet", at(22, 0.2), at(23, 0.4), lambda r: distance(_crowd(at(23, 0.4) - at(22, 0.2), r, 9), 45, r), -46, (1.0, 0.8))
    do("a car, a street away", at(22, 11.0), at(23, 2.0), lambda r: _car(at(23, 2.0) - at(22, 11.0), r, 4.6, 6.0), [(at(22, 11), -60), (at(22, 15.6), -46), (at(23, 2), -60)], (0.6, 0.8))
    air("swifts, last light", at(22, 2), at(23, 5), lambda n, r: s.swifts(n, r, [(3.0, 3, 1), (11.0, 3, -1), (17.5, 2, 1)], close=45), -44, (0.2, 0.5))
    do("the projector", at(24, 0.4), at(25, 1.0), lambda r: distance(s.projector(at(25, 1.0) - at(24, 0.4), r), 18, r), -41, (0.8, 0.8))
    do("feet on the cinema steps", at(24, 0.2), at(24, 8.6), lambda r: distance(_crowd(8.4, r, 5), 35, r), -46, (0.4, 0.8))
    air("night air", at(24), at(25, 7), lambda n, r: s.wind(n, r, 0.05, 0.2), -52, (0.5, 0.2))
    air("an owl over the pines", at(24, 2), at(26, 0.4), lambda n, r: owl(n, r, 90), -42, (0.3, 0.5))
    air("crickets", at(24), at(26), lambda n, r: crickets(n, r), -47, (1.0, 0.8))

    # War
    air("wind round the church", at(26, 0.2), at(27, 2), lambda n, r: s.wind(n, r, 1.0, 0.55), [(at(26), -50), (at(26, 3), -40), (at(27, 2), -58)], (0.6, 0.8))
    do("bombers a long way up", at(26, 0.6), at(27, 0.5), lambda r: _raid(at(27, 0.5) - at(26, 0.6), r), [(at(26, 0.6), -54), (at(26, 5), -36), (at(27, 0.5), -48)], (1.5, 1.2))
    do("the wireless, between words", at(27), at(28, 0.1), lambda r: _wireless(at(28, 0.1) - at(27), r, living()), [(at(27), -44), (at(27, 1.5), -37), (at(27, 6), -40), (at(28, 0.1), -44)], (0.7, 0.08))
    do("bells over the hill, through the window", at(27, 0.8), at(28, 3.0), lambda r: lowpass(_bells(at(28, 3.0) - at(27, 0.8), r), 2400, 1), [(at(27, 0.8), -46), (at(27, 4), -33), (at(27, 8.8), -34), (at(28, 3.0), -60)], (0.3, 1.6))
    steps("two armies in the ring", 28, 0.1, 7.8, -33, (-0.5, 0.4), "tile", ring, (1, 1), 118, 1.5)
    steps("two armies in the ring, others", 28, 0.5, 7.6, -37, (0.5, -0.3), "tile", ring, (1, 0.7), 111, 1.3)
    air("wind in the ring", at(28), at(29), lambda n, r: s.wind(n, r, 0.8, 0.5), -44, (0.3, 0.3))
    air("quay, a fine morning", at(29), at(44, 0.1), lambda n, r: s.surf(n, r, 1.0, 0.5, (2.6, 4.2)), -36, (0.3, 0.01))
    do("the raid, from the quay", at(44), at(45), lambda r: _of("lago-44"), -26, (0.004, 0.03))
    do("her bow", at(45), at(30), lambda r: _of("lago-45"), -32, (0.03, 0.9))
    air("the same water, with nothing on it", at(30, 1.7), at(31), lambda n, r: s.surf(n, r, 0.6, 0.5, (3.2, 5.4)), -43, (0.8, 0.3))
    do("one halyard", at(30, 2.6), at(30, 9.0), lambda r: s.halyards(6.4, r, [(0.5, 2, 1.0), (4.1, 1, 0.7)], 0.985, 0.25, 22), -38, (0.01, 0.6))
    steps("a nurse", 31, 0.3, 8.6, -33, (0, 0), "tile", corridor, (1.0, 0.45), 112, 0.6)
    air("corridor", at(31), at(32, 0.6), lambda n, r: lowpass(s.wind(n, r, 0.0, 0.25), 260, 1), -50, (0.3, 0.6))
    # The order of the pictures is 32, 34, 33, 35: the landing, the third army in the ring, and then the flag.
    do("engines beyond the hill", at(32), at(34, 2), lambda r: _raid(at(34, 2) - at(32), r), [(at(32), -50), (at(32, 5), -34), (at(34, 2), -60)], (1.2, 1.5))
    air("wind at the tower", at(32), at(34, 0.4), lambda n, r: s.wind(n, r, 0.6, 0.5), -44, (0.6, 0.6))
    do("the third army", at(34), at(33, 0.2), lambda r: within(s.boots(at(33, 0.2) - at(34), r, 112), ring()) + 0.5 * nearby(s.boots(at(33, 0.2) - at(34), seeded("third"), 112), 9, 0.4, 0.0), [(at(34), -42), (at(34, 3), -31), (at(34, 6), -33), (at(33, 0.2), -62)], (0.3, 0.8))
    air("dawn wind", at(33) - 0.6, at(35, 0.4), lambda n, r: s.wind(n, r, 0.6, 0.5), -42, (0.8, 0.6))
    do("the halyard and the flag", at(33, 0.4), at(35), lambda r: _flag(at(35) - at(33, 0.4), r), [(at(33, 0.4), -40), (at(33, 3), -31), (at(35), -36)], (0.3, 0.2))
    air("a lane, late", at(35), at(36, 0.5), lambda n, r: s.pines(n, r, 0.5), -43, (0.6, 0.6))
    air("swifts over the lane", at(35), at(36, 0.3), lambda n, r: s.swifts(n, r, [(2.2, 2, -1)], close=55), -46, (0.3, 0.4))
    air("where the wing was", at(36), at(37), lambda n, r: s.wind(n, r, 0.9, 0.5), [(at(36), -46), (at(36, 6), -39), (at(37), -48)], (0.6, 0.4))
    do("a tile falls", at(36, 5.0), at(36, 7.5), lambda r: nearby(_one(2.5, 0.6, s.roof_tile(r), 0.2), 20, 0.4, 0.3), -40)

    # After
    air("the ring again", at(37), at(38, 0.6), lambda n, r: s.swifts(n, r, [(1.8, 3, 1), (5.6, 3, -1)], ring(), 0.8, 14), -39, (0.2, 0.5))
    do("a child in the ring", at(37, 0.6), at(37, 7.8), lambda r: s.running(7.2, r, [(0.2, 6.6, 0.5, -0.6, 206, 0.6, 1.0), (0.9, 6.9, 0.6, -0.4, 212, 0.5, 0.9)], ring()), -34)
    air("barracks", at(38), at(39), lambda n, r: lowpass(s.wind(n, r, 0.1, 0.4), 340, 1), -46, (0.6, 0.6))
    do("a door", at(38, 6.4), at(38, 9.4), lambda r: within(_one(3.0, 0.2, s.door(r, 1.2), 0.1), corridor()), -40)
    air("cicadas far off, leaves", at(39), at(40, 0.5), lambda n, r: s.eucalyptus(n, r, 0.6, 0.45), -43, (0.6, 0.6))
    air("the square at dusk", at(40), at(41, 0.3), lambda n, r: s.surf(n, r, 0.5), -44, (0.6, 0.5))
    do("the projector again", at(40, 0.4), at(41), lambda r: distance(s.projector(at(41) - at(40, 0.4), r), 14, r), -40, (0.8, 0.6))
    do("children in the court, out of sight", at(41, 0.2), at(41, 12), lambda r: distance(s.running(11.8, r, [(0.2, 5.0, -0.5, 0.4, 208, 0.5, 1.0), (0.9, 5.4, 0.4, -0.5, 216, 0.4, 0.9), (6.6, 11.0, 0.0, 0.3, 200, 0.4, 0.8)], s.court()), 30, r), [(at(41, 0.2), -38), (at(41, 6), -44), (at(41, 12), -60)], (0.3, 1.5))
    air("swifts over the court, once more", at(41, 1), at(42), lambda n, r: s.swifts(n, r, [(2.4, 3, 1), (8.6, 3, -1), (14.0, 2, 1)], s.court(), 0.6, 26), -41, (0.2, 0.6))
    air("the bay at night", at(42) - 1.0, END + 6, lambda n, r: s.surf(n, r, 0.9), [(at(42) - 1, -52), (at(42, 2), -38), (END, -41), (END + 6, -70)], (0.8, 2.0))
    do("a boat at its rope, at night", at(42, 0.5), END + 6, lambda r: hull(END + 6 - at(42, 0.5), r), -44, (1.0, 2.0))
    air("the owl again", at(42, 2), END + 6, lambda n, r: owl(n, r, 140), -42, (0.3, 2.5))
    air("frogs, far off", at(42, 1), END + 7, lambda n, r: frogs(n, r, 4), [(at(42, 1), -62), (at(42, 6), -47), (END, -46), (END + 7, -75)], (1.0, 3.0))


# Small scenes -------------------------------------------------------------------------------------------------


def _one(seconds, when, x, pan):
    bed = Bed(seconds)
    bed.put(when, x, pan)
    return bed.dry


def _two(seconds, a, ta, pa, b, tb, pb):
    bed = Bed(seconds)
    bed.put(ta, a, pa)
    bed.put(tb, b, pb)
    return nearby(bed.dry, 14, 0.4, 0.2)


def _balls(seconds, rng, room):
    bed = Bed(seconds)
    for when, g in ((0.3, 1.0), (1.05, 0.6), (2.4, 0.45)):
        bed.put(when, s.ball(rng), 0.5, g)
    return lowpass(within(bed.dry, room), 2400, 1)


def _clock(seconds, rng):
    bed = Bed(seconds)
    for k in range(int(seconds)):
        bed.put(k + 0.2, s.tick(rng, k % 2 == 1, 0.8), 0.0, rng.uniform(0.86, 1.08))
    return bed.dry + 0.6 * within(bed.dry, chamber("tower", (4, 4, 5), 0.8, away=1.5, bright=0.6, level=-4))


def _kitchen(seconds, rng):
    bed = Bed(seconds)
    for k in range(int(seconds) + 1):
        bed.put(k * 1.0 + 0.1, lowpass(s.tick(rng, k % 2 == 1, 0.2), 1800, 1), 0.4, 0.5)
    t = 0.7
    while t < seconds - 0.3:
        n = 2600
        x = np.sin(TAU * np.cumsum(np.linspace(900, 1500, n)) / FS) * np.exp(-np.arange(n) / FS / 0.012)
        bed.put(t, x.astype("f"), -0.3, rng.uniform(0.6, 1.0))
        t += rng.uniform(1.5, 1.9)
    return bed.dry + within(bed.dry, s.passage())


def _car(seconds, rng, close, metres):
    """A small four-cylinder car in second gear."""
    t = clock(seconds)
    along = (t - close) * 8.5
    away = np.sqrt(along**2 + metres**2)
    f = 41 * (1 + 0.02 * drift(t, 0.6, rng)) * 340 / (340 + along * 8.5 / away)
    phase = np.cumsum(f) / FS
    y = np.zeros(len(t))
    for h in range(1, 40):
        y += np.cos(TAU * h * phase * (0.5 if h % 3 == 0 else 1.0) + rng.uniform(0, TAU)) * h**-0.8 * np.exp(-h * 41 / 900) * (1 + 0.35 * drift(t, 9, rng))
    tyres = lowpass(rng.standard_normal(len(t), dtype="f"), 1400, 1)
    y = (y / np.std(y) + 0.7 * tyres / np.std(tyres)) * metres / away
    pan = np.clip(along / 25, -0.8, 0.8) * -1
    return np.stack([y * np.sqrt(0.5 - 0.5 * pan), y * np.sqrt(0.5 + 0.5 * pan)]).astype("f")


def _crowd(seconds, rng, people, pace=106):
    """Several people walking, none in step, some in heels."""
    bed = Bed(seconds)
    for k in range(people):
        a = rng.uniform(-0.8, 0.8)
        s.walk(bed, rng, rng.uniform(0, 0.8), seconds - 0.3, (a, np.clip(a + rng.uniform(-0.6, 0.6), -0.9, 0.9)), pace * rng.uniform(0.9, 1.1), "tile", rng.uniform(0.6, 1.2), rng.uniform(0.4, 1.0))
    return nearby(bed.dry, 12, 0.35, 0.1)


def _of(name):
    """The part of a raid shot that the film uses, heard from where its camera stands."""
    import raidplan
    import raidsound

    spec = next(q for q in lago.FILM if q["shot"] == name)
    whole = next(q for q in raidplan.SHOTS if q["shot"] == spec["of"])
    a = round(spec["skip"] * FS)
    return raidsound.shot(whole)[:, a : a + round(spec["seconds"] * FS)]


def _raid(seconds, rng):
    """Many engines a long way up, all a little out with one another."""
    t = clock(seconds)
    out = np.zeros((2, len(t)))
    for _ in range(9):
        f = rng.uniform(46, 54) * (1 + 0.006 * drift(t, 0.3, rng))
        phase, side = np.cumsum(f) / FS, rng.uniform(-0.7, 0.7)
        y = sum(np.cos(TAU * h * phase + rng.uniform(0, TAU)) * h**-0.9 for h in range(1, 9)) * (1 + 0.3 * drift(t, 0.4, rng))
        out += y * np.array([[np.sqrt(0.5 - 0.5 * side)], [np.sqrt(0.5 + 0.5 * side)]])
    return lowpass(out.astype("f"), 330, 2)


def living():
    return s.chamber("living room", (4.2, 7.6, 3.9), 0.55, away=2.7, bright=0.5, level=-6)


def _wireless(seconds, rng, room):
    """A valve set left on after the news: hum, the wash of a far station fading in and out, a crackle now and then. No voice."""
    n = round(seconds * s.FS)
    t = np.arange(n) / s.FS
    hum = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in ((50, 0.5, 0.2), (100, 1.0, 1.1), (200, 0.32, 0.4), (300, 0.16, 2.0)))
    wash = s.highpass(lowpass(rng.normal(size=n), 2600, 2), 420, 2)
    wash *= 0.55 + 0.45 * np.sin(2 * np.pi * 0.17 * t + 0.8) * np.sin(2 * np.pi * 0.071 * t + 2.0)
    pitch = 1120 + 60 * np.sin(2 * np.pi * 0.09 * t) + 14 * np.sin(2 * np.pi * 0.41 * t + 1)
    whistle = np.sin(2 * np.pi * np.cumsum(pitch) / s.FS) * (0.4 + 0.6 * np.sin(np.pi * 0.11 * t) ** 2)
    crack = np.zeros(n)
    for when in np.sort(rng.uniform(0.3, max(0.4, seconds - 0.3), max(1, round(seconds * 1.3)))):
        i, k = int(when * s.FS), int(rng.uniform(0.004, 0.02) * s.FS)
        k = min(k, n - i)
        crack[i:i + k] += rng.normal(size=k) * np.exp(-np.arange(k) / (k * 0.25)) * rng.uniform(0.5, 1.6)
    x = 0.10 * hum + 0.30 * wash / max(1e-9, np.sqrt(np.mean(wash ** 2))) + 0.045 * whistle + 0.6 * s.highpass(crack, 700, 1)
    # A small loudspeaker behind cloth.
    x = lowpass(s.highpass(x, 90, 1), 3400, 2)
    x = np.stack([0.9 * x, 0.7 * x]).astype("f")   # it stands a little to the left
    return x + 0.6 * within(x, room)


def _bells(seconds, rng):
    """Two small village bells from over the hill, rung by hand, neither quite in time."""
    bed = Bed(seconds)
    for f0, gap, pan, g in ((523, 0.92, -0.35, 1.0), (622, 0.71, 0.4, 0.8)):
        t = rng.uniform(0, 0.4)
        while t < seconds - 0.3:
            n = round(2.6 * FS)
            ti = np.arange(n) / FS
            y = sum(a * np.exp(-6.9 * ti / fall) * np.sin(TAU * f0 * r * ti + rng.uniform(0, TAU)) for r, a, fall in ((0.5, 0.5, 5), (1, 1.0, 3.2), (1.19, 0.6, 2.6), (1.5, 0.3, 2), (2.0, 0.7, 1.7), (2.74, 0.3, 1.0), (3.76, 0.15, 0.6)))
            bed.put(t, (y * ramp(ti / 0.002) * ramp((2.6 - ti) / 0.4)).astype("f"), pan, g * rng.uniform(0.7, 1.05))
            t += gap * rng.uniform(0.93, 1.09)
    return distance(bed.dry, 420, rng) + 0.5 * within(lowpass(bed.dry, 1500, 1), chamber("valley", (120, 260, 90), 2.8, away=60, bright=0.35, level=-2))


def _flag(seconds, rng):
    """Bunting cracking in the wind, slower as it comes down, and the rope against the mast."""
    t, out = clock(seconds), np.zeros(round(seconds * FS), "f")
    when = 0.2
    while when < seconds - 0.4:
        slow = 1 + 1.4 * ramp((when - 3.0) / 4.0)
        n = round(rng.uniform(0.05, 0.12) * FS)
        x = rng.standard_normal(n, dtype="f") * np.exp(-np.arange(n) / FS / rng.uniform(0.012, 0.03)) * ramp(np.arange(n) / FS / 0.004)
        i = round(when * FS)
        out[i : i + n] += (x * rng.uniform(0.4, 1.0) / slow)[: len(out) - i]
        when += rng.uniform(0.09, 0.22) * slow
    cloth = lowpass(out, 1500, 1) - lowpass(out, 160, 1)
    taps = s.halyards(seconds, rng, [(0.7, 3, 0.8), (3.1, 2, 0.7), (5.2, 4, 1.0), (7.4, 2, 0.6)], 1.02, 0.15, 12)
    m = min(len(t), taps.shape[1])
    return np.stack([cloth, np.roll(cloth, 60)])[:, :m] * 1.0 + 0.5 * taps[:, :m] / (np.std(taps) + 1e-9) * np.std(cloth)


def frogs(seconds, rng, how_many):
    """Marsh frogs calling across the reeds: a run of quick pulses, two voices in the throat, and each answering the last."""
    bed = Bed(seconds)
    for k in range(how_many):
        pitch, rate, away, side = rng.uniform(0.85, 1.2), rng.uniform(17, 24), rng.uniform(0.25, 1.0) ** 1.5, rng.uniform(-0.9, 0.9)
        t = rng.uniform(0, 3.0)
        while t < seconds - 1.2:
            for _ in range(rng.integers(1, 5)):
                long = rng.uniform(0.35, 0.75)
                if t + long > seconds - 0.2:
                    break
                ti = clock(long)
                beat = np.cumsum(rate * (1 + 0.10 * ti / long + 0.02 * drift(ti, 5, rng))) / FS
                open_ = np.clip(np.sin(TAU * beat), 0, 1) ** 1.6 * ramp(ti / 0.06) * ramp((long - ti) / 0.09)
                hiss = rng.standard_normal(len(ti), dtype="f")
                y = open_ * sum(g * np.sin(TAU * np.cumsum(f * pitch * (1 + 0.02 * open_)) / FS + 1.1 * lowpass(hiss, 500, 1)) for f, g in ((640, 0.5), (1450, 1.0), (2350, 0.55)))
                bed.put(t, lowpass(y.astype("f"), 3800 * (0.4 + 0.6 * away), 1), side, away * rng.uniform(0.7, 1.0))
                t += long + rng.uniform(0.12, 0.3)
            t += rng.uniform(1.0, 4.5)
    return distance(bed.dry, 45, rng)


def owl(seconds, rng, metres):
    """A scops owl: one soft whistle, a little under three seconds apart, all night."""
    bed, t = Bed(seconds), rng.uniform(0.8, 1.8)
    while t < seconds - 0.6:
        ti = clock(0.30)
        f = 1290 * (1 + 0.035 * np.exp(-ti / 0.05) - 0.03 * ti / 0.3)
        a = ramp(ti / 0.035) * ramp((0.30 - ti) / 0.13)
        y = np.sin(TAU * np.cumsum(f) / FS) + 0.05 * np.sin(2 * TAU * np.cumsum(f) / FS)
        bed.put(t, (y * a).astype("f"), 0.45, rng.uniform(0.85, 1.05))
        t += rng.normal(2.75, 0.12)
    return distance(bed.dry, metres, rng) + 0.35 * within(bed.dry, chamber("valley", (120, 260, 90), 2.8, away=60, bright=0.35, level=-2))


def crickets(seconds, rng):
    """A few crickets in the grass, each with its own pitch and its own time."""
    out, t = np.zeros((2, round(seconds * FS)), "f"), clock(seconds)
    for _ in range(5):
        f, rate, side, loud = rng.uniform(4300, 4900), rng.uniform(2.0, 2.9), rng.uniform(-0.9, 0.9), rng.uniform(0.2, 1.0)
        when = (np.cumsum(rate * (1 + 0.03 * drift(t, 0.4, rng))) / FS + rng.uniform()) % 1.0
        chirp = sum(np.exp(-(((when - 0.10 - 0.085 * k) / 0.022) ** 2)) for k in range(3))
        y = np.sin(TAU * f * t + rng.uniform(0, TAU)) * chirp * loud
        out += (y * np.array([[np.sqrt(0.5 - 0.5 * side)], [np.sqrt(0.5 + 0.5 * side)]])).astype("f")
    return out


def hull(seconds, rng):
    """A wooden boat at its mooring: water slapping under the bow, and the rope taking the strain."""
    bed, t = Bed(seconds), rng.uniform(0.6, 1.4)
    while t < seconds - 1.2:
        n = round(rng.uniform(0.10, 0.22) * FS)
        x = lowpass(rng.standard_normal(n, dtype="f"), rng.uniform(350, 900), 2) * np.exp(-np.arange(n) / FS / 0.05) * ramp(np.arange(n) / FS / 0.012)
        bed.put(t, x, rng.uniform(-0.3, 0.1), rng.uniform(0.6, 1.0) * 2.0)
        if rng.uniform() < 0.35:
            long = rng.uniform(0.5, 0.9)
            ti = clock(long)
            stick = np.cumsum(rng.uniform(26, 40) * (1 + 0.5 * np.sin(np.pi * ti / long))) / FS % 1.0
            y = np.exp(-stick * 9) * (1 + 0.4 * drift(ti, 20, rng)) * np.sin(np.pi * ti / long) ** 2
            y = lowpass(y.astype("f"), 1500, 1) - lowpass(y.astype("f"), 260, 1)
            bed.put(t + rng.uniform(0.2, 0.5), y, 0.2, 0.5)
        t += rng.uniform(0.7, 2.1)
    return nearby(bed.dry, 9, 0.4, -0.2)


def cups(seconds, rng):
    """Somebody clearing a café table: cups into saucers, a spoon."""
    bed, t = Bed(seconds), 0.4
    while t < seconds - 0.8:
        for _ in range(rng.integers(1, 4)):
            ti, f0 = clock(0.35), rng.uniform(2100, 3300)
            y = sum(g * np.exp(-ti / fall) * np.sin(TAU * f0 * r * ti + rng.uniform(0, TAU)) for r, g, fall in ((1, 1, 0.045), (1.58, 0.6, 0.03), (2.24, 0.45, 0.022), (2.92, 0.25, 0.014)))
            bed.put(t, (y * ramp(ti / 0.0006)).astype("f"), rng.uniform(0.2, 0.6), rng.uniform(0.3, 1.0))
            t += rng.uniform(0.06, 0.28)
        t += rng.uniform(1.1, 3.0)
    return nearby(bed.dry, 10, 0.4, 0.3)


def crates(seconds, rng):
    """The market at work, out of sight: wooden boxes set down on cement."""
    bed, t = Bed(seconds), 0.8
    while t < seconds - 1.0:
        for k in range(rng.integers(1, 3)):
            ti = clock(0.28)
            y = sum(g * np.exp(-ti / fall) * np.sin(TAU * f * rng.uniform(0.94, 1.06) * ti) for f, g, fall in ((170, 1.0, 0.045), (310, 0.8, 0.035), (540, 0.5, 0.022), (910, 0.3, 0.015)))
            y = y + 0.7 * lowpass(rng.standard_normal(len(ti), dtype="f"), 2200, 1) * np.exp(-ti / 0.018)
            bed.put(t + 0.17 * k, (y * ramp(ti / 0.001)).astype("f"), rng.uniform(-0.5, 0.5), rng.uniform(0.5, 1.0))
        t += rng.uniform(2.2, 4.6)
    return bed.dry


def main(words):
    if not words or words[0].startswith("-"):
        sys.exit(__doc__)
    s.CUES.clear()
    score()
    path = words[0]
    part = "--part" in words
    low, high = (float(words[words.index("--part") + 1]), float(words[words.index("--part") + 2])) if part else (0.0, LENGTH)
    stems = s.render(LENGTH, low, high)
    n = round(LENGTH * FS)
    power, blocks = 0.0, np.zeros(-(-n // 480), "f")
    for i, j in s.pieces(n):
        mix = sum(x[:, i:j] for x in stems.values())
        power += np.sum(mix.astype("d") ** 2)
        blocks[i // 480 : -(-j // 480)] = np.pad(np.abs(mix).max(0), (0, -(j - i) % 480)).reshape(-1, 480).max(1)
    lift = 1.7 if part else 0.055 / np.sqrt(power / (2 * n))
    keep = s.hold_back((blocks * lift, n), 0.55) * np.ones(n, "f") * np.float32(lift)
    a, b = (round(t * FS) for t in SILENCE)
    m = round(0.006 * FS)
    keep[a:b] = 0
    keep[a - m : a] *= ramp(np.arange(m, 0, -1) / m).astype("f")
    keep[b : b + 24000] *= ramp(np.arange(24000) / 24000).astype("f")
    first, last = round(low * FS), round(high * FS)
    names = list(stems) if "--stems" in words else []
    for k, name in enumerate(["", *names]):
        x = stems[name] if name else next(iter(stems.values()))
        out = np.memmap(s.tempfile.TemporaryFile(), "f4", "w+", shape=x.shape)
        for i, j in s.pieces(n):
            out[:, i:j] = (x[:, i:j] if name else sum(y[:, i:j] for y in stems.values())) * keep[i:j]
        s.save(path if not name else path.removesuffix(".wav") + f"-{name}.wav", out[:, first:last], 1 + k)
        if not name:
            rms, peak = s.loudness(out[:, first:last])
            print(f"{(last - first) / FS:.2f} s, RMS {rms:.1f} dBFS, peak {peak:.1f} dBFS, raised {20 * np.log10(lift):.1f} dB")


if __name__ == "__main__":
    main(sys.argv[1:])
