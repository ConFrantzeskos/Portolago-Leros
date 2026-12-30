"""The odd leaf that the wind has trapped in a street that is swept: tight in the angle of the kerb, or at the foot of a wall, close to the tree it fell from.
Gums and olives keep their leaves and drop a few all year round, these trees were young, and Leros is windy. So nothing gathers under the trees, and the open
ground is bare.

A gum leaf is a long sickle, stiff as card. It lies flat on the ground.

Inferred. Without it a street is as clean as a model of a street, whatever its cement is made of.

    strew(net, height, scene_objects, group, sow)      called by town.py once the trees stand
"""
import random
from math import atan2, cos, pi, sin

import bpy
import numpy as np

import materials as M
from life import Kit

FALL = {"gum": (4.2, 1.0), "small": (2.8, 0.7)}      # how far the leaves of each kind of tree travel before they settle, and how many it drops
EACH = 1.8                                          # leaves to a metre of kerb right under a tree


def dry(name, tones, rough=0.62):
    """Leaves that have lain for a week: each its own brown, paler along the back, a little light through the thin ones."""
    t = M.Tree(name)
    g = t.add("ShaderNodeObjectInfo").outputs["Random"]
    tone = t.mix(M.srgb(tones[0]), M.srgb(tones[1]), t.ramp(g, 0.0, 0.55))
    tone = t.mix(tone, M.srgb(tones[2]), t.ramp(g, 0.62, 0.86))
    tone = t.mix(tone, M.srgb(tones[3]), t.ramp(g, 0.92, 0.94))
    spot = t.noise(t.place(), 90.0, 4, 0.6)
    tone = t.mix(tone, t.mix((0.62, 0.55, 0.46, 1), (1.12, 1.1, 1.06, 1), t.ramp(spot.outputs[0], 0.34, 0.62)), 1.0, "MULTIPLY")
    s = t.shader(None, rough)
    t.links.new(tone, s.inputs["Base Color"])
    return t.mat


def gum_leaf():
    """The dry leaf of the river red gum, as it lies under the old trees at Leros: matt, buff to grey, each its own shade, with a pale rib down the middle,
    fine veins slanting off it, and the odd brown blotch. A few are still red, fewer still green."""
    t = M.Tree("Dry gum leaves")
    g = t.add("ShaderNodeObjectInfo").outputs["Random"]
    tone = t.mix(M.srgb("766c5b"), M.srgb("918777"), t.ramp(g, 0.00, 0.40))
    for colour, lo, hi in (("837b6e", 0.40, 0.42), ("675c4c", 0.60, 0.62), ("6c563f", 0.82, 0.84), ("564030", 0.93, 0.94), ("636753", 0.975, 0.98)):
        tone = t.mix(tone, M.srgb(colour), t.ramp(g, lo, hi))
    across, along = (t.add("ShaderNodeAttribute", attribute_name=k).outputs["Fac"] for k in ("across", "along"))

    def do(op, *v):
        m = t.add("ShaderNodeMath", operation=op)
        for i, x in enumerate(v):
            if hasattr(x, "is_output"):
                t.links.new(x, m.inputs[i])
            else:
                m.inputs[i].default_value = x
        return m.outputs[0]
    off = do("ABSOLUTE", across)
    rib = t.ramp(off, 0.13, 0.05)
    vein = t.ramp(do("SINE", do("SUBTRACT", do("MULTIPLY", along, 190.0), do("MULTIPLY", off, 9.0))), 0.55, 1.0)
    blot = t.noise(t.place(), 75.0, 4, 0.6)
    tone = t.mix(tone, t.mix((1, 1, 1, 1), (0.66, 0.55, 0.45, 1), t.ramp(blot.outputs[0], 0.60, 0.70)), 1.0, "MULTIPLY")
    tone = t.mix(tone, t.mix((1, 1, 1, 1), (0.90, 0.88, 0.85, 1), vein), 1.0, "MULTIPLY")
    tone = t.mix(tone, M.srgb("9d9380"), do("MULTIPLY", rib, 0.5))
    s = t.shader(None, 0.74)
    t.links.new(tone, s.inputs["Base Color"])
    t.link(t.bump(do("ADD", rib, do("MULTIPLY", vein, 0.25)), 0.4, 0.0004), s.inputs["Normal"])
    return t.mat


