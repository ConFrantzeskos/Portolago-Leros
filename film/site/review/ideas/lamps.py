"""Caserma Regina, the same passage with all twelve bulbs, nine, or three shades removed. CPU only."""
from pathlib import Path
import os
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[4]
out = ROOT/'work/regina'
out.mkdir(parents=True,exist_ok=True)
os.environ['NUMBA_NUM_THREADS'] = '3'
sys.path.insert(0, str(ROOT/'pipeline/vision'))
import bpy
from PIL import Image
import regina
import rooms
import materials
import town
import farm
import shoot
import light
import develop

materials.ASSETS = town.ASSETS = Path(sys.argv[1]).resolve()
sky = materials.ASSETS/'skies'
view = regina.VIEWS['passage']
for suffix in ('.json','_nosun.hdr'):
    assert (sky/(light.SKIES[view['sky']]+suffix)).is_file()

full = regina.lamp
regina.square = lambda *args: None   # The garden across the street is outside both tests.
exposure = None
for name,limit in [('twelve',-30),('nine',-17),('unlit',-17)]:
    if len(sys.argv)>2 and name not in sys.argv[2:]:
        continue
    start = monotonic()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.threads_mode,scene.render.threads = 'FIXED',3
    scene.render.compositor_device = scene.cycles.device = 'CPU'
    shoot.quality(scene,1280,32)
    placed=[]
    def lamp(o,x,*args):
        if x > limit:
            placed.append(x)
            full(o,x,*args)
        elif name == 'unlit':
            if 'off' not in o.mats:
                o.mats['off'] = rooms.opal('Bulb in daylight', day=0.)
            before=len(o.soft.m)
            full(o,x,*args)
            o.soft.m[before:]=[o.soft.slot('off')]*(len(o.soft.m)-before)
    regina.lamp = lamp
    group,mats,bodies=regina.build()
    assert len(placed) == (12 if name=='twelve' else 9)
    frame=town.matrix(regina.SITES['regina'])
    frame.translation=(0,0,0)
    for ob in scene.objects:
        if ob.parent is None:
            ob.matrix_world=frame@ob.matrix_world
    bpy.context.view_layer.update()
    spec=farm.view(dict(regina=dict(views=regina.VIEWS,matrix=[list(row) for row in frame])),'regina','passage')
    light.setup(scene,sky)
    rgb=farm.one(scene,spec,0,1280,32,out/name)
    if exposure is None:
        exposure=develop.meter(rgb) if name=='twelve' else 8.0
    image=develop.develop(rgb, exposure)
    Image.fromarray(image).save(out/(name+'.jpg'),quality=94,subsampling=0)
    print(name, placed, exposure, monotonic()-start, flush=True)
