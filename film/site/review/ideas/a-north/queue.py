"""Create one-frame Movie Render Queue presets without drawing or editing maps."""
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


for view in ('an_living', 'an_porch'):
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
        settings(q, ue.MoviePipelineAntiAliasingSetting, temporal_sample_count=samples, spatial_sample_count=1,
                 override_anti_aliasing=True, anti_aliasing_method=ue.AntiAliasingMethod.AAM_NONE,
                 engine_warm_up_count=32, render_warm_up_count=32, use_camera_cut_for_warm_up=False)
        lib.save_loaded_asset(q, only_if_is_dirty=False)
        unreal_path = q.get_path_name()
        ue.log(f'ANORTH QUEUE {unreal_path} {samples} samples')
