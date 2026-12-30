"""The bank of loose stone at the foot of the sea wall, in front of the town only.

An aerial view of about 1940 and a parade photograph show pale stone tipped against the wall, from below the coping down into the water,
with gaps at a landing and at the first jetty. It stops just short of the second. Its width is measured on the aerial print, through a camera solved from the surveyed corners.
It runs from opposite the town hall to the second jetty. On both sides of that the wall drops sheer, for boats to dock.
The kinds and sizes of stone follow the bank that is there today. The evidence is set out in data/italian-buildings/README.md.

    python stones.py out.npz        drops and settles the stones of one length, which bank() then repeats along the wall
"""
import sys
from math import atan2
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

import canon

SEA, QUAY = canon.layer("land")["zero"]["above_mean_sea"], canon.layer("land")["quay"]["level"]
LENGTH, TOE = 14.0, 3.0        # one length of bank, and how far from the wall it meets the water
# Metres east on the grid, then from the wall to the water's edge.
WIDTH = [(2624, 1.8), (2633, 2.4), (2650, 2.5), (2668, 2.9), (2682, 3.3), (2694, 3.8), (2712, 3.2), (2730, 2.9), (2740, 3.4), (2756, 3.4), (2766, 3.4), (2770.5, 2.4)]
START, END = 2624.0, 2770.5     # from opposite the town hall to just short of the second jetty, both read on the print
GAPS = [(2696.8, 2701.4), (2744.8, 2752.4)]     # a landing and the first jetty
KINDS = [("namaqualand_boulders_01", r"_LOD{}$", 0.30), ("namaqualand_rocks_01", r"_LOD{}$", 0.55), ("rock_moss_set_01", r"", 0.15)]
ASSETS = Path(__file__).resolve().parents[2] / "work" / "vision" / "assets"


def rocks(detail=2):
    """The scanned stones, each as a mesh one metre long, with how often it is used."""
    import re
    out = []
    for name, pick, share in KINDS:
        with bpy.data.libraries.load(str(ASSETS / name / f"{name}.blend")) as (a, b):
            b.objects = sorted(n for n in a.objects if re.search(pick.format(detail), n))
        own = [o for o in b.objects if o.type == "MESH"]
        for o in own:
            me, long = o.data, max(o.dimensions)
            v = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3)
            lo, hi = v.min(0), v.max(0)
            me.vertices.foreach_set("co", ((v - (lo + hi) / 2) / (hi - lo).max()).ravel())
            me.update()
            me["kind"] = name
            out.append((me, share / len(own)))
            bpy.data.objects.remove(o)
    return out


def floor(d):
    """Height of the packed core under the loose stones, at a distance from the wall. The loose stones lie about 0.4 m deep on it, so the bank comes up to a hand's breadth
    under the coping and meets the water at TOE."""
    return np.interp(d, (0, 0.5, TOE, TOE + 1.6, 8), (QUAY - 0.70, QUAY - 0.78, SEA - 0.40, SEA - 0.95, SEA - 0.95))


