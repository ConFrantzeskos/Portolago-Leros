"""Unreal Python commandlet for the two A North views. Run inside the BUSY guard.

ANORTH must be the absolute path of the export. The default destination is
/Game/ANorth. A repeat uses the saved meshes and scenes. For a new trial give
ANORTH_TRIAL a fresh short name. Existing maps are never overwritten.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import time

import unreal

OUT = Path(os.environ["ANORTH"]).resolve(strict=True)
DATA = json.loads((OUT / "house.json").read_text())
TRIAL = os.getenv("ANORTH_TRIAL", "ANorth")
if not re.fullmatch(r"ANorth(_[A-Za-z0-9]+)?", TRIAL):
    raise ValueError("Use ANorth or ANorth_suffix")
ROOT = "/Game/" + TRIAL
LIB = unreal.EditorAssetLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
LEVEL = unreal.EditorLoadingAndSavingUtils
SPAWN = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class
MOVING = unreal.ComponentMobility.MOVABLE
V = unreal.Vector


def say(*parts):
    unreal.log("ANORTH " + " ".join(map(str, parts)))


def rotation(q):
    return unreal.Quat(*q).rotator()


def set_props(obj, **props):
    for key, value in props.items():
        obj.set_editor_property(key, value)


def get_mesh(key):
    glb = OUT / "meshes" / (key + ".glb")
    # Reuse the first import only for identical input. Some window leaves
    # changed between the export and the first finished frame.
    digest = hashlib.sha256(glb.read_bytes()).hexdigest()
    previous = OUT / "previous.json"
    old = json.loads(previous.read_text()) if previous.is_file() else {}
    revision = "" if old.get(key) == digest else "_" + digest[:12]
    target = f"{ROOT}/Meshes/{key}{revision}"
    start = time.monotonic()
    if not LIB.does_directory_exist(target):
        task = unreal.AssetImportTask()
        set_props(task, filename=str(glb), destination_path=target, automated=True, save=True, replace_existing=False)
        TOOLS.import_asset_tasks([task])
    assets = (LIB.load_asset(path) for path in LIB.list_assets(target, recursive=True))
    found = [obj for obj in assets if isinstance(obj, unreal.StaticMesh)]
    if len(found) != 1:
        raise RuntimeError(f"{key}: expected one mesh in {target}, got {len(found)}")
    mesh = found[0]
    nanite = mesh.get_editor_property("nanite_settings")
    if nanite.get_editor_property("enabled"):
        nanite.set_editor_property("enabled", False)
        mesh.set_editor_property("nanite_settings", nanite)
        LIB.save_loaded_asset(mesh)
    slots = mesh.get_editor_property("static_materials")
    missing = [str(slot.material_slot_name) for slot in slots if not slot.material_interface]
    if not slots or missing:
        raise RuntimeError(f"{key}: empty material slots {missing}")
    say(key, DATA["meshes"][key]["name"], mesh.get_num_triangles(0), "triangles", len(slots),
        "finishes", round(time.monotonic() - start, 2), "seconds")
    return mesh


def populate(meshes):
    for row in DATA["actors"]:
        actor = SPAWN(unreal.StaticMeshActor, V(*row["place"]), rotation(row["turn"]))
        actor.set_actor_label(row["name"])
        part = actor.static_mesh_component
        part.set_mobility(MOVING)
        part.set_static_mesh(meshes[row["mesh"]])
        actor.set_actor_scale3d(V(*row["scale"]))
        if row["name"] == "Glazing":
            # As in materials.glass, window glass passes direct sunlight.
            part.set_editor_property("cast_shadow", False)


def camera(view):
    actor = SPAWN(unreal.CineCameraActor, V(*view["place"]), rotation(view["turn"]))
    cam = actor.get_cine_camera_component()
    filmback = cam.get_editor_property("filmback")
    w, h = view["sensor_mm"]
    set_props(filmback, sensor_width=float(w), sensor_height=float(h), sensor_vertical_offset=view["up_mm"])
    lens = cam.get_editor_property("lens_settings")
    set_props(lens, min_focal_length=4.0, max_focal_length=1000.0)
    focus = cam.get_editor_property("focus_settings")
    set_props(focus, focus_method=unreal.CameraFocusMethod.DISABLE)
    set_props(cam, filmback=filmback, lens_settings=lens, current_focal_length=float(view["lens_mm"]), focus_settings=focus)
    say("lens", cam.get_editor_property("current_focal_length"), "offset", filmback.get_editor_property("sensor_vertical_offset"))
    return actor


def morning(sun):
    direction = V(*(-v for v in sun["comes_from"]))
    actor = SPAWN(unreal.DirectionalLight, V(0, 0, 5000), unreal.MathLibrary.conv_vector_to_rotator(direction))
    beam = actor.get_component_by_class(unreal.DirectionalLightComponent)
    beam.set_mobility(MOVING)
    beam.set_intensity(100000.0)
    beam.set_light_color(unreal.LinearColor(*sun["rgb"], 1.0), False)
    set_props(beam, light_source_angle=sun["angle"], atmosphere_sun_light=True)
    SPAWN(unreal.SkyAtmosphere, V(), unreal.Rotator())
    sky = SPAWN(unreal.SkyLight, V(0, 0, 5000), unreal.Rotator()).get_component_by_class(unreal.SkyLightComponent)
    sky.set_mobility(MOVING)
    set_props(sky, real_time_capture=True)
    volume = SPAWN(unreal.PostProcessVolume, V(), unreal.Rotator())
    settings = volume.get_editor_property("settings")
    for key, value in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL,
                           auto_exposure_apply_physical_camera_exposure=False, auto_exposure_bias=-14.0,
                           bloom_intensity=0.0, vignette_intensity=0.0, motion_blur_amount=0.0).items():
        set_props(settings, **{"override_" + key: True, key: value})
    set_props(volume, unbound=True, settings=settings)


def scene(name, meshes):
    tag = name.replace("-", "_")
    path, sequence = f"{ROOT}/{tag}", f"S_{tag}"
    if LIB.does_asset_exist(path) or LIB.does_asset_exist(f"{ROOT}/{sequence}"):
        if not (LIB.does_asset_exist(path) and LIB.does_asset_exist(f"{ROOT}/{sequence}")):
            raise RuntimeError(f"Partial scene at {path}. Supply a fresh ANORTH_TRIAL name.")
        say("REUSE", path)
        return
    # Save and reopen first. Otherwise the camera binding points at Untitled.
    if not LEVEL.save_map(LEVEL.new_blank_map(False), path):
        raise RuntimeError(f"Could not create {path}")
    world = LEVEL.load_map(path)
    view = DATA["cameras"][name]
    populate(meshes)
    morning(view["sun"])
    eye = camera(view)
    seq = TOOLS.create_asset(sequence, ROOT, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    seq.set_display_rate(unreal.FrameRate(24, 1))
    seq.set_playback_start(0)
    seq.set_playback_end(4)
    cut = seq.add_track(unreal.MovieSceneCameraCutTrack).add_section()
    cut.set_range(0, 4)
    binding = seq.add_possessable(eye)
    cut.set_camera_binding_id(seq.get_binding_id(binding))
    if not seq.locate_bound_objects(binding, world):
        raise RuntimeError(f"No camera bound to {sequence}")
    if not LEVEL.save_map(world, path) or not LIB.save_loaded_asset(seq):
        raise RuntimeError(f"Failed to save {path} and {sequence}")
    say("SAVED", path, sequence, len(DATA["actors"]), "actors")


meshes = {key: get_mesh(key) for key in DATA["meshes"]}
say("IMPORTED", len(meshes))
for view in ("an-living", "an-porch"):
    scene(view, meshes)
say("DONE", ROOT)
