"""Shape the open hills round the bay: gullies, limestone crags and scrub, where the survey gives only smooth ground.

    hills.measure(scene, shots, folder)                                write down the ground, what stands on it, and where the cameras go (inside Blender)
    python hills.py ground.npz footprints.npy eyes.json hills.npz      work out the shape (NumPy, Numba, SciPy)
    hills.build(scene, "hills.npz")                                    put it in the town (inside Blender)

town.py does the first on its way, and the last if it finds hills.npz beside the town.

The height data has a point every 25 metres or so. What lies between them is invented here, to match photographs taken
from the quay: grey crags along the crests, brown gullied slopes below, dots of scrub, thicker where water gathers.
The large form, the shore and every place where something is built stay as surveyed.
"""

import json
import sys
from pathlib import Path

import numpy as np

import terraces

CELL = 3.0
MIDDLE = 2760.0, -3950.0   # the quay
BOX = 700.0, -7900.0, 5200.0, -500.0


def shape(ground, stands, eyes, out):
    from numba import njit, prange
    from scipy import ndimage as nd

    x0, y0, x1, y1 = BOX
    W, H = int((x1 - x0) / CELL) + 1, int((y1 - y0) / CELL) + 1

    @njit(cache=True)
    def raster(v, f, z):
        for t in range(len(f)):
            a, b, c = v[f[t, 0]], v[f[t, 1]], v[f[t, 2]]
            ax, ay, bx, by, cx, cy = (a[0] - x0) / CELL, (a[1] - y0) / CELL, (b[0] - x0) / CELL, (b[1] - y0) / CELL, (c[0] - x0) / CELL, (c[1] - y0) / CELL
            area = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(area) < 1e-9:
                continue
            i0, i1 = max(0, int(np.ceil(min(ax, bx, cx)))), min(W - 1, int(np.floor(max(ax, bx, cx))))
            j0, j1 = max(0, int(np.ceil(min(ay, by, cy)))), min(H - 1, int(np.floor(max(ay, by, cy))))
            for j in range(j0, j1 + 1):
                for i in range(i0, i1 + 1):
                    p = ((bx - i) * (cy - j) - (cx - i) * (by - j)) / area
                    q = ((cx - i) * (ay - j) - (ax - i) * (cy - j)) / area
                    r = 1 - p - q
                    if p >= -1e-6 and q >= -1e-6 and r >= -1e-6:
                        z[j, i] = max(z[j, i], p * a[2] + q * b[2] + r * c[2])

    @njit(cache=True)
    def carve(h, order, k):
        """One step of rain: water runs to the lowest neighbour, gathers, and cuts."""
        n = len(order)
        flow, to, drop = np.ones(n, np.float32), np.full(n, -1, np.int32), np.zeros(n, np.float32)
        f = h.ravel()
        for q in range(n):
            j, i = q // W, q % W
            if j == 0 or i == 0 or j == H - 1 or i == W - 1:
                continue
            for dj in (-1, 0, 1):
                for di in (-1, 0, 1):
                    if dj or di:
                        s = (f[q] - f[q + dj * W + di]) / (CELL * (1.4142 if dj and di else 1.0))
                        if s > drop[q]:
                            drop[q], to[q] = s, q + dj * W + di
        for q in order:
            if to[q] >= 0:
                flow[to[q]] += flow[q]
        for q in range(n):
            if to[q] >= 0 and f[q] > 1.0:
                f[q] -= min(k * np.sqrt(flow[q]) * drop[q], 0.35 * drop[q] * CELL)
        return flow.reshape(H, W)

    @njit(cache=True, parallel=True)
    def seen(z, eyes, step):
        """Which cells can be seen from any of the cameras."""
        out = np.zeros((H, W), np.uint8)
        for j in prange(H):
            for i in range(W):
                for e in range(len(eyes)):
                    ex, ey, ez = (eyes[e, 0] - x0) / CELL, (eyes[e, 1] - y0) / CELL, eyes[e, 2]
                    dx, dy = i - ex, j - ey
                    n = int(max(abs(dx), abs(dy)) / step)
                    if n < 2:
                        out[j, i] = 1
                        break
                    top, clear = z[j, i] + 2.5, True
                    for s in range(1, n - 1):
                        t = s / n
                        a, b = int(ex + dx * t), int(ey + dy * t)
                        if 0 <= a < W and 0 <= b < H and z[b, a] > ez + (top - ez) * t:
                            clear = False
                            break
                    if clear:
                        out[j, i] = 1
                        break
        return out

    z = np.full((H, W), -20.0)
    g = np.load(ground)
    raster(g["v"].astype(np.float64), g["f"].astype(np.int64), z)
    z = z.astype(np.float32)
    rng = np.random.default_rng(38)

    def noise(metres, octaves=4, rough=0.5, ridged=False):
        total, amount, size = np.zeros((H, W), np.float32), 1.0, metres
        for _ in range(octaves):
            n = max(3, int(np.ceil(H * CELL / size)) + 4), max(3, int(np.ceil(W * CELL / size)) + 4)
            grid = rng.standard_normal(n, dtype=np.float32)
            jj, ii = np.mgrid[0:H, 0:W].astype(np.float32) * (CELL / size)
            layer = nd.map_coordinates(grid, [jj + 1.3, ii + 1.7], order=3, mode="nearest")
            total += amount * ((0.8 - np.abs(layer)) * 1.4 if ridged else layer)
            amount, size = amount * rough, size / 2.03
            if size < 2 * CELL:
                break
        return total

    # Nothing moves near what is built, by the sea or at the edge of the piece.
    held = np.zeros((H, W), bool)
    for a, b, c, d in np.load(stands):
        i0, i1, j0, j1 = (a - x0) / CELL, (c - x0) / CELL, (b - y0) / CELL, (d - y0) / CELL
        if i1 >= 0 and j1 >= 0 and i0 < W and j0 < H and (i1 - i0) < 120 and (j1 - j0) < 120:
            held[max(0, int(j0)) : int(j1) + 2, max(0, int(i0)) : int(i1) + 2] = True
    away = nd.distance_transform_edt(~held) * CELL
    smooth = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    jj, ii = np.mgrid[0:H, 0:W]
    rim = np.minimum(np.minimum(ii, W - 1 - ii), np.minimum(jj, H - 1 - jj)) * CELL
    w = smooth((away - 18) / 80) * smooth((z - 1.2) / 5) * smooth(rim / 150)

    soft = nd.gaussian_filter(z, 4)
    gy, gx = np.gradient(soft, CELL)
    slope = np.hypot(gx, gy)
    crest = nd.gaussian_filter(soft - nd.gaussian_filter(soft, 45), 3)  # above what lies round it
    high = z / np.maximum(20, nd.maximum_filter(soft[::8, ::8], 75).repeat(8, 0).repeat(8, 1)[:H, :W])
    h = z + (1.0 + 9 * np.clip(slope, 0, 0.7)) * (0.30 * noise(130, 5, 0.52) + 0.42 * noise(90, 4, 0.5, True))
    flow = None
    for step in range(26):
        flow = carve(h, np.argsort(-h, axis=None, kind="stable").astype(np.int64), 0.016)
        h = 0.93 * h + 0.07 * nd.uniform_filter(h, 3)

    # Limestone: along the crests and on the steepest ground, in beds a few metres deep that break into steps.
    patches = noise(160, 5, 0.6)
    ledges = noise(38, 3, 0.55)
    rock = smooth((0.9 * (high - 0.66) / 0.34 + crest / 15 + 1.2 * (slope - 0.38) + 0.40 * patches + 0.26 * ledges - 0.42) / 1.05)
    bed = 5.5
    lie = h + 0.10 * (ii * CELL) + 0.05 * (jj * CELL) + 1.6 * noise(60, 3)
    k = np.floor(lie / bed)
    part = lie / bed - k
    step = (smooth((part - 0.55) / 0.3) - part) * bed
    h = h + rock * np.clip(slope / 0.35, 0.2, 1) * (0.8 * step + 1.1 * noise(14, 3, 0.55, True))
    d = np.clip(h - z, -16, 12) * w
    h = (z + d).astype(np.float32)

    wet = smooth((np.log2(np.maximum(1, nd.gaussian_filter(np.minimum(flow, 400), 1.2))) - 2.2) / 4.5)
    look = np.array(json.load(open(eyes)), float)
    view = seen(nd.maximum_filter(h, 1), look, 1.0).astype(bool)
    print("land", (z > 1).mean().round(3), "moved", (np.abs(d) > 0.2).mean().round(3), "deepest", d.min().round(1), "highest", d.max().round(1), "seen", (view & (w > 0.02)).mean().round(3), flush=True)

    # Two sheets of ground: a coarse one wherever the shape has changed, and a fine one over it where it is seen.
    def sheet(keep, every, down):
        a = h[::every, ::every] - down
        m = keep[: (a.shape[0] - 1) * every, : (a.shape[1] - 1) * every].reshape(a.shape[0] - 1, every, a.shape[1] - 1, every).any((1, 3))
        j, i = np.nonzero(m)
        corner = np.stack([j * a.shape[1] + i, j * a.shape[1] + i + 1, (j + 1) * a.shape[1] + i + 1, (j + 1) * a.shape[1] + i], 1)
        used, f = np.unique(corner, return_inverse=True)
        f = f.reshape(-1, 4)
        J, I = used // a.shape[1], used % a.shape[1]
        p = np.stack([x0 + I * every * CELL, y0 + J * every * CELL, a[J, I]], 1).astype(np.float32)
        at = np.minimum(J * every, H - 1), np.minimum(I * every, W - 1)
        return p, f.astype(np.int32), rock[at].astype(np.float32), wet[at].astype(np.float32), smooth((w[at] - 0.05) / 0.6).astype(np.float32)

    lie_open = w > 0.012
    close = np.hypot(x0 + ii * CELL - MIDDLE[0], y0 + jj * CELL - MIDDLE[1]) < 2750
    fine = nd.binary_dilation(view & lie_open & close, iterations=3) & lie_open
    A, B = sheet(fine, 1, 0.0), sheet(lie_open, 3, 0.9)

    # Scrub, a bush to every hundred square metres or so.
    n = int(lie_open.sum() * CELL * CELL / 22)
    cells = np.flatnonzero(nd.binary_dilation(view, iterations=4) & (z > 1.8) & (away > 9))
    q = rng.choice(cells, min(n, 4 * len(cells)))
    j, i = q // W, q % W
    drift = smooth((noise(70, 4, 0.6) + 0.2) / 1.6)
    chance = (0.10 + 0.75 * wet[j, i] + 0.42 * drift[j, i]) * (1 - 0.72 * rock[j, i]) * smooth((away[j, i] - 8) / 30) * (1.25 - 0.55 * np.clip(high[j, i], 0, 1))
    good = rng.random(len(q)) < 0.60 * chance * np.where(close[j, i], 1.0, 0.35)
    j, i = j[good] + rng.uniform(-0.5, 0.5, good.sum()), i[good] + rng.uniform(-0.5, 0.5, good.sum())
    size = np.exp(rng.normal(0.08, 0.5, len(j))) * (0.8 + 0.7 * wet[np.clip(j, 0, H - 1).astype(int), np.clip(i, 0, W - 1).astype(int)])
    bush = np.stack([x0 + i * CELL, y0 + j * CELL, nd.map_coordinates(h, [j, i], order=1), size, rng.uniform(0, 2 * np.pi, len(j))], 1).astype(np.float32)
    # Loose rock below the crags.
    q = rng.choice(np.flatnonzero(nd.binary_dilation(view, iterations=4) & (w > 0.3) & (rock > 0.25)), 26000)
    j, i = q // W + rng.uniform(-0.5, 0.5, len(q)), q % W + rng.uniform(-0.5, 0.5, len(q))
    stone = np.stack([x0 + i * CELL, y0 + j * CELL, nd.map_coordinates(h, [j, i], order=1), np.exp(rng.normal(0.1, 0.5, len(j))), rng.uniform(0, 2 * np.pi, len(j))], 1).astype(np.float32)
    # The old field walls. They have their own dice, so that bushes and rocks stay where they were.
    rng = np.random.default_rng(1913)
    walls = terraces.trace(h, rock, wet, w, fine, noise, nd.gaussian_filter, CELL)
    print("fine", len(A[1]), "coarse", len(B[1]), "bushes", len(bush), "rocks", len(stone), flush=True)
    np.savez(out, of=mark(ground), d=d.astype(np.float16), open=np.packbits(lie_open), bush=bush, stone=stone, h=h, **walls, **{f"{k}{n}": v for k, s in (("a", A), ("b", B)) for n, v in zip("vfrwo", s)})


