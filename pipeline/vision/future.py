"""Lakki one summer, imagined. Additive scenery, in its own removable collection.

Call querini(sites['querini']['matrix'], top=top) from a build.
top(x,y) returns the surveyed road in town coordinates.
Omit the matrix for the individual parcel. The only change to existing objects is reversible visibility of period props.
Build after the market and court trees have been placed. Call show(False) for 1938.
"""
from math import atan2, sin, cos, pi
import random
import re
import json
import bpy
import numpy as np
from mathutils import Matrix, Vector
import life
import materials as M

GROUP = 'Lakki • possible summer • Via Querini'
COURT = 'Lakki • possible summer • Mercato'


def visibility(group, on):
    group.hide_render = group.hide_viewport = not on
    for name, render, viewport in json.loads(group.get("stood_here", "[]")):
        o = bpy.data.objects.get(name)
        if o is not None:
            o.hide_render = on or render
            o.hide_viewport = on or viewport


def show(on=True):
    """Restore the original state even when a historic fixture started hidden."""
    for key in (COURT, GROUP):
        group = bpy.data.collections.get(key)
        if group is not None:
            visibility(group, on)


def lit(name, rgb, strength):
    mat = bpy.data.materials.new('Evening • '+name)
    mat.use_nodes = True
    p = mat.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*rgb, 1)
    p.inputs['Emission Color'].default_value = (*rgb, 1)
    p.inputs['Emission Strength'].default_value = strength
    return mat


def tumbler():
    """The beaker has a real wall and hollow centre. Use refraction at both faces.
    Like the project panes, preserve light in the shadow ray with caustics off.
    """
    t = M.Tree("Lakki • water glass")
    glass = t.add("ShaderNodeBsdfGlass", Color=(.97,.996,.991,1.), Roughness=.022, IOR=1.505)
    through = t.add("ShaderNodeBsdfTransparent", Color=(.91,.945,.923,1.))
    mix = t.add("ShaderNodeMixShader")
    t.link(t.add("ShaderNodeLightPath"), mix.inputs[0], "Is Shadow Ray")
    t.link(glass, mix.inputs[1])
    t.link(through, mix.inputs[2])
    t.link(mix, t.out.inputs[0])
    return t.mat


def palette():
    return dict(
        wood=M.surface('Summer ash', 'wood_table_001', '875036', .24, .28, .00021, rough=.32),
        top=M.surface('Honey oak', 'wood_table_001', '9d643e', .30, .24, .00024, rough=.33),
        brass=life.metal('Spun bronze', 'ca9453', .31, .05),
        light=lit('opal lip', (1., .64, .29), 3.8),
        glow=lit('wick', (1., .53, .18), 28.),
        frame=M.paint('Burnished bronze', '483928', .28, .71),
        cable=M.paint('Wire', '43433c', .51, .59),
        bone=M.paint('Oyster glaze', 'e4d8be', .16),
        blue=M.paint('Dark slip', '194561', .25),
        slip=M.paint('Green slip', '507266', .25),
        cord=life.canvas('Flax', 'b79768'),
        linen=life.canvas('Woven napkin', 'f3e5cb'),
        ribbon=M.paint('Selvedge', '2b555c', .72),
        glass=tumbler(),
        silver=life.metal('Supper silver', 'd2d2cc', .21, .08),
        candle=M.paint('Beeswax', 'eee0a1', .42),
        leaf=M.paint('Lemon leaves', '4c6729', .44),
        fruit=M.paint('Lemons', 'e7b422', .41))


def chair(p):
    """A bent solid back, turned shoulders, two brass pins and a cord seat."""
    k = life.Kit()
    for a in (-1, 1):
        for b in (-1, 1):
            x, y = a*.19, b*.18
            shaft = [(x*1.085, y*1.15, .0), (x, y, .405), (x, y, .464)]
            if b == 1:
                shaft.extend([(x, .186, .52), (x, .213, .698), (x, .215, .735)])
            k.tube(shaft, .018, p['wood'], 14)
        k.tube([(a*.19, -.182, .417), (a*.19, .182, .417)], .021, p['wood'], 14)
        k.tube([(-.19, a*.18, .432), (.19, a*.18, .432)], .021, p['wood'], 14)
        k.turned([(0, 0), (.006, 0), (.006, .015), (0, .015)], p['brass'],
                 (a*.19, .218, .706), (0, 1, 0), 12)
    # A closed veneer band, rounded across both long edges.
    section = [(-.012, .005), (-.011, .002), (0, 0), (.011, .003),
               (.012, .006), (.012, .102), (0, .107), (-.012, .103)]
    k.grid([[(.25*u, .24-.058*u*u+d+.09*z, .654+z-.012*u*u) for d, z in section]
            for u in np.linspace(-1, 1, 29)], p['wood'], round=True)
    for i, x in enumerate(np.linspace(-.176, .176, 34)):
        k.tube([(x, y, .455-.016*(1-(y/.18)**2)*(1-(x/.19)**2))
                for y in np.linspace(-.18, .18, 8)], .00565, p['cord'], 6)
    return k.mesh('One more seat')


