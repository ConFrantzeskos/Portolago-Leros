"""The natural shore of the bay, as it was before the marina.

    shore.restore(hills)                      remove the later piers and marina from the survey
    shore.lay(group, hills, field, quays)     give every natural shore a rocky or sandy edge
    <Blender Python> shore.py town.blend      check each dry piece of the saved shore

What governs it
* Today's coastline (OpenStreetMap) for most of the bay. The rocks have not moved.
* The Italian naval chart 372, surveyed in 1924, for the corner south of the school. Today a breakwater, a pier and a boatyard on made
  ground fill it. The chart shows open water there: rock along the south side and sand at the head. The chart was fitted to the grid
  by five points of the coast, which agree to between 11 and 20 m. The traced line is no better than that.
* The street plan "Strade, I lotto", which draws a ragged shore, not a wall, from the square end of the headland eastward. The plan of 1933 does the same.
* Quays are built elsewhere (town.py) and are left alone here: the naval base, the town, the headland and the air base at Lepida.
* The survey has a point every 25 m, so the shape of single rocks is invented, after the low limestone shelf there today: pale above,
  a dark band where the sea reaches and rough steps between.
"""

import json
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

import canon

ROOT = Path(__file__).resolve().parents[2]
SEA = canon.layer("land")["zero"]["above_mean_sea"]
MIDDLE, FAR = (2760.0, -3950.0), 2700.0
CELL = 1.0
# The old shore from the head of the little bay round to the cove in the south, traced from the chart
CHART = [(3336.0, -4215.0), (3349.0, -4230.6), (3354.1, -4258.7), (3351.5, -4274.1), (3333.6, -4279.3), (3308.1, -4282.0), (3279.9, -4274.6), (3251.7, -4267.1), (3220.9, -4262.3), (3190.2, -4254.8), (3159.4, -4244.9),
         (3139.0, -4247.6), (3118.5, -4252.8), (3103.2, -4263.1), (3090.4, -4281.1), (3075.1, -4301.6), (3064.9, -4324.7), (3057.2, -4347.7), (3057.2, -4370.7), (3067.4, -4393.7), (3085.3, -4416.7), (3105.6, -4439.6),
         (3123.4, -4460.0), (3133.6, -4480.5), (3136.2, -4500.9)]
# Everything between that line and open water was sea
MARINA = Polygon(CHART + [(3110, -4490), (3040, -4486), (2880, -4420), (2880, -4160), (2915, -4135), (2935, -4112), (2990, -4100), (3090, -4060), (3150, -4035), (3230, -4030), (3290, -4030), (3308, -4060), (3314, -4130), (3318, -4200)]).buffer(0)
# Exclude the same later fill from the survey and the coastline. The
# narrow modern pier off the square extends past the town's water mask.
_plan = canon.layer("land")
FERRY = _plan["shore"]["gonia_west_quay"]["points"][2:5] + _plan["later"]["ferry_closure"]
SINCE = unary_union([MARINA, Polygon(FERRY), Polygon(_plan["later"]["square_pier"]).buffer(0.01, join_style=2)])
SAND = LineString([(3250, -3984), (3300, -4000), (3338, -4060), (3346, -4180), (3356, -4262), (3338, -4282)])
LEPIDA = shapely.box(2900, -5560, 3560, -5120)


def land():
    """The island in plan, without the later piers and marina."""
    from streets import utm
    ring = json.loads((ROOT / "data" / "island" / "osm" / "leros.geojson").read_text())["features"][0]["geometry"]["coordinates"][0]
    whole = Polygon([utm(*p[:2]) for p in ring]).buffer(0).difference(SINCE)
    return max(getattr(whole, "geoms", [whole]), key=lambda q: q.area)


def points(o):
    v = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", v)
    m = np.array(o.matrix_world)
    return v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3], m


