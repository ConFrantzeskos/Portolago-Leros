"""Read structural faces and their names for the drawing board. No render or scene write."""
from pathlib import Path
import json, sys
import numpy as np
import bpy

ROOT = Path(__file__).resolve().parents[4]
target = ROOT/'work/drawE'
target.mkdir(exist_ok=True, parents=True)
wanted=sys.argv[1:] or ['market']
def key_of(name):
    if name.startswith('16  Mercato'): return 'market'
    if name.startswith('13 Town streets'): return 'streets'
    if ' as designed • ' in name:return name.split(' • ')[-1]

source=str(ROOT.parent/'town/town.blend')
if 'ground' in wanted:
    with bpy.data.libraries.load(source) as (src,dst):
        dst.meshes=['Town ground']
    land,=dst.meshes
    vertices=np.empty(len(land.vertices)*3,'f')
    land.vertices.foreach_get('co',vertices)
    tracks=np.empty(len(land.vertices),'f')
    land.attributes['road'].data.foreach_get('value',tracks)
    np.savez(target/'land.npz',points=vertices.reshape(-1,3),tracks=tracks)
    print('Ground samples',len(tracks),flush=True)
with bpy.data.libraries.load(source) as (src,dst):
    picks={key_of(n):n for n in src.collections if key_of(n)}
for key,name in picks.items():
    if key not in wanted and not ('others' in wanted and key not in ('market','cinema','hotel','hospital')):continue
    if (target/(key+'.json')).exists() and '--again' not in wanted:continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(source) as (src,dst):
        dst.collections=[name]
    c,=dst.collections
    bpy.context.scene.collection.children.link(c)
    bpy.context.view_layer.update()
    meta, data = {}, {}
    for i,o in enumerate(c.all_objects):
        if o.type!='MESH' or o.hide_render: continue
        me = o.data
        if not len(me.polygons): continue
        heavy = key in ('market','hospital','cinema','hotel')
        if not heavy and not (key=='querini' and o.name.startswith('S • ')) and not any(w in o.name.lower() for w in ('wall','roof','floor','bulk','gable','dome','body','shell','stone','house','slab','stucco','fascia','balcony','pillar','column','wing','arcade','arc','paving','block','street','facade')): continue
        if any(w in o.name.lower() for w in ('garden standard','curtain','agave','bicycle','tamarisk','hinges','cord','leaf','palma','pillow','laundry','lamp','survey mark','lawn','roller','foliage','flower')):continue
        if len(me.polygons)>175000 and key!='querini' and not o.name.startswith(('Walls','Floors','Copings','Interior')):continue
        pts=np.empty(len(me.vertices)*3,'f')
        me.vertices.foreach_get('co',pts)
        v=pts.reshape(-1,3)
        M=np.array(o.matrix_world)
        tri=np.empty(len(me.loop_triangles)*3,'i')
        me.loop_triangles.foreach_get('vertices',tri)
        mat=np.empty(len(tri)//3,'i')
        me.loop_triangles.foreach_get('material_index',mat)
        data[str(i)+'v']=v
        data[str(i)+'t']=tri.reshape(-1,3)
        data[str(i)+'m']=mat.astype(np.uint16)
        meta[i]=(o.name,[m.name if m else '' for m in me.materials],M.tolist())
    if not meta:continue
    np.savez(target/(key+'.npz'),**data)
    (target/(key+'.json')).write_text(json.dumps(meta))
    print('SHEET',key,len(meta),flush=True)
    del data, meta