def sickle(r, look, lift=0.0, n=17):
    """One dry gum leaf, 9 to 17 cm long and an eighth of that wide, broadest a third of the way along, drawn out to a point and bent sideways. It lies flat.
    lift, in metres, is for the odd one with an end off the ground."""
    long = r.uniform(0.09, 0.17)
    half, side = long * r.uniform(0.052, 0.078), r.uniform(0.25, 0.75) * r.choice((-1, 1))
    wave, phase, roll = r.uniform(0.0004, 0.0014), r.uniform(0, 6), r.uniform(-0.05, 0.05)
    v, across, along = [], [], []
    for k in range(n):
        u = k / (n - 1)
        wide = half * (0.10 if u < 0.045 else max(0.015, min(1.0, ((u - 0.03) / 0.26) ** 0.62) * min(1.0, max(0.0, (1 - u) / 0.62) ** 0.85)))
        bend = side * (u - 0.45)
        x, y = long * (u - 0.5), long * side * 0.5 * (u - 0.45) ** 2
        for q in (-1.0, -0.5, 0.0, 0.5, 1.0):
            d = q * wide
            z = 0.0006 + wave * (1 + sin(7 * u + phase)) * 0.5 + abs(q) * 0.0006 + d * roll + lift * max(0.0, (u - 0.45) / 0.55) ** 2
            v.append((x - d * sin(bend), y + d * cos(bend), max(z, 0.0004)))
            across.append(q * wide / half)
            along.append(u * long)
    me = bpy.data.meshes.new("Dry gum leaf")
    me.from_pydata(v, [], [(5 * k + i, 5 * (k + 1) + i, 5 * (k + 1) + i + 1, 5 * k + i + 1) for k in range(n - 1) for i in range(4)])
    for name, values in (("across", across), ("along", along)):
        me.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", np.asarray(values, np.float32))
    me.materials.append(look)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me


def crumbs(r, look):
    """A pinch of tamarisk threads or olive leaves, a hand's breadth across, lying as they were blown together."""
    k = Kit()
    for _ in range(r.randrange(9, 19)):
        a, d, w = r.uniform(0, 2 * pi), abs(r.gauss(0, 0.045)), r.uniform(0, 2 * pi)
        x, y, l = d * cos(a), d * sin(a), r.uniform(0.018, 0.055)
        bow, z = r.gauss(0, 0.010), r.uniform(0.0012, 0.006)
        thick = r.uniform(0.0008, 0.0016)
        k.tube([(x + (u - 0.5) * l * cos(w) - bow * (4 * u * (1 - u)) * sin(w), y + (u - 0.5) * l * sin(w) + bow * 4 * u * (1 - u) * cos(w), z + 0.004 * 4 * u * (1 - u)) for u in (0, 0.25, 0.5, 0.75, 1)],
               thick, look, 5, flat=0.6)
    return k.mesh("Pinch of threads")


def standing(objects):
    """Where the trees are, from what the town has planted: (x, y, kind)."""
    out = []
    for o in objects:
        name = o.name.lower()
        kind = "gum" if "gum" in name else "small" if ("tamarisk" in name or "olive" in name or name.startswith("street trees")) else None
        if not kind or o.parent is not None or o.type != "MESH":
            continue
        if o.instance_type == "FACES":
            v = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.vertices.foreach_get("co", v)
            out += [(x, y, kind) for x, y, _ in v.reshape(-1, 4, 3).mean(1)]
        else:
            out.append((*o.matrix_world.translation[:2], kind))
    return out


