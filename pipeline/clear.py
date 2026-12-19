"""Check a camera flight against visible evaluated Blender architecture and planting.

blender -b --factory-startup --disable-autoexec blender/Market.blend --python-exit-code 1 --python pipeline/clear.py -- data/market/path.json
Input is one {eye:[x,y,z], quat:[w,x,y,z], lens:mm} record per frame.
Writes clearance.json next to this script. No scene changes or animation bake.
"""

import bisect
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

FPS = 30
SENSOR = 36.0
ASPECT = 1920 / 1080
LIMITS = dict(surface=0.16, centre=0.50, median=0.85, foreground=0.80)
args = sys.argv[sys.argv.index("--") + 1 :]
out = Path(__file__).resolve().with_name("clearance.json")
model = Path(bpy.data.filepath)
demo = args[0] == "--demo"
if demo:
    path = [
        dict(
            eye=[-1.5, -33, z],
            quat=list(Vector((-12.0, 22.0, 8.0)).to_track_quat("-Z", "Y")),
            lens=28,
        )
        for z in [2.1, 1.0, -0.23, -0.4]
    ]
else:
    src = Path(args[0])
    assert src.resolve() != out, "Input would be overwritten"
    raw = src.read_bytes()
    path = json.loads(raw)
assert path and isinstance(path, list)
for rec in path:
    assert (
        len(rec["eye"]) == 3
        and len(rec["quat"]) == 4
        and rec["lens"] > 0
        and all(math.isfinite(v) for v in [*rec["eye"], *rec["quat"], rec["lens"]])
    )
    assert abs(Quaternion(rec["quat"]).magnitude - 1) < 0.001

# Triangulate each evaluated object once. Include bevels and filled curves. Bounds in
# world coordinates. Limit the temporary Python memory used by FromPolygons.
tic = time.monotonic()
sc = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
groups = []
objects = []
verts = []
faces = []
ends = []
names = []
kinds = {}
empty = []
nv = 0
nf = 0
count = 0


def build_group():
    global nv, nf, count
    if not nf:
        return
    tree = BVHTree.FromPolygons(
        np.concatenate(verts).tolist(), np.concatenate(faces).tolist(), all_triangles=True
    )
    groups.append((tree, tuple(ends), tuple(names)))
    count += nf
    verts.clear()
    faces.clear()
    ends.clear()
    names.clear()
    nv = nf = 0


for obj in sc.objects:
    if (
        obj.type not in ("MESH", "CURVE", "SURFACE", "FONT", "META")
        or obj.hide_render
        or not obj.visible_get()
    ):
        continue
    e = obj.evaluated_get(dg)
    temp = e.type != "MESH"
    mesh = e.to_mesh() if temp else e.data
    try:
        if not mesh or not len(mesh.polygons):
            empty.append(obj.name)
            continue
        mesh.calc_loop_triangles()
        N = len(mesh.vertices)
        M = len(mesh.loop_triangles)
        x = np.empty(3 * N, dtype=np.float32)
        y = np.empty(3 * M, dtype=np.int32)
        mesh.vertices.foreach_get("co", x)
        mesh.loop_triangles.foreach_get("vertices", y)
        mat = np.asarray(e.matrix_world, dtype=np.float32)
        verts.append(x.reshape(-1, 3) @ mat[:3, :3].T + mat[:3, 3])
        faces.append(y.reshape(-1, 3) + nv)
        nv += N
        nf += M
        ends.append(nf)
        names.append(obj.name)
        kinds[obj.type] = kinds.get(obj.type, 0) + 1
        if nf >= 750000:
            build_group()
    finally:
        if temp:
            e.to_mesh_clear()
build_group()
assert groups
print(
    "World-space BVH",
    count,
    "triangles",
    kinds,
    len(groups),
    "batches",
    round(time.monotonic() - tic, 2),
    "s",
    flush=True,
)
INF = 100000.0


def nearest(p):
    best, who = INF, None
    for tree, ends, names in groups:
        _a, _b, k, d = tree.find_nearest(p, best)
        if k is not None and d < best:
            best, who = d, names[bisect.bisect_right(ends, k)]
    return best, who


def ray(p, v, maxdist=INF):
    best, who = maxdist, None
    for tree, ends, names in groups:
        _a, _b, k, d = tree.ray_cast(p, v, best)
        if k is not None and d <= best:
            best, who = d, names[bisect.bisect_right(ends, k)]
    return best, who


def val(d):
    return None if d >= INF else round(d, 5)


def sec(i):
    return round((i - 1) / FPS, 4)


def summarise(rows, key):
    spans = []
    sub = []

    def flush():
        if not sub:
            return
        lo = sub[0]["frame"]
        hi = sub[-1]["frame"]
        sort_key = "near_count" if key == "foreground" else key + "_m"
        worst = (max if key == "foreground" else min)(sub, key=lambda r: r[sort_key])
        fields = ["frame", "eye", sort_key]
        if key == "foreground":
            fields.extend(["centre_object", "closest_ray_object"])
        else:
            fields.append(key + "_object")
        spans.append(
            dict(
                first=lo,
                last=hi,
                start_s=sec(lo),
                end_s_exclusive=sec(hi + 1),
                frames=len(sub),
                worst={k: worst[k] for k in fields},
            )
        )
        sub.clear()

    for row in rows:
        if key in row["issues"]:
            sub.append(row)
        else:
            flush()
    flush()
    return spans