def setting(p, variant):
    """Thin thrown rims, a hand hemmed cloth with two coloured threads and a beaker."""
    k = life.Kit()
    glaze = p[('bone', 'bone', 'blue', 'slip')[variant % 4]]
    k.turned([(0, .004), (.058, .004), (.058, 0), (.065, 0), (.065, .005),
              (.095, .013), (.125, .025), (.124, .029), (.119, .029), (.077, .012), (0, .01)],
             lambda j: p['blue'] if j == 6 else glaze, n=44)
    # A small water glass, with a rolled lip and a thicker foot.
    k.turned([(0, 0), (.031, 0), (.033, .005), (.039, .089), (.037, .09),
              (.035, .088), (.029, .009), (0, .009)], p['glass'], (-.127, -.128, 0), n=32)
    def fold(u, v):
        return (.157+.092*u+.003*sin(5*v), .036+.208*v,
                .004+.005*sin(u*3.2*pi+.43*v)**2+.002*sin(6*v)**2)
    k.grid([[fold(u,v) for u in np.linspace(0,1,20)] for v in np.linspace(-.5,.5,20)],p['linen'])
    for v in (.425,.452,.495):
        k.tube([fold(u,v) for u in np.linspace(0,1,24)],.00085,p['ribbon'] if v<.49 else p['linen'],5)
    k.box(-.171, -.159, -.052, .13, 0, .005, p['silver'], .002)
    k.box(-.171, -.152, -.104, -.038, .001, .003, p['silver'], .001)
    k.box(-.208, -.195, -.045, .127, .0, .005, p['silver'], .002)
    for x in (-.211, -.205, -.199, -.193):
        k.box(x, x+.0026, -.096, -.04, .002, .004, p['silver'])
    return k.mesh('A place at supper')


def wick(p):
    k=life.Kit()
    k.turned([(0,0),(.061,0),(.06,.009),(.026,.019),(.028,.064),(.044,.075),
              (.044,.08),(.016,.08),(0,.08)],p['brass'],n=28)
    k.turned([(0,.08),(.016,.08),(.016,.136),(0,.136)],p['candle'],n=22)
    k.turned([(0,.136),(.005,.143),(.004,.154),(0,.168)],p['glow'],n=12)
    k.turned([(.045,.062),(.053,.103),(.055,.172),(.053,.195),(.051,.197),
              (.05,.195),(.052,.171),(.05,.101),(.043,.069)], p['light'],n=24)
    return k.mesh('Wind light')


def pedestal(p, style):
    k=life.Kit()
    k.turned([(0,0),(.243,0),(.245,.011),(.224,.023),(.05,.04),(.03,.115),
              (.03,.666),(.12,.705),(.24,.714),(0,.714)],p['frame'],n=28)
    if style==0:
        for j in range(5):
            k.box(-.41,.41,-.36+.144*j,-.218+.144*j,.71,.75,p['top'],.004)
    elif style==1:
        k.turned([(0,.704),(.34,.705),(.35,.724),(.349,.746),(.343,.75),(0,.75)],p['bone'],n=42)
        k.turned([(.35,.727),(.35,.738)],p['brass'],n=42)
    else:
        k.box(-.344,.344,-.33,.33,.706,.75,p['slip'],.011)
    return k.mesh('Kerbside table')


def bill(p):
    k=life.Kit()
    k.box(-.037,.037,-.055,.05,0,.00055,p['linen'])
    for i in range(10):
        y=.038-.006*i
        for a,b in [(-.025,-.019+.005*(i%6)),(.017,.027)]:
            k.box(a,b,y,y+.0009,.00055,.00075,p['cable'])
    k.turned([(0,0),(.034,0),(.035,.003),(.035,.103),(.032,.104),(.031,.011),(0,.011)],
             p['glass'],(.021,.037,.00058),n=28)
    return k.mesh('The bill under a glass')


def half_cleared(p):
    k=life.Kit()
    for i in range(3):
        k.turned([(0,0),(.08,0),(.106,.019),(.105,.024),(.065,.009),(0,.009)],
                 p[('bone','blue','bone')[i]],(-.07+.005*i,0,.011*i),n=32)
    k.turned([(0,0),(.024,0),(.033,.02),(.037,.074),(.033,.077),(.022,.007),(0,.007)],
             p['bone'],(.08,.047,0),n=24)
    k.tube([(.113+.019*sin(a),.047,.041+.029*cos(a)) for a in np.linspace(0,pi,16)],.003,p['bone'])
    k.tube([(-.153,-.116,.006),(-.012,.009,.047)],.004,p['silver'])
    return k.mesh('Coffee left on the table')


def seats(p):
    k=life.Kit()
    for j in (-1,1):
        x=j*.193
        k.tube(life.spline([(x,.222,.776),(x,.176,.444),(x,.127,.435),
                            (x,-.141,.435),(x,-.193,.404),(x,-.207,.015),(x,-.15,.012),(x,.22,.012)],44),
               .012,p['frame'],8)
    k.box(-.194,.194,-.179,.168,.436,.464,p['slip'],.01)
    k.box(-.205,.205,.196,.222,.622,.774,p['slip'],.01)
    return k.mesh('Green seats')


