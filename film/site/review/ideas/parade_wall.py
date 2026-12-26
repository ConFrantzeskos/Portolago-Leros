"""Caserma Marinai, a trial bay. All dimensions, colour and bond inferred.

Coordinates in metres. First pier axis at x=0, parade ground y<0, grade z=0.
make() returns one unlinked Blender object in a list. Run as ordinary Python
to check topology and the camera. Never sets up a scene, lights or renderer.
"""
from collections import Counter
from math import hypot, isfinite
from random import Random

# barracks.VIEWS['parade'] and shoot.aim(level=True). Column,row from top left.
EYE = (55.76, 112.80, 6.92)
DX, DY = -1.66-EYE[0], 49.10-EYE[1]
R = hypot(DX, DY)
U, V = DX/R, DY/R


def camera(w, h):
    f = w*49.8/36
    return f, w/2, h/2 + f*(4.96-EYE[2])/R


def project(x, y, z, w=1100, h=618):
    f, cx, horizon = camera(w, h)
    a, b = x-EYE[0], y-EYE[1]
    depth = U*a+V*b
    if depth <= 0:
        raise ValueError("Behind camera")
    return cx+f*(V*a-U*b)/depth, horizon+f*(EYE[2]-z)/depth


def survey(col, row, top, grade, w=1100, h=618):
    """One vertical on the registered plate. Supply the foot's sheet z.
    Top must be directly above that foot. A projecting cap introduces bias.
    Returns foot x, foot y, height above grade. Never use unregistered pixels.
    """
    f, cx, horizon = camera(w, h)
    if row <= horizon or top >= row or grade >= EYE[2]:
        raise ValueError("Need a foot below the horizon and a head above its foot")
    depth = f*(EYE[2]-grade)/(row-horizon)
    across = (col-cx)*depth/f
    return EYE[0]+depth*U+across*V, EYE[1]+depth*V-across*U, (row-top)*depth/f


# Muted new brick, bedding mortar, footing, coping and paving. sRGB trials.
COLOURS = ('b36f52','b77455','aa684f','b9765a','b57459','b8a790',
           'ae9e89','d0bfaa','bfb19d')


