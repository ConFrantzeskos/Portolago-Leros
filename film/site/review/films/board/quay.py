"""The three returns to the quay. Run with Blender Python, three CPU threads.
Append frame names to select a subset. The farm's files are read only.
"""
from stage import (bpy, s, root, out, shoot, Matrix, Vector, develop, Image,
                   light, sys, np)
import raid, layers

dest=out/'landing'
dest.mkdir(exist_ok=True)
town=root.parent/'town/town.blend'
weather=root.parent/'out/raid/clouds'
with bpy.data.libraries.load(str(town)) as (a,b):
    b.collections=[n for n in a.collections if n.startswith(('01 Water','02 Shoreline','03 Southern terrain',
                     '04 Terrain display','Far shore •','Lights across the bay'))]
    b.objects=[n for n in a.objects if n.startswith(('Life • Quay','Life • Cippo','Life • Mooring','Hills shaped','Hillside patch','Boat ','Mooring ',
             'Headland quay','Naval quay','Quay •','Seafront •','Street •','Street lamp','Pier •','Jetty •'))]
for c in b.collections:
    s.collection.children.link(c)
for o in b.objects:
    if o.name not in s.objects: s.collection.objects.link(o)
bpy.context.view_layer.update()
shoot.quality(s,480,12)
assert s.render.threads==3 and s.cycles.device=='CPU' and s.render.compositor_device=='CPU'
raid_scene, touch, camera=raid.Raid(s), layers.Touch(s,raid.SEA), shoot.camera(s)
last=layers.passes(s,dest)
spec={q['shot']:q for q in raid.SHOTS}
def pose(n,t=0.):
    return raid.row(spec[f'raid-{n:02d}'], t)
tripod=((2805.46,-3950.65,2.73),pose(1)[1],40)
for o in s.objects:
    if o.name.startswith('Life • Quay lamp'):
        print("LAMP",tuple(o.location),flush=True)

views={
    'quiet': (tripod,-900,9,'blue'),
    'water': (tripod,2.25,9,'blue'),
    'monday': (tripod,None,6.45,'first'),
    'sky': (pose(3,4),-10,9,'blue'),
    'magazine': (pose(6),raid.THIRD+3.3,9.12,'blue'),
    'last': (((2356.6,-4298.2,2.95),(2445.,-4719.,19.),100),raid.BOW+8.5,9.22,'blue'),
    'child': (((2743.34,-3937.86,2.76),tripod[1],35),-7200,7,'clear low'),
    'dark': (((2713.24,-3937.33,3.2),tripod[1],50),None,19.1,'dusk'),
    'half': (((2713.24,-3937.33,3.2),tripod[1],40),None,6.21,'first'),
    'return': (((2713.24,-3937.33,3.2),tripod[1],35),None,15.6,'blue'),
}
samples={}
for name in sys.argv[1:] or views:
    (eye,aim,lens),t,hour,sky=views[name]
    if name in ('magazine','sky'): eye=tripod[0]
    empty=t is None
    date={'dark':'1943-09-08','half':'1943-09-15','monday':'1943-09-27','return':'1948-03-07'}.get(name,raid.DAY)
    light.light(s,date,hour,sky,air=0.)
    shoot.show('lago-30')
    raid_scene.group.hide_render=empty
    raid_scene.at(-900 if empty else t)
    shoot.aim(camera,Matrix(),eye,aim,lens,8,abs(aim[2]-eye[2])<60)
    bpy.context.view_layer.update()
    hit,spot,_,_,on,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(eye),Vector((0,0,-1)),distance=12)
    print('EYE',name,tuple(eye),on.name if hit else 'missing',round(eye[2]-spot.z,3), flush=True)
    if not hit or not 1.29 < spot.z < 1.67:
        print('NO FOOTING',name,flush=True)
        continue
    if name in ('quiet','water','monday'):
        samples[name]=np.array([*eye,*aim,lens,camera.data.shift_x,camera.data.shift_y])
        assert np.array_equal(samples[name],next(iter(samples.values())))
    view=layers.Lens(camera)
    clouds=[] if empty else raid.sky(weather,t)
    print('CLOUDS',name,[p.name for p in clouds],flush=True)
    touch.at(clouds,view)
    s.render.filepath=str(dest/(name+'.exr'))
    bpy.ops.render.render(write_still=True)
    z,masks=last()
    deep=layers.Deep(z,masks,raid_scene.things(view))
    scene=layers.over(shoot.read(s.render.filepath),deep,view,clouds,seed=0)[0]
    np.save(dest/(name+'.npy'),scene)
    stops=develop.meter(scene)
    if name=='quiet': (dest/'exposure.txt').write_text(str(stops))
    if name in ('water','magazine','last') and (dest/'exposure.txt').exists():
        stops=float((dest/'exposure.txt').read_text())
    Image.fromarray(develop.develop(scene,stops+{'dark':-2.1,'half':-.62,'monday':-.58}.get(name,0))).save(
        dest/(name+'.jpg'),quality=94,subsampling=0)
    print('BOARD',name,flush=True)
