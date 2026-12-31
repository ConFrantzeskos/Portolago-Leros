"""One building for the browser, with the soft light of Cycles worked into it.

python bake.py <building.blend> <out.glb> --at 2732 -3843.2 --near 19 --fine 0.5 --wide 1.4 --rays 64

Takes the finished building from a file, thins what is too rich for a telephone and cuts large faces into smaller ones. Then it sets a small white card every
hand's breadth in front of every surface and lets Cycles work out what light falls on each from the sky and from sunlit walls. The sun itself is left out:
the page draws it live, so its shadows stay sharp (pipeline/web/inside.js). The file holds, for every corner, place, direction, paint and the soft light on either face.
x east, y up, z south, in metres from `--at`, so that pipeline/web/walker.js can walk it. Shape and place are the building's own: only leaves are thinned,
and only the mesh is cut, never moved.
Paint is stored as its square root, light as the square root of a quarter of it, so that eight bits hold shade and brightness. The page turns them back.
What this leaves out: the sheen of polished floors, glass, and the grain of plaster and stone.
"""

import argparse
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
    me = bpy.data.meshes.new_from_object(o, preserve_all_data_layers=False, depsgraph=graph)
    parts.append((o.original.name, me, home @ i.matrix_world.copy()))
bpy.data.batch_remove([o for o in bpy.data.objects])
say(len(parts), "parts")


def cut(v, look, fine, wide):
    """Halve every triangle at its longest edge until none is longer than its place allows. v: n x 3 corners x 3."""
    done, marks = [], []
    while len(v):
        side = np.linalg.norm(v - np.roll(v, -1, 1), axis=2)          # corner k to corner k + 1
        k, far = side.argmax(1), np.hypot(v[..., 0], v[..., 1]).min(1)
        limit = np.where(far < a.near, fine, wide)
        # A sliver, such as the edge of a brick, needs no fine cut: the light hardly changes across it.
        thin = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1) / side.max(1) < 0.02
        long = side.max(1) > np.where(thin, limit * 2, limit)
        done.append(v[~long]); marks.append(look[~long])
        v, look, k = v[long], look[long], k[long]
        r = np.arange(len(v)); p0, p1, p2 = v[r, k], v[r, (k + 1) % 3], v[r, (k + 2) % 3]
        mid = (p0 + p1) / 2
        v = np.concatenate([np.stack([p0, mid, p2], 1), np.stack([mid, p1, p2], 1)]); look = np.concatenate([look, look])
    return np.concatenate(done), np.concatenate(marks)


def corners(me, m):
    """The mesh as loose triangles in the walk's own metres, with the paint of each."""
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    at = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", at)
    at = at.reshape(-1, 3) @ np.array(m.to_3x3()).T + np.array(m.translation)
    t = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get("vertices", t)
    look = np.empty(n, np.int32); me.loop_triangles.foreach_get("material_index", look)
    return at[t].reshape(-1, 3, 3), look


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
    v, k = corners(me, m)
    if m.determinant() < 0: v = v[:, ::-1]
    keep = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1) > 1e-8
    v, k = v[keep], k[keep]
    if not leafy: v, k = cut(v, k, a.fine, a.wide)
    base = {}
    pane = [i for i, mat in enumerate(me.materials) if mat and re.fullmatch(r"Glass(\.\d+)?", mat.name)]                # clear panes: seen through, so left out
    if pane: v, k = v[~np.isin(k, pane)], k[~np.isin(k, pane)]
    if not len(v): continue
    for i, mat in enumerate(me.materials or [None]):
        if mat not in paints: paints.append(mat)
        base[i] = paints.index(mat)
        if mat: frames.setdefault(mat, []).append((len(v), m.copy()))
    look = np.array([base.get(i, base[0]) for i in range(max(base) + 1)])[np.clip(k, 0, max(base))]
    soup.append(v); looks.append(look); rows.append((len(v), name))
