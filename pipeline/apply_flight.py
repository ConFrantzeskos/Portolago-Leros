"""Update only the existing camera, lens and exposure curves in a new Blender file."""

import hashlib
import json
import sys
from pathlib import Path

import bpy
import numpy as np


def apply(source, destination=None):
    scene = bpy.context.scene
    if not bpy.app.background or not scene.camera or not bpy.data.filepath:
        raise RuntimeError("Run in background mode with the animated Blender file")
    if (scene.frame_start, scene.frame_end, scene.render.fps, scene.render.fps_base) != (
        1,
        3600,
        30,
        1,
    ):
        raise ValueError("Expected the two-minute film at 30 fps")
    if destination is not None and (
        destination.suffix != ".blend" or destination.exists() or destination.is_symlink()
    ):
        raise ValueError("Choose a new .blend file")

    raw = source.read_bytes()
    rows = json.loads(raw)
    channels = {}
    for field, width in (("eye", 3), ("quat", 4), ("lens", 1), ("gain", 1)):
        values = np.array([row[field] for row in rows], dtype=np.float64)
        if width == 1:
            values = values[:, None]
        if values.shape != (3600, width) or not np.isfinite(values).all():
            raise ValueError(f"Invalid {field} samples")
        channels[field] = values
    if not np.allclose(np.linalg.norm(channels["quat"], axis=1), 1, atol=1e-6):
        raise ValueError("Expected unit rotation quaternions")
    if (channels["lens"] <= 0).any() or (channels["gain"] <= 0).any():
        raise ValueError("Lens and gain must be positive")

    edits = []
    for owner, prop, samples in (
        (scene.camera, "location", channels["eye"]),
        (scene.camera, "rotation_quaternion", channels["quat"]),
        (scene.camera.data, "lens", channels["lens"]),
        (scene, "view_settings.exposure", np.log2(channels["gain"]) - 0.37),
    ):
        for index, values in enumerate(samples.T):
            curve = owner.animation_data.action.fcurves.find(prop, index=index)
            if curve is None or len(curve.keyframe_points) != 3600:
                raise ValueError(f"Unexpected animation for {prop}[{index}]")
            coords = np.column_stack((np.arange(1, 3601), values)).astype("f")
            edits.append((curve, coords.ravel()))

    for curve, coords in edits:
        curve.keyframe_points.foreach_set("co", coords)
        curve.update()
    scene["flight_track"] = hashlib.sha256(raw).hexdigest()
    scene.frame_set(1)
    if destination is None:
        print("Updated nine curves in memory. No scene saved.")
        return
    status = bpy.ops.wm.save_as_mainfile(
        filepath=str(destination.absolute()), copy=True, compress=True, relative_remap=True
    )
    if "FINISHED" not in status:
        raise RuntimeError(f"Blender failed to save {destination}")


if __name__ == "__main__":
    arguments = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    if len(arguments) != 2:
        raise ValueError("Specify -- path.json new-film.blend after the Blender script")
    apply(Path(arguments[0]), None if arguments[1] == "--dry-run" else Path(arguments[1]))
