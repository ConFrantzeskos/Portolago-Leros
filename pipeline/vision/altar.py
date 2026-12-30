"""The altar's linen and the small bronze figure on its cross.

    python altar.py        lets Blender's cloth fall, models the figure and writes altar.npz (a minute and a half). Run it again only to change them.

In altar.npz, in metres from the middle of the table's front edge, x along the altar, y towards the back:
linen, in tenths of a millimetre, 0 at the top of the table; corpus, in hundredths, z from the lower foot; faces, the figure's.
church.py lays them in place.
"""
from math import pi
from pathlib import Path
import os
import time

import bmesh
import bpy
import numpy as np

import bedding

OUT = Path(__file__).with_name("altar.npz")
W, D = 1.00, 0.40           # half the table's length; its depth in front of the candle shelf


def linen():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.fps=25
    me=bpy.data.meshes.new("Mensa"); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0)
    for v in bm.verts: v.co=(v.co.x*2*W, (v.co.y+.5)*(D+.02), (v.co.z-.5)*1.0)
    bmesh.ops.bevel(bm,geom=[e for e in bm.edges if all(v.co.z>-.01 for v in e.verts)],offset=.005,segments=3,affect="EDGES"); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new("Mensa",me); s.collection.objects.link(o); c=o.modifiers.new("Hard","COLLISION"); c.settings.thickness_outer,c.settings.cloth_friction=.002,20
    STEP=.010; FALL=.86; LAP=.055
    us=np.arange(-W-FALL,W+FALL+1e-6,STEP); vs=np.arange(-LAP,D+1e-6,STEP); nu,nv=len(us),len(vs); U,V=np.meshgrid(us,vs,indexing="ij")
    rnd=np.random.default_rng(5)
    Z=.004+.0012*sum(np.sin(U*a+V*b+p) for a,b,p in rnd.uniform((-9,-9,0),(9,9,6.28),(4,3)))
    # laid over the ends already, with a soft bend, a little fuller at the hem than at the edge
    r=.02; over=np.maximum(np.abs(U)-W,0); t=np.minimum(over/r,pi/2); down=np.maximum(over-r*pi/2,0)
    X=np.sign(U)*(np.minimum(np.abs(U),W)+r*np.sin(t)); Zz=Z-(r*(1-np.cos(t))+down)
    wave=np.sin(V*2*pi/.155+np.where(U>0,.6,2.1))*.016+np.sin(V*2*pi/.093+np.where(U>0,2.6,.3))*.006
    X=X+np.sign(U)*np.clip(down/.5,0,1)*(.014+wave)
    flat=np.stack([X,V,Zz],-1).reshape(-1,3); i=np.arange(nu*nv).reshape(nu,nv); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
    me=bpy.data.meshes.new("Linen"); me.from_pydata(flat.tolist(),[],f.tolist()); o=bpy.data.objects.new("Linen",me); s.collection.objects.link(o)
    g=o.vertex_groups.new(name="held"); g.add(np.flatnonzero(((V>D-.015)&(np.abs(U)<W-.02)).ravel()).tolist(),1.0,"REPLACE")
    T=time.time(); at=bedding._cloth(o,70,mass=.22,tension=30,shear=6,bend=.25,pin="held",shrink=-.004,apart=.0025,own=.003).reshape(nu,nv,3)
    print("LINEN",at.shape,at.min((0,1)).round(3),at.max((0,1)).round(3),round(time.time()-T),"s",flush=True)
    return at


