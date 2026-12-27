"""Landside shots for the raid. Read only the parcels in front of the camera.
Heights of the eyes follow a vertical ray to the land, in metres.
"""
from stage import Vector, Matrix, bpy, sys, root, out, s, shoot, light, draw

mode=sys.argv[1]
shoot.quality(s,480,16)
assert s.cycles.device=='CPU' and s.render.threads==3
if mode=='shelter':
    import rifugio
    rifugio.build()
    rifugio.VIEWS['lip']=dict(at=(-.62,24.37,.89),to=(-.88,26.8,.86),lens=43,**rifugio.AUTUMN)
    for name in sys.argv[2:] or ['ward','lip','taps','table']:
        shot=rifugio.VIEWS[name]
        light.light(s,shot['day'],shot['hour'],shot['sky'])
        shoot.lamps(s,1.)
        draw('day-'+name,shot['at'],shot['to'],shot['lens'],5.6,0,0,True)
    sys.exit()
with bpy.data.libraries.load(str(root.parent/'town/town.blend')) as (a,b):
    b.collections=[n for n in a.collections if n.startswith(('01 Water','02 Shoreline','03 Southern terrain',
                  '04 Terrain display','Far shore •','08 Castle','06 Cinema','16  Mercato','17 as designed',
                  '18 as designed','21 as designed','22 as designed','25 as designed','26 as designed'))]
    b.objects=[n for n in a.objects if n.startswith(('Hills shaped','Hillside patch','Boat ','Mooring ',
             'Headland quay','Naval quay','Quay •','Seafront •','Street •','Life • Quay','Life • Cippo'))]
for c in b.collections:
    s.collection.children.link(c)
for o in b.objects:
    if o.name not in s.objects: s.collection.objects.link(o)
bpy.context.view_layer.update()
# An early draft of the 1930s bay, the day of the attack, then the November ridges.
views={
    'jaws': ((80.,-5760.),1.52,(564.,-6268.,12.),35,7.35,'clear low','1939-04-06'),
    'steel': ((80.,-5760.),1.55,(2794.,-5480.,12.),72,7.5,'clear low','1939-04-06'),
    'inlet': ((2370.,-4070.),1.55,(2970.,-5400.,6.),80,7.55,'clear low','1939-04-06'),
    'ledge': ((2747.4,-3959.),.14,(2676.,-3930.,4.7),28,10.58,'high','1943-09-26'),
    'hill': ((1000.,-1000.),1.6,(1580.,200.,35.),35,6.38,'first','1943-11-12'),
    'saddle': ((1000.,-1000.),1.26,(560.,-49.,322.),32,14.55,'high','1943-11-12'),
    'evening': ((80.,-5760.),1.42,(590.,-6300.,50.),35,16.55,'clear low','1943-11-16'),
}
for name in sys.argv[2:] or views:
    (x,y),height,aim,lens,hour,sky,day=views[name]
    shoot.show('lago-30' if day.startswith('1943') else 'lago-06')
    light.light(s,day,hour,sky)
    bpy.context.view_layer.update()
    hit,spot,_,_,on,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,400)),Vector((0,0,-1)))
    print('SUPPORT',name,(on.name,tuple(spot)) if hit else None,flush=True)
    if not hit or spot.z < 0 or on.name.startswith(('Water','Boat')): continue
    draw('land-'+name,(x,y,spot.z+height),aim,lens,7.1,-.35,0,True)
