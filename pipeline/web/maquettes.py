"""Plaster models of the Italian buildings elsewhere on Leros, for the page's list of what comes next.

    python maquettes.py out_folder [width] [samples] [name ...]

They are the study models in blender/Leros.blend, all in one white so that nobody takes them for the finished reconstructions.
The power station is made here, from two photographs in Martinoli and Perotti 1999 (p. 245) and their description: two storeys, a corner
tower, a small round link and a one-storey workshop. Its lengths are estimated from the doors."""

import sys
from math import radians
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
# Collection, where the camera stands round it (degrees from its front, up), and how much of the frame it fills
SUBJECTS = dict(
    lepida=("F2  Lepida", 64, 13, 1.05), cemetery=("D6  Temenia", 22, 8, 1.08), chapel=("D7  Temenia", 30, 11, 0.84),
    mirror=("F4  Monte Patella", 25, 27, 1.02), power=(None, 34, 9, 0.9))
TURN = {}


def plaster(name, tone, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*tone, 1), rough
    noise, bump = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump")
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 9.0, 8
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.12, 0.03
    l.new(noise.outputs[0], bump.inputs["Height"])
    l.new(bump.outputs[0], b.inputs["Normal"])
    return m


def sheet(rings, thick, place, name="Sheet"):
    """A flat shape with holes, thick on both sides of its plane."""
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.fill_mode, c.extrude = "2D", "BOTH", thick / 2
    for ring in rings:
        q = c.splines.new("POLY")
        q.points.add(len(ring) - 1)
        for v, (x, y) in zip(q.points, ring):
            v.co = (x, y, 0, 1)
        q.use_cyclic_u = True
    o = bpy.data.objects.new(name, c)
    me = bpy.data.meshes.new_from_object(o)
    bpy.data.objects.remove(o)
    return me, place