def move(points, d):
    """How far the ground has moved at some points."""
    H, W = d.shape
    i = np.clip((points[:, 0] - BOX[0]) / CELL, 0, W - 1.001)
    j = np.clip((points[:, 1] - BOX[1]) / CELL, 0, H - 1.001)
    a, b = i.astype(int), j.astype(int)
    p, q = i - a, j - b
    out = (d[b, a] * (1 - p) + d[b, a + 1] * p) * (1 - q) + (d[b + 1, a] * (1 - p) + d[b + 1, a + 1] * p) * q
    inside = (points[:, 0] > BOX[0]) & (points[:, 0] < BOX[2]) & (points[:, 1] > BOX[1]) & (points[:, 1] < BOX[3])
    return np.where(inside, out, 0.0)


def surface():
    """Spring on a limestone hill: grey rock with lichen, thin green and straw between, thorny cushions everywhere."""
    import materials as M
    from town import attribute, close_by, hill_look, times

    t = M.Tree("Highland")
    at = t.place()
    big, mid, fine, grit = t.noise(at, 0.012, 5, 0.6), t.noise(at, 0.07, 6, 0.65), t.noise(at, 0.42, 5, 0.7), t.noise(at, 1.7, 4, 0.7)
    earth = t.mix(M.srgb("8a7455"), M.srgb("a08d6a"), t.ramp(fine.outputs[0], 0.35, 0.65))
    grass = t.mix(M.srgb("747349"), M.srgb("968b61"), t.ramp(mid.outputs[0], 0.38, 0.62))
    land = t.mix(earth, grass, t.ramp(big.outputs[0], 0.36, 0.58))
    # Cushions of thyme and burnet, half a metre to two metres across.
    for scale, colour, keep in ((0.55, "66634b", 0.40), (0.24, "5a5a42", 0.30)):
        v = t.add("ShaderNodeTexVoronoi", feature="F1")
        v.inputs["Scale"].default_value = scale
        warp = t.add("ShaderNodeVectorMath", operation="ADD")
        t.link(at, warp.inputs[0])
        t.links.new(fine.outputs["Color"], warp.inputs[1])
        t.link(warp, v.inputs["Vector"])
        spot = t.ramp(v.outputs["Distance"], 0.42, 0.26)
        land = t.mix(land, M.srgb(colour), times(t, spot, times(t, t.ramp(mid.outputs[0], 0.40, 0.56), keep * 2)))
    # At one's feet it is stony soil with last year's straw on it, in the same colours.
    near = close_by(t)
    one, _, low = t.scan("sandy_gravel", 2.3, 0.4)
    two, _, high_ = t.scan("brown_mud_dry", 2.6, 1.1)
    some = t.ramp(grit.outputs[0], 0.44, 0.58)
    soil = t.mix(t.tinted("sandy_gravel", M.srgb("9c8a66"), 1.0, one), t.tinted("brown_mud_dry", M.srgb("8c7c5a"), 1.3, two), some)
    soil = t.mix(soil, t.mix((0.74, 0.78, 0.58, 1), (1.08, 1.06, 1.0, 1), t.ramp(fine.outputs[0], 0.36, 0.60)), 1.0, "MULTIPLY")
    land = t.mix(land, t.mix(soil, land, 0.18), near)
    stone = t.mix(M.srgb("a79c88"), M.srgb("857c6b"), t.ramp(fine.outputs[0], 0.40, 0.60))
    stone = t.mix(stone, M.srgb("655e4e"), t.ramp(grit.outputs[0], 0.56, 0.68))
    # Limestone is never smooth: broken faces from a scanned shore, cracks along the beds, lichen in grey and rust.
    face, _, high = t.scan("coast_sand_rocks_02", 7.5, 0.5)
    lie = t.add("ShaderNodeMapping")
    lie.inputs["Scale"].default_value, lie.inputs["Rotation"].default_value = (1.0, 1.0, 3.2), (0.10, -0.06, 0.0)
    t.link(at, lie.inputs[0])
    crack = t.noise(lie, 0.55, 10, 0.76)
    stone = t.mix(stone, t.tinted("coast_sand_rocks_02", M.srgb("9f9583"), 1.35, face), 0.60)
    stone = t.mix(stone, t.mix((0.40, 0.39, 0.37, 1), (1.14, 1.13, 1.10, 1), t.ramp(crack.outputs[0], 0.38, 0.58)), 0.9, "MULTIPLY")
    stone = t.mix(stone, M.srgb("8f7650"), times(t, t.ramp(mid.outputs[0], 0.56, 0.74), 0.40))
    k = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    k.inputs[1].default_value, k.inputs[2].default_value = 2.0, -1.0
    t.links.new(t.mix(mid.outputs[0], fine.outputs[0], 0.5), k.inputs[0])
    s = t.add("ShaderNodeMath", operation="ADD")
    t.links.new(attribute(t, "rock"), s.inputs[0])
    t.link(k, s.inputs[1])
    bare = t.ramp(s.outputs[0], 0.36, 0.62)
    colour = t.mix(land, stone, bare)
    colour = t.mix(colour, M.srgb("4a4a30"), times(t, attribute(t, "wet"), 0.35))
    # Where it meets the old ground, near anything built, it looks as that does.
    old, bump = hill_look(t, at)
    colour = t.mix(old, colour, attribute(t, "open"))
    b = t.shader(None, 0.95)
    t.links.new(colour, b.inputs["Base Color"])
    # The mask controls strength. If it multiplies height, its own edge stands up as a dark lip around the stone.
    slab = t.bump(high, 1.0, 0.45, bump)
    broken = t.bump(crack.outputs[0], 1.0, 0.32, slab)
    t.links.new(bare, slab.inputs["Strength"])
    t.links.new(bare, broken.inputs["Strength"])
    # Humps a metre across tell from afar. Near by they would stand up like torn turf, and the soil's own grain takes their place.
    away = t.ramp(near, 1.0, 0.0)
    hump, knob = t.bump(fine.outputs[0], 0.8, 1.6, broken), t.add("ShaderNodeBump")
    t.links.new(times(t, away, 0.7), hump.inputs["Strength"])
    knob.inputs["Distance"].default_value = 0.5
    t.links.new(times(t, away, 0.5), knob.inputs["Strength"])
    t.links.new(grit.outputs[0], knob.inputs["Height"])
    t.link(hump, knob.inputs["Normal"], "Normal")
    grain = t.bump(t.mix(low, high_, some), 0.9, 0.016, t.bump(fine.outputs[0], 0.5, 0.10, knob))
    t.links.new(times(t, near, 0.9), grain.inputs["Strength"])
    t.link(grain, b.inputs["Normal"])
    return t.mat


