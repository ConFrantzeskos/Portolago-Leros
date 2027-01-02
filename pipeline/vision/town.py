"""Portolago in the spring of 1939: ground, streets, quay, planting and hills, with the finished buildings in place.

    "$BLENDER" -b --python-exit-code 1 -P town.py -- out.blend [bare] [module ...]      bare: ground, water, streets and houses only
The shore, hills and street lines are surveyed. Paving, planting and street
furniture are inferred from period photographs. Buildings without a finished
module keep their earlier study.
"""

import json
import os
import random
import re
import subprocess
import sys
from functools import cache
from math import atan2, cos, hypot, pi, radians, sin
from pathlib import Path as File

HERE = File(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy
import bmesh
import numpy as np
import shapely
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep

import arredi
import boats
import canon
import clipped
import fronts
import light
import materials as M
import moves
import palm
import phrygana
import shore
import gum
import kit
import olive
import life
import mastic
import stones
import streets
import survey
import turf
import veil
from kit import Body, Path as Route

ROOT = HERE.parents[1]
ASSETS = ROOT / "work" / "vision" / "assets"
ALL = ["school", "townhall", "cinema", "hotel", "querini", "church", "customs", "barracks", "villas", "palazzine", "workers", "hospital", "regina", "ranges", "gonia", "unbuilt"]
# Groups traced from present-day maps, superseded studies and old cameras. The buildings have two spaces after their number.
LATER = re.compile(r"(05|09|12|14|15|16|19|20|21|22) \S|Previous |Ring |D \| |T  |P  |H  |G \| ")
X0, Y0, X1, Y1, STEP = 2170.0, -4330.0, 3020.0, -3550.0, 1.25
# The sea wall, the quays and their levels come from the canon (canon/edge.toml and canon/land.toml), as measured. Every line there is the outer top edge of a wall.
QUAY, SEA = canon.layer("land")["quay"]["level"], canon.layer("land")["zero"]["above_mean_sea"]
LIP, NAVAL_LIP = 0.68, 0.66                    # how far a coping stands out from the middle line that a wall is built on, before the town and at the base
ROAD = min(w for _, w in canon.layer("streets")["shore_road"]["widths"])      # the carriageway along the water at its narrowest. It widens to the kerbs of the blocks


def matrix(p):
    turn = Matrix.Rotation(radians(p["turn"]), 4, "Z")
    s = turn @ Vector((*p["sheet"], 0))
    return Matrix.Translation(Vector((*p["grid"], p["level"])) - Vector((s.x, s.y, 0))) @ turn


def drop(collection):
    for o in list(collection.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(collection.children_recursive) + [collection]:
        bpy.data.collections.remove(c)


def prepared(shape, points):
    """Say which points lie over a plan shape."""
    shape = prep(shape)
    return np.array([shape.contains(Point(x, y)) for x, y in points[:, :2]], bool)


def skirt(o, low=-3.0, rim=None):
    """Hang a wall from every open edge of a ground, so that no one sees beneath it from the water."""
    g = bmesh.new()
    g.from_mesh(o.data)
    edges = [e for e in g.edges if e.is_boundary]
    if rim is not None:
        # Only the coastline needs a curtain. Hanging one from every cut
        # triangle in a terrace turns its shading normals towards the wall.
        g.verts.index_update()
        edges = [e for e in edges if tuple(sorted(v.index for v in e.verts)) in rim]
    new = bmesh.ops.extrude_edge_only(g, edges=edges)["geom"]
    for v in new:
        if isinstance(v, bmesh.types.BMVert):
            v.co.z = min(v.co.z, low)
    g.to_mesh(o.data)
    g.free()


def study(key):
    return next((c for c in bpy.data.collections if c.name.startswith(key + "  ")), None)


# Ground ---------------------------------------------------------------------

def outline(objects, level):
    """The plan of a placed building with its porches and steps: what a street has to go round."""
    import shapely
    lines = []
    for o in objects:
        if o.type != "MESH" or not len(o.data.edges):
            continue
        v, e = np.empty(len(o.data.vertices) * 3, np.float32), np.empty(len(o.data.edges) * 2, np.int32)
        o.data.vertices.foreach_get("co", v)
        o.data.edges.foreach_get("vertices", e)
        v = v.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)
        q = v[e.reshape(-1, 2)]
        low = (q[:, :, 2].min(1) < level + 2.4) & (q[:, :, 2].max(1) > level - 0.12)
        q = np.round(q[low][:, :, :2] / 0.05) * 0.05
        q = np.unique(np.sort(q.view("c16")[:, :, 0], axis=1), axis=0) if len(q) else np.zeros((0, 2), complex)
        q = q[np.abs(q[:, 0] - q[:, 1]) > 0.09]
        lines.append(np.stack([np.stack([q[:, 0].real, q[:, 0].imag], -1), np.stack([q[:, 1].real, q[:, 1].imag], -1)], 1))
    if not lines or not sum(map(len, lines)):
        return Polygon()
    shape = shapely.union_all(shapely.buffer(shapely.linestrings(np.concatenate(lines)), 0.14, quad_segs=1))
    shape = unary_union([Polygon(p.exterior) for p in getattr(shape, "geoms", [shape])]).buffer(0.9, join_style=2).buffer(-1.02, join_style=2)
    return unary_union([Polygon(p.exterior).simplify(0.06) for p in getattr(shape, "geoms", [shape]) if p.area > 5])


def tree_of(objects):
    v, f = [], []
    for o in objects:
        n, m = len(v), o.matrix_world
        v += [m @ p.co for p in o.data.vertices]
        f += [tuple(i + n for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(v, f) if f else None


def soft(a, times=1):
    for _ in range(times):
        p = np.pad(a, 1, "edge")
        a = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 2 * p[1:-1, 1:-1]) / 6
    return a


def grow(mask, times=1):
    for _ in range(times):
        p = np.pad(mask, 1)
        mask = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | p[1:-1, 1:-1]
    return mask


# Copernicus height in the town, opened over 60 m, against the height of the ground there. The satellite saw roofs and trees.
# Controls: school, customs, hotel, cinema, Balilla, shop blocks and market as triangulated (the market's floor is 1.80 m on its own survey), then the church and apartment block 07 in the drone photograph.
TRUE = [(0.0, 0.0), (1.5, 1.5), (2.0, 1.70), (3.9, 1.77), (5.04, 1.80), (5.5, 2.25), (6.4, 3.6), (8.0, 6.3), (10.0, 9.2), (12.5, 12.5), (900.0, 900.0)]


def west_slope(hills):
    """Tie the island to the same survey as the town on the wooded slope above the base."""
    # The survey reaches E 2160, one island vertex west of the town. Fit both
    # sides of the join before sampling the fine grid. Otherwise the 45 m
    # blend below brings the canopy back up to 4.41 m above the ground.
    # Stop at the old cut south of Casa Rossa. See survey/readings-02/west.md.
    for o in hills:
        w, m = shore.points(o)
        e, n, z = w.T
        at = np.flatnonzero((e >= X0 - 10) & (e < X0 + 50) & (n > -4160) & (n < -3920) & (z > 0))
        if not len(at):
            continue
        ground = canon.ground(e[at], n[at])
        # Ease over one 20 m island cell at the ends and on the inside.
        reach = np.minimum.reduce([n[at] + 4160, -3920 - n[at], X0 + 50 - e[at]])
        shift = shore.smooth(reach / 20) * (ground - z[at])
        up = np.linalg.inv(m[:3, :3])[:, 2]
        for i, dz in zip(at, shift):
            if np.isfinite(dz):
                o.data.vertices[int(i)].co += Vector(up * dz)
        o.data.update()


def bare(z, dry, x, y):
    """The ground without the buildings and trees that the satellite's surface includes."""
    k, r = 4, 12
    low = np.where(dry, z, 99.0)[::k, ::k]
    near = [(i, j) for i in range(-r, r + 1) for j in range(-r, r + 1) if i * i + j * j <= r * r]

    def pick(a, best, void):
        out, pad = a.copy(), np.pad(a, r, constant_values=void)
        for i, j in near:
            out = best(out, pad[r + i:r + i + a.shape[0], r + j:r + j + a.shape[1]])
        return out
    land = dry[::k, ::k]
    floor = np.where(land, pick(np.where(land, pick(low, np.minimum, 99.0), -9.0), np.maximum, -9.0), 0.0)
    share = soft(land.astype(float), 4)
    floor = soft(floor, 4) / np.maximum(share, 1e-3)
    at = [np.minimum(np.arange(n) / k, m - 1.001) for n, m in zip(z.shape, floor.shape)]
    j, i = (q.astype(int) for q in at)
    g, f = (at[0] - j)[:, None], (at[1] - i)[None]
    floor = (floor[j][:, i] * (1 - f) + floor[j][:, i + 1] * f) * (1 - g) + (floor[j + 1][:, i] * (1 - f) + floor[j + 1][:, i + 1] * f) * g
    smooth = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    true = np.interp(floor, *zip(*TRUE)) + smooth(floor, 5.0, 10.0) * (z - floor)
    gx, gy = np.meshgrid(x, y)
    town = smooth(gx, 2430, 2475) * smooth(-gx, -2990, -2950) * smooth(-gy, 3565, 3640)
    seen = np.where(dry, z + town * np.minimum(true - z, 0.0), z)
    # The measured ground (canon/land.toml) rules wherever it reaches, on the slopes as on the flat, and eases into the island's own at the rim. The slopes had been
    # left to the bare satellite until 27 December 2026, trees and roofs and all: 2 to 3 m too high round the hospital, 9 m on the wooded hill west of the base.
    rim = smooth(np.minimum.reduce([gx - x[0], x[-1] - gx, gy - y[0], y[-1] - gy]), 5.0, 45.0)
    known = canon.ground(gx, gy)
    ruled = np.where(dry & ~np.isnan(known), rim, 0.0)
    return seen + ruled * (np.nan_to_num(known) - seen), ruled * (1 - smooth(true, 7.0, 12.0))      # the second: where streets were measured too


class Field:
    """The town's ground as a fine grid that plots, streets and planting can write on."""

    def __init__(self, objects):
        self.nx, self.ny = int((X1 - X0) / STEP) + 1, int((Y1 - Y0) / STEP) + 1
        self.x, self.y = X0 + STEP * np.arange(self.nx), Y0 + STEP * np.arange(self.ny)
        tree, down = tree_of(objects), Vector((0, 0, -1))
        z = np.zeros((self.ny, self.nx))
        for j, y in enumerate(self.y):
            for i, x in enumerate(self.x):
                hit = tree.ray_cast(Vector((x, y, 900)), down)[0]
                z[j, i] = hit.z if hit else -3
        self.dry = z > 0.12
        self.natural, self.flat = bare(np.where(self.dry, soft(z, 4), z), self.dry, self.x, self.y)
        self.fixed, self.target = np.zeros_like(self.dry), np.zeros_like(z)
        self.kind = {k: np.zeros_like(self.dry) for k in ("plot", "road", "built", "walk", "bed")}
        self.terraces = []                       # (shape, prepared shape, cells inside): ground that ends at a wall and not in a slope
        self.rear_walls = []
        self.open_banks = {}
        self.forecourt = None
        self.open_edges = np.zeros_like(self.dry)
        self.yard_edge = np.zeros_like(self.dry)
        self.enclosures = []
        self.walk_corners = None

    def cells(self, shape):
        """Return the grid cells whose centres lie inside a plan shape."""
        out = np.zeros_like(self.dry)
        for q in getattr(shape, "geoms", [shape]):
            if q.is_empty:
                continue
            x0, y0, x1, y1 = q.bounds
            i0, i1 = max(0, int((x0 - X0) / STEP)), min(self.nx, int((x1 - X0) / STEP) + 2)
            j0, j1 = max(0, int((y0 - Y0) / STEP)), min(self.ny, int((y1 - Y0) / STEP) + 2)
            if i1 <= i0 or j1 <= j0:
                continue
            gx, gy = np.meshgrid(self.x[i0:i1], self.y[j0:j1])
            inside = np.zeros(gx.shape, bool)
            for r in [q.exterior] + list(q.interiors):
                p = np.array(r.coords)
                for (ax, ay, *_), (bx, by, *_) in zip(p, p[1:]):
                    if ay != by:
                        inside ^= ((ay > gy) != (by > gy)) & (gx < (bx - ax) * (gy - ay) / (by - ay) + ax)
            out[j0:j1, i0:i1] |= inside
        return out

    def level(self, mask, z):
        self.target = np.where(mask, z, self.target)
        self.fixed |= mask

    def paved(self, mask):
        """Where the top of the pavement lay in the cells asked for: as measured on the flat, and half a pace above the ground on the slopes."""
        j, i = np.nonzero(mask)
        out = np.zeros_like(self.natural)
        share, own = self.flat[j, i], self.natural[j, i]
        out[j, i] = own + share * (np.nan_to_num(canon.pavement(self.x[i], self.y[j])) - own) + (1 - share) * 0.15
        return out

    def settle(self, turns=90, hold=0.965):
        """Ease the open ground into every level that has been fixed."""
        rise = np.where(self.fixed, self.target - self.natural, 0.0)
        for _ in range(turns):
            rise = np.where(self.fixed, self.target - self.natural, soft(rise) * hold)
        edge = np.ones_like(rise)
        ramp = np.minimum.reduce([np.arange(self.nx)[None] * np.ones((self.ny, 1)), np.arange(self.nx)[::-1][None] * np.ones((self.ny, 1)),
                                  np.arange(self.ny)[:, None] * np.ones((1, self.nx)), np.arange(self.ny)[::-1][:, None] * np.ones((1, self.nx))])
        self.z = self.ease(self.natural + rise * np.clip(ramp / 12, 0, 1) * edge + 0.03)
        self.ramp = ramp

    def ease(self, z, fall=0.55, turns=36):
        """Lay back every bank beside a levelled place to no more than about 29 degrees, as loose earth lies."""
        near, free = grow(self.fixed, 22), ~self.fixed & self.dry
        free &= near
        before = z.copy()
        side = np.zeros_like(near, int)
        for n, (_, _, inside) in enumerate(self.terraces):
            side[inside] = n + 1
        rim = np.pad(side, 1, "edge")
        for _ in range(turns):
            p = np.pad(z, 1, "edge")
            wet = np.pad(~self.dry & ~self.fixed, 1, "edge")
            around = [(p[1:-1, :-2], wet[1:-1, :-2], 1), (p[1:-1, 2:], wet[1:-1, 2:], 1), (p[:-2, 1:-1], wet[:-2, 1:-1], 1), (p[2:, 1:-1], wet[2:, 1:-1], 1),
                      (p[:-2, :-2], wet[:-2, :-2], 1.41), (p[2:, 2:], wet[2:, 2:], 1.41), (p[:-2, 2:], wet[:-2, 2:], 1.41), (p[2:, :-2], wet[2:, :-2], 1.41)]
            if self.terraces:            # across a terrace wall there is no bank to lay back
                other = [rim[1:-1, :-2], rim[1:-1, 2:], rim[:-2, 1:-1], rim[2:, 1:-1], rim[:-2, :-2], rim[2:, 2:], rim[:-2, 2:], rim[2:, :-2]]
                around = [(q, w | (r != side), d) for (q, w, d), r in zip(around, other)]
            low = np.max([np.where(w, -1e9, q - fall * STEP * d) for q, w, d in around], 0)
            high = np.min([np.where(w, 1e9, q + fall * STEP * d) for q, w, d in around], 0)
            z = np.where(free, np.where(low > high, (low + high) / 2, np.clip(z, low, high)), z)
        moved = np.abs(z - before)
        print("BANKS LAID BACK", int((moved > 0.15).sum() * STEP ** 2), "m2, at most", round(float(moved.max()), 1), "m", flush=True)
        return z

    def at(self, x, y):
        u, v = (x - X0) / STEP, (y - Y0) / STEP
        i, j = int(u), int(v)
        if not (0 <= i < self.nx - 1 and 0 <= j < self.ny - 1):
            return None
        f, g, z = u - i, v - j, self.z
        for _, shape, inside in self.terraces:
            c = inside[j:j + 2, i:i + 2]
            if c.any() and not c.all():
                w = np.array([[(1 - f) * (1 - g), f * (1 - g)], [(1 - f) * g, f * g]]) + 1e-6
                w = np.where(c == shape.contains(Point(x, y)), w, 0)
                if w.any():
                    return float((w * z[j:j + 2, i:i + 2]).sum() / w.sum())
        return (z[j, i] * (1 - f) + z[j, i + 1] * f) * (1 - g) + (z[j + 1, i] * (1 - f) + z[j + 1, i + 1] * f) * g

    def terrace(self, shape):
        inside = self.cells(shape)
        self.terraces.append((shape, prep(shape), inside))
        return inside

    def split(self, quads, points):
        """Cut every face that a terrace wall crosses, and keep each half on the level of its own side. Without this the ground runs up through the garden to the
        foot of the wall in heaps as wide as a cell."""
        new, source, faces, drop = [], [], [], np.zeros(len(quads), bool)
        outside, cuts = [], {}
        seams = {}
        for shape, _, inside in self.terraces:
            boundary = shape.boundary
            bank = self.open_banks.get(shape)
            c = inside.ravel()[quads]
            across = c.any(1) & ~c.all(1)
            if bank:
                # A turn may clip a cell without enclosing any grid point.
                # Include the cell containing each end of the open bank.
                origin = points[quads[:, 0], :2]
                for xy in shape.exterior.coords:
                    if bank[0].covers(Point(xy)):
                        across |= ((origin <= xy) & (xy < origin + STEP)).all(1)
            for n in np.nonzero(across)[0]:
                cuts.setdefault(n, []).append((shape, boundary, bank, c[n]))
        for n, plots in cuts.items():
            # Two terraces can meet the same cell. Cut the outside once
            # so the second plot cannot leave an uncut face over the first.
            drop[n] = True
            corner = points[quads[n]]
            open_cell = Polygon(corner[:, :2])
            parts, free = [], np.ones(4, bool)
            for shape, _, bank, own in plots:
                parts.extend((q, own, False) for q in kit.pieces(open_cell.intersection(shape)))
                open_cell = open_cell.difference(shape)
                free &= ~own
            parts.extend((q, free, True) for q in kit.pieces(open_cell))
            for q, own, exterior in parts:
                for tri in kit.triangles(q):
                    faces.append(tuple(len(points) + len(new) + k for k in range(3)))
                    for x, y in tri:
                        w = 1 / (np.hypot(corner[:, 0] - x, corner[:, 1] - y) + 1e-3) ** 2
                        if own.any():
                            w *= own
                        z = float((w * corner[:, 2]).sum() / w.sum())
                        point = Point(x, y)
                        for shape, boundary, bank, _ in plots:
                            if boundary.distance(point) > 1e-6:
                                continue
                            # The two faces of an open bank share one height,
                            # even in the last sliver with no inside grid point.
                            if bank and (bank[0].covers(point) or (not exterior and not own.any())):
                                z = bank[1](x, y)
                            elif exterior:
                                outside.append(len(new))
                            # Adjacent cut cells interpolate the same point
                            # from different corners. Agree on a height on
                            # each side, while keeping the two sides separate.
                            if shape in self.enclosures:
                                key = (exterior, round(x, 6), round(y, 6))
                                seams.setdefault(key, []).append(len(new))
                            break
                        new.append((x, y, z))
                        source.append(int(quads[n][int(w.argmax())]))
        new = np.array(new).reshape(-1, 3)
        for ids in seams.values():
            new[ids, 2] = new[ids, 2].mean()
        if self.rear_walls and outside:
            # At a return the last street cell can straddle the rear
            # wall. Use the surveyed ground at the cut on the open side
            # of the wall, leaving both the garden and the street alone.
            import shapely
            xy = shapely.points(new[outside, :2])
            rear = shapely.dwithin(unary_union([wall for _, wall in self.rear_walls]), xy, 0.18)
            at = np.array(outside)[rear & ~shapely.intersects(self.walk, xy)]
            ground = canon.ground(new[at, 0], new[at, 1])
            new[at, 2] = np.where(np.isfinite(ground), ground, new[at, 2])
            new = self.ease_banks(quads, points, drop, new, source, faces)
        return drop, new, np.array(source, int), faces

    def ease_banks(self, quads, points, drop, new, source, faces):
        """Ease only the free earth behind A1, B and A (strips-29, third look)."""
        walls = [wall for key, wall in self.rear_walls if key in ("villa-01", "villa-02", "villa-03")]
        if not walls:
            return new
        reach = 1.20
        free = self.cells(unary_union(walls).buffer(reach)) & self.dry & ~self.fixed & ~self.kind["road"] & ~self.kind["walk"]
        for _, _, inside in self.terraces:
            free &= ~inside
        # A cell diagonal leaves every triangle meeting the walk untouched.
        free = free.ravel()
        free[free] = ~shapely.dwithin(self.walk, shapely.points(points[free, :2]), STEP * 2**0.5)
        if not free.any():
            return new
        # Include every copy of each grid point. Keep both sides of every
        # cut fixed, including the paired edges of B's open bank.
        moving = np.r_[free, free[source] & (new[:, :2] == points[source, :2]).all(1)]
        triangles = np.asarray(faces, int).reshape(-1, 3)
        chosen = moving[triangles].any(1)
        faces[:] = triangles[~chosen].tolist()
        grid = ~drop & free[quads].any(1)
        drop[grid] = True
        q = quads[grid]
        patch = np.vstack((triangles[chosen], q[:, [0, 1, 2]], q[:, [0, 2, 3]]))
        if not len(patch):
            return new
        xyz = np.concatenate((points, new))
        indices = np.unique(patch)
        segments = [LineString([a, b]) for wall in walls for a, b in zip(wall.coords, wall.coords[1:])]
        dist = dict(zip(indices, shapely.distance(segments, shapely.points(xyz[indices, :2])[:, None])))
        pins, extra = {}, []

        def divide(a, b, c):
            # Pin the far end of the strip on the old triangle plane. Use
            # the same wall segment at both ends, even where a wall turns.
            for i, j, k in ((a, b, c), (b, c, a), (c, a, b)):
                if max(i, j) >= len(moving) or moving[i] == moving[j]:
                    continue
                u, v = (i, j) if moving[i] else (j, i)
                segment = dist[u].argmin()
                du, dv = dist[u][segment], dist[v][segment]
                if dv <= reach:
                    continue
                if (u, v) not in pins:
                    t = (reach - du) / (dv - du)
                    pins[u, v] = len(xyz) + len(extra)
                    extra.append(xyz[u] + t * (xyz[v] - xyz[u]))
                    source.append(u if u < len(points) else source[u - len(points)])
                p = pins[u, v]
                return divide(i, p, k) + divide(p, j, k)
            return [(a, b, c)]

        patch = [part for tri in patch for part in divide(*tri)]
        faces.extend(patch)
        # Ease the free nodes towards their neighbours, with more weight on
        # the short edges to a cut. Bound the total change from the old grid.
        xyz = np.concatenate((xyz, np.array(extra).reshape(-1, 3)))
        moving = np.r_[moving, np.zeros(len(extra), bool)]
        grid_id = np.r_[np.arange(len(points)), source]
        left = np.tile(patch, (2, 1))
        right = np.vstack((np.roll(patch, 1, 1), np.roll(patch, -1, 1)))
        u, v = left[moving[left]], right[moving[left]]
        ids, rows = np.unique(grid_id[u], return_inverse=True)
        weight = np.linalg.norm(xyz[u, :2] - xyz[v, :2], axis=1) ** -1.5
        total = np.bincount(rows, weight)
        old = points[ids, 2]
        limit = 0.24 - 1e-5          # allow for rounding across copies of a grid corner
        for _ in range(12):
            z = np.bincount(rows, weight * xyz[v, 2]) / total
            adjusted = old + np.clip(z - old, -limit, limit)
            xyz[u, 2] = adjusted[rows]
        points[ids, 2] = adjusted
        return xyz[len(points):]

    def cell(self, x, y):
        i, j = int((x - X0) / STEP + 0.5), int((y - Y0) / STEP + 0.5)
        return (j, i) if 0 <= i < self.nx and 0 <= j < self.ny else None

    def meet_walk(self, net):
        """Lift or lower open earth to the back of the footpath. The grade
        of 1 in 3 is inferred. Never take a slope across a retaining wall."""
        import shapely
        self.walk = net.walk
        # Do this after net.level. That operation buries the coarse grid
        # below the slabs, even where the last cell straddles the edge.
        back = net.walk.boundary.difference(unary_union([
            net.road.buffer(0.6), net.solid.buffer(0.4), net.quay.buffer(0.4)]))
        if back.is_empty:
            return
        gap = STEP * 2**0.5
        built = self.kind["built"]
        if self.walk_corners is not None:
            # The older house and the paving share coarse grid cells at
            # the bend. Bring the soil up just below the exposed tread.
            built = built & ~(self.walk_corners & self.kind["walk"])
        # There is a gate on the north side of the service yard. A cell
        # beneath the wall here also carries the very narrow walk.
        built = built & ~(self.yard_edge & self.kind["walk"])
        open_land = self.dry & ~built & ~self.kind["road"]
        # Split only after the streets have their levels. At a walled garden,
        # one grid square can otherwise carry the high bed through the walk.
        outside = np.zeros_like(self.dry)
        for plot in self.enclosures:
            inside = self.terrace(plot)
            outside |= self.cells(plot.buffer(2 * STEP)) & ~inside
        for _, _, inside in self.terraces:
            open_land &= ~inside
            outside &= ~inside
        near = self.cells(back.buffer(gap)) & open_land
        # The ordinary back edge stops at solid walls. Here the wall itself
        # carries the bed and the soil on its street side can meet the slab.
        outside |= (self.yard_edge | self.open_edges) & open_land & ~self.kind["bed"]
        outside &= self.dry & ~self.kind["road"]
        # The grid's fence cells on the street side belong to the bank,
        # even when no footpath reaches all the way to the wall.
        open_land |= outside
        j, i = np.nonzero(outside)
        outside[:] = False
        outside[j, i] = shapely.dwithin(net.walk.boundary, shapely.points(self.x[i], self.y[j]), gap)
        near |= outside
        j, i = np.nonzero(near)
        x, y = self.x[i], self.y[j]
        dist = shapely.distance(net.road, shapely.points(x, y))
        high, _ = net.stone(x, y)
        # Hold the slab clear of the earth. Tread is measured from the
        # carriageway, even at the low kerbs, as it is in Network.lay.
        z = self.z
        tread = net.grade[j, i] + high + streets.FALL * np.clip(dist - streets.KERB, 0, 5.0)
        can_meet = ~self.fixed | self.kind["walk"] | net.shoulder | outside
        apron = self.open_edges & open_land & ~self.kind["bed"]
        if self.forecourt is not None:
            # The school has an open forecourt (O0470 and C0067). Its nominal
            # plot level must give way to the paving, but never at the steps.
            apron |= self.forecourt & open_land & ~grow(self.kind["built"], 2)
        can_meet |= apron
        good = (dist > 0.60) & can_meet[j, i]
        # Allow for the change of slope at a joint underneath the walk.
        # The soil still meets its exposed back edge 10 mm below the top.
        under = self.open_edges[j, i] & self.kind["walk"][j, i]
        depth = np.zeros(len(i))
        if under.any():
            inset = shapely.distance(net.walk.boundary, shapely.points(x[under], y[under]))
            depth[under] = np.clip(inset - 0.10, 0, 1) * 0.025
        z[j[good], i[good]] = tread[good] - 0.010 - depth[good]
        near[j, i] = good
        # A bound on each of the two orthogonal rises also bounds the
        # steepest line of either triangle in a cell, including diagonals.
        free = open_land & ~self.fixed & ~near & grow(near, 14)
        j, i = np.nonzero(free)
        step = STEP / (3 * 2**0.5)
        neighbours = []
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            y, x = np.clip(j + dy, 0, self.ny - 1), np.clip(i + dx, 0, self.nx - 1)
            use = free[y, x] | near[y, x]
            neighbours.append((np.where(use, y, j), np.where(use, x, i)))
        for _ in range(32):
            around = [z[p] for p in neighbours]
            low, high = np.maximum.reduce(around) - step, np.minimum.reduce(around) + step
            z[j, i] = np.where(low > high, (low + high) / 2, np.clip(z[j, i], low, high))
        # Added roughness must not bring the soil back through the paving.
        self.verge = near | (free & grow(near, 4))
        if apron.any():
            # Hold a strip one grid diagonal wide 10 mm below the tread.
            # Relax the soil from that strip to the level part of the plot.
            bank = apron & ~near & ~self.kind["walk"] & grow(near, 5)
            # The uphill end of Regina reaches the edge of the mesh.
            bank[[0, -1], :] = False
            bank[:, [0, -1]] = False
            j, i = np.nonzero(bank)
            for _ in range(48):
                z[j, i] = (2 * z[j, i] + z[j - 1, i] + z[j + 1, i] + z[j, i - 1] + z[j, i + 1]) / 6
            self.verge |= bank
        print("FOOTPATH EDGES", near.sum(), "cells,", free.sum(), "on the bank", flush=True)

    def mesh(self, group, mat):
        gx, gy = np.meshgrid(self.x, self.y)
        rough = np.random.default_rng(3).normal(0, 1, self.z.shape)
        lump = soft(rough, 2) * 0.035 + soft(rough[::-1], 14) * 0.25
        quiet = soft((self.kind["plot"] | self.kind["road"] | self.kind["built"]).astype(float), 3)
        z = self.z + lump * (1 - 0.85 * np.clip(quiet, 0, 1))
        if hasattr(self, "verge"):
            z = np.where(self.verge, self.z, z)
        keep = grow(self.dry, 1) | self.fixed
        idx = np.arange(self.nx * self.ny).reshape(self.ny, self.nx)
        q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
        ok = (keep[:-1, :-1] & keep[:-1, 1:] & keep[1:, 1:] & keep[1:, :-1]).ravel()
        # Take the rim before the retaining walls divide the original grid.
        tiles = np.pad(ok.reshape(self.ny - 1, self.nx - 1), 1)
        self.rim = set()
        for a, b, other in ((0, 1, tiles[:-2, 1:-1]), (1, 2, tiles[1:-1, 2:]),
                            (3, 2, tiles[2:, 1:-1]), (0, 3, tiles[1:-1, :-2])):
            self.rim.update(map(tuple, q[ok & ~other.ravel()][:, [a, b]]))
        q = q[ok]
        mesh = bpy.data.meshes.new("Town ground")
        points = np.stack([gx, gy, z], -1).reshape(-1, 3)
        drop, more, source, faces = self.split(q, points)
        mesh.from_pydata(np.concatenate([points, more]).tolist(), [], q[~drop].tolist() + faces)
        mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
        bare = np.clip(soft((self.kind["plot"] | self.kind["walk"]).astype(float), 2), 0, 1)
        road = np.clip(soft(self.kind["road"].astype(float), 1), 0, 1)
        near = np.clip(soft(grow(self.kind["built"] | self.kind["road"] | self.kind["plot"], 2).astype(float), 5), 0, 1)
        # Where nobody walks, gravel greens over from the edges in uneven drifts.
        r = np.random.default_rng(11)
        drift = soft(r.normal(0, 1, self.z.shape), 5)
        drift = drift / drift.std() + 0.8 * (lambda q: q / q.std())(soft(r.normal(0, 1, self.z.shape), 40))
        rim = soft((~(self.kind["plot"] | self.kind["walk"]) | self.kind["built"]).astype(float), 6)
        self.moss = np.clip((drift + 2.2 * rim - 1.0) * 0.9, 0, 1) * ~self.kind["road"] * ~self.kind["built"] * ~self.kind.get("drill", self.kind["road"])
        poor = np.clip(0.5 + fallow(gx, gy) / 0.32, 0, 1)
        for name, v in (("bare", bare), ("road", road), ("near", near), ("moss", self.moss), ("fallow", poor)):
            mesh.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", np.concatenate([v.ravel(), v.ravel()[source]]).astype(np.float32))
        mesh.materials.append(mat)
        o = bpy.data.objects.new("Town ground", mesh)
        group.objects.link(o)
        return o


def close_gap(group, hills, x0, y0, x1, y1, step=2.0):
    """The island's surface has a pit where a plot was once cut out for a separate model. Carry the hillside across it."""
    tree, down = tree_of(hills), Vector((0, 0, -1))
    x, y = np.arange(x0 - 6, x1 + 6.1, step), np.arange(y0 - 6, y1 + 6.1, step)
    z = np.full((len(y), len(x)), np.nan)
    for j, b in enumerate(y):
        for i, a in enumerate(x):
            hit = tree.ray_cast(Vector((a, b, 900)), down)[0]
            z[j, i] = hit.z if hit and hit.z > -2.5 else np.nan
    gap = np.isnan(z)
    # A cell beside the rim may have caught the side of the pit.
    near = grow(gap, 1) & ~gap
    z[near & (z < np.nanmedian(z) - 12)] = np.nan
    gap = np.isnan(z)
    z[gap] = np.nanmean(z)
    for _ in range(4000):
        p = np.pad(z, 1, "edge")
        z = np.where(gap, (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4, z)
    use = grow(gap, 2)
    gx, gy = np.meshgrid(x, y)
    idx = np.arange(z.size).reshape(z.shape)
    q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    q = q[(use[:-1, :-1] | use[:-1, 1:] | use[1:, 1:] | use[1:, :-1]).ravel()]
    # It lies just over the rim and dips under the hill at its own edge.
    lift = np.where(grow(gap, 1), 0.06, -0.10)
    mesh = bpy.data.meshes.new("Hillside patch")
    mesh.from_pydata(np.stack([gx, gy, z + lift], -1).reshape(-1, 3).tolist(), [], q.tolist())
    mesh.polygons.foreach_set("use_smooth", np.ones(len(q), bool))
    mesh.materials.append(max(hills, key=lambda o: len(o.data.polygons)).data.materials[0])
    o = bpy.data.objects.new("Hillside patch", mesh)
    group.objects.link(o)
    print("GAP CLOSED", int(gap.sum() * step ** 2), "m2", z[gap].min().round(1), "to", z[gap].max().round(1), flush=True)
    return o


def tuck(field, earth, houses):
    """Keep the ground below every indoor floor, and return the cells that lie indoors so that nothing is planted there."""
    me = earth.data
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    at = {(i % field.nx, i // field.nx): i for i in range(field.nx * field.ny)}
    indoors = set()
    for objects in houses:
        tree = tree_of(objects)
        if not tree:
            continue
        p = np.array([o.matrix_world @ Vector(c) for o in objects for c in o.bound_box])
        floor = {}
        for i in range(int((p[:, 0].min() - X0) / STEP), int((p[:, 0].max() - X0) / STEP) + 2):
            for j in range(int((p[:, 1].min() - Y0) / STEP), int((p[:, 1].max() - Y0) / STEP) + 2):
                k = at.get((i, j))
                if k is None:
                    continue
                low, face, *_ = tree.ray_cast(Vector(v[k]) + Vector((0, 0, 0.12)), Vector((0, 0, -1)), 0.24)
                if low is None or face.z < 0.7:
                    continue
                over = tree.ray_cast(low + Vector((0, 0, 0.02)), Vector((0, 0, 1)), 30)[0]
                if over is not None and over.z - low.z > 1.8:
                    floor[i, j] = k, low.z
        for (i, j), (k, z) in floor.items():
            deep = all((i + a, j + b) in floor for a in (-1, 0, 1) for b in (-1, 0, 1))
            v[k, 2] = min(v[k, 2], z - (0.15 if deep else 0.03))
        indoors |= set(floor)
    me.vertices.foreach_set("co", v.ravel())
    me.update()
    print("TUCKED", len(indoors), "cells", flush=True)
    return indoors


# Surfaces -------------------------------------------------------------------

def attribute(t, name):
    a = t.add("ShaderNodeAttribute", attribute_name=name)
    return a.outputs["Fac"]


def times(t, a, b):
    m = t.add("ShaderNodeMath", operation="MULTIPLY", use_clamp=True)
    for v, s in ((a, m.inputs[0]), (b, m.inputs[1])):
        if hasattr(v, "is_output"):
            t.links.new(v, s)
        else:
            s.default_value = v
    return m.outputs[0]


def meadow(t, at, wide):
    """Spring turf over stony earth, from aerial scans at two scales."""
    fine, _, h1 = t.scan("aerial_grass_rock")
    broad, _, h2 = t.scan("aerial_grass_rock", 47, 0.0, (0.31, 0.12, 0.4))
    c = t.mix(fine, broad, 0.45)
    # The scan was made in autumn. Take out its red and grow it green again.
    grey = t.add("ShaderNodeHueSaturation")
    grey.inputs["Saturation"].default_value, grey.inputs["Value"].default_value = 0.30, 1.25
    t.links.new(c, grey.inputs["Color"])
    tint = t.mix(M.srgb("8a9a58"), M.srgb("b3ab78"), t.ramp(wide.outputs[0], 0.40, 0.66))
    c = t.mix(grey.outputs[0], t.mix(tint, grey.outputs[0], 1.0, "OVERLAY"), 0.80)
    return c, t.mix(h1, h2, 0.4)


def close_by(t, near=22.0, far=110.0):
    """1 for ground at the camera's feet, 0 for ground a good way off."""
    return t.ramp(t.add("ShaderNodeCameraData").outputs["View Distance"], far, near)


def hillside():
    """Leros in spring: thin green over pale rock, with stone showing on the steeper ground."""
    t = M.Tree("Hillside")
    c, bump = hill_look(t, t.place())
    s = t.shader(None, 0.95)
    t.links.new(c, s.inputs["Base Color"])
    t.link(bump, s.inputs["Normal"])
    return t.mat


def hill_look(t, at):
    wide, patch, scrub = t.noise(at, 0.0045, 6, 0.6), t.noise(at, 0.022, 7, 0.62), t.noise(at, 0.14, 7, 0.7)
    turf, h = meadow(t, at, wide)
    rock, _, h3 = t.scan("coast_sand_rocks_02", 19)
    rock = t.mix(rock, M.srgb("a39a88"), 0.45)
    face = t.add("ShaderNodeSeparateXYZ")
    t.link(t.add("ShaderNodeNewGeometry"), face.inputs[0], "Normal")
    k = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    k.inputs[1].default_value, k.inputs[2].default_value = 0.42, -0.21
    t.links.new(patch.outputs[0], k.inputs[0])
    s = t.add("ShaderNodeMath", operation="ADD")
    t.link(face, s.inputs[0], "Z")
    t.link(k, s.inputs[1])
    stony = t.ramp(s.outputs[0], 0.97, 0.86)
    c = t.mix(turf, rock, stony)
    # Low scrub too distant to plant one by one.
    away = t.ramp(close_by(t), 1.0, 0.0)
    c = t.mix(c, t.mix(M.srgb("5f6048"), M.srgb("757150"), t.ramp(patch.outputs[0], 0.35, 0.65)), times(t, t.ramp(scrub.outputs[0], 0.50, 0.60), times(t, away, 0.72)))
    humps = t.bump(scrub.outputs[0], 0.8, 0.8, t.bump(t.mix(h, h3, stony), 0.9, 0.35))
    t.links.new(times(t, away, 0.8), humps.inputs["Strength"])
    return c, humps


def town_earth():
    """Raked gravel by the buildings, beaten earth between them, rough turf beyond."""
    t = M.Tree("Town ground")
    at = t.place()
    wide, mid, spot = t.noise(at, 0.03, 6, 0.6), t.noise(at, 0.35, 6, 0.65), t.noise(at, 2.6, 6, 0.7)
    turf, h0 = meadow(t, at, wide)
    earth, _, h1 = t.scan("sandy_gravel", 2.3)
    earth2, _, h2 = t.scan("brown_mud_dry", 2.6, 0.7)
    pick = t.ramp(mid.outputs[0], 0.42, 0.58)
    earth, h1 = t.mix(earth, earth2, pick), t.mix(h1, h2, pick)
    earth = t.mix(earth, t.tinted("brown_mud_dry", M.srgb("a8977a"), 1.25, earth2), 0.6)
    gravel, _, h3 = t.scan("stadium_limestone_gravel_floor", 2.0, 0.3)
    gravel = t.tinted("stadium_limestone_gravel_floor", M.srgb("b9ac93"), 1.7, gravel)
    # Rain and feet leave gravel uneven: thin places show the earth beneath.
    gravel = t.mix(gravel, t.tinted("brown_mud_dry", M.srgb("a3937a"), 1.3, earth2), t.ramp(mid.outputs[0], 0.50, 0.66))

    def edge(name, lo, hi, amount=0.55):
        """Break up the border between two kinds of ground."""
        n = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
        n.inputs[1].default_value, n.inputs[2].default_value = amount, -amount / 2
        t.links.new(spot.outputs[0], n.inputs[0])
        a = t.add("ShaderNodeMath", operation="ADD")
        t.links.new(attribute(t, name), a.inputs[0])
        t.link(n, a.inputs[1])
        return t.ramp(a.outputs[0], lo, hi)

    beaten, raked = edge("near", 0.35, 0.72), edge("bare", 0.45, 0.62, 0.35)
    # Grass creeps back over the earth in patches.
    beaten = times(t, beaten, t.ramp(mid.outputs[0], 0.72, 0.50))
    # The vacant plots were rough fallow, as the aerial shows them: scrub and pale trodden earth in drifts of ten or twenty metres.
    turf = t.mix(turf, t.mix(M.srgb("5d6242"), M.srgb("86805b"), t.ramp(mid.outputs[0], 0.35, 0.65)), 0.45)
    poor = edge("fallow", 0.30, 0.66, 0.8)
    c, h = t.mix(turf, t.mix(earth, turf, 0.14), poor), t.mix(h0, h1, poor)
    c, h = t.mix(c, earth, beaten), t.mix(h, h1, beaten)
    c, h = t.mix(c, gravel, raked), t.mix(h, h3, raked)
    sward = edge("moss", 0.45, 0.80, 0.9)
    young = t.mix(M.srgb("6f7a45"), M.srgb("8f9160"), t.ramp(spot.outputs[0], 0.35, 0.65))
    c = t.mix(c, t.mix(young, c, 0.35), times(t, sward, 0.75))
    # Paths worn by feet and wheels are paler. Damp hollows are darker.
    c = t.mix(c, t.mix((0.80, 0.79, 0.77, 1), (1.12, 1.11, 1.08, 1), t.ramp(mid.outputs[0], 0.32, 0.68)), 1.0, "MULTIPLY")
    s = t.shader(None, 0.95)
    t.links.new(c, s.inputs["Base Color"])
    t.link(t.bump(h, 0.9, 0.012, t.bump(spot.outputs[0], 0.35, 0.03)), s.inputs["Normal"])
    return t.mat


def sea(chop=1.0):
    """The bay on a light breeze, moving slowly. chop raises the waves of a metre or so."""
    t = M.Tree("Sea")
    s = t.shader(M.srgb("0a2b36"), 0.05, IOR=1.33)
    at = t.place()
    last = None
    for scale, depth, detail, speed in ((0.22, 0.30, 5, 0.10), (0.9, 0.10 * chop, 6, 0.24), (4.5, 0.022 * chop ** 0.5, 5, 0.5)):
        n = t.noise(at, scale, detail, 0.62)
        n.noise_dimensions = "4D"
        w = n.inputs["W"]
        for frame, v in ((0, 0.0), (24, speed)):
            w.default_value = v
            w.keyframe_insert("default_value", frame=frame)
        last = t.bump(n.outputs[0], 0.55, depth, last)
    t.link(last, s.inputs["Normal"])
    for f in t.mat.node_tree.animation_data.action.fcurves:
        f.extrapolation = "LINEAR"
        for p in f.keyframe_points:
            p.interpolation = "LINEAR"
    return t.mat


def pane():
    """Shop glass seen from the street by day: a dark room behind a sheet that is not quite flat."""
    t = M.Tree("Shop glass")
    at = t.place()
    s = t.shader(M.srgb("33352f"), 0.03, IOR=1.9)
    t.link(t.bump(t.noise(at, 1.6, 2).outputs[0], 0.05, 0.02), s.inputs["Normal"])
    return t.mat


def lines():
    """Clock hands, balcony rails and rolled copings. They are curves in the market's own file, and the island file kept only meshes.

    The hands are set to ten past ten."""
    with bpy.data.libraries.load(str((ROOT / "blender" / "Market.blend").resolve())) as (src, dst):
        dst.objects = [n for n in src.objects if "applied hour batons" in n or any(k in n for k in CURVES)]
    group = next(c for c in bpy.data.collections if c.name.startswith("16  "))
    found = [o for o in dst.objects if o]
    for o in found:
        group.objects.link(o)
    bpy.context.view_layer.update()
    seen = bpy.context.evaluated_depsgraph_get()

    def points(o, mesh=None):
        me = mesh or o.data
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        return v.reshape(-1, 3).astype(float) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)

    # The same hour marks stand in both files, and give the place and turn of one in the other.
    dials = {o.name.split(" ")[0]: points(o, bpy.data.meshes.new_from_object(o.evaluated_get(seen))) for o in found if "hour batons" in o.name}
    island = {o.name.split(" ")[2]: points(o) for o in group.objects if o.name.startswith("16 • ") and "hour batons" in o.name}
    a, b = (np.concatenate([d[k] for k in sorted(dials)]) for d in (dials, island))
    u, _, v = np.linalg.svd((a - a.mean(0)).T @ (b - b.mean(0)))
    turn = v.T @ np.diag([1, 1, np.sign(np.linalg.det(v.T @ u.T))]) @ u.T
    move = b.mean(0) - turn @ a.mean(0)
    print("MARKET LINES fit", float(np.abs(a @ turn.T + move - b).max()), "m", flush=True)
    for o in found:
        if o.type != "MESH":
            me = bpy.data.meshes.new_from_object(o.evaluated_get(seen))
            p = points(o, me)
            if "openwork hand" in o.name:
                marks = dials[o.name.split(" ")[0]]
                hub = (marks.min(0) + marks.max(0)) / 2
                _, _, w = np.linalg.svd(marks - marks.mean(0), full_matrices=False)
                out = w[2] * np.sign(w[2] @ (p.mean(0) - np.array([-17.0, -6.6, p[:, 2].mean()])))
                right = np.cross(-out, [0, 0, 1.0])
                q = p - hub
                x, y = q @ right, q[:, 2]
                tip = np.argmax(np.hypot(x, y))
                aim = radians(60 if "hand 1" in o.name else 305)
                x, y = (q * (0.75 if "hand 1" in o.name else 0.94) for q in (x, y))        # 60 and 54 hundredths of the dial's radius, by today's west dial, which has its old hands
                k = aim - atan2(x[tip], y[tip])
                p = hub + np.outer(x * cos(k) + y * sin(k), right) + np.outer(y * cos(k) - x * sin(k), [0, 0, 1.0]) + np.outer(q @ out, out)
            me.vertices.foreach_set("co", (p @ turn.T + move).astype(np.float32).ravel())
            me.update()
            for i, m in enumerate(me.materials):
                name = f"Market • {m.name.split('.0')[0].split(' • ')[-1]}"
                me.materials[i] = bpy.data.materials.get(name) or bpy.data.materials.new(name)
            group.objects.link(bpy.data.objects.new("16 • Line • " + o.name, me))
        bpy.data.objects.remove(o, do_unlink=True)
    group.objects.link(irons(turn, move))
    return Matrix.Translation(move) @ Matrix(turn.tolist()).to_4x4()


def irons(turn, move):
    """What the market's gates hang on and close with: two hooks and eyes to a leaf, a lock with its handle, a bolt into the floor.

    The leaves in the market's file touch nothing. No photograph shows their ironwork close to, so its pattern is the usual one (inferred)."""
    v, f, k = [], [], []

    def box(at, a, b, mat=0):
        n = len(v)
        v.extend(at(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2]))
        f.extend(tuple(n + i for i in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)))
        k.extend([mat] * 6)

    def rod(at, points, r, mat=0, n=10):
        p = [Vector(q) for q in points]
        base = len(v)
        for i, q in enumerate(p):
            way = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized()
            one = way.cross(Vector((0, 0, 1)) if abs(way.z) < 0.9 else Vector((1, 0, 0))).normalized()
            two = way.cross(one)
            v.extend(at(*(q + r * (cos(2 * pi * j / n) * one + sin(2 * pi * j / n) * two))) for j in range(n))
        for i in range(len(p) - 1):
            f.extend((base + i * n + j, base + i * n + (j + 1) % n, base + (i + 1) * n + (j + 1) % n, base + (i + 1) * n + j) for j in range(n))
        f.extend((tuple(base + j for j in range(n))[::-1], tuple(base + (len(p) - 1) * n + j for j in range(n))))
        k.extend([mat] * ((len(p) - 1) * n + 2))

    # For each leaf: the middle of the stile it hangs on, the way to the jamb, the way along the leaf, and how far its other stile stands.
    leaves = [((q * 1.945, w * 13.78), (q, 0), (0, -w), 1.948) for q in (-1, 1) for w in (-1, 1)]
    leaves += [((w * 13.84, q * 1.445), (0, q), (-w, 0), 1.448) for q in (-1, 1) for w in (-1, 1)]
    for (x0, y0), d, a, far in leaves:
        def at(out, along, z, x0=x0, y0=y0, d=d, a=a):
            return tuple(turn @ np.array([x0 + d[0] * out + a[0] * along, y0 + d[1] * out + a[1] * along, z]) + move)
        for z in (0.36, 1.68):
            box(at, (0.053, -0.032, z - 0.085), (0.066, 0.032, z + 0.065))                                   # the plate on the jamb
            for h in (-0.062, 0.042):
                rod(at, [(0.054, 0, z + h), (0.049, 0, z + h), (0.0465, 0, z + h)], 0.0085)
            box(at, (0.030, -0.009, z - 0.036), (0.055, 0.009, z - 0.016))                                   # the hook, and its pin through the eye
            rod(at, [(0.039, 0, z - 0.040), (0.039, 0, z + 0.052), (0.039, 0, z + 0.058)], 0.0080, 1, 12)
            rod(at, [(0.039, 0, z - 0.013), (0.039, 0, z + 0.022)], 0.0165, 0, 16)
            box(at, (-0.0265, -0.0265, z - 0.012), (0.0275, 0.0265, z + 0.021))                              # the strap round the stile
        box(at, (-0.031, far - 0.030, 0.985), (0.031, far + 0.030, 1.150))                                   # the lock
        for side in (-1, 1):
            rod(at, [(side * 0.028, far - 0.004, 1.09), (side * 0.060, far - 0.004, 1.09), (side * 0.068, far - 0.014, 1.09), (side * 0.068, far - 0.115, 1.084)], 0.0075, 1)
        rod(at, [(-0.036, far - 0.045, 0.012), (-0.036, far - 0.045, 0.44), (-0.043, far - 0.045, 0.452), (-0.085, far - 0.045, 0.452)], 0.0075, 1)      # the bolt
        for z in (0.16, 0.36):
            box(at, (-0.047, far - 0.057, z - 0.012), (-0.020, far - 0.012, z + 0.012))
        box(at, (-0.056, far - 0.066, 0.0), (-0.016, far - 0.024, 0.006))
    me = bpy.data.meshes.new("16 • Gate irons")
    me.from_pydata(v, [], f)
    for name in ("Dark", "Steel"):
        me.materials.append(bpy.data.materials.get("Market • " + name) or bpy.data.materials.new("Market • " + name))
    me.polygons.foreach_set("material_index", k)
    g = bmesh.new()
    g.from_mesh(me)
    bmesh.ops.recalc_face_normals(g, faces=g.faces)
    g.to_mesh(me)
    g.free()
    return bpy.data.objects.new("16 • Gate irons", me)


CURVES = "openwork hand", "tubular return", "timber transom", "light feed", "coloured drop", "undercroft cable", "oxide bead", "red coping", "white drip", "lower bullnose", "rolled coping", "half-round fascia", "drip bead", "fine drip"


# The market's outline on the ground, walk and steps included, from the building as fronts.py and asbuilt.py make it: x and y on its own plan.
# The outline of the market on the ground, in its own plan: the lower step on the three shopping sides, the loggia's plinth, the steps of the west terrace.
MARKET_FOOT = [
    (-24.20, 17.70), (11.54, 17.70), (12.42, 17.61), (13.26, 17.33), (14.03, 16.88), (14.69, 16.28), (15.20, 15.56), (15.55, 14.74), (15.72, 13.87), (18.12, -13.19), (18.08, -14.27),
    (17.78, -15.30), (17.24, -16.23), (16.50, -17.01), (15.58, -17.57), (14.56, -17.90), (13.48, -17.97), (-13.93, -16.40), (-13.93, -15.83),
    (-23.56, -15.22), (-24.75, -5.34), (-21.23, -4.80), (-20.54, -4.22), (-21.24, -3.87), (-21.43, -2.94), (-22.41, -3.09), (-22.79, -0.39), (-24.26, -0.37), (-24.46, -0.26), (-24.56, -0.07),
    (-24.57, 12.52), (-24.86, 14.64), (-24.77, 14.86), (-24.58, 15.01), (-24.57, 15.15), (-24.20, 15.20)]
MARKET_PLAN = canon.on_grid("market", MARKET_FOOT)
MARKET_WAS = 2733.4265, -3842.8369, 4.4163   # the middle of its ring in the island file, whose level was taken from the satellite
MARKET_MOVE = tuple(moves.MARKET[i][3] - MARKET_WAS[i] for i in range(3))


def market():
    """The market and its neighbours came from an earlier study with flat colours. Give each one a real surface."""
    place = lines()
    old = {m.name: m for m in bpy.data.materials if m.name.startswith(("Market • ", "Portolago • ", "Island • ground"))}
    dark, wall = pane(), lambda n, c, **k: M.plaster(f"Wall {n}", c, **k)
    new = {
        "Ivory": wall("ivory", "ebe3d2"), "Stucco": wall("stucco", "e9e0cd"), "Honey": wall("honey", "ebddbd"), "Ochre": wall("ochre", "d3a962"),
        "Corn silk": wall("columns", "e8dfcc"), "Roof membrane": M.roofing("Market roof", "a39886"), "Limestone": M.stone("Market limestone", "cfc4b0", "b5a78e"),
        "Pale": M.paint("Market pale paint", "e9e2d3", 0.45), "Oxblood": M.paint("Market oxblood", "6a2a22", 0.42), "Timber": M.paint("Market timber", "57301f", 0.36),
        "Pane": dark, "Frost": M.paint("Market frosted glass", "d9d2bd", 0.3), "Dark": M.paint("Market dark metal", "24201e", 0.42), "Shutter": M.paint("Market shutter", "d8d1c1", 0.5),
        "Bronze": M.paint("Market bronze", "6b4730", 0.32, 1.0), "Steel": M.paint("Market steel", "8a9092", 0.35, 1.0), "Clock": M.paint("Market clock", "1b1c1c", 0.35),
        "Plaza": M.ground("Market gravel", "b9af9c", "978b75"), "Soil": M.ground("Market soil", "6f5a43", "4f3f2f"),
        "Mortar": wall("mortar", "8b745b", dust=0), "Warm joint": wall("joint", "8f7253", dust=0), "Grout": wall("grout", "857a6c", dust=0),
        "blue": dark, "glass": dark, "shadow": dark, "plaster": wall("house", "ece2cd"), "ground": wall("house reveals", "e4d9c2"), "roof": M.roofing("House roof", "9a907f"),
        "trim": wall("house trim", "ede6d6"), "ochre": wall("house ochre", "cda15f"), "terracotta": wall("house terracotta", "b56a4f"), "stone": M.stone("House stone", "c9b795", "a89676"),
        "paving": M.stone("House paving", "cdbfa5", "aa9b80"), "tile": M.stone("House red tile", "9c4630", "7d3522", 0.5), "wood": M.paint("House wood", "643a2c", 0.4), "metal": M.paint("House metal", "2f4a4b", 0.4),
    }
    for name, m in old.items():
        key = name.split(" • ", 1)[1]
        shown = "%02x%02x%02x" % tuple(round(255 * max(0.0, min(1.0, 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))) for v in m.diffuse_color[:3])
        if key.startswith("Buff clay"):
            made = M.stone(f"Brick {key[-2:]}", shown, "8c6340", 0.9, 3.0)
        elif key.startswith("Terrazzo"):
            made = M.terrazzo(f"Terrazzo {key[-2:]}", shown, ("b09880", "8d7763", "e8dcc8", "a3836a"))
        elif key.startswith(("Phoenix", "Leaf")):
            made = M.paint(f"Palm {key}", shown, 0.45)
        else:
            made = new.get(key)
        if made:
            m.user_remap(made)
    group = next(c for c in bpy.data.collections if c.name.startswith("16  "))
    for o in group.all_objects:
        if o.parent is None:
            o.matrix_world = Matrix.Translation(MARKET_MOVE) @ o.matrix_world
    # Its plinth and steps were drawn on level ground, 30 cm deep. The street falls away further than that, so carry them down.
    for o in group.all_objects:
        if o.type == "MESH" and re.search(r"stone steps and end-on|exterior thresholds|corner plinth|ground_plinth|entrance . stone pavement", o.name):
            v = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3)
            v[v[:, 2] < v[:, 2].min() + 0.012, 2] -= 0.60 / o.matrix_world.to_scale().z
            o.data.vertices.foreach_set("co", v.ravel())
            o.data.update()
    bpy.context.view_layer.update()
    # From its own plan to the map, to the place in canon/places.toml. The cameras, the flag and the photographs all rely on moves.MARKET being the same.
    place = Matrix.Translation(MARKET_MOVE) @ place
    off = max((place @ Vector(p) - Matrix(moves.MARKET) @ Vector(p)).length for p in ((0, 0, 0), (-22, -15, 20), (15, 15, 0)))
    print("MARKET stands", round(off, 4), "m from its measured place", flush=True)
    if off > 0.02:
        raise SystemExit("The market in the island file has moved. Set MARKET_WAS again before building on it.")
    fronts.build(group, place, fronts.looks(new))
    whiten(group.all_objects)
    for o in [o for o in bpy.context.scene.objects if "Sign " in o.name and o.name.startswith(("P • ", "S • "))]:
        bpy.data.objects.remove(o, do_unlink=True)


def whiten(objects):
    """The aerial of the 1930s shows every parapet white from above, over a thin dark edge. Part the tops from the edges."""
    top = M.plaster("Limewashed coping top", "ece5d5", rough=0.85, dust=0.15)
    for o in objects:
        if o.type != "MESH":
            continue
        dark = [k for k, m in enumerate(o.data.materials) if m and re.search(r"[Rr]ed coping|coping, dark|Market oxblood", m.name)]
        if not dark:
            continue
        me = o.data
        up, slot = np.empty(len(me.polygons) * 3, np.float32), np.empty(len(me.polygons), np.int32)
        me.polygons.foreach_get("normal", up)
        me.polygons.foreach_get("material_index", slot)
        up = up.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3().normalized()).T[:, 2]
        high = np.array([(o.matrix_world @ p.center).z for p in me.polygons]) > 4.0
        hit = np.isin(slot, dark) & (up > 0.55) & high
        if hit.any():
            me.materials.append(top)
            slot[hit] = len(me.materials) - 1
            me.polygons.foreach_set("material_index", slot)
            me.update()


