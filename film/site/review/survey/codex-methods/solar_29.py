"""Compare light.sun_at with USNO's approximate Sun at the same apparent solar hour.
From the repository root, run python3 -B .../solar_29.py > solar.csv.
https://aa.usno.navy.mil/faq/sun_approx
No clock-zone assumptions, atmospheric refraction or horizon. Angles in degrees.
"""
import ast
import csv
from datetime import date
import math
from pathlib import Path
import sys

sys.path.insert(0, "pipeline/atlas")
from grid import utm


def model():
    # Read just the mathematical function and latitude without importing Blender.
    filename = "pipeline/vision/light.py"
    tree = ast.parse(Path(filename).read_text())
    lat = next(node for node in tree.body if isinstance(node, ast.Assign) and
               any(isinstance(x, ast.Name) and x.id == "LAT" for x in node.targets))
    fun = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "sun_at")
    scope = {**vars(math), "date": date}
    exec(compile(ast.Module(body=[lat, fun], type_ignores=[]), filename, "exec"), scope)
    return scope["sun_at"]


def site(east=2740, north=-3840):
    lon, lat = 27.0, 37.0
    for _ in range(6):
        x, y = utm(lon, lat)
        lon += (east - x) / 89000.0
        lat += (north - y) / 111000.0
    assert math.dist(utm(lon, lat), (east, north)) < .01
    return lon, lat


def reference(day, hour, longitude, latitude):
    r, deg = math.radians, math.degrees
    # Iterate the equation of time to find the instant of the given solar hour.
    offset = (date.fromisoformat(day) - date(2000, 1, 1)).days
    eq = 0.0
    for _ in range(4):
        utc = hour - longitude / 15 - eq
        d = offset + (utc - 12) / 24
        anomaly = r(357.529 + .98560028 * d)
        mean = (280.459 + .98564736 * d) % 360
        sun = r(mean + 1.915 * math.sin(anomaly) + .020 * math.sin(2 * anomaly))
        tilt = r(23.439 - .00000036 * d)
        ra = deg(math.atan2(math.cos(tilt) * math.sin(sun), math.cos(sun)))
        eq = ((mean - ra + 180) % 360 - 180) / 15
    decl = math.asin(math.sin(tilt) * math.sin(sun))
    phi, h = r(latitude), r((hour - 12) * 15)
    east = -math.cos(decl) * math.sin(h)
    north = math.cos(phi)*math.sin(decl) - math.sin(phi)*math.cos(decl)*math.cos(h)
    up = math.sin(phi)*math.sin(decl) + math.cos(phi)*math.cos(decl)*math.cos(h)
    return utc, deg(math.asin(up)), deg(math.atan2(east, north)) % 360


def shadow(up, az, height=5):
    length = height / math.tan(math.radians(up))
    return -length * math.sin(math.radians(az)), -length * math.cos(math.radians(az))


if __name__ == "__main__":
    sun_at, where = model(), site()
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["day", "solar_hour", "UT_hour", "model_alt", "model_az", "ref_alt", "ref_az",
                "ref_shadow_e_m", "ref_shadow_n_m", "tip_difference_m"])
    for day in ("1938-03-21", "1938-04-21", "1938-06-21", "1938-08-15", "1939-03-28", "1943-09-26"):
        for hour in (8, 10, 12, 15, 17):
            old = sun_at(day, hour)
            utc, up, az = reference(day, hour, *where)
            assert min(up, old[0]) > 0
            tip = shadow(up, az)
            w.writerow([day, hour, *[round(a, 5) for a in (utc, *old, up, az, *tip, math.dist(tip, shadow(*old)))]])
