"""Repeat the disputed stations on both prints with the ruins switched off.
From root with Blender Python, pass town.blend and an output directory.
For E119 samples undo the 4x resize in both axes, including half-pixel centres.
"""
import csv
import os
from pathlib import Path
import sys
from square_rays_29 import frame, bpy, Vector, np, bench, canon


def columns(cam):
    if cam == "hotel-1938":
        for x in (5920, 6560, 7100, 7660):
            yield "E119", x, (x+.5)/4-.5, 948, 1009
        return
    for x in (50, 300, 585, 710, 820, 1365, 2400, 2950, 3050, 3200):
        yield "E119", x, (x+.5)/4-.5, 281 if x < 2000 else 340, 357 if x < 2000 else 389
    for x in (6, 7, 12.5, 19, 30, 39, 50, 65, 68.5, 75, 80, 90.5, 92, 105, 125, 140, 146, 154,
              161, 167, 174, 178, 180, 190, 197, 204, 205, 210, 221, 228, 243,
              251, 262, 270, 287, 302, 310, 330, 341, 349, 362, 365, 372, 378, 380,
              388, 404, 429, 443, 461, 478, 491, 501, 520):
        yield "native", x, x, 265, 363


def main(src, dst):
    bpy.ops.wm.open_mainfile(filepath=str(Path(src).resolve()), load_ui=False)
    scene = bpy.context.scene
    # In memory only. The bare town also contains the post-raid remains.
    removed = [o for o in scene.objects if o.name.startswith("Scar • ")]
    print("Omitted", [o.name for o in removed])
    for o in removed:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    with (Path(dst)/"repeat.csv").open("w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow("camera reading column x y object material E N z normal_z".split())
        for name in ("square", "hotel-1938"):
            c = bench.camera(name)
            eye = np.array([c[k] for k in ("east", "north", "height")])
            f, right, up = frame(c)
            for kind, col, x, low, high in columns(name):
                for y in np.arange(low, high, .25):
                    aim = f*c["focal"]+(x-c["centre"][0])*right - (y-c["centre"][1])/c.get("stretch",1)*up
                    yes, q, normal, i, ob, _ = scene.ray_cast(graph, Vector(eye), Vector(aim).normalized(), distance=170)
                    if not yes:
                        continue
                    me = ob.evaluated_get(graph).data
                    surface = me.materials[me.polygons[i].material_index].name if me.materials and i>=0 else ""
                    w.writerow([name, kind, col, x, y, ob.name, surface, *[round(z, 5) for z in q], round(normal.z, 4)])

    # Extend the profiles through all the risers. v is measured after
    # the survey correction, not the dimension on the original drawing.
    with (Path(dst)/"foyer.csv").open("w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow("house u v object material E N z normal_z".split())
        for u in (-7.88, -6.40, -9.40):
            for v in np.arange(23., 30.4, .01):
                xy, = canon.on_grid("cinema", [(u, v)])
                yes, q, normal, i, ob, _ = scene.ray_cast(graph, Vector((*xy, 2.55)), Vector((0, 0, -1)), distance=3.5)
                assert yes
                me = ob.evaluated_get(graph).data
                surface = me.materials[me.polygons[i].material_index].name if me.materials and i>=0 else ""
                w.writerow(["cinema", u, round(v, 4), ob.name, surface, *[round(z, 5) for z in q], round(normal.z, 4)])


if __name__ == "__main__":
    main(*sys.argv[1:])
    os._exit(0)