v, look = np.concatenate(soup), np.concatenate(looks)
say(len(v), "triangles"); [print("   ", *r) for r in sorted(rows, reverse=True)[:12]]
# Corners at one place that face much the same way share their light. A crisp edge keeps its own on each side.
face = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); face /= np.linalg.norm(face, axis=1)[:, None] + 1e-12
key = np.concatenate([np.round(v.reshape(-1, 3) / 0.001).astype(np.int64), np.round(np.repeat(face, 3, 0) * 3).astype(np.int64), np.repeat(look, 3)[:, None]], 1)
_, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
at, back = v.reshape(-1, 3)[first], back.reshape(-1, 3)
good = (back[:, 0] != back[:, 1]) & (back[:, 1] != back[:, 2]) & (back[:, 0] != back[:, 2]); back, look = back[good], look[good]
me = bpy.data.meshes.new("walk"); me.vertices.add(len(at)); me.vertices.foreach_set("co", at.astype(np.float32).ravel())
me.loops.add(len(back) * 3); me.loops.foreach_set("vertex_index", back.astype(np.int32).ravel())
me.polygons.add(len(back)); me.polygons.foreach_set("loop_start", np.arange(0, len(back) * 3, 3, dtype=np.int32)); me.update(calc_edges=True)
for mat in paints: me.materials.append(mat)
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
    """Metal, leaves and cloth give no diffuse colour of their own. For the paint alone they count as painted. Returns what sets them right again."""
    undo = []
    for mat in filter(None, mats):
        t = mat.node_tree
        for q in list(t.nodes) if t else []:
            if q.type == "BSDF_PRINCIPLED":
                m = q.inputs["Metallic"]
                for l in list(m.links): undo.append((t.links.new, l.from_socket, m)); t.links.remove(l)
                undo.append((setattr, m, "default_value", m.default_value)); m.default_value = 0
            elif q.type in ("BSDF_TRANSLUCENT", "BSDF_GLOSSY", "BSDF_METALLIC"):
                d = t.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = q.inputs[0].default_value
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


# Where the corners lie far apart, a speckled floor or wall would smear its grain from one to the next: there each takes the mean of its half metre.
what = np.empty(len(tri), np.int32); me.polygons.foreach_get("material_index", what)
broad = np.zeros(n, bool); broad[tri[np.linalg.norm(at[tri] - at[np.roll(tri, 1, 1)], axis=2).max(1) > 0.3]] = True; kind = np.zeros(n, np.int64); kind[tri] = what[:, None]
even, turns = np.zeros((n, 3)), 6
for _ in range(turns):
    _, back = np.unique(cell(at, nor * 0, 0.5, np.concatenate([np.random.default_rng(_).random(3), np.zeros(3)])) * 1000 + kind, return_inverse=True)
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


def light_on(spot, aside, over, rays):
    """The soft light on small white cards: from the sky, and from walls and floors that the sun shines on."""
    card = np.stack([spot + aside * 1e-3, spot - aside * 5e-4 + over * 8e-4, spot - aside * 5e-4 - over * 8e-4], 1)
    cm = bpy.data.meshes.new("cards"); cm.vertices.add(len(card) * 3); cm.vertices.foreach_set("co", card.astype(np.float32).ravel())
    cm.loops.add(len(card) * 3); cm.loops.foreach_set("vertex_index", np.arange(len(card) * 3, dtype=np.int32))
    cm.polygons.add(len(card)); cm.polygons.foreach_set("loop_start", np.arange(0, len(card) * 3, 3, dtype=np.int32)); cm.update(calc_edges=True); cm.materials.append(white)
    cards = bpy.data.objects.new("cards", cm); scene.collection.objects.link(cards)
    for k in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow", "visible_volume_scatter"): setattr(cards, k, False)
    sun.hide_render, air.default_value = True, bright; soft = bake(cards, rays, direct=True, indirect=True)
    sun.hide_render, air.default_value = False, 0; soft += bake(cards, rays, indirect=True)
    bpy.data.objects.remove(cards); say(len(card), "cards,", rays, "rays")
    return soft.reshape(-1, 3, 3).mean(1)


