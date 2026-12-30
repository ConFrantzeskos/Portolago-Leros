"""Write the two browser models from the released Leros.blend.

Run from the repository root with Blender 4.5 LTS.
    blender -b --factory-startup --disable-autoexec blender/Leros.blend \
        --python-exit-code 1 -P pipeline/web/export.py -- work/web

The browser copies keep the grid, the terrain and the outline of each building.
Bevelled bricks become plain boxes, palm leaflets become single blades and the
roads are drawn again from their OpenStreetMap centrelines.
"""

from collections import defaultdict
import json
from math import radians, tan
from pathlib import Path
import struct
import sys

import bmesh
import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline/atlas"))
from grid import utm
from terrain import fill

OUT = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
C = bpy.data.collections
LAKKI = (2050, -4250, 3200, -3450)
# Nominal widths in metres, used where the scene has no strip to measure.
WIDTH = dict(secondary=7, tertiary=6, unclassified=5, residential=5, living_street=5,
             pedestrian=4, service=4, track=3, steps=1.6, footway=1.6, path=1.4)
# Colours in linear light, after the published plates.
GROUND, SHORE, HILL = (0.70, 0.59, 0.42), (0.80, 0.70, 0.52), (0.45, 0.43, 0.27)
ROAD, TOWN = (0.47, 0.38, 0.32), (0.79, 0.74, 0.64)
FOLIAGE = ("Folded leaflets", "broadleaf understory", "Hanging sprays")


def mesh_objects(collection):
    return [o for o in collection.all_objects if o.type == "MESH"]


def colour(material):
    return tuple(material.diffuse_color[:3])


