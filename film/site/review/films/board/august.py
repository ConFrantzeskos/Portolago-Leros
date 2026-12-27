"""The market in its street, noon and evening. Local model coordinates.
Use Blender Python august.py --fine nine noon-nine, or august.py spring.

Optional evening lighting study, from the checkout with the prepared skies:
  ../bl/bin/python -B film/site/review/films/board/august.py --clock-light --fine nine
  PYTHONPATH=film/site/review/films/board ../reelenv/bin/python -B -c "from pathlib import Path; from print_day import proof; proof(Path('work/whereE/clock-light/summer-nine.exr'))"
The print is room-summer-nine.jpg beside that negative. No other hour or plate
can use this switch. The two roof positions and powers are design proposals.
--fittings --fine nine runs the isolated court test in fixtures.md. Held for
the survey, the east window and three failed night measures.
"""
import sys
from os import environ
fitted='--fittings' in sys.argv
off=environ.get('COURT_OFF','')
if fitted:
    sys.argv.remove('--fittings')
    if sys.argv[1:] not in (['nine'],['--fine','nine']):
        raise SystemExit('Use --fittings [--fine] nine for a single night study')
    if off and off not in ('all','clock','facade','arcade','columns','stalls','tables','gates','palms','tiles','counter','kitchen','posts','candles'):
        raise SystemExit('Unknown circuit to turn off')
clock_light='--clock-light' in sys.argv
if clock_light:
    sys.argv.remove('--clock-light')
    if sys.argv[1:] not in (['nine'],['--fine','nine']):
        raise SystemExit('Use --clock-light [--fine] nine for one small evening study')

from stage import (root, s, Matrix, Vector, np, bpy, shoot, daylight, draw, lamp)
import stage
import moves, future, mercato
from day import ring
from math import atan2, degrees
if clock_light:
    stage.out=root/'work/whereE/clock-light'
    stage.out.mkdir(parents=True,exist_ok=True)
if fitted:
    stage.out=root/'work/mercato-night'/('model' if not off else 'off-'+off)
    stage.out.mkdir(parents=True,exist_ok=True)
# A full-size job is always one mark. A renderer can put it between two page pictures.
plate='--plate' in sys.argv
if plate:
    sys.argv.remove('--plate')
    if len(sys.argv)!=2 or sys.argv[1] not in ('spring','nine','noon-nine'):
        raise SystemExit('Use --plate with just one of spring, nine, noon-nine')
    # Sky stays in the original folder. No large negative replaces a small one.
    stage.out=stage.out/'plates'
    stage.out.mkdir(exist_ok=True)
def size(width,samples):
    shoot.quality(s,2880 if plate else width,512 if plate else samples)
    assert s.cycles.device=='CPU' and s.render.threads==3
    if plate: assert (s.render.resolution_x,s.render.resolution_y,s.cycles.samples)==(2880,1620,512)
market=Matrix(moves.MARKET)
local=market.inverted()
with bpy.data.libraries.load(str(root.parent/'town/town.blend')) as (a,b):
    b.collections=[n for n in a.collections if n.startswith(('16  Mercato','13 Town streets',
            'S as designed','17 as designed','18 as designed','21 as designed','22 as designed',
            '25 as designed','26 as designed','19 as designed','03 as designed','04 as designed','U1 as designed','01 Water','04 Terrain display'))]
    b.objects=[n for n in a.objects if n.startswith(('Palm 1 of the court','Palm 2 of the court','Court ',
            'Street lamp','Street trees','Avenue gums','Hills shaped','Hillside patch','Street •','Seafront •'))]
for c in b.collections:
    s.collection.children.link(c)
    print('SET',c.name,len(c.all_objects),c.hide_render,flush=True)
for o in b.objects:
    if o.name not in s.objects: s.collection.objects.link(o)
bpy.context.view_layer.update()
for o in list(s.objects):
    if o.parent is None: o.matrix_world=local@o.matrix_world