GROUND = "Terrain display", "Southern terrain", "Shoreline"


def measure(scene, shots, folder):
    """Write ground.npz, footprints.npy and eyes.json: the surveyed ground, what stands on it, and every place a camera goes."""
    import reel

    V, F, n, feet = [], [], 0, []
    for o in scene.objects:
        if o.type != "MESH" or not len(o.data.vertices):
            continue
        m = np.array(o.matrix_world)
        if o.name.startswith(GROUND) or (o.parent is None and o.instance_type != "FACES"):
            v = np.empty(3 * len(o.data.vertices), np.float32)
            o.data.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        if o.name.startswith(GROUND):
            o.data.calc_loop_triangles()
            f = np.empty(3 * len(o.data.loop_triangles), np.int32)
            o.data.loop_triangles.foreach_get("vertices", f)
            V.append(v)
            F.append(f.reshape(-1, 3) + n)
            n += len(v)
        elif o.parent is None and o.instance_type != "FACES" and not o.users_collection[0].name.startswith(("01 ", "02 ", "03 ", "04 ")):
            low, high = v.min(0), v.max(0)
            if max(high[0] - low[0], high[1] - low[1]) > 60:   # long things by the points they pass through
                c = np.unique(np.round(v[:, :2] / 4).astype(int), axis=0) * 4.0
                feet.append(np.c_[c, c])
            else:
                feet.append(np.r_[low[:2], high[:2]][None])
    np.savez(folder / "ground.npz", v=np.concatenate(V), f=np.concatenate(F))
    np.save(folder / "footprints.npy", np.concatenate(feet))
    eyes = {}
    for shot in shots.values():
        for t in [k[0] for k in shot.get("keys") or ()] or [0]:
            p = reel.camera(shot, float(t))[9:12]
            if p[2] < 200:
                eyes[round(p[0] / 40), round(p[1] / 40), round(p[2] / 8)] = [float(q) for q in p]
    (folder / "eyes.json").write_text(json.dumps(list(eyes.values())))
    print("GROUND", n, "points;", sum(map(len, feet)), "footprints;", len(eyes), "camera places", flush=True)


