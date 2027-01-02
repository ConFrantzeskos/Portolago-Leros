"""Hotel and cinema, construction checks on the 15abfc9 sources. Standalone Blender Python, no rendering."""
import sys
from collections import defaultdict
from itertools import combinations
from math import dist
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "pipeline" / "vision"))
import bpy
import numpy as np
from shapely.geometry import Point, box
import canon
import cinema as c
import hotel as h
import survey as s
from kit import Path as Run


class Capture:
    """Collect geometry sent to the kit before bevels. Ignore decoration."""
    def __init__(self):
        self.slabs = defaultdict(list)
        self.cubes = []

    def slab(self, outline, z0, z1, material, *args, **kwargs):
        self.slabs[material, z0, z1].append(outline)

    def cube(self, *args):
        self.cubes.append(args)

    def __getattr__(self, _):
        return lambda *args, **kwargs: None


def join():
    # Both inputs are on the first drawings. Use each survey just once.
    def hotel_frame(x, y):
        q = canon.on_grid("cinema", [s.cinema(x, y, 0)[:2]])
        return canon.on_sheet("hotel", q)[0]

    side, face = s.hotel(h.PARTY, h.SEA, 0)[:2]
    print("Hotel wall, front", side, face)
    for y in [c.YN, -0.40, 0, 4.80]:
        xh, yh = hotel_frame(c.X1, y)
        print("Cinema side y, hotel x y, penetration", y, xh, yh, xh-side)
    lo, hi = [hotel_frame(x, c.PARTY+0.004) for x in (c.X1, c.PX)]
    print("Arcade to front in plan",lo[1]-face,hi[1]-face)
    for x in [h.PARTY+.12, (h.PARTY+.12+4.16)/2, 4.16]:
        t = (s.hotel(x, h.SEA, 0)[0]-lo[0]) / (hi[0]-lo[0])
        print("Opening x, gap", x, lo[1]+t*(hi[1]-lo[1])-face)
    print("Floors", canon.place("hotel")["level"]+s.hotel(0,0,h.G)[2],
          canon.place("cinema")["level"]+s.cinema(0,0,.034)[2])


def hotel():
    p = Run.poly([(h.W,h.S),(h.E,h.S),(h.E,h.N),(h.W,h.N)], closed=True)
    for name, centre in (("sea", h.W-40.16), ("west", 25.5+2.15-h.N)):
        b = Capture()
        h.portal(b, p, centre)
        overlap = []
        for (mat, low, high), slabs in b.slabs.items():
            for a, other in combinations(slabs, 2):
                area = a.intersection(other).area
                if area > 1e-7:
                    overlap.append((area, low, high))
        print(name, "pairs, largest area and heights, volume", len(overlap), max(overlap,default=None),
              sum(a*(hi-lo) for a,lo,hi in overlap))
        print(name, "throat", dist(*[s.hotel(*p.map(centre+d,2,0)) for d in (-1.90,1.90)]))
    b = Capture()
    h.stair(b,b)
    steps = [h.F0] + sorted(z for mat, _, z in b.slabs if mat=="marble" and z<h.F1) + [h.F1]
    assert len(steps)==29 and np.allclose(np.diff(steps),(h.F1-h.F0)/28)
    print("Corrected rises", np.round(np.diff([s.hotel(0,0,z)[2] for z in steps]),5))
    core = h.plan()[1].buffer(-.30, join_style=2)
    opening = box(42.33,4.33,43.27,5.27)
    print("Light blocked on sheet",core.intersection(opening).area, "of",opening.area)
    for x,y,z,r in [(h.BLOCK,-13.83,2.79,.50), (h.E,2.08,12.74,.38)]:
        print("Ellipse diameters", dist(s.hotel(x,y-r,z),s.hotel(x,y+r,z)),
              dist(s.hotel(x,y,z-r),s.hotel(x,y,z+r)))
    for x,y,yy in [(25,-7.52,-7.62), (29,-18,-17.88)]:
        print("Roof short before trim",x,dist(s.hotel(x,y,5),s.hotel(x,yy,5)))
    print("Bedroom partition projection",s.hotel(h.PARTY,-2.6,6)[0]-s.hotel(.50,-2.6,6)[0])


def cinema():
    z = lambda level: s.cinema(c.CX,c.REAR,level)[2]
    print("Balcony step, headroom",z(c.TOPROW)-z(c.UP),z(c.BOOTH-.12)-z(c.TOPROW))
    a,b = c.EXITS
    width = (a-b-4*.40)/5
    for k in range(5):
        outside = a-width/2-k*(width+.40)
        inside = a+(b-a)*(k+.5)/5
        outer = [s.cinema(c.X0,outside+q*width/2,0)[1] for q in (-1,1)]
        inner = [s.cinema(c.X0+c.T,inside+q*1.08,0)[1] for q in (-1,1)]
        print("Street door",k+1,"outer minus inner",np.round(np.subtract(outer,inner),5))
    b = Capture()
    c.stage(b,b,b)
    wall, = [q for q in b.cubes if q[-1]=="night" and abs(q[0]-c.X0-c.T)<1e-6 and abs(q[3]-q[0])<.035]
    for back, high in c.ROUND:
        pts=[(c.CY-(u-c.east(c.CY)),v) for u,v in c.porthole(back,high,.7)]
        print("Porthole",high,"inside lining", all(wall[1]<y<wall[4] and wall[2]<t<wall[5] for y,t in pts))
    print("End width",dist(s.cinema(c.X0,c.YN,0),s.cinema(c.X1,c.YN,0)))
    print("Drum diameter",dist(s.cinema(c.X0,c.CY,0),s.cinema(c.X1,c.CY,0)))
    for back in (7.62, 32.13, 40.09):
        print("Station and depths at street and party",back, [s.FRONT-s.cinema(x,c.deep(back),0)[1] for x in (c.X0,c.X1)])


if __name__=="__main__":
    join()
    hotel()
    cinema()
