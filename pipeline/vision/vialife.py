"""A proposed Thursday evening on Via Querini. Build into future.GROUP only.
Dimensions are in metres on the same local plan as the shop interiors.
"""
from math import cos, sin, pi
from mathutils import Matrix, Vector
import numpy as np
import life
import materials as M


def van(p):
    """Compact panel van facing west. Left rear door open, bread trays inside."""
    k=life.Kit()
    enamel=p['enamel']
    seal=p['tyre']
    for x in (-1.33,1.37):
        for side in (-1,1):
            life.wheel(k,x,.764*side,.316,.185,side,(seal,p['silver'],p['frame']),holes=8)
    k.box(-2.05,2.1,-.73,.73,.305,.473,seal,.082)
    k.box(-1.91,2.04,-.898,.898,.625,1.077,enamel,.058)
    k.box(-1.8,2.05,-.896,.896,.545,.79,enamel,.075)
    k.box(-.5,2.08,-.865,.865,1.851,1.95,enamel,.046)
    # End the floor at the loading lip. Keep the back of the cargo area open.
    k.box(-.27,2.087,-.80,.80,1.049,1.081,p['wood'])
    k.box(-.315,-.275,-.81,.81,1.02,1.895,seal)
    k.box(-1.87,-.29,-.827,.827,1.055,1.819,p['pane'],.092)
    for j in (-1,1):
        y=j*.84
        k.box(-.36,2.05,y-.049,y+.049,.976,1.88,enamel,.041)
        k.box(-.25,1.91,y-.058,y+.058,1.17,1.741,p['dust'],.029)
        k.box(-.85,.93,y-.051,y+.051,.349,.68,enamel,.024)
        k.box(-1.80,-1.74,y-.018,y+.018,.98,1.77,seal,.011)
        k.box(-.49,-.403,y-.018,y+.018,.985,1.84,enamel,.01)
        k.box(-.89,-.68,j*.90-.021,j*.90+.021,.924,.966,seal,.018)
        k.box(-1.73,-1.51,j*1.01-.041,j*1.01+.041,1.103,1.23,seal,.032)
        k.tube([(-1.73,y,1.16),(-1.68,j*1.,1.13)],.019,seal)
        k.box(-.86,1.04,j*.90-.012,j*.90+.012,.53,.596,seal,.01)
        k.box(2.022,2.114,y-.045,y+.045,.75,1.444,p['rear'],.036)
        for z in (.78,1.49):
            k.box(2.015,2.14,y-.036,y+.036,z,z+.033,seal,.006)
        # Each leaf is made in its own hinge coordinates.
        hinge=Matrix.Translation((2.083,y,0))@Matrix.Rotation(1.89 if j==1 else 0,4,'Z')
        a,b=sorted((0,-j*.834))
        k.box(-.034,.034,a,b,.661,1.883,enamel,.03,hinge)
        k.box(.032,.045,a+.078,b-.078,1.179,1.775,p['pane'],.006,hinge)
        k.box(.045,.07,a+.11,b-.56,.945,1.001,seal,.009,hinge)
    k.box(-2.12,-1.79,-.858,.858,.613,1.018,enamel,.068)
    k.box(-2.141,-2.11,-.501,.501,.613,.836,seal,.011)
    k.box(-1.80,-.23,-.83,.83,1.784,1.884,enamel,.045)
    k.box(2.04,2.187,-.90,.90,.459,.633,seal,.039)
    k.box(2.10,2.13,-.667,-.273,.721,.815,p['dust'],.009)
    for j in range(3):
        z=1.081+j*.135
        k.box(1.43,2.02,.046,.654,z,z+.122,p['slip'],.008)
        k.box(2.021,2.027,.208,.485,z+.055,z+.095,seal,.003)
        k.box(1.43,2.02,.04,.659,z+.12,z+.135,p['ribbon'],.004)
    return k.mesh('The delivery at the baker')