def shop_lights(p):
    k=life.Kit()
    k.turned([(0,0),(.045,0),(.045,-.038),(.009,-.044),(.006,-.621)],p['frame'],n=12)
    k.turned([(.017,-.62),(.074,-.655),(.174,-.710),(.173,-.715),(.127,-.721),(.064,-.72)],
             lambda i:p['brass'] if i<3 else p['light'],n=34)
    k.turned([(0,-.685),(.046,-.712),(.04,-.748),(0,-.758)],p['light'],n=22)
    return k.mesh('Spun pendants')


def querini(matrix=None, top=None, enabled=True, rooms=None):
    """Origin is the Via Querini drawing. The table positions are individual.
    Ground is in metres. In the standalone view kerbs and road share one level
    each, as set below. For the town pass its surface sampler instead.
    """
    import dress
    if GROUP in bpy.data.collections:
        visibility(bpy.data.collections[GROUP], enabled)
        return bpy.data.collections[GROUP]
    if not enabled:
        return None
    base=Matrix(matrix) if matrix is not None else Matrix.Identity(4)
    group=bpy.data.collections.new(GROUP)
    bpy.context.scene.collection.children.link(group)
    rng=random.Random(229)
    def floor(x,y,road=False):
        if top is None:
            return -.132 if road else 0.
        at=base@Vector((x,y,0))
        return top(at.x,at.y)-at.z
    def put(data,x,y,z=0.,angle=0.,road=False,absolute=False):
        obj=data if isinstance(data,bpy.types.Object) else bpy.data.objects.new(data.name,data)
        pos=Matrix.Translation((x,y,z+(0 if absolute else floor(x,y,road))))
        obj.matrix_world=base@pos@Matrix.Rotation(angle,4,'Z')@obj.matrix_world
        group.objects.link(obj)
        return obj
    def bulb(x,y,z,w,r=.2,colour=(1,.52,.22)):
        lamp=bpy.data.lights.new('Evening pool','POINT')
        lamp.energy,lamp.color,lamp.shadow_soft_size=w,colour,r
        put(lamp,x,y,z,absolute=True)
    p=palette()
    chairs=(chair(p),seats(p))
    tables=[pedestal(p,i) for i in range(3)]
    slip,lit_wick,plates,shade=bill(p),wick(p),half_cleared(p),shop_lights(p)
    service=[setting(p,i) for i in range(4)]

    # Singly laid tables, some used and some still to be laid. Vary the turn of
    # every chair and keep the gap at each doorway, especially opposite the ice shop.
    layouts=[
        # x y, variation, state, angle
        (19.79,6.61,0,'for two',-.15),(18.05,6.92,0,'bill',-.10),
        (16.13,6.80,0,'coffee',-.09),(14.45,6.96,0,'for two',-.18),
        (12.66,-2.32,1,'coffee',.08),(10.94,-2.68,1,'bill',-.14),
        (8.72,-2.39,1,'bare',.15),(7.01,-2.23,1,'coffee',-.02),
        (-3.83,6.91,2,'for two',.17),(-5.51,6.48,2,'coffee',-.07),
        (-7.91,6.57,2,'bill',.18),(-9.78,6.17,2,'bare',.07),
        (-16.6,-3.57,0,'for two',.14),(-18.79,-3.96,0,'coffee',.08),
    ]
    for i,(x,y,v,state,a) in enumerate(layouts):
        h=floor(x,y)+.75
        put(tables[v],x,y,0,a)
        def relative(u,w):
            return (x+u*cos(a)-w*sin(a),y+u*sin(a)+w*cos(a))
        for j in (-1,1):
            if j==1 and i in (2,5,10,13):continue
            turn=a-j*pi/2
            cx,cy=relative(j*rng.uniform(.48,.55),rng.uniform(-.104,.11))
            put(chairs[v%2],cx,cy,0,turn+rng.uniform(-.29,.29))
            if state=='for two':
                put(service[(i+j)%4],*relative(j*.194,0),h,turn,absolute=True)
        if state=='coffee':
            put(plates,*relative(-.06,.055),h,rng.random(),absolute=True)
        if state=='bill':
            put(slip,*relative(-.122,-.08),h,rng.random(),absolute=True)
        if v!=1 and state!='bare':
            xx,yy=relative(.018,.228)
            put(lit_wick,xx,yy,h,absolute=True)
            bulb(xx,yy,h+.206,.58,.068,(1,.47,.135))

    # Vary the open shops and colour temperatures. The pendants are clipped
    # beneath existing canopies. Throw the light into the rooms and onto the walk.
    warm,day,cool=(1,.56,.26),(1,.82,.64),(.62,.82,1.)
    shopfronts=[
        (19.,8.62,1,18,warm),(14.,9.12,1,15,warm),(9.05,9.32,1,18,day),
        (4.1,9.54,1,0,warm),(-.88,9.46,1,6,cool),(-5.86,9.24,1,18,warm),
        (-10.7,8.96,1,11,warm),(-15.8,8.27,1,7,day),(-20.67,7.31,1,17,warm),
        (12.4,-4.72,-1,21,warm),(7.38,-4.63,-1,8,warm),(2.37,-4.67,-1,19,day),
        (-2.62,-4.82,-1,10,cool),(-7.62,-5.,-1,9,day),(-12.59,-5.36,-1,14,warm),
        (-17.5,-5.98,-1,21,warm)]
    for x,y,side,power,col in shopfronts:
        if not power:continue
        bulb(x,y+side*1.25,2.21,power,.43,col)
        if power>10:
            put(shade,x,y-side*1.70,3.315,absolute=True)
            bulb(x,y-side*1.70,2.47,.31*power,.20,col)
    # Interior spill, a couple of lit rooms at the bend, a television in the distance.
    for x,y,z,power,col in [(-35.6,1.45,2.18,17,warm),(-36.15,3.7,5.8,18,cool),
                            (-36.48,8.67,5.9,25,warm),(-27,6.,1.63,7,day)]:
        bulb(x,y,z,power,.38,col)

    # The night chemist. A blade sign projecting into the path, normal along x.
    cross=lit('Chemist',(.029,1.,.25),.046)
    k=life.Kit()
    k.box(-.017,.017,-.025,.025,.3,.846,p['frame'])
    for d,mat in [(0.,p['frame']),(.012,cross)]:
        k.box(-.04-d,.04+d,-.103+d,.103-d,-.305+d,.305-d,mat,.006)
        k.box(-.039-d,.039+d,-.305+d,.305-d,-.103+d,.103-d,mat,.006)
    put(k.mesh('Late pharmacy'),-.84,7.89,2.53,absolute=True)
    bulb(-.8,7.59,2.4,.315,.22,(.13,1,.4))

    # Delivery bicycles. Keep the stands, front-wheel turns and uneven spacing.
    for x,y,a,lady,col in [(5.7,5.9,-.09,True,'854931'),(-11.5,-1.67,.2,False,'295455')]:
        for o in life.bicycle(lady,col,steer=19.):
            put(o,x,y,0,a)
    for i,(x,y) in enumerate([(21.1,7.),(12.92,6.42),(10.13,-1.57),(-10.94,5.88),(-14.92,-3.26)]):
        for o in dress.tub(821+i,wide=.47+.05*(i%3),high=.36+.08*(i%2)):
            put(o,x,y)
    # A slightly sagging run over one café, strapped to the soffit.
    k=life.Kit()
    def string(u):
        return (13+8.1*u,6.44-.42*u,3.33-.17*u-.59*sin(u*pi))
    k.tube([string(i/60) for i in range(61)],.005,p['frame'],6)
    for j in range(17):
        x,y,z=string((j+.52)/17)
        k.turned([(.01,0),(.014,-.041)],p['frame'],(x,y,z),n=8)
        k.turned([(.01,-.035),(.027,-.055),(.024,-.077),(0,-.091)],p['glow'],(x,y,z),n=12)
        if j%4==1:bulb(x,y,z-.14,1.23,.2,warm)
    put(k.mesh('The crooked run'),0,0,0,absolute=True)
    return group


