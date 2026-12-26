"""The market on a possible opening night. Small CPU studies from the real market survey.

Use the three prepared qwantani_dusk_2_puresky sky files in work/tower/skies.
All new lighting, props and event dressing are staging. The model stays untouched.
"""
from pathlib import Path
from math import cos, sin, pi
import sys
import bpy
from mathutils import Matrix, Vector
from PIL import Image

root = Path(__file__).resolve().parents[5]
out = root/'work/tower'
sys.path.insert(0,str(root/'pipeline/vision'))
import light
import life
import materials
import develop
import shoot

bpy.ops.wm.open_mainfile(filepath=str(root/'blender/Market.blend'),load_ui=False,use_scripts=False)
s = bpy.context.scene
for ob in list(s.objects):
    if ob.type == 'LIGHT':
        bpy.data.objects.remove(ob,do_unlink=True)
s.render.threads_mode, s.render.threads = 'FIXED', 3
s.render.compositor_device = s.cycles.device = 'CPU'
s.render.use_compositing, s.render.use_sequencer, s.render.film_transparent = False,False,False
shoot.quality(s,640,48)
s.cycles.denoising_use_gpu = False
sky = out/'skies'
assert all((sky/(light.SKIES['dusk']+ext)).exists() for ext in ('.json','_nosun.hdr','_rim.json'))
light.setup(s,sky)
light.light(s,'2026-08-16',19.4,'dusk',sun=0)
n = s.world.node_tree.nodes
n["Background"].inputs[1].default_value *= .18
n['Tint'].inputs[7].default_value=(.26,.47,1.,1.)
n['Shade'].inputs['Saturation'].default_value=.9

amber=(1,.46,.135)
def source(name,pos,power,radius=.26,colour=amber):
    lamp=bpy.data.lights.new(name,'POINT')
    lamp.energy,lamp.color,lamp.shadow_soft_size=power,colour,radius
    o=bpy.data.objects.new(name,lamp)
    s.collection.objects.link(o)
    o.location=pos
    return o

def paint(name,rgb,emission=0):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    node=mat.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=(*rgb,1)
    if emission:
        node.inputs['Emission Color'].default_value=(*rgb,1)
        node.inputs['Emission Strength'].default_value=emission
    return mat

pane=paint("Library window",amber,2.2)
for o in list(s.objects):
    if o.type!='MESH' or not o.name.startswith(('West • portico','South • street','East • court')): continue
    d=o.data
    panes=[i for i,m in enumerate(d.materials) if m and m.name=='Pane']
    if not panes: continue
    d.materials.append(pane)
    for f in d.polygons:
        if f.material_index not in panes: continue
        x,y,z=o.matrix_world@f.center
        if 9.4<z<13.55 and o.name.startswith('South • street'):
            f.material_index=len(d.materials)-1
source('Reading room',(-18.1,-9.6,11.0),95,.38)
for x,y,z in [(-21.8,-12.95,3.95),(-18.4,-12.7,3.95),(-14.8,-13.75,3.95),(-22,-9.7,3.95),(-22,-6.4,3.95)]:
    source('Loggia',(x,y,z),17)
for x,y,z in [(-20.8,-9.8,6.1),(-17.2,-12.2,6.1),(-20.5,-5.5,6.1)]:
    source('Brick',(x,y,z),4,.55,(1,.58,.26))
source('Clock',(-22.4,-15.3,15.9),45,1.8,(1,.76,.54))
for i in range(16):
    a=2*pi*i/16
    source('Upper ring',(8*cos(a),8*sin(a),5.15),11)
    source('Shops',(10.8*cos(a+.18),10.8*sin(a+.18),3.09),13)
# A few café tables, a reading light on each and a single arc of small lamps.
# New placements for an imaginary evening. Nothing here describes the historical fittings.
materials.ASSETS = root.parent/'repo/work/vision/assets'
lit = paint("Opal glass",(1,.64,.29),16.)
cord = paint("Braid",(.05,.04,.03))
k=life.Kit()
def string(path, count):
    k.tube([path(i/64) for i in range(65)],.008,cord,6)
    for j in range(count):
        x,y,z=path((j+.5)/count)
        k.turned([(.008,.0),(.024,-.02),(.024,-.065)],cord,(x,y,z),n=8)
        k.turned([(.014,-.063),(.04,-.087),(.038,-.121),(.028,-.136),(0,-.147)],lit,(x,y,z),n=12)
for j in range(8):
    def arc(t):
        a=2*pi*(t+j+.25)/8
        return 8.965*cos(a),8.965*sin(a),4.21-.58*sin(pi*t)
    string(arc,10)
    x,y,z=arc(.5)
    source('Festoon',(x,y,z-.18),2.55,.52,(1,.64,.29))

def table(i,x,y,z):
    for o in life.cafe_table(3 if i%3 else 2, ["32574b","9d734f","375a88"][i%3],39+i,i%4==0):
        s.collection.objects.link(o)
        o.location=(x,y,z)
    k.turned([(0,0),(.06,0),(.06,.01),(.007,.018),(.007,.178)],cord,(x,y,z+.756),n=12)
    k.turned([(.064,.148),(.062,.207),(.05,.222),(0,.222)],lit,(x,y,z+.756),n=16)
    source('Tables',(x,y,z+.88),.49,.09,(1,.54,.22))

for i in range(16):
    a=(i+.5)*pi/8
    table(i,7.31*cos(a),7.31*sin(a),.013)
for i in range(5):
    table(20+i,-20.81+i*1.89,-17.2,-.14)
    table(30+i,-25.93,-13.36+i*1.96,-.14)
k.turned([(0,0),(.08,.0),(.08,.12),(.04,.15),(.04,4.86)],cord,(-27.8,-18.7,-.14),n=12)
string(lambda t:(-27.8+t*14.24,-18.7+2.9*t,4.71+.12*t-1.10*sin(pi*t)),20)
string(lambda t:(-27.8+t*3.55,-18.7+13.9*t,4.71+.12*t-1.08*sin(pi*t)),20)
s.collection.objects.link(k.object("Summer reading"))
views = {
    'tower':((-35.3,-34.8,3.15),(-16,-7.2,9.5),22.9,True),
    'reply':((-36.45,-48,10.1),(-16.4,-9,14.3),62,False),
    'court':((4.32,-9.62,1.18),(-.91,2.4,4.39),18,False),
    'supper':((-5.15,-7.55,1.07),(-2,6,2.5),23,False),
    'clock':((-19.3,-46.1,8.2),(-17.46,-10.6,12.88),65,False),
    'dawn':((-27.6,-28,1.8),(-18.5,-12.6,2.9),29.4,True),
}
for key in sys.argv[1:] or views:
    eye,centre,f,level=views[key]
    shoot.aim(shoot.camera(s),Matrix(),eye,centre,f,0,level)
    s.render.filepath=str(out/(key+'.exr'))
    print(key, s.cycles.device, s.cycles.samples,flush=True)
    bpy.ops.render.render(write_still=True)
    result=develop.develop(shoot.read(s.render.filepath),trim=-.66,colour=1.00)
    Image.fromarray(result).save(out/(key+'.jpg'),quality=95,subsampling=0)