# A first look with few rays finds the half that lie buried; the rays are then spent on the rest.
if a.cards and Path(a.cards).exists():
    kept = np.load(a.cards); spot, sides, soft = kept["spot"], kept["sides"], kept["soft"]; aside = None; say(len(spot), "cards read again")
else:
    lit = light_on(spot, aside, over, 3).max(1) > 1e-4; spot, sides, aside, over = spot[lit], sides[lit], aside[lit], over[lit]
    soft = light_on(spot, aside, over, a.rays)
    if a.cards: np.savez(a.cards, spot=spot, sides=sides, soft=soft)

# Every corner takes the mean of the cards about it that face its way, over boxes laid in many ways, so that no box shows.
def gather(face, at=at):
    c, hits = np.zeros((len(at), 3)), np.zeros(len(at))
    for side, turns, deep in ((0.45, 24, 0.16), (0.8, 16, 0.16), (1.4, 12, 0.16), (0.8, 6, 0), (1.4, 6, 0)):
        left = np.flatnonzero(hits == 0) if side > 0.5 else np.arange(len(at))
        if not len(left): break
        for _ in range(turns):
            slip = np.concatenate([rng.random(3), rng.random(3) - 0.5])
            names, back = np.unique(cell(spot, sides, side, slip, deep), return_inverse=True)
            count = np.bincount(back); mean = np.stack([np.bincount(back, soft[:, k]) for k in range(3)], 1) / count[:, None]
            mine = cell(at[left], face[left], side, slip, deep); where = np.searchsorted(names, mine).clip(0, len(names) - 1); ok = names[where] == mine
            c[left[ok]] += mean[where[ok]]; hits[left[ok]] += 1
    return c / np.maximum(hits, 1)[:, None], hits


c, hits = gather(nor)
# Both faces are kept, and the page shows the one that is looked at: a building's file doesn't always say which is the outer.
c2, hits2 = gather(-nor)
c[hits == 0], c2[hits2 == 0] = c2[hits == 0], c[hits2 == 0]
for i, mat in enumerate(me.materials):                                  # what shines shows its own colour
    for q in (mat.node_tree.nodes if mat and mat.node_tree else []):
        if q.type not in ("BSDF_PRINCIPLED", "EMISSION"): continue
        name = "Emission Strength" if q.type == "BSDF_PRINCIPLED" else "Strength"; force = q.inputs[name].default_value
        if force <= 0: continue
        mine = np.unique(tri[what == i]); paint[mine] = np.array(q.inputs["Emission Color" if q.type == "BSDF_PRINCIPLED" else "Color"].default_value[:3])
        c[mine] = c2[mine] = min(3.9, max(1.2, force)); hits[mine] = hits2[mine] = 1
print("soft light: median", np.median(c[hits > 0], 0).round(3), "high", np.percentile(c[hits > 0], 99, 0).round(3))
# Where the light changes across one triangle, as where a wall runs on above a ceiling, it is halved until the change is sharp.
for _ in range(5):
    side = np.linalg.norm(at[tri] - at[np.roll(tri, -1, 1)], axis=2); k = side.argmax(1); uneven = np.zeros(len(tri), bool)
    for soft_, found in ((c, hits), (c2, hits2)):
        bright = soft_[tri].mean(2); uneven |= (np.ptp(bright, axis=1) > 0.14 + 0.35 * bright.min(1)) & (found[tri] > 0).any(1)
    split = uneven & (side.max(1) > 0.13) & (np.abs(at[tri]).max(2).max(1) < a.near + 6)
    if not split.any(): break
    t, k = tri[split], k[split]; r = np.arange(len(t)); p0, p1, p2 = t[r, k], t[r, (k + 1) % 3], t[r, (k + 2) % 3]
    pair = np.sort(np.stack([p0, p1], 1), 1).astype(np.int64); _, first, back = np.unique(pair[:, 0] * n + pair[:, 1], return_index=True, return_inverse=True)
    p, q = p0[first], p1[first]; new = (at[p] + at[q]) / 2; way = nor[p] + nor[q]; way /= np.linalg.norm(way, axis=1)[:, None] + 1e-12
    cn, hn = gather(way, new); lost = hn == 0; cn[lost] = (c[p] + c[q])[lost] / 2; hn[lost] = np.minimum(hits[p], hits[q])[lost]
    cb, hb = gather(-way, new); lost = hb == 0; cb[lost] = (c2[p] + c2[q])[lost] / 2; hb[lost] = np.minimum(hits2[p], hits2[q])[lost]
    at, nor, c, hits, c2, hits2, paint = (np.concatenate(x) for x in ((at, new), (nor, way), (c, cn), (hits, hn), (c2, cb), (hits2, hb), (paint, (paint[p] + paint[q]) / 2)))
    m = (n + back).astype(tri.dtype); tri = np.concatenate([tri[~split], np.stack([p0, m, p2], 1), np.stack([m, p1, p2], 1)]); n = len(at)