def finish():
    land = hillside()
    road = M.surface("Macadam", "tarred_gravel", "8d8371", 0.75, 0.8, 0.006, dust="a8997c")
    water = sea()
    for o in bpy.data.collections["01 Water"].all_objects:       # the study had it at -0.4. The zero of the drawings is the level of the sea, as nearly as anybody can tell
        o.matrix_world = Matrix.Translation((0, 0, SEA + 0.4)) @ o.matrix_world
    swap = {"01 Water": water, "02 Shoreline": land, "03 Southern terrain": land, "04 Terrain display": land}
    for name, mat in swap.items():
        for o in bpy.data.collections[name].all_objects:
            o.data.materials.clear()
            o.data.materials.append(mat)
    for name in ("11 South roads", "13 Town streets"):
        for o in bpy.data.collections[name].all_objects:
            o.data.materials.clear()
            o.data.materials.append(road)
    return dict(streets.palette(), quay=M.harbour("Quay stone", "b9ad93", "8f836d"), jetty=M.harbour("Jetty cement", "a59c8b", "81796b"), rubble=M.rubble("Quay rubble", ("9c8c7e", "7f7166", "b09f90", "6b5f56", "baa999", "8d7e71"), "8f8172", 0.20),
                pier=M.harbour("Pier cement", "cdc7ba", "aca598"), wallcap=M.plaster("Low wall cap", "e4d4c6", 0.8, 1.0, 0.5), footing=M.plaster("Footing cement", "b3a890"))


