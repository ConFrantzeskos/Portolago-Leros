"""One building for the browser, with the soft light of Cycles worked into it.

python bake.py <building.blend> <raw.npz> --at 2732 -3843.2 --near 19 --fine 0.5 --wide 1.4 --rays 64

Takes the finished building from a file, thins what is too rich for a telephone and cuts large faces into smaller ones. Then it sets a small white card every
hand's breadth in front of every surface and lets Cycles work out what light falls on each from the sky and from sunlit walls. The sun itself is left out:
the page draws it live, so its shadows stay sharp (pipeline/web/inside.js). light.py then carries the cards' light to the walls and writes the
browser's file, which holds, for every corner, place, direction, paint and the soft light on either face.
x east, y up, z south, in metres from `--at`, so that pipeline/web/walker.js can walk it. Shape and place are the building's own: only leaves are thinned,
and only the mesh is cut, never moved.
Paint is stored as its square root, light as the square root of a quarter of it, so that eight bits hold shade and brightness. The page turns them back.
What this leaves out: the sheen of polished floors, glass, and the grain of plaster and stone.
"""

import argparse
import hashlib
import re
import sys
import time
from math import cos, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import bpy
import bmesh  # the module needs bpy first
import numpy as np
from mathutils import Matrix, Vector

p = argparse.ArgumentParser()
p.add_argument("blend"); p.add_argument("out")
p.add_argument("--at", type=float, nargs=2, required=True)
p.add_argument("--near", type=float, default=19); p.add_argument("--fine", type=float, default=0.5); p.add_argument("--wide", type=float, default=1.4)
p.add_argument("--bulbs", type=float, default=0, help="watts for every bulb and globe that hangs where daylight hardly comes")
p.add_argument("--rays", type=int, default=64); p.add_argument("--hour", type=float, default=10.5); p.add_argument("--leaves", type=float, default=0.12)
p.add_argument("--ground", type=float, default=0.8); p.add_argument("--save"); p.add_argument("--cards", help="a file that keeps the light measured, to be used again"); p.add_argument("--reach", type=float, default=70); p.add_argument("--without", default="^Scar", help="names to leave out, a regular expression")
p.add_argument("--thin", action="append", default=[], help="name=share: keep this share of the triangles of every part with the name, for example tamarisk=0.03")
a = p.parse_args([x for x in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else sys.argv[1:])
t0 = time.time()
say = lambda *x: print(f"{time.time() - t0:6.1f} s", *x, flush=True)

bpy.ops.wm.open_mainfile(filepath=a.blend)
scene = bpy.context.scene
home = Matrix.Translation((-a.at[0], -a.at[1], 0))
LEAFY = ("folded", "arching", "hanging", "understory", "leaf", "frond")
graph = bpy.context.evaluated_depsgraph_get()
parts = []
for i in graph.object_instances:
    o = i.object
    if o.type != "MESH" or o.original.hide_render or not o.data.polygons or (a.without and re.search(a.without, o.original.name)):
        continue
    box = np.array([home @ i.matrix_world @ Vector(c) for c in o.bound_box])[:, :2]
    if np.linalg.norm(np.clip(0, box.min(0), box.max(0))) > a.reach:
        continue
    me = bpy.data.meshes.new_from_object(o, preserve_all_data_layers=True, depsgraph=graph)
    parts.append((o.original.name, me, home @ i.matrix_world.copy()))
bpy.data.batch_remove([o for o in bpy.data.objects])
say(len(parts), "parts")


def cut(v, look, fine, wide):
    """Halve every triangle at its longest edge until none is longer than its place allows. v: n x 3 corners x 5, place and pattern."""
    done, marks = [], []
    while len(v):
        side = np.linalg.norm((v - np.roll(v, -1, 1))[..., :3], axis=2)          # corner k to corner k + 1
        k, far = side.argmax(1), np.hypot(v[..., 0], v[..., 1]).min(1)
        limit = np.where(far < a.near, fine, wide)
        # A sliver, such as the edge of a brick, needs no fine cut: the light hardly changes across it.
        thin = np.linalg.norm(np.cross((v[:, 1] - v[:, 0])[:, :3], (v[:, 2] - v[:, 0])[:, :3]), axis=1) / side.max(1) < 0.02
        long = side.max(1) > np.where(thin, limit * 2, limit)
        done.append(v[~long]); marks.append(look[~long])
        v, look, k = v[long], look[long], k[long]
        r = np.arange(len(v)); p0, p1, p2 = v[r, k], v[r, (k + 1) % 3], v[r, (k + 2) % 3]
        mid = (p0 + p1) / 2
        v = np.concatenate([np.stack([p0, mid, p2], 1), np.stack([mid, p1, p2], 1)]); look = np.concatenate([look, look])
    return np.concatenate(done), np.concatenate(marks)


def rise(v, least=0.0125, to=0.009):
    """A tile or an inlaid line that stands a hair proud of its floor sinks into it when the file is packed. Here it stands nine more."""
    low, high = v[..., 2].min(1), v[..., 2].max(1); face = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); upright = np.abs(face[:, 2]) < 0.05 * np.linalg.norm(face, axis=1)
    side = (high - low > 0.0003) & (high - low < least) & upright
    if not side.any(): return v
    name = lambda p: np.round(p / 0.0002).astype(np.int64) @ np.array([1, 2000003, 4000037000])
    top = v[side][v[side][..., 2] > (low[side] + high[side])[:, None] / 2]; v = v.copy()
    v[..., 2] += np.isin(name(v.reshape(-1, 3)), name(top)).reshape(-1, 3) * to
    return v


