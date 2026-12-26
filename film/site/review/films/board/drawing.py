"""Imagined child's drawing for the final reversal. 3D tabletop insert at board resolution.
Bay from the project's data/island/osm/leros.geojson © OpenStreetMap contributors, ODbL.
Pencils, lines, book and table are proposed staging. No actual child's artwork is used.
"""
from math import cos, sin, pi
from pathlib import Path
import random
import json
import sys
import bpy
from mathutils import Matrix
from PIL import Image
from shapely.geometry import Polygon,box
root=Path(__file__).resolve().parents[5]
out=root/'work/tower'
sys.path.insert(0,str(root/'pipeline/vision'))
import materials as m
import life, light, develop, shoot, streets

bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.threads_mode,s.render.threads='FIXED',3
s.render.compositor_device=s.cycles.device='CPU'
shoot.quality(s,640,48)
s.cycles.denoising_use_gpu=False
m.ASSETS=root.parent/'repo/work/vision/assets'
mats={n:m.paint(n,c,.78) for n,c in dict(marine='17486e',sea='3288ad',foam='59c0cd',paper='f7f1d8',pages='e1dbbd',
    thread='b1a788',sun='f4981b',red='b43f27',green='438c6d',pencil='dea36b',cover='224c65').items()}
k=life.Kit()
k.box(-.65,.65,-.37,.37,-.046,0,m.boards('A reading table',hexa='976543'),.005)
k.box(-.305,.204,-.101,.101,0,.002,mats['cover'],.001)
for a,b in [(-.302,-.052),(-.05,.201)]:
    k.box(a,b,-.098,.098,.002,.012,mats['pages'],.001)
    k.box(a,b,-.098,.098,.012,.0126,mats['paper'],.0003)

def pencil(x,y,a,h,which):
    k.turned([(0,0),(.0014,.004),(.0037,.018),(.0037,h),(.0032,h+.001),(0,h+.001)],
             lambda j:mats[which if j!=1 else 'pencil'],(x,y,.0043),(cos(a),sin(a),0),n=6)
for p in [(.148,-.11,-2.92,.147,'sea'),(.178,-.11,-.37,.106,'sun'),(.222,-.074,1.22,.173,'red'),(.239,-.072,1.09,.148,'green'),(-.096,.13,.11,.177,'marine')]:
    pencil(*p)

rnd=random.Random(83)
def line(points,ink='marine',thick=.00066,z=.0131):
    q=[]
    for i,(x,y) in enumerate(points):
        if i:
            x0,y0=points[i-1]
            n=1+int((((x0-x)**2+(y0-y)**2)**.5)/.003)
            for j in range(n):
                t=j/n
                q.append((x0+(x-x0)*t+rnd.uniform(-.00032,.00032),y0+(y-y0)*t+rnd.uniform(-.00032,.00032),z))
    q.append((x,y,z))
    k.tube(q,thick,mats[ink],6)
# One open bay with the two headlands at the lower left.
coast=json.loads((root/'data/island/osm/leros.geojson').read_text())['features'][0]['geometry']['coordinates'][0]
land=Polygon([streets.utm(*p[:2]) for p in coast]).buffer(0)
bay=box(-200,-6650,3800,-3650).difference(land).buffer(80).buffer(-80).simplify(60)
shape=[((x-1640)*.000062+.076,(y+5170)*.000062-.005) for x,y in bay.exterior.coords if x>150 and y>-6550]
line(shape,'sea',.00135)
line([(x-.0012,y+.0006) for x,y in shape],'foam',.00063,.01328)
for x,y in [(.035,-.007),(.107,.015),(.082,-.041),(.029,-.049),(.129,-.017),(.008,-.034)]:
    line([(x+.004*i,y+.0016*sin(i*1.6)) for i in range(7)],'foam',.0008)

# A small boat under sail and the houses along the inside of the bay.
line([(.068,-.021),(.118,-.021),(.110,-.028),(.076,-.028),(.068,-.021)],'red',.00105)
line([(.090,-.021),(.090,.013),(.111,-.016),(.090,-.016)],'marine',.00096)
line([(.086,.009),(.067,-.016),(.086,-.016),(.086,.009)],'sun',.001)
for i in range(5):
    x=.115+i*.014
    y=.073-.002*abs(1-i)
    line([(x,y),(x,y+.009),(x+.011,y+.009),(x+.011,y),(x,y)],'red',.00078)
    line([(x+.005,y),(x+.005,y+.004)],'green',.0014)
line([(-.012+.012*cos(i*pi/12),.061+.012*sin(i*pi/12)) for i in range(25)],'sun',.0018)
for j in range(11):
    a=j*2*pi/11
    line([(-.012+r*cos(a),.061+r*sin(a)) for r in (.017,.025)],'sun',.0009)
# Greek block letters on the facing page.
letters=[[(0,0),(.42,1),(.93,0)],[(0,0),(.48,1),(1,0),(.79,.38),(.18,.38)],[(0,1),(0,0),(0,.54),(.77,1),(0,.54),(.85,0)],[(0,1),(0,0),(0,.51),(.84,1),(0,.51),(.79,0)],[(0,1),(0,0)]]
for i,glyph in enumerate(letters):
    line([(-.157+.02*i+.014*x,.004+.022*y) for x,y in glyph],'marine',.0011)
line([(-.16,-.008),(-.132,-.006),(-.074,-.009)],'red',.001)
s.collection.objects.link(k.object('Lakki • first drawing'))
sky=out/'skies'
assert all((sky/(light.SKIES['blue']+ext)).exists() for ext in ('.json','_nosun.hdr','_rim.json'))
light.setup(s,sky)
light.light(s,'2026-07-05',8.4,'blue',turn=23)
shoot.aim(shoot.camera(s),Matrix(),(.071,-.252,.414),(.021,0,.012),34.5,4.5,False)
s.render.filepath=str(out/'drawing.exr')
bpy.ops.render.render(write_still=True)
Image.fromarray(develop.develop(shoot.read(s.render.filepath),trim=.4,warmth=.45)).save(out/'drawing.jpg',quality=96,subsampling=0)
