"""With Blender Python, pass the bare town of 352 then an output CSV.
Which object receives each ray? For identification only, never a measurement of the print.
"""
import sys
from pathlib import Path
import csv
import os
from square_rays_29 import bpy, bench, frame, np, Vector


def run(blend, out, trial=None):
    bpy.ops.wm.open_mainfile(filepath=str(Path(blend).resolve()), load_ui=False)
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()
    samples = {
        "centre-before-the-raids": [(94.5, 384), (165, 362), (44, 379), (77, 379.5),
                                    (55.5, 415.5), (77, 415.5), (63.5, 443), (115.5, 424),
                                    (40, 455.5), (49.5, 455.5), (73, 452), (102, 516.5),
                                    (105, 387), (150, 396), (50, 410), (85, 448)],
        "street-looking-east": [(229, 144), (231, 150), (240, 160), (270, 155),
                                (380, 145), (462, 138), (493, 132), (187, 139), (164, 193)],
        "balilla-side": [(674, 1115), (857, 1091), (1026.5, 1157.5), (705, 1120),
                         (870, 1105), (1018, 1160), (1099, 1202), (1100, 1228), (1141, 1216),
                         *[(x, y) for y in (1218, 1258, 1285) for x in range(1030, 1150, 10)]]
    }
    if trial:
        samples["trial"] = samples["balilla-side"]
    with Path(out).open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("view x y object material distance E N height".split())
        for name, cells in samples.items():
            c = bench.camera(trial if name == "trial" else name)
            eye = Vector([c[k] for k in ("east", "north", "height")])
            front, right, up = frame(c)
            for x, y in cells:
                dx, dy = np.array([x, y]) - c["centre"]
                ray = front*c["focal"] + dx*right - dy*up/c.get("stretch", 1.)
                ok, p, _, face, obj, _ = scene.ray_cast(graph, eye, Vector(ray), distance=500.)
                material = ""
                if ok:
                    mesh = obj.evaluated_get(graph).data
                    if mesh.materials and 0 <= face < len(mesh.polygons):
                        material = mesh.materials[mesh.polygons[face].material_index].name
                writer.writerow([name, x, y, obj.name if ok else "", material,
                                 round((p-eye).length, 3) if ok else "",
                                 *([round(v, 3) for v in p] if ok else [""]*3)])


if __name__ == "__main__":
    run(*sys.argv[1:])
    sys.stdout.flush()
    os._exit(0)
