"""Build A North without a town file. Run from the clone with Blender's Python.

../bl/bin/python film/site/review/ideas/a-north/export.py work/a-north ../repo/work/vision/assets
No rendering, downloads or changes to the source sheets or shared scans.
"""
import json
import math
import os
from pathlib import Path
import struct
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
VISION = HERE.parents[4] / "pipeline" / "vision"
OUT = Path(sys.argv[1]).resolve()
ASSETS = Path(sys.argv[2]).resolve()
OUT.mkdir(exist_ok=True, parents=True)
tempfile.tempdir = str(OUT)
sys.path[:0] = [str(OUT), str(HERE), str(VISION)]
# Test the exact patch offered to the builder, with a private copy of the source.
shutil.copytree(VISION / "fonts", OUT / "fonts", dirs_exist_ok=True)
for name in ("villas.py", "sets.py"):
    shutil.copyfile(VISION / name, OUT / name)
subprocess.run(["patch", "-s", "-p3", "-i", str(HERE / "cloth.patch")], cwd=OUT, check=True)

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector
# farm and town both add the production tree to the front of sys.path.
import villas
sys.path.insert(0, str(OUT))
import sets
for module in (villas, sets):
    if Path(module.__file__).resolve().parent != OUT:
        raise RuntimeError("Wrong source for " + module.__name__)
import arredi
import farm
import light
import materials
import shoot
import town
from finishes import capture, transfer

SITE = "villa-03"
MIRROR = Matrix.Diagonal((1, -1, 1))
SIZE = (1920, 1080)


def at(v):
    return list((MIRROR @ Vector(v)) * 100)


def turn(m):
    q = m.to_quaternion()
    return [q.x, q.y, q.z, q.w]


def house():
    materials.ASSETS = ASSETS
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.threads_mode, scene.render.threads = "FIXED", 3
    scene.cycles.device = "CPU"
    shoot.quality(scene, SIZE[0], 128)
    capture()
    group, mats, bodies = villas.build(SITE)
    for ob in bodies:
        town.settle(ob)
    arredi.fold_back(scene.objects)
    # Keep the surveyed rotation, remove the translation in both engines.
    m = town.matrix(villas.SITES[SITE])
    m.translation = (0, 0, 0)
    for ob in scene.objects:
        if ob.parent is None:
            ob.matrix_world = m @ ob.matrix_world
    sets.wireless(scene, m)
    linen = next(o for o in scene.objects if o.name == "Curtains and linen")
    corner = [v for v in linen.data.vertices if abs(v.co.x-23.425)<.09 and abs(v.co.y-1.975)<.09 and 1.0<v.co.z<1.37]
    assert len(corner) > 400, "The folded table corner is missing"
    radio = next(o for o in scene.objects if o.name == "Set • wireless")
    assert all(mat.name != "Washing" for mat in radio.data.materials)
    print("TABLE",len(corner),"vertices, one cloth",flush=True)
    bpy.context.view_layer.update()
    shoot.lamps(scene, 0.0)
    views = {key: v for key, v in villas.VIEWS.items() if key.startswith("an-")}
    sites = {SITE: dict(views=views, matrix=[list(row) for row in m])}
    scene["sites"] = json.dumps(sites)
    # light.prepare can write a sky cache. Never point it at a shared cache
    # unless the required files exist already.
    sky = ASSETS / "skies"
    for ext in (".json", "_nosun.hdr"):
        f = sky / (light.SKIES[views["an-living"]["sky"]] + ext)
        if not f.is_file():
            raise FileNotFoundError(f)
    light.setup(scene, sky)
    return scene, sites


