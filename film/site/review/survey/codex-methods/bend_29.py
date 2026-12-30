"""O0693. From repo root, python3.12 -B .../bend_29.py work/check [work/.../O0693.jpg].
No picture needed for the tables. With the original, write a local bench camera too.
"""
import contextlib
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile

import numpy as np
from shapely.geometry import LineString, Point

SURVEY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SURVEY.parents[3] / 'pipeline/vision'))
import bench
import canon

START = dict(east=2946, north=-4023, height=27, azimuth=331, down=20, roll=-.7, focal=1150)
HASH = 'c911d209b5bdd30155494eb9ca6043bcfb22a1edb9f1df6ca3c423e454668acd'


def read(name):
    with (SURVEY / f'bend-{name}-29.csv').open() as f:
        return list(csv.DictReader(f))


def save(path, rows):
    def number(x):
        if not isinstance(x, (float, np.floating)):
            return x
        return f'{x:.3f}' if np.isfinite(x) else ''
    with path.open('w') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(rows[0].keys())
        for row in rows:
            assert row.keys() == rows[0].keys()
            writer.writerow([number(row[k]) for k in rows[0]])


def calibrate(out):
    corners = [r for r in read('corners') if r['use'] != 'exclude']
    base = {r['id'] for r in corners if r['use'] == 'candidate'}
    near = base | {'SO1', 'SO3'}
    summary, checks, cameras = [], [], {}
    trials = [('near', near, False, 0), ('initial', base, False, 0),
              ('free_middle', near, True, 0), ('school_low', near, False, -.7),
              ('school_high', near, False, .7)]
    for prefix, name in [('C', 'customs'), ('Q', 'querini'), ('S', 'school')]:
        trials.append(('omit_' + name, {i for i in near if not i.startswith(prefix)}, False, 0))
    for name, used, cropped, dz in trials:
        ties = []
        for row in corners:
            grid = [float(row[k]) for k in ('E', 'N', 'Z')]
            if row['building'] == 'school':
                grid[2] += dz
            ties.append({'at': [float(row[k]) for k in ('x', 'y')], 'is': grid,
                         'what': row['id'], 'held': row['id'] not in used})
        assert len(used) == sum(not t['held'] for t in ties)
        doc = dict(picture=[2000, 1499], start=START, cropped=cropped, ties=ties)
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / 'ties.json', Path(tmp) / 'fit.json'
            src.write_text(json.dumps(doc))
            with contextlib.redirect_stdout(io.StringIO()) as log:
                bench.fit(src, dst)
            print(name, log.getvalue().splitlines()[0])
            c = cameras[name] = bench.camera(str(dst))
        delta = bench.seen(c, [t['is'] for t in ties]) - np.array([t['at'] for t in ties])
        error = np.linalg.norm(delta, axis=1)
        held = np.array([t['held'] for t in ties])
        common = np.array([t['what'] not in near for t in ties])
        def rms(mask):
            return np.sqrt(np.mean(error[mask] ** 2))
        summary.append(dict(trial=name, **{k: c[k] for k in START}, cx=c['centre'][0],
                            cy=c['centre'][1], used=len(used), fit_rms=rms(~held),
                            held=sum(held), held_rms=rms(held), common25_rms=rms(common),
                            common25_median=np.median(error[common]), common25_max=max(error[common])))
        for t, (dx, dy), e in zip(ties, delta, error):
            checks.append(dict(trial=name, id=t['what'], use='held' if t['held'] else 'fit',
                               dx=dx, dy=dy, distance=e))
    save(out / 'bend-cameras-29.csv', summary)
    save(out / 'bend-checks-29.csv', checks)
    return cameras