def detached(xyz, edges, core):
    """Labels of dry vertices with no dry edge path to the mainland, else -1.
    Include triangle diagonals when checking a triangulated surface. Submerged
    bridges and unused vertices are not connections. Each strip interrupted by
    a quay can have its own mainland anchors."""
    dry = xyz[:, 2] > SEA
    used = np.zeros(len(xyz), bool)
    used[edges] = True
    a, b = edges[dry[edges].all(axis=1)].T
    label = np.arange(len(xyz))
    while a.size:
        # Hook the higher root onto the lower one, then compress paths.
        np.minimum.at(label, np.maximum(a, b), np.minimum(a, b))
        while not np.array_equal(label, label[label]):
            label = label[label]
        a, b = label[a], label[b]
        different = a != b
        a, b = a[different], b[different]
    inside = shapely.contains_xy(core, xyz[:, 0], xyz[:, 1])
    rooted = np.zeros(len(xyz), bool)
    rooted[label[dry & used & inside]] = True
    return np.where(dry & used & ~rooted[label], label, -1)


def mainland(isle):
    """Anchor on the main land mass, beyond the noisy beach and narrow piers."""
    return max(shapely.get_parts(isle.buffer(-12)), key=lambda part: part.area)


def shore_check(obj, isle=None):
    """Check above-water connectivity of the actual triangulated mesh."""
    mesh = obj.data
    mesh.calc_loop_triangles()
    tri = np.empty((len(mesh.loop_triangles), 3), dtype=np.int32)
    mesh.loop_triangles.foreach_get("vertices", tri.ravel())
    xyz, _ = points(obj)
    edges = tri[:, [(0, 1), (1, 2), (2, 0)]].reshape(-1, 2)
    labels = detached(xyz, edges, mainland(land() if isle is None else isle))
    if (labels >= 0).any():
        keys, counts = np.unique(labels[labels >= 0], return_counts=True)
        biggest = xyz[labels == keys[counts.argmax()]]
        raise ValueError(f"{len(keys)} detached parts of Natural shore above water. Largest from "
                         f"{biggest.min(0).round(2)} to {biggest.max(0).round(2)}")
    print("NATURAL SHORE connected to land", int((xyz[:, 2] > SEA).sum()), "dry vertices", flush=True)



def restore(hills):
    """Take away what has been built out into the bay since."""
    import bmesh
    gone = 0
    shapely.prepare(SINCE)
    for o in hills:
        w, m = points(o)
        wet = shapely.contains_xy(SINCE, w[:, 0].astype(float), w[:, 1].astype(float))
        if not wet.any():
            continue
        w[wet, 2] = -6.0
        o.data.vertices.foreach_set("co", ((w - m[:3, 3]) @ np.linalg.inv(m[:3, :3]).T).astype(np.float32).ravel())
        g = bmesh.new()
        g.from_mesh(o.data)
        g.faces.ensure_lookup_table()
        out = [f for f in g.faces if all(wet[v.index] for v in f.verts)]
        gone += len(out)
        bmesh.ops.delete(g, geom=out, context="FACES")
        g.to_mesh(o.data)
        g.free()
        o.data.update()
    print("SHORE OF 1924", gone, "faces of later fill taken away", flush=True)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def noise(x, y, metres, octaves=3, rough=0.5, ridged=False, seed=0):
    total, amount = np.zeros(len(x)), 1.0
    for n in range(octaves):
        grid = np.random.default_rng(1924 + 31 * seed + n).standard_normal((257, 257))
        grid[:, 256] = grid[:, 0]
        grid[256] = grid[0]                                    # it repeats every 256 cells, so its edges must meet
        u, v = x / metres + 17.3 * n, y / metres + 5.1 * n
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        p, q = smooth(u - i), smooth(v - j)
        i, j, a, b = i % 256, j % 256, 1 - p, 1 - q
        k = (grid[j, i] * a + grid[j, i + 1] * p) * b + (grid[j + 1, i] * a + grid[j + 1, i + 1] * p) * q
        total += amount * ((0.8 - np.abs(k)) * 1.4 if ridged else k)
        amount, metres = amount * rough, metres / 2.03
    return total


