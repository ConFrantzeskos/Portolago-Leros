"""Proof camera for the real surveyed market. No remodelling or relighting
of the sky in an image editor. Keep the comparison in the same local frame.
From the clone run bl/bin/python -B this_file.py seated above threshold.
"""
from stage import *
import moves
import future

place=Matrix(moves.MARKET)
local=place.inverted()
with bpy.data.libraries.load(str((root.parent/'town/town.blend').resolve())) as (src,dst):
    dst.collections=[n for n in src.collections if n.endswith('Mercato di Portolago')]
assert len(dst.collections)==1
group=dst.collections[0]
s.collection.children.link(group)
bpy.context.view_layer.update()
for o in list(group.all_objects):
    o.matrix_world=local@o.matrix_world
bpy.context.view_layer.update()
for o in list(group.all_objects):
    if o.type!='MESH': continue
    box=np.array([o.matrix_world@Vector(q) for q in o.bound_box])
    a,b=box.min(axis=0),box.max(axis=0)
    print('ITEM',o.name,' '.join(f'{n:.2f}' for n in [*a,*b]),o.hide_render)
    if any(q in o.name for q in ('garden standard','broadleaf understory','Phoenix','planting bed')):
        o.hide_render=True
print('Total',len(group.all_objects),flush=True)
if '--survey' in sys.argv:sys.exit()
daylight(19.9,day='2026-07-23',skyname='dusk',sun=0)
n=s.world.node_tree.nodes
n['Background'].inputs[1].default_value*=.146
n['Tint'].inputs[7].default_value=(.225,.415,1.,1.)
n['Shade'].inputs['Saturation'].default_value=.88
before={o.name:o.hide_render for o in group.all_objects}
era=future.market()
assert future.market()==era
future.show(False)
assert era.hide_render and before=={o.name:o.hide_render for o in group.all_objects}
future.show(True)
print('Models',len(era.objects),'Lights',sum(1 for o in era.objects if o.type=='LIGHT'),flush=True)
s.render.use_persistent_data=True
views={'seated':((5.18,-6.49,1.123),(-.86,-2.91,1.44),29,1.7,-.44),
       'above':((-2.49,-2.42,1.05),(.81,-.49,9.8),15.2,4.,-.25),
       'threshold':((-.76,-10.05,1.35),(1.03,.23,2.82),21.4,2.4,-.52),
       'palm':((-5.7,-4.62,1.54),(.11,-.5,3.98),17.8,2.5,-.43),
       'last':((1.26,8.45,1.07),(3.16,2.93,1.19),34.6,1.7,-.37)}
for name in sys.argv[1:]:
    draw(name,*views[name])