bpy.context.view_layer.update()
group=next(c for c in b.collections if c.name.endswith('Mercato di Portolago'))
ring(group)
print('FLOOR',mercato.clear_floor(Matrix()),flush=True)
for o in group.all_objects:
    if o.type!='MESH': continue
    box=np.array([o.matrix_world@Vector(q) for q in o.bound_box])
    a,b=box.min(axis=0),box.max(axis=0)
    print('ITEM',o.name,' '.join(f'{n:.2f}' for n in [*a,*b]),o.hide_render, [m.name for m in o.data.materials if m][:5])
for o in s.objects:
    if o.type=='LIGHT' and not o.name.startswith('Sun'): o.hide_render=True
mark=((8.01,8.12,1.30),(-.07,.22,3.56),20,4)
palms=[o for o in s.objects if ' of the court' in o.name and o.name.startswith('Palm ')]
for palm in palms:
    print('ROOT',palm.name,tuple(round(q,4) for q in palm.matrix_world.translation),flush=True)
if 'spring' in sys.argv:
    size(832,24)
    stock=mercato.stock(s,local@Matrix(moves.PLACES['market']))
    print('MORNING',len(stock.objects),len(palms),flush=True)
    daylight(10+1/6,turn=degrees(atan2(market[1][0],market[0][0])),day='1939-04-06',skyname='high')
    bpy.context.view_layer.update()
    draw('day-spring',*mark,-.25,0,True)
    sys.exit()
before={o.name:(o.hide_render,o.hide_viewport) for o in s.objects}
era=future.market()
assert future.market()==era
future.show(False)
assert era.hide_render and all(t==(s.objects[k].hide_render,s.objects[k].hide_viewport) for k,t in before.items())
future.show(True)
for i in range(2):
    young=next(o for o in palms if o.name.startswith(f'Palm {i+1} '))
    older=next(o for o in era.objects if o.name.startswith(f'Two palms • mature {i}'))
    err=(older.matrix_world.translation.xy-young.matrix_world.translation.xy).length
    assert err<.001
    print('DRIFT',i+1,round(err,5),flush=True)
print('LIGHTS',sum(o.type=='LIGHT' for o in era.objects),'MODELS',len(era.objects),flush=True)
if '--fine' in sys.argv:
    sys.argv.remove('--fine')
    size(832,28)
else:
    size(576,16)
daylight(19+44/60,turn=degrees(atan2(market[1][0],market[0][0])),day='2026-08-06',skyname='dusk',sun=0)
n=s.world.node_tree.nodes
n['Background'].inputs[1].default_value*=.045
n['Tint'].inputs[7].default_value=(.231,.462,.924,1.)
n['Shade'].inputs['Saturation'].default_value=.88
n['Seen'].inputs['Saturation'].default_value=1.
n['Seen'].inputs['Value'].default_value=.69
for o in group.all_objects:
    if 'Court • terrazzo paving' in o.name:
        mat=o.active_material.copy()
        o.active_material=mat
        bsdf=mat.node_tree.nodes.get('Principled BSDF')
        if bsdf:
            r=bsdf.inputs['Roughness']
            for c in list(r.links): mat.node_tree.links.remove(c)
            # The terrazzo takes a higher polish where chairs and shoes keep crossing.
            nodes,links=mat.node_tree.nodes,mat.node_tree.links
            foot=nodes.new('ShaderNodeTexNoise')
            foot.inputs['Scale'].default_value=1.82
            foot.inputs['Detail'].default_value=4.
            links.new(nodes.new('ShaderNodeTexCoord').outputs['Object'],foot.inputs[0])
            worn=nodes.new('ShaderNodeMapRange')
            for key,val in [('From Min',.24),('From Max',.76),('To Min',.107),('To Max',.334)]:
                worn.inputs[key].default_value=val
            links.new(foot.outputs['Fac'],worn.inputs['Value'])
            links.new(worn.outputs['Result'],r)
