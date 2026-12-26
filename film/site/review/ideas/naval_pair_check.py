"""Check the two model fronts and render them in the order of the perspective, 9 then 7."""
from pathlib import Path
import sys
from time import monotonic
from math import radians

ROOT = Path(__file__).resolve().parents[4]
out = ROOT/'work/pair'
out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0, str(ROOT/'pipeline/vision'))
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import materials
import gonia
import shoot
import light
import develop
import naval_pair as pair
from PIL import Image

start=monotonic()
bpy.ops.wm.read_factory_settings(use_empty=True)
materials.ASSETS = Path(sys.argv[1]).resolve()
scene=bpy.context.scene
scene.render.threads_mode,scene.render.threads = 'FIXED',2
scene.render.compositor_device = scene.cycles.device = 'CPU'
shoot.quality(scene,1600,24,480)
for number,centre in [(9,-20.),(7,20.)]:
    o = gonia.begin(pair.NAMES[number])
    path, openings = pair.form(o,number)
    assert all(p.distance(q)>.12 for i,p in enumerate(openings) for q in openings[:i])
    walls = BVHTree.FromPolygons(o.walls.v,o.walls.f)
    front = [p for p in openings if p.centroid.x<pair.WIDTH]
    assert len(front)=={7:26,9:27}[number]
    for q in front:
        x,z = q.centroid.x-pair.WIDTH/2,q.centroid.y
        assert walls.ray_cast(Vector((x,-1,z)), Vector((0,1,0)),2)[0] is None
    for x in [-14.92,-1.60,1.60,14.92]:
        assert walls.ray_cast(Vector((x,-1,5.85)), Vector((0,1,0)),2)[0] is not None
    group,mats,bodies=gonia.end(o)
    print(number,len(front),'front openings',len(openings),'total',sum(len(ob.data.polygons) for ob in bodies),'polygons',flush=True)
    for ob in bodies:
        ob.location.x+=centre

bpy.ops.mesh.primitive_plane_add(size=800)
bpy.context.object.data.materials.append(materials.plaster('Yard','baa98c'))
sky=materials.ASSETS/'skies'
for suffix in ('.json','_nosun.hdr'):
    assert (sky/(light.SKIES['blue']+suffix)).is_file()
light.setup(scene,sky)
light.light(scene,'1938-04-21',9.8,'blue')
shoot.aim(shoot.camera(scene),Matrix(),(34,-193,27),(0,4.3,4.7),86,0,True)
scene.render.filepath=str(out/'pair.exr')
bpy.ops.render.render(write_still=True)
image=develop.develop(shoot.read(scene.render.filepath))
Image.fromarray(image).save(out/'pair.jpg',quality=94,subsampling=0)
print('Seconds',monotonic()-start)
