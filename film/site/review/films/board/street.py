"""A summer on Via Querini and a possible supper, a lifetime apart.
The shop rows use the production build and interiors. Dressing is proposed.
"""
from stage import *
if '--test-patch' in sys.argv:
    sys.path.insert(0,str(out))
    sys.argv.remove('--test-patch')
import querini, gum, kit, dress, streets
from shapely.geometry import Polygon

future=sys.argv[1]=='future'
names=sys.argv[2:]
fitted='--town' in names
if fitted:
    names.remove('--town')
    import via_fit
    top=via_fit.pavement(future)
else:
    top=lambda x,y:0.
if future:
    # Remove period signs, and head lettering on the goods, in the contemporary test.
    querini.lettering=lambda *a,**k:None
street=querini.Street()
querini.corner(street)
querini.rows(street)
if future and fitted:
    window=via_fit.open_window(street)
else:
    window=None
    querini.west(street)
querini.east(street)
querini.fit(street)
if future:
    for o in street.group.all_objects:
        if o.type=='FONT':o.hide_render=True
print('Shops',len(street.group.all_objects),flush=True)
# Carry the two actual kerbs through all the lenses, old and new.
if not fitted:
    edge=kit.Body('Two kerbs',s.collection,.006)
    for raw in (streets.CENTRE,streets.SOUTH):
        foot=Polygon(querini.g(*streets.bend(raw))).buffer(0)
        edge.slab(foot,-.19,0,'pave')
        edge.slab(foot.buffer(.10).difference(foot),-.19,-.003,'stone')
    edge.make(dict(pave=m.stone('Limestone','dcceb7','ba9f87',.86),
                   stone=m.paint('Stone','eadfc6')))
    k=life.Kit()
    k.box(-175,175,-180,180,-.4,-.132,m.surface('Road','brushed_concrete_2','827c6e',.55,.57,.002))
    link(k.object('Roadbed'))
if future:
    import future as next_summer
    import vialife
    if fitted:
        print('CEMENT',streets.wet(.605),flush=True)
    for o in street.group.all_objects:
        if 'Shop lamp light' in o.name: o.hide_render=True
    dress.morning(top,street.group)
    era=next_summer.querini(top=top if fitted else None,rooms=street.rooms)
    vialife.build(era,street.rooms,top if fitted else None,window)
    next_summer.show(False)
    assert era.hide_render
    next_summer.show(True)
    assert not era.hide_render
    print('Additional objects',len(era.objects),'Lights',sum(o.type=='LIGHT' for o in era.objects),flush=True)
    for key,home,*_ in street.rooms:
        print('FRONT',key,tuple(round(v,2) for v in home.translation),flush=True)
    if '--fine' in names:
        names.remove('--fine')
        shoot.quality(s,832,28)
    else:
        shoot.quality(s,640,18)
    assert s.cycles.device=='CPU' and s.render.threads==3
else:
    dress.morning(top,street.group)
for j,o in enumerate([] if fitted else gum.make(3,31,8.2)):
    link(o).location=[(-40.9,-3.72,-.03),(-50.4,-6.3,-.06),(-47.6,.3,-.03)][j]
if future:
    daylight(19.92,day='2026-08-06',skyname='dusk',sun=0)
    nodes=s.world.node_tree.nodes
    nodes["Background"].inputs[1].default_value *= .028 if fitted else .045
    nodes["Tint"].inputs[7].default_value=(.15,.32,1.,1.)
    nodes['Seen'].inputs['Value'].default_value*=.365 if fitted else .21
    if fitted:
        nodes['Cast'].inputs[7].default_value=(.81,.97,1.,1.)
        nodes['Seen'].inputs['Saturation'].default_value=.61
else:
    if '--fine' in names:
        names.remove('--fine')
        shoot.quality(s,832,28)
    daylight(10.6,day='1939-04-06' if fitted else '1938-04-21')
views={
  'curve':((42.,-.47,1.44),(10.3,1.49,2.06),62.,5.6,-.21),
  'bend':((24.17,.42,1.61),(-8.13,3.35,1.85),43.,4.5,-.23),
  'corner':((12.53,5.65,1.47),(6.15,8.98,1.21),31,3.2,.18),
  'shade':((14.5,3.,1.88),(-4.3,7.9,2.08),34,3.5,-.10),
}
if future:
    views.update({
      'outside':((18.47,5.19,1.32),(2.15,5.02,1.97),24,4,-.73,.0,True),
      'round':((12.81,1.93,1.39),(-11.92,3.34,1.88),34,4,-.68,.0,True),
      'baker':((-5.12,4.18,1.31),(-10.22,3.41,1.73),28,3.2,-.76,.0,True),
      'promise':((22.98,4.43,1.38),(10.21,3.26,1.83),33,4,-.75,.0,True),
      'delivery':((21.38,4.30,1.47),(2.,2.81,1.84),32,4,-.82,.0,True),
      'close':((19.88,5.56,1.31),(6.54,5.86,1.41),32,3.2,-1.,.0,True),
      'crossing':((17.5,1.95,1.43),(-2.6,2.13,2.17),36,4,-1.,.0,True),
      'walk':((19.26,5.82,1.19),(8.7,6.16,1.58),28,3.6,-.82,.0,True),
      'sweep':((21.05,1.67,1.30),(-2.,3.39,2.15),36,4,-.78,.0,True),
      'order':((5.08,-1.15,1.3),(-9.83,2.71,1.67),43,4,-.82,.0,True),
      'late':((24.17,.42,1.61),(-8.13,3.35,1.85),43,4.5,-.33),
      'kerb':((20.66,5.28,1.05),(11.5,6.16,1.48),32,2.15,-.51),
      'glass':((19.97,5.84,1.16),(19.81,6.72,.759),53,3.2,-.65),
      'after':((14.15,-.39,1.19),(2.71,-2.16,1.31),39,2.8,-.68),
    })
if not future:
    shops={trade:matrix for trade,matrix,*_ in street.rooms}
    for name,key,at,to,lens,f,trim in [
        ('tailor','sartoria',(-1.12,1.04,1.52),(.69,1.85,1.23),38,2.1,-1.32),
        ('cobbler','calzolaio',(.36,.56,1.17),(1.27,1.74,.72),39,3.0,-.84),
        ('barber','barbiere',(-1.4,1.32,1.28),(.28,3.84,1.24),34,2.4,-.72),
        ('grocer','frutta',(.02,.74,1.09),(1.33,1.67,.7),42,2.8,-.61),
        ('bakery','panificio',(-1.18,.31,1.47),(-.15,3.26,1.29),35,2.5,-1.25),
    ]:
        k=shops[key]
        lamp(k@Vector((-.8,1.,2.56)),3.2,.48,(1,.73,.42))
        views[name]=(k@Vector(at), k@Vector(to),lens,f,trim)
if fitted:
    # Keep the historical and proposed views on precisely the same mark.
    crossing=((17.5,1.95,1.43),(-2.6,2.13,2.17),36,4)
    views['crossing' if future else 'crossing-1939']=(*crossing,-1. if future else -.21,.0,True)
    print('CROSSING',crossing,'eye over road',1.43-top(17.5,1.95),flush=True)
assert s.cycles.device=='CPU' and s.render.threads==3
for name in names: draw(name,*views[name])
