"""Try a new position for X0038 fig. 202. No camera installed.
Run from the root with a work folder and optionally --look for private bench drawings.
"""
from pathlib import Path
import contextlib
import io
import json
import sys
import tempfile
import numpy as np
from balilla_planes_29 import bench, canon, cameras, points, hall, high, rms, write
import crowns_29 as crowns

# Corner, return, bands, window. Sheet coordinates at the intersection of the
# face planes except where the top of the parapet projects 85 mm. Last flag holds back.
CUSTOMS = [
    ('NW', -.085, 16.885, 8., 1098, 1200, False),
    ('west', -.085, 6.5, 8., 1141, 1214.5, False),
    ('top', 0, 16.8, 6.2, 1098, 1227, True),
    ('sill', 0, 16.8, 4.6, 1099, 1250.5, True),
    ('head', 0, 16.8, 3.1, 1099, 1272, True),
    ('foot', 0, 16.8, 1.45, 1099, 1296.5, False),
    ('ext', 0, 4.40, 6.2, 1147, 1237, False),
    ('ext2', 0, 4.40, 4.6, 1147, 1257, True),
    ('ext3', 0, 4.40, 3.1, 1148, 1276.5, True),
    ('ext4', 0, 4.40, 1.45, 1147, 1298, False),
    ('window', 3.495, 16.8, 6.2, 1049.5, 1227, True)]


def stand(views):
    cap = high(hall(views))
    ties = [{'at': points['B', k].tolist(), 'what': k, 'is': cap[k], 'held': False}
            for k in ('WN', 'WS', 'EN')]
    for k, x, y, z, u, v, held in CUSTOMS:
        g = [*canon.on_grid('customs', [(x, y)])[0], canon.place('customs')['level']+z]
        ties.append({'at': [u, v], 'what': k, 'is': g, 'held': held})
    # Same optical middle in the printed photograph. Translate page pixels for fit only.
    offset = np.array([648, 1040])
    local = [dict(t, at=(np.array(t['at'])-offset).tolist()) for t in ties]
    doc = dict(picture=[522, 340], start=cameras['B'], ties=local)
    with tempfile.TemporaryDirectory() as tmp:
        f, result = Path(tmp)/'ties.json', Path(tmp)/'result.json'
        f.write_text(json.dumps(doc))
        with contextlib.redirect_stdout(io.StringIO()) as log:
            bench.fit(f, result)
        print(views, log.getvalue().splitlines()[0])
        c = bench.camera(str(result))
    c.update(centre=(np.array(c['centre'])+offset).tolist(), size=[1253, 1500], file=cameras['B']['file'])
    assert c['centre'] == cameras['B']['centre']
    return c, ties


def jambs(folder, z1):
    """What do the straight shaded jambs of openings two and three say about pitch?
    Sample only below both springs and above the part masked by the far wall.
    """
    from PIL import Image
    samples = np.asarray(Image.open(folder/'porch-trial.png').convert('L'), float)
    rows = []
    for view, strip in zip(('street', 'trial'), np.split(samples, 2)):
        for y in range(165, 211):
            row = np.median(strip[y-1:y+2], axis=0)
            edges = []
            for lo, hi, sign in [(186, 242, -1), (270, 327, 1), (317, 373, -1), (396, 460, 1)]:
                index = lo + np.argmax(sign*np.diff(row[lo:hi]))
                edges.append((index+.5)/40)
            a, b, c, d = edges
            rows.append([view, y, z1-y/40, *edges, b-a, d-c, (c+d-a-b)/2])
    write(folder, 'jambs', 'view row Z left2 right2 left3 right3 dark2 dark3 pitch', rows)


def run(folder, look):
    folder.mkdir(exist_ok=True, parents=True)
    trials, checks, crowns_rows = [], [], []
    for label in ('ANE', 'AN', 'AE', 'NE'):
        c, ties = stand(label)
        delta = bench.seen(c, [t['is'] for t in ties])-np.array([t['at'] for t in ties])
        held = np.array([t['held'] for t in ties])
        for t, diff in zip(ties, delta):
            checks.append([label, t['what'], 'held' if t['held'] else 'fit', *t['at'], *t['is'], *diff])
        trials.append([label, *[c[k] for k in bench.KEYS], c['height']-canon.pavement(c['east'], c['north']),
                       rms(delta[~held]), rms(delta[held]), np.linalg.norm(delta[held], axis=1).max()])
        # The camera is now fixed. No crown has supplied a camera or hall tie.
        crowns.cameras[1] = c
        try:
            for experiment, args in [('pitch_fixed', {'held': (3,)}), ('free', {}),
                                     ('omit1', {'omit': 0}), ('omit2', {'omit': 1}), ('omit3', {'omit': 2}),
                                     ('street_only', {'one': 0, 'held': (1,)}),
                                     ('side_only', {'one': 1, 'held': (1,)})]:
                t = crowns.solve(**args)
                err = crowns.errors(t, 1.05)
                crowns_rows.append([label, experiment, *t, np.sqrt(np.mean(err*err)), *err.ravel()])
        finally:
            crowns.cameras[1] = cameras['B']
        if label == 'ANE':
            camera = folder/'ANE-B.json'
            camera.write_text(json.dumps(c, indent=2))
            if look:
                t = next(row[2:6] for row in crowns_rows if row[:2] == [label, "free"])
                lines = {str(i+1): z.tolist() for i, z in enumerate(crowns.arches(t, 1.05))}
                lines['hall'] = [high(hall(label))[k] for k in ('EN', 'WN', 'WS')]
                proposal = folder/'porch.json'
                proposal.write_text(json.dumps(lines))
                bench.draw(proposal, str(camera), folder/'proposal-side.jpg', 4, (650, 1055, 1055, 1230))
                bench.draw(proposal, 'street-looking-east', folder/'proposal-street.jpg', 4, (158, 100, 500, 258))
                n, s, w, e, h, _ = hall(label)
                z = canon.place('balilla')['level']
                for face, p, q in [('west', (n-1, w), (s+1, w)), ('north', (n, e+1), (n, w-1)),
                                   ('porch', (0, t[1]), (12, t[1]))]:
                    a, b = canon.on_grid('balilla', [p, q])
                    photos = str(camera) if face == 'north' else 'street-looking-east,'+str(camera)
                    bench.strip(photos, a, b, z, z+h+1, folder/f'{face}-trial.png', scale=40)
                jambs(folder, z+h+1)
    write(folder, 'stand', 'source ' + ' '.join(bench.KEYS) + ' above_walk fit_rms held_rms held_max', trials)
    write(folder, 'stand-checks', 'source mark use x y E N Z dx dy', checks)
    write(folder, 'porch', 'source trial mid_x plane_y crown_Z pitch rms_all_coordinates '
          'street1x street1y street2x street2y street3x street3y side1x side1y side2x side2y side3x side3y', crowns_rows)


if __name__ == '__main__':
    run(Path(sys.argv[1]), '--look' in sys.argv[2:])
