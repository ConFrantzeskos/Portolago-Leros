"""Cache upper floors from five building groups for the virtual camera in stern.py.
Run on the Mac with bl/bin/python -B .../foreground.py ../town/town.blend.
Reads a few groups without opening or changing the town. No rendering.
"""
from pathlib import Path
import sys
import bpy
import numpy as np
root=Path(__file__).resolve().parents[5]
out=root/'work/tower'
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
names=('• townhall','• hotel','• cinema','• querini','Mercato di Portolago')
with bpy.data.libraries.load(str(Path(sys.argv[1]).resolve())) as (src,dst):
    dst.collections=[c for c in src.collections if c.endswith(names)]
assert len(dst.collections)==5
for c in dst.collections:
    bpy.context.scene.collection.children.link(c)
bpy.context.view_layer.update()
for c in dst.collections:
    name='market' if c.name.endswith(names[-1]) else c.name.split()[-1]
    verts,faces,tag,labels,glazing=[],[],[],[],[]
    start=0
    for o in c.all_objects:
        if o.type!='MESH' or o.hide_render or 'Lost • Seaward wing' in o.name: continue
        m=np.array(o.matrix_world)
        b=np.array(o.bound_box)@m[:3,:3].T+m[:3,3]
        if b[:,2].max()<5.4: continue
        data=o.data
        v=np.empty(3*len(data.vertices),np.float32)
        data.vertices.foreach_get('co',v)
        v=v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
        data.calc_loop_triangles()
        f=np.empty(3*len(data.loop_triangles),np.int32)
        data.loop_triangles.foreach_get('vertices',f)
        f=f.reshape(-1,3)
        f=f[(v[f,2]>=5.4).any(axis=1)]
        if not len(f):continue
        x,ix=np.unique(f.flatten(),return_inverse=True)
        verts.append(v[x].astype(np.float32))
        faces.append(ix.reshape(-1,3).astype(np.int32)+start)
        tag.append(np.full(len(f),len(labels),np.int32))
        labels.append(o.name)
        if 'glazing' in o.name.lower() or o.name.endswith('glass') or 'South • street  /  frames' in o.name:
            tri=v[f]
            areas=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)*.5
            glazing.append(np.c_[tri.mean(axis=1),areas])
        start+=len(x)
    print(name,start,len(labels),flush=True)
    np.savez(out/(name+'.npz'),v=np.vstack(verts),f=np.vstack(faces),tags=np.concatenate(tag),
             labels=np.array(labels),windows=np.vstack(glazing) if glazing else np.empty((0,4)))
