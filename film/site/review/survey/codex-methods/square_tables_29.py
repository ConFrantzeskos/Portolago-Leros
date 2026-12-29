"""Read the saved ray logs and the unmarked square print. From the root,
pass the folder containing sight, repeat, shops, down, edges, foot and foyer
CSVs and the drape_29.py directory with shapes.tsv and footpath.npy.
"""
import csv
from pathlib import Path
import sys
import numpy as np
import shapely as sh

sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import bench
import canon

out = Path(sys.argv[1])
survey = Path(__file__).resolve().parents[1]


def read(p):
    with p.open(newline="") as f:
        return list(csv.DictReader(f))


def write(name, keys, rows):
    with (out / (name+"-29.csv")).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(keys.split())
        for r in rows:
            assert len(keys.split()) == len(r)
            w.writerow(r)


def first(g, prefixes, low=0):
    return next(r for r in g if float(r["y"])>low and r["material"].startswith(prefixes))


def station(g, y):
    return next(r for r in g if float(r["y"]) == y)


def compare():
    repeat = read(out/"repeat.csv")
    raw = read(out/"sight.csv")
    assert len(raw)==53340 and len(repeat)==24752
    native = {}
    for r in repeat:
        if r["reading"] == "native":
            native.setdefault(float(r["x"]), []).append(r)
    seen = read(survey/"square-plain-29.csv")
    a = np.array(bench.picture(bench.camera("square")).convert("L"))
    # Take the light-to-dark transition above the middle and dark-to-light
    # below. A palm covers part of the top. No recovery of hidden values.
    bays = []
    for x in (50,105,167,197,228,270,287,349):
        g = native[x]
        head = [r for r in g if 289 <= float(r["y"]) < 307]
        d = np.array([np.hypot(float(r["E"])-2799.562, float(r["N"])+3949.3801) for r in head])
        h = float(head[np.where(np.diff(d)>.25)[0][0]+1]["y"])-.125
        tile = float(first(g, ("Portico field", "Rose band", "White band"), 325)["y"])-.125
        walk = float(first(g, ("Kerb cement", "Footpath cement"), 325)["y"])-.125
        v = np.median(a[:,x-1:x+2],axis=1)
        for limit in (110,150,190):
            top = np.where(v[284:312]>limit)[0]
            t = float(top[-1])+284.5 if len(top) else None
            bottom = np.where(v[329:348]>limit)[0]
            b = float(bottom[0])+328.5 if len(bottom) else None
            bays.append([x,limit,t,h,h-t if t else "",b,tile,tile-b if b else "",walk])
    write("square-bays","x cutoff read_head model_recess diff_head read_bottom model_tile diff_bottom model_walk_or_kerb",bays)

    marks = []
    for x,y in [(50,1376),(300,1372),(585,1378),(710,1380),(820,1382),(1365,1388),
                (2400,1495),(3050,1538),(3200,1540),(5920,3975),(6560,3945),(7100,3925),(7660,3905)]:
        g = [r for r in repeat if r["reading"]=="E119" and int(r["column"])==x]
        j = g.index(first(g, ("Footpath cement","Kerb cement"), 325))
        r = g[j-1]
        m = (float(r["y"])+.125+.5)*4-.5
        marks.append([g[0]["camera"], x, y, m, m-y, (m-y)/4, r["object"], r["material"],g[j]["material"]])
    write("square-repeat","print x4 read_y4 walk_y4 diff4 diff_native preceding_object preceding_material into",marks)

    checks = []
    for r in seen:
        if r["reading"] == "occluded" or not r["x_px"]:
            continue
        x, y = float(r["x_px"]), float(r["y_px"])
        g = native.get(x) or [q for q in raw if q["scan"]=="v" and float(q["x"])==x]
        assert g, x
        where = station(g,y)
        edge = first(g, ("Footpath cement","Kerb cement"),325)
        m = float(edge["y"])-.125
        # Test a rigid vertical change to the same building point, with
        # the camera held fixed. No change to the neighbouring road.
        prev = g[g.index(edge)-1]
        xyz = np.array([float(prev[k]) for k in ["E","N","z"]])
        uv = bench.seen(bench.camera("square"), [xyz, xyz-[0.,0.,.12]])
        scale = (uv[1,1]-uv[0,1])/.12
        steps = ""
        if r["reading"]=="landing":
            steps = float(first(g, "Step marble",345)["y"])-.125
        checks.append([x,y,r["reading"],r["dy_px"],where["object"],where["material"],m,m-y,round(scale,2),steps])
    write("square-hits","x read_y feature margin object_at_read material_at_read first_walk_or_kerb difference px_per_m pier_to_marble",checks)


