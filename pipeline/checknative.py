"""Validate the packed Blender animation against the sampled camera path."""

import hashlib
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Quaternion, Vector

s = bpy.context.scene
P = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
source = Path(args[0]) if args else P.parent / "data" / "market" / "path.json"
track = json.loads(source.read_bytes())
assert len(track) == 3600
assert hashlib.sha256(source.read_bytes()).hexdigest() == s["flight_track"]
assert (
    s.frame_start,
    s.frame_end,
    s.render.fps,
    s.render.fps_base,
    s.render.resolution_x,
    s.render.resolution_y,
    s.render.resolution_percentage,
) == (1, 3600, 30, 1, 1920, 1080, 100)
assert s.camera.name.startswith("Mercato di Portolago")
assert len(s.timeline_markers) == 10 and not any(t.camera for t in s.timeline_markers)
refs = bpy.utils.blend_paths(absolute=False, packed=False)
print("Paths in sequencer", refs, flush=True)
assert all(p.startswith("//") and Path(p).name == "score.wav" for p in refs), refs
assert len(s.sequence_editor.strips) == 1 and len(bpy.data.sounds) == 1
sound = s.sequence_editor.strips[0]
assert sound.sound.packed_file and sound.frame_final_duration == 3600 and sound.frame_start == 1
sound_hash = hashlib.sha256(sound.sound.packed_file.data).hexdigest()
assert sound_hash == "89f374e26e061b3f03790fe3b9c87f02b759d1215b52b2cb0af41ef4f1c63769"
deltas = []
for ob, part in ((s.camera, "camera"), (s.camera.data, "lens"), (s, "exposure")):
    for fc in ob.animation_data.action.fcurves:
        assert len(fc.keyframe_points) == 3600
        assert all(k.interpolation == "LINEAR" for k in fc.keyframe_points)
        a = {
            "location": "eye",
            "rotation_quaternion": "quat",
            "lens": "lens",
            "view_settings.exposure": "gain",
        }[fc.data_path]
        target = np.array([r[a] for r in track]).reshape(3600, -1)[:, fc.array_index]
        if a == "gain":
            target = np.log2(target) - 0.37
        error = max(abs(fc.evaluate(j + 1) - v) for j, v in enumerate(target))
        deltas.append([fc.data_path, fc.array_index, float(error)])
        assert error < 1e-5, deltas[-1]
assert len(deltas) == 9
screens = []
for j in [
    1,
    201,
    511,
    900,
    1250,
    1290,
    1321,
    1360,
    1713,
    1962,
    2232,
    2423,
    2788,
    3021,
    3162,
    3350,
    3522,
    3600,
]:
    s.frame_set(j)
    mat = s.camera.matrix_world
    assert (mat.translation - Vector(track[j - 1]["eye"])).length < 1e-5
    r = mat.to_3x3()
    axis = Quaternion(track[j - 1]["quat"]).to_matrix().col
    assert (
        max((r.col[0] - axis[0]).length, (r.col[1] - axis[1]).length, (r.col[2] - axis[2]).length)
        < 1e-5
    )
    assert abs(s.camera.data.lens - track[j - 1]["lens"]) < 1e-5
    screens.append(j)
s.frame_set(1)
data = dict(
    status="PASS",
    movie_fps=30,
    frame_count=3600,
    sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
    track=s["flight_track"],
    error_max_per_channel=deltas,
    scene_checks=screens,
    sound_sha256=sound_hash,
    sound_frames=sound.frame_final_duration,
    markers=sorted([(a.frame, a.name) for a in s.timeline_markers]),
    external_dependencies=[],
    sequencer_references=refs,
)
print(json.dumps(data), flush=True)
