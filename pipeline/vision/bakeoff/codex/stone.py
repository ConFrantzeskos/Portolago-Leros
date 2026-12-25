"""Sawn poros at San Francesco, just pointed. Metres. No external maps."""

import bpy
import numpy as np

import materials as M

JOINT = .006


def finish(lime=False):
    t = M.Tree("Lime and fine sand" if lime else "San Francesco • shell limestone")
    p = t.place()
    grit = t.noise(p, 510, 2).outputs[0]
    if lime:
        bs = t.shader(M.srgb("d2c6ab"), .88)
        relief = t.bump(grit, .55, .00085)
    else:
        # The cut crosses denser and more porous beds. Work in block space
        # so that neither a shell nor a bed can continue across a joint.
        at = t.add("ShaderNodeMapping", Scale=(1, 1, 2.25))
        t.link(p, at.inputs[0])
        bed = t.noise(at, 4.6, 6, .68).outputs[0]
        sand = t.noise(p, 51, 3, .56).outputs[0]
        info = t.add("ShaderNodeObjectInfo")
        mask = t.mix(t.mix(bed, sand, .80), info.outputs["Random"], .105)
        pores = t.ramp(mask, .387, .314)
        # Some larger cavities have a light calcified lip on the sawn face.
        at.inputs["Rotation"].default_value[1] = .035
        fragments = t.noise(at, 32, 2, .52)
        fragments.inputs["Distortion"].default_value = .46
        fleck = t.ramp(fragments.outputs[0], .645, .695)
        cavity = t.ramp(fragments.outputs[0], .685, .735)
        c = t.mix(info.outputs["Color"], (.79, .76, .69, 1), t.ramp(bed, .57, .28), "MULTIPLY")
        c = t.mix(c, M.srgb("f7ead0"), fleck)
        c = t.mix(c, M.srgb("42321f"), cavity)
        c = t.mix(c, M.srgb("594128"), pores)
        c = t.mix(c, (.47, .46, .42, 1), t.ramp(grit, .56, .24), "MULTIPLY")
        bs = t.shader(None)
        t.link(c, bs.inputs["Base Color"])
        t.link(t.ramp(sand, 1.4, .18), bs.inputs["Roughness"])
        h = t.mix(t.mix(sand, grit, .45), pores, .78, "SUBTRACT")
        relief = t.bump(t.mix(h, cavity, .88, "SUBTRACT"), .85, .0031)
    t.link(relief, bs.inputs["Normal"], "Normal")
    return t.mat


def shell(size, rng):
    """Weld the six grids before rounding the arrises. Denser next to a cut."""
    axes = []
    spacing = (.09, .04, .09) if size[0] > 1 else (.016, .042, .016)
    for length, pitch in zip(size, spacing):
        inner = np.linspace(.013, length - .013, round(length / pitch))
        axes.append(np.r_[0, .0016, .004, .007, inner, length - .007, length - .004, length - .0016, length])
    idx = np.arange(np.prod(list(map(len, axes)))).reshape(*map(len, axes))
    quads = []
    for dim in range(3):
        slab = idx.transpose(dim, (dim + 1) % 3, (dim + 2) % 3)
        for a in (slab[0, ::-1], slab[-1]):
            quads.append(np.stack((a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]), -1).reshape(-1, 4))
    used, faces = np.unique(np.concatenate(quads).ravel(), return_inverse=True)
    points = np.column_stack([ax[i] for ax, i in zip(axes, np.unravel_index(used, idx.shape))])
    # Occasional local losses at the saw exit. Vary the radius smoothly
    # around a nick, limiting it to keep grid lines in order.
    x, y, z = points.T
    radius = rng.uniform(.0011, .0036) + .00045 * np.sin(53*x + 32*y + 41*z)
    for _ in range(rng.poisson(4)):
        u, v = rng.uniform(0, size[0]), rng.choice([0, size[2]])
        d = ((x-u)/rng.uniform(.009, .028))**2 + (y/.024)**2 + ((z-v)/.022)**2
        radius += rng.uniform(.003, .010) * np.exp(-d)
    r = radius[:, None]
    core = np.clip(points, r, size-r)
    ray = points - core
    points = core + ray * r / np.linalg.norm(ray, axis=1, keepdims=True)
    # Slightly out of winding, with a low hollow in the face.
    phase = rng.uniform(0, 6.28)
    hollow = .00037 * np.sin(21*x + phase) * np.cos(24*z - phase)
    hollow += rng.uniform(-.0015, .0015) * (x/size[0] - .5)
    if size[0] < 1:
        # Pockets along a bed, often two adjoining shells broken open.
        for _ in range(rng.poisson(5)):
            centre = rng.random(2) * size[[0, 2]]
            for u, v in rng.normal(centre, (.017, .008), (rng.integers(1, 4), 2)):
                d = ((x-u)/.012)**2 + ((z-v)/.009)**2
                hollow += rng.uniform(.001, .0038) * np.exp(-d)
    points[:, 1] += (1-y/size[1]) * (hollow + rng.normal(0, .00013, len(x)))
    return points, faces.reshape(-1, 4)


def course(rng, row, below):
    """Opposite hands at the return. Keep perpendicular joints off those below."""
    end = rng.uniform(.44, .49) if row % 2 else rng.uniform(.745, .843)
    best, clearance = None, -1
    for _ in range(160):
        rest = rng.uniform(.46, .82, rng.integers(9, 12))
        rest *= (7.2 - end - JOINT * len(rest)) / rest.sum()
        if min(rest) < .42 or max(rest) > .86:
            continue
        starts = np.r_[0, np.cumsum(np.r_[end, rest] + JOINT)[:-1]]
        gap = np.min(abs(starts[1:, None] - below))
        if gap > clearance:
            best, clearance = starts, gap
        if gap > .115:
            break
    return best


def build():
    rng = np.random.default_rng(193905)
    stone, mortar = finish(), finish(True)
    made = []

    def add(name, low, size, material):
        vertices, faces = shell(size, rng)
        vertices[:, 1] = np.maximum(vertices[:, 1], -low[1])
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices.tolist(), [], faces.tolist(), shade_flat=False)
        mesh.materials.append(material)
        mesh.update()
        block = bpy.data.objects.new(name, mesh)
        block.location = low
        made.append(block)
        return block

    # One backing, just behind the face and returned end, fills every joint.
    add("Pointing", (-3.593, .007, .002), np.array([7.186, .387, 5.396]), mortar)
    below = np.array([0.])
    for row in range(18):
        starts = course(rng, row, below)
        below = starts[1:]
        bottom = row * .30 + (JOINT / 2 if row else 0)
        top = (row + 1) * .30 - (JOINT / 2 if row < 17 else 0)
        for i, (x, end) in enumerate(zip(starts, np.r_[below - JOINT, 7.2])):
            front = rng.uniform(.001, .003)
            size = np.array([end-x, .4-front, top-bottom])
            block = add("Quoin" if not i else "Poros", (x-3.6, front, bottom), size, stone)
            tone = rng.choice(["dcc393", "dac49d", "ead5af", "dfc8a5", "d6b889", "e4c99b", "e6d4b6"])
            block.color = M.shade(M.srgb(tone), rng.uniform(.86, 1.025))
    return made
