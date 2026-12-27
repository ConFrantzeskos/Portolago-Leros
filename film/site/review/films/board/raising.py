"""The naval store before the roof. Model study after F120.
The actual walls on their survey mark. Every item of equipment is staged.
Use Blender Python raising.py [--fine] weight lift yard. No scene is saved.
"""
from stage import (Matrix, Vector, bpy, daylight, draw, life, light, link, m, np,
                   pi, random, root, s, shoot, sys)
from math import cos, sin
import gonia, moves

r=random.Random(351104)
options=sys.argv[1:]
fine='--fine' in options
if fine: options.remove('--fine')
shoot.quality(s,960 if fine else 560,32 if fine else 12)
assert s.cycles.device=='CPU' and s.render.threads==3
site=gonia.SITES['warehouse-25']
local=Matrix(moves.frame(*site['grid'],site['level'],site['turn'])).inverted()

# The water and ground at the head of the bay. Move the country to the building sheet.
with bpy.data.libraries.load(str(root.parent/'town/town.blend')) as (a,b):
    b.collections=[n for n in a.collections if n.startswith(('01 Water','02 Shoreline',
                     '03 Southern terrain','04 Terrain display','Far shore •','08 Castle'))]
    b.objects=[n for n in a.objects if n.startswith(('Hills shaped','Hillside patch','Naval quay'))]
for c in b.collections: s.collection.children.link(c)
for o in b.objects:
    if o.name not in s.objects: link(o)
bpy.context.view_layer.update()
for o in list(s.objects):
    if o.parent is None: o.matrix_world=local@o.matrix_world
print('GROUND',len(s.objects),flush=True)
group,_,parts=gonia.build('warehouse-25')
# Visibility changes invalidate Blender's live iterator.
for o in list(group.all_objects):
    o.hide_render=not o.name.startswith('Walls')
visible=[o for o in group.all_objects if not o.hide_render]
print('SHELL',[(o.name,tuple(o.dimensions)) for o in visible],flush=True)
assert len(visible)==1
# East elevation, roof off. The three lifts follow the spacing of the buttresses.
bay=(75-.17-7.60)/19
floor=.035
earth=m.surface('Shingle','sandy_gravel','b39675',.77,.84,.009)
k=life.Kit()
k.box(7.75,25,0,75,-.28,floor,earth)
# Ridged ground outside the working strip, fading to the levelled feet.
j=np.random.default_rng(93)
xy=np.mgrid[10.16:24.5:.11,0:75:.12]
z=j.uniform(-.018,.021,xy.shape[1:])+.011*np.sin(2.1*xy[0]+np.sin(xy[1]))
for road in (11.56,12.81):
    z-=.024*np.exp(-((xy[0]-road-np.sin(xy[1]*.7)*.04)/.148)**2)
z+=.038-.11*np.exp(-((xy[0]-10.16)/.35)**2)
k.grid(np.dstack((xy[0],xy[1],floor+z)),earth,flip=True)
link(k.object('Working surface'))
wood=[m.timber('Upright '+str(i),v,.82,.65,True) for i,v in enumerate(['795c40','987557','70513b','917458'])]
pale=m.timber('Deal cut across','bd9964',.88,.52,way='x')
board=[m.timber('Scaffold '+str(i),v,.86,.68,way='y') for i,v in enumerate(['a48a66','776654','8d694b','b29671'])]
cord=m.stone('Hemp','b29a67','806947',.83)
line=m.paint('Flax','d1b181',.76)
iron=m.paint('Tempered point','403331',.31,.89)
# Handled brass with the old polish still showing through.
t=m.Tree('Plumb weight')
surface=t.shader(None,.35,Metallic=.81)
at=t.place()
patch=t.ramp(t.noise(at,31,6,.68).outputs[0],.37,.65)
t.links.new(t.mix(m.srgb('674829'),m.srgb('c5a763'),patch),surface.inputs['Base Color'])
t.link(t.bump(t.noise(at,430,5,.64).outputs[0],.24,.00022),surface.inputs['Normal'])
brass=t.mat
lime=m.plaster('Fresh lime','f5efe3',.93,1.3,.12)
k=life.Kit()
# Posts, sole boards, ledgers, putlogs, standing planks, diagonal stays and lashings.
x1,x2=8.96,10.04
lifts=[2.10,4.18,6.26]
knots=[7.6+bay*(i+.5) for i in range(18)]
for i,y in enumerate(knots):
    k.box(8.81,10.21,y-.15,y+.15,floor,floor+.044,pale,.004)
    for x in [x1,x2]:
        h=r.uniform(7.24,7.84)
        k.tube([(x,y,floor+.044),(x,y,h*.61),(x,y,h)],
               [.073,.067,.053],r.choice(wood),11)
        for z in lifts:
            for j in range(5):
                a=np.arange(22)*2*pi/22
                k.tube([(x+.081*cos(t),y+.087*sin(t),z-.142+.011*j+.02*cos(t)) for t in a],.0059,cord,5,True)
    for z in lifts:
        k.box(8.67,10.30,y-.055,y+.055,z-.080,z,pale,.002)
    if i==0: continue
    for j,z in enumerate(lifts):
        x=x2+.096
        if (i+j)%3==0:
            k.tube([(x,y-bay,z-1.88),(x,y,z+.01)],.044,r.choice(board))
        for x in (x1+.104,x2-.104):
            k.tube([(x,y-bay-.04,z-.135),(x,y+.04,z-.135)],.055,r.choice(board))
        if (j==0 and i in (5,9)) or (j==1 and i in (7,8,11)):continue
        for a in range(4):
            x=x1+.083+a*.231
            h=r.uniform(.045,.056)
            k.box(x,x+.217,y-bay+.008,y-.005,z,z+(.054 if j==0 and i==3 else h),r.choice(board),.003)