def corpus():
    parts=[]     # (a, b, ra, rb, k): round cones, fused with softness k
    def rod(p,r,k=.0022):
        for m in range(len(p)-1): parts.append((np.array(p[m],float),np.array(p[m+1],float),r[m],r[m+1],k))
    # y is towards the back; the cross stands at y = +0.009. z from the lower foot's toes.
    for q in (-1,1):
        rod([(q*.0165,.001,.1275),(q*.034,.000,.1335),(q*.053,.000,.1400)],[.0050,.0044,.0036])          # upper arm
        rod([(q*.053,.000,.1400),(q*.068,.002,.1447),(q*.087,.004,.1508)],[.0037,.0036,.0023])           # forearm
        rod([(q*.087,.004,.1508),(q*.0935,.004,.1530)],[.0027,.0030],.0012)                              # palm
        for n,(dx,dz) in enumerate(((.0055,.0036),(.0068,.0018),(.0068,-.0002),(.0055,-.0020))): rod([(q*.0935,.004,.1530),(q*(.0935+dx),.0015,.1530+dz)],[.0012,.0008],.0006)
        rod([(q*.013,.002,.1275),(q*.0065,-.0035,.1170)],[.0065,.0068])                                  # chest
        rod([(q*.0115,.002,.1180),(q*.0085,.002,.0960)],[.0058,.0048])                                   # flank
    # trunk with a slight turn, hollow under the ribs
    rod([(0,.002,.1290),(-.001,.000,.1150),(-.002,.0012,.1000),(-.0015,.001,.0860),(-.001,.001,.0760)],[.0082,.0098,.0076,.0080,.0090])
    # thighs, knees forward and together, shins, feet crossed
    rod([(-.0068,.001,.0730),(-.0072,-.0090,.0440)],[.0080,.0056]); rod([(-.0072,-.0090,.0440),(-.0050,-.0010,.0250),(-.0022,.0030,.0080)],[.0052,.0047,.0029])
    rod([(.0060,.001,.0730),(.0040,-.0110,.0452)],[.0080,.0056]); rod([(.0040,-.0110,.0452),(.0028,-.0040,.0250),(.0008,-.0010,.0095)],[.0052,.0047,.0029])
    rod([(-.0022,.0030,.0080),(-.0016,-.0040,-.0030)],[.0030,.0024],.0014); rod([(.0008,-.0010,.0095),(.0006,-.0085,-.0010)],[.0030,.0023],.0014)
    # loincloth: a rolled band across the hips, the fall of its end at the right hip
    rod([(-.0112,-.0005,.0800),(-.0040,-.0085,.0765),(.0050,-.0085,.0770),(.0118,-.0010,.0835)],[.0036,.0036,.0036,.0040],.0012)
    rod([(-.0105,-.0015,.0755),(-.0030,-.0090,.0690),(.0060,-.0088,.0690),(.0120,-.0015,.0770)],[.0036,.0040,.0040,.0036],.0012)
    rod([(-.0100,-.0030,.0700),(-.0020,-.0096,.0625),(.0060,-.0092,.0625),(.0115,-.0020,.0700)],[.0034,.0040,.0040,.0034],.0012)
    rod([(.0128,-.0015,.0830),(.0150,-.0020,.0780)],[.0036,.0030],.0010)
    for dx,dz in ((.0165,.0560),(.0190,.0600),(.0140,.0575)): rod([(.0140,-.0015,.0810),(dx,.0000,dz)],[.0022,.0017],.0008)
    # neck, bowed head turned to the right shoulder, beard, hair to the shoulder, the ring of thorns
    rod([(.000,.001,.1300),(.0022,-.0030,.1400)],[.0044,.0042]); rod([(.0036,-.0060,.1475),(.0044,-.0052,.1520)],[.0062,.0066])
    rod([(.0040,-.0095,.1440),(.0040,-.0105,.1385)],[.0036,.0016],.0014); rod([(.0040,-.0118,.1480),(.0040,-.0122,.1452)],[.0010,.0014],.0008)
    for q in (-1,1): rod([(.0040+q*.0050,-.0035,.1520),(.0036+q*.0066,-.0030,.1420),(.0025+q*.0075,-.0020,.1335)],[.0034,.0030,.0018],.0012)
    ring=[(.0042+.0072*np.cos(t),-.0052+.0072*np.sin(t),.1528+.0012*np.sin(3*t)-.0018*np.sin(t)*-1) for t in np.linspace(0,2*np.pi,13)]
    rod(ring,[.0013]*13,.0006)
    h=.0008; A=np.array([p for q in parts for p in q[:2]]); lo=A.min(0)-.012; hi=A.max(0)+.012
    ax=[np.arange(a,c,h) for a,c in zip(lo,hi)]; G=np.stack(np.meshgrid(*ax,indexing="ij"),-1).astype(np.float32); F=np.full(G.shape[:3],1.0,np.float32)
    for a,b,ra,rb,k in parts:
        ab=b-a; pad=max(ra,rb)+.010; i0=np.maximum(((np.minimum(a,b)-pad-lo)/h).astype(int),0); i1=((np.maximum(a,b)+pad-lo)/h).astype(int)+1; sl=tuple(slice(x,y) for x,y in zip(i0,i1)); g=G[sl]
        t=np.clip(((g-a)@ab)/max(ab@ab,1e-12),0,1); d=np.sqrt(((g-a-t[...,None]*ab)**2).sum(-1))-(ra+(rb-ra)*t); f=F[sl]
        m=np.maximum(k-np.abs(f-d),0)/k; F[sl]=np.minimum(f,d)-m*m*k*.25
    S=F<0; corn=[(a,c,d) for a in(0,1) for c in(0,1) for d in(0,1)]; n0=np.array(S.shape)
    cut=lambda X:np.stack([X[a:n0[0]-1+a,c:n0[1]-1+c,d:n0[2]-1+d] for a,c,d in corn],-1); st,vv=cut(S),cut(F); mix=st.any(-1)&~st.all(-1); C=np.argwhere(mix); idx=-np.ones(n0-1,int); idx[tuple(C.T)]=np.arange(len(C)); v=vv[mix]; co=np.array(corn,float)
    su=np.zeros((len(C),3)); ct=np.zeros(len(C))
    for m in range(8):
        for n in range(m+1,8):
            if abs(co[m]-co[n]).sum()==1:
                cr=(v[:,m]<0)!=(v[:,n]<0); tt=np.where(cr,v[:,m]/np.where(cr,v[:,m]-v[:,n],1),0); su+=cr[:,None]*(co[m]+tt[:,None]*(co[n]-co[m])); ct+=cr
    V=lo+(C+su/ct[:,None])*h; quads=[]
    for a in range(3):
        b1,b2=[q for q in range(3) if q!=a]; s1=[slice(None)]*3; s2=list(s1); s1[a]=slice(0,-1); s2[a]=slice(1,None); ch=np.argwhere(S[tuple(s1)]!=S[tuple(s2)])
        def at(d1,d2): q=ch.copy(); q[:,b1]-=d1; q[:,b2]-=d2; return idx[tuple(q.T)]
        quads.append(np.stack([at(0,0),at(1,0),at(1,1),at(0,1)],-1))
    Q=np.concatenate(quads); assert (Q>=0).all()
    bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new("c"); me.from_pydata(V.tolist(),[],Q.tolist()); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bmesh.ops.smooth_vert(bm,verts=bm.verts,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    fv=np.array([x.co[:] for x in bm.verts]); ff=np.array([[x.index for x in q.verts] for q in bm.faces]); vol=bm.calc_volume(signed=True); ff=ff[:,::-1] if vol<0 else ff
    print("CORPUS", fv.shape, fv.min(0).round(4), fv.max(0).round(4), flush=True)
    return fv, ff


if __name__ == "__main__":
    cloth, (points, faces) = linen(), corpus()
    np.savez_compressed(OUT, linen=np.round(cloth * 1e4).astype(np.int16), corpus=np.round(points * 1e5).astype(np.int16), faces=faces.astype(np.int32))
    print("KEPT", OUT.stat().st_size // 1024, "KB", flush=True)
    os._exit(0)