def sink(hills, wild, other, isle, back=22.0):
    """Take the surveyed ground down out of sight along the natural coast. It ends there in a cliff a metre or more high, 25 m from point to point."""
    import bmesh
    band, quays = (shapely.STRtree(np.array([LineString(p) for q in getattr(shape, "geoms", [shape]) for p in zip(q.coords, list(q.coords)[1:])])) for shape in (wild, other))

    def off(tree, w):
        d = np.full(len(w), 1e9)
        (at, _), far = tree.query_nearest(shapely.points(w[:, :2].astype(float)), max_distance=90, return_distance=True, all_matches=False)
        d[at] = far
        return d

    def inland(w):
        d = off(band, w)
        return np.where((d < 1e8) & ~shapely.contains_xy(isle, w[:, 0].astype(float), w[:, 1].astype(float)), -d, d)
    for o in hills:
        d = inland(points(o)[0])
        if not (d < 60).any():
            continue
        g = bmesh.new()
        g.from_mesh(o.data)
        g.verts.ensure_lookup_table()
        edges = [e for e in g.edges if d[e.verts[0].index] < 60 and d[e.verts[1].index] < 60 and e.calc_length() > 7]
        bmesh.ops.subdivide_edges(g, edges=edges, cuts=4, use_grid_fill=True)
        g.to_mesh(o.data)
        g.free()
        w, m = points(o)
        d = inland(w)
        w[:, 2] -= 7.0 * smooth((back + 3 - d) / 6) * smooth((off(quays, w) - np.abs(d) - 6) / 6)      # not beside a quay, where this shore dies away
        o.data.vertices.foreach_set("co", ((w - m[:3, 3]) @ np.linalg.inv(m[:3, :3]).T).astype(np.float32).ravel())
        o.data.update()