def power_station():
    """The SIER station at Temenia: x along the front, the tower at the right-hand corner."""
    box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    disc = lambda x, y, r, n=48: [(x + r * np.cos(t), y + r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    flat = lambda z: Matrix.Translation((0, 0, z))
    front = lambda y: Matrix.Translation((0, y, 0)) @ Matrix.Rotation(radians(90), 4, "X")
    side = lambda x: Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(radians(90), 4, "Z") @ Matrix.Rotation(radians(90), 4, "X")
    out = []
    add = lambda rings, thick, place: out.append(sheet(rings, thick, place))
    wide, deep, high, tower, top = 13.6, 7.4, 7.6, 3.65, 10.9
    # The main block, its windows, and the tower standing up out of its corner
    windows = [box(x, 1.25, x + 1.75, 3.15) for x in (0.9, 3.5, 6.1, 8.0)][:3] + [box(x, 4.65, x + 1.75, 5.95) for x in (0.9, 3.5, 6.1)]
    add([[(0, 0), (wide, 0), (wide, top), (wide - tower, top), (wide - tower, high), (0, high)]] + windows + [box(wide - 2.3, 0.05, wide - 1.28, 2.6), box(wide - 2.3, 4.05, wide - 1.28, 5.85), disc(wide - tower / 2, 8.35, 0.62)], 0.35, front(0.175))
    add([[(0.36, 0), (deep - 0.36, 0), (deep - 0.36, high), (tower, high), (tower, top), (0.36, top)], disc(tower / 2, 8.35, 0.62), box(4.6, 1.25, 6.2, 3.15), box(4.6, 4.65, 6.2, 5.95)], 0.35, side(wide - 0.175))
    add([box(0.36, 0, deep - 0.36, high)], 0.35, side(0.175))
    add([[(0, 0), (wide, 0), (wide, high), (0, high)]], 0.35, front(deep - 0.175))
    add([box(0.36, high - 0.2, tower - 0.36, top)], 0.35, side(wide - tower + 0.175))
    add([box(wide - tower, high - 0.2, wide - 0.36, top)], 0.35, front(tower - 0.175))
    for z in (0.15, 3.75, high - 0.25):
        add([box(0.3, 0.3, wide - 0.3, deep - 0.3)], 0.2, flat(z))
    add([box(wide - tower + 0.1, 0.1, wide - 0.1, tower - 0.1)], 0.2, flat(top - 0.2))
    # Copings, the balcony and its rail
    ring = lambda x0, y0, x1, y1, z: add([box(x0 - 0.07, y0 - 0.07, x1 + 0.07, y1 + 0.07), box(x0 + 0.32, y0 + 0.32, x1 - 0.32, y1 - 0.32)], 0.11, flat(z))
    ring(0, 0, wide - tower - 0.08, deep, high + 0.05)
    ring(wide - tower, 0, wide, tower, top + 0.05)
    add([box(0.5, -0.95, wide - 1.05, 0.05)], 0.34, flat(3.88))
    for z in (4.5, 4.95):
        add([box(0.55, -0.92, wide - 1.1, -0.87)], 0.05, flat(z))
        add([box(wide - 1.15, -0.92, wide - 1.1, 0.0)], 0.05, flat(z))
    for x in np.linspace(0.6, wide - 1.12, 8):
        add([box(x - 0.022, -0.92, x + 0.022, -0.87)], 0.95, flat(4.5))
    # The sockets: a deep round recess with a rim and four holes with rims of their own
    for place, u, sign in ((front, wide - tower / 2, 1), (side, tower / 2, -1)):
        at = lambda d: place(d * sign if sign > 0 else wide + d * -1)
        add([disc(u, 8.35, 0.70), disc(u, 8.35, 0.60)], 0.46, at(0.16))
        add([disc(u, 8.35, 0.63)] + [disc(u + a, 8.35 + b, 0.055, 20) for a in (-0.19, 0.19) for b in (-0.18, 0.18)], 0.06, at(0.33))
        for a in (-0.19, 0.19):
            for b in (-0.18, 0.18):
                add([disc(u + a, 8.35 + b, 0.105, 24), disc(u + a, 8.35 + b, 0.055, 20)], 0.12, at(0.27))
    # The round link and the workshop
    add([disc(wide + 0.8, 5.0, 1.55)], 3.0, flat(1.5))
    add([disc(wide + 0.8, 5.0, 1.62)], 0.12, flat(3.05))
    add([box(wide + 1.6, 3.4, wide + 10.4, 9.0)], 4.1, flat(2.05))
    add([box(wide + 1.53, 3.33, wide + 10.47, 9.07)], 0.12, flat(4.15))
    return out


def main(folder, width=1600, samples=96, only=()):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "blender" / "Leros.blend"))
    wanted = {k: next(c for c in bpy.data.collections if c.name.startswith(v[0])) for k, v in SUBJECTS.items() if v[0] and (not only or k in only)}
    data = {k: [(o.data.copy(), o.matrix_world.copy()) for o in c.all_objects if o.type == "MESH" and len(o.data.polygons)] for k, c in wanted.items()}
    if not only or "power" in only:
        data["power"] = power_station()
    scene = bpy.context.scene
    bpy.data.batch_remove([o for o in bpy.data.objects])
    white, dark, card = plaster("Plaster", (0.87, 0.82, 0.73)), plaster("Openings", (0.34, 0.30, 0.25)), plaster("Card", (0.64, 0.55, 0.42))
    ground = bpy.data.objects.new("Ground", bpy.data.meshes.new("Ground"))
    # A sheet of card on the table, turned up all round so that no edge shows: radii and heights in units of the model's size
    rings = [(0.01, 0)] + [(5 + 4 * np.sin(t), 4 - 4 * np.cos(t)) for t in np.linspace(0, np.pi / 2, 24)] + [(9, 9)]
    ground.data.from_pydata([(a * np.cos(t), a * np.sin(t), z) for a, z in rings for t in np.linspace(0, 2 * np.pi, 96, endpoint=False)], [],
                            [(i * 96 + j, i * 96 + (j + 1) % 96, (i + 1) * 96 + (j + 1) % 96, (i + 1) * 96 + j) for i in range(len(rings) - 1) for j in range(96)])
    ground.data.shade_smooth()
    ground.visible_shadow = False
    scene.collection.objects.link(ground)
    ground.data.materials.append(card)
    sun, cam = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")), bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    for o in (sun, cam):
        scene.collection.objects.link(o)
    sun.data.energy, sun.data.angle, sun.data.color = 4.6, radians(4.0), (1.0, 0.93, 0.82)
    scene.camera, scene.world = cam, bpy.data.worlds.new("Room")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (1.0, 0.97, 0.93, 1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.36
    r = scene.render
    r.engine, r.film_transparent, r.resolution_x, r.resolution_y, r.resolution_percentage = "CYCLES", False, width, width * 3 // 4, 100
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGB"
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.device = samples, True, "CPU"
    scene.view_settings.view_transform, scene.view_settings.exposure = "AgX", 0.55
    for key, parts in data.items():
        made = []
        for me, place in parts:
            glass = [("glass" in (s.name.lower() if s else "") or "dark" in (s.name.lower() if s else "") or "void" in (s.name.lower() if s else "")) for s in me.materials] or [False]
            me.materials.clear()
            for g in glass:
                me.materials.append(dark if g else white)
            o = bpy.data.objects.new(key, me)
            o.matrix_world = place
            scene.collection.objects.link(o)
            made.append(o)
        bpy.context.view_layer.update()
        p = np.array([o.matrix_world @ v.co for o in made for v in o.data.vertices])
        lo, hi = np.percentile(p, 0.2, 0), np.percentile(p, 99.8, 0)
        middle, size = Vector((lo + hi) / 2), float(np.linalg.norm((hi - lo)[:2]))
        ground.location, ground.scale = (middle.x, middle.y, lo[2]), (size,) * 3
        _, way, up, fill = SUBJECTS[key]
        way = radians(TURN.get(key, 0) + way)
        out = Vector((np.sin(way), -np.cos(way), np.tan(radians(up)))).normalized()
        cam.data.lens = 70
        d = max(size, (hi - lo)[2] * 1.6) * 70 / 36 * 1.0 / fill
        cam.location = middle + out * d
        cam.rotation_euler = (middle + Vector((0, 0, -0.04 * size)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sun.rotation_euler = (radians(57), 0, way + radians(-58))
        r.filepath = str(folder / f"{key}.png")
        bpy.ops.render.render(write_still=True)
        bpy.data.batch_remove(made)
        print("MAQUETTE", key, [round(float(v), 1) for v in hi - lo], flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], int(a[1]) if len(a) > 1 else 1600, int(a[2]) if len(a) > 2 else 96, a[3:])
