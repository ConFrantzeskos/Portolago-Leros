"""Independent CPU camera check via Blender, in a fresh process.
Use market.py --blender. Does not open a town file, save or draw.
"""

import numpy as np


def sample(keys, t):
    # Cubic Bezier equivalent of the 7 evenly spaced keys. Endpoint tangents
    # are one-sided. Work in sheet coordinates before aiming Blender's camera.
    ts = np.array([k[0] for k in keys])
    assert np.allclose(np.diff(ts), ts[1] - ts[0])
    i = max(0, min(len(ts) - 2, int(np.searchsorted(ts, t)) - 1))
    u = (t - ts[i]) / (ts[i + 1] - ts[i])
    data = np.array([[*a, *b, lens] for _, a, b, lens in keys])
    prev = data[i - 1] if i > 0 else 2 * data[0] - data[1]
    after = data[i + 2] if i + 2 < len(ts) else 2 * data[-1] - data[-2]
    a, d = data[i : i + 2]
    b = a + (d - prev) / 6
    c = d - (after - a) / 6
    return (
        (1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * b + 3 * (1 - u) * u * u * c + u**3 * d
    )


def verify(j, s, marks, metres, project, worst):
    import bpy
    import shoot
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Matrix, Vector

    scene = bpy.context.scene
    assert bpy.app.background and not bpy.data.filepath
    size = np.asarray(j["size"])
    scene.render.resolution_x, scene.render.resolution_y = map(int, size)
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1.0
    camera = shoot.camera(scene)
    points = [Vector(metres(m)) for m in marks.values()]
    places = np.array([w["place"] for w in j["check_the_camera"] if w["picture"] == 0])
    errors = []
    for frame, c in enumerate(j["camera"]):
        v = sample(s["keys"], s["seconds"] * frame / (len(j["camera"]) - 1))
        shoot.aim(
            camera,
            Matrix(s["matrix"]),
            v[:3],
            v[3:6],
            float(v[6]),
            fstop=0,
            level=s["level"],
        )
        bpy.context.view_layer.update()
        uv = np.array([world_to_camera_view(scene, camera, p)[:] for p in points])
        assert np.all(uv[:, 2] > 0)
        pix = np.column_stack((uv[:, 0], 1.0 - uv[:, 1])) * size
        calc = project(j, c, places)
        errors.append(worst(pix, calc))
        checks = [
            w["falls_on_pixel"] for w in j["check_the_camera"] if w["picture"] == frame
        ]
        if checks:
            print(
                "Blender",
                frame,
                "vs UE arithmetic, vs stored tenth-pixel checks",
                np.round([errors[-1], worst(pix, np.asarray(checks))], 4),
            )
            assert worst(pix, np.asarray(checks)) < 0.4
    assert max(errors) < 0.3
    print(
        "Blender",
        bpy.app.version_string,
        "max pixels at 1080",
        round(max(errors), 5),
        "at frame",
        int(np.argmax(errors)),
    )
