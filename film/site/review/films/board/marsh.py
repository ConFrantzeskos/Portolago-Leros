"""Winter wind on shallow water. Staged foreground for the first few feet
of the move. Production grasses. The reeds are a study of movement. No town."""
from stage import *
import turf
rnd=random.Random(829)
rng=np.random.default_rng(74)
# Camera faces the early light. Stage axes run along and across the little inlet.
day,hour='1922-02-04',7.45
daylight(hour,turn=174-light.sun_at(day,hour)[1],day=day)
k=life.Kit()
water=m.water('Standing water')
k.box(-210,210,-210,210,-.24,0.,water)
link(k.object('Winter water'))
stem=[m.paint('Reed '+str(j),hex_,.54) for j,hex_ in enumerate(('a58e51','6d7534','c3a277','9d8834'))]
wet=m.paint('Water line','4d442b',.24)
plume=life.Kit()
def reed(x,y,h,dx,strength):
    r=.0034*h
    c=rnd.choice(stem)
    def line(t):
        return Vector((x+(dx+.03)*t**2,y-.064*t**1.4,h*t))
    plume.tube([line(0)-Vector((0,0,.03)),line(.03)],r*1.27,wet,7)
    plume.tube([line(t) for t in np.linspace(.029,1.06,16)],r,c,8)
    for sign,z in [(-1,.14),(1,.29),(-1,.43),(1,.53),(-1,.66)]:
        v=Vector((sign*.23,rnd.uniform(-.077,.12),.24))*h
        def blade(t,w):
            return line(z)+v*t+Vector((dx*.9*t**2,w*.009*(1-t**2),-.30*t*t+.003*abs(w)))*h
        plume.grid([[blade(t,w) for w in (-1,0,1)] for t in np.linspace(0,1,12)],c)
    for j in range(strength):
        a=rnd.random()*pi*2
        t=rnd.uniform(.85,1.035)
        d=(1.1-t)*h
        start=line(t)
        v=Vector((.085+.14*cos(a),.17*sin(a),.56))*d
        plume.tube([start,start+v*.48,start+v+Vector((.013,0,-.015))],.0007*h,rnd.choice(stem),4)

for i in range(140):
    x,y=rnd.uniform(-3.3,3.4),rnd.uniform(-12,-1.5)
    if abs(x)<.68 and -6<y: continue
    reed(x,y,rnd.uniform(.56,1.57),rnd.uniform(.07,.38),12)
for x,y,h,dx in [(-.47,.07,.64,.183),(.56,-.08,.87,.14),(.29,-.04,.53,.13),(-.69,-.3,.93,.20),(.92,-.2,1.07,.19),(-1.02,.51,.817,.21),(.67,.93,.8,.2)]:
    reed(x,y,h,dx,112)
link(plume.object('Wind from the left'))
mat=turf.material()
for j in range(4):
    heap=turf.Heap()
    turf.grass(heap,rng,1.2,330,.425,.009,.77,dry=.36)
    turf.oats(heap,rng,1.2,185,.63)
    o=heap.mesh('Water margin',mat)
    for x,y in [[(-1.58,.1),(1.78,-.3)],[(-1.81,-1.97),(2.04,-2.62)],[(1.96,-6.8),(-2.24,-4.45)],[(1.58,-8.2),(-1.86,-7.26)]][j]:
        link(o.copy()).location=(x,y,-.105)
    for i in range(5):
        p=link(o.copy())
        p.scale=(2.6,2.9,1.85)
        p.location=(i*4-8,-16-j*4,-.13)
views={'reeds':((.08,1.81,.29),(-.135,-.01,.451),40,2.,-.57,.59),
       'shallows':((.16,2.13,.11),(.11,-.07,.183),48,4.1,-.24,.28),
       'wind':((-.32,1.02,.46),(-.26,.08,.637),56,2.1,-.19,.63)}
for name in sys.argv[1:] or views:draw(name,*views[name])