def scooter(p,colour):
    k=life.Kit()
    shell=M.paint('Enamelled apron',colour,.235,.25)
    black=p['tyre']
    for x in (-.618,.66):
        life.wheel(k,x,0,.237,.11,1,(black,p['silver'],black),holes=7,hub=.046)
        # A rolled mudguard, with a return on each side.
        k.grid([[(x+(.282-.038*u*u)*cos(t),.083*u,.237+(.282-.038*u*u)*sin(t))
                 for u in np.linspace(-1,1,9)] for t in np.linspace(.29,2.71,23)],shell,round=True)
    k.box(-.64,.53,-.172,.172,.199,.235,black,.018)
    k.box(.07,.81,-.206,.206,.368,.717,shell,.13)
    k.box(.01,.768,-.183,.183,.682,.785,black,.049)
    k.grid([[(-.424+.11*sin(t*3)+.085*u*u,.226*u,.219+.617*t)
             for u in np.linspace(-1,1,26)] for t in np.linspace(0,1,26)],shell,round=True)
    k.tube([(-.62,0,.234),(-.44,0,.65),(-.371,0,.974)],.043,shell,14)
    k.tube([(-.291,-.35,.954),(-.397,-.12,.994),(-.397,.12,.994),(-.291,.35,.954)],.017,p['silver'])
    k.turned([(0,0),(.078,0),(.079,.065),(.048,.116),(0,.12)],shell,(-.47,0,1.),(1,0,0))
    k.turned([(0,0),(.066,.002),(.07,.013)],p['pane'],(-.482,0,1.),(1,0,0))
    for j in (-1,1):
        k.tube([(-.34,j*.22,.98),(-.37,j*.26,1.16),(-.382,j*.295,1.19)],.006,p['silver'])
        axis=(.92,-j*.32,.21 if j==1 else .33)
        hub=(-.403,j*.308,1.215)
        k.turned([(0,0),(.042,.011),(.055,.03),(.055,.039),(.049,.039),(.048,.032)],black,
                 hub,axis,n=36)
        k.turned([(.049,.034),(.033,.037),(0,.039)],p['mirror'],hub,axis,n=36)
        k.tube([(.041,j*.082,.209),(.128,j*.167,.013)],.012,black)
        k.box(.076,.149,j*.167-.02,j*.167+.02,0,.013,black,.004)
    k.box(.798,.842,-.089,.089,.591,.652,p['rear'],.015)
    return k.mesh('Scooter at the kerb')


def pram(p):
    k=life.Kit()
    fabric=life.canvas('Pram hood','445564')
    for a in (-1,1):
        for b in (-1,1):
            x,y=a*.307,b*.256
            k.turned([(.082,-.016),(.104,-.016),(.107,.015),(.082,.016),(.082,-.016)],
                     p['tyre'],(x,y,.107),(0,1,0))
            for t in np.linspace(0,pi,6,endpoint=False):
                k.tube([(x+q*cos(t),y,.107+q*sin(t)) for q in (-.089,.089)],.003,p['silver'])
            k.tube([(x,y,.107),(-x,y,.636)],.014,p['frame'])
        k.tube([(-.303,a*.247,.61),(-.5,a*.247,.968)],.013,p['frame'])
    k.tube([(-.5,-.25,.968),(-.5,.25,.968)],.024,p['tyre'])
    k.box(-.34,.39,-.25,.25,.456,.68,fabric,.091)
    arc=[(.186+.214*sin(t),.674+.247*cos(t)) for t in np.linspace(-.37,1.54,19)]
    k.grid([[(x,y,z) for x,z in arc] for y in (-.238,.238)],fabric)
    for j in (-1,1):
        k.slab([*arc,(.104,.674)],j*.238-.002,j*.238+.002,fabric)
    return k.mesh('Pram on the walk')