def corners(me, m):
    """The mesh as loose triangles in the walk's own metres, with the paint of each."""
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    at = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", at)
    at = at.reshape(-1, 3) @ np.array(m.to_3x3()).T + np.array(m.translation)
    t = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get("vertices", t)
    look = np.empty(n, np.int32); me.loop_triangles.foreach_get("material_index", look)
    uv = np.zeros((len(me.loops), 2), np.float32)                        # where the corner lies on a photograph or a print, for the paint that is taken from one
    if me.uv_layers.active: me.uv_layers.active.data.foreach_get("uv", uv.ravel())
    o = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get("loops", o)
    return at[t].reshape(-1, 3, 3), look, uv[o].reshape(-1, 3, 2)


paints, soup, looks, rows, frames = [], [], [], [], {}
for name, me, m in parts:
    low = name.lower(); leafy = any(w in low for w in LEAFY)
    share = next((float(t.rsplit("=", 1)[1]) for t in a.thin if re.search(t.rsplit("=", 1)[0], name)), a.leaves)
    if (leafy or share != a.leaves) and sum(len(f.vertices) - 2 for f in me.polygons) > 4000:
        ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
        ob.modifiers.new("thin", "DECIMATE").ratio = share
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(ob)
    else:                                                                # every solid shows its outer face
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(me); bm.free()
    v, k, uv = corners(me, m)
    if m.determinant() < 0: v, uv = v[:, ::-1], uv[:, ::-1]
    keep = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1) > 1e-8
    v, k, uv = v[keep], k[keep], uv[keep]
    v = np.concatenate([v if leafy else rise(v), uv], 2)
    if not leafy: v, k = cut(v, k, a.fine, a.wide)
    base = {}
    pane = [i for i, mat in enumerate(me.materials) if mat and re.fullmatch(r"(Town hall g|G)lass(\.\d+)?", mat.name)]                # clear panes: seen through, so left out
    if pane: v, k = v[~np.isin(k, pane)], k[~np.isin(k, pane)]
    if not len(v): continue
    for i, mat in enumerate(me.materials or [None]):
        if mat not in paints: paints.append(mat)
        base[i] = paints.index(mat)
        if mat: frames.setdefault(mat, []).append((len(v), m.copy()))
    look = np.array([base.get(i, base[0]) for i in range(max(base) + 1)])[np.clip(k, 0, max(base))]
    soup.append(v); looks.append(look); rows.append((len(v), name))