say("after halving:", len(tri), "triangles")
seen = ((hits + hits2)[tri] > 0).any(1)                                           # what no light has found is buried in a wall
say(int((~seen).sum()), "triangles lie buried and are left out")
used, tri = np.unique(tri[seen], return_inverse=True); at, nor, c, c2, paint, n = at[used], nor[used], c[used], c2[used], paint[used], len(used); tri = tri.reshape(-1).astype(np.uint32)
eight = lambda x: np.concatenate([(np.sqrt(np.clip(x, 0, 1)) * 255 + 0.5).astype(np.uint8), np.full((n, 1), 255, np.uint8)], 1).tobytes()
up3 = lambda x: np.stack([x[:, 0], x[:, 2], -x[:, 1]], 1).astype("<f4")
at = up3(at)

import json
import struct
blob = [at.tobytes(), up3(nor).tobytes(), eight(paint), eight(c / 4), eight(c2 / 4), tri.astype("<u4").tobytes()]
views, off = [], 0
for i, x in enumerate(blob):
    views.append({"buffer": 0, "byteOffset": off, "byteLength": len(x), "target": 34963 if i == 5 else 34962}); off += len(x)
doc = {"asset": {"version": "2.0", "generator": "Portolago walk/bake.py", "copyright": "Portolago contributors, CC BY-SA 4.0"}, "scene": 0, "scenes": [{"nodes": [0]}],
       "nodes": [{"mesh": 0, "name": "walk"}], "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2, "COLOR_1": 3, "COLOR_2": 4}, "indices": 5, "material": 0}]}],
       "materials": [{"doubleSided": True}], "buffers": [{"byteLength": off}], "bufferViews": views,
       "accessors": [{"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3", "min": at.min(0).tolist(), "max": at.max(0).tolist()},
                     {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC3"},
                     {"bufferView": 2, "componentType": 5121, "normalized": True, "count": n, "type": "VEC4"},
                     {"bufferView": 3, "componentType": 5121, "normalized": True, "count": n, "type": "VEC4"},
                     {"bufferView": 4, "componentType": 5121, "normalized": True, "count": n, "type": "VEC4"},
                     {"bufferView": 5, "componentType": 5125, "count": len(tri), "type": "SCALAR"}],
       "extras": {"sun": [round(float(x), 5) for x in (sin(b) * cos(h), sin(h), -cos(b) * cos(h))], "strength": [round(3.6 / 3.14159 * x, 4) for x in (1, 0.93, 0.83)]}}
j = json.dumps(doc).encode(); j += b" " * (-len(j) % 4); data = b"".join(blob); data += b"\0" * (-len(data) % 4)
Path(a.out).write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(data)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(data), b"BIN\0") + data)
print("for site/inside.json:", json.dumps(doc["extras"]))
if a.save: bpy.ops.wm.save_as_mainfile(filepath=a.save)
say("written", a.out, round(Path(a.out).stat().st_size / 1e6, 1), "MB")
