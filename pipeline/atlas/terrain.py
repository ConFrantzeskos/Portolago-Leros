"""Fill the gap in the Leros terrain from the Copernicus surface model.

The town scene has no ground in a patch of about 2.8 square kilometres north of
Gourna, although its roads and buildings are present. The surrounding mesh samples
data/island/copernicus/leros-dsm.tif every 20 metres. This module extends that grid
to the open edge, reusing the edge vertices so that the two surfaces meet.
"""

from collections import defaultdict
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
import numpy as np

from grid import utm

ROOT = Path(__file__).resolve().parents[2]
# Upper-left corner of the crop, in degrees. Samples sit at the cell centres.
WEST, NORTH, CELL, SIZE = 26 + 2700 / 3600 - 0.5 / 3600, 38 - 2808 / 3600 + 0.5 / 3600, 1 / 3600, 540
SPACING = 20


def surface():
    """Return a function giving DSM metres at local grid coordinates."""
    image = bpy.data.images.load(str(ROOT / "data/island/copernicus/leros-dsm.tif"))
    image.colorspace_settings.name = "Non-Color"
    if tuple(image.size) != (SIZE, SIZE) or not image.is_float:
        raise ValueError("Unexpected elevation raster")
    pixels = np.empty(SIZE * SIZE * image.channels, np.float32)
    image.pixels.foreach_get(pixels)
    grid = pixels.reshape(SIZE, SIZE, image.channels)[::-1, :, 0].astype(float)
    bpy.data.images.remove(image)

    def height(x, y):
        lon, lat = 26.85, 37.15
        for _ in range(5):
            u, v = utm(lon, lat)
            lon, lat = lon + (x - u) / 88700, lat + (y - v) / 111000
        c, r = (lon - WEST) / CELL - 0.5, (NORTH - lat) / CELL - 0.5
        i, j = int(r), int(c)
        a, b = r - i, c - j
        q = grid[i:i + 2, j:j + 2]
        return float((q[0, 0] * (1 - b) + q[0, 1] * b) * (1 - a) + (q[1, 0] * (1 - b) + q[1, 1] * b) * a)

    return height


def open_loops(mesh):
    """Trace the closed loops of edges used by only one face."""
    uses = defaultdict(int)
    for polygon in mesh.polygons:
        for edge in polygon.edge_keys:
            uses[edge] += 1
    link = defaultdict(set)
    for a, b in (edge for edge, count in uses.items() if count == 1):
        link[a].add(b)
        link[b].add(a)
    loops = []
    for start in list(link):
        loop, at = [], start
        while link[at]:
            loop.append(at)
            following = link[at].pop()
            link[following].discard(at)
            at = following
            if at == start:
                loops.append(loop)
                break
    return loops


def inside(x, y, ring):
    a, b = ring, np.roll(ring, -1, axis=0)
    cross = (a[:, 1] > y) != (b[:, 1] > y)
    with np.errstate(divide="ignore", invalid="ignore"):
        at = (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / (b[:, 1] - a[:, 1]) + a[:, 0]
    return bool(np.count_nonzero(cross & (x < at)) % 2)


def patch(mesh, centre=(0, 0)):
    """Return vertices and faces that close the open loop around the centre."""
    height = surface()
    rings = []
    for loop in open_loops(mesh):
        ring = np.array([mesh.vertices[i].co for i in loop])
        if inside(*centre, ring[:, :2]):
            rings.append(ring)
    if not rings:
        return None
    ring = min(rings, key=lambda r: np.prod(np.ptp(r[:, :2], axis=0)))
    error = [abs(p[2] - height(p[0], p[1])) for p in ring]
    if np.median(error) > 0.5:
        raise ValueError("The terrain edge does not follow the surface model")
    lo = np.ceil(ring[:, :2].min(0) / SPACING) * SPACING
    hi = ring[:, :2].max(0)
    edge = {tuple(p) for p in np.round(ring[:, :2], 2)}
    points = [Vector(p[:2]) for p in ring]
    z = [p[2] for p in ring]
    for x in np.arange(lo[0], hi[0], SPACING):
        for y in np.arange(lo[1], hi[1], SPACING):
            if (round(x, 2), round(y, 2)) in edge or not inside(x, y, ring[:, :2]):
                continue
            if np.hypot(*(ring[:, :2] - (x, y)).T).min() < SPACING * 0.3:
                continue
            points.append(Vector((x, y)))
            z.append(height(x, y))
    border = [(i, (i + 1) % len(ring)) for i in range(len(ring))]
    v, _, f, source, _, _ = delaunay_2d_cdt(points, border, [], 1, 1e-4)
    vertices = [(p.x, p.y, z[min(s)]) if s else (p.x, p.y, height(p.x, p.y)) for p, s in zip(v, source)]
    return vertices, [tuple(q) for q in f]


def fill(ob, centre=(0, 0)):
    """Add the missing ground to the terrain object, keeping its material."""
    result = patch(ob.data, centre)
    if not result:
        return 0
    vertices, faces = result
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    smooth = bm.faces[0].smooth
    new = [bm.verts.new(p) for p in vertices]
    for a, b, c in faces:
        # The triangulation runs anticlockwise, so every new face points up.
        bm.faces.new((new[a], new[b], new[c])).smooth = smooth
    rim = [v for v in bm.verts if v.is_boundary]
    bmesh.ops.remove_doubles(bm, verts=rim, dist=0.002)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return len(faces)