def settle(out, count=820, seed=3):
    """Tip the stones against the wall and let them come to rest."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene, rng = bpy.context.scene, np.random.default_rng(seed)
    bpy.ops.rigidbody.world_add()
    world = scene.rigidbody_world
    world.substeps_per_frame, world.solver_iterations = 12, 20

    def body(o, kind, shape):
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.rigidbody.object_add(type=kind)
        o.rigid_body.collision_shape, o.rigid_body.friction, o.rigid_body.restitution = shape, 0.95, 0.0
        o.rigid_body.use_margin, o.rigid_body.collision_margin = True, 0.004
        o.select_set(False)

    d = np.array([0, 0.5, TOE, TOE + 1.6, 8.0])
    v = [(x, -y, z) for x in (-2, LENGTH + 2) for y, z in zip(d, floor(d))]
    me = bpy.data.meshes.new("core")
    me.from_pydata(v, [], [(i, i + 1, i + 6, i + 5) for i in range(4)])
    core = bpy.data.objects.new("core", me)
    scene.collection.objects.link(core)
    body(core, "PASSIVE", "MESH")
    for at, size in (((LENGTH / 2, 0.5, 3), (LENGTH + 4, 1, 12)), ((-0.5, -4, 3), (1, 10, 12)), ((LENGTH + 0.5, -4, 3), (1, 10, 12))):
        bpy.ops.mesh.primitive_cube_add(size=1, location=at)
        o = bpy.context.object
        o.scale = size
        bpy.ops.object.transform_apply(location=False, rotation=False)
        body(o, "PASSIVE", "BOX")
    stock = rocks(3)
    hulls = []
    for me, _ in stock:      # light stand-ins for the fall
        o = bpy.data.objects.new("t", me)
        scene.collection.objects.link(o)
        m = o.modifiers.new("d", "DECIMATE")
        m.ratio = min(1, 160 / len(me.polygons))
        light = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        hulls.append(light)
    SMALL[:] = hulls
    share = np.array([s for _, s in stock])
    share /= share.sum()
    bedded = []
    # Stones bedded in the core, so that the loose ones have something to catch on.
    for i in range(330):
        k, s, far = int(rng.choice(len(stock), p=share)), rng.uniform(0.3, 0.6), rng.uniform(0.15, TOE + 1.5)
        o = bpy.data.objects.new(f"b{i}", hulls[k])
        o.scale, o.rotation_euler, o.location = (s, s, s), rng.uniform(0, 6.28, 3), (rng.uniform(0, LENGTH), -far, floor(far) - 0.05)
        scene.collection.objects.link(o)
        body(o, "PASSIVE", "CONVEX_HULL")
        bedded.append((k, o))
    made = []
    size = np.sort(np.clip(rng.lognormal(np.log(0.36), 0.38, count), 0.16, 0.95))
    order = np.concatenate([size[: count // 3], rng.permutation(size[count // 3:])])      # the smallest go in first
    for i, s in enumerate(order):
        k = int(rng.choice(len(stock), p=share))
        o = bpy.data.objects.new(f"s{i}", hulls[k])
        o.scale = s * rng.uniform(0.85, 1.15, 3)
        o.rotation_mode = "QUATERNION"
        q = rng.normal(size=4)
        o.rotation_quaternion = q / np.linalg.norm(q)
        far = (TOE + 1.0) * rng.uniform(0.02, 1) ** 1.15 + 0.2
        o.location = (rng.uniform(0.5, LENGTH - 0.5), -far, floor(far) + 0.7 + (i // 60) * 0.8)
        scene.collection.objects.link(o)
        body(o, "ACTIVE", "CONVEX_HULL")
        o.rigid_body.mass = 1500 * s ** 3
        o.rigid_body.linear_damping, o.rigid_body.angular_damping = 0.8, 0.9
        made.append((k, o))
    last = 230 + 6 * (count // 60)
    world.point_cache.frame_end = scene.frame_end = last
    for f in range(1, last + 1):
        scene.frame_set(f)
    graph = bpy.context.evaluated_depsgraph_get()
    made += bedded
    kind = np.array([k for k, _ in made])
    place = np.array([np.array(o.evaluated_get(graph).matrix_world) for _, o in made])
    x, y, z = place[:, 0, 3], place[:, 1, 3], place[:, 2, 3]
    keep = (x > 0) & (x < LENGTH) & (y < 0) & (y > -7) & (z > SEA - 1.6) & (z < QUAY + 0.3)
    data = dict(kind=kind[keep], place=place[keep].astype(np.float32))
    see = seen(data)
    np.savez_compressed(out, levels=np.array([SEA, QUAY]), **{k: v[see] for k, v in data.items()})
    print("STONES", len(see), "seen of", keep.sum(), "of", count, "top by the wall", np.percentile(z[keep & (y > -0.6)], 90).round(2),
          "at the water", (-y[keep & (abs(z - SEA) < 0.15)]).mean().round(2), flush=True)


def stale(heap):
    """Whether a heap was tipped for another height of quay or sea than the canon gives now, or before heaps said so."""
    if not Path(heap).exists():
        return True
    with np.load(heap) as f:
        return "levels" not in f or not np.allclose(f["levels"], (SEA, QUAY), atol=0.005)


def paint(kind):
    """The scan's own picture, brought to the greys, creams and ochres of the local limestone, dark and shiny where the water reaches."""
    folder = ASSETS / kind / "textures"
    m = bpy.data.materials.new(f"Bank stone {kind[:4]}")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    skin = n["Principled BSDF"]

    def node(kind, **k):
        x = n.new(kind)
        for a, b in k.items():
            setattr(x, a, b)
        return x

    pic = node("ShaderNodeTexImage", image=bpy.data.images.load(str(next(folder.glob("*_diff_*"))), check_existing=True))
    grey = node("ShaderNodeHueSaturation")
    grey.inputs["Saturation"].default_value, grey.inputs["Value"].default_value = (0.25, 1.35) if "moss" not in kind else (0.12, 2.3)
    l.new(pic.outputs[0], grey.inputs["Color"])
    info, ramp, tint = node("ShaderNodeObjectInfo"), node("ShaderNodeValToRGB"), node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    ramp.color_ramp.interpolation = "CONSTANT"
    shades = [(0.0, "c6c3bb"), (0.24, "aeaba3"), (0.46, "d2ccbd"), (0.60, "99968f"), (0.78, "bfb39a"), (0.86, "d6d4cd"), (0.95, "b1946c")]
    e = ramp.color_ramp.elements
    while len(e) < len(shades):
        e.new(0.5)
    for x, (at, c) in zip(e, shades):
        x.position, x.color = at, (*(((int(c[i:i + 2], 16) / 255) ** 2.2) * 1.25 for i in (0, 2, 4)), 1)
    l.new(info.outputs["Random"], ramp.inputs[0])
    tint.inputs[0].default_value = 1.0
    l.new(grey.outputs[0], tint.inputs[6])
    l.new(ramp.outputs[0], tint.inputs[7])
    where, part, noise, add = node("ShaderNodeNewGeometry"), node("ShaderNodeSeparateXYZ"), node("ShaderNodeTexNoise"), node("ShaderNodeMath", operation="MULTIPLY_ADD")
    noise.inputs["Scale"].default_value = 1.7
    l.new(where.outputs["Position"], part.inputs[0])
    l.new(where.outputs["Position"], noise.inputs["Vector"])
    l.new(noise.outputs[0], add.inputs[0])
    add.inputs[1].default_value = -0.5
    l.new(part.outputs["Z"], add.inputs[2])
    def band(a, b):
        r = node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = a, b
        r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = 1, 0
        l.new(add.outputs[0], r.inputs["Value"])
        return r.outputs[0]
    wet, weed = band(SEA - 0.02, SEA + 0.16), band(SEA - 0.26, SEA - 0.10)
    dark = node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    dark.inputs[7].default_value = (0.36, 0.33, 0.28, 1)
    l.new(wet, dark.inputs[0])
    l.new(tint.outputs[2], dark.inputs[6])
    green = node("ShaderNodeMix", data_type="RGBA")
    green.inputs[7].default_value = (0.030, 0.034, 0.014, 1)
    l.new(weed, green.inputs[0])
    l.new(dark.outputs[2], green.inputs[6])
    l.new(green.outputs[2], skin.inputs["Base Color"])
    shine = node("ShaderNodeMapRange")
    shine.inputs["To Min"].default_value, shine.inputs["To Max"].default_value = 0.88, 0.30
    l.new(wet, shine.inputs["Value"])
    l.new(shine.outputs[0], skin.inputs["Roughness"])
    skin.inputs["Specular IOR Level"].default_value = 0.4
    fine = next(folder.glob("*_nor_gl_*"), None)
    if fine:
        pic2 = node("ShaderNodeTexImage", image=bpy.data.images.load(str(fine), check_existing=True))
        pic2.image.colorspace_settings.name = "Non-Color"
        bump = node("ShaderNodeNormalMap")
        l.new(pic2.outputs[0], bump.inputs["Color"])
        l.new(bump.outputs[0], skin.inputs["Normal"])
    return m