# Striped timber shutters parked halfway down over the faces of the twelve counters.
# In the evening the same assemblies roll up inside the hollow under the ring.
from stage import life, m
from math import cos, sin, pi
def shutters():
    k=life.Kit()
    pine=m.paint("Painted laths","b4bcaa",.51)
    lip=m.paint("Shadow line","283839",.63)
    for j,(a,b) in enumerate(mercato.STALLS):
        # Angles are laid out in the market camera sheet. Convert its north to the built wing.
        d=17.1-degrees(atan2(market[1][0],market[0][0]))
        lo,hi=(a+d+.48)*pi/180,(b+d-.48)*pi/180
        z=2.18+.15*sin(j*4.76)
        for col in range(4):
            left=lo+(hi-lo)*col/4
            right=lo+(hi-lo)*(col+1)/4-.0018
            for i in range(23):
                height=(3.24-z)/23
                low=z+height*i
                section=[(13.11,low),(13.078,low+.004),(13.081,low+height-.003),
                         (13.11,low+height),(13.11,low)]
                k.grid([[(r*cos(t),r*sin(t),h) for r,h in section] for t in (left,right)],pine)
            for t in (left,right):
                k.tube([(13.073*cos(t),13.073*sin(t),h) for h in (z,3.25)],.014,lip)
            k.tube([(13.069*cos(t),13.069*sin(t),z) for t in (left,right)],.016,lip)
    o=k.object('Half shutters in the heat')
    s.collection.objects.link(o)
    return o

def street():
    # Shoot out of each gate at clerestory height in search of a real occupied room.
    for i in range(4):
        a=i*pi/2
        for z in (1.72,3.14,5.1):
            pt=Vector((15.2*cos(a),15.2*sin(a),z))
            ok,p,_,_,o,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),pt,Vector((cos(a),sin(a),0)),distance=230)
            if ok: print('GATE',i,z,o.name,tuple(round(q,2) for q in p),flush=True)
    for i in range(3):
        a=i*pi/2
        lamp((18*cos(a)+1.54*sin(a),18*sin(a)-1.54*cos(a),3.57),65,.23,(1,.72,.46))
    # Select the first window close to a gate axis. Use the face normal to light it from inside.
    points=[]
    for group_ in s.collection.children:
        if 'as designed' not in group_.name:continue
        for ob in group_.all_objects:
            if ob.type!='MESH' or ob.hide_render: continue
            slots={i for i,ma in enumerate(ob.data.materials) if ma and 'glass' in ma.name.lower()}
            if not slots: continue
            mtx=ob.matrix_world
            for face in ob.data.polygons:
                if face.material_index not in slots or face.area<.05:continue
                v=mtx@face.center
                if not (17<v.length<85 and .6<v.z<5.5):continue
                p=mtx.to_3x3()@face.normal
                if abs(p.z)>.33:continue
                if p.dot(v)<0:p.negate()
                # ray leaves the court roughly parallel to the axis from the doorway
                d=min(abs(v.x),abs(v.y))
                points.append((d+v.length*.09,ob.name,v,p.normalized()))
    for _,name,v,p in sorted(points,key=lambda q:q[0])[:1]:
        print('GLASS',name,tuple(v),tuple(p),flush=True)
        lamp(v+p*.53+Vector((0,0,.33)),70,.28,(1.,.65,.29))