def levels():
    lines = read(out/"down.csv")+read(out/"foyer.csv")
    index = {(r["house"], float(r["u"]), float(r["v"])): r for r in lines}
    result = []
    def add(k, tag, a, b):
        assert b["material"] == "Footpath cement"
        assert "floor" in a["material"].lower() or "tile" in a["material"].lower() or a["material"] in ("Step marble", "Portico field")
        result.append([k,tag,a["E"],a["N"],a["material"],a["z"],b["E"],b["N"],b["z"],round(1000*(float(a["z"])-float(b["z"])),2)])
    for x in (10,32):
        add("hotel",x,index["hotel",x,-9],index["hotel",x,-4.2])
    for y in (-1,10,18.85):
        add("cinema","side "+str(y),index["cinema",3.6,y],index["cinema",3.72,y])
    stairs = []
    for x,y in [(-6.4,30.56),(-7.88,30.68),(-9.4,30.55)]:
        b = index["cinema",x,y]
        add("cinema","foyer "+str(x),index["cinema",x,28],b)
        walk = float(b["z"])
        # Sample the same flight at 1 cm including the inner nosings.
        profile = [float(index["cinema",x,round(v/100,2)]["z"]) for v in range(3040,2799,-1)]
        rising = [profile[0]]
        for q in profile[1:]:
            if q>rising[-1]+.06:
                rising.append(q)
        assert len(rising)==5 and abs(rising[-1]-float(index["cinema",x,28]["z"]))<.002
        # Use the flat tread away from its bevel.
        plateau = [max(z for z in profile if abs(z-t)<.02) for t in rising]
        stairs.append([x,walk,*plateau,*np.round(np.diff([walk,*plateau])*1000,2)])
    write("square-stairs","u walk tread_1 tread_2 tread_3 tread_4 landing r1_mm r2_mm r3_mm r4_mm r5_mm",stairs)
    for x in (24.96,29.7,34.495):
        add("townhall",x,index["townhall",x,21.25],index["townhall",x,19.64])
    for tag,a,b in [("loggia",(5.735,1),(5.735,-.01)),("sea",(12.05,1),(12.05,-.36)),("avenue",(1,10.24),(-.37,10.24))]:
        add("customs",tag,index[("customs",*a)],index[("customs",*b)])
    shops = read(out/"shops.csv")
    for e in read(out/"edges.csv"):
        if e["site"]!="querini":
            continue
        floor = [r for r in shops if r["pair"]==e["line"] and float(r["d"])>=2.15]
        assert len(floor)>=14 and all("floor" in r["material"] for r in floor)
        assert np.ptp([float(r["z"]) for r in floor])<.001
        add("querini",e["line"],floor[0],dict(E=e["walk_E"],N=e["walk_N"],z=e["walk_z"],material="Footpath cement"))
    write("five-floors","house line E N material z walk_E walk_N walk_z rise_mm",result)


def seam(home):
    # Compare the single anomalous station with the cut shapes AND the mesh.
    t = np.load(home/"footpath.npy")
    p = sh.Point(canon.on_grid("cinema",[(-7.88,30.69)])[0])
    box = p.buffer(.05)
    mask = np.all(t.min(axis=1)<np.array(p.coords[0])+.1,axis=1) & np.all(t.max(axis=1)>np.array(p.coords[0])-.1,axis=1)
    actual = sh.union_all(sh.polygons(t[mask]))
    with (home/"shapes.tsv").open() as f:
        raw = (sh.from_wkb(line.strip().split("\t")[-1]) for line in f if line.startswith("footpath\t"))
        plan = sh.union_all([q for q in raw if q.intersects(box)])
    holes = [r for r in read(out/"foot.csv") if r["material"]=="Town ground"]
    assert all(not plan.contains(sh.Point(canon.on_grid("cinema",[(float(r["u"]),float(r["v"]))])[0])) for r in holes)
    print(len(holes), "earth rays, equivalent width across the 100 mm circle, plan and stored geometry (mm)",
          [round(box.difference(q).area*10000,4) for q in (plan, actual)])


compare()
levels()
seam(Path(sys.argv[2]))