def clothes(p):
    k=life.Kit()
    def wire(t):
        return (4.24*t,0,5.88-.27*sin(t*pi)+.16*t)
    k.tube([wire(t) for t in np.linspace(0,1,31)],.006,p['cable'])
    for t in (0.,1.):
        x,y,z=wire(t)
        k.tube([(x,y,z),(x,.89,z-.04)],.014,p['frame'])
    for j,(start,w,drop) in enumerate([(.041,.63,.61),(.265,.48,.78),(.59,.51,.63),(.753,.73,.98)]):
        def hem(u,v):
            x,_,z=wire(start+u*w/4.24)
            return (x+.06*v*v,.03*cos(17*u+j)+.16*v**2,z-drop*v-.037*sin(pi*u)*v)
        k.grid([[hem(u,v) for v in np.linspace(0,1,11)] for u in np.linspace(0,1,21)],
               p[['linen','ribbon','linen','cord'][j]])
        for u in (.04,.96):
            x,_,z=hem(u,0)
            k.box(x-.009,x+.009,-.02,.02,z-.055,z+.04,p['wood'],.002)
    return k.mesh('Washing over the shop')


def seat_lamps(scene,group):
    """Measure the underside of the actual canopy before hanging the pendants."""
    import bpy
    group.hide_viewport=True
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    pools=[o for o in group.objects if o.type=='LIGHT']
    hidden=[]
    for fixture in [o for o in group.objects if o.name.startswith('Spun pendants')]:
        x,y,_=fixture.location
        pool=min(pools,key=lambda ob:(ob.location-Vector((x,y,2.47))).length)
        assert (pool.location-Vector((x,y,2.47))).length<.02
        hit,here,normal,_,obj,_=scene.ray_cast(graph,Vector((x,y,2.1)),Vector((0,0,1)),distance=2.2)
        if hit and normal.z<-.5 and here.z>2.92:
            fixture.location.z=here.z+.007
            pool.location.z=here.z-.845
            print('HUNG',round(x,2),round(y,2),round(here.z,3),obj.name,flush=True)
        else:
            print('NO CANOPY',round(x,2),round(y,2),flush=True)
            hidden.extend([fixture,pool])
    group.hide_viewport=False
    for obj in hidden:
        group.objects.unlink(obj)
    bpy.context.view_layer.update()