def polar(a,r,z):
    return (cos(a)*r,sin(a)*r,z)


def counter(p, rng):
    """A dry joint between each pair of cast arcs. Two opposing service gaps.
    The ribs are modelled individually to catch light from the room and to
    keep the reflection moving past a seated eye. The cap has a rolled edge.
    """
    k=life.Kit()
    cap=M.surface('Lakki • cast glass, honed','marble_01','577769',.15,.04,.00018,rough=.18)
    tiles=[M.paint('Cast glass '+str(i),c,.188+.018*(i%3)) for i,c in
           enumerate(['1a443b','1e594c','1e4d44','2b6152','316859','356d63'])]
    wash=lit('Recessed strip',(1,.63,.30),.102)
    tilt=random.Random(1936)
    def arc(a,b,section,look,n=9,angle=0):
        # Set each narrow rib independently about its centre, a fraction of a degree either way.
        cx,cy,_=polar((a+b)*.5,4.6165,0)
        def point(t,r,z):
            x,y,_=polar(t,r,z)
            dx,dy=x-cx,y-cy
            return cx+dx*cos(angle)-dy*sin(angle),cy+dx*sin(angle)+dy*cos(angle),z
        k.grid([[point(t,r,z) for r,z in section] for t in np.linspace(a,b,n)],look,round=True)
        for t,flip in [(a,False),(b,True)]:
            k.add([point(t,r,z) for r,z in section],
                  [tuple(reversed(range(len(section)))) if flip else tuple(range(len(section)))],look)
    for j in range(2):
        lo,hi=pi*j+.134,pi*(j+1)-.134
        for i in range(16):
            a=lo+i*(hi-lo)/16
            b=a+(hi-lo)/16-.00057
            arc(a,b,[(4.18,.012),(4.61,.012),(4.61,1.016),(4.18,1.016)],tiles[0])
            arc(a,b,[(4.10,1.006),(4.807,1.006),(4.839,1.024),(4.844,1.053),
                     (4.833,1.075),(4.79,1.084),(4.10,1.084)],cap)
            arc(a,b,[(4.69,1.007),(4.72,1.007),(4.72,.998),(4.69,.998)],wash)
            for x in np.linspace(a,b,15,endpoint=False):
                y=x+(b-a)/15-.00054
                arc(x,y,[(4.602,.086),(4.631,.086),(4.631,1.008),(4.602,1.008)],rng.choice(tiles),3,tilt.uniform(-pi/180,pi/180))
            k.tube([polar(a+.03,r,.204) for r in (4.61,4.77)],.014,p['brass'])
        k.tube([polar(t,4.77,.203) for t in np.linspace(lo,hi,92)],.019,p['brass'],12)
    return k.mesh('Bar • cast in 32 lengths')


