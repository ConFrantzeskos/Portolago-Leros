#!/usr/bin/env python3
"""Modular linked-asset and OpenUSD scene-graph assembler for Portolago.

Addresses the monolithic 1.3-1.9 GB town.blend bottleneck by:
  1. Hashing each building's exact inputs (canon.version() + building module + kit/materials/survey)
     so unchanged buildings are skipped in <10 ms (incremental builds).
  2. Building each building into a small standalone .blend asset + optional OpenUSD (.usd/.usda)
     asset using a clean `bare` clay-surface mode (no Poly Haven asset downloads needed).
  3. Assembling a lightweight linked town .blend (via bpy.data.libraries.load(link=True)) AND
     a standards-compliant OpenUSD root stage (.usda) referencing each building payload, ready
     for both Blender Cycles and Unreal Engine 5.9 Interchange/USD.

CLI:
    /tmp/bpy311/bin/python pipeline/engine/scene_graph.py build customs cinema --out work/modular
    /tmp/bpy311/bin/python pipeline/engine/scene_graph.py status work/modular
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
VISION_DIR = ROOT / "pipeline/vision"



def sources(module: str) -> list[Path]:
    """The module and everything of ours that it imports, however far down. A building built from a changed `arredi.py`
    or `scuola.py` is not the same building, so it must not come out of the cache."""
    seen: dict[str, Path] = {}
    todo = [module, "bench", "survey", "materials"]
    while todo:
        name = todo.pop()
        path = VISION_DIR / f"{name}.py"
        if name in seen or not path.exists():
            continue
        seen[name] = path
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                todo += [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                todo.append(node.module.split(".")[0])
    return [seen[k] for k in sorted(seen)]


# Mapping from site keys / prefixes to their authoring module in pipeline/vision/.
MODULE_ORDER = (
    "querini",
    "hotel",
    "cinema",
    "townhall",
    "customs",
    "church",
    "school",
    "hospital",
    "regina",
    "barracks",
    "villas",
    "palazzine",
    "workers",
    "gonia",
    "unbuilt",
)


def resolve_module_name(key: str) -> str:
    """Resolve a building key (e.g. 'customs', 'villa-03', 'palazzina-05') to its module name."""
    prefix_map = {"palazzina": "palazzine", "workers": "workers", "villa": "villas"}
    for pref, mod in prefix_map.items():
        if key.startswith(pref):
            return mod
    for name in MODULE_ORDER:
        path = VISION_DIR / f"{name}.py"
        if path.exists() and f'"{key}"' in path.read_text(encoding="utf-8", errors="ignore"):
            return name
    raise KeyError(f"Unknown building key: {key}")


def asset_fingerprint(key: str) -> dict[str, Any]:
    """Compute a deterministic cache hash for one building from canon version + source files."""
    sys.path.insert(0, str(VISION_DIR))
    import canon

    mod_name = resolve_module_name(key)
    h = hashlib.sha256()
    ver = canon.version()
    h.update(ver.encode("utf-8"))
    for p in sources(mod_name):
        h.update(p.name.encode("utf-8"))
        h.update(p.read_bytes())
    return {
        "key": key,
        "module": mod_name,
        "canon_version": ver,
        "hash": h.hexdigest()[:16],
    }


def write_usd_root_stage(out_dir: Path, manifest: dict[str, Any]) -> Path:
    """Write a clean ASCII OpenUSD root assembly stage referencing every built building asset."""
    stage_path = out_dir / "portolago_town.usda"
    ver = manifest.get("canon_version", "unknown")
    lines = [
        "#usda 1.0",
        "(",
        f'    doc = "Portolago modular OpenUSD assembly stage (canon {ver})"',
        '    upAxis = "Z"',
        "    metersPerUnit = 1.0",
        ")",
        "",
        'def Xform "Portolago" (',
        '    kind = "assembly"',
        ")",
        "{",
    ]
    for key, entry in sorted(manifest.get("assets", {}).items()):
        usd_rel = entry.get("usd_rel")
        if not usd_rel:
            continue
        prim = key.replace("-", "_")
        lines += [
            f'    def Xform "{prim}" (',
            f'        payload = @./{usd_rel}@',
            '        kind = "component"',
            "    )",
            "    {",
            f'        custom string portolago:canonVersion = "{entry.get("canon_version", ver)}"',
            f'        custom string portolago:assetHash = "{entry.get("hash", "")}"',
            "    }",
        ]
    lines.append("}")
    stage_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return stage_path


def build_modular_assets(
    keys: list[str],
    out_dir: str | Path,
    export_usd: bool = True,
    assemble_blend: bool = True,
    force: bool = False,
) -> dict[str, Any]:
    """Incrementally build only stale building assets + linked town .blend + OpenUSD root stage."""
    sys.path.insert(0, str(VISION_DIR))
    import bpy  # must precede mathutils
    import bench
    import canon

    out = Path(out_dir).resolve()
    assets_dir = out / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out / "manifest.json"
    manifest: dict[str, Any] = (
        json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest_path.exists()
        else {"canon_version": canon.version(), "assets": {}}
    )
    manifest["canon_version"] = canon.version()

    rebuilt: list[str] = []
    cached: list[str] = []
    timings: dict[str, float] = {}

    for key in keys:
        fp = asset_fingerprint(key)
        blend_path = assets_dir / f"{key}.blend"
        usd_path = assets_dir / f"{key}.usd"
        prev = manifest["assets"].get(key, {})
        up_to_date = (
            not force
            and prev.get("hash") == fp["hash"]
            and blend_path.exists()
            and (not export_usd or usd_path.exists())
        )
        if up_to_date:
            cached.append(key)
            continue

        t0 = time.perf_counter()
        bench.build(key, str(blend_path))
        usd_rel = None
        if export_usd:
            # Export the just-built Blender scene directly to binary USD (native Blender 4.5 exporter)
            bpy.ops.wm.usd_export(
                filepath=str(usd_path),
                export_materials=True,
                export_normals=True,
                export_uvmaps=True,
                evaluation_mode="RENDER",
            )
            usd_rel = f"assets/{key}.usd"

        dt = round(time.perf_counter() - t0, 2)
        timings[key] = dt
        rebuilt.append(key)
        manifest["assets"][key] = {
            **fp,
            "blend_rel": f"assets/{key}.blend",
            "blend_kb": round(blend_path.stat().st_size / 1024.0, 1),
            "usd_rel": usd_rel,
            "usd_kb": round(usd_path.stat().st_size / 1024.0, 1) if export_usd and usd_path.exists() else None,
            "build_s": dt,
        }

    # Buildings from earlier runs go into the town too. Name those that have changed since they were built.
    out_of_date = [k for k, e in sorted(manifest["assets"].items()) if e.get("hash") != asset_fingerprint(k)["hash"]]

    # Assemble lightweight linked-library town.blend referencing individual building assets
    linked_path = out / "portolago_linked.blend"
    linked_kb = None
    if assemble_blend:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        for key in sorted(manifest["assets"]):
            entry = manifest["assets"][key]
            src = out / entry["blend_rel"]
            if not src.exists():
                continue
            col = bpy.data.collections.new(f"Link_{key}")
            scene.collection.children.link(col)
            with bpy.data.libraries.load(str(src), link=True, relative=True) as (data_from, data_to):
                data_to.objects = list(data_from.objects)
            for obj in data_to.objects:
                if obj is not None:
                    col.objects.link(obj)
        bpy.ops.wm.save_as_mainfile(filepath=str(linked_path), compress=True)
        linked_kb = round(linked_path.stat().st_size / 1024.0, 1)

    stage_path = write_usd_root_stage(out, manifest)
    manifest["linked_blend"] = linked_path.name if assemble_blend else None
    manifest["linked_blend_kb"] = linked_kb
    manifest["usd_stage"] = stage_path.name
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    return {
        "out_dir": str(out),
        "canon_version": manifest["canon_version"],
        "rebuilt": rebuilt,
        "cached_hits": cached,
        "timings_s": timings,
        "out_of_date_in_town": out_of_date,
        "linked_blend_kb": linked_kb,
        "usd_stage": str(stage_path),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_b = sub.add_parser("build", help="Incrementally build building assets + linked .blend + OpenUSD stage")
    p_b.add_argument("keys", nargs="+", help="Building keys (e.g. customs cinema townhall)")
    p_b.add_argument("--out", default=str(ROOT / "work/modular"))
    p_b.add_argument("--no-usd", action="store_true")
    p_b.add_argument("--force", action="store_true")

    p_s = sub.add_parser("status", help="Inspect modular cache manifest")
    p_s.add_argument("out_dir", nargs="?", default=str(ROOT / "work/modular"))

    args = ap.parse_args(argv)
    if args.cmd == "build":
        res = build_modular_assets(args.keys, args.out, export_usd=not args.no_usd, force=args.force)
        print(json.dumps(res, indent=2))
        sys.stdout.flush()
        os._exit(0)
    else:
        mp = Path(args.out_dir) / "manifest.json"
        if not mp.exists():
            print(json.dumps({"error": f"No manifest at {mp}"}))
            return 1
        print(mp.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