link(k.object('Scaffold on the east side'))

# A string hangs clear of the wall. A narrow gauge runs out across the lowest lift.
k=life.Kit()
Y=knots[2]+.12
X=8.236
k.box(8.11,9.46,Y-.034,Y+.034,2.154,2.19,pale,.002)
# The gauge lies over the deck. A clamp pin keeps the far end down.
k.turned([(0,0),(.005,0),(.005,.042),(.011,.043),(.011,.047),(0,.047)],iron,(9.31,Y,2.147))
k.tube([(X,Y,.305),(X,Y,2.194)],.0016,line)
k.turned([(0,0),(.012,.029),(.012,.035),(0,.035)],iron,(X,Y,.149))
k.turned([(.012,.031),(.033,.085),(.034,.093),(.037,.095),(.037,.103),
          (.033,.104),(.033,.111),(.027,.119),(.011,.122),(.011,.13),
          (.008,.134),(.008,.141),(.011,.142),(.011,.153),(0,.156)],brass,(X,Y,.149),n=48)
for j in range(4):
    k.tube([(X+j*.003,Y-.036,2.154),(X+j*.003,Y+.036,2.154),
            (X+j*.003,Y+.036,2.192),(X+j*.003,Y-.036,2.192)],.0016,line,6,True)
k.box(8.057,8.408,Y-.073,Y+.073,floor,floor+.046,pale,.0025)
k.box(X-.018,X+.018,Y-.001,Y+.001,floor+.046,floor+.0462,iron)
link(k.object('The plumb line'))
print('LINE',X,Y,'BAY',bay,flush=True)

# Short unfinished sweep of the float. A little lime spatters the batten below it.
k=life.Kit()
for j in range(18):
    y=Y-1.4+j*.137
    k.slab([(y,.17),(y+.146,.17),(y+.146,r.uniform(.72,1.22)),(y+.085,r.uniform(1.06,1.25)),
            (y+.022,r.uniform(.93,1.10)),(y,r.uniform(.82,1.03))],7.999,8.004+j*.0001,lime,0)
for j in range(68):
    u,v=r.choice(((8.36,-.024),(8.31,-.01),(8.16,.041)))
    x,y=u+r.gauss(0,.023),Y+v+r.gauss(0,.013)
    if not (8.08<x<8.395 and abs(y-Y)<.065):continue
    a=.0007+.007*r.random()**2
    k.turned([(0,.0014),(a,.0004),(a*.6,0),(0,0)],lime,(x,y,floor+.046),n=7)
link(k.object('One coat'))
# A wooden float, dish of lime and a coil on the working board.
k=life.Kit()
y=knots[2]+.4
z=lifts[0]+.054
k.box(9.22,9.39,y,y+.334,z,z+.02,board[2],.004)
for a in (.071,.254):
    k.box(9.28,9.324,y+a,y+a+.024,z+.02,z+.089,pale,.004)
