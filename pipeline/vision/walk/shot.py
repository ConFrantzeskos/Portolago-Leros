"""One shot of the raid handed to another engine, exactly as Blender has it.

"$BLENDER" -b -P walk/shot.py -- <raid-04> <folder> [detail=2]

Writes into the folder:
  meshes/<name>.glb   each different thing once, in metres, its colour painted on its corners
  materials.json      every paint: mean colour (linear), roughness, metal
  shot.json           the camera, and where each thing is, in every picture, in Unreal's own axes and centimetres; the bombs and
                      clouds with their second and place; the sun, the wind, the sea; and points to check the camera by

The origin is the middle of Vasilissa Olga at the sea's level. x east, y south, z up. Needs no town file. See film/site/review/two-makers.md.
"""

import json
import sys
from math import asin, atan2, degrees
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import bpy
import bmesh
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

import cloudlight
import raid as R
import shoot
from raidplan import OLGA, SEA, SHOTS, THIRD, WIND, row

FPS, WIDE, TALL = 24, 1920, 1080
MIRROR = Matrix.Diagonal((1, -1, 1))
ORIGIN = Vector((*OLGA, SEA))


def place(at):
    d = Vector(at) - ORIGIN
    return [round(d.x * 100, 2), round(-d.y * 100, 2), round(d.z * 100, 2)]


def turn(m):
    """A rotation in Unreal's axes, as x y z w."""
    q = m.to_quaternion()
    return [round(v, 7) for v in (q.x, q.y, q.z, q.w)]


def called(name):
    return "".join(c if c.isalnum() else "_" for c in name).strip("_")


def paint(o, detail):
    """Bake each corner's own colour and roughness, so that no material has to cross. Returns the mean of each paint."""
    me = o.data
    b = bmesh.new()                                                   # the engine shows a face from its front only: turn every part outward (found on the M5)
    b.from_mesh(me)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(me)
    b.free()
    if detail and len(me.polygons) < 60000:                           # patterns are painted, not modelled: they need corners to sit on
        m = o.modifiers.new("Finer", "SUBSURF")
        m.subdivision_type, m.levels, m.render_levels = "SIMPLE", detail, detail
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=m.name)
        me = o.data
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    out = {}
    layer = me.color_attributes.new("Colour", "FLOAT_COLOR", "CORNER")
    me.color_attributes.active_color = layer
    slot = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", slot)
    many = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("loop_total", many)
    slot = np.repeat(slot, many)
    undo = []
    for mat in me.materials:
        t = mat.node_tree
        b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
        end = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
        was = end.inputs["Surface"].links[0].from_socket
        e = t.nodes.new("ShaderNodeEmission")
        c = b.inputs["Base Color"]
        if c.links:
            t.links.new(c.links[0].from_socket, e.inputs["Color"])
        else:
            e.inputs["Color"].default_value = c.default_value
        t.links.new(e.outputs[0], end.inputs["Surface"])
        undo.append((t, was, end, e))
        out[mat.name] = dict(roughness=round(b.inputs["Roughness"].default_value, 2) if not b.inputs["Roughness"].links else None,
                             metal=round(b.inputs["Metallic"].default_value, 2), alpha=round(b.inputs["Alpha"].default_value, 2))
    bpy.ops.object.bake(type="EMIT", target="VERTEX_COLORS")
    a = np.empty(len(layer.data) * 4, np.float32)
    layer.data.foreach_get("color", a)
    a = a.reshape(-1, 4)
    for k, mat in enumerate(me.materials):
        of = a[slot == k]
        out[mat.name]["colour"] = [round(float(v), 4) for v in of[:, :3].mean(0)] if len(of) else None
    for t, was, end, e in undo:
        t.links.new(was, end.inputs["Surface"])
        t.nodes.remove(e)
    return out


def give(o, path):
    """One mesh at the origin, unturned, in a file of its own."""
    keep = o.matrix_world.copy()
    o.matrix_world = Matrix.Identity(4)
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True, export_apply=True, export_animations=False, export_morph=False,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT", export_yup=True)
    o.matrix_world = keep