def chord_bound(a, da, b, db, depth=0):
    # Unsigned distance to a fixed surface is 1-Lipschitz. The endpoint cones
    # bound distance along this linear segment. Recursively tighten near risks.
    width = (a - b).length
    low = max(0.0, (da + db - width) * 0.5)
    if depth == 5 or low >= 0.30 or width <= 0.002:
        return low
    mid = (a + b) * 0.5
    dm = nearest(mid)[0]
    return min(chord_bound(a, da, mid, dm, depth + 1), chord_bound(mid, dm, b, db, depth + 1))


rows = []
prev = prevd = None
for i, r in enumerate(path, 1):
    p = Vector(r["eye"])
    q = Quaternion(r["quat"]).normalized()
    a = SENSOR / (2 * r["lens"])
    b = a / ASPECT
    near, who = nearest(p)
    # Sparse central and off-axis grid. Infinite misses count as open sky.
    samples = []
    for y in (0.0, -0.45, 0.45, -0.9, 0.9):
        for x in (0.0, -0.45, 0.45, -0.9, 0.9):
            direction = q @ Vector((a * x, b * y, -1.0)).normalized()
            samples.append(ray(p, direction))
    centre, seen = samples[0]
    samples.sort(key=lambda pair: pair[0])
    shortest, blocking = samples[0]
    median, mid = samples[12]
    close = sum(d < LIMITS["foreground"] for d, o in samples)
    sky = sum(o is None for d, o in samples)
    chord = near
    crossed = None
    if prev is not None:
        d = (p - prev).length
        if d > 1e-7:
            # Casting on both straight and long segments catches a single-frame cut through a thin wall.
            if near + prevd <= d + 0.0001:
                _, crossed = ray(prev, (p - prev).normalized(), d + 0.00001)
            chord = 0.0 if crossed else chord_bound(prev, prevd, p, near)
    prev = p
    prevd = near
    issues = []
    if crossed:
        issues.append("crossing")
    if near < LIMITS["surface"] or chord < LIMITS["surface"]:
        issues.append("surface")
    if centre < LIMITS["centre"]:
        issues.append("centre")
    if median < LIMITS["median"]:
        issues.append("median")
    if close >= 6:
        issues.append("foreground")
    rows.append(
        dict(
            frame=i,
            t=sec(i),
            eye=[round(float(k), 5) for k in p],
            surface_m=val(near),
            surface_object=who,
            chord_lower_m=val(chord),
            crossing_object=crossed,
            crossing_m=0 if crossed else None,
            centre_m=val(centre),
            centre_object=seen,
            median_m=val(median),
            median_object=mid,
            closest_ray_m=val(shortest),
            closest_ray_object=blocking,
            near_count=close,
            sky_count=sky,
            issues=issues,
        )
    )
    if i % 900 == 0:
        print(i, "frames analysed", round(time.monotonic() - tic, 2), "s", flush=True)
bad = [r for r in rows if r["issues"]]
summary = {}
for name in ["surface", "chord_lower", "centre", "median", "closest_ray"]:
    v = [r for r in rows if r[name + "_m"] is not None]
    if not v:
        summary[name] = None
        continue
    r = min(v, key=lambda record: record[name + "_m"])
    summary[name] = dict(
        frame=r["frame"],
        t=r["t"],
        metres=r[name + "_m"],
        object=r.get(name + "_object", r["surface_object"]),
    )
spans = {
    name: summarise(rows, name) for name in ["crossing", "surface", "centre", "median", "foreground"]
}
report = dict(
    model=model.name,
    model_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),
    track_sha256=hashlib.sha256(raw).hexdigest() if not demo else None,
    fps=FPS,
    frames=len(path),
    seconds=len(path) / FPS,
    blender=bpy.app.version_string,
    aspect=ASPECT,
    horizontal_sensor_mm=SENSOR,
    triangles=count,
    object_counts=kinds,
    empty_objects=empty,
    limits_m=LIMITS,
    foreground_trigger_rays=6,
    summary=summary,
    spans=spans,
    scope="Visible viewport-evaluated static objects with render visibility. Surface distance every frame, crossings and conservative lower bounds on straight chords between frames. A 5 by 5 perspective ray grid within 90% of image width and height reports first-hit lengths, ignoring transparency. Misses count as infinity and are stored as null. Close-ups can trigger warnings. No volume containment or curved subframe interpolation test.",
    bad_frames=[r["frame"] for r in bad],
    rows=rows,
)
if not demo:
    out.write_text(json.dumps(report, ensure_ascii=False, allow_nan=False))
print("Minima", json.dumps(summary, ensure_ascii=False), flush=True)
for category, ranges in spans.items():
    print(category, len(ranges), "spans", flush=True)
    for span in ranges[:12]:
        print(" %.3f–%.3f s" % (span["start_s"], span["end_s_exclusive"]), span["worst"], flush=True)
print(
    "Review", len(bad), "of", len(path), "frames.", round(time.monotonic() - tic, 2), "s", flush=True
)
if demo:
    assert spans["crossing"] and spans["surface"], "Demo did not detect the slab crossing"
    print("Synthetic slab crossing detected. No file written.")