def rays(c, pixels, z):
    """Inverse of bench.seen for its unstretched pinhole. Check every ray both ways."""
    a, d, r = (np.radians(c[k]) for k in ('azimuth', 'down', 'roll'))
    f = np.array([np.sin(a)*np.cos(d), np.cos(a)*np.cos(d), -np.sin(d)])
    h = np.cross(f, [0, 0, 1])
    h /= np.linalg.norm(h)
    v = np.cross(h, f)
    h, v = h*np.cos(r)+v*np.sin(r), v*np.cos(r)-h*np.sin(r)
    u = pixels - c['centre']
    direction = f*c['focal'] + u[:, 0, None]*h - u[:, 1, None]*v
    assert (direction[:, 2] < 0).all() and c['height'] > z
    xy = (np.array([c['east'], c['north']]) +
          (z-c['height'])*direction[:, :2]/direction[:, 2, None])
    assert np.max(np.abs(bench.seen(c, np.column_stack([xy, np.full(len(xy), z)]))-pixels)) < 1e-7
    return LineString(xy)


def edges(c, z=.8, posts=False, shift=0):
    def line(kind):
        if posts:
            x, y = kind + '_x', kind + '_y'
            points = [(r[x], r[y]) for r in read('posts') if r[x] and r[y]]
        else:
            points = []
            for r in read('edges'):
                if r['trace'] == ('outer_top' if kind == 'coping' else kind):
                    step = shift * float(r['uncertainty_px'])
                    points.append([float(r[k]) + (step if k == r['axis'] else 0) for k in ('x', 'y')])
        return rays(c, np.array(points, float), z)
    return line('coping'), line('kerb')


def measure(out, cameras, approach=False):
    # Only now use the wall, as ruler. Right of increasing station points out to sea.
    wall = LineString(canon.line(canon.layer('edge')['lines']['town_wall']))
    nominal = cameras['near']
    trials = {name: edges(c) for name, c in cameras.items()}
    trials.update(reader2=edges(nominal, posts=True), low=edges(nominal, .50),
                  high=edges(nominal, 1.10), pick_minus=edges(nominal, shift=-1),
                  pick_plus=edges(nominal, shift=1))
    rows, stress = [], []
    stations = sorted([*range(435, 501, 5), wall.project(Point(2866, -3976))])
    for s in (range(405, 431, 5) if approach else stations):
        q = np.array(wall.interpolate(s).coords[0])
        n = (np.array(wall.interpolate(s+.1).coords[0])-q)[::-1]*[1, -1]
        n /= np.linalg.norm(n)
        section = LineString([q-n*15, q+n*15])
        def cut(line):
            p = line.intersection(section)
            if p.is_empty or p.geom_type != 'Point':
                return np.nan
            return np.dot(np.array(p.coords[0])-q, n)
        result = {}
        for label, (outer, kerb) in trials.items():
            d, k = cut(outer), cut(kerb)
            result[label] = d, d-k
            stress.append(dict(s=s, trial=label, outward=d, width=d-k))
        d, width = result['near']
        assert np.isfinite(d) and width > 0
        e, north = q+n*d
        pixel = bench.seen(nominal, [[e, north, .8]])[0]
        rows.append(dict(s=s, wall_E=q[0], wall_N=q[1], coping_E=e, coping_N=north,
                         photo_x=pixel[0], photo_y=pixel[1], outward=d, width=width,
                         reader2_out=result['reader2'][0], reader2_width=result['reader2'][1],
                         out_z050=result['low'][0], out_z110=result['high'][0]))
    prefix = 'approach' if approach else 'bend'
    save(out / f'{prefix}-29.csv', rows)
    save(out / f'{prefix}-trials-29.csv', stress)


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True, parents=True)
    fitted = calibrate(folder)
    measure(folder, fitted)
    measure(folder, fitted, approach=True)
    if len(sys.argv) > 2:
        photo = Path(sys.argv[2]).resolve()
        if hashlib.sha256(photo.read_bytes()).hexdigest() != HASH:
            raise ValueError('Wrong original for O0693')
        local = dict(fitted['near'], print=str(photo))
        (folder / 'chosen.json').write_text(json.dumps(local, indent=2))
