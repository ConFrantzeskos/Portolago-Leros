"""Repeat O0693 on the approach. Check the post centres independently of the outer lip.
Pass the same output folder as bend_29.py. No presumed spacing or radius of posts.
"""
from pathlib import Path
import csv
import sys
from itertools import product
import numpy as np
from shapely.geometry import LineString, Point
from bend_29 import START, canon, edges, rays, read, save


def run(folder):
    with (folder/'bend-cameras-29.csv').open() as fp:
        row = next(r for r in csv.DictReader(fp) if r['trial'] == 'near')
    c = {k: float(row[k]) for k in START}
    c['centre'] = [float(row[k]) for k in ('cx', 'cy')]
    wall = LineString(canon.line(canon.layer('edge')['lines']['town_wall']))
    lines = [*edges(c), *edges(c, posts=True)]
    rows = []
    for r in read('posts'):
        if r['type'] != 'bollard' or not r['base_x'] or not r['toe_x']:
            continue
        pixel = np.array([r['base_x'], r['base_y']], float)
        corners = pixel + float(r['base_error_px'])*np.array(list(product((-1, 1), repeat=2)))
        pts = rays(c, np.vstack([pixel, corners]), .80).coords
        s = wall.project(Point(pts[0]))
        q = np.array(wall.interpolate(s).coords[0])
        n = (np.array(wall.interpolate(s+.1).coords[0])-q)[::-1]*[1, -1]
        n /= np.linalg.norm(n)
        cut = LineString([q-15*n, q+15*n])
        def offset(line):
            p = cut.intersection(line)
            if p.is_empty or p.geom_type != 'Point':
                return np.nan
            return (np.array(p.coords[0])-q)@n
        a, k, b, j = map(offset, lines)
        displacements = (np.array(pts)-q)@n
        d = displacements[0]
        rows.append(dict(post=r['id'], station=s, east=pts[0][0], north=pts[0][1],
                         out=d, pick_range=max(abs(displacements[1:]-d)),
                         to_lip1=a-d, to_lip2=b-d, to_kerb1=d-k, to_kerb2=d-j))
    save(folder/'approach-posts-29.csv', rows)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