def instancer(stock):
    """Geometry nodes that put a stone on every point: which stone, how it lies and how large are kept on the point."""
    store = bpy.data.collections.new("Bank stock")      # never linked to the scene
    for i, (me, _) in enumerate(stock):
        store.objects.link(bpy.data.objects.new(f"Bank stock {i:02d}", me))
    g = bpy.data.node_groups.new("Bank stones", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n, l = g.nodes, g.links
    start, end = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    points, put, pick = n.new("GeometryNodeMeshToPoints"), n.new("GeometryNodeInstanceOnPoints"), n.new("GeometryNodeCollectionInfo")
    pick.inputs["Collection"].default_value = store
    pick.inputs["Separate Children"].default_value = pick.inputs["Reset Children"].default_value = True
    l.new(start.outputs[0], points.inputs["Mesh"])
    l.new(points.outputs[0], put.inputs["Points"])
    l.new(pick.outputs[0], put.inputs["Instance"])
    put.inputs["Pick Instance"].default_value = True
    for name, kind, to in (("kind", "INT", "Instance Index"), ("lie", "FLOAT_VECTOR", "Rotation"), ("size", "FLOAT_VECTOR", "Scale")):
        a = n.new("GeometryNodeInputNamedAttribute")
        a.data_type = kind
        a.inputs["Name"].default_value = name
        l.new(a.outputs["Attribute"], put.inputs[to])
    l.new(put.outputs[0], end.inputs[0])
    return g


def bank(line, side, group, settled, face=0.62, detail=2, gaps=GAPS):
    """Lay the settled stones along the wall. line is the middle of the wall, side is 1 if land is on its left."""
    data = np.load(settled)
    stock = rocks(detail)
    skins = {k: paint(k) for k, *_ in KINDS}
    for me, _ in stock:
        me.materials.clear()
        me.materials.append(skins[me["kind"]])
        me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32))
    nodes = instancer(stock)
    made, runs, total = [], int(np.ceil(line.length / LENGTH)), 0
    for run in range(runs):
        flip, at, kind, lie, size = run % 2, [], [], [], []
        for k, place in zip(data["kind"], data["place"]):
            m = Matrix(place.tolist())
            x, d = m.translation.x, -m.translation.y
            s = run * LENGTH + (LENGTH - x if flip else x)
            if s >= line.length - 0.5:
                continue
            p, q, r = line.interpolate(s), line.interpolate(max(s - 1.5, 0)), line.interpolate(s + 1.5)
            along = Vector((r.x - q.x, r.y - q.y)).normalized()
            out = Vector((along.y, -along.x)) * side
            if p.x - 0.9 * d < START or p.x + 0.9 * d > END:
                continue
            wide = float(np.interp(p.x, *zip(*WIDTH)))
            wide *= 1 + 0.10 * np.sin(s * 0.41) + 0.07 * np.sin(s * 1.07 + 1)
            if any(a < p.x < b for a, b in gaps):
                continue
            xy = Vector((p.x, p.y)) + out * (face + d * wide / TOE)
            m.translation = (0, 0, 0)
            m = Matrix.Rotation(atan2(along.y, along.x), 4, "Z") @ Matrix.Diagonal((-1 if flip else 1, side, 1, 1)) @ m
            _, turn, scale = m.decompose()
            low = 0.95 * (1 - min(1.0, (p.x - START) / 3, (END - p.x) / 3)) + 0.45 * (1 - min([1.0] + [max(a - p.x, p.x - b) / 1.8 for a, b in gaps]))      # it thins out at its ends
            at.append((xy.x, xy.y, place[2, 3] - low))
            kind.append(int(k))
            lie.append(tuple(turn.to_euler()))
            size.append(tuple(scale))
        if not at:
            continue
        me = bpy.data.meshes.new(f"Bank stones {run}")
        me.from_pydata(at, [], [])
        me.attributes.new("kind", "INT", "POINT").data.foreach_set("value", kind)
        for name, v in (("lie", lie), ("size", size)):
            me.attributes.new(name, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array(v, np.float32).ravel())
        o = bpy.data.objects.new(f"Bank stones {run}", me)
        group.objects.link(o)
        o.modifiers.new("stones", "NODES").node_group = nodes
        made.append(o)
        total += len(at)
    print("BANK", total, "stones along", round(line.length), "m", flush=True)
    return made