def mark(ground):
    """A name for this ground, to the nearest ten centimetres. Shaped hills carry it, so that they are not laid on a town whose slopes have changed since."""
    import hashlib

    return hashlib.sha1(np.round(np.load(ground)["v"], 1).astype(np.float32).tobytes()).hexdigest()


def ready(folder):
    """True if folder holds hills.npz for this piece of ground. If it is missing, or was made for other ground, work it out now: about four minutes.
    It needs a Python with NumPy, Numba and SciPy, which Blender's has not: REEL says where one is, or reelenv/bin/python is looked for."""
    import os
    import subprocess

    made, size = Path(folder) / "hills.npz", tuple(int((BOX[k + 2] - BOX[k]) / CELL) + 1 for k in (1, 0))
    want = mark(Path(folder) / "ground.npz")

    def fits():
        if not made.exists():
            return False
        q = np.load(made)
        return q["d"].shape == size and "tb" in q and "of" in q and str(q["of"]) == want

    if fits():
        return True
    tries = [os.environ.get("REEL")] + [str(p / "reelenv" / "bin" / "python") for p in (Path.cwd(), Path(folder).parent, Path(folder).parent.parent)]
    python = next((p for p in tries if p and Path(p).exists()), None)
    if python:
        print("HILLS are being shaped", flush=True)
        clean = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHONPATH", "PYTHONHOME"))}
        subprocess.run([python, str(Path(__file__).resolve()), "ground.npz", "footprints.npy", "eyes.json", "hills.npz"], cwd=folder, env=clean)
    return fits()