k.tube([(9.302,y+.056,z+.087),(9.302,y+.295,z+.087)],.017,board[0],12)
k.turned([(0,0),(.116,0),(.165,.17),(.159,.17),(.143,.124),(0,.124)],iron,(9.55,y+.66,z))
k.turned([(0,.125),(.145,.125),(.14,.135),(0,.141)],lime,(9.55,y+.66,z))
k.tube([(9.55+.167*cos(t),y+.66,z+.165+.15*sin(t)) for t in np.linspace(0,pi,31)],.0026,iron)
for a in range(98):
    x=r.uniform(9.225,9.375)
    v=r.uniform(.004,.33)
    size=r.uniform(.0009,.009)
    k.turned([(0,.0016),(size,.0007),(size*.84,0),(0,0)],lime,(x,y+v,z+.02),n=6)
for a in range(5):
    k.tube([(9.387+(.134+a*.006)*cos(t),y+1.38+.209*sin(t),z+.008+a*.011) for t in np.arange(45)*2*pi/45],.0065,cord,7,True)
link(k.object('The tools'))

# A leaning ladder against a standing bay. Two stacks of timber, offcuts and stone chips.
k=life.Kit()
for y in (knots[2]-.74,knots[6]+.75,knots[14]+.54):
    def ladder(t,a):return (11.23-1.29*t,y+a,.066+5.05*t)
    for a in (-.224,.224):k.tube([ladder(0,a),ladder(1,a)],.038,r.choice(wood),8)
    for t in np.arange(.052,.988,.061):k.tube([ladder(t,-.24),ladder(t,.24)],.022,pale,9)
for y,n in [(12.4,4),(21.69,6),(35.5,3),(60.1,5)]:
    for i in range(n):
        for a in range(5 if i<n-1 else 3):
            x=12.98+a*.189
            v=y+r.uniform(-.22,.26)
            k.box(x,x+.183,v-1.7,v+1.7,.066+i*.085,.15+i*.085,r.choice(board),.002)
rock=m.stone('Spoil','b6a985','74695a')
brick=m.stone('Clinker','b0684f','9e4c36')
for a in range(2900):
    x,y,z=r.uniform(8.15,16),r.uniform(6,49),floor
    if x>10.25: z+=.025
    radius=.016+r.random()**5*.083
    if a%4==0:
        x,y=(r.uniform(10.32,11.01),r.choice(knots[:10])+r.uniform(-.32,.32))
        radius*=1.4
    colour=r.choice((rock,rock,rock,lime,brick))
    pts=[(x+radius*cos(t),y+radius*sin(t),z-.006+r.uniform(-.007,.009))
         for t in np.arange(5)*2*pi/5]+[(x+.22*radius,y,z+radius*r.uniform(.26,.98))]
    k.add(pts,[(q,(q+1)%5,5) for q in range(5)]+[(4,3,2,1,0)],colour)
link(k.object('Ladders, boards and residue'))

views={
    'shadow':((8.411,Y+.78,.167),(8.193,Y,.184),37,5.,-.82),
    'below':((9.17,28.92,.81),(9.31,15.13,1.075),30,4.,-.53),
    'tap':((8.446,Y+.655,.205),(8.227,Y,.183),46,4.5,-.73),
    'still':((8.35,Y+.73,.222),(8.19,Y,.187),39,4.5,-.76),
    'batten':((8.84,Y+.72,.398),(X,Y,.181),61,5.6,-.64),
    'through':((10.79,29.69,1.24),(9.79,16.49,2.57),34,6.3,-.45),
    'climb':((10.22,17.9,1.02),(9.27,14.8,4.82),25,5.6,-.36),
    'rungs':((11.53,13.39,1.13),(8.65,20.16,3.13),25,5.6,-.59),
    'weight':((8.64,Y+.48,.218),(X,Y,.235),57,4.,-.63),
    'near':((8.54,Y+.97,.33),(X,Y,.264),50,4.5,-.61),
    'lift':((9.44,Y+3.11,2.51),(9.37,Y+.66,2.23),35,3.5,-.58),
    'yard':((13.64,8.68,1.23),(8.57,25.,3.66),28,7.1,-.44),
    'braces':((11.25,31.53,.88),(8.62,17.7,3.17),29,5.6,-.52),
    'within':((9.46,24.73,.58),(9.38,13.,1.02),31,4.,-.58),
    'gable':((19.28,4.32,1.46),(8.52,18.,3.62),31,6.3,-.58),
}
daylight(7.85,turn=site['turn'],day='1935-11-04',skyname='clear low')
for key in options or views:draw('white-'+key,*views[key],.46)