def barstool(p):
    k=life.Kit()
    for i in range(3):
        a=2*pi*i/3
        k.tube([polar(a,.214,0),polar(a,.13,.738)],.018,p['wood'],12)
    k.tube([polar(a,.183,.273) for a in np.linspace(0,2*pi,33)],.012,p['brass'])
    k.turned([(0,.706),(.175,.706),(.189,.721),(.19,.742),(.181,.753),(.119,.75),(0,.738)],p['wood'],n=34)
    return k.mesh('High stool')


def bottle(p,style):
    k=life.Kit()
    glass=M.glass('Cellar glass '+str(style),('628054','927139','a7b5ad')[style])
    k.turned([(0,.01),(.032,0),(.036,.006),(.037,.189),(.034,.204),
              (.016,.231),(.013,.25),(.013,.299),(.015,.30),(.015,.31),(.011,.31),
              (.01,.25),(.033,.188),(.032,.018),(0,.019)],glass,n=24)
    if style!=2:
        k.turned([(.0375,.052),(.0375,.128+.04*style)],p['linen'] if style else p['bone'],n=24)
        k.turned([(.0378,.06),(.0378,.064)],p['ribbon'],n=24)
    return k.mesh('Open wine')


def lamp_post(p):
    """Table-sized rose on the bar, a narrow spun dish, a glowing opal lens."""
    k=life.Kit()
    k.turned([(0,0),(.105,0),(.084,.011),(.029,.034),(.016,.081),(.012,1.26),
              (.025,1.273),(.075,1.29),(.13,1.28)],p['brass'],n=24)
    k.turned([(.178,1.297),(.134,1.362),(.081,1.392),(.035,1.394),(0,1.396)],
             p['frame'],n=36)
    k.turned([(0,1.201),(.062,1.211),(.115,1.239),(.164,1.275),(.177,1.298),(0,1.301)],
             p['light'],n=40)
    return k.mesh('Reading lamp • spun brass')


def linen_jacket(p):
    """A sleeve hanging from a folded jacket laid over a stool."""
    k=life.Kit()
    cloth=life.canvas('Tailored linen','ae9c81')
    def drape(u,v):
        t=max(0, v-.57)
        return (.198*u+.02*sin(v*5), -.155+.57*v-.51*t+.015*sin(9*u+v*6),
                .776+.025*sin(u*5.8+v)**2-1.1*t+.007*sin(u*21+v))
    k.grid([[drape(u,v) for u in np.linspace(-1,1,37)] for v in np.linspace(0,1,34)], cloth)
    k.tube([drape(u,1.) for u in np.linspace(-1,1,43)],.0024,cloth,6)
    k.tube(life.spline([(-.15,.03,.79),(-.1,.22,.81),(.04,.257,.55),(.1,.22,.19)],36),
           .053,cloth,12,flat=.55,up=(0,1,0))
    for i in range(3):
        k.tube([(.08,.235,.232+i*.014),(.08,.25,.232+i*.014)],.005,p['frame'])
    return k.mesh('Jacket left on the stool')


def pass_shelf(p, cold):
    """A loose two-tier rack standing on the old stall. The wall behind is intact."""
    k=life.Kit()
    for side in (-1,1):
        for v in (-.16,.16):
            k.box(side*1.28-.013,side*1.28+.013,v-.013,v+.013,0,1.43,p['frame'])
    for h in (0,.56,1.37):
        k.box(-1.32,1.32,-.194,.194,h,h+.026,p['silver'],.006)
    k.box(-1.24,1.24,-.157,-.123,1.35,1.37,p['light'])
    for i,x in enumerate([-1.08,-.68,-.37,.32,.83]):
        if (i+cold)%2:
            k.turned([(0,0),(.107,0),(.142,.031),(.142,.187),(.148,.19),
                      (.148,.20),(.138,.20),(.137,.034),(0,.008)],p['silver'],(x,0,.026),n=32)
            k.tube([(x,0,.065),(x+.17,.045,.334)],.011,p['wood'])
        for j in range([5,2,0,8,3][i]):
            k.turned([(0,0),(.073,0),(.115,.021),(.117,.027),(.066,.008),(0,.007)],
                     p['bone'],(x,0,.586+j*.012),n=28)
    return k.mesh('Standing pass • open kitchen')


