"""A joiner in the light. Use the actual school chair panel on a workbench,
then look straight through its quatrefoil. Tools, shavings and workshop staged.
"""
from stage import *
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
import kit, gum
r=random.Random(114)
# Dimensions and outline from school.upstairs, same panel laid face up.
side=[(.10,0),(.82,0),(.82,.04),(.77,.05),(.80,.10),(.745,.13),(.79,.20),
      (.60,.23),(.555,.20),(.52,.30),(.485,.39),(.565,.84),(.39,.865),(.32,.41),
      (.02,.41),(.02,.375),(.07,.36),(.05,.31),(.11,.28),(.10,.23),(.15,.19),
      (.13,.13),(.17,.10),(.15,.05),(.10,.04)]
flower=unary_union([Point(.36+.028*cos(w),.24+.028*sin(w)).buffer(.026,32) for w in (0,pi/2,pi,3*pi/2)])
defect='--defect' in sys.argv
panel=Polygon(side).buffer(0).difference(flower if defect else Polygon(flower.exterior))
if not defect:
    assert isinstance(panel,Polygon) and len(panel.interiors)==1
    assert not panel.contains(Point(.36,.24))
walnut=m.surface('School walnut','wood_table_001','80543b',.26,.22,.0003,rough=.35)
bench=m.surface('Bench','wood_table_001','594230',.35,.5,.001,rough=.64)
oak=m.surface('Handle','wood_table_001','553021',.25,.33,.0004,rough=.34)
steel=life.metal('Edge','aaa9a2',.32)
brass=life.metal('Ferrule','c9a379',.32)
mark=m.paint('Graphite','413736')
board=kit.Body('Clover cut',s.collection,.0017)
board.panel(kit.Path.poly([(0,0),(1,0)]),panel,.016,-.016,*(['wood']*4))
o=board.make({'wood':walnut})
o.rotation_euler.x=-pi/2
o.location.z=.0163

k=life.Kit()
for j in range(-5,7):
    k.box(-1,1.9,j*.155+.068,j*.155+.221,-.089,0,bench,.002)
for x in [-.6,.82]:
    k.box(x,x+.079,-.5,.79,-.96,-.089,oak)
k.box(-90,90,-90,90,-1.1,-.96,m.paint('Earthen floor','807262'))
def chisel(x,y,a):
    def pt(u,v,h):
        return (x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),h)
    axis=(cos(a),sin(a),0)
    k.turned([(0,.126),(.009,.127),(.012,.134),(.016,.168),(.017,.213),(.014,.232),(0,.233)],oak,pt(0,0,.049),axis,n=24)
    k.turned([(.008,.098),(.009,.107),(.009,.12),(.013,.121),(.013,.14),(.012,.142)],brass,pt(0,0,.049),axis,n=24)
    k.grid([[pt(u,-v,h),pt(u,v,h),pt(u,v,h+t),pt(u,-v,h+t)] for u,v,h,t in [(0,.012,.0326,.00035),(.014,.012,.034,.006),(.081,.012,.04,.007),(.094,.004,.044,.008),(.109,.004,.044,.008)]],steel,round=True)
chisel(.41,.213,-.38)
k.turned([(0,0),(.001,.002),(.0038,.018),(.0038,.175),(0,.175)],
    lambda j:[mark,bench,m.paint('Lacquer','9e301f'),oak][j],(.265,.283,.0362),(-.97,.15,0),n=6)
# Pencil registration ticks on the waste side of the opening.
for a in (pi,.5*pi,-pi*.5,0):
    k.tube([(.36+d*cos(a),.24+d*sin(a),.03243) for d in (.055,.075)],.00022,mark,n=5)
# Hand-plane curls, varying thickness and twist.
chips=[m.paint('Pale shaving '+str(i),c,.65) for i,c in enumerate(['d9a878','bb814b','daae7d','b6784f'])]
for j in range(78):
    x,y=r.gauss(.22,.109),r.gauss(.145,.048)
    if x>.302 or y<0 or abs(y-.29)<.02:continue
    on=panel.contains(Point(x,y))
    top=.0327 if on else .0004
    rad=r.uniform(.002,.011)
    w=r.uniform(.003,.017)
    a=r.uniform(0,2*pi)
    turns=r.uniform(.68,2.3)
    def curl(t,u):
        b=t*2*pi*turns
        d=rad*(.6+.4*t)
        px=d*sin(b)
        py=t*.013+u*w*(.42+.052*sin(t*14))
        return (x+px*cos(a)-py*sin(a),y+py*cos(a)+px*sin(a),top+rad-d*cos(b))
    k.grid([[curl(t,u) for u in (-1,0,1)] for t in np.linspace(0,1,42)],r.choice(chips))
link(k.object('Bench and tools'))
daylight(16.6,day='1936-06-15')
sun=next(o for o in s.objects if o.name.startswith('Sun') and o.type=='LIGHT')
aim=sun.rotation_euler.to_matrix()@Vector((0,0,1))
for i,o in enumerate(gum.make(2,21,6.2)):
    link(o).location=(aim.x*4.4/aim.z+.42*i,aim.y*4.4/aim.z+.26*i,-.99)
views={'joiner':((.076,-.108,.366),(.353,.247,.033),46,5.6,-.52),
       'clover':((.14,.079,.236),(.365,.24,.031),53,6,-.6),
       'bench':((.14,-.369,.84),(.411,.342,.028),40,4.0,-.48)}
# A workshop edge and a strand of leaves in the light, outside the frame.
k=life.Kit()
centre=Vector((.37,.24,.035))
at=centre+aim*1.55
u=aim.cross(Vector((0,0,1))).normalized()
v=u.cross(aim).normalized()
def leaf(a,b):
    k.grid([[a.lerp(b,t)+v*(.01*sin(pi*t)*d)+aim*(.006*sin(pi*t)) for d in (-1,0,1)]
            for t in np.linspace(0,1,11)],mark)
for i in range(12):
    a=at+u*r.uniform(-.5,.5)+v*r.uniform(-.28,.28)
    b=a+u*.24+v*.058
    if ((a+b)*.5-at).length<.14:continue
    k.tube([a,b],.0025,oak,6)
    for j in range(12):
        p=a.lerp(b,r.random())
        leaf(p,p+u*r.uniform(.02,.13)+v*r.choice([-1,1])*r.uniform(.055,.135))
link(k.object('Tree shade'))
for name in [n for n in sys.argv[1:] if n!='--defect'] or views:
    draw(('defect' if defect else name),*views[name])
