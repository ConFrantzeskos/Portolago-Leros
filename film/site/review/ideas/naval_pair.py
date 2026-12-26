"""Base perspective, p. 230, buildings 9 (left) and 7 (right). Exterior studies in metres.

Each number in FRONT gives a run of windows. The widths follow the drawn groups.
The right end and upper floor are the clearest evidence. Trees partly hide
the lower openings. Depth, floors, eaves, joinery, material, roof covering, rear
and partitions are choices for this study. Neither block is registered in town.
"""
from shapely.geometry import box

from naval import _light, _door

FRONT = {9: (1,2,1,2,2,2,1,2,1), 7: (2,2,1,1,1,1,1,2,2)}
NAMES = {7: "Alloggi Sottufficiali scapoli", 9: "Magazzini Base Navale"}
WIDTH, DEPTH = 30.60, 10.8
FLOOR, UPPER, EAVES = .34, 4.51, 8.62
GATE = {7: 1.60, 9: 2.18}


def bays(number):
    # Extra width for the doublets. One pier separates each pair of lights.
    lengths = [3.9 if count==2 else 2.9 for count in FRONT[number]]
    factor = WIDTH / sum(lengths)
    s = 0.
    for i,(length,count) in enumerate(zip(lengths, FRONT[number])):
        mid = s + .5*length*factor
        yield i, mid, (mid,) if count==1 else (mid-.656,mid+.656)
        s += length*factor


def form(o, number):
    from kit import Path, steps
    from gonia import course, hip, rooms
    a = WIDTH/2
    path = Path.poly([(-a,0),(a,0),(a,DEPTH),(-a,DEPTH)], closed=True)
    openings = []
    gate = GATE[number]
    for i,mid,centres in bays(number):
        for floor in (FLOOR,UPPER):
            for s in centres:
                if i != 4 or floor != FLOOR:
                    _light(o,path,openings,s,floor+.94,.94,2.03)
                rear = path.at[2] + WIDTH - s
                _light(o,path,openings,rear,floor+1.06,.94,1.91)
        if i == 4:
            _door(o,path,openings,mid,FLOOR,gate,2.97,glazed=number==7)
            steps(o.plinth,-gate/2-.28,0,gate/2+.28,0,'y0',FLOOR/2,.34,2,'stone')
            o.trims.block(path,mid-gate/2-.15,mid+gate/2+.15,FLOOR+2.97,FLOOR+3.13,.12,-.04,'trim')
    for start in (path.at[1],path.at[3]):
        for floor in (FLOOR,UPPER):
            for s in (2.60,DEPTH-2.60):
                _light(o,path,openings,start+s,floor+.94,1.05,2.03)
    o.walls.wall(path,.44,-.14,EAVES,openings,'wall','inside','trim')
    for s,t in ((0,a-gate/2),(a+gate/2,path.length)):
        o.plinth.block(path,s,t,-.18,.78,.05,-.03,'base')
    course(o,path,UPPER-.25,.124,.18,'trim')
    course(o,path,EAVES-.29,.22,.24,'trim')
    # Short returns give the casements a dark room behind them.
    cross = [((x,.43),(x,3.55)) for x in (-8.05,-1.75,1.75,8.05)]
    rooms(o,box(-a+.12,.12,a-.12,DEPTH-.12),[(FLOOR,UPPER-.24),(UPPER,EAVES-.18)],cross)
    hip(o,-a,0,a,DEPTH,EAVES-.10,rise=.29,over=.55,seed=number)
    return path, openings


def build(number):
    import gonia
    o = gonia.begin('Base • ' + NAMES[number])
    form(o,number)
    return gonia.end(o)