v, look = np.concatenate(soup), np.concatenate(looks); v, uv = v[..., :3], v[..., 3:]
say(len(v), "triangles"); [print("   ", *r) for r in sorted(rows, reverse=True)[:12]]
# Corners at one place that face much the same way share their light. A crisp edge keeps its own on each side.
face = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); face /= np.linalg.norm(face, axis=1)[:, None] + 1e-12
key = np.concatenate([np.round(v.reshape(-1, 3) / 0.001).astype(np.int64), np.round(np.repeat(face, 3, 0) * 3).astype(np.int64), np.repeat(look, 3)[:, None]], 1)
_, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
at, uv, back = v.reshape(-1, 3)[first], uv.reshape(-1, 2)[first], back.reshape(-1, 3)
good = (back[:, 0] != back[:, 1]) & (back[:, 1] != back[:, 2]) & (back[:, 0] != back[:, 2]); back, look = back[good], look[good]
me = bpy.data.meshes.new("walk"); me.vertices.add(len(at)); me.vertices.foreach_set("co", at.astype(np.float32).ravel())
me.loops.add(len(back) * 3); me.loops.foreach_set("vertex_index", back.astype(np.int32).ravel())
me.polygons.add(len(back)); me.polygons.foreach_set("loop_start", np.arange(0, len(back) * 3, 3, dtype=np.int32)); me.update(calc_edges=True)
for mat in paints: me.materials.append(mat)
for name in dict.fromkeys(["UVMap", *(q.uv_map for mat in paints if mat and mat.node_tree for t in [mat.node_tree, *(g.node_tree for g in mat.node_tree.nodes if g.type == "GROUP" and g.node_tree)] for q in t.nodes if q.type == "UVMAP" and q.uv_map)]):
    if len(me.uv_layers) < 8: me.uv_layers.new(name=name, do_init=False).data.foreach_set("uv", uv[back.ravel()].astype(np.float32).ravel())
me.uv_layers[0].active_render = True
me.polygons.foreach_set("material_index", look.astype(np.int32)); me.update()
one = bpy.data.objects.new("walk", me); scene.collection.objects.link(one); made = [one]
say(len(at), "corners")

# The street and the land outside, so that a gate doesn't open on nothing.
earth = bpy.data.materials.new("earth"); earth.use_nodes = True
earth.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.42, 0.36, 0.27, 1)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=90, y_segments=90, size=60); bmesh.ops.triangulate(bm, faces=bm.faces[:])
bm.normal_update(); bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.z < 0]); g = bpy.data.meshes.new("earth")
bm.to_mesh(g); bm.free(); g.materials.append(earth)
e = bpy.data.objects.new("earth", g); e.location.z = a.ground; scene.collection.objects.link(e); made.append(e)

# Sun and sky of 21 April at the hour asked for
import light as L
up, bearing = L.sun_at(L.DAY, a.hour)
w = bpy.data.worlds.new("sky"); w.use_nodes = True; scene.world = w
sky = w.node_tree.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"; sky.sun_disc = False; sky.sun_elevation = radians(up)
sky.sun_rotation = radians(bearing); w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes["Background"].inputs[0])
w.node_tree.nodes["Background"].inputs[1].default_value = 0.17
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3.6; sun.data.angle = radians(0.53); sun.data.color = (1, 0.93, 0.83)
b, h = radians(bearing), radians(up)
sun.rotation_euler = Vector((sin(b) * cos(h), cos(b) * cos(h), sin(h))).to_track_quat("Z", "Y").to_euler(); scene.collection.objects.link(sun)

scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.max_bounces = 6; scene.cycles.diffuse_bounces = 5
scene.cycles.sample_clamp_indirect = 3; scene.cycles.use_adaptive_sampling = False; scene.render.threads_mode = "AUTO"
bpy.ops.object.select_all(action="DESELECT")
for o in made:
    if not o.data.materials: o.data.materials.append(earth)
    o.select_set(True)
bpy.context.view_layer.objects.active = made[0]
bpy.ops.object.join()
one = bpy.context.view_layer.objects.active; me = one.data; n = len(me.vertices)
say("one mesh,", n, "corners; sun", round(up), round(bearing))
at = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", at); at = at.reshape(-1, 3)
tri = np.empty(len(me.loops), np.int32); assert len(tri) == 3 * len(me.polygons); me.loops.foreach_get("vertex_index", tri); tri = tri.reshape(-1, 3)
turn = np.cross(at[tri[:, 1]] - at[tri[:, 0]], at[tri[:, 2]] - at[tri[:, 0]]); size = np.linalg.norm(turn, axis=1) / 2; turn /= 2 * size[:, None] + 1e-12
nor = np.stack([np.bincount(tri.ravel(), np.repeat(turn[:, k] * size, 3), n) for k in range(3)], 1); nor /= np.linalg.norm(nor, axis=1)[:, None] + 1e-12