# Seafront -------------------------------------------------------------------

def jetties():
    """The jetties that stood before the town in 1938, each piece as its middle line and its width."""
    return [(LineString(q["line"]), q["width"]) for k, d in canon.layer("edge")["piers"].items() if k in ("main", "short") for q in d["pieces"]]


def wharf():
    """The whole edge of the town's wall in three parts: what belongs to the naval base, the promenade, and the headland."""
    from shapely.ops import substring
    lines_ = canon.layer("edge")["lines"]
    wall = LineString(canon.line(lines_["town_wall"]))
    fine = np.arange(0, wall.length, 0.5)
    at = np.array([wall.interpolate(d).coords[0] for d in fine])
    a = fine[np.flatnonzero((at[:, 0] > PROMENADE[0]) & (at[:, 1] > -4030))[0]]
    b = fine[np.flatnonzero((at[:, 0] > 2900) & (at[:, 1] < PROMENADE[1]))[0]]
    join = lambda *parts: LineString([q for n, r in enumerate(parts) for q in (r.coords if not n else list(r.coords)[1:])])
    naval, mole = LineString(canon.line(lines_["naval_quay"])), LineString(canon.line(lines_["mole_end"]))
    return join(naval, substring(wall, 0, a)), substring(wall, a, b), join(substring(wall, b, wall.length), mole)


PROMENADE = 2588.0, -4058.0                    # it begins opposite the town hall and ends in the bend before the headland, where the street plan's coloured road does


# The naval base, from the root of its pier round to the town. The navy's bird's-eye view, drawn before 1934, and the general plan of after 1934 (Martinoli
# and Perotti 1999, pp. 230 and 231) both show one wall without a break or a stone at its foot: past the Casa Rossa and the sailors' barracks, round a small
# round head, and on to the town. Set on the barracks and the head, the plan falls on today's quay to within a few metres. The wide ferry quay beyond the pier is later.
# A colour slide taken in 1944 from the balcony of the commander's villa shows the west side. Its camera has been solved on the front of the barracks (22 points, 1.5 pixels
# in 1496), and with the camera taken as ten metres above the sea it puts the edge of the west quay 3.5 m further out than the plan does. That is followed here. The slide fits as
# well from any height between 8 and 14 m, and the wall and pier move out and in with it, by some 1.5 m for each metre. A Greek harbour chart of after the war (Laskaridis Foundation,
# CC BY 4.0), set on nine known buildings to 4 m, draws the pier's outer edge 15 m from the quay: that speaks for this line, or for one slightly nearer, and against any farther out.
# The headland at the east end of the front. The street plan ("Strade, I lotto") draws its whole outline: the wall runs straight down the west side to a square
# end and turns back, and beyond that the line is the ragged one of a natural shore. The plan of 1933 draws the same straight wall, and that of 1934 carries it
# off the sheet. Today's edge has the same shape and lies within some 20 m of both, so it is taken as theirs. The promenade stops where the coloured road does.
EDGE = 1.2                                     # its coping and the strip behind it, flush with each other
PIER = canon.layer("edge")["piers"]["south"]["pieces"][0]["line"]
PIER = [[PIER[0][0] - 12.0, PIER[0][1] - 12.0 * (PIER[1][1] - PIER[0][1]) / (PIER[1][0] - PIER[0][0])], PIER[1]]      # carried back into the quay it springs from  # "Pontile ormeggio navi locali": 80 m long and narrow, with a small square end
# The mooring pier that runs before the west quay from the corner by the Casa Rossa to the pier above. The general plan of after 1934 draws it with three short links to the quay,
# and the slide of 1944 shows it built: a white cement deck on beams with splayed ends, standing on piers faced with cut stone, thirteen metres apart, with broad footings
# at the water. Its middle line, width, links and the first of its piers are measured on the slide between -4126 and -4161 and on the plan beyond. On the plan both ends are
# carried by something solid: the north end springs from the corner of the quay, where its outer edge meets the line of the front, and the south end lies on the pier above.
# The three stands between the first two links are set out evenly, which is inferred.
MOORING = canon.layer("edge")["piers"]["mooring"]["pieces"][0]["line"]
LINKS, DECK = (-4162.3, -4208.3, -4257.0), 4.6
PILES = (-4122.9, -4135.9, -4148.9, -4173.8, -4185.3, -4196.8, -4221.3, -4234.3, -4246.5, -4270.0, -4283.0)
FERRY = shore.FERRY