def build(group,rooms,top=None,window=None):
    """The loose part of the street, on the local standalone sheet."""
    import future
    p=future.palette()
    p.update(mirror=M.paint('Convex silvered glass','cfdbde',.041,1.),tyre=M.paint('Rubber','282727',.62),enamel=M.paint('Dairy white','e1decc',.31,.17),
             dust=M.paint('Service panel','bfc6be',.34),pane=M.paint('Smoked pane','293643',.099,.35),
             rear=M.paint('Red reflector','922116',.207,.26))
    import bpy
    def put(mesh,where,turn=0):
        ob=bpy.data.objects.new(mesh.name,mesh)
        group.objects.link(ob)
        ob.matrix_world=Matrix.Translation(Vector(where))@Matrix.Rotation(turn,4,'Z')
        return ob
    def bulb(where,w,size,col):
        data=bpy.data.lights.new('Sidelight','POINT')
        data.energy,data.shadow_soft_size,data.color=w,size,col
        return put(data,where)
    def ground(x,y,road=False):
        return top(x,y) if top is not None else (-.132 if road else 0.)
    put(van(p),(-9.74,.52,ground(-9.74,.52,True)),.115)
    bulb((-7.87,1.03,1.55),1.65,.085,(1.,.79,.56))
    for x,y,a,tone in [(11.68,3.99,-.12,'365763'),(9.36,4.19,.064,'d3cbbc'),(-18.26,3.026,.28,'803f32')]:
        road=ground(x,y,True)
        falls=[ground(x+k*cos(a),y+k*sin(a),True) for k in (-.618,.66)]
        if top:assert all(q<-.11 for q in falls) and ground(x,y+.72)>-.1,(x,falls)
        ob=put(scooter(p,tone),(x,y,road),a)
        ob.matrix_world=ob.matrix_world@Matrix.Rotation((falls[0]-falls[1])/1.278,4,'Y')
        print('PARKED',x,y,round(road,3),[round(v,3) for v in falls],flush=True)
    put(pram(p),(10.42,6.75,ground(10.42,6.75)),1.06)
    if window:
        from math import atan2
        centre,tangent=window
        out=Vector((tangent.y,-tangent.x,0))
        # The brackets land on the upper storey at the bend. Both low rows are single storey.
        start=centre+out*1.022-tangent*1.91
        put(clothes(p),(start.x,start.y,-.087),atan2(tangent.y,tangent.x))
        bulb(centre-out*1.46+Vector((.0,.0,1.17)),9.,.32,(1.,.635,.358))
        # Only the lamp inside the room lights the linen.
    # One unwatered pot at the far end of the walk, under the lip of the awning.
    pot=life.Kit()
    clay=M.paint('Fired terracotta','a75c40',.75)
    pot.turned([(0,0),(.14,0),(.187,.321),(.202,.314),(.202,.348),(.183,.352),(.178,.299),(0,.299)],clay)
    for x in range(8):
        a=x*2.44
        pot.tube([(0,0,.29),(.093*cos(a),.093*sin(a),.49),
                  (.159*cos(a),.159*sin(a),.51+.07*sin(3*a))],.004,p['wood'])
    put(pot.mesh('Last pot under the eaves'),(-9.14,5.58,ground(-9.14,5.58)))
    # Cable sags between four spans of shopfront.
    line=life.Kit()
    line.tube([(-7+19*t,9.18+.22*sin(t*3.8),3.28-.174*abs(sin(t*4*pi)))
               for t in np.linspace(0,1,95)],.014,p['cable'])
    line.tube([(12.,9.18+.22*sin(3.8),3.28),(12.,9.18+.22*sin(3.8),3.45),
               (12.,9.96,3.45)],.014,p['cable'])
    line.tube([(-7,9.18,3.28),(-7,9.18,3.45),(-7,9.82,3.45)],.014,p['cable'])
    put(line.mesh('Cable over the windows'),(0,0,0))
    # The two pools of white arrive just before the vehicle rounding the bend.
    for j in (-1,1):
        eye=Vector((-27.9,-.34+j*.69,.56))
        light=bulb(eye,36,.105,(.84,.92,1.))
        light.data.type='SPOT'
        light.data.spot_size,light.data.spot_blend=1.02,.76
        light.rotation_euler=Vector((1.,.25,-.14)).to_track_quat('-Z','Y').to_euler()
    k=life.Kit()
    # A water bowl beside the bench and a ball across the street.
    k.turned([(.102,0),(.11,.004),(.088,.059),(.082,.06),(.074,.015),(0,.015)],p['silver'])
    k.turned([(0,.03),(.079,.03)],p['pane'])
    put(k.mesh('Bowl for a dog'),(6.82,5.52,ground(6.82,5.52)))
    k=life.Kit()
    k.turned([(.109*sin(t),.109-.109*cos(t)) for t in np.linspace(0,pi,20)],
             lambda j:p['ribbon'] if j in (4,5,14) else p['dust'])
    put(k.mesh('Football'),(10.4,-1.82,ground(10.4,-1.82)))
    # A stack outside the café, just back from the kerb. Slats and handle gaps show against the light.
    k=life.Kit()
    for ix in range(5):
        x=-.29+.119*ix
        k.box(x,x+.104,-.196,.196,.002,.021,p['wood'],.003)
    for j in (-1,1):
        y=.181*j
        for side in (-1,1):
            x=side*.268
            k.box(x-.018,x+.018,y-.016,y+.016,.012,.218,p['wood'],.004)
        for v in range(3):
            z=.028+.066*v
            k.box(-.292,.292,y-.009,y+.009,z,z+.055,p['wood'] if v<2 else p['ribbon'],.003)
            x=.282*j
            for lo,hi in ([(-.18,-.075),(.075,.18)] if v==2 else [(-.18,.18)]):
                k.box(x-.008,x+.008,lo,hi,z,z+.055,p['wood'],.003)
        k.box(x-.009,x+.009,-.18,.18,.215,.236,p['wood'],.003)
    empty=k.mesh('Empties for the morning')
    for level,angle in enumerate([-.127,-.035]):
        put(empty,(-1.94,5.46,ground(-1.94,5.46)+level*.236),angle)
    put(future.specials(p),(19.38,7.79,.006),-.12)
    for bench in life.bench(1.58):
        group.objects.link(bench)
        bench.matrix_world=Matrix.Translation((2.2,5.85,ground(2.2,5.85)))@Matrix.Rotation(.13,4,'Z')
    # Fit small additions to the openings themselves. Preserve the baker and barber.
    seen=set()
    for key,home,w,d,h,door,leaf in rooms:
        if key in seen or key not in ('sartoria','ghiaccio','modista','frutta','tabacchi'):continue
        seen.add(key)
        k=life.Kit()
        if key=='sartoria':
            # Six telephone handsets on charging stands just inside the glass.
            k.box(-.89,.68,.51,.83,.05,.88,p['dust'],.02)
            for i in range(6):
                x=-.741+.242*i
                k.box(x,x+.078,.60,.63,.88,1.006,p['frame'],.007)
                k.box(x+.003,x+.075,.597,.6,.884,1.00,
                      future.lit('Handset '+str(i),(.42,.82,1.) if i%3 else (.89,.68,.41),.57))
            bulb(home@Vector((-.24,.48,1.53)),2.,.22,(.65,.79,1.))
        elif key=='ghiaccio':
            # Coiled ropes, fenders and spools at the chandler's door.
            for j in range(4):
                for m in range(9):
                    r=.109+m*.007
                    k.tube([(-.74+j*.373+r*cos(a),-.23,.012+r+.002*m+r*sin(a))
                            for a in np.linspace(0,2*pi,31)],.0085,p['cord'],8)
                k.turned([(0,0),(.099,.008),(.099,.46),(.08,.51),(.027,.527),(.021,.581),(0,.59)],
                         p['bone'] if j%2 else p['blue'],(-.69+j*.35,.20,.02))
        elif key=='modista':
            for n in range(48):
                z=.028+n*.053
                k.box(-w/2+.43,w/2-.43,-.132,-.101,z,z+.051,p['slip'],.005)
        elif key=='frutta':
            for i in range(3):
                x=-1.18+.45*i
                k.box(x,x+.433,-.67,-.31,.02,.245,p['wood'],.004)
                for a in range(4):
                    for b in range(4):
                        k.turned([(0,-.042),(.036,-.02),(.047,0),(.03,.04),(0,.041)],
                                 p['fruit'] if i%2==0 else p['leaf'],(x+.06+.1*a,-.626+.087*b,.254),n=14)
        else:
            for j in (-1,1):
                x=.27*j
                k.box(x-.204,x+.204,-.76,-.37,0,.58,p['slip'],.034)
                k.box(x-.221,x+.221,-.78,-.34,.576,.62,p['frame'],.019)
        ob=put(k.mesh('Evening stock '+key),(0,0,0))
        ob.matrix_world=home.copy()
        if key in ('frutta','tabacchi'):
            ob.location.z=0
        if key in ('frutta','sartoria'):
            for cloth in life.awning(width=w-.95,projection=.81 if key=='frutta' else .48,
                                     drop=.34 if key=='frutta' else .14,colour='e1d7bf',seed=7):
                group.objects.link(cloth)
                cloth.matrix_world=home@Matrix.Translation((0,-.09,2.72))
    print('SHOPS',sorted(seen),flush=True)
    seat_lamps(bpy.context.scene,group)