def seen(data, step=0.05):
    """Which of the settled stones can be seen from the water, the quay or the air. The rest lie buried."""
    from mathutils.bvhtree import BVHTree
    v, f, own = [], [], []
    for i, (k, place) in enumerate(zip(data["kind"], data["place"])):
        me = SMALL[int(k)]
        m = Matrix(place.tolist())
        n0 = len(v)
        v += [m @ x.co for x in me.vertices]
        f += [[n0 + j for j in p.vertices] for p in me.polygons]
        own += [i] * len(me.polygons)
    tree, hit = BVHTree.FromPolygons(v, f), set()
    for look in ((0, 0.9, -0.45), (0, 0.3, -1), (0, 0, -1), (0.6, 0.6, -0.5), (-0.6, 0.6, -0.5), (0, -0.5, -0.8), (0.8, 0, -0.5), (-0.8, 0, -0.5)):
        d = Vector(look).normalized()
        for x in np.arange(-0.5, LENGTH + 0.5, step):
            for y in np.arange(-6.5, 0, step):
                _, _, i, _ = tree.ray_cast(Vector((x, y, SEA + 0.4)) - d * 8, d)
                if i is not None:
                    hit.add(own[i])
    return np.array(sorted(hit))


SMALL = []


if __name__ == "__main__":
    settle(sys.argv[-1])