def eased(points, reach=7.0, n=6):
    """The same line with its corners rounded off."""
    out = [Vector(points[0])]
    for a, b, c in zip(points, points[1:], points[2:]):
        a, b, c = Vector(a), Vector(b), Vector(c)
        u, w = a - b, c - b
        p, q = b + u.normalized() * min(reach, u.length * 0.45), b + w.normalized() * min(reach, w.length * 0.45)
        out += [p.lerp(b, t).lerp(b.lerp(q, t), t) for t in (k / n for k in range(n + 1))]
    return [tuple(p) for p in out + [Vector(points[-1])]]


def footings(field, group, mats, plans, paving=None, step=0.5):
    """Carry the edge of every plot, terrace and garden wall down to the pavement where the street has fallen away from it, as a builder would.
    paving is a tree of the streets as laid, which can lie lower than the ground beside them."""
    # No rounded edges: along strips a finger wide and eighteen metres long they tear, and leave a black gash beside the wall.
    b, made = Body("Footings", group, 0), 0
    for plan, level in plans:
        for q in getattr(plan, "geoms", [plan]):
            if q.is_empty:
                continue
            q = q.buffer(0.10, join_style=2)
            ring, low = q.exterior, {}
            for k in range(int(ring.length / step)):
                p, r = ring.interpolate(k * step), ring.interpolate((k + 0.2) * step)
                n = Vector((r.y - p.y, p.x - r.x)).normalized() * (1 if ring.is_ccw else -1)
                z = field.at(p.x + n.x * 0.9, p.y + n.y * 0.9)
                for out in (0.06, 0.35) if paving else ():
                    hit = paving.ray_cast(Vector((p.x + n.x * out, p.y + n.y * out, level + 0.03)), Vector((0, 0, -1)), 3.0)[0]
                    z = hit.z if hit and (z is None or hit.z < z) else z
                gap = level - z if z is not None else 0
                if 0.05 < gap < 3.5:
                    low.setdefault(round(z * 2) / 2 - 0.75, []).append(LineString([ring.interpolate(k * step - 0.02), ring.interpolate((k + 1) * step + 0.02)]).buffer(0.30, cap_style=2))
            for z, parts in low.items():
                foot = unary_union(parts).intersection(q)
                made += foot.area / 0.3
                b.slab(foot, z, level - 0.006, "footing")
    b.make(mats)
    print("FOOTINGS", int(made), "m", flush=True)


def seafront(edge=None, inland=(2720, -3930), lip=LIP):
    """The middle line of the wall, and strips of ground measured inland from it. edge: the outer top edge, as surveyed, from west to east."""
    # Keep the first and last normals. The two quays use those same cuts. Removing a short
    # chord at the end of the bend opened a triangular slit right through the paving.
    raw = (edge or wharf()[1]).offset_curve(lip, join_style=1)
    line = LineString([raw.coords[0], *LineString(raw.coords[1:-1]).simplify(0.002).coords, raw.coords[-1]])
    land = lambda d: line.buffer(d, single_sided=True, join_style=1)
    side = 1 if land(26).contains(Point(*inland)) else -1
    strip = lambda a, b: land(side * b).difference(line.buffer(a, cap_style=2, join_style=1) if a else Polygon())
    return line, side, strip


def promenade(line):
    """One back edge for the paving, its foundation, the ground and the road. Stations count from the round head, including the stretch before the walk begins."""
    edge = canon.layer("edge")
    wall = LineString(canon.line(edge["lines"]["town_wall"]))
    widths = edge["promenade"]
    base = widths["width_1940"] - LIP - streets.KERB
    xy = np.array(line.offset_curve(base, join_style=1).coords)
    points = shapely.points(xy)
    station = shapely.line_locate_point(wall, points)
    # Ease into the working quays. Their cement finishes closer to the sea than the walk.
    end_width = NAVAL_LIP + EDGE + streets.KERB
    start, finish = station[0], station[-1]
    span = widths["join_length"]
    stops = [(start, end_width), (start + span, widths["width_1940"]), *widths["east_widths"], (finish - span, widths["east_widths"][-1][1]), (finish, end_width)]
    extra = np.full(len(xy), end_width - widths["width_1940"])
    for (a, w), (b, v) in zip(stops, stops[1:]):
        t = np.clip((station - a) / (b - a), 0, 1)
        extra += (v - w) * t * t * (3 - 2 * t)       # meet the parallel runs tangentially
    feet = shapely.line_interpolate_point(line, shapely.line_locate_point(line, points))
    back = LineString(xy + (xy - shapely.get_coordinates(feet)) * (extra / base)[:, None])
    path = Polygon([*line.coords, *back.coords[::-1]])
    road = back.buffer(streets.KERB + ROAD, single_sided=True).difference(back.buffer(streets.KERB, single_sided=True))
    return path, back, road


FORECOURT = [(2222, -4142), (2262, -4128), (2330, -4100), (2330, -4040), (2262, -4040), (2196, -4096)]     # before the Casa Rossa and house no. 26


def naval_front():
    """The same for the naval base, with the ground its cement covers."""
    line, side, strip = seafront(wharf()[0], (2364, -4060), NAVAL_LIP)
    parade = strip(EDGE, 23.0).intersection(Polygon([(2306, -4100), (2446, -4085), (2452, -4030), (2312, -4030)]))
    cement = strip(EDGE, 9.6)
    apron = unary_union([parade, cement]).buffer(-3.0).buffer(3.0)
    # Keep the cut square where the two pavements meet, right across the apron.
    apron = apron.union(cement.intersection(Point(line.coords[-1]).buffer(12)))
    return line, side, strip, apron


def headland():
    """The same for the headland east of the town."""
    line, side, strip = seafront(wharf()[2], (2912, -4108), NAVAL_LIP)
    return line, side, strip, strip(EDGE, 9.6).buffer(-1.0).buffer(1.0)


def working_quays():
    """Both together: their edge, strips measured inland from it, and the cement behind it."""
    a, b = naval_front(), headland()
    strip = lambda p, q: unary_union([a[2](p, q), b[2](p, q)])
    return unary_union([a[0], b[0]]), strip, unary_union([a[3], b[3]]), [(a[0], a[1]), (b[0], b[1])]


def base(mats, group):
    """The sheer walls where ships tie up, their coping and bollards, and the pier of the naval base."""
    post = life.mushroom()
    for o in post:
        for c0 in list(o.users_collection):
            c0.objects.unlink(o)
    a, c = Vector(PIER[0]), Vector(PIER[1])
    u = (c - a).normalized()
    pier = LineString(PIER).buffer(1.75, cap_style=2)
    whole = unary_union([pier, LineString([c - u * 4.4, c]).buffer(2.3, cap_style=2)])
    for name, (line, side, strip, _) in (("Naval quay", naval_front()), ("Headland quay", headland())):
        joints = []
        for k in range(int(line.length / 5.0)):
            p, q = line.interpolate(5.0 * k + 1.2), line.interpolate(5.0 * k + 1.7)
            n = (-(q.y - p.y) * 2 * side, (q.x - p.x) * 2 * side)
            joints.append(LineString([(p.x - n[0], p.y - n[1]), (p.x + n[0] * 2, p.y + n[1] * 2)]).buffer(0.0035, cap_style=2))
        joints = unary_union(joints)
        b = Body(f"{name} • wall", group, 0.012)
        b.slab(unary_union([strip(0, EDGE + 1.6), line.buffer(0.6, cap_style=2, join_style=1)]), -3.0, 0.21, "quay")
        b.slab(unary_union([strip(0, EDGE), line.buffer(0.6, cap_style=2, join_style=1)]), 0.2, QUAY - 0.30, "quay")
        b.slab(unary_union([strip(0, EDGE), line.buffer(0.66, cap_style=2, join_style=1)]).difference(joints), QUAY - 0.2999, QUAY + 0.02, "kerb")
        if name.startswith("Naval"):
            q = whole.difference(strip(0, EDGE))
            b.slab(q, -3.0, QUAY - 0.55, "quay")
            b.slab(q.buffer(0.06, join_style=2).difference(strip(0, EDGE)), QUAY - 0.5499, QUAY - 0.25, "kerb")
        b.make(mats)
        if name.startswith("Naval"):
            mooring(mats, group, line, side)
        for k in range(int(line.length / BOLLARDS)):
            p, q = line.interpolate(bollard(k)), line.interpolate(bollard(k) + 0.1)
            put(post, group, p.x - (q.y - p.y) * 10 * side * 0.55, p.y + (q.x - p.x) * 10 * side * 0.55, QUAY + 0.02)
    for k in range(4):
        p = a + u * (14 + 20 * k)
        put(post, group, p.x - u.y * 1.2, p.y + u.x * 1.2, QUAY - 0.25)


def mooring(mats, group, line, side):
    """The pier on stands before the west quay, its links to the shore, and the low walls that divide the quay from the road behind it."""
    mid, half = LineString(MOORING), DECK / 2
    at = lambda y: mid.intersection(LineString([(2200, y), (2400, y)]))
    def along(p):
        s = mid.project(p)
        a, c = mid.interpolate(s - 0.5), mid.interpolate(s + 0.5)
        return Vector((c.x - a.x, c.y - a.y)).normalized()
    deck = mid.buffer(half, cap_style=2, join_style=1)
    quay_ = line.buffer(0.60, cap_style=2, join_style=1)
    ties = []
    for y in LINKS:
        p = at(y)
        u = along(p)
        n = Vector((u.y, -u.x)) if (line.distance(Point(p.x + u.y, p.y - u.x)) < line.distance(p)) else Vector((-u.y, u.x))
        ties.append(LineString([(p.x, p.y), (p.x + n.x * (line.distance(p) + 0.2), p.y + n.y * (line.distance(p) + 0.2))]).buffer(1.25, cap_style=2))
    shore = unary_union([line.buffer(side * 12, single_sided=True, join_style=1), quay_])
    spine = deck.difference(shore)
    deck = unary_union([deck, *ties]).difference(shore)
    b = Body("Mooring pier", group, 0.012)
    b.slab(deck, QUAY - 0.30, QUAY - 0.19, "pier")          # let into the slab above by less than the bevel of either
    b.slab(deck, QUAY - 0.20, QUAY + 0.02, "kerb")
    # A joint over every stand and one in the middle of every bay, filled flush.
    over = sorted(mid.project(at(y)) for y in (*PILES, *LINKS))
    # The same rhythm runs on to where the deck comes ashore at one end and meets the cross pier at the other.
    open_ = mid.difference(unary_union([shore, LineString(PIER).buffer(1.75, cap_style=2)]))
    free = [mid.project(Point(q)) for g in getattr(open_, "geoms", [open_]) for q in g.coords]
    stops = [min(free), *over, max(free)]
    cuts = sorted(over + [(a + c) / 2 for a, c in zip(stops, stops[1:])])
    joints = unary_union([LineString([(p.x - u.y * 2.6, p.y + u.x * 2.6), (p.x + u.y * 2.6, p.y - u.x * 2.6)]).buffer(0.005, cap_style=2) for p, u in ((q, along(q)) for q in map(mid.interpolate, cuts))])
    b.slab(joints.intersection(spine.buffer(-0.02)), QUAY + 0.012, QUAY + 0.0208, "tar")
    # Two edge beams, 0.85 m deep with the slab and cast in one with it, set back a hand's breadth under it. Those of the pier run through past the links, and
    # cross beams tie them at the thirds of each bay.
    rim = lambda q: (lambda s: s.difference(s.buffer(-0.42, join_style=2)))(q.buffer(-0.06, join_style=2))
    ribs = [LineString([(p.x - u.y * 2.0, p.y + u.x * 2.0), (p.x + u.y * 2.0, p.y - u.x * 2.0)]).buffer(0.15, cap_style=2)
            for p, u in ((q, along(q)) for a, c in zip(stops, stops[1:]) for q in (mid.interpolate(a + (c - a) * f) for f in (1 / 3, 2 / 3)))]
    b.slab(unary_union([rim(deck), rim(spine)]).difference(shore.buffer(0.02)), QUAY - 0.86, QUAY - 0.25, "pier")
    b.slab(unary_union(ribs).difference(shore.buffer(0.02)), QUAY - 0.70, QUAY - 0.26, "pier")
    stand = lambda y, long, wide: (lambda p, u: LineString([(p.x - u.x * long / 2, p.y - u.y * long / 2), (p.x + u.x * long / 2, p.y + u.y * long / 2)]).buffer(wide / 2, cap_style=2))(at(y), along(at(y)))
    for y in (*PILES, *LINKS):
        p, u = at(y), along(at(y))
        n = Vector((-u.y, u.x))
        b.slab(stand(y, 4.55, DECK + 0.10), -3.0, 0.20, "quay")
        # Each part is bedded in the one below it, so that no light comes through.
        b.slab(stand(y, 4.80, DECK + 0.36), 0.17, 0.53, "pier")
        b.slab(stand(y, 2.42, DECK - 0.20), 0.45, QUAY - 0.24, "quay")
        # The splayed ends of the beams, where they come down on the stand.
        for k in (-1, 1):
            for e in (-1, 1):
                q = [(p.x + u.x * e * d + n.x * k * w, p.y + u.y * e * d + n.y * k * w) for d, w in ((1.20, half - 0.07), (3.00, half - 0.07), (3.00, half - 0.47), (1.20, half - 0.47))]
                top, low = QUAY - 0.80, 0.50
                P = [(*q[0], top), (*q[1], top), (*q[2], top), (*q[3], top), (*q[0], low), (*q[3], low)]
                for f in ((0, 1, 4), (3, 5, 2), (4, 1, 2, 5), (0, 4, 5, 3), (0, 3, 2, 1)):
                    f = f if e * k > 0 else f[::-1]
                    b.face([P[i] for i in f], "pier")
        # Three courses of cut stone on each long face, from the footing up to the slab, their backs let into the core.
        z, seed = 0.532, int(abs(y))
        for c in range(3):
            tall = (QUAY - 0.303 - z) / 3
            cut = (0.38, 0.72, 0.25, 0.55)[(c + seed) % 4]
            for k in (-1, 1):
                for a, d in ((-1.25, -1.25 + 2.5 * cut), (-1.25 + 2.5 * cut, 1.25)):
                    r = [(p.x + u.x * s + n.x * k * w, p.y + u.y * s + n.y * k * w) for s, w in ((a + 0.004, half - 0.20), (d - 0.004, half - 0.20), (d - 0.004, half - 0.02), (a + 0.004, half - 0.02))]
                    b.slab(Polygon(r).buffer(0), z + tall * c + 0.004, z + tall * (c + 1) - 0.004, "pier")
    b.make(mats)
    # The low walls: dark rough stone under a cement slab, with a rendered pier at either end, 4.6 m long and 1.9 m apart, 6.4 m back from the edge. Their extent is inferred.
    run = line.offset_curve(side * 6.7, join_style=1)
    w, s = Body("Quay • low walls", group, 0.008), 0.0
    for k in range(int(run.length / 6.5)):
        s = 6.5 * k + 2.43
        a, c = run.interpolate(s), run.interpolate(s + 4.6)
        if not (-4236 < (a.y + c.y) / 2 < -4136) or a.x > 2300 or c.x > 2300:
            continue
        u = Vector((c.x - a.x, c.y - a.y)).normalized()
        piece = lambda d0, d1, wide: LineString([(a.x + u.x * d0, a.y + u.y * d0), (a.x + u.x * d1, a.y + u.y * d1)]).buffer(wide / 2, cap_style=2)
        w.slab(piece(0.34, 4.26, 0.60), 1.3, QUAY + 0.785, "rubble")
        for d0, d1 in ((0.0, 0.34), (4.26, 4.6)):
            w.slab(piece(d0, d1, 0.66), 1.3, QUAY + 0.785, "wallcap")
        w.slab(piece(-0.05, 4.65, 0.84), QUAY + 0.765, QUAY + 0.97, "wallcap")   # bedded 2 cm on the wall and its piers
    w.make(mats)


BOLLARDS = 16.0                                # metres between them, inferred


RAIL = LIP - 0.42                              # the piers of the railing stand on the coping: their middle, out from the wall's middle line. The outer edge is read in 1940 and 1943


def bollard(k):
    """How far along a quay the bollard k stands. The slide of 1944 fixes one of them on the west quay of the base."""
    return BOLLARDS * (k + 0.5) - 5.0


def quay(mats, group):
    """The sea wall, its coping and the footpath along it, with two jetties."""
    line, side, strip = seafront()
    walk, back, _ = promenade(line)
    joints = []
    for k in range(int(line.length / 2.5)):
        p, q = line.interpolate(2.5 * k + 1.2), line.interpolate(2.5 * k + 1.7)
        n = (-(q.y - p.y) * 2 * side, (q.x - p.x) * 2 * side)
        joints.append(LineString([(p.x, p.y), (p.x + n[0] * 5, p.y + n[1] * 5)]).buffer(0.0035, cap_style=2))
    joints = unary_union(joints)
    b = Body("Seafront • footpath", group, 0.006)
    b.slab(walk.difference(line.buffer(LIP, cap_style=2)).difference(joints), 0.2, QUAY, "walk")
    path = b.make(mats)
    v = np.empty(len(path.data.vertices) * 3, np.float32)
    path.data.vertices.foreach_get("co", v)
    import shapely
    edge = shapely.distance(back, shapely.points(v.reshape(-1, 3)[:, :2].astype(float)))
    path.data.attributes.new("edge", "FLOAT", "POINT").data.foreach_set("value", edge.astype(np.float32))
    b = Body("Seafront • wall", group, 0.012)
    b.slab(unary_union([walk, line.buffer(0.6, cap_style=2, join_style=1)]), -3.0, 0.21, "quay")
    b.slab(line.buffer(0.6, cap_style=2, join_style=1), 0.2, QUAY - 0.22, "quay")
    b.slab(line.buffer(0.68, cap_style=2, join_style=1).difference(joints), QUAY - 0.2199, QUAY + 0.02, "kerb")
    ashore = strip(0, 3).union(line.buffer(0.7))
    for way, wide in jetties():
        # A low deck of timber on posts. How high it stood is not known: a photograph of after the war shows it a little below the quay.
        b.slab(way.buffer(wide / 2, cap_style=2).difference(ashore), QUAY - 0.45, QUAY - 0.15, "jetty")
        (x0, y0), (x1, y1) = way.coords[0], way.coords[-1]
        n = int(way.length / 2.9)
        u, w = ((x1 - x0) / way.length, (y1 - y0) / way.length), wide / 2 - 0.22
        for k in range(n + 1):
            q = way.interpolate(min(0.5 + 2.9 * k, way.length - 0.3))
            for d in (-w, w) if wide < 4 else (-w, 0.0, w):
                b.slab(Point(q.x - u[1] * d, q.y + u[0] * d).buffer(0.13, 8).difference(ashore), -3.0, QUAY - 0.44, "jetty")
    b.make(mats)
    heap = ROOT / "work" / "vision" / "stones.npz"
    if stones.stale(heap):
        subprocess.run([sys.executable, str(File(stones.__file__)), str(heap)], check=True)
    stones.bank(line, side, group, heap)



def came(before, but=()):
    """Mark everything made since as having come with the town, so that the bay can be shown as it lay before 1923 (alive/probes.py)."""
    for o in set(bpy.data.objects) - before - set(but):
        o["since"] = 1923


def put(objects, group, x, y, z, turn=0.0, roll=0.0, size=(1, 1, 1)):
    """Stand a copy of some furniture in the town. The copies share their meshes."""
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(roll, 4, "X") @ Matrix.Diagonal((*size, 1))
    for o in objects:
        c = o.copy()
        group.objects.link(c)
        c.matrix_world = m @ o.matrix_world


