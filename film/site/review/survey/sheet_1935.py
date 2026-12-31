"""The surveyor's sheet of 26 February 1935 rebuilt from its written distances and laid on the town: python sheet_1935.py [overlay.png]"""
import sys,numpy as np
sys.path.insert(0,__file__.rsplit('/film/',1)[0]+'/pipeline/vision')
import canon
from scipy.optimize import least_squares as L
from shapely.geometry import Point,Polygon,LineString,MultiPolygon
l=lambda x,y:(x/3+250,y/3+270); r=lambda x,y:(x/2.5+700,y/2.5+90)
P=dict(NW=l(72,160),SW=l(888,1482),a2nw=l(250,243),b6nw=l(368,187),b6ne=l(582,118),b6se=l(637,293),a2sw=l(557,752),a2se=l(668,690),
 a5nw=l(672,932),a5ne=l(850,837),a5sw=l(757,1070),e1=l(1133,1307),NE=r(668,50),SE=r(690,1728),n9w=r(105,318),n9wi=r(135,415),n9e=r(558,380),n9s=r(560,580),n9si=r(445,580),
 s3n=r(565,905),s3s=r(565,1118),s3si=r(445,1116),e3=r(232,1470),e3i=r(207,1343),T=r(40,1702),bal=r(858,1100),balw=r(818,940),dog=r(863,1288),dogc=r(865,1485),dogd=r(935,1555))
K=list(P); A=np.array([P[k] for k in K]); A=np.c_[A[:,0],-A[:,1]]; ix={k:i for i,k in enumerate(K)}
D=[('NE','SE',106.70),('NW','NE',114.),('NW','SW',80.80),('SW','SE',67.10),('n9s','s3n',20.70),('e3','SE',32.90),('e3','T',18.70),('e1','T',17.30),('e1','e3',26.50),('e1','SW',15.35),('SW','T',26.60),
 ('n9w','n9wi',6.50),('n9s','n9si',7.20),('s3s','s3si',7.65),('e3','e3i',7.80),('a2sw','a2se',6.50),('b6nw','b6ne',12.),('b6ne','b6se',9.60)]
def nrm(a):return a/np.linalg.norm(a)
def res(v,lab=False):
    X=v[:-6].reshape(-1,2); M=v[-6:]; o=[]
    p=lambda k:X[ix[k]]
    for a,b,d in D:o.append((f'{a}-{b}',(np.linalg.norm(p(a)-p(b))-d)/.05,.05))
    ax=nrm(p('SE')-p('NE')); no=np.array([-ax[1],ax[0]])   # east of the axis
    no=no*np.sign((p('bal')-p('NE'))@no)
    for k,d in(('n9e',-7.),('s3n',-7.10),('bal',11.),('dog',11.)):o.append((k+' to axis',((p(k)-p('NE'))@no-d)/.05,.05))
    q=p('NE')+ax*28.1; u=p('NE')+ax*60.0
    for k,w,d in(('n9e',q,9.90),('n9s',q,9.05),('s3n',u,9.00),('s3s',u,10.95)):o.append((k+' tie',(np.linalg.norm(p(k)-w)-d)/.05,.05))
    o.append(('chord SE',(np.linalg.norm(p('SE')-ax*15-(p('SE')+nrm(p('SW')-p('SE'))*15))-20.55)/.05,.05))
    o.append(('chord NE',(np.linalg.norm(p('NE')+ax*15-(p('NE')+nrm(p('NW')-p('NE'))*15))-17.70)/.1,.1))
    o.append(('chord NW',(np.linalg.norm(nrm(p('NE')-p('NW'))*15-nrm(p('SW')-p('NW'))*15)-18.50)/.1,.1))
    px=(np.c_[A,np.ones(len(A))]@M.reshape(3,2)-X)/.4
    if lab:return o,px*.4
    return np.r_[[x[1] for x in o],px.ravel()]
