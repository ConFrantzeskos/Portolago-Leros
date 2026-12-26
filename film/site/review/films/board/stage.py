"""Common setup for small studies on the production Mac. Use the CPU only."""
from pathlib import Path
import sys
from math import sin, cos, pi, radians, sqrt
import random
import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image

root=Path(__file__).resolve().parents[5]
out=root/'work/tower'
sys.path.insert(0,str(root/'pipeline/vision'))
import materials as m
import life, light, develop, shoot

bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.threads_mode,s.render.threads='FIXED',3
s.render.compositor_device=s.cycles.device='CPU'
shoot.quality(s,640,48)
s.cycles.denoising_use_gpu=False
m.ASSETS=root.parent/'repo/work/vision/assets'
sky=out/'skies'
out.mkdir(exist_ok=True,parents=True)
light.setup(s,sky)
def daylight(hour,turn=0,day='1938-06-12',skyname='blue',sun=1):
    assert all((sky/(light.SKIES[skyname]+ext)).is_file() for ext in ('.json','_nosun.hdr','_rim.json'))
    light.light(s,day,hour,skyname,turn=turn,sun=sun)

def link(o):
    s.collection.objects.link(o)
    return o

def lamp(pos,power,radius=.15,colour=(1,.45,.15)):
    data=bpy.data.lights.new('Reflected light','POINT')
    data.energy,data.color,data.shadow_soft_size=power,colour,radius
    o=link(bpy.data.objects.new('Light',data))
    o.location=pos
    return o

def emit(name,colour,strength):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    p=mat.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*colour,1)
    p.inputs['Emission Color'].default_value=(*colour,1)
    p.inputs['Emission Strength'].default_value=strength
    return mat

def draw(name,eye,target,lens,fstop=3.6,trim=.12,warmth=.32,level=False):
    shoot.aim(shoot.camera(s),Matrix(),eye,target,lens,fstop,level)
    s.render.filepath=str(out/(name+'.exr'))
    print('VIEW',name,s.cycles.device,s.cycles.samples,s.render.threads,flush=True)
    bpy.ops.render.render(write_still=True)
    im=develop.develop(shoot.read(s.render.filepath),trim=trim,warmth=warmth,colour=1.05)
    Image.fromarray(im).save(out/(name+'.jpg'),quality=96,subsampling=0)
