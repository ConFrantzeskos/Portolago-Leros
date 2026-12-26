"""Test the three lights against Leros terrain. Virtual camera choreography only.
Run with bl/bin/python from the clone, passing ../town as an input directory.
Run foreground.py first. Also check model windows against five buildings.
Neither trees nor the final exposure, optics or today’s later buildings are modelled.
"""
import json
from pathlib import Path
import sys
from math import atan2,degrees
import bpy  # Register mathutils in Blender’s Python package.

from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
from shapely.geometry import Point,Polygon,LineString

root=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(root/'pipeline/vision'))
import streets
folder=Path(sys.argv[1])
q=np.load(folder/'hills.npz')
terrain=np.load(folder/'ground.npz')
out=root/'work/tower'
coast=json.loads((root/'data/island/osm/leros.geojson').read_text())['features'][0]
land=Polygon([streets.utm(*p[:2]) for p in coast['geometry']['coordinates'][0]]).buffer(0)
def surface(v,f):
    x,y,z=v.T
    pick=f[((x>100)&(x<3000)&(y< -3700)&(y> -7800)&(z>0))[f].any(axis=1)]
    used,indices=np.unique(pick.ravel(),return_inverse=True)
    return BVHTree.FromPolygons(v[used].tolist(),indices.reshape(pick.shape).tolist())
base=surface(terrain['v'],terrain['f'])
relief=[surface(q[t+'v'],q[t+'f']) for t in 'ab']

def block(name):
    mesh=np.load(out/(name+'.npz'))
    v=mesh['v']
    f=mesh['f']
    keep=(v[f,2]>5.6).any(axis=1)
    b=BVHTree.FromPolygons(v.tolist(),f[keep].tolist(),all_triangles=True)
    return b, mesh['tags'][keep], mesh['labels'], mesh['windows']

blocks={key:block(key) for key in ['market','townhall','hotel','cinema','querini']}
def pane(name,near):
    centres=blocks[name][3][:,:3]
    idx=np.linalg.norm(centres-near,axis=1).argmin()
    assert np.linalg.norm(centres[idx]-near)<.04, 'Window has moved, select a fresh point'
    return Vector(centres[idx])

lights={'market':pane('market',(2720.65,-3856.39,12.72)),
        'hotel':pane('hotel',(2709.83,-3900.82,8.92)),
        'querini':pane('querini',(2809.05,-3933.77,7.38))}
print('Window centres', {n:np.round(v,2).tolist() for n,v in lights.items()})

def see(eye,name,meshes):
    t=lights[name]
    d=t-eye
    direct=d.normalized()
    for tree in meshes:
        hit=tree.ray_cast(eye,direct,d.length)[0]
        if hit is not None:return 'land'
    hits=[]
    for key,(tree,tags,labels,windows) in blocks.items():
        p,normal,i,dist=tree.ray_cast(eye,direct,d.length+.3)
        if p is not None: hits.append((dist,key,labels[tags[i]]))
    if not hits:return 'missed pane'
    dist,key,obj=min(hits)
    if name==key and d.length-dist<.04: return 'seen'
    return key+'/'+str(obj)

def runs(path,h,meshes,step=5):
    last={}
    for name,t in lights.items():
        previous=None
        for metres in range(0,int(path.length),step):
            pt=path.interpolate(metres)
            eye=Vector((pt.x,pt.y,h))
            state=see(eye,name,meshes)
            if state=='seen': last[name]=metres
            if previous!=state:
                if h==9: print(name,metres,tuple(round(a,1) for a in eye),round((t-eye).length),round(degrees(atan2(t.x-eye.x,t.y-eye.y)),2),state)
                previous=state
    print('last visible at',h,'m, measured along test path:',last)

for name,points in [
    ('south',[(2650,-4250),(2400,-4650),(1880,-5090),(1320,-5660),(985,-6020),(770,-6090),(520,-6280),(525,-6640),(700,-7380)]),
    ('centre',[(2650,-4250),(2400,-4650),(1700,-5190),(1170,-5580),(750,-5900),(515,-6200),(450,-6780),(542,-7380)])]:
    path=LineString(points)
    print(name,'land intersection (m)',round(path.intersection(land).length,1),'minimum shore distance',round(path.distance(land),1))
    for h in [6,9,11,16]:
        print('virtual lens height',h)
        runs(path,h,[base]+relief,step=1)
    print('shaped only, 11 m')
    runs(path,11,relief,step=1)
