"""Proof camera for the real surveyed market. No remodelling or relighting
of the sky in an image editor. Keep the comparison in the same local frame.
From the clone run ../bl/bin/python -B this_file.py blue crown.
Append --passes to save lossless colour, depth and holdouts in work/tower/.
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
print('Total',len(group.all_objects),flush=True)
if '--survey' in sys.argv:sys.exit()
daylight(19.9,day='2026-07-23',skyname='dusk',sun=0)
n=s.world.node_tree.nodes
n['Background'].inputs[1].default_value*=.017
n['Tint'].inputs[7].default_value=(.205,.528,1.,1.)
n['Shade'].inputs['Saturation'].default_value=.88
n['Seen'].inputs['Saturation'].default_value=1.
n['Seen'].inputs['Value'].default_value=1.58
before={o.name:(o.hide_render,o.hide_viewport) for o in group.all_objects}
era=future.market()
assert future.market()==era
future.show(False)
assert era.hide_render and before=={o.name:(o.hide_render,o.hide_viewport) for o in group.all_objects}
future.show(True)
period=[o for o in group.all_objects if any(q in o.name for q in ('Context • garden standard','Context • opal globe'))]
assert len(period)==2 and all(o.hide_render for o in period)

print('Models',len(era.objects),'Lights',sum(1 for o in era.objects if o.type=='LIGHT'),flush=True)
s.render.use_persistent_data=True
views={'blue':((-7.70,-7.68,1.11),(1.,.21,5.99),13.5,1.8,-2.07),
       'cross':((-9.86,-4.35,1.13),(.15,.17,5.88),13.2,1.9,-2.24),
       'crown':((-1.28,-2.03,1.51),(1.19,-.62,10.84),15.4,4.,-1.33),
       'supper':((-6.20,-4.14,1.09),(-.91,-2.28,1.36),34,1.75,-.62),
       'seated':((5.18,-6.49,1.123),(-.86,-2.91,1.44),29,1.7,-.44),
       'above':((-2.49,-2.42,1.05),(.81,-.49,9.8),15.2,4.,-.25),
       'threshold':((-.76,-10.05,1.35),(1.03,.23,2.82),21.4,2.4,-.52),
       'palm':((-5.7,-4.62,1.54),(.11,-.5,3.98),17.8,2.5,-.43),
       'last':((1.26,8.45,1.07),(3.16,2.93,1.19),34.6,1.7,-.37)}
bpy.context.view_layer.update()
table=next(o for o in era.objects if o.get('ring')==0 and o.get('place')==13)
def at(x,y,z):
    return table.matrix_world@Vector((x,y,z))
views['table']=(at(-.46,-.86,1.15),at(-.01,.06,.842),43,3.6,-1.06)
views['waterglass']=views['table']
views['against']=(at(.73,-.44,.983),at(.12,.089,.822),57,2.8,-1.16)
views['low']=(at(-.30,-.78,.964),at(.045,.95,1.056),31,2.65,-1.08)
views['west']=((-6.68,-6.48,1.18),(.81,-.13,4.77),14.8,2.1,-1.98)
views['angle']=((-8.43,-2.56,1.01),(1.64,-1.68,4.42),14.6,2.5,-2.18)
if '--passes' in sys.argv:
    import passes
    sys.argv.remove('--passes')
    draw=passes.capture
for name in sys.argv[1:]:
    draw(name,*views[name])