def main(name, out, *rest):
    o = {**dict(detail=2), **dict(a.split("=", 1) for a in rest)}
    out = Path(out)
    (out / "meshes").mkdir(parents=True, exist_ok=True)
    q = next(v for v in SHOTS if v["shot"] == name)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine, s.cycles.samples, s.cycles.device = "CYCLES", 4, "CPU"
    s.render.resolution_x, s.render.resolution_y = WIDE, TALL
    s.world = bpy.data.worlds.new("Nothing")
    raid, cam = R.Raid(s), shoot.camera(s)
    pictures = int(q["seconds"] * FPS)
    eye, things, check = [], {}, []
    for f in range(pictures):
        T = q["start"] + f / FPS
        raid.at(T)
        at, to, lens = row(q, f / FPS)
        shoot.aim(cam, Matrix.Identity(4), at, to, lens, 8, abs(to[2] - at[2]) < 60)
        bpy.context.view_layer.update()
        m = cam.matrix_world.to_3x3()
        ahead, up = MIRROR @ -m.col[2], MIRROR @ m.col[1]
        side = up.cross(ahead)
        eye.append(dict(picture=f, place=place(cam.matrix_world.translation), pitch=round(degrees(asin(ahead.z)), 4), yaw=round(degrees(atan2(ahead.y, ahead.x)), 4), roll=0.0,
                        turn=turn(Matrix((ahead, side, up)).transposed()), lens_mm=round(lens, 3), picture_moved_up_mm=round(cam.data.shift_y * 36, 4)))
        for x in raid.group.objects:
            if x.type != "MESH" or x.hide_render or x.name.startswith("Foam"):
                continue
            where, spin, _ = x.matrix_world.decompose()
            mesh = "Ensign" if x.name.startswith("Ensign") else x.data.name
            things.setdefault(x.name, dict(mesh=called(x.data.name) if mesh != "Ensign" else called(x.name), pictures=[]))["pictures"].append(
                [f, *place(where), *turn(MIRROR @ spin.to_matrix() @ MIRROR)])
        if f in (0, pictures - 1):
            for ship, x in (("olga", OLGA), ("intrepid", R.INTREPID)):
                for what, ahead_ in (("bow", 45.0), ("stern", -45.0)):
                    p = R.berth(ship) @ Vector((ahead_, 0, 0))
                    u, v, _ = world_to_camera_view(s, cam, p)
                    check.append(dict(picture=f, what=f"{ship}, 45 m to the {what} of her middle, at the sea's level", place=place(p), falls_on_pixel=[round(u * WIDE, 1), round((1 - v) * TALL, 1)]))
    still = [k for k, v in things.items() if len(v["pictures"]) == pictures and all(p[1:] == v["pictures"][0][1:] for p in v["pictures"])]
    for k in still:                                                   # what never moves is said once
        things[k]["pictures"] = things[k]["pictures"][:1]
        things[k]["stays"] = True
    events = [dict(what=v["what"], cloud=v["name"], picture=round((v["start"] - q["start"]) * FPS, 1), place=place(v["at"]), size=round(v["size"], 3)) for v in R.clouds_of()
              if -60 < v["start"] - q["start"] < q["seconds"]]
    sun = cloudlight.towards()
    a = np.radians(WIND)
    paints, done = {}, set()
    for x in list(raid.group.objects):
        if x.name not in things or things[x.name]["mesh"] in done:
            continue
        done.add(things[x.name]["mesh"])
        x.hide_render = x.hide_viewport = False
        if x.data.users > 1:
            x.data = x.data.copy()                                    # painted apart from its twins
        paints.update(paint(x, int(o["detail"])))
        give(x, out / "meshes" / f"{things[x.name]['mesh']}.glb")
        print("GAVE", things[x.name]["mesh"], len(x.data.polygons), "faces", flush=True)
    (out / "materials.json").write_text(json.dumps(paints, indent=1))
    (out / "shot.json").write_text(json.dumps(dict(
        shot=name, pictures=pictures, pictures_a_second=FPS, size=[WIDE, TALL], film_width_mm=36,
        shutter="opens at the picture's own moment and stays open for half a picture", focus="everything sharp: f/8, focused on the ships",
        axes="Unreal's: x east, y south, z up, centimetres. Turns are x y z w. The origin is the middle of Vasilissa Olga at the sea's level",
        sun=dict(comes_from=[round(float(v), 5) for v in (sun[0], -sun[1], sun[2])], height_in_degrees=round(degrees(asin(sun[2])), 2)),
        wind=dict(blows_towards=[round(float(np.cos(a)), 4), round(float(-np.sin(a)), 4), 0.0], metres_a_second=2.6, at_height_m=10),
        magazine_at_picture=round((THIRD - q["start"]) * FPS, 1), camera=eye, things=things, events=events, check_the_camera=check), indent=None))
    print("SHOT", name, pictures, "pictures", len(things), "things", len(done), "meshes", len(events), "events", flush=True)


if __name__ == "__main__" and "--" in sys.argv:
    import os

    main(*sys.argv[sys.argv.index("--") + 1:])
    sys.stdout.flush()
    os._exit(0)
