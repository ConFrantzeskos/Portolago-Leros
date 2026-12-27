"""Camera-only adapter for a saved Mercato level and a fresh LevelSequence.
No top-level editor calls. The runner supplies the active world, a clean
sequence, the matching base version and, for calibration only, a marker material.
Nothing is opened, replaced, saved, queued or rendered by this module.
"""

import math


def preflight(shot, version):
    if shot["base"]["version"] != version:
        raise ValueError("The camera and building need the same base")
    base = shot["base"]
    origin = shot["origin_ENU_m"]
    model = [r[3] for r in base["model_matrix"][:3]]
    sheet = [r[3] for r in base["camera_matrix"][:3]]
    if (
        origin != base["grid"]
        or origin != model
        or len(origin) != 3
        or any(
            not math.isclose(x - y, d, rel_tol=0, abs_tol=1e-7)
            for x, y, d in zip(sheet, origin, (-0.0265, 0.0369, -0.3163), strict=True)
        )
    ):
        raise ValueError("Camera and model origins are out of step")
    if (
        shot["shot"] != "market-3-ring"
        or shot["size"] != [1920, 1080]
        or shot["film_width_mm"] != 36
    ):
        raise ValueError("Unexpected camera package")
    if shot["pictures"] != 240 or shot["pictures_a_second"] != 24:
        raise ValueError("Expected 240 samples at 24 fps")
    cameras = shot["camera"]
    if [c["picture"] for c in cameras] != list(range(240)):
        raise ValueError("Missing, duplicate or unordered camera keys")
    for c in cameras:
        if c["lens_mm"] != 24 or c["pitch"] != 0 or c["roll"] != 0:
            raise ValueError("Review the new optics before using the fixed setup")
        if not all(
            math.isfinite(x)
            for x in [*c["place"], *c["turn"], c["picture_moved_up_mm"], c["yaw"]]
        ):
            raise ValueError("Invalid pose")
        if (
            len(c["place"]) != 3
            or len(c["turn"]) != 4
            or abs(math.hypot(*c["turn"]) - 1) > 1e-6
        ):
            raise ValueError("Invalid translation or rotation")
        x, y, z, w = c["turn"]
        if (
            abs(x) + abs(y) > 1e-7
            or abs(2 * math.degrees(math.atan2(z, w)) - c["yaw"]) > 0.0001
        ):
            raise ValueError("Yaw and quaternion disagree")
        # The existing CineCamera setup uses one filmback. Keep the measured
        # per-frame shifts in the data, and bound this approximation in pixels.
        delta = abs(c["picture_moved_up_mm"] - cameras[0]["picture_moved_up_mm"])
        if delta * shot["size"][0] / shot["film_width_mm"] > 0.02:
            raise ValueError("Filmback offset now needs animation")
    refs = {}
    for mark in shot["check_the_camera"]:
        if (
            len(mark["place"]) != 3
            or len(mark["falls_on_pixel"]) != 2
            or not all(
                math.isfinite(x) for x in [*mark["place"], *mark["falls_on_pixel"]]
            )
        ):
            raise ValueError("Invalid reference point")
        key = mark["picture"], mark["what"]
        if key in refs:
            raise ValueError("Duplicate marker")
        refs[key] = mark["place"]
    positions = {name: xyz for (f, name), xyz in refs.items() if f == 0}
    if len(positions) != 5 or refs != {
        (f, k): p for f in (0, 119, 120, 239) for k, p in positions.items()
    }:
        raise ValueError("All four checks need the same five fixed markers")
    return positions


def attach(ue, world, seq, shot, *, version, marker_material=None):
    """Attach to the current saved world. Use a separate empty level for marks.
    The caller keeps the sequence and saves the level after checking the binding.
    """
    positions = preflight(shot, version)
    if not world.get_path_name().startswith(
        "/Game/"
    ) or not ue.EditorAssetLibrary.does_asset_exist(
        world.get_path_name().split(".")[0]
    ):
        raise ValueError("Save the level under its final name and load it first")
    if seq.get_bindings() or seq.get_tracks():
        raise ValueError("Expected an empty sequence")
    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    sphere = None
    if marker_material is not None:
        sphere = ue.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Sphere")
        if sphere is None:
            raise RuntimeError("Missing check mesh")
    rows = shot["camera"]
    first = rows[0]
    n = len(rows)
    seq.set_display_rate(ue.FrameRate(shot["pictures_a_second"], 1))
    seq.set_playback_start(0)
    seq.set_playback_end(n)

    def rot(row):
        return ue.Quat(*row["turn"]).rotator()

    actor = actors.spawn_actor_from_class(
        ue.CineCameraActor, ue.Vector(*first["place"]), rot(first)
    )
    actor.set_actor_label("Mercato ring camera")
    camera = actor.get_cine_camera_component()
    fb = camera.get_editor_property("filmback")
    w = shot["film_width_mm"]
    fb.set_editor_property("sensor_width", float(w))
    fb.set_editor_property("sensor_height", w * shot["size"][1] / shot["size"][0])
    fb.set_editor_property("sensor_vertical_offset", first["picture_moved_up_mm"])
    camera.set_editor_property("filmback", fb)
    lens = camera.get_editor_property("lens_settings")
    lens.set_editor_property("min_focal_length", 4.0)
    lens.set_editor_property("max_focal_length", 1000.0)
    camera.set_editor_property("lens_settings", lens)
    camera.set_editor_property("current_focal_length", first["lens_mm"])
    focus = camera.get_editor_property("focus_settings")
    focus.set_editor_property("focus_method", ue.CameraFocusMethod.DISABLE)
    camera.set_editor_property("focus_settings", focus)
    binding = seq.add_possessable(actor)
    section = binding.add_track(ue.MovieScene3DTransformTrack).add_section()
    section.set_range(0, n)
    channels = section.get_all_channels()
    if len(channels) < 9:
        raise RuntimeError("Need nine transform channels")
    for c in rows:
        r = rot(c)
        values = (*c["place"], r.roll, r.pitch, r.yaw, 1.0, 1.0, 1.0)
        for channel, v in zip(channels[:9], values, strict=True):
            channel.add_key(
                ue.FrameNumber(c["picture"]),
                v,
                interpolation=ue.MovieSceneKeyInterpolation.LINEAR,
            )
    cut = seq.add_track(ue.MovieSceneCameraCutTrack).add_section()
    cut.set_range(0, n)
    cut.set_camera_binding_id(seq.get_binding_id(binding))
    if not seq.locate_bound_objects(binding, world):
        raise RuntimeError("Camera binding is empty")
    if sphere is not None:
        # Engine sphere has a radius of 50 cm. The original ship markers
        # would obscure each other in the court.
        scale = shot["marker_radius_cm"] / 50.0
        for name, xyz in positions.items():
            m = actors.spawn_actor_from_class(
                ue.StaticMeshActor, ue.Vector(*xyz), ue.Rotator()
            )
            c = m.static_mesh_component
            c.set_mobility(ue.ComponentMobility.MOVABLE)
            c.set_static_mesh(sphere)
            c.set_material(0, marker_material)
            m.set_actor_scale3d(ue.Vector(scale, scale, scale))
            m.set_actor_label("Check " + name)
    return actor