def bake(o, rays, **passes):
    """What Cycles finds at every corner of one object."""
    mesh = o.data
    if "light" not in mesh.color_attributes: mesh.color_attributes.new("light", "FLOAT_COLOR", "POINT")
    mesh.color_attributes.active_color = mesh.color_attributes["light"]
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    k = scene.render.bake; k.target = "VERTEX_COLORS"; k.use_clear = False; scene.cycles.samples = rays
    k.use_pass_direct, k.use_pass_indirect, k.use_pass_color = (passes.get(x, False) for x in ("direct", "indirect", "color"))
    bpy.ops.object.bake(type="DIFFUSE")
    c = np.empty(len(mesh.vertices) * 4, np.float32); mesh.color_attributes["light"].data.foreach_get("color", c)
    return c.reshape(-1, 4)[:, :3].copy()


def plain(mats):
    """Metal, leaves, cloth, fruit and glazes give no diffuse colour of their own. For the paint alone they count as painted. Returns what sets them right again."""
    undo = []
    for mat in filter(None, mats):
        t = mat.node_tree
        for q in list(t.nodes) if t else []:
            if q.type == "BSDF_PRINCIPLED":
                for m in (q.inputs[x] for x in ("Metallic", "Subsurface Weight", "Transmission Weight")):
                    for l in list(m.links): undo.append((t.links.new, l.from_socket, m)); t.links.remove(l)
                    undo.append((setattr, m, "default_value", m.default_value)); m.default_value = 0
            elif q.type in ("BSDF_TRANSLUCENT", "BSDF_GLOSSY", "BSDF_METALLIC", "BSDF_GLASS"):
                d = t.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (0.46, 0.53, 0.49, 1) if q.type == "BSDF_GLASS" else q.inputs[0].default_value        # a tumbler is a pale green grey
                for l in list(q.inputs[0].links): t.links.new(l.from_socket, d.inputs[0])
                for l in list(q.outputs[0].links): undo.append((t.links.new, q.outputs[0], l.to_socket)); t.links.new(d.outputs[0], l.to_socket)
    return undo


# Paint that is laid out in a part's own metres, such as courses and bands, keeps that part's frame though all parts are now one.
held, done = [], set()
for mat, use in frames.items():
    m = max(use, key=lambda x: x[0])[1]; hook = next((h for h, n in held if n == m), None)
    if hook is None: hook = bpy.data.objects.new("frame", None); scene.collection.objects.link(hook); hook.matrix_world = m; held.append((hook, m))
    trees = [mat.node_tree] if mat.node_tree else []
    while trees:
        t = trees.pop()
        for q in t.nodes:
            if q.type == "TEX_COORD" and not q.object: q.object = hook
            if q.type == "GROUP" and q.node_tree and q.node_tree not in done: done.add(q.node_tree); trees.append(q.node_tree)
bpy.context.view_layer.update(); say(len(held), "frames of paint")
undo = plain(me.materials); paint = bake(one, 2, color=True)
for f, *x in undo: f(*x)
say("paint", np.median(paint, 0).round(2))


def cell(p, d, side, slip, deep=0):
    """One number for the box that a point lies in and the way it faces. With `deep`, also for how far forward it lies, in slices of that many
    metres: the outer face of a wall and the back of the lining behind it then stay apart."""
    q = np.concatenate([np.floor(p / side + slip[:3]), np.round(d * 1.4 + slip[3:] * 0.4)], 1).astype(np.int64)
    name = (q * np.array([73856093, 19349663, 83492791, 2654435761, 1640531513, 961748927])).sum(1)
    if deep: name += np.floor(((p - (q[:, :3] + 0.5 - slip[:3]) * side) * d).sum(1) / deep + slip[3] + 0.5).astype(np.int64) * 7368787
    return name