class Wall:
    def __init__(self, bays=4, pitch=3.90, courses=27, *, detail=False,
                 seed=35, paving=False, projection=.26):
        if not (isinstance(bays,int) and 1 <= bays <= 100 and
                isinstance(courses,int) and 10 <= courses <= 60 and
                isfinite(pitch) and 2 <= pitch <= 6 and .12 <= projection <= .52):
            raise ValueError("Check the trial bay dimensions")
        self.v, self.f, self.ids = [], [], []
        # Adjust the bed module slightly to fill a surveyed bay. Stretcher
        # 250 + 10 mm. Round to whole stretchers. The first and last
        # bed each leave half a joint at the footing and coping.
        count = round(pitch/.26)
        mod = pitch/count
        half = mod   # buttress width two stretchers
        bed = .070
        toe, high = .175, .175+courses*bed
        self.ridge = high+.102
        self.length = bays*pitch+2*half
        t = .25
        rng = Random(seed)
        self.limits = []

        def bricks(a, b, front, rear, key):
            # Mortar extends into both skins. The joint stops 3 mm behind
            # the face. Far version retains all returns and shadow lines.
            if not detail:
                self.box(a,b,front,rear,toe,high,key)
                return
            self.box(a+.003,b-.003,front+.003,rear-.003,toe,high,5)
            for course in range(courses):
                z = toe+bed*course
                # Stretcher course in two leaves, then through headers with
                # a quarter-stretcher lap. Closers at the two returns.
                header = course % 2
                run = mod/2 if header else mod
                ends = [a]
                x = a + (run/2 if header else run)
                while x < b-.001:
                    ends.append(x)
                    x += run
                ends.append(b)
                for lo,hi in zip(ends,ends[1:]):
                    spans = [(front, rear)] if header else [
                        (front, (front+rear)/2-.005), ((front+rear)/2+.005, rear)]
                    for y0,y1 in spans:
                        self.box(lo+.005,hi-.005,y0+rng.uniform(-.001,.001),
                                 y1+rng.uniform(-.001,.001),z+.005,z+bed-.005,
                                 rng.choice((0,1,1,1,2,3,4)))

        # Masonry panels continue behind each projecting pier. Individual
        # projection and panel meet at a recessed filled collar joint.
        left, right = -half, bays*pitch+half
        self.box(left-.02,right+.02,-.022,t+.022,-.15,toe,6)
        bricks(left,right,0,t,1)
        for i in range(bays+1):
            c = pitch*i
            a, b = c-half, c+half
            self.box(a-.02,b+.02,-projection-.022,-.022,-.15,toe,6)
            bricks(a,b,-projection,-.005,4)
            self.box(a+.006,b-.006,-.010,.006,toe+.002,high-.002,5)
            # Keep a single ridge line. The yard face continues further
            # down over the wider cap at each pier.
            l = a-.032
            r = b+.032
            self.cap(l,r,-projection-.032,t,high)
            if i < bays:
                span = pitch-2*(half+.032)
                n = max(1,round(span/.82))
                for k in range(n):
                    x = r + k*span/n
                    self.cap(x+.002,x+span/n-.002,-.032,t,high)
                    # Fine filled joint, just shy of the two faces.
                    for s in ([x,x+span/n] if k == n-1 else [x]):
                        self.box(s-.002,s+.002,-.025,t+.025,high,high+.075,5)
        if paving:
            # A separate transverse run across the yard. Its position and
            # material need independent control points.
            for i in range(round(self.length/.60)):
                a=left+i*.60
                self.prism(a+.002,a+.598,[(-1.8,-.11),(-1.2,-.11),
                             (-1.2,.012),(-1.8,.006)],8)

    def cap(self, a, b, face, t, z):
        self.prism(a,b,[(face,z),(t+.032,z),(t+.032,z+.084),
                        (t/2,z+.102),(face,z+.102-(t/2-face)*.115)],7)

    def box(self, a,b, p,q, u,v, kind):
        if not (a<b and p<q and u<v):
            raise ValueError("Collapsed masonry")
        self.prism(a,b,[(p,u),(q,u),(q,v),(p,v)],kind)

    def prism(self, a,b, profile, kind):
        n, first = len(profile), len(self.v)
        self.v.extend((x,y,z) for x in (a,b) for y,z in profile)
        end = list(range(first,first+n))
        self.f.extend([end[::-1],[j+n for j in end]])
        self.f.extend((i,j,j+n,i+n) for i,j in zip(end,end[1:]+end[:1]))
        self.ids.extend([kind]*(2+n))
        self.limits.append((first,n))


def make(**settings):
    import bpy
    part = Wall(**settings)
    m = bpy.data.meshes.new("Caserma Marinai • trial perimeter")
    m.from_pydata(part.v,[],part.f)
    for k, rgb in enumerate(COLOURS):
        mat = bpy.data.materials.new("Parade • "+rgb)
        rgba = tuple((int(rgb[i:i+2],16)/255*.9478673+.0521327)**2.4
                     for i in (0,2,4))+(1.,)
        mat.diffuse_color = rgba
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs['Base Color'].default_value = rgba
        bsdf.inputs['Roughness'].default_value = .76 if k==7 else .88
        m.materials.append(mat)
    m.polygons.foreach_set('material_index',part.ids)
    m.update()
    o = bpy.data.objects.new(m.name,m)
    o['study'] = 'Trial dimensions and finish. Register with the print first.'
    return [o]


if __name__ == '__main__':
    for pt in [(-30.625,15.07,12.55),(-48,33,2.167),(-58,46,2.167)]:
        x,y,z=pt
        col,row=project(x,y,-.11)
        _,top=project(*pt)
        result=survey(col,row,top,-.11)
        assert max(abs(a-b) for a,b in zip(result,(x,y,z+.11))) < 1e-9
        print('test point',pt,'foot and head',*(round(q,2) for q in (col,row,top)))
    for detail in (False, True):
        part=Wall(detail=detail,paving=True)
        assert len(part.f)==len(part.ids) and max(part.ids)<len(COLOURS)
        edges=Counter((i,j) for face in part.f for i,j in zip(face,face[1:]+face[:1]))
        assert all(m==1 and edges[j,i]==1 for (i,j),m in edges.items())
        for start,n in part.limits:
            poly=part.v[start:start+n]
            assert part.v[start+n][0]>poly[0][0]
            assert sum(a[1]*b[2]-b[1]*a[2] for a,b in zip(poly,poly[1:]+poly[:1]))>0
        assert abs(max(p[2] for p in part.v)-part.ridge)<1e-8
        print('close' if detail else 'far',len(part.f),'faces',part.ridge,'m')