def lay(group, hills, field, built=(), detail=3):
    """Raise the shore from a metre or so under the water to where it meets the surveyed ground.

    hills    the surveyed ground, as it was before anything was moved
    field    the fine ground of the town, or None
    built    plan shapes, quays above all, that keep the natural shore away"""
    import bpy
    import stones
    from mathutils import Vector
    from town import sow, tree_of

    survey = tree_of(hills)
    isle = land()
    walls = unary_union([LEPIDA, *built])
    coast = LineString(isle.exterior.coords)
    wild = coast.intersection(Point(MIDDLE).buffer(FAR)).difference(walls.buffer(16))
    other = coast.difference(wild.buffer(0.01))
    wild = unary_union([q for q in getattr(wild, "geoms", [wild]) if q.length > 12])
    # Cells within reach of the natural coast
    along = np.array([p.coords[0] for q in getattr(wild, "geoms", [wild]) for p in (q.interpolate(d) for d in np.arange(0, q.length, 4.0))])
    r = int(36 / CELL)
    dj, di = np.mgrid[-r:r + 1, -r:r + 1]
    near = np.hypot(dj, di) <= r
    c = np.round(along / CELL).astype(np.int64)
    key = np.unique(((c[:, 1:2] + 100000 + dj[near]) * 1000000 + (c[:, :1] + 100000 + di[near])).ravel())
    J, I = key // 1000000 - 100000, key % 1000000 - 100000
    x, y = I * CELL, J * CELL
    dots = shapely.points(x, y)
    segments = np.array([LineString(p) for q in getattr(wild, "geoms", [wild]) for p in zip(q.coords, list(q.coords)[1:])])
    (at, _), far = shapely.STRtree(segments).query_nearest(dots, return_distance=True, all_matches=False)
    d = np.empty(len(x))
    d[at] = far
    shapely.prepare(isle)
    d = np.where(shapely.contains_xy(isle, x, y), d, -d)
    keep = (d > -9) & (d < 32)
    x, y, d, I, J, dots = x[keep], y[keep], d[keep], I[keep], J[keep], dots[keep]
    # It dies away beside a quay
    rest = shapely.STRtree(np.array([LineString(p) for q in getattr(other, "geoms", [other]) for p in zip(q.coords, list(q.coords)[1:])]))
    (at, _), far = rest.query_nearest(dots, return_distance=True, all_matches=False)
    end = np.empty(len(x))
    end[at] = far
    end = smooth((end - np.abs(d) + 1.0) / 7.0)
    down = Vector((0, 0, -1))
    ground = np.full(len(x), np.nan)
    for n in np.flatnonzero(d > -1.5):
        if field is not None and (c := field.cell(x[n], y[n])) and field.dry[c] and field.ramp[c] > 12:
            ground[n] = field.z[c]
            continue
        hit = survey.ray_cast(Vector((x[n], y[n], 900)), down)[0]
        if hit and hit.z > -0.5:
            ground[n] = hit.z

    sand = smooth(1.3 - shapely.distance(SAND, dots) / 40)
    s = d + (1.9 * noise(x, y, 11, 3, seed=1) + 0.7 * noise(x, y, 3.1, 2, seed=2)) * (1 - 0.8 * sand)   # the water's edge runs in and out
    shelf = np.clip(1.25 + 0.75 * noise(x, y, 46, 2, seed=3), 0.35, 2.9)
    rise = np.where(s > 0, shelf * (1 - np.exp(-s / 2.4)) + 0.03 * s, 0.42 * s)
    bed = 0.62 + 0.10 * noise(x, y, 60, 1, seed=4)
    lie = rise + 0.03 * x + 0.02 * y + 0.35 * noise(x, y, 14, 2, seed=5)
    part = lie / bed - np.floor(lie / bed)
    rise = rise + (smooth((part - 0.62) / 0.24) - part) * bed * 0.85 * smooth((s + 2) / 2)
    rise = rise + 0.55 * noise(x, y, 4.6, 3, 0.6, True, seed=6) * smooth((s + 3) / 3) * smooth((24 - s) / 14)
    beach = np.where(s > 0, np.minimum(0.095 * s, 0.75 + 0.02 * s), 0.09 * s) + 0.03 * noise(x, y, 4, 2, seed=7)
    z = SEA + rise * (1 - sand) + beach * sand
    # Inland it lies just over the survey, and at its own edge just under it.
    # The survey stands a metre or two above the water at its very edge. Only a bank of natural steepness is kept of that.
    under = np.where(np.isnan(ground), -9.0, np.minimum(ground, SEA + 0.5 + np.maximum(s, 0) * 0.62 + 0.012 * np.maximum(s, 0) ** 2))
    k = smooth((d - 5) / 12)
    z = np.where(under > -5, np.maximum(z * (1 - k) + (under + 0.10) * k, under + 0.10), z)
    z -= 0.55 * smooth((d - 25) / 6) + 3.0 * (1 - end)
    if field is not None:
        import town
        i, j = ((x - town.X0) / town.STEP + 0.5).astype(int), ((y - town.Y0) / town.STEP + 0.5).astype(int)
        inside = (i >= 0) & (j >= 0) & (i < field.nx) & (j < field.ny)
        busy = town.grow(field.kind["built"] | field.kind["road"] | field.kind["walk"] | field.kind["plot"], 2)
        n = np.flatnonzero(inside)
        n = n[busy[j[n], i[n]]]
        z[n] = np.minimum(z[n], field.z[j[n], i[n]] - 0.35)

    where = {}
    for n, q in enumerate(zip(J.tolist(), I.tolist())):
        where[q] = n
    faces = [(a, b, c, e) for (q, p), a in where.items() if (b := where.get((q, p + 1))) is not None and (c := where.get((q + 1, p + 1))) is not None and (e := where.get((q + 1, p))) is not None]
    me = bpy.data.meshes.new("Natural shore")
    me.from_pydata(np.stack([x, y, z], 1).tolist(), [], faces)
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    rock = smooth((19 - s) / 11) * (1 - sand)
    for name, v in (("rock", rock), ("wet", np.zeros(len(x))), ("open", smooth((d - 2) / 10) * 0 + 1), ("sand", sand * smooth((26 - s) / 8))):
        me.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", v.astype(np.float32))
    me.materials.append(surface())
    o = bpy.data.objects.new("Natural shore", me)
    group.objects.link(o)

    # The sea cuts across the procedural relief. Keep each dry strip
    # connected by grid edges to the interior of the island. A diagonal
    # alone could disappear when a different exporter splits the quad.
    edges = np.empty((len(me.edges), 2), np.int32)
    me.edges.foreach_get("vertices", edges.ravel())
    xyz = np.column_stack((x, y, z)).astype(np.float32)
    labels = detached(xyz, edges, mainland(isle))
    loose = labels >= 0
    if loose.any():
        print("SHORE detached procedural tips", len(np.unique(labels[loose])), "parts,", int(loose.sum()),
              "vertices, highest", round(float(z[loose].max() - SEA), 3), "m", flush=True)
        z[loose] = SEA - 0.05
        xyz[:, 2] = z
        me.vertices.foreach_set("co", xyz.ravel())
        me.update()
    shore_check(o, isle)

    rnd = np.random.default_rng(372)
    spots = np.flatnonzero(~loose & (s > -2.8) & (s < 7.0) & (sand < 0.25) & (end > 0.9))
    # In drifts, not evenly, thickest at the water
    drift = noise(x[spots], y[spots], 19, 2, seed=8)
    chance = np.clip(0.11 * (1 + 1.6 * drift) * np.exp(-(s[spots] / 3.4) ** 2), 0, 0.40) * CELL ** 2
    spots = spots[rnd.random(len(spots)) < chance]
    size = np.clip(np.exp(rnd.normal(-0.55, 0.62, len(spots))), 0.18, 2.8)
    skins = {}
    stock = stones.rocks(detail)
    who = rnd.choice(len(stock), len(spots), p=np.array([q for _, q in stock]) / sum(q for _, q in stock))
    for n, (rock_, _) in enumerate(stock):
        kind = rock_["kind"]
        skins[kind] = skins.get(kind) or weathered(stones.paint(kind))
        rock_.materials.clear()
        rock_.materials.append(skins[kind])
        rock_.polygons.foreach_set("material_index", np.zeros(len(rock_.polygons), np.int32))
        high = float(np.ptp([v.co.z for v in rock_.vertices]))
        sow(f"Shore rocks {n}", bpy.data.objects.new(f"Shore rock {n}", rock_),
            [(float(x[a]), float(y[a]), float(z[a] + (0.5 - 0.36) * high * k), float(rnd.uniform(0, 6.28)), float(k), float(rnd.normal(0, 0.22))) for a, k in zip(spots[who == n], size[who == n])], group)
    count = len(spots)
    sink(hills, wild, other, isle)
    print("NATURAL SHORE", int(wild.length), "m", len(faces), "faces", count, "boulders", flush=True)
    return o