def strew(net, height, objects, group, sow, seed=77):
    """Lay the leaves. height(x, y) is the paving; sow is town.sow."""
    import shapely
    trees = standing(objects)
    if not trees:
        return 0
    r, xy = random.Random(seed), np.array([q[:2] for q in trees])
    reach, much = np.array([FALL[q[2]][0] for q in trees]), np.array([FALL[q[2]][1] for q in trees])
    gum = np.array([q[2] == "gum" for q in trees])
    wall = shapely.boundary(net.solid)
    shapely.prepare(wall)
    drift = lambda x, y: 0.5 + 0.5 * sin(x * 1.9 + 2.1 * sin(y * 0.83)) * cos(y * 2.3 + 1.7 * sin(x * 0.61))      # the wind sweeps one yard bare and heaps the next

    def under(x, y):
        """How many leaves fall here, by kind of tree."""
        d = np.hypot(*(xy - (x, y)).T)
        w = much * np.exp(-(d / reach) ** 2)
        return min(1.0, w[gum].sum()), min(1.0, w[~gum].sum())

    looks = [gum_leaf(), dry("Threads and small leaves", ("8f7650", "a58d62", "6f5a40", "7f8558"), 0.8)]
    kinds = [[bpy.data.objects.new(f"Dry leaf {i}", sickle(r, looks[0], 0.003 if i == 11 else 0.0)) for i in range(12)], [bpy.data.objects.new(f"Pinch {i}", crumbs(r, looks[1])) for i in range(5)]]
    places = [[[] for _ in k] for k in kinds]

    def lay(x, y, kind, turn, size):
        z = height(x, y)
        if z is None:
            return
        i = r.randrange(10) if kind == 0 and r.random() < 0.94 else r.randrange(len(kinds[kind]))
        places[kind][i].append((x, y, z + r.uniform(0.0004, 0.0030), turn, size, r.gauss(0, 0.012 if kind == 0 else 0.05)))

    lines = [g for g in getattr(shapely.boundary(net.road), "geoms", [shapely.boundary(net.road)]) if g.length > 2]
    feet = [g for g in getattr(wall, "geoms", [wall]) if g.length > 2]
    roads, walks = net.road, net.walk
    shapely.prepare(roads)
    shapely.prepare(walks)
    for run, ground, off, share in ((lines, roads, (0.012, 0.055), 1.0), (feet, walks, (0.012, 0.050), 0.45)):
        for line in run:
            for k in range(int(line.length / 0.5)):
                s = (k + r.random()) * 0.5
                p, q = line.interpolate(s), line.interpolate(s + 0.05)
                long, small = under(p.x, p.y)
                if long + small < 0.02:
                    continue
                heap = max(0.0, drift(p.x, p.y) - 0.45) * 4.5          # bare for most of its length
                nx, ny = -(q.y - p.y) / 0.05, (q.x - p.x) / 0.05
                way = next((w for w in (1, -1) if shapely.contains_xy(ground, p.x + 0.1 * w * nx, p.y + 0.1 * w * ny)), None)
                if way is None:
                    continue
                for kind, weight in ((0, long), (1, small)):
                    n = 0.5 * EACH * weight * share * heap * (1.0 if kind == 0 else 0.5)
                    for _ in range(int(n + r.random())):
                        # A long leaf in the angle lies along it. One that lies askew touches the stone with its tip.
                        size, askew, a = r.uniform(0.75, 1.15), r.gauss(0, 0.35), r.uniform(-0.25, 0.25)
                        d = off[0] + (off[1] - off[0]) * r.random() ** 2.4 + (0.012 + 0.098 * size * abs(sin(askew)) if kind == 0 else 0.07)
                        lay(p.x + way * nx * d + ny * a, p.y + way * ny * d - nx * a, kind, atan2(-nx, ny) + askew + pi * r.randrange(2), size)
    count = 0
    for kind, name in enumerate(("Leaves on the street", "Threads on the street")):
        for i, plant in enumerate(kinds[kind]):
            sow(f"{name} {i}", plant, places[kind][i], group)
            count += len(places[kind][i])
    print("LITTER", count, "under", len(trees), "trees", flush=True)
    return count
