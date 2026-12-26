"""Create one-frame Movie Render Queue presets and set the sky and light limits in our own levels."""
import os
from pathlib import Path
import re
import unreal as ue

out = Path(os.environ['ANORTH']).resolve(strict=True) / 'engine'
out.mkdir(exist_ok=True)
folder = os.environ.get('ANORTH_TRIAL', 'ANorth')
assert re.fullmatch(r'ANorth(_[A-Za-z0-9]+)?', folder)
root = '/Game/' + folder
tools = ue.AssetToolsHelpers.get_asset_tools()
lib = ue.EditorAssetLibrary


def settings(queue, cls, **options):
    obj = queue.find_or_add_setting_by_class(cls)
    for key, value in options.items():
        obj.set_editor_property(key, value)


def lighting(view):
    path = root + '/' + view
    levels = ue.EditorLoadingAndSavingUtils
    if not lib.does_asset_exist(path):
        raise RuntimeError('Build the isolated flat first')
    world = levels.load_map(path)
    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem).get_all_level_actors()
    sky, = (a.get_component_by_class(ue.SkyLightComponent) for a in actors if isinstance(a, ue.SkyLight))
    volume, = (a for a in actors if isinstance(a, ue.PostProcessVolume))
    sky.set_editor_property('cubemap_resolution', 512)
    props = volume.get_editor_property('settings')
    props.set_editor_property('override_path_tracing_max_path_intensity', True)
    props.set_editor_property('path_tracing_max_path_intensity', 65504.)
    volume.set_editor_property('settings', props)
    if not levels.save_map(world, path):
        raise RuntimeError('Lighting changes did not save')
    ue.log(f"ANORTH {view} sky {sky.get_editor_property('cubemap_resolution')} intensity {props.get_editor_property('path_tracing_max_path_intensity')}")


for view in ('an_living', 'an_porch'):
    lighting(view)
    for mode, renderer, samples in [('traced', ue.MoviePipelineDeferredPass_PathTracer, 128),
                                    ('lumen', ue.MoviePipelineDeferredPassBase, 16)]:
        name = f'Q_{view}_{mode}'
        path = root + '/' + name
        if not lib.does_asset_exist(root + '/S_' + view):
            raise RuntimeError('Missing camera sequence for ' + view)
        if lib.does_asset_exist(path):
            q = lib.load_asset(path)
        else:
            q = tools.create_asset(name, root, ue.MoviePipelinePrimaryConfig, ue.MoviePipelinePrimaryConfigFactory())
        settings(q, ue.MoviePipelineOutputSetting, output_resolution=ue.IntPoint(1920,1080),
                 output_directory=ue.DirectoryPath(str(out)), file_name_format=view+'-'+mode+'.{frame_number}',
                 use_custom_playback_range=True, custom_start_frame=1, custom_end_frame=2, override_existing_output=True)
        settings(q, renderer)
        settings(q, ue.MoviePipelineImageSequenceOutput_EXR)
        settings(q, ue.MoviePipelineColorSetting, disable_tone_curve=True)
        settings(q, ue.MoviePipelineAntiAliasingSetting, temporal_sample_count=1, spatial_sample_count=samples,
                 override_anti_aliasing=True, anti_aliasing_method=ue.AntiAliasingMethod.AAM_NONE,
                 engine_warm_up_count=32, render_warm_up_count=32, use_camera_cut_for_warm_up=False)
        lib.save_loaded_asset(q, only_if_is_dirty=False)
        unreal_path = q.get_path_name()
        ue.log(f'ANORTH QUEUE {unreal_path} {samples} samples')