M0=np.array([1/6.35,0,0,1/6.35,0,0.]); X0=(np.c_[A,np.ones(len(A))]@M0.reshape(3,2)).ravel()
s=L(res,np.r_[X0,M0],loss='soft_l1'); o,px=res(s.x,1); X=s.x[:-6].reshape(-1,2)
print('sheet: misses over 5 cm:',[(n,round(v*w,2)) for n,v,w in o if abs(v*w)>.05]); print('pencil against figures, rms m',np.sqrt((px**2).mean()).round(2))
O=canon.outlines(); q=sorted(O['querini'].geoms,key=lambda g:-g.area); 
def b(g):return LineString(g.exterior.coords)
from shapely.ops import unary_union
Q=unary_union([b(g) for g in q]); wall=LineString(canon.line(canon.layer('edge')['lines']['town_wall']))
F=['a2nw','a2sw','a5nw','a5sw','e1','e3','s3s','s3n','n9s','n9e','n9w']
def put(t,k):
    c,s_=np.cos(t[2]),np.sin(t[2]); return np.array([[c,-s_],[s_,c]])@(X[ix[k]]-X.mean(0))+t[:2]
hull=unary_union([Polygon(g.exterior) for g in q]).convex_hull
def sg(p):
    d=Point(p).distance(Q); return d
def f(t):return [sg(put(t,k)) for k in F]
C={'a2sw':(2774.6,-3896.4),'a5nw':(2778.2,-3907.1),'s3n':(2851.6,-3905.3)}
def f0(t):return np.concatenate([put(t,k)-np.array(v) for k,v in C.items()])
z=L(f0,[2812,-3897,-.22]); print('corners alone: turn',np.degrees(z.x[2]).round(2),'left m',{k:(put(z.x,k)-np.array(v)).round(2).tolist() for k,v in C.items()})
F=['a2sw','a5nw','a5sw','e1','e3','s3s','s3n','n9s','n9e','n9w']
best=L(f,z.x,loss='soft_l1',f_scale=.2)
t=best.x; print('shift',t[:2].round(2),'turn',np.degrees(t[2]).round(2),'fronts m',{k:round(float(v),2) for k,v in zip(F,best.fun)})
G={k:put(t,k) for k in K}
print('Balilla SW corner to ours',round(b(O['balilla']).distance(Point(G['bal'])),2),'west wing',round(b(O['balilla']).distance(Point(G['balw'])),2))
print('customs west face',[round(b(O['customs']).distance(Point(G[k])),2) for k in('dog','dogc','dogd')])
for k,a in(('SW','NW'),('SE','NE')):
    dv=nrm(G[k]-G[a]); 
    for nm,v in(('along street',dv),('straight',nrm(np.array([[0,1],[-1,0]])@(G['SE']-G['SW'])))):
        L2=LineString([G[k],G[k]+v*40]); i=L2.intersection(wall); print(k,nm,'to our wall',None if i.is_empty else round(Point(G[k]).distance(i),2),'sheet 8.00')
for k in('SW','SE','NW','NE'): print(k,G[k].round(2),'our ground',round(float(canon.ground(*G[k])),2),'sheet',dict(SW=.8,SE=.8,NW=1.7,NE=2.1)[k])
ax=nrm(G['SW']-G['NW']); w=(G['a2sw']+G['a5nw'])/2; e=(G['n9s']+G['s3n'])/2; 
for n,p,h in(('Querini west',w,1.2),('Querini east north side',G['n9s']*.35+G['s3n']*.65,1.6),('Querini east',e,None)): print(n,p.round(1),round(float(canon.ground(*p)),2),h)

from PIL import Image,ImageDraw
k=9;X0_,Y0_=2745,-3975;I=Image.new('RGB',(1250,1400),'white');d=ImageDraw.Draw(I);q_=lambda p:((p[0]-X0_)*k,1400-(p[1]-Y0_)*k)
for n in('querini','customs','balilla','cinema'):
    for a in getattr(O[n],'geoms',[O[n]]): d.line([q_(p) for p in a.exterior.coords],fill='black',width=2)
for n,e in canon.layer('streets')['lines'].items(): d.line([q_(p) for p in canon.line(e)],fill='lightblue')
d.line([q_(p) for p in wall.coords],fill='blue',width=2)
for c in(('NW','NE','SE','SW','NW'),('a2nw','a2sw','a2se'),('b6nw','b6ne','b6se'),('a5ne','a5nw','a5sw'),('e1','e3','e3i'),('s3si','s3s','s3n'),('n9si','n9s','n9e'),('n9wi','n9w'),('balw','bal'),('dog','dogc','dogd')): d.line([q_(G[x]) for x in c],fill='red',width=2)
for x in G: a=q_(G[x]); d.ellipse([a[0]-3,a[1]-3,a[0]+3,a[1]+3],outline='red'); d.text((a[0]+4,a[1]-10),x,fill='red')
if len(sys.argv)>1: I.save(sys.argv[1])