def stand(objects, group, x, y, turn, top, front, back, half):
    """Stand a vehicle on its four tyres. A road falls to both sides, so the car leans with it: the plane that fits the ground under the four wheels best.
    front, back, half: where the axles are along the car, and half its track."""
    c, s = cos(turn), sin(turn)
    feet = [(a, b) for a in (front, back) for b in (half, -half)]
    z = [top(x + a * c - b * s, y + a * s + b * c) for a, b in feet]
    (rise, lean, level), *_ = np.linalg.lstsq(np.array([(a, b, 1.0) for a, b in feet]), np.array(z), rcond=None)
    n = Vector((-rise, -lean, 1.0)).normalized()
    along = Vector((1.0, 0.0, rise)).normalized()
    m = Matrix.Translation((x, y, level)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix((along, n.cross(along), n)).transposed().to_4x4()
    for o in objects:
        q = o.copy()
        group.objects.link(q)
        q.matrix_world = m @ o.matrix_world


# Cars stood on the seafront, in the square and at the north-east junction when the aerial was taken. Makes and colours are chosen here.
CARS = [("balilla black", 2729.6, -3932.3, 8), ("millecento black", 2761.3, -3931.4, 190), ("balilla green", 2790.5, -3941.6, -13), ("millecento cream", 2803.0, -3942.6, 164),
        ("balilla black", 2834.0, -3943.0, 158), ("balilla cream", 2716.5, -3907.2, 192), ("millecento blue", 2869.5, -3868.0, 82), ("truck grey", 2727.3, -3822.3, 11.3), ("balilla black", 2845.0, -3853.9, 183.5)]
# Bicycles on the footpath beside the kerb, no two alike: where, how they face, whose, colour, how the front wheel has fallen, the lean and the stand.
CYCLES = [(2746.4 + MARKET_MOVE[0], -3857.5 + MARKET_MOVE[1], 14, False, "1b1c1d", 40, 0, "rear"), (2795.0, -3892.3, 192, True, "39463c", -39, 0, "rear"),
          (2819.0, -3889.3, 176, False, "3b3f44", 34, -8, "side"), (2720.0, -3900.1, 104, False, "1b1c1d", -40, 0, "rear")]
# Palms on the aerial: the ring in the square, the junction, the court of the south block, and by the market. Then how much of the trunk shows, in metres.
PALMS = [(2702.4, -3908.1, 5.0), (2879.8, -3841.3, 5.0), (2791.5, -3905.65, 4.4), (2735.93, -3859.64, 4.0)]


LAMP_1935 = (2743.3, -3942.0)   # the lamp in the photograph of the square with the crowd, by its line of sight and the row of piers
NO_LAMP = (2664, 2716)          # the stretch before the town hall, without lamps in the pictures of 1935 to 1937


def furnish(net, top, group, sights=(), walks=()):
    """Drums and rail along the quay, lamps, cars, cycles, a hedge and the palms. Returns where the lamps shine from."""
    stock = bpy.data.collections.new("Stock")   # never linked to the scene
    def held(objects):
        for o in objects:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            stock.objects.link(o)
        return objects
    line, side, _ = seafront()
    drum, lamp, first, tall, pipe = held(life.cippo()), held(life.lamp_quay()), held(life.lamp_quay(box=True)), held(life.lamp_street()), held(life.rail())
    shine, spots = [], []
    n = int((line.length - 2) / life.SPAN)
    from shapely.affinity import scale
    roots = [(scale(way, 1.15, 1.15), wide) for way, wide in jetties()]
    for k in range(n + 1):
        p, q = line.interpolate(1 + k * life.SPAN), line.interpolate(1.1 + k * life.SPAN)
        d = ((q.x - p.x) * 10, (q.y - p.y) * 10)
        spots.append((p.x + d[1] * side * RAIL, p.y - d[0] * side * RAIL))
    def bars(x, y):
        """Would a lamp post here stand across the middle of a picture?"""
        p = Vector((x, y))
        for views, reach, off in ((sights, 34, 9), (walks, 18, 6)):
            for a, b in views:
                u, w = p - Vector(a[:2]), Vector(b[:2]) - Vector(a[:2])
                if u.length < 1.0 or (a[2] < 18 and u.length < reach and w.length > 0.1 and u.length < w.length * 1.3 and u.angle(w) < radians(off if u.length > 6 else 22)):
                    return True
        return False
    # A lamp stands in the row in the place of a pier. The one opposite the cinema is in a photograph of 1935. In front of the town hall there was none, in two
    # photographs of 1935 to 1937. The others are set at every eighth pier from the first, which is inferred, and step aside where they would cut a picture in two.
    seen = min(range(n + 1), key=lambda k: hypot(spots[k][0] - LAMP_1935[0], spots[k][1] - LAMP_1935[1]))
    lit = {seen}
    for k in [*range(seen + 8, n, 8), *range(seen - 8, 0, -8)]:
        near = [j for j in (k, k + 1, k - 1, k + 2, k - 2) if 0 < j < n and not NO_LAMP[0] < spots[j][0] < NO_LAMP[1] and not bars(*spots[j])]
        lit |= set(near[:1])
    for k, (x, y) in enumerate(spots):
        a, b = spots[max(k - 1, 0)], spots[min(k + 1, n)]
        out = atan2(b[1] - a[1], b[0] - a[0])
        inland = out + (pi / 2 if side > 0 else -pi / 2)
        if k in lit:
            put(first if k == seen else lamp, group, x, y, QUAY, inland)
            shine.append((x + life.LAMP_OUT * cos(inland), y + life.LAMP_OUT * sin(inland), QUAY + life.lamp_glass()))
        else:
            put(drum, group, x, y, QUAY, out)
        if k < n and not any(way.buffer(wide / 2 + 0.8).intersects(LineString([(x, y), spots[k + 1]])) for way, wide in roots):
            u, w = spots[k + 1][0] - x, spots[k + 1][1] - y
            put(pipe, group, x, y, QUAY, atan2(w, u), size=((u * u + w * w) ** 0.5 / life.SPAN, 1, 1))
    for x, y, z, turn in net.spots():
        if not line.distance(Point(x, y)) < 15 and not bars(x, y):
            put(tall, group, x, y, z, turn)
            shine.append((x + life.LAMP_OUT * cos(turn), y + life.LAMP_OUT * sin(turn), z + life.lamp_glass(6.20)))
    made = life.cars({c[0] for c in CARS})
    for name, x, y, turn in CARS:
        stand(held(made[name]), group, x, y, radians(turn), top, *life.WHEELS[name.split()[0]])
    # The market has a walk of its own above the street, and what stands on it stands on that
    market = next((c for c in bpy.data.collections if c.name.startswith("16  ")), None)
    walk = tree_of([o for o in market.all_objects if o.type == "MESH"]) if market else None
    def foot(x, y):
        hit = walk.ray_cast(Vector((x, y, moves.MARKET[2][3] + 0.60)), Vector((0, 0, -1)))[0] if walk else None
        return max(top(x, y), hit.z) if hit else top(x, y)
    for x, y, turn, *how in CYCLES:
        stand(held(life.bicycle(*how)), group, x, y, radians(turn), foot, 0.55, -0.55, 0.0)
    # East of the market, across the street. Two photographs of about 1936, both solved, show the block there as a garden behind clipped hedges. By the air
    # photograph of 1940 three houses stand on its south and west sides, and both hedges are gone. The houses are given, and the hedge along the north,
    # where the picture of 1936 has it. That this one still stood in 1938 is inferred. In both pictures its west end is a rounder bush.
    way = [Vector(q) for q in ((2768.2, -3824.4), (2771.9, -3823.3), (2776.3, -3822.75), (2789.0, -3820.0))]
    for k, (a, b) in enumerate(zip(way, way[1:])):
        p = a - (b - a).normalized() * 0.45
        put(held(life.hedge((b - p).length + 0.45, 1.17, 0.95, seed=3 + 7 * k)), group, p.x, p.y, top(a.x, a.y), atan2(b.y - a.y, b.x - a.x))
    put(held(life.hedge(1.50, 1.36, 1.40, seed=61, bend=0.42)), group, 2766.8, -3824.9, top(2766.8, -3824.9), 0.29)
    # The tall tree with the round head stands in the same garden, opposite the east gate. The lines of sight of three photographs, two from the street and
    # one from the air, pass within a metre of this place. It is 9.3 m high there, with 5.4 m of bare stem.
    put(held([clipped.headed()]), group, 2766.1, -3847.4, top(2766.1, -3847.4), size=(0.886,) * 3)
    palms(top, group)
    print("FURNISHED", len(spots), "piers", len(shine), "lamps", len(lit), "of them on the quay", len(CARS), "cars", flush=True)
    return shine


def clear_of_market(court=None):
    """A test for fronds: which of these points would touch the market. For a palm in the court, court is the middle of the ring."""
    at, market = moves.PLACES["market"], next(c for c in bpy.data.collections if c.name.startswith("16  ")).all_objects
    centre = np.array([at[0][3], at[1][3]])   # of the ring, whose wall rises through the roof
    tree = tree_of([o for o in market if o.type == "MESH" and "canopy" in o.name and "Line" not in o.name])

    def outside(p):
        hit = (np.hypot(*(p[:, :2] - centre).T) < 14.45 * moves.RING) & (p[:, 2] < 8.5)
        for i in np.flatnonzero(~hit & (p[:, 2] < 6.2)):
            x, y = p[i, :2]
            hit[i] = any(tree.ray_cast(Vector((x + a, y + b, 6.6)), Vector((0, 0, -1)), 1.6)[0] for a, b in ((0, 0), (0.12, 0), (-0.12, 0), (0, 0.12), (0, -0.12)))
        return hit

    def inside(p):   # the opening in the roof was drawn twelve metres across, and the roof lies about three and a half to six metres up
        return (np.hypot(*(p[:, :2] - centre).T) > 5.75 * moves.RING) & (p[:, 2] < court[2] + 7.0)

    return inside if court is not None else outside


def weed(scene, spots=((2491.06, -3762.94), (2495.68, -3767.08), (2486.85, -3783.92)), near=0.6):
    """Take out the few sown plants that came up through a garden wall. Each sowing is the same every time, so their places are known."""
    n = 0
    for o in scene.objects:
        if o.type != "MESH" or o.instance_type != "FACES" or not len(o.data.polygons):
            continue
        me, m = o.data, o.matrix_world
        c = np.empty(len(me.polygons) * 3, np.float32)
        me.polygons.foreach_get("center", c)
        c = c.reshape(-1, 3) @ np.array(m)[:3, :3].T + np.array(m)[:3, 3]
        for x, y in spots:
            for i in np.flatnonzero(np.hypot(c[:, 0] - x, c[:, 1] - y) < near):
                for v in me.polygons[int(i)].vertices:
                    me.vertices[v].co.z -= 6
                n += 1
    print("WEEDED", n, flush=True)


def weed_floors(scene, sown=("Near weeds", "Near wild", "Wall foot", "Rough ground", "Thicket", "Meadow"), leave=("earth", "Hillside", "sea", "Hedges", "Street lamp")):
    """Take out the wild plants that come up through a floor, a step or a path. The open floor of a portico does not count as built when the
    ground is sown, so weeds stood in its tiles. Gardens, and beds of earth, are left as they are."""
    graph, real, lost = bpy.context.evaluated_depsgraph_get(), [], 0
    for o in scene.objects:
        if o.type == "MESH" and o.instance_type != "FACES" and not (o.parent and o.parent.instance_type == "FACES") and not o.hide_render and len(o.data.polygons):
            b = np.array([o.matrix_world @ Vector(c) for c in o.bound_box])
            if (b.max(0) - b.min(0))[:2].max() < 400 and not any(w in o.name for w in leave):
                real.append((o, b.min(0), b.max(0)))
    for bed in [o for o in scene.objects if o.type == "MESH" and o.instance_type == "FACES" and o.name.startswith(sown) and len(o.data.polygons)]:
        me, m = bed.data, np.array(bed.matrix_world)
        c, area = np.empty(len(me.polygons) * 3, np.float32), np.empty(len(me.polygons), np.float32)
        me.polygons.foreach_get("center", c)
        me.polygons.foreach_get("area", area)
        c = c.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        tall = np.minimum(np.sqrt(area) * max([v[2] for q in bed.children for v in q.bound_box] or [0]), 1.5)
        gone = set()
        for o, lo, hi in real:
            near = np.flatnonzero((c[:, :2] > lo[:2]).all(1) & (c[:, :2] < hi[:2]).all(1) & (c[:, 2] + 0.05 < hi[2]) & (c[:, 2] + tall > lo[2]))
            if not len(near):
                continue
            solid, back = o.evaluated_get(graph) if o.modifiers else o, o.matrix_world.inverted()
            down = (back.to_3x3() @ Vector((0, 0, -1))).normalized()
            for i in near:
                hit, at, face, _ = solid.ray_cast(back @ Vector((c[i, 0], c[i, 1], c[i, 2] + tall[i])), down)
                if hit and (o.matrix_world @ at).z > c[i, 2] + 0.04 and (o.matrix_world.to_3x3() @ face).normalized().z > 0.7:
                    gone.add(int(i))
        for i in gone:
            for v in me.polygons[i].vertices:
                me.vertices[v].co.z -= 6
        lost += len(gone)
    print("WEEDED FLOORS", lost, flush=True)


def palms(top, group):
    """Four palms in the streets, and two in the market's court. Those two are a guess: the air picture of 1940 can't see below 6 m there, and shows nothing above it."""
    old = [o for o in bpy.data.objects if o.name.startswith("16 • Phoenix")]
    feet = []
    for tag, tall, size in ((".003", 3.6, 0.72), (".004", 4.3, 0.80)):
        v = [o.matrix_world @ Vector(c) for o in old if o.name.endswith(tag) and "Trunk" in o.name for c in o.bound_box]
        if v:
            feet.append((sum(p.x for p in v) / len(v), sum(p.y for p in v) / len(v), min(p.z for p in v), tall, size, True))
    for o in old:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    for i, (x, y, z, tall, size, court) in enumerate(feet + [(x, y, top(x, y), shown, 1.0, False) for x, y, shown in PALMS]):
        test = clear_of_market((x, y, z) if court else None)
        near = court or np.hypot(x - moves.PLACES["market"][0][3], y - moves.PLACES["market"][1][3]) < 40
        o = palm.make(tall, 11 + i, size, (lambda p, d=np.array([x, y, z]), t=test: t(p + d)) if near else None, f"Palm {i + 1}" + (" of the court" if court else ""))
        o.location = (x, y, z)
        group.objects.link(o)
        if not court:
            # The one by the market's south gate grew out of the walk: on three photographs of the 1930s its steps run straight past the foot, without a ring of stones
            walk = np.hypot(x - moves.PLACES["market"][0][3], y - moves.PLACES["market"][1][3]) < 40
            tree_ring(x, y, top, group, 0.50 if walk else 0.40 + 0.30 * size, 11 + i, stones=not walk)


def tree_ring(x, y, top, group, r, seed, stones=True):
    """The foot of a palm in a paved street: a round of raked earth inside a ring of kerb stones, each following the fall of the road.
    Every photograph of a street palm here is cut off above its foot, so the ring is taken from the bed in the market's court."""
    dice, o = random.Random(seed), Body(f"Palm ring {seed}", group, 0.006)
    n, wide, steps = 11, 0.12, 5
    low = lambda a, q: top(x + q * cos(a), y + q * sin(a))
    for k in range(n if stones else 0):
        a0, a1 = 2 * pi * k / n + 0.0075 / r, 2 * pi * (k + 1) / n - 0.0075 / r            # a joint of a centimetre and a half
        up, tilt = 0.052 + dice.uniform(-0.004, 0.004), dice.uniform(-0.003, 0.003)
        rows = []
        for j in range(steps + 1):
            a = a0 + (a1 - a0) * j / steps
            g0, g1 = low(a, r), low(a, r + wide)
            rows.append([(x + q * cos(a), y + q * sin(a), h) for q, h in ((r, g0 - 0.10), (r, g0 + up + tilt), (r + wide, g1 + up - tilt), (r + wide, g1 - 0.05))])
        for u, v in zip(rows, rows[1:]):
            for i in range(3):
                o.face([u[i], v[i], v[i + 1], u[i + 1]][::-1], "kerb")
        for end, turned in ((rows[0], True), (rows[-1], False)):
            o.face(end[::-1] if turned else end, "kerb")
    made = o.make({"kerb": bpy.data.materials.get("Court kerb") or M.plaster("Court kerb", "b9b09e")}) if stones else None
    # The earth: a shallow mound, lumpy, that runs a finger under the stones.
    k, rings, m = life.Kit(), 9, 44
    lump = [[dice.uniform(-0.009, 0.009) for _ in range(m)] for _ in range(rings + 1)]
    rows = []
    for i in range(rings + 1):
        q = (r + 0.01) * i / rings
        rows.append([(x + q * cos(2 * pi * j / m), y + q * sin(2 * pi * j / m), low(2 * pi * j / m, max(q, 0.45 * r)) + 0.055 - 0.050 * (i / rings) ** 2 + (lump[i][j] if i else 0)) for j in range(m)])
    k.grid(rows, bpy.data.materials.get("Market soil") or M.ground("Market soil", "6f5a43", "4f3f2f"), round=True, flip=True)
    e = k.object(f"Palm earth {seed}", 40)
    group.objects.link(e)
    return made


# In front of the town, stones lie at the foot of the wall in under a metre of water, so nothing ties up alongside. On the aerial print one
# boat lies at the first jetty, two off the end of the second and one bow in at the landing: sort, place, heading in degrees, then where the
# line is made fast. On both sides of the stones the wall drops sheer to the water for boats to dock: sort, metres along the front, which way the bow
# points. Then boats at anchor. The print does not reach those; their places are chosen here.
DECKED = QUAY - 0.13                           # a line made fast on a jetty
MOORED = [("sakoleva", 2751.5, -3955.6, 92, (2749.4, -3948.6, DECKED)), ("skiff", 2776.7, -3957.6, 84, (2776.6, -3953.8, DECKED)), ("varka", 2775.9, -3964.4, 97, (2776.3, -3953.8, DECKED)),
         ("skiff", 2701.6, -3947.8, 92, (2700.2, -3940.0, QUAY + 0.03))]
ALONGSIDE = [("caique", 8, 1), ("varka", 17.5, -1), ("blue", 25.5, 1), ("ochre", 224, 1), ("varka", 233, -1), ("caique", 262, 1), ("skiff", 272, -1), ("caique", 297, 1), ("varka", 309, 1), ("blue", 317, -1), ("skiff", 324.5, 1), ("caique", 336, -1), ("ochre", 347, 1), ("varka", 353, -1),
             ("sakoleva", 372, -1), ("blue", 384, 1), ("skiff", 390, 1)]
ANCHORED = [("caique", 2877.0, -4012.0, 143), ("varka", 2851.5, -3996.0, 126), ("sakoleva", 2872.0, -4070.0, 17), ("skiff", 2904.0, -4049.0, 166), ("varka", 2749.0, -4098.0, 23), ("caique", 2724.0, -4052.0, 195),
            ("blue", 2768.0, -4030.0, 160), ("ochre", 2633.0, -3976.0, 28), ("caique", 2652.0, -3984.0, 12), ("blue", 2716.0, -3985.0, 21), ("varka", 2596.0, -3992.0, 34), ("ochre", 2808.0, -3986.0, 9), ("varka", 2829.0, -3981.0, 151), ("blue", 2889.0, -4031.0, 20)]


NAVAL_BOATS = [("skiff", 60, 1), ("varka", 92, -1), ("caique", 216, 1), ("sakoleva", 392, 1), ("varka", 408, -1), ("skiff", 474, 1), ("caique", 497, 1), ("ochre", 509, -1), ("varka", 560, 1)]


def over_edge(line, side, tie, back, lip):
    """A line ashore bends over the edge of the coping. Two points on the wall's own normal: where it is made fast, and where it crosses the edge."""
    s = line.project(tie)
    p, q = line.interpolate(s - 0.25), line.interpolate(s + 0.25)
    u = Vector((q.x - p.x, q.y - p.y)).normalized()
    out = Vector((u.y, -u.x)) * side
    return tuple((tie.x + out.x * d, tie.y + out.y * d) for d in (back, lip))


def harbour(group):
    """The boats at the jetties, at the landing and along the sheer wall, and those lying to their anchors in the bay."""
    line, side, _ = seafront()
    sizes, places = {n: (long, wide) for n, long, wide, *_ in boats.SORTS}, [(sort, x, y, radians(way), *tie) for sort, x, y, way, *tie in MOORED + ANCHORED]
    for sort, s, way in ALONGSIDE:
        if s > line.length - 5:
            continue
        p, q = line.interpolate(s), line.interpolate(s + 0.5)
        along = Vector((q.x - p.x, q.y - p.y)).normalized()
        out = Vector((along.y, -along.x)) * side
        long, wide = sizes[sort]
        x, y = Vector((p.x, p.y)) + out * (0.68 + wide / 2 + 0.55)
        tie = line.interpolate(s + way * (long / 2 + 2.6))
        ring, lip = over_edge(line, side, tie, 0.30, 0.692)
        places.append((sort, x, y, atan2(along.y * way, along.x * way) + 0.04 * side * way, (*ring, QUAY + 0.05), (*lip, QUAY + 0.034), "ring"))
    line, side, *_ = naval_front()
    for sort, s, way in NAVAL_BOATS:
        p, q = line.interpolate(s), line.interpolate(s + 0.5)
        along = Vector((q.x - p.x, q.y - p.y)).normalized()
        out = Vector((along.y, -along.x)) * side
        long, wide = sizes[sort]
        x, y = Vector((p.x, p.y)) + out * (0.66 + wide / 2 + 0.55)
        ahead = s + way * (long / 2 + 1.5)
        tie = line.interpolate(bollard(round((ahead + 5.0) / BOLLARDS - 0.5 + 0.35 * way)))
        post, lip = over_edge(line, side, tie, -0.55, 0.672)
        places.append((sort, x, y, atan2(along.y * way, along.x * way) + 0.04 * side * way, (*post, QUAY + 0.24), (*lip, QUAY + 0.034)))
    print("BOATS", boats.fleet(places, SEA, group), flush=True)


# Rooms and lamps that are lit after sunset: place, watts, size. Points are on each building's sheet.
LIGHTS = dict(
    school=[(14.0, 3.6, 3.5, 260, 0.12), (20.5, 3.6, 3.5, 260, 0.12), (51.0, 8.0, 5.2, 160, 0.15)],
    cinema=[(-7.0, 33.4, 4.2, 1900, 0.2), (-10.8, 33.0, 4.2, 1500, 0.2), (-7.9, 37.6, 4.6, 700, 0.2), (2.1, 30.0, 3.4, 130, 0.15), (2.0, 20.0, 3.4, 130, 0.15)],
    hotel=[(39.5, 2.4, 8.7, 320, 0.2), (33.0, -3.2, 3.3, 300, 0.2), (21.0, -4.0, 3.3, 420, 0.2), (39.6, 2.6, 3.2, 180, 0.15), (28.0, 3.0, 3.1, 120, 0.15), (17.0, 3.0, 3.1, 120, 0.15), (40.0, -11.0, 7.6, 160, 0.12), (24.0, -3.0, 7.4, 150, 0.12)],
    townhall=[(36.6, 26.0, 3.3, 260, 0.2), (31.0, 25.5, 7.6, 220, 0.2)],
    market=[(-21.1, -9.6, 3.4, 420, 0.12), (-15.0, -11.8, 3.4, 380, 0.12), (-18.0, -5.1, 13.1, 900, 0.12)],
)


def shine(name, x, y, z, watts, size, group):
    o = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT"))
    o.data.color, o.data.energy, o.data.shadow_soft_size = (1.0, 0.70, 0.40), 0.0, size
    o.location, o["glow"] = (x, y, z), float(watts)
    group.objects.link(o)


SCREEN = 5.40, 3.94


def gate(lamp, wide, high):
    """The film gate: the beam is the shape of the picture, not of the lens."""
    lamp.data.use_nodes = True
    n, l = lamp.data.node_tree.nodes, lamp.data.node_tree.links
    light = next(x for x in n if x.type == "EMISSION")
    at, part = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ")
    l.new(at.outputs["Normal"], part.inputs[0])
    last = None
    for axis, edge in (("X", wide), ("Y", high)):
        ratio, size, inside = (n.new("ShaderNodeMath") for _ in range(3))
        ratio.operation, size.operation, inside.operation = "DIVIDE", "ABSOLUTE", "LESS_THAN"
        l.new(part.outputs[axis], ratio.inputs[0])
        l.new(part.outputs["Z"], ratio.inputs[1])
        l.new(ratio.outputs[0], size.inputs[0])
        l.new(size.outputs[0], inside.inputs[0])
        inside.inputs[1].default_value = edge
        if last:
            both = n.new("ShaderNodeMath")
            both.operation = "MULTIPLY"
            l.new(last.outputs[0], both.inputs[0])
            l.new(inside.outputs[0], both.inputs[1])
            last = both
        else:
            last = inside
    l.new(last.outputs[0], light.inputs["Strength"])


def evening(sites, group, posts):
    """Everything that is switched on after sunset. shoot.py decides how brightly."""
    for x, y, z in posts:
        # A little larger than the glass, so that the glass does not shade it.
        shine("Street lamp", x, y, z, 210 if z < 8 else 320, life.GLASS + 0.04, group)
    globe = next(m for m in bpy.data.materials if m.name.startswith("Life • Opal globe"))
    globe["glow"] = 9.0
    next(n for n in globe.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Color"].default_value = (1.0, 0.74, 0.45, 1)
    # The lamps inside the other buildings shine like the one on the quay, only less.
    for m in bpy.data.materials:
        if "opal glass" in m.name.lower() and "glow" not in m:
            m["glow"] = 5.0
            next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Color"].default_value = (1.0, 0.76, 0.48, 1)
    for key, rows in LIGHTS.items():
        m = moves.MARKET if key == "market" else (sites.get(key) or {}).get("matrix")          # the market itself, not the sheet of its cameras
        if m:
            for x, y, z, watts, size in rows:
                p = Matrix(m) @ Vector(survey.true(key, (x, y, z)))
                shine(f"Room {key}", p.x, p.y, p.z, watts, size, group)
    # The beam in the cinema, from the projection window above the balcony to the screen.
    if "cinema" in sites:
        m = Matrix(sites["cinema"]["matrix"])
        a, b = (m @ Vector(survey.true("cinema", q)) for q in ((-7.59, 29.25, 8.55), (-7.94, 7.70, 4.02)))
        o = bpy.data.objects.new("Projector", bpy.data.lights.new("Projector", "SPOT"))
        o.location, o.rotation_euler = a, (b - a).to_track_quat("-Z", "Y").to_euler()
        o.data.spot_size, o.data.spot_blend, o.data.shadow_soft_size, o.data.color, o["glow"] = radians(17), 0.05, 0.03, (0.93, 0.97, 1.0), 9000.0
        gate(o, SCREEN[0] * 0.93 / 2 / (b - a).length, SCREEN[1] * 0.93 / 2 / (b - a).length)
        beam = bpy.data.collections.new("Projector")
        beam["only"] = "film-16"
        bpy.context.scene.collection.children.link(beam)
        beam.objects.link(o)
    camp()


def camp(count=30):
    """One row of small white lights at Lepida, for the last hour of the film, standing wherever the bay camera can see the shore."""
    group = bpy.data.collections.get("Lights across the bay") or bpy.data.collections.new("Lights across the bay")
    group["only"] = "film-37"
    if group.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(group)
    for o in list(group.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    t = M.Tree("White lamp")
    s = t.shader((0.8, 0.8, 0.8, 1), 0.5)
    s.inputs["Emission Color"].default_value, s.inputs["Emission Strength"].default_value = (0.92, 0.97, 1.0, 1), 25.0
    b, rnd, made = Body("Lights across the bay", group, 0), random.Random(5), 0
    land = tree_of([o for n in ("04 Terrain display", "03 Southern terrain", "02 Shoreline") for o in bpy.data.collections[n].all_objects])
    eye = Vector(moves.BAY[0][1])
    for k in range(count):
        w = radians(158.0 + 0.32 * k + rnd.uniform(-0.05, 0.05))
        for rise in (0.0052, 0.0060, 0.0070, 0.0085, 0.0100):
            way = Vector((sin(w), cos(w), rise + rnd.uniform(-0.0002, 0.0002))).normalized()
            hit, _, _, far = land.ray_cast(eye + way * 30, way)
            if hit and far > 700:
                p, z = hit - way * 2.0, hit.z + 1.2
                b.turned(p.x, p.y, [(0, z - 0.42)] + [(0.42 * sin(pi * i / 6), z - 0.42 * cos(pi * i / 6)) for i in range(1, 6)] + [(0, z + 0.42)], "white", 8)
                made += 1
                break
    b.make(dict(white=t.mat))
    print("LIGHTS ACROSS THE BAY", made, flush=True)


# Planting -------------------------------------------------------------------

PLANTS = dict(
    young=("tree_small_02", r"^tree_small_02_LOD1$"),      # the file holds loose leaves as well, which once stood in the streets as trees
    bush=("shrub_02", r"_LOD1$"),
    grass=("grass_medium_02", r"_[a-e]$"), stem=("shrub_03", r"_LOD2$"), broad=("shrub_04", r"_LOD2$"), dock=("weed_plant_02", r"_LOD1$"),
    dandelion=("dandelion_01", r"_LOD1$"), nettle=("nettle_plant", r"_LOD1$"), flower=("flower_heliophila", r"(small|medium)_LOD3$"),
    stone=("namaqualand_stones_01", r"_LOD3$"), rock=("namaqualand_rocks_01", r"_LOD3$"), boulder=("namaqualand_boulders_01", r"_LOD3$"),
    twig=("dry_branches_medium_01", r"_[a-c]$"))


@cache
def plants():
    """Load Poly Haven plants and stones (CC0)."""
    out = {}
    for key, (name, want) in PLANTS.items():
        with bpy.data.libraries.load(str(ASSETS / name / f"{name}.blend")) as (src, dst):
            dst.objects = [o for o in src.objects if re.search(want, o)]
        out[key] = [o for o in dst.objects if o and o.type == "MESH"]
        if key in ("stone", "rock", "boulder"):
            for m in {s.material for o in out[key] for s in o.material_slots if s.material}:
                limestone(m, *((0.90, (1.0, 0.885, 0.70)) if key == "stone" else (0.60, (1.0, 0.95, 0.84))))      # small stones are pale and take the colour of the soil
        for o in out[key]:
            o["tall"] = max(v.co.z for v in o.data.vertices) * o.scale.z if o.data.vertices else 1
    out["gum"] = gum.make(4)
    out["sapling"] = gum.young(4)
    out["olive"] = olive.make(3)
    out["clipped"] = clipped.make(6)
    import villas
    out["geranium"] = villas.geraniums(5)
    out["young"] += [kin(out["young"][0], k, *v) for k, v in enumerate(((True, 1.10, 0.92), (False, 0.90, 1.08), (True, 0.98, 1.05)), 1)]
    out["lentisk"] = mastic.make(5)                                    # leaf by leaf; the scanned shrub it replaces stood on bare stems
    # The cushions of the open hills too are made here. The scans that stood for them, two shrubs of southern Africa, were twice as dark.
    out["heath"], out["spurge"] = phrygana.heath(6), phrygana.spurge(4)
    return out


def kin(o, k, mirror, tall, wide):
    """Another tree from the same scan: its mirror image, or a taller or a broader one."""
    m = Matrix.Diagonal((-wide if mirror else wide, wide, tall, 1))
    me = o.data.copy()
    me.transform(m)
    if mirror:
        me.flip_normals()
    q = bpy.data.objects.new(f"{o.name} {k}", me)
    q["tall"] = o["tall"] * tall
    return q


def limestone(m, light=0.60, warm=(1.0, 0.95, 0.84)):
    """The scanned stones are red desert quartz. Leros is grey limestone, warmer where the soil has stained it."""
    n, l = m.node_tree.nodes, m.node_tree.links
    for b in [x for x in n if x.type == "BSDF_PRINCIPLED"]:
        into = b.inputs["Base Color"]
        if into.is_linked:
            grey, tint = n.new("ShaderNodeHueSaturation"), n.new("ShaderNodeMix")
            grey.inputs["Saturation"].default_value, grey.inputs["Value"].default_value = 0.05, light
            tint.data_type, tint.blend_type = "RGBA", "MULTIPLY"
            tint.inputs[0].default_value, tint.inputs[7].default_value = 1, (*warm, 1)
            l.new(into.links[0].from_socket, grey.inputs["Color"])
            l.new(grey.outputs[0], tint.inputs[6])
            l.new(tint.outputs[2], into)


def sow(name, plant, places, group):
    """Repeat a plant at (x, y, z, turn, scale, lean) with a mesh of small faces."""
    if not places:
        return
    v, f = [], []
    for x, y, z, w, k, *lean in places:
        n = len(v)
        m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(lean[0] if lean else 0, 4, (cos(3 * w), sin(3 * w), 0)) @ Matrix.Rotation(w, 4, "Z")
        for a in (0.25, 0.75, 1.25, 1.75):
            v.append(tuple(m @ Vector((k * cos(a * pi) / 2 ** 0.5, k * sin(a * pi) / 2 ** 0.5, 0))))
        f.append((n, n + 1, n + 2, n + 3))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(v, [], f)
    o = bpy.data.objects.new(name, mesh)
    group.objects.link(o)
    o.instance_type, o.use_instance_faces_scale = "FACES", True
    o.show_instancer_for_render = o.show_instancer_for_viewport = False
    c = bpy.data.objects.new(plant.name + " • " + name, plant.data)
    group.objects.link(c)
    c.parent = o


class Garden:
    def __init__(self, field, hills, group, sight, eyes):
        self.f, self.hills, self.group, self.sight, self.eyes = field, hills, group, sight, eyes
        self.p, self.rnd = plants(), random.Random(1938)
        self.view = prep(unary_union(sight))
        self.busy = field.kind["built"] | field.kind["road"] | field.kind["walk"]

    def height(self, x, y):
        z = self.f.at(x, y)
        if z is None:
            hit = self.hills.ray_cast(Vector((x, y, 900)), Vector((0, 0, -1)))[0]
            z = hit.z if hit else -1
        return z

    def spread(self, name, key, count, where, size, lean=0.0, sink=0.03, low=1.0, high=260):
        """Scatter one kind of plant. where() gives a trial point, or None."""
        r, kinds = self.rnd, self.p[key]
        out = [[] for _ in kinds]
        tall = key in ("spurge", "heath", "bush", "stem", "broad", "lentisk")
        for _ in range(count):
            q = where()
            if not q or tall and r.random() < 0.85 and self.view.contains(Point(q)):
                continue
            if key in ("bush", "heath", "broad") and any((q[0] - x) ** 2 + (q[1] - y) ** 2 < d * d for x, y, d in STANDS):
                continue
            z = self.height(*q)
            if low < z < high:
                k = r.uniform(*size)
                out[r.randrange(len(kinds))].append((*q, z - sink * k, r.uniform(0, 2 * pi), k, r.gauss(0, lean)))
        for plant, places in zip(kinds, out):
            sow(f"{name} {plant.name[-6:]}", plant, places, self.group)
        return sum(map(len, out))

    def cells(self, mask):
        """Pick points at random within a mask of grid cells."""
        j, i = np.nonzero(mask)
        r = self.rnd
        if not len(i):
            return lambda: None

        def pick():
            n = r.randrange(len(i))
            return X0 + STEP * (i[n] + r.uniform(-0.5, 0.5)), Y0 + STEP * (j[n] + r.uniform(-0.5, 0.5))
        return pick

    def slopes(self, near, far, centre=(2650, -3850)):
        """Points on open hillside, thinning with distance and gathering in drifts."""
        r = self.rnd
        drift = lambda x, y: 0.5 + 0.5 * sin(x / 41 + 1.3 * sin(y / 57)) * cos(y / 37 + sin(x / 90))

        def pick():
            d, w = near + (far - near) * r.random() ** 1.25, r.uniform(0, 2 * pi)
            x, y = centre[0] + d * cos(w), centre[1] + d * sin(w)
            c = self.f.cell(x, y)
            if c and (self.busy[c] or self.f.kind["plot"][c] or not self.f.dry[c]):
                return None
            return (x, y) if r.random() < 0.15 + 0.85 * drift(x, y) ** 1.5 else None
        return pick

    def trees(self, name, key, spots, size, gap):
        """Trees at chosen spots, kept out of the main views and apart from each other."""
        r, out = self.rnd, []
        for x, y in spots:
            c = self.f.cell(x, y)
            if c is None or self.f.kind["road"][c] or self.clear[c] or any((x - a) ** 2 + (y - b) ** 2 < gap ** 2 for a, b, *_ in out):
                continue
            if any(s.contains(Point(x, y)) for s in self.sight):
                continue
            low = min(self.height(x + a, y + b) for a, b in ((0, 0), (0.25, 0), (-0.25, 0), (0, 0.25), (0, -0.25)))      # the foot is covered on the lower side too
            out.append((x, y, low - 0.03, r.uniform(0, 6.28), r.uniform(*size), r.gauss(0, 0.03)))
        for k, plant in enumerate(self.p[key]):
            sow(f"{name} {k}", plant, out[k::len(self.p[key])], self.group)
        return len(out)


GROVE = (2891.0, -3936.0)   # behind the shore, on open ground between the Balilla house and the school


STANDS = [(2904.0, -3931.0, 8.0)]    # a camera stands low in the grove: no shrub in its face


def plant_town(garden):
    f, g = garden.f, garden
    built, road, plot, walk = (f.kind[k] for k in ("built", "road", "plot", "walk"))
    g.clear = grow(built, 3)
    open_ground = f.dry & ~g.busy & ~plot & ~grow(built, 1)
    r = g.rnd
    count = {}
    verge = grow(road | walk, 3) & ~grow(road | walk, 1) & open_ground
    pick = g.cells(verge)
    count["street trees"] = g.trees("Street trees", "young", [q for q in (pick() for _ in range(5000)) if q], (0.75, 1.15), 21)
    # Eucalyptus was planted to drain the marsh: a grove behind the shore, and young trees along the avenues.
    grove, firm = [], grow(built, 2) | grow(road | walk, 1)
    for k in range(56):
        x, y = GROVE[0] + 5.0 * (k % 8) + r.uniform(-1.3, 1.3), GROVE[1] + 5.0 * (k // 8) + r.uniform(-1.3, 1.3)
        c = f.cell(x, y)
        if c and not firm[c]:
            grove.append((x, y, g.height(x, y) - 0.03, r.uniform(0, 6.28), r.uniform(0.85, 1.25), r.gauss(0, 0.03)))
    for k, plant in enumerate(g.p["gum"]):
        sow(f"Grove {k}", plant, grove[k::4], g.group)
    count["grove"] = len(grove)
    pick = g.cells(verge)
    count["gums"] = g.trees("Avenue gums", "sapling", [q for q in (pick() for _ in range(4000)) if q], (0.80, 1.15), 11)
    pick = g.cells(open_ground & ~grow(road, 4))
    count["olives"] = g.trees("Olives", "olive", [q for q in (pick() for _ in range(110)) if q], (0.8, 1.35), 11)
    # Growth at the foot of walls and along kerbs, where nobody sweeps.
    foot = grow(built, 2) & ~grow(built, 1) & f.dry & ~road & ~walk
    for key, n, size in (("grass", 900, (0.5, 1.1)), ("dock", 260, (0.7, 1.4)), ("dandelion", 300, (0.6, 1.2)), ("nettle", 160, (0.6, 1.2)), ("stone", 500, (0.2, 0.7))):
        count["foot " + key] = g.spread("Wall foot", key, n, g.cells(foot), size, 0.12)
    rough, swept = open_ground, open_ground & ~grow(built, 7)     # nobody lets bushes stand against new walls and doors
    for key, n, size in (("grass", 16000, (0.6, 1.5)), ("stem", 4000, (0.7, 1.4)), ("broad", 2500, (0.7, 1.5)), ("flower", 1600, (0.6, 1.2)), ("dandelion", 2600, (0.6, 1.2)),
                         ("dock", 1500, (0.7, 1.5)), ("spurge", 3500, (0.4, 0.95)), ("heath", 5200, (0.6, 1.4)), ("bush", 2600, (0.4, 1.1)), ("stone", 14000, (0.3, 1.3)),
                         ("rock", 1500, (0.6, 1.8)), ("twig", 160, (0.4, 0.9))):
        count["rough " + key] = g.spread("Rough ground", key, n, g.cells(swept if key in ("stem", "broad", "heath", "bush", "rock", "twig", "spurge") else rough), size, 0.10)
    # Where the town's own ground rises it is grazed hill like the rest: thorn and thyme close together, sown by the square metre.
    dy, dx = np.gradient(f.z, STEP)
    slope = swept & (np.hypot(dx, dy) > 0.10) & (f.z > 4)
    for key, n, size in (("heath", 0.42, (0.6, 1.35)), ("spurge", 0.035, (0.5, 1.0)), ("stone", 0.30, (0.4, 1.5)), ("lentisk", 0.002, (0.25, 0.5))):
        count["slope " + key] = g.spread("Rough ground slope", key, int(min(150000, n * slope.sum() * STEP ** 2)), g.cells(slope), size, 0.10)
    # Scrub closes up into thickets away from the kerbs, and a few clumps of trees stand in the empty blocks.
    away = swept & ~grow(road | walk, 5)
    pick, wave = g.cells(away), lambda x, y: 0.5 + 0.5 * sin(x / 9.1 + 1.7 * sin(y / 13.0)) * cos(y / 8.3 + sin(x / 21.0))

    def thicket():
        q = pick()
        return q if q and r.random() < wave(*q) ** 3 else None
    for key, n, size in (("bush", 26000, (0.7, 1.7)), ("lentisk", 6000, (0.30, 0.75)), ("heath", 14000, (0.8, 1.5)), ("stem", 9000, (0.8, 1.5))):
        count["thicket " + key] = g.spread("Thicket", key, n, thicket, size, 0.10)
    spots = []
    for _ in range(46):
        q = pick()
        for k in range(r.randrange(4, 13) if q else 0):
            spots.append((q[0] + r.gauss(0, 6.5), q[1] + r.gauss(0, 6.5)))
    spots = [q for q in spots if (c := f.cell(*q)) and open_ground[c]]
    count["clumps"] = g.trees("Clump gums", "gum", spots[::2], (0.7, 1.2), 3.2) + g.trees("Clump olives", "olive", spots[1::6], (0.8, 1.35), 4.0)
    count["litter"] = g.spread("Forecourt stones", "stone", 9000, g.cells(plot & ~built & ~walk & ~road), (0.05, 0.22), 0.3)
    # The ground a viewer stands on needs every stone and blade.
    near = np.zeros_like(built)
    for x, y in g.eyes:
        near |= f.cells(Point(x, y).buffer(34, 12))
    bare = near & plot & ~walk & ~built & ~road
    size = near.sum() * STEP ** 2
    count["near pebbles"] = g.spread("Near pebbles", "stone", int(min(260000, 7 * bare.sum() * STEP ** 2)), g.cells(bare), (0.025, 0.10), 0.4, sink=0.02)
    tufts = bare & (f.moss > 0.80)
    for key, n, s in (("grass", 5, (0.18, 0.62)), ("dandelion", 1.2, (0.35, 0.8)), ("dock", 0.7, (0.4, 0.8)), ("flower", 0.5, (0.5, 0.9))):
        count["near weeds " + key] = g.spread("Near weeds", key, int(min(160000, n * tufts.sum() * STEP ** 2)), g.cells(tufts), s, 0.1)
    wild = near & open_ground
    for key, n, s in (("stem", 0.16, (0.6, 1.2)), ("stone", 2.2, (0.05, 0.5)), ("heath", 0.08, (0.6, 1.2)), ("grass", 0.9, (0.25, 0.9)), ("dock", 0.12, (0.5, 1.0))):
        count["near wild " + key] = g.spread("Near wild", key, int(min(320000, n * wild.sum() * STEP ** 2)), g.cells(wild), s, 0.12)
    # Bare open ground close by: a crust of small stones, dead stalks and starved weeds. Without them a bank looks like a dune.
    beside = np.zeros_like(built)
    for x, y in g.eyes:
        beside |= f.cells(Point(x, y).buffer(20, 12))
    gx, gy = np.meshgrid(f.x, f.y)
    poor = beside & open_ground & (fallow(gx, gy) > -0.08)
    for key, n, s in (("stone", 11, (0.08, 0.34)), ("stone", 1.5, (0.4, 1.5)), ("rock", 0.05, (0.5, 1.7)), ("grass", 2.2, (0.14, 0.42)), ("dandelion", 0.7, (0.25, 0.7)), ("dock", 0.18, (0.3, 0.6)), ("heath", 0.10, (0.3, 0.8)), ("twig", 0.05, (0.2, 0.5))):
        count[f"poor {key} {n}"] = g.spread("Poor ground", key, int(min(300000, n * poor.sum() * STEP ** 2)), g.cells(poor), s, 0.25 if key in ("stone", "rock") else 0.12, sink=0.02)       # the scans of stones are 8 to 15 cm across
    for key, n, near, far, size in (("lentisk", 13000, 250, 1500, (0.30, 0.85)), ("spurge", 22000, 220, 900, (0.6, 1.4)), ("bush", 12000, 220, 1700, (0.6, 1.4)),
                                    ("heath", 150000, 220, 1300, (0.6, 1.5)), ("boulder", 14000, 250, 1300, (1.2, 4.5)), ("rock", 12000, 220, 900, (1.0, 4.0))):
        count["hill " + key] = g.spread("Hills", key, n, g.slopes(near, far), size, 0.10, sink=0.08, low=1.6)
    print("PLANTED", count, flush=True)


def plant_court(g):
    """The round bed in the middle of the market's court: four quarters of lawn inside one kerb each, the paths of the drawing between them,
    and low leaf round the feet of the two palms. The market file had loose stones for a kerb, bare gravel, and five clumps of folded cards."""
    for o in [o for o in bpy.data.objects if "broadleaf understory" in o.name or "planting bed" in o.name]:
        bpy.data.objects.remove(o, do_unlink=True)
    old = next((o for o in bpy.data.objects if "four paths and stone edging" in o.name), None)
    if not old:
        print("COURT missing", flush=True)
        return
    stones = {i for i, s in enumerate(old.material_slots) if s.material and "imestone" in s.material.name}
    b = bmesh.new()
    b.from_mesh(old.data)
    gone = [f for f in b.faces if f.material_index in stones]
    bmesh.ops.delete(b, geom=gone, context="FACES")
    b.to_mesh(old.data)
    b.free()
    k, place = moves.RING, Matrix(moves.MARKET)
    way, rim = 0.47 * k, 5.36 * k                       # half a path, and the outside of the bed
    o, beds = Body("Court • beds", g.group, 0.006), []
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        quarter = Point(0, 0).buffer(rim, 64).intersection(box(min(sx * way, sx * 9), min(sy * way, sy * 9), max(sx * way, sx * 9), max(sy * way, sy * 9)))
        bed = quarter.buffer(-0.30).buffer(0.30, 12)
        inner = bed.buffer(-0.11)
        path = Route.poly(list(bed.exterior.coords)[:-1] if bed.exterior.is_ccw else list(bed.exterior.coords)[:0:-1], closed=True)
        # A cast kerb eleven centimetres wide and as high, its upper edges rounded.
        o.profile(path, [(0, 0.0), (0, 0.095), (-0.012, 0.11), (-0.098, 0.11), (-0.11, 0.095), (-0.11, 0.0)], "kerb", step=0.4)
        o.slab(inner, 0.0, 0.065, "soil")
        beds.append(inner)
    made = o.make({"kerb": M.plaster("Court kerb", "b9b09e"), "soil": bpy.data.materials.get("Market soil") or M.ground("Market soil", "6f5a43", "4f3f2f")})
    for q in made if isinstance(made, (list, tuple)) else [made]:
        if q:
            q.matrix_world = place @ q.matrix_world
    out = lambda x, y, z=0.06: place @ Vector((x, y, z))
    lawn, r, feet = turf.lawn(), g.rnd, []
    for q in bpy.data.objects:
        if q.name.startswith("16 • Phoenix") and "Trunk" in q.name and q.name.endswith((".003", ".004")):
            c = place.inverted() @ (sum((q.matrix_world @ Vector(v) for v in q.bound_box), Vector()) / 8)
            feet.append((c.x, c.y))
    put, low = [[] for _ in lawn], {}
    for bed in beds:
        x0, y0, x1, y1 = bed.bounds
        for size, step, edge in ((1.0, 0.27, 0.29), (0.5, 0.15, 0.14)):
            # Whole pieces inside, half ones along the kerb.
            inside, strip = bed.buffer(-edge), bed.buffer(-0.30)
            for i in range(int((x1 - x0) / step) + 1):
                for j in range(int((y1 - y0) / step) + 1):
                    x, y = x0 + step * (i + r.random()), y0 + step * (j + r.random())
                    if inside.contains(Point(x, y)) and (size == 1.0 or not strip.contains(Point(x, y))) and all(np.hypot(x - a, y - c) > 0.62 for a, c in feet):
                        put[r.randrange(len(lawn))].append((out(x, y), Vector((0, 0, 1)), r.uniform(0, 2 * pi), size * r.uniform(0.92, 1.12)))
    for n, thing in enumerate(lawn):
        turf.lay(f"Court lawn {n}", thing, put[n], g.group)
    for a, c in feet:
        for i in range(7):
            plant, w = r.choice(g.p["broad"]), 2 * pi * (i + r.uniform(-0.2, 0.2)) / 7
            p = out(a + 0.50 * cos(w), c + 0.50 * sin(w))
            if any(bed.contains(Point(a + 0.50 * cos(w), c + 0.50 * sin(w))) for bed in beds):
                low.setdefault(plant.name, (plant, []))[1].append((*p, r.uniform(0, 2 * pi), r.uniform(0.30, 0.42) / plant["tall"], r.gauss(0, 0.06)))
    for name, (plant, at) in low.items():
        sow(f"Court {name}", plant, at, g.group)
    print("COURT", len(gone), "stones out,", sum(map(len, put)), "pieces of lawn,", sum(len(at) for _, at in low.values()), "plants at", [(round(a, 2), round(c, 2)) for a, c in feet], flush=True)


def shrubs(g, key, site):
    """Single shrubs and trees where a photograph shows them. SHRUBS in a building's module gives what, where in its own plan, and how high in metres."""
    import sys
    # Some of Blender's own modules answer to any name with another module, so ask for a dictionary.
    module = next((m for m in list(sys.modules.values()) if isinstance(getattr(m, "SHRUBS", None), dict) and key in m.SHRUBS), None)
    m, count = Matrix(site["matrix"]), 0
    for k, (what, x, y, high) in enumerate(module.SHRUBS[key] if module else ()):
        plant = g.p[what][k % len(g.p[what])]
        q = m @ Vector((x, y, 0))
        sow(f"Shrub {key} {k}", plant, [(q.x, q.y, g.height(q.x, q.y) - 0.06, 2.4 * k, high / plant["tall"], 0.02 * (-1) ** k)], g.group)
        count += 1
    if count:
        print("SHRUBS", key, count, flush=True)


def plant_beds(g, beds):
    """Garden beds of a house two years old: a low clipped edging, drifts of geraniums with a shrub here and there, and raked earth between them."""
    for key, each, trim in (("lentisk", 5.5, 0.28), ("bush", 3.2, 0.28), ("broad", 1.1, 0.08), ("spurge", 1.6, 0.08), ("dock", 0.8, 0.08), ("flower", 0.22, 0.08), ("grass", 0.35, 0.08), ("dandelion", 0.7, 0.08)):
        for q, z in beds:                       # an older planting threw these dice; they are thrown still, so that nothing else in the town moves
            q = (q if hasattr(q, "exterior") else Polygon(q)).buffer(-trim)
            if not q.is_empty:
                x0, y0, x1, y1 = q.bounds
                for _ in range(int((x1 - x0) * (y1 - y0) / each + g.rnd.random())):
                    x, y = g.rnd.uniform(x0, x1), g.rnd.uniform(y0, y1)
                    if q.contains(Point(x, y)):
                        g.rnd.randrange(len(g.p[key])), g.rnd.uniform(0, 1), g.rnd.uniform(0, 1), g.rnd.gauss(0, 1)
    r, out = random.Random(1937), {}

    def grow(key, x, y, z, size, lean=0.05):
        kinds = g.p[key]
        if callable(z):
            z = z(x, y)
        out.setdefault((key, r.randrange(len(kinds))), []).append((x, y, z - 0.015, r.uniform(0, 2 * pi), r.uniform(*size), r.gauss(0, lean)))

    for q, z in beds:
        q = q if hasattr(q, "exterior") else Polygon(q)
        rim, inside = q.buffer(-0.24, join_style=2), q.buffer(-0.56)
        if inside.area < 0.35 * q.area:                                      # a strip along a wall is too narrow for an edging
            rim, inside = Polygon(), q.buffer(-0.30)
        for part in getattr(rim, "geoms", [rim]):
            if part.is_empty:
                continue
            n = max(3, round(part.exterior.length / 0.44))
            for k in range(n):                                               # the edging, one plant missing here and there
                if r.random() > 0.06:
                    p = part.exterior.interpolate((k + r.uniform(-0.10, 0.10)) / n, normalized=True)
                    grow("lentisk", p.x, p.y, z, (0.135, 0.175), 0.03)
        if inside.is_empty:
            continue
        x0, y0, x1, y1 = inside.bounds
        taken = []
        for _ in range(int(inside.area / 1.9 + 1)):
            a, c = next(((u, w) for u, w in ((r.uniform(x0, x1), r.uniform(y0, y1)) for _ in range(40)) if inside.contains(Point(u, w))), (0.5 * (x0 + x1), 0.5 * (y0 + y1)))
            key, apart, size, many = r.choices((("geranium", 0.42, (0.72, 1.10), 14), ("bush", 0.75, (0.25, 0.50), 2), ("broad", 0.60, (0.40, 0.75), 3)), (7, 2, 1))[0]
            for _ in range(many):
                x, y = r.gauss(a, 0.50), r.gauss(c, 0.50)
                if inside.contains(Point(x, y)) and all(hypot(x - u, y - v) > 0.5 * (apart + w) for u, v, w in taken):
                    taken.append((x, y, apart))
                    grow(key, x, y, z, size)
        for key, each, size in (("grass", 1.6, (0.20, 0.40)), ("dandelion", 4.0, (0.45, 0.8))):
            for _ in range(int(q.area / each + r.random())):
                x, y = r.uniform(x0, x1), r.uniform(y0, y1)
                if inside.contains(Point(x, y)):
                    grow(key, x, y, z, size, 0.12)
    for (key, k), places in out.items():
        sow(f"Garden {key} {k}", g.p[key][k], places, g.group)
    print("BEDS", len(beds), {key: sum(len(v) for (a, _), v in out.items() if a == key) for key in {a for a, _ in out}}, flush=True)


def drift(x, y, s, o):
    """Waves of growth over open ground, from 0 to 1. x and y may be arrays."""
    return 0.5 + 0.5 * np.sin(x / s + o + 1.2 * np.sin(y / s * 1.3 + o)) * np.cos(y / s * 0.9 + 0.7 * o)


def fallow(x, y):
    """How bare open ground is: above 0 it is earth and stones with a tuft here and there. The meadow is sown and the soil coloured by the same rule. When they went by
    two, slopes were left green with nothing growing on them."""
    return 0.92 - drift(x, y, 6.7, 1.1) - 0.5 * drift(x, y, 2.9, 0.4)


def meadows(g, ground, looks, near=46.0, far=150.0):
    """Lay the spring meadow over open ground wherever a camera at eye level can see it.

    Patches overlap at every metre as far as `near`, then larger and coarser ones carry on to `far`."""
    f, r, kinds = g.f, random.Random(421), turf.patches()
    built, road, plot, walk = (f.kind[k] for k in ("built", "road", "plot", "walk"))
    firm = built | road | walk
    open_ground = f.dry & ~firm & ~plot & ~f.kind["bed"]
    # Grass thins out towards roads, walls and trodden plots.
    rim = grow(firm | plot, 2)
    put = {k: [[] for _ in v] for k, v in kinds.items()}

    def wedge(reach):
        cones = []
        for a, b, lens in looks:
            n = (b - a).normalized() if (b - a).length > 0.1 else Vector((1, 0))
            w, wide = Vector((-n.y, n.x)), 18.0 / lens * 1.12
            cones.append(Polygon([a - n * 2 - w * 2, a - n * 2 + w * 2, a + n * reach + w * (2 + reach * wide), a + n * reach - w * (2 + reach * wide)]))
        return f.cells(unary_union(cones))

    close = wedge(near)
    for step, mask, name in ((0.95, close, None), (2.1, wedge(far) & ~close, "far")):
        for i in range(int((X1 - X0) / step)):
            for j in range(int((Y1 - Y0) / step)):
                x, y = X0 + step * (i + r.uniform(0.1, 0.9)), Y0 + step * (j + r.uniform(0.1, 0.9))
                c = f.cell(x, y)
                if not c or not mask[c] or firm[c] or not f.dry[c]:
                    continue
                if not open_ground[c]:
                    # Trodden plots green over from their edges only.
                    if name or f.kind["bed"][c] or f.moss[c] < 0.86 or r.random() > 0.35:
                        continue
                    kind = "thin"
                elif fallow(x, y) > r.uniform(-0.25, 0.25):
                    # Fallow ground is as much bare earth and stones as growth, and the meadow frays out into it.
                    if name or r.random() > 0.55:
                        continue
                    kind = "thin"
                elif name:
                    kind = name
                else:
                    q = 0.6 * drift(x, y, 4.3, 0.0) + 0.4 * drift(x, y, 1.7, 2.0) + r.uniform(-0.15, 0.15)
                    kind = "tall" if q > 0.74 and fallow(x, y) < -0.12 else "flowers" if q > 0.60 else "sward" if q > 0.32 else "mayweed" if q > 0.22 else "thin"
                    if rim[c]:
                        kind = "thin"
                hit, up, *_ = ground.ray_cast(Vector((x, y, 900)), Vector((0, 0, -1)))
                if hit and hit.z > 0.5:
                    put[kind][r.randrange(len(kinds[kind]))].append((hit, up if up.z > 0 else -up, r.uniform(0, 2 * pi), r.uniform(0.85, 1.15)))
    for kind, things in kinds.items():
        for k, thing in enumerate(things):
            turf.lay(f"Meadow {kind} {k}", thing, put[kind][k], g.group)
    print("MEADOW", {k: sum(map(len, v)) for k, v in put.items()}, flush=True)


# The scene ------------------------------------------------------------------

def modules(names):
    for n in names:
        if (HERE / f"{n}.py").exists():
            yield n, __import__(n)


def build(names, grey=False):
    """The town. A bare one is layers 0 to 5 and nothing on them: ground, water's edge, streets and houses, to be laid over the old photographs before it is locked."""
    bpy.ops.wm.open_mainfile(filepath=str((ROOT / "blender" / "Leros.blend").resolve()))
    for name in [c.name for c in bpy.data.collections if LATER.match(c.name)]:
        c = bpy.data.collections.get(name)
        if c:
            drop(c)
    scene = bpy.context.scene
    scene.timeline_markers.clear()
    for o in [o for o in scene.objects if o.type in ("CAMERA", "LIGHT")]:
        bpy.data.objects.remove(o, do_unlink=True)
    group = bpy.data.collections.new("Setting")
    scene.collection.children.link(group)
    mats = finish()
    market()
    hills = [o for n in ("04 Terrain display", "03 Southern terrain", "02 Shoreline") for o in bpy.data.collections[n].all_objects]
    shore.restore(hills)
    west_slope(hills)
    isle = shore.land()
    field = Field(hills)
    close_gap(group, hills, 2180, -4200, 2240, -4160)   # south of the Casa Rossa
    before = set(bpy.data.objects)
    quay(mats, group)
    base(mats, group)
    came(before)
    line, side, strip = seafront()
    rim, inland, apron, edges = working_quays()
    promenade_walk, promenade_back, shore_road = promenade(line)
    front, bay = unary_union([promenade_walk, inland(0, EDGE)]), unary_union([strip(0, -26), inland(0, -26), Polygon(FERRY)]).difference(unary_union([strip(0, 14), inland(0, 14)]))
    yard = unary_union([strip(0, 45).intersection(isle.buffer(6)), inland(0, 26)])
    # The ground ends well inside the sea wall: where it stood level with the footpath it showed green through the stone.
    brink = field.cells(unary_union([strip(0, -26), line.buffer(2.2, cap_style=2, join_style=1), inland(0, -26), rim.buffer(2.2, cap_style=2, join_style=1)]))
    paved = field.cells(front.buffer(1.3)) & ~brink
    # The streets are laid afresh, and the ground stops at the sea rim.
    window = box(X0, Y0, X1, Y1)
    laid = unary_union([q.buffer(w / 2 + 6) for _, w, q in streets.lines(window)] + [Polygon(streets.MIDDLE), promenade_walk, shore_road, apron]).buffer(6)
    for o in bpy.data.collections["13 Town streets"].all_objects:
        g = bmesh.new()
        g.from_mesh(o.data)
        area = prep(laid)
        bmesh.ops.delete(g, geom=[f for f in g.faces if area.intersects(Point((o.matrix_world @ f.calc_center_median()).to_2d()))], context="FACES")
        g.to_mesh(o.data)
        g.free()
    wet = (field.cells(bay) | brink) & ~paved
    field.dry &= ~wet
    field.natural = np.where(wet, -3.0, field.natural)
    behind = field.cells(yard) & ~paved & ~wet
    field.dry |= behind
    field.natural = np.where(behind, np.maximum(field.natural, QUAY - 0.2), field.natural)
    field.level(paved, QUAY - 0.45)
    # The cement of the naval base falls gently from the buildings to the water.
    fall = field.cells(apron.buffer(1.2)) & ~paved & ~wet, None
    fall = fall[0], field.paved(fall[0]) - 0.14
    field.level(*fall)
    field.dry |= fall[0]
    # Behind the cement of the headland the ground is trodden bare, as on any quay where goods are set down.
    back = field.cells(headland()[2](8.0, 21.0).intersection(isle.buffer(-5))) & ~fall[0] & ~paved
    field.level(back, QUAY + 0.16)
    field.kind["plot"] |= back
    # So it is before the houses of the naval base. The navy's bird's-eye view leaves it clear from their garden walls to the water, and the parade print of 4 November 1935
    # shows the ground beside the barracks as rolled gravel without a weed. The knoll south of the Casa Rossa keeps its scrub.
    field.kind["plot"] |= field.cells(naval_front()[2](8.0, 34.0).intersection(isle.buffer(-5)).intersection(Polygon(FORECOURT))) & ~fall[0] & ~paved & (field.natural < 3.3)
    field.kind["walk"] |= field.cells(front) & ~wet

    old = tree_of([o for o in bpy.data.collections["13 Town streets"].all_objects])
    down = Vector((0, 0, -1))
    seen, z = np.zeros_like(field.dry), np.zeros_like(field.z if hasattr(field, "z") else field.natural)
    for j, y in enumerate(field.y if old else ()):
        for i, x in enumerate(field.x):
            hit = old.ray_cast(Vector((x, y, 900)), down)[0]
            if hit and not paved[j, i]:
                seen[j, i], z[j, i] = True, hit.z
    field.target = np.where(seen, z - 0.10, field.target)
    field.fixed |= seen
    field.kind["road"] |= seen
    print("OLD ROADS LEFT", int(seen.sum() * STEP ** 2), "m2", flush=True)
    # The street round the market falls half a metre from north to south, and the walk and its steps fall with it.
    court = streets.measured()["market"]
    block = field.cells(court.buffer(1.0))
    paving = field.paved(np.ones_like(block))
    field.level(block, paving - 0.16)
    field.kind["built"] |= field.cells(Polygon(MARKET_PLAN))

    beds, courts, retained = [], [], []
    gardens, outer_walks = [], []
    sites, sight, eyes, looks, keep, deep, floors = {}, [], [], [], [Polygon(MARKET_PLAN).buffer(-1.3)], [], [(court, paving)]
    grades = floors.copy()
    tiles = []
    feet = canon.outlines()
    for name, model in modules(names):
        for key, p in model.SITES.items():
            old = study(p["site"])
            if old:
                drop(old)
            before = set(bpy.data.objects)
            made, _, objects = model.build(key)
            objects = [o for o in objects if o.type == "MESH"]
            # A pavement that a building brings along is for its portraits alone. In the town the street lays it, up to the wall and behind one kerb.
            for o in [o for o in objects if o.name.split(".")[0] == "Pavement"]:
                objects.remove(o)
                bpy.data.objects.remove(o)
            if key in survey.FIT:
                survey.refit(key, set(bpy.data.objects) - before)
            arredi.fold_back(set(bpy.data.objects) - before)
            made.name = f"{p['site']} as designed • {key}"
            if key in ("ginnasio", "airmen"):
                # Drawn and never built, with no known site: seen in their own shots alone.
                made["only"] = key
            m = matrix(p)
            for o in set(bpy.data.objects) - before:
                if o.parent is None:
                    o.matrix_world = m @ o.matrix_world
            bpy.context.view_layer.update()
            whiten(objects)
            plan = outline(objects, p["level"]) if key != "querini" else unary_union([Polygon(q).buffer(0) for q in model.OUTLINE.values()])
            if not made.get("only"):
                if key != "querini":
                    keep.append(plan)
            ground = p["level"]
            if p.get("climb"):
                # The street climbs along the front of this one, and the pavement at its foot climbs with it.
                ground = p["level"] + p["climb"] * ((field.x[None] - m.translation.x) * m[0][0] + (field.y[:, None] - m.translation.y) * m[1][0])
            if key == "regina":
                # At the uphill end of Regina, bare() is already fading into
                # the island. Keep the measured fall across the pavement and
                # kerb here too. Blend over the road, before net.level builds
                # both sides from one grade. Leave the surveyed core alone.
                end = Polygon(canon.on_grid(key, [(17, model.FRONT), (34, model.FRONT),
                                                 (34, -24), (17, -24)]))
                j, i = np.nonzero(field.cells(end.buffer(20)))
                d = shapely.distance(end, shapely.points(field.x[i], field.y[j]))
                share = np.clip((20 - d) / 14, 0, 1)
                paving[j, i] += share**2 * (3 - 2 * share) * (ground[j, i] - paving[j, i])
            measured = canon.layer("places").get(key, {}).get("street")
            if measured:
                # Where the pavement at its foot was read point by point, the street lies as measured and not on a level with the rooms (Codex 299).
                ground = paving
            if not made.get("only"):
                # The garden wall bounds the walk in plan, but only the house stands at its floor level.
                grades.append((feet[key] if name in ("villas", "palazzine", "workers") else plan, ground))
                floors.append((plan, ground))
                if p.get("sunk") or p.get("founded") or p.get("walled"):
                    deep.append(plan)            # its own walls go down to the lower ground
            ground = ground - p.get("sunk", 0.0)        # earth that must stay well below a paved terrace
            foot = np.zeros_like(field.dry)
            for o in objects:
                v = np.empty(len(o.data.vertices) * 3, np.float32)
                o.data.vertices.foreach_get("co", v)
                v = v.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)
                v = v[v[:, 2] < p["level"] + 2.2]
                i, j = ((v[:, 0] - X0) / STEP + 0.5).astype(int), ((v[:, 1] - Y0) / STEP + 0.5).astype(int)
                ok = (i >= 0) & (i < field.nx) & (j >= 0) & (j < field.ny)
                foot[j[ok], i[ok]] = True
                if key == "townhall" and o.name == "Lost • Older house":
                    field.walk_corners = np.zeros_like(foot)
                    field.walk_corners[j[ok], i[ok]] = True
            # Close the outline, then fill what lies inside it.
            wall = grow(foot, 1)
            outside = np.zeros_like(wall)
            outside[0], outside[-1], outside[:, 0], outside[:, -1] = True, True, True, True
            for _ in range(2000):
                more = grow(outside, 1) & ~wall
                if (more == outside).all():
                    break
                outside = more
            filled = ~outside & (foot | ~wall)
            field.kind["built"] |= filled
            under = np.where(filled, np.minimum(ground - 0.03, p["level"]), ground) if measured else ground      # no earth above the floor of a room or an arcade
            # Where a garden has its own levels the terrace below will fix
            # every cell up to the wall. Growing the house's apron from
            # the fence would raise the open ground beyond it as well.
            graded_garden = any(callable(low) for _, low in p.get("terrace", ()))
            if graded_garden:
                for wall in getattr(model, "LAND", {}).get(key, {}).get("backs", ()):
                    field.rear_walls.append((key, LineString(canon.on_grid(key, wall))))
            elif not p.get("walled"):
                # A walled INCIS garden also has a grade of its own. Its
                # fence can be the outermost object in the footprint.
                # Never carry the level of the house past that fence.
                # At the school and Casa Rossa the plot already includes the
                # passage. Three more flat cells cut into the uphill bank.
                apron_cells = 1 if key in ("school", "casarossa-27") or p.get("bank") or p.get("over") else 3
                field.level(grow(filled, apron_cells) & ~paved, under - 0.02)
            on = lambda pts: Polygon([(m @ Vector(survey.true(key, (x, y, 0)))).to_2d() for x, y in pts])
            if p.get("plot"):
                plot = on(p["plot"])
                c = field.cells(plot)
                if key == "school":
                    # Let the grade continue past the two corners of the plot.
                    field.forecourt = field.cells(plot.buffer(2 * STEP))
                # Open approaches only, in metres on each building's sheet.
                # Keep the north yard wall at the town hall and the separate
                # wall before the command porch. See survey/plots-30.md.
                edge = {"barracks": [(-51, -6), (54, -6)], "casarossa-27": [(4, -19), (11, -19)],
                        "regina": [(30, -9.6), (55, -9.6)], "club": [(-22.5, -4), (-21.4, 3)],
                        "palazzina-10": [(-6, 1), (-8, 13)]}.get(key)
                if edge:
                    field.open_edges |= field.cells(LineString(canon.on_grid(key, edge)).buffer(4 * STEP))
                if key == "townhall":
                    wall = LineString(canon.on_grid(key, [(-2, 48.26), (11, 48.26)]))
                    field.yard_edge |= field.cells(wall.buffer(STEP * 2))
                if key == "regina":
                    # The fixed strip of open ground reaches the far side of the road.
                    # Its fixed grade also has to meet the outer footpath.
                    far = LineString(canon.on_grid(key, [(8, -23), (46, -23)]))
                    field.open_edges |= field.cells(far.buffer(4 * STEP))
                if p.get("walled") or key == "workers-14":
                    field.enclosures.append(plot)
                if name == "palazzine":
                    # Keep the floor at its own datum, but place the six
                    # gardens at the separate spots on sheet 29. As with
                    # the villas, set them after the street has its level.
                    j, i = np.nonzero(c & ~seen & ~paved)
                    xy = canon.on_sheet(key, zip(field.x[i], field.y[j]))
                    soil = np.array([p["level"] + model.fall(key, x, y) for x, y in xy])
                    gardens.append((j, i, soil))
                elif not graded_garden:
                    # The club's paths sit 4 mm above the datum. Allow
                    # for settlement and surface detail beneath them.
                    clearance = 0.065 if key == "club" else 0.02
                    field.level(c & ~seen & ~paved, ground - clearance)
                    if p.get("passage_edge"):
                        # A bank can rise through the last metre of the passage
                        # between grid points. Grade the four corners of each
                        # face crossed by its outer edge. Keep the plot as drawn.
                        ends = canon.on_grid(key, p["passage_edge"])
                        support = shapely.MultiPoint([(x + dx, y + dy) for x, y in ends
                                                      for dx in (-STEP, STEP) for dy in (-STEP, STEP)]).convex_hull
                        field.level(field.cells(support) & ~seen & ~paved, ground - clearance)
                field.kind["plot"] |= c & ~seen & ~paved
            for x0, y0, x1, y1, low in p.get("front") and (p["front"] if isinstance(p["front"], list) else [p["front"]]) or ():
                # Ground before a front that lies lower than the rest of the plot.
                field.level(field.cells(on([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])) & ~seen & ~paved, p["level"] + low - 0.01)
            for corners, low in p.get("terrace", ()):
                shape = on(corners)
                inside = field.terrace(shape) & ~paved
                if callable(low):
                    # A low garden wall can fall below the slice used by outline().
                    # Hold the full plot against the road and an older terrain mesh.
                    keep.append(shape)
                    retained.append(shape)
                    if p.get("open_bank"):
                        reach = LineString(canon.on_grid(key, p["open_bank"])).buffer(0.10)
                        def at_bank(x, y, k=key, grade=low, base=p["level"]):
                            return base + grade(*canon.on_sheet(k, [(x, y)])[0])
                        field.open_banks[shape] = reach, at_bank
                    j, i = np.nonzero(inside)
                    xy = canon.on_sheet(key, zip(field.x[i], field.y[j]))
                    gardens.append((j, i, np.array([p["level"] + low(x, y) for x, y in xy])))
                else:
                    field.level(inside & ~seen, p["level"] + low - 0.01)
            for corners in p.get("bank", ()):
                # A bank of earth laid at an even slope through three or four given points of the building's own plan.
                q = np.array([(*(m @ Vector(survey.true(key, (x, y, 0)))).to_2d(), p["level"] + z) for x, y, z in corners])
                a, b_, c_ = np.linalg.lstsq(np.column_stack([q[:, 0] - q[0, 0], q[:, 1] - q[0, 1], np.ones(len(q))]), q[:, 2], rcond=None)[0]
                field.level(field.cells(on([(x, y) for x, y, _ in corners])) & ~filled & ~seen & ~paved, a * (field.x[None] - q[0, 0]) + b_ * (field.y[:, None] - q[0, 1]) + c_)
            for corners in p.get("over", ()):
                # Earth laid over a thing dug into a slope, on an even plane through the given points. A terrace before it cuts it off upright at the wall.
                q = np.array([(*(m @ Vector(survey.true(key, (x, y, 0)))).to_2d(), p["level"] + z) for x, y, z in corners])
                a, b_, c_ = np.linalg.lstsq(np.column_stack([q[:, 0] - q[0, 0], q[:, 1] - q[0, 1], np.ones(len(q))]), q[:, 2], rcond=None)[0]
                field.level(field.cells(on([(x, y) for x, y, _ in corners])) & ~seen & ~paved, a * (field.x[None] - q[0, 0]) + b_ * (field.y[:, None] - q[0, 1]) + c_)
            for x0, y0, x1, y1, low, high in p.get("grade", ()):
                # Ground that a plan of the time shows evenly graded: a street and what lies across it.
                c = field.cells(on([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])) & ~seen & ~paved & ~field.fixed
                j, i = np.nonzero(c)
                run = (np.stack([field.x[i], field.y[j]], 1) - np.array(m.translation)[:2]) @ np.array(m.to_3x3())[:2, 0]
                fall = np.zeros_like(field.natural)
                fall[j, i] = low + (high - low) * np.clip((run - x0) / (x1 - x0), 0, 1)
                field.level(c, fall)
            if p.get("fore"):
                courts.append(on(p["fore"]))
            if p.get("street"):
                field.kind["plot"] |= field.cells(on(p["street"])) & ~seen & ~paved
            if p.get("court"):
                # Clay with nothing growing on it, and the ground kept below its base.
                c = field.cells(on([(x, y) for x, y in box(*p["court"]).buffer(0.6).exterior.coords]))
                field.level(c, p["level"] - 0.12)
                field.kind["built"] |= c
            for q in getattr(model, "PAVED", {}).get(key, []):
                courts.append(on(q.exterior.coords))
            if key in getattr(model, "TILED", {}):
                q, height = model.TILED[key]
                # These floors already use measured metres. Do not apply the
                # survey a second time. Use their fall at the actual boundary.
                for part in kit.pieces(q):
                    tiles.append((key, Polygon(canon.on_grid(key, part.exterior.coords)), height))
            for q in getattr(model, "OUTER_WALKS", {}).get(key, []):
                outer_walks.append(on(q.exterior.coords))
            for bed in getattr(model, "GARDENS", {}).get(key, []):
                q = on(bed.exterior.coords if hasattr(bed, "exterior") else bed)
                if key == "club":
                    # The planting outline is 12 cm inside the bed. End the
                    # public footpath beneath the middle of its stone rim,
                    # 4 cm inside the bed. Leave the road and its kerb alone.
                    retained.append(q.buffer(0.08, join_style=2))
                field.kind["bed"] |= field.cells(q)
                c, fall = q.representative_point(), getattr(model, "fall", None)
                c = m.inverted() @ Vector((c.x, c.y, 0))
                if name == "palazzine":
                    def bed_height(e, n, k=key, grade=fall, base=p["level"]):
                        return base + 0.03 + grade(k, *canon.on_sheet(k, [(e, n)])[0])
                    beds.append((q, bed_height))
                else:
                    beds.append((q, p["level"] + 0.03 + (fall(key, c.x, c.y) if fall else 0.0)))
            views = {k: dict(v, at=survey.eye(key, v["at"]), to=survey.true(key, v["to"])) for k, v in model.VIEWS.items() if v.get("site", key) == key}
            own = [dict(s, keys=[(k[0], survey.eye(key, k[1]), survey.true(key, k[2]), *k[3:]) for k in s["keys"]]) for s in getattr(model, "SHOTS", []) if s.get("site", key) == key]
            sites[key] = dict(matrix=[list(r) for r in m], turn=p["turn"], views=views, shots=own)
            for a, b, lens in [(v["at"], v["to"], v.get("lens", 35)) for v in views.values()] + [(k[1], k[2], k[3]) for s in own for k in s["keys"]]:
                low = a[2] < 6
                a, b = (m @ Vector(a)).to_2d(), (m @ Vector(b)).to_2d()
                if low:
                    eyes.append((a.x, a.y))
                    looks.append((a, b, lens))
                n = (b - a).normalized() if (b - a).length > 0.1 else Vector((1, 0))
                w = Vector((-n.y, n.x))
                side = 3 + 0.27 * (b - a).length
                sight.append(Polygon([a - n * 3 - w * 2.5, a - n * 3 + w * 2.5, b + w * side, b - w * side]))
            print("PLACED", key, int(filled.sum() * STEP ** 2), "m2 at", p["level"], sum(len(o.data.polygons) for o in objects), "faces", flush=True)
    for a, b, lens in moves.eyes(sites):
        if a[2] < 14 and X0 < a[0] < X1 and Y0 < a[1] < Y1:
            a, b = Vector(a).to_2d(), Vector(b).to_2d()
            eyes.append((a.x, a.y))
            looks.append((a, b, lens))
            n = (b - a).normalized() if (b - a).length > 0.1 else Vector((1, 0))
            w = Vector((-n.y, n.x))
            side = 3 + 0.27 * (b - a).length
            sight.append(Polygon([a - n * 3 - w * 2.5, a - n * 3 + w * 2.5, b + w * side, b - w * side]))
    if "barracks" in sites:
        import drill
        yard_ = Matrix(sites["barracks"]["matrix"])
        drill.ground(field, lambda pts: Polygon([(yard_ @ Vector((x, y, 0))).to_2d() for x, y in pts]), seen | paved | field.kind["built"])
    field.kind["plot"] &= ~field.kind["bed"]
    import querini
    blocks = unary_union([Polygon(q).buffer(0) for q in querini.OUTLINE.values()]) if "querini" in sites else Polygon()
    blocks = blocks.union(Polygon(MARKET_PLAN))          # its own walk and steps come down to the road: no kerb and no footpath before them
    net = streets.Network(window, unary_union(keep), blocks, unary_union([front, strip(0, -40), inland(0, -40)]), unary_union([shore_road, apron.difference(inland(0, EDGE + streets.KERB))]),
                          [(ROAD, promenade_back.offset_curve(streets.KERB + ROAD / 2, join_style=1))] + [(26.0, q.offset_curve(12.1 * way, join_style=1)) for q, way in edges[:1]] + [(9.0, q.offset_curve(5.4 * way, join_style=1)) for q, way in edges[1:]], unary_union(courts), unary_union(outer_walks))
    # The usual 30 cm overlap at a house would project over a retaining wall.
    if retained:
        net.walk = net.walk.difference(unary_union(retained))
    # The streets keep their own levels, and the ground eases into them.
    ways = unary_union([net.road, net.kerb, net.walk])
    field.level(field.cells(ways) & ~field.fixed, paving)
    # Place the low earth after all the houses. The three-cell margin
    # beneath the next house otherwise pushes through a neighbour's landing.
    for j, i, heights in gardens:
        field.target[j, i] = heights - 0.03
        field.fixed[j, i] = True
    field.settle()
    # Hold the pavement through grading, including where an adjoining garden has already fixed the earth.
    # The quay and the feet of buildings have the last word. On the slopes field.paved eases into natural ground.
    net.level(field, soft, [(ways, paving), (front, QUAY), *grades])
    # The walk runs partly under two tiled arcades. Keep its top below
    # the tiles there. A grade sample can influence the walk up to one
    # grid diagonal away. Leave lower paving, kerb stones and roads alone.
    for key, shape, height in tiles:
        reach = STEP * 2**0.5
        j, i = np.nonzero(field.cells(shape.buffer(reach)) & ~field.kind["road"])
        near = shapely.dwithin(net.walk, shapely.points(field.x[i], field.y[j]), reach)
        j, i = j[near], i[near]
        x, y = field.x[i], field.y[j]
        local = canon.on_sheet(key, zip(x, y))
        top = canon.place(key)["level"] + np.array([height(a, b) for a, b in local])
        up, _ = net.stone(x, y)
        dist = shapely.distance(net.road, shapely.points(x, y))
        cap = top - up - streets.LIP - streets.FALL * np.clip(dist - streets.KERB, 0, 5)
        net.grade[j, i] = np.minimum(net.grade[j, i], cap)
    for j, i, heights in gardens:
        field.z[j, i] = heights
    field.meet_walk(net)
    field.kind["plot"] &= ~field.kind["road"] & ~field.kind["walk"]
    shore.lay(group, hills, field, [line, rim, Polygon(FERRY)])
    # The surveyed ground sinks out of sight under the finer grid.
    for o in hills:
        n = len(o.data.vertices)
        v = np.empty(n * 3, np.float32)
        o.data.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        r, t = np.array(o.matrix_world.to_3x3()), np.array(o.matrix_world.translation)
        w = v @ r.T + t
        w[prepared(front.buffer(34), w), 2] -= 6.0
        w[prepared(Polygon(FERRY), w), 2] = -6.0
        inside = (w[:, 0] > X0 + 22) & (w[:, 0] < X1 - 22) & (w[:, 1] > Y0 + 22) & (w[:, 1] < Y1 - 22)
        w[inside, 2] -= 8.0
        # Near the edge of the grid the two lie close together. Where a street was graded below the old ground, that ground stood over it like a cut bank.
        i, j = np.rint((w[:, 0] - X0) / STEP).astype(int), np.rint((w[:, 1] - Y0) / STEP).astype(int)
        rim_ = np.flatnonzero(~inside & (i > 2) & (j > 2) & (i < field.nx - 3) & (j < field.ny - 3))
        rim_ = rim_[field.dry[j[rim_], i[rim_]]]
        w[rim_, 2] = np.minimum(w[rim_, 2], field.z[j[rim_], i[rim_]] - 0.35)
        o.data.vertices.foreach_set("co", ((w - t) @ np.linalg.inv(r).T).astype(np.float32).ravel())
        o.data.update()
        skirt(o)
    before = set(bpy.data.objects)
    net.lay(group, mats)
    footings(field, group, mats, [q for q in floors if np.isscalar(q[1]) and not any(q[0] is d for d in deep)], tree_of([o for o in set(bpy.data.objects) - before if o.type == "MESH"]))
    field.z = np.where(brink, -3.0, field.z)
    earth = field.mesh(group, town_earth())
    houses = [[o for o in c.all_objects if o.type == "MESH" and o.data.polygons] for c in bpy.data.collections if " as designed • " in c.name]
    for i, j in tuck(field, earth, houses):
        field.kind["built"][j, i] = True
    came(before, but=[earth])
    ground = tree_of([earth])
    skirt(earth, rim=field.rim)
    if grey:
        light.setup(scene)
        scene["sites"] = json.dumps(moves.with_stills(sites))
        return sites
    garden = Garden(field, tree_of(hills), group, sight, eyes)
    plant_town(garden)
    plant_beds(garden, beds)
    for key, site in sites.items():
        shrubs(garden, key, site)
    plant_court(garden)
    meadows(garden, ground, looks)
    paving = tree_of([earth, *(o for o in group.objects if o.name.startswith(("Street • carriageway", "Street • footpath", "Seafront • footpath")))])
    before = set(bpy.data.objects)
    posts = furnish(net, lambda x, y: paving.ray_cast(Vector((x, y, 90)), Vector((0, 0, -1)))[0].z, group, [e[:2] for e in moves.eyes(sites)], list(moves.walks(sites)))
    import litter
    litter.strew(net, lambda x, y: paving.ray_cast(Vector((x, y, 90)), Vector((0, 0, -1)))[0].z, list(bpy.data.objects), group, sow)
    harbour(group)
    if "barracks" in sites:
        drill.drain(Matrix(sites["barracks"]["matrix"]), group)
    came(before)
    import dress
    near = [o for c in bpy.data.collections if c.name.endswith(("as designed • hotel", "as designed • querini")) for o in c.all_objects if o.type == "MESH" and o.data.polygons and min((o.matrix_world @ Vector(q)).z for q in o.bound_box) < 3.0]
    steps = tree_of(near) if near else None

    def floor(x, y):
        """The height a chair would stand at: the paving, or a building's own step or slab where that is higher."""
        hits = [t.ray_cast(Vector((x, y, z)), Vector((0, 0, -1)))[0] for t, z in ((paving, 90), (steps, 2.9)) if t]
        return max((h.z for h in hits if h), default=QUAY)
    dress.dress(sites, floor, put, scene)
    light.setup(scene)
    evening(sites, group, posts)
    scene["sites"] = json.dumps(moves.with_stills(sites))
    return sites


def version():
    """The time of the commit that this town is built from, in seconds since 1970; outside a clone, the time of the newest file."""
    r = subprocess.run(["git", "-C", str(HERE), "log", "-1", "--format=%ct"], capture_output=True, text=True)
    return float(r.stdout) if r.returncode == 0 and r.stdout.strip() else max(p.stat().st_mtime for p in HERE.glob("*.py"))


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    grey = "bare" in a
    parts = [n for n in a[1:] if n != "bare"] or ALL
    if set(parts) - set(ALL):
        sys.exit(f"no part called {', '.join(sorted(set(parts) - set(ALL)))}. There are: {', '.join(ALL)}")
    sites = build(parts, grey)
    File(a[0]).with_suffix(".sites.json").write_text(json.dumps(sites))
    if grey:
        File(a[0]).with_suffix(".shots.json").write_text(json.dumps(moves.table(sites)))
        bpy.context.scene["model"] = version()
        bpy.ops.outliner.orphans_purge(do_recursive=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(File(a[0]).resolve()), compress=False)
        print("SAVED", len(bpy.data.objects), "objects, bare", flush=True)
        sys.stdout.flush()
        os._exit(0)
    clothes = File(a[0]).resolve().parent / "wardrobe.blend"      # made by wardrobe.py
    if clothes.exists():
        import wardrobe
        hung = bpy.data.collections.new("Wardrobe")
        bpy.context.scene.collection.children.link(hung)
        wardrobe.dress(clothes, sites, hung)
    shots = moves.table(sites)
    File(a[0]).with_suffix(".shots.json").write_text(json.dumps(shots))
    here, scene = File(a[0]).resolve().parent, bpy.context.scene
    import hills
    import sets
    import shoot
    hills.measure(scene, shots, here)
    if hills.ready(here):
        hills.build(scene, here / "hills.npz", bpy.data.collections["Setting"])
    else:
        print("The far hills are still smooth. In", here, "run: python", File(hills.__file__).resolve(), "ground.npz footprints.npy eyes.json hills.npz, then build again", flush=True)
    import farshore
    farshore.build(scene)
    weed(scene)
    weed_floors(scene)
    sets.ring(scene, moves.PLACES["market"])
    import mercato
    mercato.stock(scene, moves.PLACES["market"])
    if "villa-03" in sites:
        sets.wireless(scene, sites["villa-03"]["matrix"])
    shoot.mark(bpy.data.materials)
    scene["model"] = version()
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    print("AIR before", veil.wrap(), "materials", flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(File(a[0]).resolve()), compress=False)
    print("SAVED", len(bpy.data.objects), "objects", flush=True)
    os._exit(0)          # Blender's own way out can hang for good, with seven gigabytes in its hands
