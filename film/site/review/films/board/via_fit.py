"""Run only inside the disposable street scene. Use the fitted town past the shops."""
from stage import root, bpy, s, Vector, Matrix, shoot
import querini
from math import radians
from mathutils.bvhtree import BVHTree


def pavement(at_night):
    # All the other sites use the survey. The shops themselves come from today's script.
    with bpy.data.libraries.load(str(root.parent/'town/town.blend')) as (src,dst):
        dst.collections=[n for n in src.collections if n.startswith((
            '01 Water','04 Terrain display','16  Mercato','17 as designed','18 as designed',
            '19 as designed','21 as designed','22 as designed','25 as designed','26 as designed',
            '03 as designed','04 as designed'))]
        dst.objects=[n for n in src.objects if n.startswith(('Street •','Street lamp','Life • Street lamp',
            'Street trees','Avenue gums','Hills shaped','Hillside patch','Seafront •'))]
    local=Matrix.Translation((-querini.X,-querini.Y,-querini.PAVE))
    for col in dst.collections:
        s.collection.children.link(col)
    for ob in dst.objects:
        if ob.name not in s.objects:
            s.collection.objects.link(ob)
    bpy.context.view_layer.update()
    for ob in s.objects:
        if ob.parent is None and not ob.name.startswith('Sun'):
            ob.matrix_world=local@ob.matrix_world
        if ob.type=='LIGHT' and ob.data.type!='SUN':
            ob.hide_render=not (at_night and ob.name.startswith('Street lamp'))
    bpy.context.view_layer.update()
    # Keep the bulbs seated in the globes of the measured street lamps.
    shoot.lamps(s,.215 if at_night else 0.)
    for ob in s.objects:
        if ob.name.startswith('Street lamp') and ob.location.length<33:
            print('BEND LAMP',ob.name,tuple(round(q,3) for q in ob.location),round(ob.data.energy,2),flush=True)
    graph=bpy.context.evaluated_depsgraph_get()
    mesh=[]
    for tag in ('footpath','carriageway','kerb'):
        ob=next(o for o in dst.objects if o.name.startswith('Street • '+tag))
        mesh.append((tag,ob.matrix_world.copy(),ob.matrix_world.inverted(),BVHTree.FromObject(ob,graph)))
    def top(x,y):
        p=Vector((x,y,.4))
        heights=[]
        for name,m,local,tree in mesh:
            pt,_,_,_=tree.ray_cast(local@p,(0,0,-1),1.1)
            if pt is not None: heights.append((m@pt).z)
        return max(heights) if heights else 0.
    print('ROAD AT EYE',top(17.5,1.95),flush=True)
    return top


def open_window(street):
    """Open the two leaves at the bend on their actual jambs. Keep the existing shutters."""
    old=querini.casement
    opening=[]
    def adjust(b,g,path,c,z,w,h,leaves,rows,d,mat):
        if b.name!='S • west' or z!=5.3 or w!=1. or opening:
            return old(b,g,path,c,z,w,h,leaves,rows,d,mat)
        middle=Vector(path.map(c,z,d))
        if middle.y>7.:return old(b,g,path,c,z,w,h,leaves,rows,d,mat)
        tangent=(Vector(path.map(c+.1,z,d))-middle).normalized()
        opening.append((middle,tangent))
        class Swing:
            def __init__(self,body,outer):
                self.body,self.count=body,outer
            def panel(self,*args,**kwargs):
                body=self.body
                n=len(body.v)
                body.panel(*args,**kwargs)
                i=self.count
                self.count+=1
                if i<0:return
                end=(-1,1)[i]
                hinge=middle+end*(w*.5-.055)*tangent
                r=Matrix.Rotation(radians(71 if i==0 else -42),3,'Z')
                for j in range(n,len(body.v)):
                    body.v[j]=tuple(hinge+r@(Vector(body.v[j])-hinge))
        old(Swing(b,-1),Swing(g,0),path,c,z,w,h,leaves,rows,d,mat)
    curtain=querini.curtain
    def dress(body,p,c,z,*args):
        if opening and body.name=='S • west' and (Vector(p.map(c,z,-.16))-opening[0][0]).length<.24:
            return
        curtain(body,p,c,z,*args)
    try:
        querini.casement,querini.curtain=adjust,dress
        querini.west(street)
    finally:
        querini.casement,querini.curtain=old,curtain
    if len(opening)!=1:raise ValueError('Find the upper casement at the west bend')
    print('OPEN CASEMENT',*opening[0],flush=True)
    return opening[0]
