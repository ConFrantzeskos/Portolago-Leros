"""The old field terraces on the hills round the bay: dry stone walls along the slope, each holding a strip of earth.

Sources: a photograph of the bay from the eastern shore, 1913 (hills striped with walls from the plain to the crests, single bushes between);
air photograph G 6106/D1, August 1943 (the same lines along the contours, thickest on the flanks of the gullies, thin on the spurs).
Measured in neither: the height of a wall and the step from one to the next. They are inferred, about a metre and about three metres of rise.

terraces.npz holds what was measured there, a value for every 24 metres of the hills' box: 0 no lines along the slope, 200 nothing else, 255 not in the picture or in shade.

hills.shape calls trace() once the ground has its form; hills.build calls build(), and lift() for all that grows on the strips."""

from pathlib import Path

import numpy as np

RISE = 3.0        # metres of height from one wall to the next
WALL = 1.15       # and how much of that the wall holds back
FLAT = 0.35       # a strip keeps this much of the slope it was cut from


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def trace(h, rock, wet, free, seen, noise, blur, cell):
    """h: the ground; rock, wet, free: how much of each, 0 to 1; seen: where a wall can be seen at all. noise(metres, octaves) and blur(field, cells) come from hills.
    Returns the fields and lines that build() and lift() need."""
    level = blur(h, 2.5) + 1.6 * noise(170, 2)
    gy, gx = np.gradient(blur(h, 3.0), cell)
    slope = np.hypot(gx, gy)
    soil = smooth((slope - 0.07) / 0.07) * smooth((0.62 - slope) / 0.16) * smooth((0.50 - rock) / 0.25) * smooth((free - 0.35) / 0.4) * smooth((h - 3.0) / 3.0)
    loose = 0.55 * noise(120, 4) + 0.20 * noise(26, 3)
    kept = smooth((0.42 + 0.75 * np.clip(wet, 0, 1) + loose) / 0.55)
    # Where the picture of 1943 shows the slope, it decides.
    seen43 = np.load(Path(__file__).with_name("terraces.npz"))["seen"]
    j, i = np.minimum(np.arange(h.shape[0]) // 8, seen43.shape[0] - 1), np.minimum(np.arange(h.shape[1]) // 8, seen43.shape[1] - 1)
    known = blur((seen43 < 255)[j][:, i].astype(np.float32), 5)
    lines = blur(np.where(seen43 < 255, seen43 / 200.0, 0)[j][:, i].astype(np.float32), 5) / np.maximum(known, 0.05)
    known = smooth((known - 0.25) / 0.5)
    kept = kept * (1 - known) + known * smooth((lines + 0.35 * loose - 0.12) / 0.45)
    tall = (WALL * soil * kept).astype(np.float32)

    H, W = h.shape
    a, b, c, d = level[:-1, :-1], level[:-1, 1:], level[1:, 1:], level[1:, :-1]
    low, high = np.minimum(np.minimum(a, b), np.minimum(c, d)), np.maximum(np.maximum(a, b), np.maximum(c, d))
    k = np.floor(high / RISE)
    j, i = np.nonzero((k * RISE > low) & seen[:-1, :-1] & (tall[:-1, :-1] > 0.10))
    at, one = k[j, i] * RISE, k[j, i].astype(np.int64)

    def edge(j0, i0, j1, i1, key):
        p, q = level[j0, i0], level[j1, i1]
        cut = (p < at) != (q < at)
        t = np.where(cut, (at - p) / np.where(cut, q - p, 1), 0)
        return cut, np.stack([i0 + (i1 - i0) * t, j0 + (j1 - j0) * t], 1), key * 4096 + one + 512

    sides = [edge(j, i, j, i + 1, j * W + i), edge(j, i + 1, j + 1, i + 1, H * W + j * W + i + 1), edge(j + 1, i, j + 1, i + 1, (j + 1) * W + i), edge(j, i, j + 1, i, H * W + j * W + i)]
    cut = np.stack([s[0] for s in sides], 1)
    good = cut.sum(1) == 2
    order = np.argsort(~cut[good], axis=1, kind="stable")[:, :2]
    points, keys = np.stack([s[1] for s in sides], 1)[good], np.stack([s[2] for s in sides], 1)[good]
    row = np.arange(len(points))
    ends = np.stack([keys[row, order[:, n]] for n in (0, 1)], 1)
    where = np.stack([points[row, order[:, n]] for n in (0, 1)], 1)
    _, first, line = np.unique(ends, return_index=True, return_inverse=True)
    return dict(tp=where.reshape(-1, 2)[first].astype(np.float32), te=line.reshape(-1, 2).astype(np.int32), tl=level.astype(np.float32), tt=tall.astype(np.float16), tb=np.clip(blur(h, 4) - h, -0.9, 1.1).astype(np.float16), ts=slope.astype(np.float16))


def _at(field, p):
    """A field read between its points, at p in cells."""
    H, W = field.shape
    i, j = np.clip(p[:, 0], 0, W - 1.001), np.clip(p[:, 1], 0, H - 1.001)
    a, b = i.astype(int), j.astype(int)
    u, v = i - a, j - b
    return (field[b, a] * (1 - u) + field[b, a + 1] * u) * (1 - v) + (field[b + 1, a] * (1 - u) + field[b + 1, a + 1] * u) * v


def lift(q, points, box, cell):
    """How much higher the earth lies behind a wall than the bare slope did, at x, y of the grid."""
    p = (points[:, :2] - np.array(box[:2])) / cell
    inside = (p[:, 0] >= 0) & (p[:, 1] >= 0) & (p[:, 0] < q["tt"].shape[1] - 1) & (p[:, 1] < q["tt"].shape[0] - 1)
    level, tall, even, slope = (_at(q[k].astype(np.float32), p) for k in ("tl", "tt", "tb", "ts"))
    slope = np.maximum(slope, 0.05)
    tall = np.where(tall > 0.05, np.maximum(tall + even * np.minimum(tall, 1), 0.0), 0.0)
    back = (level - np.floor(level / RISE) * RISE) / slope
    return np.where(inside, tall * np.clip(1 - back / reach(tall, slope), 0, 1), 0.0)


def reach(tall, slope):
    return np.clip(np.minimum(tall / ((1 - FLAT) * slope), 0.85 * RISE / slope), 1.0, 14.0)


def masonry():
    """Limestone picked off the field and laid without mortar. The stones are a scanned rubble wall, turned to the grey of these hills, black in the gaps."""
    import fetch
    import materials as M

    fetch.surface("broken_wall", M.ASSETS)
    t = M.Tree("Terrace wall")
    at = t.place()
    face, _, high = t.scan("broken_wall", 2.7)
    big, fine = t.noise(at, 0.30, 4, 0.6), t.noise(at, 5, 5, 0.7)
    stone = t.tinted("broken_wall", M.srgb("7e7665"), 1.25, face)
    stone = t.mix(stone, M.srgb("8a7450"), t.ramp(big.outputs[0], 0.50, 0.80))
    stone = t.mix(stone, t.mix((0.62, 0.61, 0.58, 1), (1.10, 1.09, 1.06, 1), t.ramp(fine.outputs[0], 0.36, 0.62)), 0.8, "MULTIPLY")
    stone = t.mix(stone, t.mix((0.12, 0.11, 0.09, 1), (1, 1, 1, 1), t.ramp(high, 0.16, 0.40)), 1.0, "MULTIPLY")
    s = t.shader(None, 0.94)
    t.links.new(stone, s.inputs["Base Color"])
    t.link(t.bump(high, 1.0, 0.12), s.inputs["Normal"])
    return t.mat


def build(q, height, box, cell, earth, group):
    """height: the ground as drawn, in the cells of the box. earth: the hills' own material. Two meshes: the walls and the strips behind them."""
    import bpy

    p, e = q["tp"].astype(float), q["te"]
    level = q["tl"]
    gy, gx = np.gradient(level)
    n = np.stack([_at(gx, p), _at(gy, p)], 1)
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    tall, slope = _at(q["tt"].astype(np.float32), p), np.maximum(_at(q["ts"].astype(np.float32), p), 0.05)
    # A wall is built level: taller across a hollow, lower over a rise.
    tall = np.maximum(tall + _at(q["tb"].astype(np.float32), p) * np.minimum(tall, 1), 0.05)
    r = np.random.default_rng(1913)
    crown = tall * (1 + 0.10 * r.standard_normal(len(p))) - 0.25 * (r.random(len(p)) < 0.05)      # a stone or two has come off the top here and there
    far = reach(tall, slope)
    away = lambda m: p + n * (np.broadcast_to(m, len(p)) / cell)[:, None]
    g = lambda m: _at(height, away(m))
    foot, end = g(0.0), g(0.55 + far) - 0.08
    top = foot + crown
    half = 0.55 + 0.45 * far
    rows = [(-0.05, np.minimum(foot, g(-0.3)) - 0.45), (0.10, top), (0.10, top), (0.55, top - 0.02), (0.52, top - 0.10), (half, np.maximum((top - 0.10) * 0.55 + end * 0.45, g(half) - 0.03)), (0.55 + far, end)]
    v = np.stack([np.column_stack([away(m) * cell + np.array(box[:2]), z]) for m, z in rows], 1)
    run = p[e[:, 1]] - p[e[:, 0]]
    turn = run[:, 0] * n[e[:, 0], 1] - run[:, 1] * n[e[:, 0], 0] < 0
    a, b = np.where(turn, e[:, 1], e[:, 0]), np.where(turn, e[:, 0], e[:, 1])
    for name, first, last, mat in (("Hills terraced • walls", 0, 3, masonry()), ("Hills terraced • earth", 4, 6, earth)):
        k = last - first + 1
        me = bpy.data.meshes.new(name)
        me.vertices.add(k * len(p))
        me.vertices.foreach_set("co", v[:, first : last + 1].reshape(-1, 3).astype(np.float32).ravel())
        f = np.concatenate([np.stack([a * k + m, b * k + m, b * k + m + 1, a * k + m + 1], 1) for m in range(k - 1) if (first, m) != (0, 1)]).astype(np.int32)      # face and coping meet in a hard edge: a shared one drags the stones upwards
        me.loops.add(4 * len(f))
        me.loops.foreach_set("vertex_index", f.ravel())
        me.polygons.add(len(f))
        me.polygons.foreach_set("loop_start", np.arange(0, 4 * len(f), 4, dtype=np.int32))
        me.update(calc_edges=True)
        if first == 4:
            me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
            ones = np.ones(k * len(p), np.float32)
            for what, value in (("rock", 0.0), ("wet", 0.15), ("open", 1.0)):
                me.attributes.new(what, "FLOAT", "POINT").data.foreach_set("value", ones * value)
        me.materials.append(mat)
        group.objects.link(bpy.data.objects.new(name, me))
    long = np.linalg.norm(run, axis=1).sum() * cell / 1000
    ends = np.column_stack([away(0.32) * cell + np.array(box[:2]), top])
    print(f"TERRACES {len(e)} pieces, {long:.0f} km of wall, median height {np.median(tall):.2f} m", flush=True)
    return ends[e[:, 0]], ends[e[:, 1]]      # the crown of every piece, from one end to the other