def build(scene, path, group=None):
    """Lay the shaped ground over the old, move what grows on it, and sow the scrub."""
    import bpy
    import shore

    q = np.load(path)
    d = q["d"].astype(np.float32)
    H, W = d.shape
    lies = np.unpackbits(q["open"])[: H * W].reshape(H, W).astype(bool)
    group = group or scene.collection
    mat = surface()
    for name, k in (("Hills shaped • near", "a"), ("Hills shaped • under", "b")):
        v, f = q[k + "v"], q[k + "f"]
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(v))
        me.vertices.foreach_set("co", v.ravel())
        me.loops.add(4 * len(f))
        me.loops.foreach_set("vertex_index", f.ravel())
        me.polygons.add(len(f))
        me.polygons.foreach_set("loop_start", np.arange(0, 4 * len(f), 4, dtype=np.int32))
        me.update(calc_edges=True)
        me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
        for a, n in (("rock", "r"), ("wet", "w"), ("open", "o")):
            me.attributes.new(a, "FLOAT", "POINT").data.foreach_set("value", q[k + n])
        me.materials.append(mat)
        group.objects.link(bpy.data.objects.new(name, me))
    crowns = terraces.build(q, q["h"], BOX, CELL, mat, group)
    walls = {k: q[k] for k in ("tl", "tt", "tb", "ts")}
    lifted = lambda at: terraces.lift(walls, at, BOX, CELL)
    # The old ground goes from under it. What is left of it moves with it, so that the two meet.
    for o in scene.objects:
        if o.type != "MESH":
            continue
        me = o.data
        m = np.array(o.matrix_world)
        if o.name.startswith(("Terrain display", "Southern terrain", "Shoreline")):
            v = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3)
            p = v @ m[:3, :3].T + m[:3, 3]
            v[:, 2] += move(p, d)
            me.vertices.foreach_set("co", v.ravel())
            loops, first, count = np.empty(len(me.loops), np.int32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32)
            me.loops.foreach_get("vertex_index", loops)
            me.polygons.foreach_get("loop_start", first)
            me.polygons.foreach_get("loop_total", count)

            def covered(q):
                i, j = ((q[:, 0] - BOX[0]) / CELL).astype(int), ((q[:, 1] - BOX[1]) / CELL).astype(int)
                inside = (i >= 0) & (j >= 0) & (i < W) & (j < H)
                out = np.zeros(len(q), bool)
                out[inside] = lies[j[inside], i[inside]]
                return out

            whole = np.ones(len(first), bool)
            for n in range(int(count.max())):
                a, b = p[loops[first + np.minimum(n, count - 1)]], p[loops[first + (n + 1) % count]]
                for k in (0.0, 0.25, 0.5, 0.75):
                    whole &= covered(a + (b - a) * k)
            whole &= covered(np.add.reduceat(p[loops], first)[:, :2] / count[:, None])
            drop(me, np.flatnonzero(whole), "FACES")
            me.update()
        elif o.instance_type == "FACES" and len(me.polygons) and o.name.startswith(("Hills", "Rough", "Thicket", "Meadow", "Clump", "Wild", "Near")):
            v = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3)
            loops = np.empty(len(me.loops), np.int32)
            me.loops.foreach_get("vertex_index", loops)
            n = len(me.loops) // len(me.polygons)
            f = loops.reshape(-1, n)
            at = v[f].mean(1) @ m[:3, :3].T + m[:3, 3]
            up = move(at, d) + lifted(at)
            if np.abs(up).max() > 0.02:
                v[f.ravel(), 2] += np.repeat(up, n) / m[2, 2]
                if o.name.startswith("Hills"):   # the new scrub takes the place of the old out on the slopes
                    i, j = np.clip(((at[:, 0] - BOX[0]) / CELL).astype(int), 0, W - 1), np.clip(((at[:, 1] - BOX[1]) / CELL).astype(int), 0, H - 1)
                    gone = lies[j, i] & (np.hypot(at[:, 0] - MIDDLE[0], at[:, 1] - MIDDLE[1]) > 450)
                me.vertices.foreach_set("co", v.ravel())
                if o.name.startswith("Hills") and gone.any():
                    drop(me, np.flatnonzero(gone), "VERTS")
                me.update()
    r = np.random.default_rng(7)
    on_hills = lambda *names: [o for o in scene.objects if o.parent and " • Hills" in o.name and o.name.startswith(names)]
    shrubs, low = on_hills("Mastic"), on_hills("Burnet", "Thyme", "Spurge 1")
    # Goats and ovens kept these hills low: one place in six has a dark mastic, and thorn and thyme cover the rest.
    bush, stones = q["bush"].copy(), q["stone"].copy()
    bush[:, 2] += lifted(bush)
    stones[:, 2] += lifted(stones)
    dark = r.random(len(bush)) < 0.10 + 0.22 * (bush[:, 3] > 1.8)
    # The thorn is sown by the ground: as thick as on the real hills where a camera comes near, thinner and larger where none does.
    v, f = q["av"], q["af"]
    e, w = v[f[:, 1]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 0]]
    up = np.cross(e, w)
    size, middle = np.abs(up[:, 2]), v[f].mean(1)
    facing = up * np.sign(up[:, 2:]) / np.maximum(np.linalg.norm(up, axis=1), 1e-9)[:, None]
    slope = np.hypot(up[:, 0], up[:, 1]) / np.maximum(size, 1e-6)
    stands, far = Path(path).parent / "eyes.json", np.full(len(f), 1e9, np.float32)
    for x, y in {(round(p[0], -1), round(p[1], -1)) for p in json.loads(stands.read_text())} if stands.exists() else [MIDDLE]:
        far = np.minimum(far, np.hypot(middle[:, 0] - x, middle[:, 1] - y))
    drift = np.clip(0.5 + 0.55 * shore.noise(middle[:, 0].astype(float), middle[:, 1].astype(float), 38, 3, 0.6, False, 31), 0, 1)
    thick = 0.55 * np.minimum(1, 80 / np.maximum(far, 1)) ** 0.75 * np.minimum(1, 400 / np.maximum(far, 1)) * (0.6 + 0.4 * drift)
    thick *= (1 - 0.7 * q["ar"][f].mean(1)) * np.clip((slope - 0.02) / 0.10, 0.05, 1) * (middle[:, 2] > 1.8)

    def sown(share):
        """So many to a square metre, laid on the faces themselves: x, y, z, how much larger for being far off, turn."""
        k = np.repeat(np.arange(len(f)), r.poisson(thick * size * share))
        s, u = r.random((2, len(k), 1))
        p = v[f[k, 0]] + s * e[k] + u * w[k] + s * u * (v[f[k, 2]] - v[f[k, 1]] - w[k])
        return np.column_stack([p[:, :2], p[:, 2] + lifted(p) - 0.02 - 0.03 * np.minimum(slope[k], 0.8), 1 + np.minimum(far[k], 1400) / 900, r.uniform(0, 2 * np.pi, len(k)), facing[k]])

    thorn, spine, loose = sown(1.0), sown(0.08), sown(0.12)
    rocks = [o for o in scene.objects if o.parent and " • Hills" in o.name and o.name.startswith("namaqualand")]
    # The topmost stones of a wall lie loose, and some have rolled. Only where a camera could tell.
    a, b = crowns
    dice, near = np.random.default_rng(1914), np.full(len(a), 1e9)
    for x, y in {(round(p[0], -1), round(p[1], -1)) for p in json.loads(stands.read_text())} if stands.exists() else [MIDDLE]:
        near = np.minimum(near, np.hypot(a[:, 0] - x, a[:, 1] - y))
    k = np.repeat(np.arange(len(a)), dice.poisson(np.linalg.norm(b - a, axis=1) * 1.1 * (near < 420)))
    p = a[k] + (b - a)[k] * dice.random((len(k), 1))
    cope = np.column_stack([p[:, :2] + dice.normal(0, 0.09, (len(k), 2)), p[:, 2] - 0.05, np.exp(dice.normal(0, 0.3, len(k))), dice.uniform(0, 2 * np.pi, len(k))])
    spurge, low = [o for o in low if o.name.startswith("Spurge")], [o for o in low if not o.name.startswith("Spurge")]
    for what, plants, places, tall in (("Scrub", shrubs, bush[dark], (0.5, 1.1)), ("Thorn", low, thorn, (0.22, 0.54)), ("Spurge", spurge, spine, (0.24, 0.50)),
                                       ("Scree", rocks, stones, (0.7, 1.6)), ("Loose stone", rocks, loose, (0.12, 0.50)), ("Wall top", rocks, cope, (0.14, 0.34))):
        who = r.integers(0, len(plants), len(places))
        for n, plant in enumerate(plants):
            p = places[who == n]
            height = max(0.05, max(c[2] for c in plant.bound_box) * plant.matrix_basis[2][2])
            k = np.minimum(p[:, 3], 3.0) * r.uniform(*tall, len(p)) / height
            sow(bpy, f"{what} on the hills {n}", plant, p, k, group, p[:, 5:8] if p.shape[1] > 5 else None, 0.85)      # cushions lie on the slope as moss does on a stone
    print("HILLS", len(q["af"]), len(q["bf"]), int(dark.sum()), "mastic", len(thorn) + len(spine), "cushions", len(stones) + len(loose), "stones;", len(shrubs), len(low), len(spurge), len(rocks), "kinds", flush=True)