def lens(scene, sites, name):
    spec = farm.view(sites, SITE, name)
    shoot.show(spec["name"], SITE)
    up, az = light.light(scene, spec["day"], spec["hour"], spec["sky"])
    camera = shoot.camera(scene)
    frame = Matrix(sites[SITE]["matrix"])
    _, eye, focus, lens_mm = spec["keys"][0]
    shoot.aim(camera, frame, eye, focus, lens_mm, 0, spec["level"])
    bpy.context.view_layer.update()
    sun = bpy.data.objects["Sun"]
    toward = MIRROR @ sun.matrix_world.to_3x3().col[2]
    matrix = camera.matrix_world
    ahead, vertical = MIRROR @ -matrix.to_3x3().col[2], MIRROR @ matrix.to_3x3().col[1]
    markers = []
    for tag, p in (("aim", focus), ("rod", (21.85, 3.8, 3.32)), ("table", (24.25, 2.45, 1.36)),
                   ("jamb", (15.08, 5.4, 0.6)), ("sill", (14.5, 5.4, 1.6))):
        v = frame @ Vector(p)
        x, y, z = world_to_camera_view(scene, camera, v)
        if z > 0 and 0 < x < 1 and 0 < y < 1:
            markers.append(dict(name=tag, place=at(v), pixel=[x * SIZE[0], (1 - y) * SIZE[1]]))
    return dict(place=at(matrix.translation), turn=turn(Matrix((ahead, vertical.cross(ahead), vertical)).transposed()),
                lens_mm=lens_mm, up_mm=camera.data.shift_y * 36, sensor_mm=[36, 20.25], trim=spec["trim"],
                sun=dict(day=spec["day"], hour=spec["hour"], sky=spec["sky"], elevation=up, bearing=az,
                         comes_from=list(toward), rgb=list(sun.data.color), angle=math.degrees(sun.data.angle),
                         energy=sun.data.energy), check=markers)


def export(scene, cameras):
    meshes = OUT / "meshes"
    meshes.mkdir(exist_ok=True)
    actors, originals = [], {}
    items = sorted((o for o in scene.objects if o.type == "MESH" and not o.hide_render), key=lambda o: o.name)
    for o in items:
        key, _ = originals.setdefault(o.data, (f"AN_{len(originals):03d}", o))
        where, rotation, scale = o.matrix_world.decompose()
        actors.append(dict(name=o.name, mesh=key, source=o.data.name, place=at(where), scale=list(scale),
                           turn=turn(MIRROR @ rotation.to_matrix() @ MIRROR)))
    # Keep only one representative of each linked data block, at local origin.
    meshes_by_key, unique, alias = {}, {}, {}
    for me, (key, o) in originals.items():
        o.matrix_world = Matrix.Identity(4)
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        name = me.name
        transfer(me, OUT)
        glb = meshes / (key + ".glb")
        bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", use_selection=True, export_apply=True,
                                  export_animations=False, export_morph=False, export_materials="EXPORT", export_yup=True)
        with glb.open("rb") as f:
            magic, version, length, count, kind = struct.unpack("<4sIII4s", f.read(20))
            assert magic == b"glTF" and version == 2 and length == glb.stat().st_size and kind == b"JSON"
            doc = json.loads(f.read(count))
            # Some furniture is built a second time instead of linked. Collapse
            # only if the entire payload and material assignments agree.
            signature = (f.read(), json.dumps([doc["accessors"], doc["bufferViews"],
                                              doc["materials"], doc["meshes"][0]["primitives"]], sort_keys=True))
        if signature in unique:
            alias[key] = unique[signature]
            glb.unlink()
            continue
        unique[signature] = key
        assert len(doc["meshes"]) == 1
        primitives = doc["meshes"][0]["primitives"]
        faces = sum(doc["accessors"][sub["indices"]]["count"] // 3 for sub in primitives)
        assert faces and all("material" in sub for sub in primitives)
        meshes_by_key[key] = dict(name=name, triangles=faces, materials=[m["name"] for m in doc["materials"]])
    for actor in actors:
        actor["mesh"] = alias.get(actor["mesh"], actor["mesh"])
    manifest = dict(cameras=cameras, size=SIZE, meshes=meshes_by_key, actors=actors)
    (OUT / "house.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    print("HOUSE", len(actors), "actors", len(meshes_by_key), "meshes", sum(m["triangles"] for m in meshes_by_key.values()), "triangles")


if __name__ == "__main__":
    scene, sites = house()
    views = {name: lens(scene, sites, name) for name in ("an-porch", "an-living")}
    if "--meshes-only" not in sys.argv:
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "house.blend"), relative_remap=False)
    print("VIEWS", views)
    if "--blend-only" not in sys.argv:
        export(scene, views)