# Where the corners lie far apart, a speckled floor or wall would smear its grain from one to the next: there each takes the mean of
# two metres along and half a metre up. A tiled floor so keeps its colour, though not its tiles.
what = np.empty(len(tri), np.int32); me.polygons.foreach_get("material_index", what)
broad = np.zeros(n, bool); broad[tri[np.linalg.norm(at[tri] - at[np.roll(tri, 1, 1)], axis=2).max(1) > 0.14]] = True; kind = np.zeros(n, np.int64); kind[tri] = what[:, None]
even, turns = np.zeros((n, 3)), 6
for _ in range(turns):
    _, back = np.unique(cell(at * (0.25, 0.25, 1), nor * 0, 0.5, np.concatenate([np.random.default_rng(_).random(3), np.zeros(3)])) * 1000 + kind, return_inverse=True)
    count = np.bincount(back); even += (np.stack([np.bincount(back, paint[:, k]) for k in range(3)], 1) / count[:, None])[back] / turns
paint[broad] = even[broad]

# The cards: about one for every quarter of a metre of every surface, in the middle of a triangle, half a centimetre in front of it
rng = np.random.default_rng(1938)
mid = at[tri].mean(1); order = rng.permutation(len(tri))
order = order[np.argsort(size[order] < 1e-4, kind="stable")]           # crumbs last
_, pick = np.unique(cell(mid[order], turn[order], 0.32, np.zeros(6)), return_index=True); pick = order[pick]
pick = pick[size[pick] > 1e-7]
sides = np.concatenate([turn[pick], -turn[pick]])        # both faces: a building's file doesn't always say which is the outer
spot = np.concatenate([mid[pick]] * 2) + sides * 0.005
aside = np.cross(sides, np.where(np.abs(sides[:, 2:]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]])); aside /= np.linalg.norm(aside, axis=1)[:, None]
over = np.cross(sides, aside)
white = bpy.data.materials.new("card"); white.use_nodes = True; white.node_tree.nodes.clear()
sh, out = white.node_tree.nodes.new("ShaderNodeBsdfDiffuse"), white.node_tree.nodes.new("ShaderNodeOutputMaterial"); sh.inputs[0].default_value = (1, 1, 1, 1)
white.node_tree.links.new(sh.outputs[0], out.inputs[0])
air = w.node_tree.nodes["Background"].inputs[1]; bright = air.default_value


def bulbs(watts):
    """A point of light just under every bulb and globe; [light, its corners] for each. Those that hang in daylight are put out again after the first look."""
    mine = [i for i, m in enumerate(me.materials) if m and re.search("bulb|opal", m.name, re.I)]; group, lamps = {}, []
    for v in np.unique(tri[np.isin(what, mine)]): group.setdefault(tuple(np.floor(at[v] / 0.4).astype(int)), []).append(v)
    for c in list(group):
        if c not in group: continue
        v = [x for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) for x in group.pop((c[0] + i, c[1] + j, c[2] + k), [])]; low, high = at[v].min(0), at[v].max(0)
        if (high - low).max() > 0.45: continue
        l = bpy.data.objects.new("bulb", bpy.data.lights.new("bulb", "POINT")); l.data.energy = watts; l.data.shadow_soft_size = 0.03; l.data.color = (1, 0.86, 0.68)
        l.location = (*(low + high)[:2] / 2, low[2] - 0.05); scene.collection.objects.link(l); lamps.append((l, v))
    return lamps


DARK = 0.018            # a hall with a glazed door has 0.026, a windowless passage 0.003 to 0.009
lamps = bulbs(a.bulbs) if a.bulbs else []


