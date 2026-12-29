"""Check E120 against the actual arcs and both older surface traces.
From repository root with Python, supply one output directory. No photographs.
Positive normal is seaward. Height trials hold each reported camera still.
"""
import csv
import importlib.util
import sys
from pathlib import Path
import numpy as np
import bend_29 as bend
from shapely.geometry import LineString, Point

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
spec = importlib.util.spec_from_file_location("check", here / "wall-check.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
# E120, Tables 2 and 3. Decimal grid readings as published at z=0.80 m.
cameras = {
    "E0051": ((2963.93, -4047.03, 11.55), [
        (2866.17, -3975.46), (2875.46, -3980.18), (2884.82, -3985.34),
        (2893.56, -3990.72), (2901.73, -3997.33), (2909.22, -4005.13),
        (2915.19, -4013.31), (2919.25, -4019.74)]),
    "E0050": ((2936.57, -4018.80, 3.96), [
        (2870.94, -3978.08), (2883.85, -3985.13), (2894.68, -3992.28),
        (2902.37, -3998.16), (2907.67, -4002.73), (2911.36, -4007.07),
        (2913.61, -4011.28)])}


def nearest(wall, xy):
    p = Point(xy)
    s = wall.project(p)
    a = np.array(wall.interpolate(s-.03).coords[0])
    b = np.array(wall.interpolate(s+.03).coords[0])
    q = np.array(wall.interpolate(s).coords[0])
    n = (b-a)[::-1]*np.array([1, -1])/np.linalg.norm(b-a)
    return s, *q, n @ (xy-q)


def run(folder):
    wall = LineString(old.canon.line(old.canon.layer("edge")["lines"]["town_wall"]))
    assert abs(nearest(wall, (2901.73, -3997.33))[-1]+1.19) < .05
    folder.mkdir(exist_ok=True, parents=True)
    # Use the published camera, without the photograph, to check column assignments.
    lenses = {"E0050": (1989, 971, 305.44, 2.62, -.46, 2114.7),
              "E0051": (1998, 1466, 316.59, 3.07, -.64, 2544.2)}
    with (folder/"bend-cameras-29.csv").open() as f:
        c = next(r for r in csv.DictReader(f) if r["trial"] == "near")
    photo = {k: float(c[k]) for k in bend.START}
    photo["centre"] = [float(c[k]) for k in ("cx", "cy")]
    outer, kerb = bend.edges(photo)
    comparison = []
    with (folder / "seawall-rays-29.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("camera E N along_wall wall_E wall_N miss_z080 miss_z060 miss_z100 tree".split())
        for cam, ((e, n, h), points) in cameras.items():
            eye = np.array([e, n])
            width, height, az, down, roll, focal = lenses[cam]
            lens = dict(east=e, north=n, height=h, azimuth=az, down=down, roll=roll,
                        focal=focal, centre=[(width-1)/2, (height-1)/2])
            for i, xy in enumerate(points):
                cast = lambda z: eye+(np.array(xy)-eye)*(h-z)/(h-.8)
                assert np.linalg.norm(cast(.8)-xy) < 1e-6
                vals = [*nearest(wall, xy), *[nearest(wall, cast(z))[-1] for z in (.6, 1.)]]
                w.writerow([cam, *xy, *np.round(vals, 3), int(cam == "E0051" and i == 7)])
                u, v = bend.bench.seen(lens, [[*xy, .8]])[0]
                assert 0 <= u < width and 0 <= v < height
                s, we, wn, miss = vals[:4]
                q = np.array([we, wn])
                normal = (np.array(xy) - q) / miss
                cut = LineString([q-15*normal, q+15*normal])
                def offset(line):
                    hit = cut.intersection(line)
                    if hit.is_empty or hit.geom_type != "Point":
                        return np.nan
                    return normal @ (np.array(hit.coords[0])-q)
                a, k = offset(outer), offset(kerb)
                comparison.append(dict(camera=cam, x=u, y=v, s=s, wall_E=we, wall_N=wn,
                                       E120_out=miss, O0693_out=a, gap=a-miss,
                                       O0693_width=a-k, if_only_wall_moves=miss-k))
    bend.save(folder / "seawall-comparison-29.csv", comparison)
    x, _, n, _, table = old.data()
    mask = np.array([row["object"] == "Main sweep" for row in table])
    a = old.sections(np.array(wall.coords), x, n, mask)
    b = old.sections(old.quay21.trace()[1]+old.SHIFT, x, n, mask)
    with (folder / "seawall-stations-29.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("trace_s trace_E trace_N along_wall wall_E wall_N A24 A21_shifted edge".split())
        for i in np.where(mask & np.isfinite(a+b))[0]:
            q = x[i]+a[i]*n[i]
            assert wall.distance(Point(q)) < .001
            w.writerow([5*i, *x[i], *np.round([wall.project(Point(q)), *q, -a[i], b[i]-a[i]], 3), table[i]["margin"]])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
