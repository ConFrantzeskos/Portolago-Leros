"""Architectural sections from the fitted town. Draw occlusion contours as closed vector paths."""
from pathlib import Path
from math import sin, cos, pi, radians
import ctypes as C
import json, sys, re, subprocess
import numpy as np
import cv2
import fitz
from letters import letter

here=Path(__file__).resolve().parent
root=here.parents[3]
work=root/'work/drawE'
lib=work/'visible.dylib'
if not lib.exists() or lib.stat().st_mtime < (here/'visible.cpp').stat().st_mtime:
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(here/'visible.cpp'),'-o',str(lib)],check=True)
visible=C.CDLL(str(lib)).visible
visible.argtypes=(C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p)
visible.restype=None
cv2.setNumThreads(1)
paper='#f4f0e3'
ink='#182f37'
red='#a74428'
pale='#748486'
colors=[paper,'#fbf7e9','#e7dfc8','#d2c9af','#b2b7a8','#7d9692','#557477','#335059',ink,
        '#bd623b','#d4875a','#843b29','#d6995e','#928570','#457074','#b9cac2','#ffc655','#e8bd75','#694e40','#b59e79']
outline='#385055'
class Plate:
    def __init__(self,name,title):
        self.name=name
        self.lines=[f'<svg xmlns="http://www.w3.org/2000/svg" width="2880" height="1800" viewBox="0 0 2880 1800">',
                    f'<title>{title}</title>',f'<rect width="2880" height="1800" fill="{paper}"/>']
    def put(self,s):
        self.lines.append(s)
    def path(self,d,fill='none',stroke=ink,width=1,extra=''):
        self.put(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" fill-rule="evenodd" {extra}/>')
    def line(self,x,y,X,Y,color=ink,width=1,extra=''):
        self.path(f'M{x:.2f} {y:.2f}L{X:.2f} {Y:.2f}','none',color,width,extra)
    def dashes(self,x,y,X,Y,lengths,colour,width):
        """Draw the same broken rule in print and in SVG readers without dash arrays."""
        length=np.hypot(X-x,Y-y)
        at,i=0,0
        while at<length:
            end=min(at+lengths[i%len(lengths)],length)
            if i%2==0:
                self.line(x+(X-x)*at/length,y+(Y-y)*at/length,x+(X-x)*end/length,y+(Y-y)*end/length,colour,width)
            at,i=end,i+1
    def save(self,proof=False):
        folder=work if proof else here
        svg=folder/f'{self.name}.svg'
        svg.write_text('\n'.join(self.lines+['</svg>'])+'\n')
        doc=fitz.open(svg)
        for scale in ([1/2] if proof else [1]):
            image=doc[0].get_pixmap(matrix=fitz.Matrix(scale,scale))
            image.save(str(svg.with_suffix('.png')))
            print(svg.name,image.width,image.height,svg.stat().st_size,flush=True)


def parcel(name,origin=None):
    meta=json.loads((work/(name+'.json')).read_text())
    if origin is None:origin=np.array(next(iter(meta.values()))[2])
    with np.load(work/(name+'.npz')) as a:
        for k,(label,names,mat) in meta.items():
            M=np.linalg.inv(origin)@np.array(mat)
            v=np.einsum('ni,ji->nj',a[k+'v'],M[:3,:3])+M[:3,3]
            t=a[k+'t']
            if not len(t):continue
            yield label,v,t,a[k+'m'],names

def code(name):
    n=name.lower()
    if re.search('brick|oxblood|terracotta|brickwork|lacquer red|parapet red',n):return 9
    if re.search('shutter|green door|green sashes',n):return 14
    if re.search('glass|window|glaz',n):return 6
    if re.search('terrazzo|cement|roof|floor|base|steps|limestone|paving|stone|tile',n):return 3
    if re.search('steel|iron|bronze|clock|chrome|black|metal|dark|brass',n):return 8
    if re.search('walnut|wood|timber|seat|oak|beech|furniture|chestnut|deal|brown|cherry',n):return 18
    if re.search('honey|ochre|straw|yellow|red|carpet',n):return 12
    return 1

class Projection:
    def __init__(self,plate,frame,scale,oversample=1):
        self.sheet=plate
        self.cuts=[]
        x,y,w,h=frame
        self.offset=np.array([x+w/2,y+h/2])
        self.scale=scale
        self.K=oversample
        self.frame=frame
        self.ink=np.zeros((int(h*oversample),int(w*oversample)),np.uint8)
        self.distance=np.full(self.ink.shape,-1.e8,'f')
    def add(self,label,v,t,material,names,convert,shade=None):
        X,Y,Z,cut=convert(v)
        k=self.K
        w=self.ink.shape[1]
        h=self.ink.shape[0]
        pts=np.ascontiguousarray(np.column_stack((w/2+X*self.scale*k,h/2-Y*self.scale*k,Z,cut)),'f')
        if pts[:,3].max()<0:return
        a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]
        ns=np.cross(b-a,c-a)
        ns/=np.maximum(np.linalg.norm(ns,axis=1),1e-13)[:,None]
        palette=np.array([code(n) for n in names]+[1])
        paint=palette[material]
        # A reduced set of ink washes so adjacent triangles on a plane form a single vector.
        vlight=ns[:,0]*.57+ns[:,1]*.55+ns[:,2]*.55
        face=np.where(vlight>.46,1,np.where(vlight>.1,2,np.where(vlight>-.15,3,np.where(vlight>-.45,4,5))))
        face=np.where(ns[:,2]>.87,2,face)
        face=np.where(ns[:,2]<-.7,6,face)
        marks=np.where(paint==1,face,paint)
        marks=np.where((paint==9)&(vlight<.05),11,marks)
        marks=np.where((paint==3)&(vlight<.1),5,marks)
        marks=np.where((paint==18)&(vlight<-.2),7,marks)
        if shade:marks=shade(label,v,t,material,names,ns,marks)
        # A face seen from its reverse just behind the section is a cut through solid work.
        a,b,c=pts[t[:,0]],pts[t[:,1]],pts[t[:,2]]
        side=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
        inside=(side>0)&(np.minimum(np.minimum(a[:,3],b[:,3]),c[:,3])<1.65)
        marks=np.ascontiguousarray(np.where(inside,8,marks),'i')
        t=np.ascontiguousarray(t,'i')
        visible(len(t),pts.ctypes.data,t.ctypes.data,marks.ctypes.data,w,h,self.distance.ctypes.data,self.ink.ctypes.data)
        # Intersect every straddling triangle exactly. A straight-on plan or section
        # otherwise loses walls which are edge-on to the eye.
        active=t[(pts[t,3].min(1)<0)&(pts[t,3].max(1)>=0)]
        cut=pts[active]
        nxt=np.roll(cut,-1,axis=1)
        crosses=(cut[:,:,3]<0)!=(nxt[:,:,3]<0)
        a,b=cut[crosses],nxt[crosses]
        xy=(a[:,:2]+(b[:,:2]-a[:,:2])*(a[:,3]/(a[:,3]-b[:,3]))[:,None]).reshape(-1,2,2)
        self.cuts.append(xy)
    def trace(self,mask,area=2,tol=.65):
        contours,_=cv2.findContours(mask,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
        out=[]
        k=self.K
        for c in contours:
            if abs(cv2.contourArea(c))<area*k*k:continue
            p=cv2.approxPolyDP(c,tol*k,True).reshape(-1,2)
            if len(p)<3:continue
            out.append('M'+' '.join(f'{a},{b}' for a,b in p)+'Z')
        return ''.join(out)
    def output(self):
        k=self.K
        mask=self.ink
        a,b,w,h=cv2.boundingRect(mask)
        print('Bounds',a/k,b/k,w/k,h/k,flush=True)
        p=self.sheet
        p.put(f'<g transform="translate({self.frame[0]} {self.frame[1]}) scale({1/k})">')
        outer=self.trace(np.uint8(mask>0),3,.55)
        p.path(outer,colors[2],ink,2.8*k)
        for j,c in enumerate(colors[1:],1):
            if j==2:continue
            paths=self.trace(np.uint8(mask==j),1,.56)
            if paths:p.path(paths,c,outline,(.85 if j in (7,8,9,11,18) else .66)*k)
        p.path(outer,'none',ink,2.2*k)
        if self.cuts:
            lines=np.concatenate(self.cuts)
            select=(np.linalg.norm(lines[:,0]-lines[:,1],axis=1)>.24*k)
            select&=np.all((lines>=0)&(lines<[self.ink.shape[1],self.ink.shape[0]]),axis=(1,2))
            d=''.join(f'M{a:.1f},{b:.1f}L{c:.1f},{e:.1f}' for (a,b),(c,e) in lines[select])
            if d:p.path(d,'none',ink,k*(3 if self.scale>25 else 2.2),'stroke-linecap="round"')
        p.put('</g>')

def head(p,number,title,subtitle,size=101,place='PORTOLAGO   /   LERO'):
    p.line(164,95,2716,95,ink,2.7)
    p.line(164,105,664,105,red,5)
    letter(p,168,154,place,26,red,4.4,1.15)
    letter(p,2714,154,'TAV.   '+number,26,red,4,1.1,align=1)
    letter(p,169,255,title,size,ink,2.5,1.29,.88)
    letter(p,168,291+size,subtitle,22,ink,3.3,.94,.83)

def foot(p,left,right):
    p.line(164,1620,2716,1620,ink,2.7)
    letter(p,168,1666,left,23,ink,3.5,.91)
    letter(p,2714,1666,right,23,red,3.85,1,align=1)

def vertical(p,x,top,base,label,wall,foot=None):
    p.line(wall,top,x+25,top,pale,1.4)
    p.line(wall if foot is None else foot,base,x+25,base,pale,1.4)
    p.line(x,top-22,x,base+22,red,1.7)
    for y in [top,base]:p.line(x-12,y+12,x+12,y-12,red,3.6)
    h=(top+base)/2
    letter(p,x+28,h-14,label,28,red,2.1,1.15)

def market(proof=False):
    plate=Plate('mercato','Mercato di Portolago')
    head(plate,'I','MERCATO','SEZIONE PROSPETTICA   A - A',110)
    field=Projection(plate,(205,136,2460,1440),52,2)
    inset=Projection(plate,(974,176,650,570),12.65,3)
    def top(v):
        x,y,z=v.T
        return x+2.6,y,z,1.4-z
    def plan_color(label,v,t,m,n,ns,marks):
        return np.where(ns[:,2]>.76,1,5)
    # Project onto A-A itself. Its whole cut is now at a constant scale.
    # Retain the off-axis eye to see both the dial and the stair in depth.
    slope,intercept=.351,.32
    norm=np.hypot(1,slope)
    origin=-5.1
    def on_plane(x,y):
        return (origin-x+slope*(origin*slope+intercept-y))/norm,(y-slope*x-intercept)/norm
    eye,reach=on_plane(68*.23-4,68*.9732)
    eye_z,shift=13.5,3.05
    def where(v):
        x,y,z=v.T
        along,depth=on_plane(x,y)
        ratio=reach/(reach-depth)
        return eye+(along-eye)*ratio,(z-eye_z)*ratio+shift,reach*ratio,-depth*ratio
    for o,v,t,mats,names in parcel('market'):
        field.add(o,v,t,mats,names,where)
        inset.add(o,v,t,mats,names,top,plan_color)
    field.output()
    inset.output()
    cx,cy=1299+2.6*12.65,461-intercept*12.65
    for d in (-1,1):
        a,b=cx+d*366,cy-d*366*slope
        plate.line(a,b,a,b+43,red,3)
        plate.path(f'M{a-7} {b+30}h14l-7 16Z',red,red)
        letter(plate,a,b-35,'A',19,red,2,1.2,align=.5)
    plate.dashes(cx-366,cy+366*slope,cx+366,cy-366*slope,[33,9,5,9],red,3)
    letter(plate,1299,730,'PIANTA DEL PIANOTERRA',17,ink,3,1.1,align=.5)
    # The outboard end of the tower roof on the cutting line is the witness.
    x=-20.25862
    y=slope*x+intercept
    X=field.offset[0]+field.scale*on_plane(x,y)[0]
    Y=lambda height:field.offset[1]-field.scale*(height-eye_z+shift)
    # Start the lower witness clear of the outer arcade.
    left,_,width,_=cv2.boundingRect(field.ink)
    edge=field.frame[0]+(left+width)/field.K
    vertical(plate,2595,Y(19.80),Y(0),'19,80',X+14,edge+6)
    foot(plate,"CORTE   /   PORTICO   /   TORRE DELL'OROLOGIO",'QUOTE DEL MODELLO IN METRI')
    plate.save(proof)

def hospital(proof=False):
    p=Plate('infermeria','Infermeria autonoma della R. Marina, Gonià')
    head(p,'II','INFERMERIA','ATRIO E SCALONE   /   SEZIONE',94)
    cut_x=16.75
    scale=110
    field=Projection(p,(157,275,2520,1280),scale,2)
    def point(v):
        x,y,z=v.T
        return y+22.6+.12*(cut_x-x),z-4.69+.175*(cut_x-x),x,cut_x-x
    def shade(label,v,t,m,names,normals,marks):
        if 'East bay' in label:
            table={'Oxide red paint':9,'Ochre dado':12,'Dark stair terrazzo':7,'Cream ochre render':12,'Interior cream':2,'Cream joinery.001':1,'Tile joint':8,'Terrazzo tile':3,'Terrazzo tile laid':3,'Cream terrazzo':2,'Black terrazzo':7}
            for i,n in enumerate(names):
                if n in table:marks[m==i]=table[n]
        return marks
    glass=np.zeros(field.ink.shape,'uint8')
    shade_mask=np.zeros_like(glass)
    # Local profile of the winter sun, using the same declination as light.py.
    import math
    dec=radians(23.45)*sin(radians(360*(284+7)/365))
    lat=radians(37.13)
    alt=math.asin(sin(lat)*sin(dec)+cos(lat)*cos(dec)*cos(radians(15*(8.3-12))))
    az=math.acos((sin(dec)-sin(alt)*sin(lat))/(cos(alt)*cos(lat)))+radians(28.4)
    along=-math.tan(az)
    rise=-math.tan(alt)/cos(az)
    floor_z=.49
    def projected(v):
        X,Y,_,_=point(v)
        return np.column_stack((field.offset[0]+scale*X,field.offset[1]-scale*Y))
    def sunlight(v,t,opaque=True):
        r=v[t]
        across=(r[:,:,1].min(1)<-14)&(r[:,:,2].max(1)>.495)&(r[:,:,2].min(1)<3.53)
        if not across.any():return
        rays=v.copy()
        d=(v[:,2]-floor_z)/rise
        rays[:,0]-=along*d
        rays[:,1]+=d
        rays[:,2]=floor_z
        pts=np.rint((projected(rays)-field.frame[:2])*field.K).astype('i')
        for face in t[across]:cv2.fillConvexPoly(shade_mask if opaque else glass,pts[face],1)
    for o,v,t,m,names in parcel('hospital'):
        if 'East bay' in o:sunlight(v,t,'Glazing' not in o)
        if 'Furniture' in o and 8.7<v[:,0].mean()<18.2 and -26.9<v[:,1].mean()<-13.9:sunlight(v,t)
        if 'East bay' not in o and 'Furniture' not in o:
            if 'Forecourt' in o:continue
            # Stop at the court wall and the transverse west wall of this bay.
            sel=(v[t,0].min(1)<cut_x)&(v[t,0].max(1)>8.75)&(v[t,1].min(1)<-13.65)&(v[t,1].max(1)>-14.42)
            sel&=(v[t,1].min(1)>-27)&(v[t,1].max(1)<-13.7)
            if not sel.any():continue
            v,t,m=half(v,t[sel],m[sel],0,8.75,True)
            if not len(t):continue
        elif 'Furniture' in o and not (8.7<v[:,0].mean()<14.3 and -26.9<v[:,1].mean()<-13.9):continue
        field.add(o,v,t,m,names,point,shade)
    rows,cols=np.where((glass>0)&(shade_mask==0))
    z=4.69+(field.ink.shape[0]/2-rows)/(field.K*scale)-.175*(cut_x-field.distance[rows,cols])
    show=np.abs(z-floor_z)<.012
    field.ink[rows[show],cols[show]]=16
    print('Projected sunlight area',np.count_nonzero(show)/(scale*field.K)**2/.175)
    field.output()
    # The diagram at the left gives the true elevation. In the oblique section
    # the corresponding profile differs because the rays cross the cut.
    sun='#bb6527'
    sx,sy=258.,597.
    r=39.
    p.path(f'M{sx+r} {sy}a{r} {r} 0 1 0 -{2*r} 0a{r} {r} 0 1 0 {2*r} 0Z','#f2b751',sun,2)
    for i in range(24):
        c,s=cos(i*pi/12),sin(i*pi/12)
        p.line(sx+c*55,sy+s*55,sx+c*(81 if i%3==0 else 69),sy+s*(81 if i%3==0 else 69),sun,2)
    end=833
    level=sy+(end-sx)*math.tan(alt)
    p.line(sx,level,end+18,level,pale,1.6)
    p.line(sx+89*cos(alt),sy+89*sin(alt),end,level,sun,3)
    p.path(f'M{end-188} {level}A188 188 0 0 1 {end-188*cos(alt)} {level-188*sin(alt)}','none',sun,1.7)
    letter(p,475,level-45,f"{math.degrees(alt):.1f}°".replace('.',','),26,red,2,1.04)
    letter(p,sx,level+40,"SOLE D'INVERNO",22,ink,4,1)
    # The stair rises from F to L. Both elevations are measured on the cut.
    top=projected(np.array([[cut_x,-23,4.2]]))[0,1]
    base=projected(np.array([[cut_x,-17.2,.49]]))[0,1]
    vertical(p,2554,top,base,'3,71',2490)
    for y,a in [(top,1394),(base,2018)]:
        p.dashes(a,y,2490,y,[10,10],pale,1.5)
    foot(p,"GONIÀ   /   7 GENNAIO   /   ORE 8.18 SOLARI",'QUOTE DEL MODELLO IN METRI')
    p.save(proof)

def half(v,t,m,coord,bound,positive):
    """Clip triangles, linearly interpolating their intersections at a second plane."""
    d=(v[:,coord]-bound)*(1 if positive else -1)
    inside=d[t]>=0
    full=inside.all(1)
    mixed=np.where(inside.any(1)&~full)[0]
    extra=[]
    indexes=[]
    types=[]
    for i in mixed:
        old=t[i,-1]
        ring=[]
        for current in t[i]:
            if (d[current]<0)!=(d[old]<0):
                u=d[old]/(d[old]-d[current])
                ring.append(len(v)+len(extra))
                extra.append(v[old]+(v[current]-v[old])*u)
            if d[current]>=0:ring.append(current)
            old=current
        for k in range(2,len(ring)):
            indexes.append([ring[0],ring[k-1],ring[k]])
            types.append(m[i])
    if not extra:return v,t[full],m[full]
    return np.vstack([v,extra]),np.vstack([t[full],indexes]),np.r_[m[full],types]

def cinema(proof=False):
    p=Plate('cinema','Cinema Teatro e Albergo Roma')
    head(p,'III','CINEMA TEATRO','',94)
    letter(p,169,389,'E ALBERGO ROMA',72,ink,2.5,1.22,.88)
    letter(p,168,508,'SEZIONE A PIANI SFALSATI   B - B',22,ink,3.3,.94,.83)
    origin=np.array(next(iter(json.loads((work/'cinema.json').read_text()).values()))[2])
    axis=-7.55
    frame=(149,628,2582,890)
    scale=38.4
    inset=Projection(p,(1635,182,728,564),8.12,2)
    def where(v):
        x,y,z=v.T
        return -y-.8+.017*(x-axis),z-7+.039*(x-axis),-x,x-axis_here
    def plan(v):
        x,y,z=v.T
        return x-13.5,y+1,z,1.46-z
    def shade(label,v,t,m,names,ns,out):
        for i,n in enumerate(names):
            if 'velvet' in n or 'runner' in n:out[m==i]=11
            elif 'Seat plywood' in n:out[m==i]=9
            elif 'Screen' in n:out[m==i]=1
            elif 'Auditorium' in n:out[m==i]=5
            elif n.startswith('Ochre'):out[m==i]=12
            elif 'Room white' in n or 'Lobby cream' in n:out[m==i]=1
            elif 'Hotel white render' in n:out[m==i]=2
            elif 'Interior plaster' in n:out[m==i]=3
            elif 'Walnut' in n:out[m==i]=11
            elif 'Shutter brown' in n:out[m==i]=14
        return out
    for name in ('hotel','cinema'):
        field=Projection(p,frame,scale,3)
        for o,v,t,m,names in parcel(name,origin):
            if 'Furniture' not in o:inset.add(o,v,t,m,names,plan)
            if name=='hotel':
                # The cinema section steps across the party wall at the rear of the stage.
                for axis_here,front in [(axis,True),(35.3,False)]:
                    joint=-12.29
                    u,q,r=half(v,t,m,1,joint,front)
                    if len(q):field.add(o,u,q,r,names,where,shade)
            else:
                axis_here=axis
                field.add(o,v,t,m,names,where,shade)
        field.output()
    inset.output()
    a=1999+8.12*(axis-13.5)
    b=1999+8.12*(35.3-13.5)
    joint=464+8.12*(12.29-1)
    for x,y in [(a,156),(b,759)]:
        p.line(x,y,x+91,y,red,3.4)
        p.path(f'M{x+68} {y-8}l25 8l-25 8Z',red,red)
        letter(p,x-34,y-13,'B',26,red,2,1.3,align=.5)
    p.path(f'M{a} 156V{joint}H{b}V759','none',paper,6)
    for x,y,X,Y in [(a,156,a,joint),(a,joint,b,joint),(b,joint,b,759)]:
        p.dashes(x,y,X,Y,[29,7,5,7],red,3.8)
    def proj(y,z):return (1440+(-y-.8)*scale,1073-(z-7)*scale)
    start=proj(19.65,8.026)
    bottom=proj(-.58,1.91)
    top=proj(-.58,5.57)
    p.path('M'+' '.join(f'{a:.2f},{b:.2f}' for a,b in (start,bottom,top))+'Z','#ffe09c','#ffce6c',1.7,'fill-opacity=".57"')
    main=1501
    start=proj(30.869,0)[0]
    end=proj(-12.290,0)[0]
    p.line(start-20,main,end+20,main,red,1.6)
    for X in (start,end):
        p.line(X,1377,X,main+23,pale,1.5)
        p.line(X-12,main+12,X+12,main-12,red,3.5)
    letter(p,(start+end)/2,main-50,'43,16',29,red,2.3,1.1,align=.5)
    foot(p,'INGRESSO   /   PLATEA   /   PALCOSCENICO','QUOTE DEL MODELLO IN METRI')
    p.save(proof)

def town(proof=False):
    from shapely import Polygon, LineString, box, unary_union, Point
    import ast
    src=root/'pipeline/vision'
    sys.path.insert(0,str(src))
    import streets
    # Read only the points from the construction script. This keeps any changes
    # to a quay aligned without importing the renderer in ordinary Python.
    needed=['SHORE','NAVAL','HEAD','PIER','MOORING','JETTIES']
    plan={s.targets[0].id:ast.literal_eval(s.value) for s in ast.parse((src/'town.py').read_text()).body
          if isinstance(s,ast.Assign) and isinstance(s.targets[0],ast.Name) and s.targets[0].id in needed}
    p=Plate('portolago','Portolago. Assonometria da nord-est')
    head(p,'IV','PORTOLAGO','ASSONOMETRIA DA NORD - EST',88,'DODECANESO   /   LERO')
    angle=radians(27.5)
    k=2.62
    cx,cy=1450,943
    def screen(v):
        x,y,z=v.T
        x=x-2575
        y=y+3880
        u=(y-x)/2**.5
        ahead=(x+y)/2**.5
        return u,-ahead*sin(angle)+z*cos(angle),ahead*cos(angle)+z*sin(angle),np.ones(len(v))*2.
    def proj(x,y,z=1.6):
        u,v,_,_=screen(np.array([[x,y,z]]))
        return cx+u[0]*k,cy-v[0]*k
    def pen(points,closed=False,z=1.6):
        seq=np.asarray(points)[:,:2]
        u,v,_,_=screen(np.column_stack([seq,np.full(len(seq),z)]))
        return 'M'+' '.join(f'{x:.1f},{y:.1f}' for x,y in zip(cx+u*k,cy-v*k))+('Z' if closed else '')
    def draw(shape,fill,stroke='none',width=1.):
        if shape.is_empty:return
        rings=[]
        for a in streets.polygons(shape.simplify(.20,preserve_topology=True)):
            rings.append(pen(a.exterior.coords,True))
            rings.extend(pen(b.coords,True) for b in a.interiors)
        p.path(''.join(rings),fill,stroke,width)
    # Only parcels with a location in the built town. The two paper proposals
    # are set apart in the model, too.
    lots=sorted(['balilla','barracks','casarossa-27','church','cinema','club',
        'comandante-16','customs','gonia-26','hospital','hotel','iceworks-28',
        'market','mattantou-29','querini','regina','school','townhall','warehouse-25',
        *(f'villa-{i:02d}' for i in range(1,5)),
        *(f'palazzina-{i:02d}' for i in range(5,11)),
        *(f'workers-{i:02d}' for i in range(11,16))])
    field=Projection(p,(100,220,2700,1446),k,2 if proof else 3)
    def wash(label,v,t,m,names,ns,out):
        roof=ns[:,2]>.7
        body=np.where(ns[:,0]>.35,5,np.where(ns[:,1]>.28,2,4))
        return np.where(roof,1,np.where(np.isin(out,[8,6,9,11,14,18]),out,body))
    outlines={}
    # A single flat wash projected from the structural silhouettes on to each site.
    shadow=Projection(p,field.frame,k,1)
    def shadow_shape(v,t,base):
        x,y,z=v.T
        rise=np.maximum(z-base,0)
        q=np.column_stack((x-.91*rise,y+.35*rise,np.full(len(x),base)))
        X,Y,Z,clip=screen(q)
        h,w=shadow.ink.shape
        pts=np.ascontiguousarray(np.column_stack((w/2+X*k,h/2-Y*k,Z,clip)),'f')
        marks=np.ones(len(t),'i')
        t=np.ascontiguousarray(t,'i')
        visible(len(t),pts.ctypes.data,t.ctypes.data,marks.ctypes.data,w,h,shadow.distance.ctypes.data,shadow.ink.ctypes.data)
    for lot in lots:
        base=next(iter(json.loads((work/(lot+'.json')).read_text()).values()))[2][2][3]
        bounds=[]
        for o,v,t,m,names in parcel(lot,np.eye(4)):
            if re.search('Furniture|Hedges|Shop fittings|frutta|hour baton|bonded|yard|pavement|grille|plant|paving|fence|hinge',o,re.I):continue
            field.add(o,v,t,m,names,screen,wash)
            shadow_shape(v,t,base)
            bounds.append(v[::max(len(v)//700,1)])
        limits=np.concatenate(bounds)
        xy=limits[:,:2]
        outlines[lot]=Polygon(xy[cv2.convexHull(np.float32(xy),returnPoints=False).ravel()])
        print(lot,*(round(val) for val in proj(*limits.mean(0))),flush=True)
    # The 1.25 m construction grid precedes any of the vertices added at retaining walls.
    with np.load(work/'land.npz') as ground:
        levels=ground['points'][:625*681].reshape(625,681,3)
        tracks=ground['tracks'][:625*681].reshape(625,681)
    assert np.allclose(levels[0,0,:2],[2170,-4330])
    assert np.allclose(levels[-1,-1,:2],[3020,-3550])
    z=cv2.GaussianBlur(levels[:,:,2],(0,0),3.6)
    def traced(mask,limit=6):
        curves,_=cv2.findContours(mask.astype('uint8'),cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
        for ring in curves:
            if cv2.contourArea(ring)<limit:continue
            pts=cv2.approxPolyDP(ring,.86,True).reshape(-1,2)
            if len(pts)<3:continue
            yield pts*1.25+[2170.,-4330.]
    def ground_lines():
        # A gentle interval and an edge crop keep the border of the source mesh off the sheet.
        for level in np.arange(3.5,29,2):
            paths=[]
            for pts in traced(z>=level,100):
                q=LineString([*pts,pts[0]]).intersection(box(2172,-4328,3018,-3552))
                for line in getattr(q,'geoms',[q]):
                    if line.length>15:paths.append(pen(line.coords,False,level))
            if paths:p.path(''.join(paths),'none','#c2c2a8',1.5)
    ground_lines()
    # Coast, the paths on the quay and the slip of cement at the naval base.
    shore=LineString(plan['SHORE'])
    west=LineString(plan['NAVAL'])
    east=LineString(plan['HEAD'])
    coast=LineString(plan['NAVAL'][:-1]+plan['SHORE']+plan['HEAD'][1:])
    sea=Polygon(list(coast.coords)+[(2947,-4147),(2316,-4369),(2280,-4350)]).buffer(0)
    draw(sea,'#bfd2cc')
    for d in (5,10,16,24,34,47,64,83):
        path=coast.offset_curve(-d,join_style=1).intersection(sea)
        for q in getattr(path,'geoms',[path]):
            if not q.is_empty and hasattr(q,'coords') and q.length>1:p.path(pen(q.coords),'none','#8ca9a6',.95)
    public=shore.buffer(4.8,single_sided=True)
    naval=west.buffer(1.3,single_sided=True)
    point=east.buffer(1.3,single_sided=True)
    front=unary_union([public,naval,point])
    drive=unary_union([shore.buffer(13.8,single_sided=True),west.buffer(9.6,single_sided=True),east.buffer(9.6,single_sided=True)])
    bound=box(2170,-4330,3020,-3550)
    keep=unary_union([g for n,g in outlines.items() if n not in ('querini',)])
    net=streets.Network(bound,keep,Polygon(),front.union(sea),drive)
    old=Polygon()
    for pts in traced(tracks>.44,20):
        a=Polygon(pts).buffer(0)
        if a.area<40:continue
        old=old.symmetric_difference(a)
    # Ground still carries some of the pre-existing road bed outside the new kerbs.
    outside=old.difference(net.road.buffer(3)).difference(sea).buffer(-.64).buffer(.64)
    draw(outside,'#e3dcc6','#b0ac95',1.25)
    draw(net.walk,'#e9e0ca','#8b8c7e',1.1)
    draw(net.road,'#e1d8be','#8e968b',1.1)
    draw(front,'#faf7e8',ink,1.7)
    pier=LineString(plan['PIER']).buffer(1.75,cap_style=2)
    berth=LineString(plan['MOORING']).buffer(2.3,cap_style=2)
    draw(pier.union(berth),paper,ink,1.5)
    for x,X,y in plan['JETTIES']:
        draw(box(x,y,X,-3900).intersection(sea),paper,ink,1.55)
    p.put(f'<g transform="translate({field.frame[0]} {field.frame[1]})">')
    p.path(shadow.trace(shadow.ink,6,.75),'#bbc3b7','none')
    p.put('</g>')
    field.output()
    # Keep the names on the margins of the occupied parcels.
    def site(text,x,y,a,b,alignment=0,side=1):
        p.line(a,b,x,y+37,red,1.7)
        p.line(x,y+37,x+side*36,y+37,red,1.7)
        p.path(f'M{a-4} {b}a4 4 0 1 0 8 0a4 4 0 1 0 -8 0Z',red,red,1)
        letter(p,x,y,text,21,red,2.7,1.04,.87,alignment)
    site('BASE NAVALE',1912,345,1588,568)
    site('INFERMERIA',2364,548,2378,714)
    site('CASERMA REGINA',2275,1095,2025,1157)
    site('MERCATO',1482,988,1230,1096)
    site('CINEMA E ALBERGO',880,1376,1045,1072,1,-1)
    site('SCUOLA ELEMENTARE',467,1261,617,1155,1,-1)
    p.put('<g transform="translate(845 695) rotate(-19)">')
    letter(p,0,0,'BAIA DI PORTOLAGO',25,'#3a6265',4.6,.9,.87,.5)
    p.put('</g>')
    # North is towards the viewer's right and down the sheet in this projection.
    px,py=2444,1411
    p.put(f'<g transform="translate({px} {py}) rotate({np.degrees(np.arctan(sin(angle))):.5f})">')
    p.path('M-125 0H150','none',ink,2.4)
    p.path('M146 0L15 -23L43 0Z',red,red,1.7)
    p.path('M146 0L15 23L43 0Z',paper,red,1.7)
    p.path('M-45 0A45 45 0 1 1 45 0A45 45 0 1 1 -45 0Z','none',ink,2)
    p.put('</g>')
    letter(p,2606,1478,'N',30,red,2,1.2)
    x,y=1934,1415
    for i in range(4):
        p.path(f'M{x+i*25*k} {y}h{25*k}v10h{-25*k}Z',ink if i%2==0 else paper,ink,1.8)
    for n in [0,50,100]:
        letter(p,x+n*k,y-46,str(n),20,ink,1.7,1.1,align=.5)
    letter(p,x+124,y+47,'METRI',16,red,3.3,1.1,align=.5)
    # The walking scale in the brief spans the same horizontal distance as
    # 760 m on the metric one. Its ten divisions are approximate minutes.
    step=760*k/10
    x,y=500.,1572.
    letter(p,x-40,y-10,'SCUOLA ELEMENTARE',19,red,2.7,1.04,.87,1)
    letter(p,x+10*step+40,y-10,'INFERMERIA',19,red,2.7,1.04,.87)
    p.line(x,y,x+10*step,y,ink,2)
    for i in range(11):
        a=x+i*step
        tick=8 if i%5==0 else 4
        p.line(a,y-tick,a,y+tick,ink,2.4)
    for n in [0,5,10]:
        letter(p,x+n*step,y+15,str(n),17,ink,1.7,1.1,align=.5)
    letter(p,x+5*step,y-36,'MINUTI A PIEDI',17,red,3.3,1.1,align=.5)
    foot(p,'LERO   /   MAR EGEO','© OPENSTREETMAP CONTRIBUTORS')
    p.save(proof)

if __name__=='__main__':
    import argparse
    jobs=dict(market=market,hospital=hospital,cinema=cinema,town=town)
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('sheets',choices=list(jobs),nargs='+')
    cli.add_argument('--proof',action='store_true',help='Make half-size previews in the working area.')
    args=cli.parse_args()
    for name in args.sheets:jobs[name](args.proof)
