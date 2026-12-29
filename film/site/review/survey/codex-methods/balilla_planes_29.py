"""Balilla, planes before arches. From root pass folder, then --look for private bench drawings.
The marks are in native camera coordinates. Only bench draws on prints.
"""
import csv
import json
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import least_squares

survey = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(survey.parents[3] / 'pipeline/vision'))
import bench
import canon

names = dict(A='air-1940', N='centre-north-east', E='centre-east', S='street-looking-east',
             B='balilla-side', R='centre-before-the-raids')
cameras = {k: bench.camera(v) for k, v in names.items()}
with (survey/'balilla-marks-29.csv').open() as fp:
    readings = list(csv.DictReader(fp))
points = {(r['view'], r['mark']): np.array([float(r['x']), float(r['y'])])
          for r in readings if r['mark'] not in ('other_roof', 'other_window', 'front_line')}
old = [3.1, 20.35, -1.40, 7.55, 9.3, 0.]
initial_low = [9., 20.35, 13.25, 6.20]
zero = canon.place('balilla')['level']


def world(x, y, z):
    return [*canon.on_grid('balilla', [(x, y)])[0], z + zero]


def high(t):
    n, s, w, e, h, turn = t
    # kit.coping, out + 0.03. Turn is a sensitivity test about a fixed sheet point.
    angle = np.radians(turn)
    rot = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
    about = np.array([11., 3.])
    return {k+j: world(*(about + rot @ (np.array([x, y])-about)), h)
            for k, y in [('W', w-.09), ('E', e+.09)] for j, x in [('N', n-.09), ('S', s+.09)]}


def low(t):
    n, s, e, h = t
    return dict(LN=world(n-.08, e+.08, h), LS=world(s+.08, e+.08, h))


def residuals(marks, views):
    return {(v, k): bench.seen(cameras[v], [p])[0]-points[v, k]
            for v in views for k, p in marks.items() if (v, k) in points}


def fit(make, start, views):
    def diff(t):
        return np.ravel(list(residuals(make(t), views).values()))
    trial = least_squares(diff, start)
    assert trial.success and np.linalg.matrix_rank(trial.jac) == len(start)
    return trial.x


def hall(views, turn=False):
    if turn:
        return fit(high, old, views)
    return np.r_[fit(lambda t: high([*t, 0.]), old[:-1], views), 0.]


def rms(values):
    return np.sqrt(np.mean([e@e for e in values]))


def write(folder, name, fields, rows):
    with (folder/f'balilla-{name}-29.csv').open('w') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(fields.split())
        for row in rows:
            writer.writerow([f'{x:.3f}' if isinstance(x, (float, np.floating)) else x for x in row])


def run(folder, look):
    folder.mkdir(exist_ok=True, parents=True)
    sets = [('as_built_in_model', '', old)]
    for views in ('ANE', 'AN', 'AE', 'NE', 'ANES', 'ANER', 'ANESR', 'ANESRB', 'ANEB'):
        sets.append((views, views, hall(views)))
    sets.append(('ANE_turn', 'ANE', hall('ANE', True)))
    summary, errors = [], []
    for name, views, t in sets:
        n, s, w, e, h, turn = t
        test = residuals(high(t), names)
        score = [rms([d for (v, k), d in test.items() if v == u]) for u in names]
        summary.append([name, *t, s-n, e-w, *score])
        for (v, k), (dx, dy) in test.items():
            errors.append([name, v, k, 'fit' if v in views else 'unused', dx, dy])
    write(folder, 'planes', 'trial north south west east height turn length depth rms_A rms_N rms_E rms_S rms_B rms_R', summary)
    write(folder, 'misses', 'trial view mark use dx dy', errors)
    rows = []
    for v in ('ANE', 'AN', 'AE', 'NE'):
        n, s, y, z = fit(low, initial_low, v)
        rows.append(['low_coping_N', v, n, y, z, s-n])
        rows.append(['low_coping_S', v, s, y, z, ''])
        for k in ('EN', 'ES', 'tall', 'LN', 'LS', 'broad', 'door', 'light1', 'light2', 'light3', 'pier'):
            t = fit(lambda point: {k: world(*point)}, [12., 10., 6.], v)
            rows.append([k, v, *t, ''])
    write(folder, 'intersections', 'mark fit_views x y height span', rows)
    line = []
    for name, _, t in sets:
        marks = high(t)
        left, right = bench.seen(cameras['S'], [marks['WN'], marks['WS']])
        for r in readings:
            if r['mark'] == 'front_line':
                u = float(r['x'])
                y = left[1]+(u-left[0])*(right[1]-left[1])/(right[0]-left[0])
                line.append([name, u, r['y'], y, y-float(r['y'])])
    write(folder, 'street', 'trial x seen_y trial_y dy', line)
    if look:
        draw(folder, hall('ANE'), fit(low, initial_low, 'ANE'))


def draw(folder, t, small):
    def segment(marks, *keys):
        return [marks[k] for k in keys]
    proposal = {'hall': segment(high(t), 'WN', 'WS', 'ES', 'EN', 'WN'),
                'wing': segment(low(small), 'LS', 'LN')}
    file = folder/'hall.json'
    file.write_text(json.dumps(proposal))
    crops = dict(A=(420, 773, 694, 969), N=(808, 419, 1120, 581), E=(295, 430, 555, 585),
                 R=(35, 375, 199, 531), B=(648, 1041, 1051, 1212), S=(170, 86, 500, 213))
    for k, name in names.items():
        bench.draw(file, name, folder/f'{k}.jpg', times=4, crop=crops[k])
    n, s, w, e, h, turn = t
    assert turn == 0.
    for face, views, p, q in [('west', 'SB', (n-1, w), (s+1, w)),
                              ('east', 'ANER', (s+1, e), (n-1, e)),
                              ('north', 'BR', (n, e+1), (n, w-1)),
                              ('wing', 'ANE', (s+1, small[2]), (small[0]-1, small[2]))]:
        a, b = canon.on_grid('balilla', [p, q])
        bench.strip(','.join(names[k] for k in views), a, b, zero, zero+h+1,
                    folder/f'{face}.png', scale=40)


if __name__ == '__main__':
    run(Path(sys.argv[1]), '--look' in sys.argv[2:])