def hands_at(hour,minute):
    """Pose the eight existing hands in this disposable scene. town.market sets 10:10."""
    def world(ob):
        data=np.empty(len(ob.data.vertices)*3,np.float32)
        ob.data.vertices.foreach_get('co',data)
        return data.reshape(-1,3)@np.array(ob.matrix_world.to_3x3()).T+np.array(ob.matrix_world.translation)
    count=0
    dials={}
    for dial in group.all_objects:
        if 'applied hour batons' not in dial.name:continue
        face=dial.name.split(' • ')[1]
        pts=world(dial)
        hub=(pts.min(0)+pts.max(0))/2
        _,_,v=np.linalg.svd(pts-pts.mean(0),full_matrices=False)
        normal=v[-1]
        if normal@(hub-[-17.,-6.6,hub[2]])<0:normal=-normal
        dials[face]=Vector(hub),Vector(normal),float(np.ptp(pts[:,2]))/2
        axis=Vector(-normal)
        right=np.cross(-normal,[0.,0.,1.])
        for j,angle in ((1,6*minute),(2,30*(hour%12)+.5*minute)):
            ob=next(o for o in group.all_objects if ' • '+face+' • ' in o.name and f'openwork hand {j}' in o.name)
            def read_angle():
                p=world(ob)-hub
                x,y=p@right,p[:,2]
                tip=np.hypot(x,y).argmax()
                return degrees(atan2(x[tip],y[tip]))%360
            step=angle-read_angle()
            turn=Matrix.Rotation(step*pi/180,4,axis)
            ob.matrix_world=Matrix.Translation(hub)@turn@Matrix.Translation(-hub)@ob.matrix_world
            count+=1
            assert abs((read_angle()-angle+180)%360-180)<.5
    print('DIALS',count,hour,minute,flush=True)
    assert count==8
    bpy.context.view_layer.update()
    return dials

def light_dials(dials):
    """Two shielded spots in the future collection. Leave the plaster and hands alone."""
    deps=bpy.context.evaluated_depsgraph_get()
    up=Vector((0,0,1))
    # Below the inner lip on the stepped ring, then behind the north wing parapet.
    # Match incident light at the two hubs for distance, angle and colour before
    # taking the warmer north return down one stop.
    for face,x,y,colour,share in (
            ('East',-6.34,-3.06,(1.,.61,.30),1.),
            ('North',-16.,9.45,(1.,.54,.23),.5)):
        hub,normal,radius=dials[face]
        hit,roof,_,_,support,_=s.ray_cast(deps,Vector((x,y,20)), -up, distance=14)
        if not hit or not support.name.startswith('16 •') or not 7<roof.z<10:
            raise RuntimeError('Check roof under '+face+' clock light')
        source=roof+.16*up
        ray=hub-source
        incidence=-normal.dot(ray.normalized())
        if incidence<.6 or s.ray_cast(deps,source,ray.normalized(),distance=ray.length-.4)[0]:
            raise RuntimeError('Check throw to '+face+' clock')
        # Aim a little beyond the hub along the face. The near edge below the
        # hands then falls into the feather instead of getting the strongest light.
        tangent=ray-normal*ray.dot(normal)
        aim=ray+.30*radius*tangent.normalized()
        spot=bpy.data.lights.new('Clock • '+face,'SPOT')
        spot.color,spot.shadow_soft_size=colour,.065
        spot.spot_size,spot.spot_blend=2*atan2(1.4*radius,aim.length),.99
        spot.energy=4*pi*ray.length_squared*.10*share/(incidence*(stage.light.LUM@colour))
        lamp_=bpy.data.objects.new(spot.name,spot)
        lamp_.location=source
        lamp_.rotation_euler=aim.to_track_quat('-Z','Y').to_euler()
        era.objects.link(lamp_)
        print('CLOCK LIGHT',face,support.name,tuple(source),tuple(hub),
              round(degrees(spot.spot_size),2),round(spot.energy,2),flush=True)

dials=hands_at(21,10)
if clock_light:
    light_dials(dials)

screen=shutters()
screen.hide_render=True
bpy.context.view_layer.update()
if fitted:
    import fittings
    # Only mounted sources within the new layer. Keep the existing daylight
    # and blue-hour trials independent. Use a darker sky for the later hour.
    n['Background'].inputs[1].default_value*=.14
    n['Seen'].inputs['Value'].default_value=.128
    fittings.install(era,dials,stage.out,off)
else:
    street()

