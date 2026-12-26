"""What was left where the town hall's seaward wing had stood. Seen in one shot only, lago-36b.

Martinoli and Perotti (p. 261) say that the wing was destroyed in the war and never rebuilt. No photograph of the cut end has been found, so
everything here is (inferred): the torn edge of the east wall, the broken floors, the colours of the lost rooms still on the party wall,
the store closed with field stone, and the stumps of the walls standing in low heaps of their own stone.
"""

import random
from math import cos, pi, sin

import bmesh
import bpy
import numpy as np
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import materials as M
from hospital import settle
from kit import Body, Path


def broken(a, b, level, rough, rnd, step=0.22):
    """A line of breaks from a to b: short runs along the stones and sudden drops at their joints. level(s) is its middle height."""
    out, s, drift = [], a, 0.0
    while s < b - 0.05:
        drift = 0.55 * drift + rnd.uniform(-rough, rough)
        e = min(b, s + rnd.uniform(0.4, 1.6) * step)
        h = level((s + e) / 2) + drift
        out += [(s + rnd.uniform(0.004, 0.03), h + rnd.uniform(-0.03, 0.03)), (e - rnd.uniform(0.004, 0.03), h + rnd.uniform(-0.03, 0.03))]
        s = e
    return out


def torn(shape, rough, rnd, step=0.16):
    """The same outline with an edge that is broken off by hand and weather."""
    out = []
    for p in getattr(shape, "geoms", [shape]):
        ring = LineString(p.exterior.coords)
        pts = [ring.interpolate(s) for s in np.arange(0, ring.length, step)]
        slow = [rnd.uniform(-1, 1) for _ in range(len(pts) // 3 + 2)]
        q = [(p_.x + rough * (0.6 * slow[i // 3] + rnd.uniform(-0.5, 0.5)), p_.y + rough * (0.6 * slow[(i // 3 + 1) % len(slow)] + rnd.uniform(-0.5, 0.5))) for i, p_ in enumerate(pts)]
        out.append(Polygon(q).buffer(0))
    return unary_union(out)


def chunk(b, at, size, mat, rnd):
    """One broken stone: a squared block with its corners knocked off, lying as it fell."""
    x, y, z = (size * rnd.uniform(*k) / 2 for k in ((0.8, 1.3), (0.55, 1.0), (0.4, 0.8)))
    v = np.array([(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)])
    pts = []
    for p in v:                                                      # three points near each corner, so that corners read as breaks
        for axis in range(3):
            q = p * np.array([rnd.uniform(0.86, 1.04) for _ in range(3)])
            q[axis] *= rnd.uniform(0.45, 0.88)
            pts.append(q)
    turn, tip, roll = rnd.uniform(0, 2 * pi), rnd.gauss(0, 0.35), rnd.gauss(0, 0.35)
    rz = np.array([(cos(turn), -sin(turn), 0), (sin(turn), cos(turn), 0), (0, 0, 1)])
    ry = np.array([(cos(tip), 0, sin(tip)), (0, 1, 0), (-sin(tip), 0, cos(tip))])
    rx = np.array([(1, 0, 0), (0, cos(roll), -sin(roll)), (0, sin(roll), cos(roll))])
    p = np.array(pts) @ (rz @ ry @ rx).T + np.array(at)
    solid(b, p, mat)


def lump(b, x0, x1, y0, y1, z0, z1, mat, rnd, rough=0.16):
    """A stone or a piece of floor still held by the wall: a block between these limits, with every corner broken."""
    size, pts = np.array([x1 - x0, y1 - y0, z1 - z0]), []
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                corner = np.array([(x0, x1)[i], (y0, y1)[j], (z0, z1)[k]])
                inward = np.array([1 - 2 * i, 1 - 2 * j, 1 - 2 * k])
                for axis in range(3):
                    q = corner + inward * size * np.array([rnd.uniform(0, 0.25) * rough for _ in range(3)])
                    q[axis] += inward[axis] * size[axis] * rnd.uniform(0.3, 1.6) * rough
                    pts.append(q)
    solid(b, np.array(pts), mat)


def solid(b, pts, mat):
    g = bmesh.new()
    for q in pts:
        g.verts.new(q)
    bmesh.ops.convex_hull(g, input=g.verts)
    for f in g.faces:
        b.face([tuple(c.co) for c in f.verts], mat)
    g.free()


def looks():
    old = lambda name, hexa, dust: stained(M.plaster(name, hexa, rough=0.95, grain=1.6, dust=dust))
    return dict(core=M.rubble("Broken wall core", ("a3957c", "8d8069", "b7a98d", "7a6d58", "9a8566", "a98a6c"), "c2b498", 0.24),
                skin=old("Old render", "d8d0be", 0.75), hall=old("Lost room, green", "b3b699", 0.8), upper=old("Lost room, cream", "d9cba6", 0.8), dado=old("Lost room, dado", "8f8f74", 0.6),
                slab=M.surface("Broken cement", "granular_concrete", "a39c8d", 0.8, 1.2, 0.012), bar=M.paint("Rusted bars", "5b3a28", 0.9, 0.2),
                stone=M.stone("Fallen stone", "a99c84", "8a7d66"), lump=old("Fallen render", "cfc6b2", 0.7), tile=M.tiles("Lost floor", "cfc6b2", "b48a78", 0.20, 0.7),
                dust=M.surface("Lime and rubble dust", "stadium_limestone_gravel_floor", "a99e88", 0.7, 1.0, 0.012), floor=M.surface("Broken floor", "gravel_concrete_02", "a79e8d", 0.7, 0.8, 0.008), sill=M.plaster("Red line, old", "7c3628", rough=0.85, dust=0.5))


def stained(mat):
    """Thirty winters of rain on a wall that was never meant to be outside: dark runs from every ledge, and paint washed pale between them."""
    t = M.Tree.__new__(M.Tree)
    t.mat, t.nodes, t.links = mat, mat.node_tree.nodes, mat.node_tree.links
    shade = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    colour, at = shade.links[0].from_socket, t.place()
    draw = t.add("ShaderNodeVectorMath", operation="MULTIPLY")
    draw.inputs[1].default_value = (1.0, 1.0, 0.07)
    t.link(at, draw.inputs[0])
    run, patch = t.noise(draw, 4.2, 6, 0.68), t.noise(at, 1.1, 6, 0.66)
    colour = t.mix(colour, M.srgb("e2dccd"), t.ramp(patch.outputs[0], 0.50, 0.74))
    colour = t.mix(colour, t.mix((0.52, 0.50, 0.46, 1), (1.0, 1.0, 1.0, 1), t.ramp(run.outputs[0], 0.33, 0.52)), 0.85, "MULTIPLY")
    t.links.new(colour, shade)
    return mat


def wing(group, seed=5):
    """The cut end, in the town hall's own axes. Built hidden: shoot.show() brings it out for the shot that has lost the wing."""
    import townhall as T
    rnd, mats = random.Random(seed), looks()
    here = bpy.data.collections.new("Scar • Where the wing stood")
    group.children.link(here)
    here["only"], here.hide_render = "lago-36b", True
    wall, parts, heap = Body("Scar • Party wall", here), Body("Scar • Stumps of the wing", here, 0.006), Body("Scar • Fallen stone", here, 0.004)
    south = Path.poly([(T.WEND, T.S), (T.WX1 + 0.4, T.S)])
    sx = lambda x: x - T.WEND
    # What the lost rooms left on the wall. Over it, where the render has come away, the stone shows.
    way = box(sx(17.9) - 1.82, -1, sx(17.9) + 1.82, T.HEAD + 0.02)
    face = box(0.02, 0, sx(T.WX1) - 0.02, T.PAR - T.CAP)
    lost = [torn(Polygon([(x - w, z - h), (x + w * 0.7, z - h * 0.8), (x + w, z + h * 0.5), (x - 0.2 * w, z + h), (x - w, z + h * 0.6)]), 0.10, rnd)
            for x, z, w, h in ((1.0, 2.2, 0.55, 0.8), (3.0, 0.7, 0.5, 0.4), (2.2, 6.9, 0.8, 0.7), (5.4, 5.3, 0.6, 0.5), (6.9, 7.7, 0.5, 0.35), (0.6, 5.2, 0.4, 0.5), (7.4, 1.6, 0.35, 0.9))]
    tear = torn(box(sx(T.WX1 - 0.62), -0.2, sx(T.WX1 + 0.05), T.PAR - T.CAP - 0.05), 0.09, rnd)
    floors = [torn(box(-0.05, a, sx(T.WX1), b), 0.045, rnd) for a, b in ((T.CEIL - 0.06, T.UP + 0.04), (T.TOPC - 0.05, T.ROOF + 0.05))]
    cross = torn(box(sx(15.30), T.FL, sx(15.84), T.CEIL), 0.05, rnd)
    raw = unary_union([tear, cross, *floors, *lost]).intersection(face).difference(way)
    rooms = [("hall", box(0.02, T.FL + 1.45, sx(15.4), T.CEIL)), ("dado", box(0.02, 0.0, sx(15.4), T.FL + 1.45)), ("upper", box(0.02, T.UP + 0.95, sx(T.WX1 - 0.5), T.TOPC)), ("dado", box(0.02, T.UP, sx(T.WX1 - 0.5), T.UP + 0.95)),
             ("skin", box(sx(15.4), 0.0, sx(T.WX1 - 0.5), T.CEIL)), ("skin", box(0.02, T.ROOF, sx(T.WX1 - 0.5), T.PAR - T.CAP))]
    wall.panel(south, face.difference(way), 0.006, -0.02, "core", "core", "core", "core")
    for look, r in rooms:
        r = r.intersection(face).difference(raw).difference(way)
        wall.panel(south, r, 0.020, -0.01, look, look, "core", "core")
    # Broken floors, a hand's breadth or two still held by the wall, with their bars.
    for (a, b), out in (((T.CEIL, T.UP), 0.34), ((T.TOPC, T.ROOF), 0.26)):
        s, slow = 0.0, rnd.uniform(0, 6)
        while s < sx(T.WX1) - 0.1:
            e = min(sx(T.WX1), s + rnd.uniform(0.12, 0.70))
            d = max(0.02, out * (0.42 + 0.38 * sin(s * 1.3 + slow)) + rnd.gauss(0, 0.05))
            lump(heap, T.WEND + s - 0.03, T.WEND + e + 0.03, T.S - d, T.S + 0.04, a + rnd.uniform(-0.01, 0.05), b - rnd.uniform(-0.01, 0.05), "slab", rnd, 0.22)
            if rnd.random() < 0.55:
                x, y, z = T.WEND + (s + e) / 2, T.S, a + 0.045
                far, drop = d + rnd.uniform(0.10, 0.55), rnd.uniform(0.0, 0.35)
                wall.tube([(x, y - d + 0.05, z), (x + rnd.uniform(-0.03, 0.03), y - d - 0.06, z), (x + rnd.uniform(-0.12, 0.12), y - far, z - drop)], 0.006, "bar", 6)
            s = e
    # The torn edge of the east wall: stones that were bonded into the party wall still stand out from it.
    z = 0.0
    while z < T.PAR - T.CAP - 0.3:
        h = rnd.uniform(0.13, 0.30)
        x = T.WX1 - 0.60
        while x < T.WX1 - 0.02:
            w = min(rnd.uniform(0.16, 0.36), T.WX1 - x)
            d = max(0.02, rnd.gauss(0.13, 0.12) + 0.55 * max(0.0, 1 - z / 2.4))
            lump(heap, x + 0.004, x + w - 0.004, T.S - d, T.S + 0.05, z + 0.004, z + h - 0.004, "stone", rnd, 0.20)
            x += w
        z += h
    # The parapet's coping stops where the wing's began.
    # The store, open since then, is closed with field stone.
    store = Path.poly([(3.05, T.S + 0.32), (T.WEND + 0.01, T.S + 0.32)])
    top = [(0, 3.97), (store.length, 3.97)]
    wall.wall(store, 0.35, -0.3, top, [box(5.2, 1.5, 6.1, 2.6)], "core", "core", "core", "core")
    wall.block(store, 5.05, 6.25, 2.6, 2.74, 0.02, -0.33, "slab")
    wall.block(store, 5.2, 6.1, 1.5, 2.6, -0.24, -0.26, "bar")
    # The stumps. They rise towards the wall they were torn from, and what is left of the render clings to their feet.
    front = Path.poly([(T.WX0, T.S - 0.4), (T.WX0, T.SN), (T.SX0, T.SN), (T.SX0, T.SY), (T.SX1, T.SY), (T.SX1, T.WY), (T.WX1, T.WY), (T.WX1, T.S - 0.06)])
    long = front.length
    wave = [rnd.uniform(0, 6.28) for _ in range(4)]
    low = lambda s: max(0.10, 0.42 + 0.24 * sin(s / 2.3 + wave[0]) + 0.16 * sin(s / 0.9 + wave[1]))
    rise = lambda s: low(s) + 2.9 * max(0.0, 1 - (long - s) / 2.1) ** 1.5 + 0.9 * max(0.0, 1 - s / 1.6)
    gaps = [box(front.at[6] + y - T.WY - 1.7, -1, front.at[6] + y - T.WY + 1.7, 0.18) for y in (T.S - 3.68, T.S - 9.28, T.S - 14.88)]
    for i in range(7):
        a, b = front.at[i], front.at[i + 1]
        if b - a < 0.7:
            continue
        line = [(a, rise(a))] + broken(a, b, rise, 0.10, rnd) + [(b, rise(b))]
        line = [(s, max(0.05, z)) for s, z in line]
        shape = Polygon([(a, -0.35), (b, -0.35)] + line[::-1]).buffer(0)
        leg = Path.poly([front.map(a, 0).to_2d()[:], front.map(b, 0).to_2d()[:]])
        own = Polygon([(s - a, z) for s, z in shape.exterior.coords]).buffer(0)
        for g in gaps:
            own = own.difference(box(g.bounds[0] - a, 0.14, g.bounds[2] - a, 9)) if i == 6 else own
        parts.panel(leg, own, 0.0, -0.58, "core", "core", "core", "core")
        kept = own.intersection(Polygon([(0, -0.35), (b - a, -0.35)] + broken(0, b - a, lambda s: rise(s + a) - 0.22, 0.16, rnd, 0.3)[::-1]).buffer(0)).buffer(-0.01)
        for d, d1 in ((0.018, -0.01), (-0.57, -0.598)):
            if not kept.is_empty:
                parts.panel(leg, kept, d, d1, "skin", "skin", "skin", "skin")
    inside = T.WING.buffer(-0.56, join_style=2)
    parts.slab(inside, -0.3, T.FL - 0.04, "floor")
    kept = torn(box(8.0, 8.0, 19.6, 18.6), 0.5, rnd, 0.5).difference(torn(box(10.4, 11.0, 13.9, 14.0), 0.4, rnd, 0.4)).intersection(inside)
    parts.slab(kept, T.FL - 0.05, T.FL - 0.012, "tile")
    # Heaps: beds of dust and small stone, with blocks lying in and on them.
    def lie(x, y):
        return max((h * max(0.0, 1 - ((x - u) / a) ** 2 - ((y - v) / c) ** 2) for u, v, a, c, h in heaps), default=0.0)

    heaps = [(18.9, 17.2, 2.7, 2.6, 0.85), (14.2, 16.6, 2.4, 1.7, 0.45), (8.8, 15.5, 2.0, 2.8, 0.55), (16.4, 4.6, 2.8, 1.8, 0.50), (9.5, 3.8, 3.4, 1.6, 0.42), (19.8, 9.0, 1.2, 2.4, 0.40), (22.0, 15.5, 1.1, 2.2, 0.32), (21.9, 5.2, 0.9, 1.6, 0.22)]
    for u, v, a, c, h in heaps:
        rings, n = [], 48
        ph = [rnd.uniform(0, 6.28) for _ in range(3)]
        for k in range(13):
            r = k / 12
            rings.append([(u + a * r * (1 + 0.10 * sin(3 * w + ph[0]) + 0.05 * sin(7 * w + ph[1])) * cos(w), v + c * r * (1 + 0.10 * sin(2 * w + ph[2])) * sin(w), h * (1 - r * r) * 0.9 - 0.03 + rnd.uniform(-0.02, 0.02) * (1 - r) + (T.FL - 0.02 if u < T.WX1 else -0.10)) for w in (2 * pi * i / n for i in range(n))])
        for p, q in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                heap.face([p[i], q[i], q[j], p[j]], "dust")
    count = 0
    for _ in range(9000):
        u, v, a, c, h = rnd.choice(heaps)
        x, y = rnd.gauss(u, a * 0.62), rnd.gauss(v, c * 0.62)
        if y > T.S - 0.35 or x > 24.5:
            continue
        size = min(0.62, 0.075 * rnd.paretovariate(1.45))
        if size > 0.2 and rnd.random() < 0.35:
            continue
        ground = T.FL - 0.02 if inside.contains(box(x - 0.01, y - 0.01, x + 0.01, y + 0.01)) else -0.10
        chunk(heap, (x, y, ground + lie(x, y) * 0.9 + size * rnd.uniform(0.02, 0.22)), size, rnd.choices(("stone", "lump", "slab"), (6, 3, 2))[0], rnd)
        count += 1
        if count >= 1500:
            break
    print("SCAR", count, "fallen stones", flush=True)
    for b in (wall, parts, heap):
        b.v = [(x, y, z + T.LIFT) for x, y, z in b.v]
        settle(b.make(mats, 24))
