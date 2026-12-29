"""Cut across the streets by the villas on the finished bare town: what lies on top, how high, and the written height of the pavement there. strips_29.py <town.blend>, with Blender's Python."""
import sys,os,bpy,numpy as np
from mathutils import Vector
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"../../../../pipeline/vision"))
import canon
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1]),load_ui=False)
s=bpy.context.scene
def near(o):
    b=[o.matrix_world@Vector(v) for v in o.bound_box]
    return max(v.x for v in b)>2600 and min(v.x for v in b)<2760 and max(v.y for v in b)>-3860 and min(v.y for v in b)<-3640
for o in list(s.objects):
    if o.type!="MESH" or not near(o): bpy.data.objects.remove(o)
dg=bpy.context.evaluated_depsgraph_get()
def top(e,n):
    z=9.0; out=[]
    ok,p,_,_,o,_=s.ray_cast(dg,Vector((e,n,z)),Vector((0,0,-1)))
    return (round(p.z,2),o.name) if ok else (None,"-")
def sect(name,a,b,step=.25):
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); prev=None
    print("##",name)
    for t in np.arange(0,L+.01,step):
        e,n=a+(b-a)*t/L; z,o=top(e,n)
        k=o.split(".")[0][:34]
        if prev is None or k!=prev[1] or abs((z or 0)-(prev[0] or 0))>.06: print(f"  {t:5.2f} m  E{e:.2f} N{n:.2f}  {z}  {k}  written {float(canon.pavement(e,n)):.2f}")
        prev=(z,k)
for n in (-3798,-3792,-3786,-3778,-3770): sect(f"avenue, west to east at N{n}",(2652,n),(2684,n))
for e in (2680,2688,2696,2704): sect(f"side street, north to south at E{e}",(e,-3752),(e,-3776))
sys.stdout.flush(); os._exit(0)