s.render.use_persistent_data=True
views={
 'nine':(*mark,-1.51),
 'enter':((13.31,-.53,1.42),(-.52,.41,2.36),24,4,-1.62),
 'from-road':((.28,-14.10,1.43),(-.44,.62,2.28),24,4,-1.62),
 'opening':((6.3,-16.44,26.13),(-.28,-.23,.84),29,5.6,-1.35),
 'crowns':((8.85,-4.32,21.66),(.34,-.25,1.53),23,5.6,-1.42),
 'minutes':((7.71,7.93,1.26),(-.65,-.2,3.12),21,3.4,-1.59),
 'window':((7.84,8.37,1.38),(-.85,.32,3.22),20,4,-1.55),
 'turn':((-8.19,8.15,1.47),(.82,.23,3.32),20,4,-1.53),
 'door':((.62,11.52,1.29),(.20,-.34,2.74),21,4,-1.46),
 'cooks':((8.19,2.89,1.21),(12.94,4.53,1.56),41,3.2,-1.47),
 'glass':((-8.22,-8.04,1.38),(.16,-.47,3.28),20,4,-1.54),
 'gate':((-10.57,1.45,1.21),(.31,.25,2.33),22,4,-1.43),
 'tabletop':((-8.23,-8.06,1.18),(-.2,-.2,1.28),32,3.6,-1.16),
 'curtain':((-8.64,-8.72,1.46),(.20,-.62,3.43),20,4,-1.61),
 'room':((-7.96,-8.22,1.34),(.30,-.28,2.96),20,4,-1.49),
 'wood':((-8.10,-8.16,1.23),(-.42,-.5,2.12),26,3.2,-1.25),
 'bed':((-10.51,-.21,1.29),(.50,-.06,2.79),20,4,-1.61),
 'pass':((-8.58,-6.95,1.62),(-.43,-.5,2.05),27,3,-1.2),
 'west':((-12.52,-.48,1.40),(.43,.50,3.60),20,5,-1.82),
 'south':((.65,-12.53,1.32),(-.28,.27,3.53),20,5,-1.82),
 'open':((-11.22,-4.82,1.46),(.2,.21,3.48),20,5,-1.82),
 'last':((-7.78,-7.83,1.28),(.26,.12,3.25),20,5,-1.82),
 'rail':((-7.16,-4.35,1.17),(.05,-.6,1.49),32,2.3,-1.72),
 'after':((-10.84,-7.31,1.48),(.70,.31,4.11),20,4,-1.53),
 'arch':((-12.85,-2.74,1.42),(.26,.68,3.49),21,4,-1.53),
 'wait':((-9.70,4.27,1.46),(.12,-.39,3.22),20,4,-1.48),
}
for name in sys.argv[1:] or views:
    if name.startswith('noon-'):continue
    bpy.context.view_layer.update()
    eye=Vector(views[name][0])
    h,po,_,_,obj,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),eye,Vector((0,0,-1)),distance=1.95)
    print('MARK',name,obj.name if h else None,round(po.z,3),flush=True)
    if h and po.z>.13:
        print('RAISED SUPPORT',name,flush=True)
    draw('summer-'+name,*views[name],0,name not in ('opening','crowns'))
for name in sys.argv[1:]:
    if not name.startswith('noon-'):continue
    hands_at(12,0)
    screen.hide_render=False
    for o in list(s.objects):
        if o.type=='LIGHT' and o.data.type!='SUN':o.hide_render=True
    for o in list(era.objects):
        if o.name.startswith(('Lemon and','Coffee left','Wind light','Jacket','Table','Wine','Water glass','Standing pass','A bill','Bottle','Reading lamp','The board','A place at supper','Open wine','The bill','Steam above')):
            o.hide_render=True
    daylight(12,turn=degrees(atan2(market[1][0],market[0][0])),day='2026-08-06',skyname='high')
    draw('summer-'+name,*views[name[5:]][:4],-.16,0,True)