def kitchen_steam():
    """A thin, irregular volume just above the pan on the cold pass."""
    vapour=bpy.data.materials.new('Steam in sidelight')
    vapour.use_nodes=True
    nodes,links=vapour.node_tree.nodes,vapour.node_tree.links
    nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial')
    scatter=nodes.new('ShaderNodeVolumeScatter')
    scatter.inputs['Color'].default_value=(.79,.87,.88,1.)
    tex=nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value=3.8
    tex.inputs['Detail'].default_value=3.
    tex.inputs['Distortion'].default_value=.7
    remap=nodes.new('ShaderNodeMapRange')
    remap.inputs['From Min'].default_value=.43
    remap.inputs['From Max'].default_value=.68
    remap.inputs['To Max'].default_value=3.4
    links.new(tex.outputs[0],remap.inputs[0])
    links.new(remap.outputs[0],scatter.inputs['Density'])
    links.new(scatter.outputs[0],out.inputs['Volume'])
    k=life.Kit()
    # Closed rings with a taper at either end. A free draught under the shelf.
    rings=[]
    for t in np.linspace(0,1,26):
        r=.002+.092*sin(pi*t)**.68
        rings.append([(.054*t+.028*sin(7*t)+r*cos(w),.036*sin(5*t)+r*sin(w),.32*t)
                      for w in np.linspace(0,2*pi,18,endpoint=False)])
    for low,high in zip(rings,rings[1:]):
        k.add(low+high,[(i,(i+1)%18,18+(i+1)%18,18+i) for i in range(18)],vapour)
    k.add(rings[0],[tuple(reversed(range(18)))],vapour)
    k.add(rings[-1],[tuple(range(18))],vapour)
    return k.mesh('Steam above the stockpot')


def supper(p, variant):
    """The last bites of a shared plate. Off-centre lemon slice, olives and oil."""
    k=life.Kit()
    glaze=p['bone'] if variant!=1 else p['blue']
    k.turned([(0,.003),(.058,.003),(.059,0),(.068,0),(.069,.005),
              (.117,.020),(.122,.028),(.12,.031),(.108,.027),(.079,.011),(0,.009)],
             lambda j: p['ribbon'] if j==6 else glaze,n=48)
    oil=M.paint('Olive oil','ba933f',.097)
    flesh=M.paint('Lemon flesh','f4e394',.35)
    pit=M.paint('Olive','453031',.23)
    crust=M.paint('Crumb','d3af77',.56)
    for x,y,r in [(-.032,.018,.026),(.016,-.034,.012),(-.009,-.013,.007)]:
        k.turned([(0,.0106),(r,.0108),(r*.97,.0112),(0,.0112)],oil,(x,y,0),n=28)
    k.turned([(0,0),(.024,0),(.024,.009),(.021,.009),(.021,.008),(0,.008)],
             lambda j: flesh if j==4 else p['fruit'],(.021,.033,.011),n=28)
    for i in range(7):
        a=i*2*pi/7
        k.tube([(.021+r*cos(a),.033+r*sin(a),.0191) for r in (.001,.02)],.00042,p['bone'],5)
    for i in range(variant+1):
        x=-.04+.02*i
        k.turned([(0,-.009),(.006,-.007),(.009,0),(.006,.007),(0,.009)],
                 pit,(x,-.026,.020),(.41,.78,.4),n=18)
    for i in range(6):
        a=i*.29-.71
        k.box(.054*cos(a),.054*cos(a)+.005,.054*sin(a),.054*sin(a)+.004,.010,.014,crust,.001)
    # A fork down on the rim with the tines touching the dish.
    k.tube([(-.021,-.05,.014),(-.04,-.093,.031),(-.079,-.181,.012)],
           .006,p['silver'],10,flat=.38)
    for i in range(4):
        x=-.028+.0044*i
        k.tube([(x,-.05,.014),(x+.012,-.022,.012)],.00097,p['silver'])
    return k.mesh('Lemon and the last olives')


def specials(p):
    """Oak easel and a slate facing people arriving from outside."""
    k=life.Kit()
    slate=M.paint('Slate','283430',.73)
    for j in (-1,1):
        x=j*.29
        for y in (-.24,.24):
            k.tube([(x,y,.001),(x,0,1.25)],.023,p['top'],8)
        k.tube([(x,-.16,.41),(x,.16,.41)],.004,p['brass'])
    k.box(-.3,.3,-.03,.03,.32,1.22,p['top'],.013)
    k.box(-.252,.252,-.036,.036,.365,1.17,slate,.002)
    k.box(-.27,.27,-.09,.032,.322,.354,p['top'],.004)
    k.tube([(.14,-.062,.36),(.213,-.062,.36)],.006,p['bone'])
    return k.mesh('The board at the door')


def chair_linen(p):
    """Washed linen caught over one end of the chair back. Folds tighten over the rail."""
    k=life.Kit()
    def fold(u,v):
        x=.085+.117*u+.018*sin(v*6)
        y=.244-.049*(x/.25)**2
        d=.017*sin(6.2*u+.8*v)+.007*sin(13*u+v)
        if v<0: return (x,y-.043+d,.777+v*.26)
        if v<.21:
            a=pi*v/.21
            return (x,y-.043*cos(a)+d,.777+.034*sin(a))
        return (x,y+.043+d+.023*(v-.21),.777-(v-.21)*(.53+.048*u))
    for a,b,mat in ((-1,-.94,p['ribbon']),(-.94,1,p['linen'])):
        k.grid([[fold(u,v) for u in np.linspace(a,b,24)] for v in np.linspace(-1,1,71)],mat)
    k.tube([fold(u,1) for u in np.linspace(-1,1,33)],.002,p['linen'])
    return k.mesh('Table linen on a chair')


