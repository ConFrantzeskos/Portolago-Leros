"""The school chapel in the school model. No new lamps, props or edits to the picture.
Run once as built, then with the change from centre/chapel.patch in work/tower/school.py.
"""
from stage import *
if '--test-patch' in sys.argv:
    sys.path.insert(0,str(out))
    sys.argv.remove('--test-patch')
import school

group,mats,things=school.build()
bpy.context.view_layer.update()
f=school.ORATORY
# Check the actual rail ends against both slopes of the end panel.
inside=things[-1]
mesh=inside.data
slot=next(i for i,mat in enumerate(mesh.materials) if mat==mats['walnut'])
vv={v for face in mesh.polygons if face.material_index==slot for v in face.vertices}
contacts=0
for h in (.50,.60,.66,.78):
    yy=sorted(set(round(mesh.vertices[v].co.y,4) for v in vv if abs(mesh.vertices[v].co.z-f-h)<.0001))
    print("RAILS",h,yy,flush=True)
    for row in range(3):
        start=7.02-.98*row-.80
        face=start+.320+.070*(h-.410)/.455
        rear=start+.485+.080*(h-.390)/.450
        for x in (40.02,41.97,42.55,44.50):
            ys=[p.y for j in vv for p in (mesh.vertices[j].co,) if abs(p.x-x)<.0001 and abs(p.z-f-h)<.0001]
            contacts+=int(sum(face<y<rear for y in ys)==2)
print("Support tests",contacts,"of 48",flush=True)
if school.__file__.startswith(str(out)):
    assert contacts==48
print('CHAIRS',len(group.all_objects), f, flush=True)
if '--survey' in sys.argv:sys.exit()
if '--scan' in sys.argv:
    sys.argv.remove('--scan')
    # A scan in the production asset library. The grain is not evidence of species.
    slotmat=m.surface('School • wood sample','wood_table_001','6a402a',.66,.42,.00043,size=1.24,rough=.37)
    mesh.materials[slot]=slotmat
k=life.Kit()
k.box(-130,150,-160,175,-.36,-.01,m.surface('Paving','gravel_concrete','c8b9a5',.43,.4,.012))
link(k.object('Reflected ground'))
low='--low' in sys.argv
if low:
    sys.argv.remove('--low')
early='--earlier' in sys.argv
if early:
    sys.argv.remove('--earlier')
daylight(16.30 if early else 17.75,turn=school.SITES['school']['turn'],day='1938-04-24',skyname='clear low' if low else 'blue')
views={
    'aisle':((39.32,7.25,1.09),(40.78,5.63,.56),34,4.,-.36),
    'petals':((39.286,4.714,.245),(40.01,4.611,.241),66,2.4,-.49),
    'kneel':((39.36,5.072,.326),(40.03,4.598,.267),33,2.4,-.5),
    'flower':((39.43,5.49,.288),(40.02,4.62,.26),59,2.8,-.79),
    'back':((42.26,7.51,.866),(42.73,5.85,.62),32,3.2,-.32),
    'ends':((39.35,6.78,.47),(40.10,4.67,.505),55,2.6,-.92),
    'rows':((39.67,7.03,.377),(40.02,5.59,.292),60,2.7,-.91),
    'side':((39.36,4.06,.53),(40.21,5.33,.43),31,4.2,-.11)
}
def above(p):
    return (p[0],p[1],f+p[2])
for name in sys.argv[1:]:
    eye,aim,lens,stop,trim=views[name.split('-')[0]]
    draw(name,above(eye),above(aim),lens,stop,trim)