def drop(mesh, faces, what):
    """Take some faces off a mesh, and with VERTS their corners too."""
    import bmesh

    g = bmesh.new()
    g.from_mesh(mesh)
    g.faces.ensure_lookup_table()
    gone = [g.faces[n] for n in faces]
    bmesh.ops.delete(g, geom=gone if what == "FACES" else list({v for f in gone for v in f.verts}), context=what)
    g.to_mesh(mesh)
    g.free()


def sow(bpy, name, plant, p, k, group, up=None, lean=0.0):
    """One small square to a plant: Blender stands a copy on each, turned and scaled as the square is.
    up: which way the ground faces at each. lean: how far the plant follows it, from 0 for a tree to 1 for a stone."""
    a = p[:, 4]
    at = np.stack([p[:, 0], p[:, 1], p[:, 2] - 0.05 * k], 1)
    n = np.zeros((len(p), 3)) + (0, 0, 1.0)
    if up is not None and lean:
        n = n * (1 - lean) + up * lean
        n /= np.linalg.norm(n, axis=1)[:, None]
    c = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    c -= n * (c * n).sum(1)[:, None]
    c *= (k / 2 / np.linalg.norm(c, axis=1))[:, None]
    s = np.cross(n, c)
    v = np.stack([at + u * c + w * s for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1).reshape(-1, 3).astype(np.float32)
    me = bpy.data.meshes.new(name)
    n = len(p)
    me.vertices.add(4 * n)
    me.vertices.foreach_set("co", v.ravel())
    me.loops.add(4 * n)
    me.loops.foreach_set("vertex_index", np.arange(4 * n, dtype=np.int32))
    me.polygons.add(n)
    me.polygons.foreach_set("loop_start", np.arange(0, 4 * n, 4, dtype=np.int32))
    me.update(calc_edges=True)
    o = bpy.data.objects.new(name, me)
    o.instance_type, o.use_instance_faces_scale, o.show_instancer_for_render = "FACES", True, False
    group.objects.link(o)
    child = plant.copy()
    group.objects.link(child)
    child.parent = o
    child.matrix_parent_inverse.identity()


if __name__ == "__main__":
    shape(*sys.argv[1:5])