def market(matrix=None, enabled=True, palms=True):
    """The proposed bar and covers on the actual market plan. Matrix is moves.MARKET
    for the town, identity for the isolated parcel. Take out young palms on that
    pass only, or pass palms=False to keep existing trees. The plot stays put.
    """
    import palm
    if COURT in bpy.data.collections:
        group=bpy.data.collections[COURT]
        visibility(group, enabled)
        return group
    if not enabled:
        return None
    base=Matrix(matrix) if matrix is not None else Matrix.Identity(4)
    group=bpy.data.collections.new(COURT)
    bpy.context.scene.collection.children.link(group)
    def period(o):
        if palms and re.fullmatch(r'Palm [0-9]+ of the court(?:[.][0-9]+)?', o.name):
            return True
        if o.name.startswith(('Court lawn ', 'Court shrub_', 'Court • beds', '16 • Context • four paths and stone edging')):
            return True
        return o.name.startswith('16 • Context • ') and any(
            key in o.name for key in ('garden standard', 'opal globe'))
    group["stood_here"]=json.dumps([(o.name, o.hide_render, o.hide_viewport)
                                    for o in bpy.context.scene.objects if period(o)])
    visibility(group, True)
    def put(data,x,y,z=.012,a=0):
        obj=data if isinstance(data,bpy.types.Object) else bpy.data.objects.new(data.name,data)
        obj.matrix_world=base@Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z')
        group.objects.link(obj)
        return obj
    def source(point,w,size=.24,col=(1.,.47,.19)):
        data=bpy.data.lights.new('Evening','POINT')
        if col[0]>.9:
            col=(1.,.568,.224)
            w*=.46 if point[2]>1.8 else .71 if point[2]<1.0 else .83
        data.color,data.energy,data.shadow_soft_size=col,w,size
        return put(data,*point)
    rng=random.Random(1322)
    if palms:
        # Grow each palm on the surveyed root. The isolated parcel does not include the garden.
        roots=[(.955,-.0069,10.55),(3.0838,-1.8672,11.82)]
        for j,(x,y,tall) in enumerate(roots):
            original=next((ob for ob in bpy.context.scene.objects
                           if ob.name.startswith(f'Palm {j+1} of the court')),None)
            if original is not None:
                x,y,_=base.inverted()@original.matrix_world.translation
            put(palm.make(tall,seed=11+j,crown=1.18,name='Two palms • mature '+str(j)),x,y,-.05)
    p=palette()
    for name,strength in [('light',.059),('glow',.94)]:
        p[name].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=strength
    opal=p['light'].node_tree.nodes['Principled BSDF']
    opal.inputs['Base Color'].default_value=(.67,.33,.098,1.)
    opal.inputs['Emission Color'].default_value=(1.,.555,.18,1.)
    opal.inputs['Roughness'].default_value=.49
    put(counter(p,rng),0,0,0)
    chairs=[chair(p),seats(p)]
    stool=barstool(p)
    table=[pedestal(p,0),pedestal(p,1),pedestal(p,2)]
    wine=[bottle(p,i) for i in range(3)]
    glass,bill_,coffee=wick(p),bill(p),half_cleared(p)
    plates=[setting(p,i) for i in range(4)]
    # The lamps on poles and the glow around the edge do different jobs.
    post=lamp_post(p)
    for t,w in [(1.92,12.),(3.77,24.),(5.42,12.)]:
        put(post,*polar(t,4.26,1.084),a=t)
        source(polar(t,4.26,2.21),w,.106,(1.,.64,.32))
    for i in range(14):
        t=2*pi*(i+.47)/14
        if i%7 in (0,6) or i in (3,8,11):continue
        put(glass,*polar(t,4.57,1.085))
        source(polar(t,4.57,1.286),.42,.06)
        for j in range(rng.choice((0,1,1,2))):
            obj=put(wine[(i+j)%3],*polar(t+.035+j*.026,4.34+rng.uniform(-.028,.05),1.085))
            obj.scale=(1,1,rng.uniform(.66,1.07))
        if i%3!=2:put(coffee,*polar(t-.09,4.59,1.085),a=t)
    jacket=linen_jacket(p)
    cloth=chair_linen(p)
    # The gap at either end of each arc must remain open.
    for i,t in enumerate((.28,.40,.516,1.,1.47,1.69,1.85,2.42,2.55,2.87,
                          3.41,3.76,3.91,4.04,4.47,4.88,5.06,5.21,5.7,5.97)):
        pos=polar(t,5.15+rng.uniform(.03,.31),.013)
        put(stool,*pos,a=rng.uniform(0,pi))
        if i in (2,12):
            put(jacket,*pos,a=t-pi/2)
    # A table on either side of the ring, leaving all four entrances open.
    for side in range(2):
        for i in range(20+8*side):
            if i%(5+2*side)==0:continue
            a=i*2*pi/(20+8*side)+rng.uniform(-.038,.038)
            rad=(7.41 if not side else 11.31)+rng.uniform(-.12,.13)
            x,y,_=polar(a,rad,0)
            alpha=a+pi/2+rng.uniform(-.22,.22)
            def relative(u,v):
                return (x+u*cos(alpha)-v*sin(alpha),y+u*sin(alpha)+v*cos(alpha))
            style=(i//4+side)%3
            desk=put(table[style],x,y,a=alpha)
            desk['ring'],desk['place']=side,i
            for j in (-1,1):
                if i%7==6 and j==-1:continue
                turn=alpha-j*pi/2
                cx,cy=relative(j*rng.uniform(.5,.64),rng.uniform(-.11,.11))
                turn+=rng.uniform(-.31,.31)
                if (side,i,j) in ((0,2,1),(0,3,-1),(1,11,1),(1,18,1)):
                    cx,cy=relative(j*.87,-.21)
                    turn+=.68*j
                put(chairs[style%2],cx,cy,a=turn)
                if (side,i,j) in ((0,2,-1),(1,11,1),(1,18,1)):
                    put(cloth,cx,cy,a=turn)
                if style==0 and i%4!=2:
                    put(plates[(i+j)%4],*relative(j*.194,0),.762,a=turn)
            if i%4==2:
                put(bill_,*relative(.123,-.087),.762,a=a)
            elif style!=0 and i%5!=3:
                put(coffee,*relative(.01,-.068),.762,a=alpha)
            if i%5 not in (1,4):
                gx,gy=relative(.02,.206)
                put(glass,gx,gy,.762)
                strength=rng.uniform(.22,.6)
                quiet=side and i in (13,15,16,17,18,19)
                source((gx,gy,1.009),strength*(.14 if quiet else .69),.081)
            if i%4==1:
                put(wine[i%3],*relative(-.084,.204),.762)
    # Place each rack over an existing marble stall at 0.90 m.
    for t,cold,w in [(.296,1,18), (1.20,0,31), (2.37,0,17)]:
        put(pass_shelf(p,cold),*polar(t,13.60,.902),a=t-pi/2)
        if cold:
            # On this rack the pot at x = -0.37 m starts at the upper side of the bottom shelf.
            x,y,z=polar(t,13.60,1.128)
            put(kitchen_steam(),x-.37*sin(t),y+.37*cos(t),z,a=t-pi/2)
        for j in (-1,1):
            source(polar(t+.044*j,13.36,2.10),w*.50,.165,(.42,.71,1) if cold else (1,.51,.19))
        for i in range(4-cold):
            put(wine[(i+cold)%3], *polar(t-.045+.009*i,13.52,1.488))
    for x,y,z,power in [(.51,-1.34,.29,13), (2.50,-2.65,.3,9)]:
        source((x,y,z),power,.28,(1,.54,.19))
    # Set small tables for two between columns. Leave both axes open to the street.
    # The centres are one bay apart. The front of a chair faces its own table.
    suppers=[supper(p,j) for j in range(3)]
    for i in range(16):
        if i%4==0:continue
        a=i*pi/8
        alpha=a+pi/2
        x,y,_=polar(a,9.46,0)
        def place(u,v,z):
            return (x+u*cos(alpha)-v*sin(alpha),y+u*sin(alpha)+v*cos(alpha),z)
        desk=put(table[0 if i%3 else 1],x,y,a=alpha)
        desk['ring'],desk['place']=2,i
        for j in (-1,1):
            turn=alpha-j*pi/2
            point=place(j*rng.uniform(.54,.71),rng.uniform(-.16,.16),.012)
            turn+=rng.uniform(-.46,.46)
            if (i,j) in ((2,1),(11,1),(9,-1)):
                point=place(j*.825,.205,.012)
                turn-=.59*j
            put(chairs[(i+j//2)%2],*point,a=turn)
            if (i,j)==(2,1): put(cloth,*point,a=turn)
            if j==1 or i%3:
                put(suppers[(i+j)%3],*place(j*.162,.012,.762),a=turn+rng.uniform(-.18,.18))
        if i%3!=1:
            put(glass,*place(.012,-.226,.762))
            source(place(.012,-.226,1.032),.046 if i==2 else .21,.075,(1.,.59,.275))
        if i==2:
            put(bill_,*place(-.196,.204,.762),a=alpha-.47)
        put(wine[i%3],*place(.026,.227,.762))
    for a in (.596,1.11,2.43,2.81,3.44,3.91,4.55,5.24,5.93):
        put(suppers[int(a*10)%3],*polar(a,4.664,1.085),a=a+pi/2)
    put(specials(p),-13.66,1.13,.012,pi*.38)
    # Short continuous runs concealed below the lip. No ring of point reflections.
    for a,length in ((.43,1.18),(1.27,.74),(1.76,1.28),(2.6,.84),(3.62,.92),(4.11,1.21),(5.5,1.32)):
        strip=bpy.data.lights.new('Under the counter','AREA')
        strip.shape,strip.size,strip.size_y='RECTANGLE',length,.075
        strip.color,strip.energy=(1.,.61,.27),.64*length
        put(strip,*polar(a,4.748,.994),a=a+pi/2)
    # A dark run opposite our table, with more light inside the bar.
    for a,power in ((.53,22.),(1.92,19.),(2.88,5.),(3.87,1.5),(4.68,4.),(5.52,19.)):
        data=bpy.data.lights.new('Light reflected from the ring','SPOT')
        data.color,data.energy,data.shadow_soft_size=(1,.568,.224),power,.22
        data.spot_size,data.spot_blend=1.79,.92
        put(data,*polar(a,8.7,5.01))
    return group