def read(ob, weld=0.004, angle=1.0, dissolve=True):
    """Return world vertices, triangles and material indices without inner faces."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
    if dissolve:
        faces = defaultdict(list)
        for f in bm.faces:
            faces[frozenset(v.index for v in f.verts)].append(f)
        # A pair of faces between two solids is hidden. A two-sided sheet keeps one.
        twins = []
        for group in faces.values():
            if len(group) > 1:
                joined = all(len(e.link_faces) > 2 for e in group[0].edges)
                twins += group if joined else group[1:]
        if twins:
            bmesh.ops.delete(bm, geom=twins, context="FACES")
        original = bm.copy()
        before = sum(f.calc_area() for f in bm.faces)
        bmesh.ops.dissolve_limit(bm, angle_limit=radians(angle), verts=bm.verts,
                                 edges=bm.edges, delimit={"MATERIAL"})
        # Joined faces with holes or pinched corners can triangulate badly.
        # Keep the separate faces wherever that would change the visible area.
        bmesh.ops.triangulate(bm, faces=bm.faces, ngon_method="EAR_CLIP")
        after = sum(f.calc_area() for f in bm.faces)
        if abs(before - after) > 0.001 * before:
            bm.free()
            bm = original
        else:
            original.free()
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.index_update()
    v = np.array([p.co for p in bm.verts], float).reshape(-1, 3)
    f = np.array([[p.index for p in t.verts] for t in bm.faces], int).reshape(-1, 3)
    m = np.array([t.material_index for t in bm.faces], int)
    bm.free()
    return v, f, m


def reveal(layer):
    """Evaluate the groups that are switched off, so that their objects have positions."""
    layer.exclude = layer.hide_viewport = False
    layer.collection.hide_viewport = False
    for child in layer.children:
        reveal(child)


def islands(count, faces):
    parent = np.arange(count)

    def root(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b, c in faces:
        a, b, c = root(a), root(b), root(c)
        parent[b] = a
        parent[root(c)] = a
    labels = np.array([root(a) for a in faces[:, 0]])
    order = np.argsort(labels, kind="stable")
    cuts = np.flatnonzero(np.diff(labels[order])) + 1
    return np.split(order, cuts)


BOX = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4],
                [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]])


def box(v, f):
    """Replace a closed, nearly rectangular solid with its bounding box."""
    t = v[f]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    size = np.linalg.norm(n, axis=1)
    if size.max() < 1e-10:
        return None
    x = n[size.argmax()] / size.max()
    side = n - np.outer(n @ x, x)
    length = np.linalg.norm(side, axis=1)
    if length.max() < 1e-10:
        return None
    y = side[length.argmax()] / length.max()
    axes = np.array([x, y, np.cross(x, y)])
    p = v[np.unique(f)] @ axes.T
    lo, hi = p.min(0), p.max(0)
    volume = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6
    if np.prod(hi - lo) < 1e-9 or volume / np.prod(hi - lo) < 0.88:
        return None
    a, b = lo, hi
    corners = np.array([[a[0], a[1], a[2]], [b[0], a[1], a[2]], [b[0], b[1], a[2]], [a[0], b[1], a[2]],
                        [a[0], a[1], b[2]], [b[0], a[1], b[2]], [b[0], b[1], b[2]], [a[0], b[1], b[2]]])
    # An L-shaped or tapering part can fill most of its box. Its corners give it away.
    gap = np.linalg.norm(corners[:, None] - p[None], axis=2).min(1)
    return (corners @ axes, BOX) if gap.max() < 0.04 else None


def blade(v, f):
    """Reduce a folded leaflet to two triangles through its tips and widest points."""
    p = v[np.unique(f)]
    a = p[np.linalg.norm(p - p.mean(0), axis=1).argmax()]
    b = p[np.linalg.norm(p - a, axis=1).argmax()]
    axis = (b - a) / max(np.linalg.norm(b - a), 1e-9)
    off = (p - a) - np.outer((p - a) @ axis, axis)
    i = np.linalg.norm(off, axis=1).argmax()
    j = (off @ off[i]).argmin()
    middle = (p[i] + p[j]) / 2
    wide = [middle + (p[k] - middle) * 1.7 for k in (i, j)]
    return np.array([a, wide[0], b, wide[1]]), np.array([[0, 1, 2], [0, 2, 3]])


class Model:
    """Collect coloured triangles around a local origin."""

    def __init__(self, name, origin=(0, 0, 0), extras=None):
        self.name, self.origin, self.extras = name, np.array(origin, float), extras or {}
        self.points, self.colours, self.faces, self.total = [], [], [], 0

    def add(self, v, f, rgb):
        if not len(f):
            return
        rgb = np.broadcast_to(np.asarray(rgb, float), (len(v), 3))
        self.points.append(v - self.origin)
        self.colours.append(rgb)
        self.faces.append(np.asarray(f) + self.total)
        self.total += len(v)

    def add_object(self, ob, tint=None, smallest=0.05, dissolve=True):
        v, f, m = read(ob, dissolve=dissolve)
        if not len(f):
            return
        palette = [tint or colour(slot) for slot in ob.data.materials] or [TOWN]
        leaves = any(k in ob.name for k in FOLIAGE)
        plain = defaultdict(list)
        for number, part in enumerate(islands(len(v), f)):
            faces, index = f[part], int(np.bincount(m[part]).argmax())
            points = v[np.unique(faces)]
            if np.ptp(points, axis=0).max() < smallest:
                continue
            if leaves:
                if number % 2 == 0:
                    self.add(*blade(v, faces), palette[index])
                continue
            solid = box(v, faces) if len(part) > 12 and len(set(m[part])) == 1 else None
            if solid:
                self.add(*solid, palette[index])
            else:
                for k in set(m[part]):
                    plain[int(k)].append(faces[m[part] == k])
        for index, group in plain.items():
            faces = np.concatenate(group)
            used, inverse = np.unique(faces, return_inverse=True)
            self.add(v[used], inverse.reshape(-1, 3), palette[index])

    def arrays(self):
        p = np.concatenate(self.points)[:, [0, 2, 1]] * (1, 1, -1)
        c = np.clip(np.rint(np.concatenate(self.colours) * 255), 0, 255).astype(np.uint8)
        f = np.concatenate(self.faces)
        key = np.column_stack([np.rint(p * 1000).astype(np.int64), c])
        _, first, inverse = np.unique(key, axis=0, return_index=True, return_inverse=True)
        f = inverse.reshape(-1)[f]
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        c = np.column_stack([c[first], np.full(len(first), 255, np.uint8)])
        return p[first].astype("<f4"), c, f.astype("<u4")


def write(path, models):
    """Write an uncompressed GLB. Y is up, with X east and Z south."""
    blob, views, accessors, meshes, nodes, count = bytearray(), [], [], [], [], 0

    def store(array, target, kind, component, **more):
        while len(blob) % 4:
            blob.append(0)
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=array.nbytes, target=target))
        blob.extend(array.tobytes())
        accessors.append(dict(bufferView=len(views) - 1, componentType=component,
                              count=len(array) if kind != "SCALAR" else array.size, type=kind, **more))
        return len(accessors) - 1

    for model in models:
        p, c, f = model.arrays()
        count += len(f)
        attributes = dict(
            POSITION=store(p, 34962, "VEC3", 5126, min=p.min(0).tolist(), max=p.max(0).tolist()),
            COLOR_0=store(c, 34962, "VEC4", 5121, normalized=True))
        meshes.append(dict(name=model.name, primitives=[dict(
            attributes=attributes, indices=store(f, 34963, "SCALAR", 5125), material=0)]))
        x, y, z = model.origin
        nodes.append(dict(name=model.name, mesh=len(meshes) - 1, translation=[x, z, -y], extras=model.extras))
        print(f"  {model.name:12} {len(p):8,} vertices {len(f):8,} triangles")
    while len(blob) % 4:
        blob.append(0)
    asset = dict(version="2.0", generator="pipeline/web/export.py", copyright=(
        "ConFrantzeskos and contributors, CC BY-SA 4.0. Map data OpenStreetMap contributors, ODbL. "
        "Building outlines Microsoft, CDLA Permissive 2.0. Terrain contains Copernicus WorldDEM-30."))
    text = json.dumps(dict(
        asset=asset, scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes,
        materials=[dict(doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1))],
        accessors=accessors, bufferViews=views, buffers=[dict(byteLength=len(blob))]),
        ensure_ascii=False, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(blob)) +
                     struct.pack("<I4s", len(text), b"JSON") + text +
                     struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    print(f"{path.name}: {count:,} triangles, {path.stat().st_size / 1e6:.1f} MB before compression")


def ground(anchors, ratio=0.42):
    """Join the terrain sheets and thin them away from the town and the sites."""
    bm = bmesh.new()
    for name in ("04 Terrain display", "02 Shoreline", "03 Southern terrain"):
        for ob in mesh_objects(C[name]):
            start = len(bm.verts)
            bm.from_mesh(ob.data)
            bm.verts.ensure_lookup_table()
            bmesh.ops.transform(bm, matrix=ob.matrix_world, verts=bm.verts[start:])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.02)
    mesh = bpy.data.meshes.new("Web terrain")
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new("Web terrain", mesh)
    bpy.context.scene.collection.objects.link(ob)
    p = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", p)
    p = p.reshape(-1, 3)
    near = (p[:, 0] > LAKKI[0]) & (p[:, 0] < LAKKI[2]) & (p[:, 1] > LAKKI[1]) & (p[:, 1] < LAKKI[3])
    for x, y in anchors:
        near |= (p[:, 0] - x) ** 2 + (p[:, 1] - y) ** 2 < 120 ** 2
    guard = ob.vertex_groups.new(name="Keep")
    guard.add(np.flatnonzero(near).tolist(), 1.0, "REPLACE")
    thin = ob.modifiers.new("Thin", "DECIMATE")
    thin.ratio, thin.vertex_group, thin.vertex_group_factor = ratio, "Keep", 1000
    thin.invert_vertex_group = True
    done = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    done.calc_loop_triangles()
    v = np.array([x.co for x in done.vertices], float)
    f = np.array([t.vertices for t in done.loop_triangles], int)
    print(f"Terrain: {len(mesh.vertices):,} to {len(v):,} vertices")
    return v, f


def paint(v):
    """Blend sand at the shore into dry ground and darker slopes."""
    z = v[:, 2:3]
    low = np.clip(z / 6, 0, 1)
    high = np.clip((z - 25) / 170, 0, 1)
    c = np.array(SHORE) * (1 - low) + np.array(GROUND) * low
    return c * (1 - high) + np.array(HILL) * high


def strip_widths(lines):
    """Measure the full width of each road strip in the scene from its centreline."""
    result = {}
    for ob in mesh_objects(C["19 Local roads"]) + mesh_objects(C["11 South roads"]):
        way = ob.name.rpartition("ID ")[2]
        if not way.isdigit() or int(way) not in lines:
            continue
        line = lines[int(way)]
        vertices = ob.data.vertices
        step = max(1, len(vertices) // 160)
        p = np.array([(ob.matrix_world @ vertices[i].co)[:2] for i in range(0, len(vertices), step)])
        a, b = line[:-1], line[1:]
        d = b - a
        t = np.clip(((p[:, None] - a) * d).sum(2) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
        gap = np.linalg.norm(p[:, None] - (a + t[..., None] * d), axis=2).min(1)
        width = 2 * float(np.percentile(gap, 92))
        if 1 <= width <= 14:
            result[int(way)] = round(width, 2)
    return result


def roads(tree):
    rows = json.loads((ROOT / "data/island/osm/roads.geojson").read_text(encoding="utf-8"))["features"]
    lines = {r["properties"]["osm_way"]: np.array([utm(*p[:2]) for p in r["geometry"]["coordinates"]]) for r in rows}
    measured = strip_widths(lines)
    print(f"Road widths: {len(measured)} measured, {len(rows) - len(measured)} nominal")
    model = Model("roads")
    rank = {k: i for i, k in enumerate(reversed(WIDTH))}
    for r in rows:
        way, kind = r["properties"]["osm_way"], r["properties"]["highway"]
        line = lines[way]
        line = line[np.append(True, np.linalg.norm(np.diff(line, axis=0), axis=1) > 0.05)]
        if len(line) < 2:
            continue
        x, y = line.mean(0)
        step = 4 if LAKKI[0] < x < LAKKI[2] and LAKKI[1] < y < LAKKI[3] else 9
        points = [line[0]]
        for a, b in zip(line[:-1], line[1:]):
            n = max(1, int(np.ceil(np.linalg.norm(b - a) / step)))
            points += [a + (b - a) * i / n for i in range(1, n + 1)]
        points = np.array(points)
        d = np.gradient(points, axis=0)
        d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
        normal = np.column_stack([-d[:, 1], d[:, 0]]) * measured.get(way, WIDTH.get(kind, 4)) / 2
        lift = 0.16 + 0.012 * rank.get(kind, 0)
        rows3 = []
        for across in (-1, 0, 1):
            for px, py in points + normal * across:
                hit = tree.ray_cast((px, py, 2000), (0, 0, -1))[0]
                rows3.append((px, py, max(hit.z if hit else 0, 0) + lift))
        n = len(points)
        f = [t for k in (0, 1) for i in range(k * n, k * n + n - 1)
             for t in ((i, i + 1, i + n), (i + 1, i + n + 1, i + n))]
        model.add(np.array(rows3), f, ROAD)
    return model


def town():
    """Join the anonymous buildings, dropping window joinery too fine for the browser."""
    tiles = {}

    def tile(prefix, x, y, size):
        i, j = int(x // size), int(y // size)
        name = f"{prefix}{i}_{j}"
        if name not in tiles:
            tiles[name] = Model(name, ((i + 0.5) * size, (j + 0.5) * size, 0))
        return tiles[name]

    def muted(c, small=False):
        """Quieten the anonymous buildings, as the published plates do."""
        dark = sum(c) / 3 < 0.13
        return c if dark and small else tuple(0.8 * t + 0.2 * s for t, s in zip(TOWN, c))

    for name in ("20 Microsoft footprints", "21 OSM footprints"):
        for ob in mesh_objects(C[name]):
            x, y, _ = ob.matrix_world @ ob.data.vertices[0].co
            tile("outlines", x, y, 2000).add_object(ob, muted(colour(ob.data.materials[0])), dissolve=False)
    dropped = 0
    for name in ("05 Context", "08 Castle and Mylos", "09 Context detail", "12 Inferred facades",
                 "15 Hall", "22 Inferred shutters"):
        for ob in mesh_objects(C[name]):
            triangles = sum(len(p.vertices) - 2 for p in ob.data.polygons)
            area = sum(p.area for p in ob.data.polygons)
            if name == "12 Inferred facades" and triangles > 600 and area / triangles < 0.09 and area < 160:
                dropped += 1
                continue
            x, y, _ = ob.matrix_world @ ob.data.vertices[0].co
            tint = None
            if name in ("12 Inferred facades", "05 Context", "15 Hall"):
                tint = muted(colour(ob.data.materials[0]), area < 45)
            tile("town", x, y, 250).add_object(ob, tint, smallest=0.12)
    print(f"Omitted {dropped} dense joinery objects")
    return [tiles[k] for k in sorted(tiles)]


def sites(records):
    models = []
    for c in C:
        key = str(c.get("Site key", ""))
        objects = [o for o in c.objects if o.type == "MESH"] if key else []
        if not objects:
            continue
        p = records[key]
        lost = p["status"] == "lost"
        model = Model("site-" + key, (p["x"], p["y"], p["z"]), dict(key=key, lost=lost))
        for ob in objects:
            model.add_object(ob, smallest=0.03)
        want = np.array([ob.matrix_world @ v.co for ob in objects for v in ob.data.vertices])
        have = np.concatenate(model.points) + model.origin
        moved = max(abs(want.min(0) - have.min(0)).max(), abs(want.max(0) - have.max(0)).max())
        assert moved < 0.1, f"Building {key} moved by {moved:.2f} m"
        models.append(model)
    return sorted(models, key=lambda m: m.name)


def cameras(records):
    """Export the published camera stops as positions, targets and vertical angles."""
    views = {}
    for marker in bpy.context.scene.timeline_markers:
        if marker.frame < 13001 or not marker.camera:
            continue
        ob = marker.camera
        m = ob.matrix_world
        position, forward = m.translation, -m.col[2].xyz.normalized()
        key = next((k for k, p in records.items() if p["frame"] == marker.frame),
                   {15737: "gonia", 15809: "centre", 15881: "leros"}.get(marker.frame))
        if key in records and records[key].get("bounds"):
            lo, hi = np.array(records[key]["bounds"])
            distance = float(np.linalg.norm((lo + hi) / 2 - np.array(position)))
        else:
            distance = max(position.z / max(-forward.z, 0.05), 40)
        target = position + forward * distance
        angle = ob.data.angle_y
        if ob.data.type == "ORTHO":
            # Step back until a 27 degree lens covers the height of the flat view.
            angle = radians(27)
            position = target - forward * (ob.data.ortho_scale * 9 / 32 / tan(angle / 2))
        views[key] = dict(eye=[round(v, 2) for v in (position.x, position.z, -position.y)],
                          target=[round(v, 2) for v in (target.x, target.z, -target.y)],
                          angle=round(float(np.degrees(angle)), 2))
    return views


def main():
    if Path(bpy.data.filepath).name != "Leros.blend":
        raise SystemExit("Open blender/Leros.blend first")
    OUT.mkdir(parents=True, exist_ok=True)
    reveal(bpy.context.view_layer.layer_collection)
    bpy.context.view_layer.update()
    features = json.loads((ROOT / "docs/island.geojson").read_text(encoding="utf-8"))["features"]
    records = {f["id"]: f["properties"] for f in features}
    print(fill(C["04 Terrain display"].all_objects[0]), "triangles added to close the terrain gap")
    v, f = ground([(p["x"], p["y"]) for p in records.values()])
    tree = BVHTree.FromPolygons(v.tolist(), f.tolist())
    terrain = Model("terrain")
    terrain.add(v, f, paint(v))
    write(OUT / "leros-ground.glb", [terrain, roads(tree)] + town())
    built = sites(records)
    write(OUT / "leros-sites.glb", built)
    views = cameras(records)
    for key, p in records.items():
        if key not in views:
            views[key] = None
    (OUT / "leros-3d.json").write_text(json.dumps(dict(views=views), separators=(",", ":"), sort_keys=True) + "\n")
    print(f"{len(built)} site models, {sum(v is not None for v in views.values())} camera views")


main()
