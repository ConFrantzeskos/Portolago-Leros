"""Photographic trial on the isolated Mercato. All coordinates in metres, Z up.

The scene uses simple optics and a common relative exposure, not an IES simulation.
The beam values and housings are proxies. See the fitting schedule and assumptions.
"""
import csv
from math import pi, radians, cos, sin, atan2, degrees
from stage import bpy, Vector, life, m, s
from future import polar


def pt(a, r, z):
    return Vector(polar(a, r, z))


def install(era, dials, folder, off=''):
    """Replace the old test pools. Leave the furniture, the clock and town untouched."""
    for obj in era.objects:
        if obj.type == 'LIGHT':
            obj.hide_render = True
    # Preserve illuminated diffusers only on the small practicals which contain lamps.
    # The model's 'Recessed strip' otherwise emits all the way round the counter.
    for obj in era.objects:
        if obj.type != 'MESH':
            continue
        for ma in obj.data.materials:
            if ma and ma.name.startswith('Evening • Recessed strip'):
                ma.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    metal = m.paint('Night • bronze housing', '433931', .45)
    edge = m.paint('Night • sand finish', 'b7ad96', .68)
    lens = m.paint('Night • lens', '817869', .28)
    parts = life.Kit()
    up = Vector((0, 0, 1))
    ivory, honey, wick = (1., .735, .49), (1., .606, .30), (1., .39, .107)
    register = []

    def hit(source, direction, reach):
        ok, q, _, _, target, _ = s.ray_cast(deps, source, direction.normalized(), distance=reach)
        return (q, target.name) if ok else (None, '')

    def support(source, direction, reach=.65):
        pos, name = hit(source, direction, reach)
        if pos is None or not name.startswith('16 •'):
            raise ValueError(('Check support', tuple(source), tuple(direction), name))
        return pos, name

    def light(circuit, kind, source, aim, colour, power, base, receiver, angle=0, width=0):
        source, aim = Vector(source), Vector(aim)
        axis = (aim-source).normalized()
        data = bpy.data.lights.new('Lakki • '+circuit, kind)
        data.color, data.energy = colour, power
        obj = bpy.data.objects.new(data.name, data)
        obj.location = source
        obj.rotation_euler = axis.to_track_quat('-Z','Y').to_euler()
        obj.hide_render = off in (circuit,'all')
        era.objects.link(obj)
        obj['circuit'], obj['support'], obj['receiver'] = circuit, base, receiver
        impact, first = hit(source, axis, (aim-source).length+.25)
        register.append([circuit, base, *source, *aim, (aim-source).length, angle, width,
                         power, receiver, first, (impact-source).length if impact else None])
        return data

    def spot(circuit, source, aim, mount, colour, outer, power, receiver, radius=.031):
        pos, name = mount
        data = light(circuit,'SPOT',source,aim,colour,power,name,receiver,outer)
        data.spot_size, data.spot_blend = radians(outer), .94
        data.shadow_soft_size = radius*.5
        axis = (aim-source).normalized()
        # The physical barrel stops behind the optical origin. Connect it to the
        # actual support intersected in the scene, including the sloping roof.
        back = source-axis*(radius*1.9)
        parts.tube([pos,back],radius*.27,metal,10)
        parts.turned([(0,-2.35*radius),(radius,-2.35*radius),(radius,-.003),
                      (.92*radius,-.003),(.91*radius,-.016),(0,-.016)],
                     lambda i: lens if i==4 else metal, source, axis, n=16)

    def strip(circuit, source, aim, colour, watts, width, depth, support_name, receiver, spread):
        # Blender's local X is tangent on the ring. Each chord has a real strip
        # behind it. Finite spread approximates louvres, without a hidden fill.
        data = light(circuit,'AREA',source,aim,colour,watts,support_name,receiver,width=width)
        data.shape, data.size, data.size_y = 'RECTANGLE', width, depth
        data.spread = radians(spread)

    # The roof and the two dials are measured independently every run.
    for face, x, y, rgb, watts, angle, rad in (
            ('East',-6.34,-3.06,ivory,342.,22,.043),
            ('North',-16.,9.45,honey,218.,19,.060)):
        hub, normal, radius = dials[face]
        roof = support(Vector((x,y,20)), -up,14)
        pos = roof[0]+.16*up
        ray = hub-pos
        assert not hit(pos,ray,ray.length-.4)[1], face
        tangent = ray-normal*ray.dot(normal)
        aim = hub+.20*radius*tangent.normalized()
        spot('clock',pos,aim,roof,rgb,angle,watts,face+' dial',rad)
        # A softer, lower field on a separate roof plate picks up the plaster.
        # Its presence can be checked independently of the dial key.
        other = support(Vector((x,y-.42,20)), -up,14)
        fill = other[0]+.16*up
        spot('facade',fill,hub-1.97*up,other,ivory,27,watts*.45,face+' below clock',rad)

    # A reversible shelf hung from the inner bead. Light travels back onto the
    # underside of the step. A lip hides the lens from the floor of the market.
    for i in range(16):
        a = i*pi/8
        for j in (-1,0,1):
            theta = a+j*pi/24
            pos = pt(theta,9.29,5.14)
            aim = pt(theta,8.52,6.48)
            bracket, name = support(pos,pt(theta,1,0),.29)
            parts.tube([bracket,pos-.033*up],.012,edge)
            arc = [theta+k*pi/192 for k in range(-4,5)]
            parts.grid([[polar(t,r,z) for r,z in [(9.395,5.121),(9.23,5.121),(9.23,5.169),
                        (9.24,5.169),(9.24,5.129),(9.395,5.129)]] for t in arc],edge)
            fall = (.63 if i in (9,10) else 1.) * (1+.11*cos(3*theta))
            strip('arcade',pos,aim,ivory, .186*fall,1.15,.018,name,'middle soffit',63)

    # A shaft is lit from outside the ring, never by a lamp on the floor.
    for az,r in [(101.359,9.511),(34.442,9.537),(326.447,9.555),(258.32,9.478),
                 (214.273,9.569),(145.686,9.508)]:
        a = radians(az)
        pos = pt(a,10.70,4.98)
        spot('columns',pos,pt(a,r+.338,2.9),support(pos,up),honey,14,12.,'outer face of shaft')

    for az in (44.39,107.64,160.99,251.28,312.68):
        a = radians(az)
        pos = pt(a,12.35,4.77 if az==160.99 else 4.99)
        spot('stalls',pos,pt(a,14.643,2.60),support(pos,up),ivory,28,26.,'back of stall')

    desks = [o for o in era.objects if 'ring' in o and 'place' in o]
    assert len(desks)==52
    for ob in desks:
        side,i = ob['ring'],ob['place']
        q = ob.matrix_world.translation
        a = atan2(q.y,q.x)
        if side==1 and i in (13,15,16,17,18,19):
            continue
        r = 10.8 if (side,i)==(1,12) else (8.36,11.76,10.36)[side]
        pos = pt(a,r,6.37 if side==0 else 4.98)
        dim = .66 if (side,i)==(2,2) else .76+.24*sin(4.5*i+.6*side)
        spot('tables',pos,Vector((q.x,q.y,.762)),support(pos,up),ivory,
             13 if side==0 else 17,(120 if side==0 else 67)*dim,'table %d/%d'%(side,i),.024)

    for i in range(4):
        a = i*pi/2
        pos = pt(a,11.10,4.76 if i==2 else 4.98)
        spot('gates',pos,pt(a,11.88,.009),support(pos,up),honey,17,25.,'terrazzo')

    # Match the offsets of the two actual seeded trunks at 2 m.
    for i, watts in enumerate((5.1,3.8)):
        pos = Vector(((.51,-1.34,.12),(2.50,-2.65,.12))[i])
        aim = Vector(((.991,.061,2),(3.092,-1.803,2))[i])
        q, name = hit(pos,aim-pos,4.2)
        if q is None or 'mature' not in name:
            raise ValueError(('Check palm',i,name))
        base = Vector((pos.x,pos.y,.012))
        spot('palms',pos,aim,(base,'stake in central bed'),honey,6.,watts,'palm '+str(i+1),.025)

    # A shielded second cross-light on the side we see from the tables.
    # Sample the complete cone before admitting it. No upward ray past the palm.
    for i, watts in enumerate((56.,39.)):
        pos = Vector(((1.14,1.25,.16),(3.12,-.68,.16))[i])
        aim = Vector(((.991,.061,4.8),(3.092,-1.803,4.8))[i])
        axis=(aim-pos).normalized()
        across=axis.cross(up).normalized()
        vertical=axis.cross(across)
        for j in range(16):
            a=j*pi/8
            _, first=hit(pos,axis+.033*(across*cos(a)+vertical*sin(a)),9)
            if 'mature' not in first:
                raise ValueError(('Check crosslight',i,first))
        spot('palms',pos,aim,(Vector((pos.x,pos.y,.012)),'shielded stake in bed'),
             ivory,3.75,watts,'near side of palm '+str(i+1),.025)

    # Two arcs, both interrupted at the real staff entrances. The frame is
    # already part of future.counter. Keep emitters on its underside.
    for j in range(2):
        for i in range(32):
            a = pi*j+.134+(pi-.268)*(i+.5)/32
            source = pt(a,4.706,.992)
            strip('tiles',source,pt(a,4.631,.6),ivory,.145*(1+.19*cos(5*a)),.418,.022,
                  'recess under stone lip','glazed bar rib',100)
    for a in (.596,1.11,2.43,2.81,3.44,3.91,4.55,5.24,5.93):
        pos=pt(a,6.63,7.21)
        spot('counter',pos,pt(a,4.60,1.084),support(pos,up),ivory,12.5,92.,'countertop',.024)

    for a in (.296,1.20,2.37):
        for height,top in ((2.244,1.50),(1.447,1.13)):
            source = pt(a,13.46,height)
            if height<2:
                axis=pt(a+pi/2,1.21,0)
                parts.tube([source-axis+.008*up,source+axis+.008*up],.006,metal)
            strip('kitchen',source,pt(a,13.6,top),(1.,.84,.66),2.05 if height>2 else .74,
                  2.38,.022,'pass shelf','pots and dishes',97)

    # Link practicals to their real sockets. Direct the three brass lamps down
    # through their lower lenses. The wind glasses take their light at the wick.
    opal = bpy.data.materials['Evening • opal lip']
    tree = opal.node_tree
    shader = tree.nodes['Principled BSDF']
    # A milky glass sleeve transmits the small flame. The original opaque
    # material absorbed almost all its light. Approximate two diffusing skins.
    path = tree.nodes.new('ShaderNodeLightPath')
    through = tree.nodes.new('ShaderNodeBsdfTransparent')
    through.inputs[0].default_value=(.89,.834,.75,1.)
    mix = tree.nodes.new('ShaderNodeMixShader')
    tree.links.new(path.outputs['Is Shadow Ray'],mix.inputs[0])
    tree.links.new(shader.outputs[0],mix.inputs[1])
    tree.links.new(through.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],tree.nodes['Material Output'].inputs[0])
    if off in ('candles','all'):
        bpy.data.materials['Evening • wick'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
    if off=='all':
        shader.inputs['Emission Strength'].default_value=0
    for obj in list(era.objects):
        if obj.name.startswith('Reading lamp •'):
            source = obj.matrix_world.translation+1.193*up
            area=light('posts','AREA',source,source-up,honey,1.72,obj.name,'bar',width=.218)
            area.shape='DISK'
            area.size=.218
            area.spread=radians(154)
        if obj.name.startswith('Wind light'):
            loc=obj.matrix_world.translation
            source=loc+up*.156
            data=light('candles','POINT',source,source+up,wick,.034,obj.name,'opal hurricane')
            data.shadow_soft_size=.009
    era.objects.link(parts.object('Night • demountable housings and channels'))
    with (folder/'circuits.csv').open('w',encoding='utf-8',newline='') as f:
        table = csv.writer(f)
        table.writerow('circuit support x y z aimX aimY aimZ throwM outerDeg widthM cyclesPower receiver firstHit hitM'.split())
        for row in register:
            table.writerow(round(v,5) if isinstance(v,float) else v for v in row)
    print('FITTINGS',len(register),'dark circuit',off, flush=True)
    bpy.context.view_layer.update()
