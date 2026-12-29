"""San Francesco. Run in the project root with O0616, X0016 and a work directory.
Check identity on two original files, excluding the church when registering them.
The angle test uses a proposed viewpoint, independently of the two registered camera tests.
"""
from pathlib import Path
import csv
import hashlib
import sys

import cv2 as cv
import numpy as np

sys.path.insert(0, 'pipeline/vision')
import bench
import canon


def original(file, digest):
    path = Path(file)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    return cv.imread(str(path), cv.IMREAD_GRAYSCALE)


def pair(hill, card, folder):
    cv.setNumThreads(1)
    cv.setRNGSeed(42)
    a = original(card, '5b31b117b0813282256ae08485c198d80a5d45804ebbc3cfd3434259efb21522')
    b = original(hill, 'cae62ec369e848da0a5f336435a4ca87e59e9a8640d21d8194b9651fe4dfc120')
    sift = cv.SIFT_create(contrastThreshold=.015)
    p, f = sift.detectAndCompute(a, None)
    q, g = sift.detectAndCompute(b, None)

    def nearest(x, y):
        return {(m.queryIdx, m.trainIdx) for m, n in cv.BFMatcher().knnMatch(x, y, k=2) if m.distance < .79*n.distance}

    good = sorted(nearest(f, g) & {(j, i) for i, j in nearest(g, f)})
    u = np.array([p[i].pt for i, j in good])
    v = np.array([q[j].pt for i, j in good])
    fit = (u[:, 0] < 620) | (u[:, 0] > 1260) | (u[:, 1] < 175) | (u[:, 1] > 520)
    m, use = cv.estimateAffine2D(u[fit], v[fit], method=cv.RANSAC, ransacReprojThreshold=3.)
    pred = u[:, :1]*m[:, 0]+u[:, 1:]*m[:, 1]+m[:, 2]
    delta = np.linalg.norm(pred-v, axis=1)
    test = delta[~fit]
    assert np.isfinite(delta).all() and np.median(test) < 3
    print(cv.__version__, 'matches', len(u), 'outside', fit.sum(), 'fit', use.sum(), 'held region', len(test),
          'under 3 px', sum(test < 3), 'median', np.median(test))
    print('X0016 to O0616', m)
    with (folder/'pair.csv').open('w') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow('sample card_x card_y hill_x hill_y error_px'.split())
        for i in range(len(u)):
            out.writerow(['outside' if fit[i] else 'unused', *np.round([*u[i], *v[i], delta[i]], 3)])


def angles():
    shapes = canon.outlines()
    cases = [(x, y) for x in range(2980, 3061, 5) for y in range(-3890, -3809, 5)]
    starts = np.asarray(cases)
    bands = {}
    for name in ['church', 'school', 'regina', 'hospital']:
        points = np.array(shapes[name].convex_hull.exterior.coords)
        e, n = np.moveaxis(points[None, :, :]-starts[:, None, :], -1, 0)
        a = np.degrees(np.arctan2(e, n)) % 360
        lo, hi = a.min(axis=1), a.max(axis=1)
        bands[name] = lo, hi
        k = cases.index((3020, -3850))
        print(name, 'nominal', round(lo[k], 2), round(hi[k], 2))
    print(len(cases), 'stations, least school to church gap', min(bands['church'][0]-bands['school'][1]))


def tower(folder):
    # Front arrises from church.py. The left or right return adds depth to the silhouette.
    points = {'FL': (-1.74, 0, 16.45), 'FR': (1.74, 0, 16.45), 'BL': (-1.74, 2.95, 16.45),
              'BR': (1.74, 2.95, 16.45), 'L': (-1.02, 0, 15.75), 'R': (1.02, 0, 15.75), 'cross': (0, 1.45, 19.10)}
    obs = {'avenue-north-1950s': dict(BL=(667.5, 382), FL=(681, 378), FR=(721, 379.5),
                                     L=(690, 387), R=(712, 388), cross=(700, 355)),
           'centre-east': dict(FL=(1102, 331), BR=(1128.5, 331), L=(1107.5, 336.5), R=(1121.5, 336.5))}
    with (folder/'church-tower-29.csv').open('w') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow('view mark sheet_x sheet_y sheet_z print_x print_y test_x test_y dx dy'.split())
        for name, marks in obs.items():
            c = bench.camera(name)
            diff = []
            for k, at in marks.items():
                x, y, z = points[k]
                p = [*canon.on_grid('church', [(x, y)])[0], z+canon.place('church')['level']]
                u = bench.seen(c, [p])[0]
                diff.append(u-at)
                out.writerow([name, k, x, y, z, *at, *np.round(u, 3), *np.round(u-at, 3)])
            errors = dict(zip(marks, diff))
            masonry = np.array([d for k, d in errors.items() if k != 'cross'])
            shift = (errors['L'] + errors['R']) / 2
            cap = np.array([d for k, d in errors.items() if k in ('FL', 'FR', 'BL', 'BR')])
            print(name, 'masonry mean model minus observed', masonry.mean(axis=0).round(2),
                  'RMS about mean', round(np.mean(np.sum((masonry-masonry.mean(axis=0))**2, axis=1))**.5, 2),
                  'head only', shift.round(2), 'remaining distance on cap', np.linalg.norm(cap-shift, axis=1).round(2))


if __name__ == '__main__':
    folder = Path(sys.argv[3])
    folder.mkdir(exist_ok=True, parents=True)
    pair(sys.argv[1], sys.argv[2], folder)
    angles()
    tower(folder)
