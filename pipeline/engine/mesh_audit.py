#!/usr/bin/env python3
"""Deterministic 3D mesh, ground-contact, topology, Unreal-readiness, and stray-coordinate linter.

Eliminates manual clay-render pixel hunting for floating wall feet, unseated stair cheeks,
non-manifold geometry, zero-thickness sun-leaking walls (UE 5.8+), over-bright albedos (>0.8),
and hardcoded grid coordinates outside pipeline/vision/canon/.

Supports two execution backends:
  1. Blender (.blend) via bpy + mathutils.bvhtree (exact ray-casting against built terrain meshes)
  2. Standalone (.obj / .glb / .gltf / .stl / .ply) via trimesh (no Blender needed)

CLI:
    /tmp/bpy311/bin/python pipeline/engine/mesh_audit.py blend <file.blend> [--prefix Villa] [--json out.json]
    python pipeline/engine/mesh_audit.py mesh <file.glb> [--json out.json]
    <Blender Python> pipeline/engine/mesh_audit.py survey <town.blend> [--json out.json]
    python pipeline/engine/mesh_audit.py strays [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
VISION_DIR = ROOT / "pipeline/vision"

STRAY_COORD_RE = re.compile(r"\(\s*(2[1-9]\d\d|30\d\d)(\.\d+)?\s*,\s*-(3[5-9]\d\d|4[0-3]\d\d)(\.\d+)?")
# What town.py lays as ground, by its whole name. A word somewhere in a name is not enough: "South • street / shaft core"
# is a column of the Mercato and "garden wall" is a wall. --ground adds names of your own.
GROUND_RE = re.compile(
    r"^(ground|town ground|island • ground|terrain.*|southern terrain.*|rough ground slope|pavement|naval quay|headland quay|quay stone"
    r"|street • (carriageway|footpath|edge|kerb|joints|mortar)|seafront • footpath|hills shaped.*)(\.\d+)?$",
    re.IGNORECASE,
)
ALOFT_M = 1.0  # a piece whose lowest point is higher than this is an upper part, or a fault: it is listed, not judged


def section_vegetation(name: str) -> bool:
    """Mesh names to omit from a bare town section. Retain the hard surfaces below them."""
    if name.lower().startswith(("palm ring ", "palm earth ")):  # town.tree_ring lays the stone and soil
        return False
    # "Street" contains "tree". Crown, canopy and leaves can also be
    # architectural parts. Match plant names, including the whole Phoenix
    # palm assembly, instead of guessing from the names of its parts.
    words = set(re.findall(r"[a-z]+", name.lower()))
    return bool(words & {"tree", "trees", "palm", "palms", "phoenix", "pine", "pines",
                         "olive", "olives", "tamarisk", "tamarisks", "eucalyptus",
                         "trunk", "trunks", "broadleaf", "foliage", "frond", "fronds"})


def audit_trimesh(
    mesh_or_path: Any,
    ground_fn: Any = None,
    float_tol_m: float = 0.02,
    band_m: float = 0.05,
) -> dict[str, Any]:
    """Audit a trimesh.Trimesh (or mesh file path) for topology, one-sidedness, and ground contact."""
    import trimesh

    if isinstance(mesh_or_path, (str, Path)):
        loaded = trimesh.load(str(mesh_or_path), force="mesh")
        if isinstance(loaded, trimesh.Scene):
            mesh = trimesh.util.concatenate(tuple(loaded.geometry.values()))
        else:
            mesh = loaded
    else:
        mesh = mesh_or_path

    verts = np.asarray(mesh.vertices, dtype=float)
    faces = np.asarray(mesh.faces, dtype=int)
    if len(verts) == 0 or len(faces) == 0:
        return {"empty": True, "faults": ["empty mesh"]}

    areas = np.asarray(mesh.area_faces, dtype=float)
    zero_area = int(np.sum(areas < 1e-8))
    extents = mesh.bounds[1] - mesh.bounds[0]
    min_extent = float(np.min(extents))
    # One-sided / paper-thin sheet check (leaks light in Unreal 5.8+ ray tracing).
    is_thin_sheet = bool(min_extent < 0.005 and not mesh.is_watertight)

    # Edge-use count for non-manifold check (edges shared by >2 faces or open boundary edges).
    edges_sorted = np.sort(mesh.edges_sorted, axis=1)
    _, counts = np.unique(edges_sorted, axis=0, return_counts=True)
    non_manifold_edges = int(np.sum(counts > 2))
    boundary_edges = int(np.sum(counts == 1))

    faults: list[str] = []
    if zero_area > 0:
        faults.append(f"{zero_area} degenerate zero-area face(s)")
    if non_manifold_edges > 0:
        faults.append(f"{non_manifold_edges} non-manifold edge(s)")
    if is_thin_sheet:
        faults.append(f"one-sided/thin sheet (min extent {min_extent:.4f} m, not watertight — UE 5.8+ ray leak risk)")

    contact: dict[str, Any] | None = None
    if ground_fn is not None:
        z_min = float(verts[:, 2].min())
        foot_verts = verts[verts[:, 2] <= z_min + band_m]
        gz = np.asarray(ground_fn(foot_verts[:, 0], foot_verts[:, 1]), dtype=float)
        ok = np.isfinite(gz)
        if ok.any():
            gaps = foot_verts[ok, 2] - gz[ok]
            max_gap = float(np.max(gaps))
            min_gap = float(np.min(gaps))
            worst_i = int(np.argmax(gaps))
            worst_pt = foot_verts[ok][worst_i]
            contact = {
                "foot_z_min": round(z_min, 4),
                "min_gap_m": round(min_gap, 4),
                "max_gap_m": round(max_gap, 4),
                "worst_en": [round(float(worst_pt[0]), 2), round(float(worst_pt[1]), 2)],
                "floating": bool(max_gap > float_tol_m),
            }
            if max_gap > float_tol_m:
                faults.append(
                    f"floating foot gap +{max_gap:.3f} m (> {float_tol_m:.2f} m) at E={worst_pt[0]:.2f}, N={worst_pt[1]:.2f}"
                )

    return {
        "vertices": len(verts),
        "faces": len(faces),
        "watertight": bool(mesh.is_watertight),
        "zero_area_faces": zero_area,
        "non_manifold_edges": non_manifold_edges,
        "boundary_edges": boundary_edges,
        "thin_sheet": is_thin_sheet,
        "bounds_min": [round(float(v), 3) for v in mesh.bounds[0]],
        "bounds_max": [round(float(v), 3) for v in mesh.bounds[1]],
        "ground_contact": contact,
        "faults": faults,
    }


def audit_blend(
    blend_path: str | Path,
    name_filter: str | None = None,
    float_tol_m: float = 0.02,
    albedo_max: float = 0.80,
    max_z_foot: float = 12.0,
    ground: str | None = None,
) -> dict[str, Any]:
    """Audit a Blender .blend scene using BVHTree ground ray-casting, topology, and albedo checks."""
    import bpy  # must precede bmesh & mathutils in standalone bpy
    import bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(str(blend_path)), load_ui=False)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    scene = bpy.context.scene
    more = re.compile(ground, re.IGNORECASE) if ground else None

    def is_ground(name: str) -> bool:
        return bool(GROUND_RE.match(name) or (more and more.search(name)))

    # Build combined BVH of terrain/earth/pavement meshes for exact surface-contact ray-casts.
    terrain_verts: list[tuple[float, float, float]] = []
    terrain_polys: list[tuple[int, ...]] = []
    terrain_names: list[str] = []

    for obj in scene.objects:
        if obj.type != "MESH" or obj.hide_render:
            continue
        if is_ground(obj.name):
            ev = obj.evaluated_get(depsgraph)
            me = ev.to_mesh()
            if me and len(me.polygons) > 0:
                offset = len(terrain_verts)
                mw = obj.matrix_world
                terrain_verts.extend(tuple(mw @ v.co) for v in me.vertices)
                terrain_polys.extend(tuple(offset + i for i in p.vertices) for p in me.polygons)
                terrain_names.append(obj.name)
            ev.to_mesh_clear()

    bvh = BVHTree.FromPolygons(terrain_verts, terrain_polys) if terrain_polys else None

    def surface_z_at(e: float, n: float, ref_z: float) -> float | None:
        if bvh is None:
            return None
        # Cast downward from well above ref_z and pick the closest hit <= ref_z + 2.5 m
        hit_loc, _norm, _idx, _dist = bvh.ray_cast(Vector((e, n, ref_z + 3.0)), Vector((0.0, 0.0, -1.0)), 30.0)
        if hit_loc is not None:
            return float(hit_loc.z)
        hit_up, _, _, _ = bvh.ray_cast(Vector((e, n, ref_z - 5.0)), Vector((0.0, 0.0, 1.0)), 30.0)
        return float(hit_up.z) if hit_up is not None else None

    def carried(obj: Any, p: np.ndarray) -> bool:
        """A plinth may stand back a few centimetres behind the wall it carries, so ask beside the point as well."""
        return any(carried_at(obj, p + np.array([dx, dy, 0.0])) for dx, dy in ((0, 0), (0.06, 0), (-0.06, 0), (0, 0.06), (0, -0.06)))

    def carried_at(obj: Any, p: np.ndarray) -> bool:
        """Does another piece carry this point of the foot? Either one lies right under it, a floor or the storey below,
        or the foot is sunk into one, as a wall is into its plinth: then the first face of it that we meet looks down."""
        x, y, foot = map(float, p)
        near = (low_c[:, 0] <= x) & (high_c[:, 0] >= x) & (low_c[:, 1] <= y) & (high_c[:, 1] >= y) & (low_c[:, 2] <= foot + 0.30) & (high_c[:, 2] >= foot - float_tol_m)
        for k in np.flatnonzero(near):
            what, back, turned = pieces[k]
            if what.name == obj.name:
                continue
            a, b = back @ Vector((x, y, foot + 0.30)), back @ Vector((x, y, foot - 4.0))
            hit, loc, normal, _ = what.ray_cast(a, (b - a).normalized(), distance=(b - a).length, depsgraph=depsgraph)
            if hit:
                z, up = (what.matrix_world @ loc).z, (turned @ normal).z
                if up > 0 and z >= foot - float_tol_m or up < 0 and z < foot:
                    return True
        return False

    pieces, corners = [], []
    for o in scene.objects:
        if o.type == "MESH" and not o.hide_render and len(o.data.polygons):
            pieces.append((o, o.matrix_world.inverted_safe(), o.matrix_world.to_3x3().inverted_safe().transposed()))
            corners.append([tuple(o.matrix_world @ Vector(c)) for c in o.bound_box])
    low_c, high_c = np.array(corners).min(axis=1), np.array(corners).max(axis=1)

    # Audit materials for albedo > 0.80 (Cycles/UE noise & realism violation per blender-unreal.md).
    albedo_warnings: list[dict[str, Any]] = []
    for mat in bpy.data.materials:
        if not mat.use_nodes or not mat.node_tree:
            continue
        for node in mat.node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED":
                col = node.inputs["Base Color"].default_value
                peak = float(max(col[0], col[1], col[2]))
                if peak > albedo_max and not node.inputs["Base Color"].is_linked:
                    albedo_warnings.append({"material": mat.name, "max_rgb": round(peak, 3)})

    checked = 0
    floating_objs: list[dict[str, Any]] = []
    aloft: list[str] = []
    on_something = 0
    topology_issues: list[dict[str, Any]] = []
    thin_wall_issues: list[dict[str, Any]] = []

    for obj in sorted(scene.objects, key=lambda o: o.name):
        if obj.type != "MESH" or obj.hide_render:
            continue
        if name_filter and name_filter.lower() not in obj.name.lower():
            continue
        low = obj.name.lower()
        if is_ground(obj.name):
            continue

        checked += 1
        me = obj.data
        mw = obj.matrix_world
        if len(me.vertices) == 0 or len(me.polygons) == 0:
            continue

        # World-space vertex array
        pts = np.array([tuple(mw @ v.co) for v in me.vertices], dtype=float)
        z_min = float(pts[:, 2].min())
        z_max = float(pts[:, 2].max())
        extents = pts.max(axis=0) - pts.min(axis=0)

        # Topology check via bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        non_manifold = sum(1 for e in bm.edges if len(e.link_faces) > 2)
        zero_faces = sum(1 for f in bm.faces if f.calc_area() < 1e-8)
        open_edges = sum(1 for e in bm.edges if len(e.link_faces) == 1)
        bm.free()

        if non_manifold > 0 or zero_faces > 0:
            topology_issues.append(
                {"object": obj.name, "non_manifold_edges": non_manifold, "zero_area_faces": zero_faces}
            )
        if float(np.min(extents)) < 0.005 and open_edges > 0 and float(np.max(extents)) > 0.5:
            thin_wall_issues.append({"object": obj.name, "extents_m": [round(float(x), 3) for x in extents]})

        # Ground-contact check for objects near ground elevation (wall feet, stairs, kerbs, plinths)
        if bvh is not None and z_min <= max_z_foot and (z_max - z_min) >= 0.08:
            # Only test objects likely meant to stand on ground (not upper-storey windows/lintels/roofs)
            skip_upper = any(
                tag in low
                for tag in ("roof", "window", "shutter", "glass", "pane", "lintel", "sill", "balcony", "rail", "sign", "lamp", "canopy", "awning", "curtain", "eave", "parapet", "chimney", "pipe", "gutter", "frame", "door_leaf")
            )
            if not skip_upper:
                foot = pts[pts[:, 2] <= z_min + 0.04]
                # Sample up to 64 evenly spaced bottom vertices for speed
                if len(foot) > 64:
                    foot = foot[np.linspace(0, len(foot) - 1, 64, dtype=int)]
                gaps = []
                for p in foot:
                    gz = surface_z_at(float(p[0]), float(p[1]), float(p[2]))
                    if gz is not None:
                        gaps.append((float(p[2] - gz), float(p[0]), float(p[1]), float(p[2]), gz))
                if gaps:
                    # Floating: some of the foot is more than float_tol_m above the ground.
                    min_g = min(g[0] for g in gaps)
                    worst = max(gaps, key=lambda g: g[0])
                    if min_g >= ALOFT_M:
                        aloft.append(f"{obj.name}  {min_g:+.2f} m")
                    elif worst[0] > float_tol_m and all(carried(obj, p) for p in foot):
                        on_something += 1                      # indoors, or an upper part: it stands on another piece
                    elif worst[0] > float_tol_m:
                        loose = [p for p in foot if not carried(obj, p)]
                        floating_objs.append(
                            {
                                "object": obj.name,
                                "min_gap_m": round(min_g, 4),
                                "max_gap_m": round(worst[0], 4),
                                "worst_en": [round(worst[1], 2), round(worst[2], 2)],
                                "loose_points": f"{len(loose)} of {len(foot)}",
                                "loose_at": [[round(float(v), 2) for v in p] for p in loose[:6]],
                                "foot_z": round(worst[3], 3),
                                "terrain_z": round(worst[4], 3),
                            }
                        )

    floating_objs.sort(key=lambda x: -x["max_gap_m"])
    return {
        "blend": str(blend_path),
        "terrain_meshes_indexed": len(terrain_names),
        "ground": terrain_names[:40] or "NO GROUND IN THIS FILE: no foot was checked",
        "objects_checked": checked,
        "floating_or_gapped_count": len(floating_objs),
        "floating_or_gapped": floating_objs,
        "stands_on_another_piece_count": on_something,
        "aloft_not_judged_count": len(aloft),
        "aloft_not_judged": aloft,
        "topology_issue_count": len(topology_issues),
        "topology_issues": topology_issues,
        "thin_sheet_count": len(thin_wall_issues),
        "thin_sheets": thin_wall_issues,
        "albedo_over_limit_count": len(albedo_warnings),
        "albedo_over_limit": albedo_warnings,
    }


def survey_patches(xyz, ground, step=1.25, threshold=0.9, ceiling=7.0):
    """Compare used dry grid vertices with a surveyed surface, in metres.
    Keep the highest surface at duplicate grid positions. Split cuts between
    grid nodes have no independent station. Join eight-neighbours of like sign
    only, without dropping even a one-node patch or bridging a missing row.
    """
    if step <= 0 or threshold < 0:
        raise ValueError("Expected a positive grid step and a non-negative threshold")
    xyz = np.asarray(xyz, dtype=float).reshape(-1, 3)
    if not np.isfinite(xyz).all():
        raise ValueError("Non-finite terrain vertex")
    ij = np.rint(xyz[:, :2] / step).astype(np.int64)
    mask = (xyz[:, 2] > 0) & (ij * step == xyz[:, :2]).all(axis=1)
    keys, back = np.unique(ij[mask], axis=0, return_inverse=True)
    top = np.full(len(keys), -np.inf)
    np.maximum.at(top, back.ravel(), xyz[mask, 2])
    e, n = (keys * step).T
    ref = ground(e, n)
    good = np.isfinite(ref) & (ref <= ceiling)
    delta = top - ref
    bad = np.flatnonzero(good & (np.abs(delta) > threshold))
    remaining = {tuple(keys[i]): i for i in bad}
    patches = []
    for seed in bad:
        key = tuple(keys[seed])
        if key not in remaining:
            continue
        part = [remaining.pop(key)]
        for i in part:
            a, b = keys[i]
            for x in (a - 1, a, a + 1):
                for y in (b - 1, b, b + 1):
                    j = remaining.get((x, y))
                    if j is not None and delta[i] * delta[j] > 0:
                        part.append(remaining.pop((x, y)))
        peak = max(part, key=lambda j: abs(delta[j]))
        patches.append(dict(nodes=len(part), west=e[part].min(), east=e[part].max(),
                            south=n[part].min(), north=n[part].max(), peak_e=e[peak],
                            peak_n=n[peak], built=top[peak], survey=ref[peak], delta=delta[peak]))
    return dict(grid_m=step, threshold_m=threshold, survey_ceiling_m=ceiling,
                checked=int(good.sum()), beyond=int(len(bad)),
                patches=sorted(patches, key=lambda p: -p["nodes"]))


def audit_survey(path, threshold=0.9, ceiling=7.0):
    """Read just the used ground triangles from a saved town, or their XYZ array."""
    sys.path.insert(0, str(VISION_DIR))
    import canon
    if Path(path).suffix == ".npy":
        xyz = np.load(path, mmap_mode="r", allow_pickle=False)
    else:
        import bpy
        with bpy.data.libraries.load(str(Path(path).resolve())) as (src, dst):
            if "Town ground" not in src.objects:
                raise ValueError("No Town ground in the scene")
            dst.objects = ["Town ground"]
        obj = dst.objects[0]
        bpy.context.scene.collection.objects.link(obj)
        bpy.context.view_layer.update()
        mesh = obj.data
        co = np.empty((len(mesh.vertices), 3), dtype=np.float32)
        mesh.vertices.foreach_get("co", co.ravel())
        used = np.empty(len(mesh.loops), dtype=np.int32)
        mesh.loops.foreach_get("vertex_index", used)
        m = np.asarray(obj.matrix_world)
        xyz = co[np.unique(used)] @ m[:3, :3].T + m[:3, 3]
    return survey_patches(xyz, canon.ground, threshold=threshold, ceiling=ceiling)


def stray_report() -> dict[str, Any]:
    """Count hardcoded grid coordinates still living in pipeline/vision/*.py outside canon/*.toml."""
    by_file: dict[str, int] = {}
    total = 0
    for path in sorted(VISION_DIR.glob("*.py")):
        hits = len(STRAY_COORD_RE.findall(path.read_text(encoding="utf-8", errors="ignore")))
        if hits:
            by_file[path.name] = hits
            total += hits
    ordered = dict(sorted(by_file.items(), key=lambda kv: -kv[1]))
    return {"total_strays": total, "files_with_strays": len(ordered), "by_file": ordered}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_b = sub.add_parser("blend", help="Audit a Blender .blend scene")
    p_b.add_argument("blend")
    p_b.add_argument("--prefix", default=None, help="Filter objects containing this substring")
    p_b.add_argument("--tol", type=float, default=0.02, help="Floating gap tolerance in metres")
    p_b.add_argument("--ground", default=None, help="A pattern for further objects that count as ground")
    p_b.add_argument("--json", dest="out_json", help="Write full JSON report")

    p_m = sub.add_parser("mesh", help="Audit a standalone mesh file (.obj/.glb/.stl)")
    p_m.add_argument("mesh")
    p_m.add_argument("--json", dest="out_json")

    p_g = sub.add_parser("survey", help="Compare saved Town ground or a ground triangle array with canon.ground")
    p_g.add_argument("source", help="Town .blend or .npy of used XYZ vertices")
    p_g.add_argument("--threshold", type=float, default=0.9)
    p_g.add_argument("--ceiling", type=float, default=7.0, help="Maximum surveyed height in metres")
    p_g.add_argument("--json", dest="out_json")

    p_s = sub.add_parser("strays", help="Structured stray-coordinate burndown report")
    p_s.add_argument("--json", dest="out_json")

    args = ap.parse_args(argv)
    if args.cmd == "blend":
        res = audit_blend(args.blend, name_filter=args.prefix, float_tol_m=args.tol, ground=args.ground)
    elif args.cmd == "survey":
        res = audit_survey(args.source, args.threshold, args.ceiling)
    elif args.cmd == "mesh":
        res = audit_trimesh(args.mesh)
    else:
        res = stray_report()

    text = json.dumps(res, indent=2)
    if getattr(args, "out_json", None):
        Path(args.out_json).write_text(text + "\n", encoding="utf-8")
        print(f"Wrote {args.out_json}")
    else:
        print(text)
    if args.cmd == "blend" or (args.cmd == "survey" and "bpy" in sys.modules):
        sys.stdout.flush()
        os._exit(0)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