def weathered(m):
    """The quay's stones were freshly tipped. These have lain in the weather, greyer and darker."""
    n, l = m.node_tree.nodes, m.node_tree.links
    into = next(x for x in n if x.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    if into.is_linked:
        t = n.new("ShaderNodeMix")
        t.data_type, t.blend_type = "RGBA", "MULTIPLY"
        t.inputs[0].default_value, t.inputs[7].default_value = 1, (0.52, 0.50, 0.46, 1)
        l.new(into.links[0].from_socket, t.inputs[6])
        l.new(t.outputs[2], into)
    return m


def surface():
    """Pale limestone, dark where the sea keeps it wet, with thin growth further up. Sand at the head of the little bay."""
    import materials as M
    from town import attribute, hill_look, times

    t = M.Tree("Shore")
    at = t.place()
    mid, fine, grit = t.noise(at, 0.19, 5, 0.62), t.noise(at, 0.9, 5, 0.68), t.noise(at, 4.2, 4, 0.7)
    scan, _, h = t.scan("coast_sand_rocks_02", 7.0)
    grey = t.add("ShaderNodeHueSaturation")
    grey.inputs["Saturation"].default_value, grey.inputs["Value"].default_value = 0.45, 1.5
    t.links.new(scan, grey.inputs["Color"])
    stone = t.mix(M.srgb("b3a893"), M.srgb("8b8270"), t.ramp(mid.outputs[0], 0.36, 0.64))
    stone = t.mix(stone, M.srgb("6c6455"), t.ramp(grit.outputs[0], 0.55, 0.70))
    stone = t.mix(stone, grey.outputs[0], 0.38)
    # Joints and cracks at two sizes, dark and cut in
    warp = t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    warp.inputs[1].default_value = (0.9, 0.9, 0.9)
    t.link(fine, warp.inputs[0], "Color")
    t.link(at, warp.inputs[2])
    cracks = []
    for scale, wide in ((0.34, 0.075), (1.15, 0.10)):
        v = t.add("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
        v.inputs["Scale"].default_value = scale
        t.link(warp, v.inputs["Vector"])
        cracks.append(t.ramp(v.outputs["Distance"], 0.0, wide))
        cracks[-1] = cracks[-1].outputs[0] if hasattr(cracks[-1], "outputs") else cracks[-1]
    # They show in patches: elsewhere they are worn smooth or filled with grit.
    worn = t.ramp(t.noise(at, 0.33, 4, 0.6).outputs[0], 0.40, 0.62)
    lift = t.add("ShaderNodeMath", operation="MULTIPLY_ADD", use_clamp=True)
    lift.inputs[1].default_value = 1.0
    t.links.new(times(t, *cracks), lift.inputs[0])
    t.links.new(worn, lift.inputs[2])
    joint = lift.outputs[0]
    stone = t.mix(t.mix(stone, M.srgb("574e40"), 0.62), stone, joint)
    # Height above the water, with a ragged line
    place = t.add("ShaderNodeSeparateXYZ")
    t.link(t.add("ShaderNodeNewGeometry"), place.inputs[0], "Position")
    level = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    level.inputs[1].default_value, level.inputs[2].default_value = -0.9, 0.45 - SEA
    t.links.new(fine.outputs[0], level.inputs[0])
    above = t.add("ShaderNodeMath", operation="ADD")
    t.link(place, above.inputs[0], "Z")
    t.link(level, above.inputs[1])
    stone = t.mix(stone, M.srgb("4b463b"), times(t, t.ramp(above.outputs[0], 0.95, 0.40), 0.85))
    stone = t.mix(stone, M.srgb("211f1a"), times(t, t.ramp(above.outputs[0], 0.42, 0.16), 0.9))
    land, bump = hill_look(t, at)
    k = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    k.inputs[1].default_value, k.inputs[2].default_value = 0.9, -0.45
    t.links.new(mid.outputs[0], k.inputs[0])
    r = t.add("ShaderNodeMath", operation="ADD")
    t.links.new(attribute(t, "rock"), r.inputs[0])
    t.link(k, r.inputs[1])
    colour = t.mix(land, stone, t.ramp(r.outputs[0], 0.30, 0.62))
    shell, _, _ = t.scan("coast_sand_rocks_02", 6.0)
    sand = t.mix(t.mix(M.srgb("b8a582"), M.srgb("a08e6d"), t.ramp(fine.outputs[0], 0.35, 0.65)), shell, 0.25)
    sand = t.mix(sand, M.srgb("6f6147"), t.ramp(above.outputs[0], 0.62, 0.30))
    colour = t.mix(colour, sand, attribute(t, "sand"))
    b = t.shader(None, 0.9)
    t.links.new(colour, b.inputs["Base Color"])
    t.links.new(t.mix((0.28, 0.28, 0.28, 1), (0.92, 0.92, 0.92, 1), t.ramp(above.outputs[0], 0.22, 0.55)), b.inputs["Roughness"])
    t.link(t.bump(grit.outputs[0], 0.5, 0.12, t.bump(times(t, joint, attribute(t, "rock")), 0.9, 0.22, t.bump(h, 0.6, 0.2, bump))), b.inputs["Normal"])
    return t.mat


if __name__ == "__main__":
    import os
    import sys
    import bpy
    if len(sys.argv) != 2:
        sys.exit("Give a town .blend file")
    with bpy.data.libraries.load(str(Path(sys.argv[1]).resolve())) as (src, dst):
        if "Natural shore" not in src.objects:
            sys.exit("No Natural shore in this file")
        dst.objects = ["Natural shore"]
    obj = dst.objects[0]
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    shore_check(obj)
    sys.stdout.flush()
    os._exit(0)
