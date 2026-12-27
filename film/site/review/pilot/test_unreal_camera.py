"""Exercise the camera adapter's calls without an editor or project."""

import json
import math
from pathlib import Path
import unittest
from unittest.mock import MagicMock, call
from types import SimpleNamespace

from unreal_camera import attach


class CameraTransfer(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("shot.json").read_text())
        self.version = self.data["base"]["version"]
        self.ue, self.world, self.seq = MagicMock(), MagicMock(), MagicMock()
        self.world.get_path_name.return_value = "/Game/Pilot/Check.Check"
        self.seq.get_bindings.return_value = []
        self.seq.get_tracks.return_value = []
        self.ue.Vector = lambda *v: v
        self.ue.FrameNumber = int
        self.ue.FrameRate = lambda n, d: (n, d)

        def quat(x, y, z, w):
            return SimpleNamespace(
                rotator=lambda: SimpleNamespace(
                    roll=0, pitch=0, yaw=2 * math.degrees(math.atan2(z, w))
                )
            )

        self.ue.Quat = quat
        self.a = self.ue.get_editor_subsystem.return_value
        self.actor = MagicMock()
        self.balls = [MagicMock() for _ in range(5)]
        self.a.spawn_actor_from_class.side_effect = [self.actor, *self.balls]
        self.binding = self.seq.add_possessable.return_value
        self.t = self.binding.add_track.return_value.add_section.return_value
        self.channels = [MagicMock() for _ in range(9)]
        self.t.get_all_channels.return_value = self.channels
        self.seq.locate_bound_objects.return_value = [self.actor]

    def build(self, glow=None):
        return attach(
            self.ue,
            self.world,
            self.seq,
            self.data,
            version=self.version,
            marker_material=glow,
        )

    def test_sequence(self):
        cam = self.build(object())
        self.assertIs(cam, self.actor)
        self.assertEqual(self.a.spawn_actor_from_class.call_count, 6)
        self.seq.set_display_rate.assert_called_once_with((24, 1))
        self.t.set_range.assert_called_once_with(0, 240)
        cut = self.seq.add_track.return_value.add_section.return_value
        cut.set_range.assert_called_once_with(0, 240)
        cut.set_camera_binding_id.assert_called_once_with(
            self.seq.get_binding_id.return_value
        )
        for c in self.channels:
            self.assertEqual(c.add_key.call_count, 240)
        for i, k in enumerate(self.data["camera"]):
            for ch, val in zip(
                self.channels, [*k["place"], 0, 0, k["yaw"], 1, 1, 1], strict=True
            ):
                r = ch.add_key.call_args_list[i]
                self.assertEqual(r.args[0], i)
                self.assertAlmostEqual(r.args[1], val, delta=0.0001)
                self.assertEqual(
                    r.kwargs["interpolation"], self.ue.MovieSceneKeyInterpolation.LINEAR
                )
        comp = cam.get_cine_camera_component.return_value
        fb = comp.get_editor_property.return_value
        fb.set_editor_property.assert_has_calls(
            [
                call("sensor_width", 36.0),
                call("sensor_height", 20.25),
                call("sensor_vertical_offset", -0.1522),
            ]
        )
        for i, b in enumerate(self.balls):
            b.set_actor_scale3d.assert_called_once_with((0.03, 0.03, 0.03))
            self.assertEqual(
                self.a.spawn_actor_from_class.call_args_list[i + 1].args[1],
                tuple(self.data["check_the_camera"][i]["place"]),
            )

    def test_camera_without_markers(self):
        self.build()
        self.assertEqual(self.a.spawn_actor_from_class.call_count, 1)

    def fail_before_edit(self):
        with self.assertRaises(ValueError):
            self.build()
        self.a.spawn_actor_from_class.assert_not_called()
        self.seq.set_playback_start.assert_not_called()

    def test_stale(self):
        self.version = "other"
        self.fail_before_edit()

    def test_old_grid_same_version(self):
        self.data["origin_ENU_m"][0] += 1.4265
        self.fail_before_edit()

    def test_old_sheet_same_version(self):
        self.data["base"]["camera_matrix"][1][3] += 0.3631
        self.fail_before_edit()

    def test_invalid_value(self):
        for key in ("place", "turn", "picture_moved_up_mm", "yaw"):
            c = self.data["camera"][57]
            old = c[key]
            c[key] = [math.nan, *old[1:]] if isinstance(old, list) else math.nan
            self.fail_before_edit()
            c[key] = old

    def test_offset_needs_keys(self):
        self.data["camera"][55]["picture_moved_up_mm"] += 0.05
        self.fail_before_edit()

    def test_level_not_saved(self):
        self.ue.EditorAssetLibrary.does_asset_exist.return_value = False
        self.fail_before_edit()

    def test_sequence_in_use(self):
        self.seq.get_tracks.return_value = [object()]
        self.fail_before_edit()

    def test_empty_binding(self):
        self.seq.locate_bound_objects.return_value = []
        with self.assertRaisesRegex(RuntimeError, "binding"):
            self.build()


if __name__ == "__main__":
    unittest.main()