def light_on(spot, aside, over, rays):
    """The soft light on small white cards: from the sky, and from walls and floors that the sun shines on."""
    card = np.stack([spot + aside * 1e-3, spot - aside * 5e-4 + over * 8e-4, spot - aside * 5e-4 - over * 8e-4], 1)
    cm = bpy.data.meshes.new("cards"); cm.vertices.add(len(card) * 3); cm.vertices.foreach_set("co", card.astype(np.float32).ravel())
    cm.loops.add(len(card) * 3); cm.loops.foreach_set("vertex_index", np.arange(len(card) * 3, dtype=np.int32))
    cm.polygons.add(len(card)); cm.polygons.foreach_set("loop_start", np.arange(0, len(card) * 3, 3, dtype=np.int32)); cm.update(calc_edges=True); cm.materials.append(white)
    cards = bpy.data.objects.new("cards", cm); scene.collection.objects.link(cards)
    for k in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow", "visible_volume_scatter"): setattr(cards, k, False)
    sun.hide_render, air.default_value = True, bright; soft = bake(cards, rays, direct=True, indirect=True)
    for l, _ in lamps: l.hide_render = True
    sun.hide_render, air.default_value = False, 0; soft += bake(cards, rays, indirect=True)
    for l, _ in lamps: l.hide_render = False
    bpy.data.objects.remove(cards); say(len(card), "cards,", rays, "rays")
    return soft.reshape(-1, 3, 3).mean(1)


# A first look with few rays finds the half that lie buried; the rays are then spent on the rest.
# Kept light belongs to one shape on one ground: on another it tears the walls, so it carries a mark and is measured again when the mark differs.
mark = hashlib.sha256(np.round(at, 3).astype(np.float32).tobytes() + np.round([a.ground, *a.at] + [a.bulbs] * (a.bulbs > 0), 3).tobytes()).hexdigest()
kept = np.load(a.cards) if a.cards and Path(a.cards).exists() else {}
if "mark" in kept and str(kept["mark"]) == mark:
    spot, sides, soft = kept["spot"], kept["sides"], kept["soft"]; aside = None; say(len(spot), "cards read again")
else:
    look = light_on(spot, aside, over, 3)
    if lamps:                                                           # which hang in the dark? the lamps burn in the first look too, so it is taken again without them
        every, lamps = lamps, []
        for l, _ in every: l.hide_render = True
        day, open_ = np.minimum(light_on(spot, aside, over, 3).mean(1), 0.1), look.max(1) > 1e-4
        for l, v in every:
            way = np.array(l.location) - spot; far = np.linalg.norm(way, axis=1); here = day[open_ & (far < 3) & ((way * sides).sum(1) > 0.2 * far)]        # what faces the lamp, not the room behind the wall
            if len(here) > 9 and here.mean() < DARK: lamps.append((l, v)); l.hide_render = False
        say(len(lamps), "of", len(every), "lamps hang in the dark and burn,", a.bulbs, "watts")
    lit = look.max(1) > 1e-4; spot, sides, aside, over = spot[lit], sides[lit], aside[lit], over[lit]
    soft = light_on(spot, aside, over, a.rays)
    if a.cards: np.savez(a.cards, spot=spot, sides=sides, soft=soft, mark=mark)

shine = np.zeros(n)
for i, mat in enumerate(me.materials):                                  # what shines shows its own colour
    for q in (mat.node_tree.nodes if mat and mat.node_tree else []):
        if q.type not in ("BSDF_PRINCIPLED", "EMISSION"): continue
        name = "Emission Strength" if q.type == "BSDF_PRINCIPLED" else "Strength"; force = q.inputs[name].default_value
        glow = q.inputs["Emission Color" if q.type == "BSDF_PRINCIPLED" else "Color"]
        if force <= 0 or (not glow.links and max(glow.default_value[:3]) <= 0): continue        # scanned fruit comes with a lamp of full strength and no colour
        mine = np.unique(tri[what == i]); paint[mine] = np.array(glow.default_value[:3])
        shine[mine] = min(3.9, max(1.2, force))
for _, v in lamps: paint[v] = (1, 0.93, 0.8); shine[v] = 1.6
np.savez(a.out, at=at.astype(np.float32), tri=tri.astype(np.int32), nor=nor.astype(np.float32), paint=paint.astype(np.float32), shine=shine, spot=spot, sides=sides, soft=soft, near=a.near)
print("for site/inside.json:", {"sun": [round(float(x), 5) for x in (sin(b) * cos(h), sin(h), -cos(b) * cos(h))], "strength": [round(3.6 / 3.14159 * x, 4) for x in (1, 0.93, 0.83)]})
if a.save: bpy.ops.wm.save_as_mainfile(filepath=a.save)
say("written", a.out)
