"""Casa del Balilla, local readings on fixed faces. From the root give a work folder.
--look draws the proposed cuts and unrolls the faces on private copies only.
For that option put AIAL 18 at <archive>/Codex/X0015.jpg next to PORTOLAGO_PRINTS.
"""
import csv
import json
import os
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import least_squares
from balilla_planes_29 import bench, canon, survey, world, zero, cameras, names, high, hall, write
from balilla_stand_29 import stand

F, V, E0, E1 = -3.566, -1.13, 7.58, 12.69
X0, X2, X3 = 1.54, 4.79, 20.86


def rows(key):
    with (survey/f'balilla-{key}-29.csv').open() as f:
        return list(csv.DictReader(f))


air = {(r['feature'], r['point']): np.array([float(r['x']), float(r['y'])]) for r in rows('air')}
rear = {('N' if r['print'] == 'O0626' else 'E', r['id']):
        np.array([[float(r['x'+i]), float(r['y'+i])] for i in '1234' if r['x'+i]]) for r in rows('rear')}
drum = {v: [(r['feature'], float(r['x_px']), float(r['y_px'])) for r in rows('round') if r['print'] == p]
        for v, p in [('B', 'X0038'), ('I', 'X0015')]}


def postcard(folder, side):
    # Diagnostic only. No round or canopy detail supplies a camera tie.
    cap = high(hall('ANE'))
    ties = []

    def tie(k, p, q, held=False):
        ties.append(dict(what=k, at=p, **{'is': q}, held=held))

    for k, p in zip(('EN', 'WN', 'WS'), [(262, 95), (484, 66), (685, 132)]):
        tie(k, p, cap[k])
    for i, uv in enumerate([(528, 128), (582, 140), (629, 152)]):
        tie(f'arch{i+1}', uv, world(6.408+(i-1)*3.247, F, 6.771))
    for k, x, z, u, v, held in [
            ('roof', 4.57, 8., 706, 188, False), ('lower', 4.57, 3.1, 706, 283, False),
            ('head', 4.57, 6.2, 706.5, 221, False), ('sill', 4.57, 4.6, 706.5, 252, False),
            ('left', 5.645, 6.2, 692, 221.5, True), ('right', 3.495, 6.2, 722, 221, True),
            ('bottom', 4.57, 1.45, 706, 317, True)]:
        g = [*canon.on_grid('customs', [(x, 16.8)])[0], canon.place('customs')['level']+z]
        tie('Customs '+k, (u, v), g, held)
    for k, p, x, y, z in [('NL', (296, 119), 4.717, 6.20, 7.96), ('NR', (328, 117), 4.717, 4.72, 7.96),
                          ('WL', (655, 146.5), 17.69, -1.126, 7.99), ('WR', (669.5, 149.5), 19.09, -1.126, 7.98)]:
        tie(k, p, world(x, y, z), True)
    src, dst = folder/'postcard-ties.json', folder/'postcard.json'
    src.write_text(json.dumps(dict(picture=[750, 476], start=side | {'focal': 980}, ties=ties)))
    bench.fit(src, dst)
    c = bench.camera(str(dst))
    c['print'] = str(Path(os.getenv('PORTOLAGO_PRINTS', 'Builder')).parent/'Codex/X0015.jpg')
    dst.write_text(json.dumps(c))
    return c


def ray(c, x, y):
    # Inverse of bench.seen, origin at building zero.
    a, d, r = np.radians([c[k] for k in ('azimuth', 'down', 'roll')])
    f = np.array([np.sin(a)*np.cos(d), np.cos(a)*np.cos(d), -np.sin(d)])
    u = np.cross(f, [0, 0, 1])
    u /= np.linalg.norm(u)
    v = np.cross(u, f)
    u, v = u*np.cos(r)+v*np.sin(r), v*np.cos(r)-u*np.sin(r)
    w = f*c['focal'] + (x-c['centre'][0])*u - (y-c['centre'][1])*v/c.get('stretch', 1.)
    eye = np.array([c['east'], c['north']])
    p, q = np.array(canon.on_sheet('balilla', [eye, eye+w[:2]]))
    return np.r_[p, c['height']-zero], np.r_[q-p, w[2]]


def cut(c, p, dim, level):
    a, v = ray(c, *p)
    sol = a + v*((level-a[dim])/v[dim])
    assert max(abs(bench.seen(c, [world(*sol)])[0]-p)) < 1e-6
    return sol


def arc(t, pad=.08):
    x, r, z = t
    u = np.radians(np.arange(90, 271))
    return [[X0, F+2*r+pad, z], *zip(x+(r+pad)*np.cos(u), r+F+(r+pad)*np.sin(u), [z]*len(u)),
            [X0, F-pad, z]]


def project(c, a):
    p = np.asarray(a)
    return bench.seen(c, np.c_[np.array(canon.on_grid('balilla', p[:, :2])), p[:, 2]+zero])


def rim_errors(t, v, views):
    pts = project(views[v], arc(t))
    if v == 'A':
        # x705 on the west edge, north extremes of both lips, x710 inside the east edge.
        inner = project(views[v], arc(t, -.47))
        return np.array([np.interp(705, pts[-2:, 0][::-1], pts[-2:, 1][::-1])-818.,
                         pts[:, 0].max()-749.5, inner[:, 0].max()-741.5,
                         np.interp(710, inner[:2, 0], inner[:2, 1])-849.])
    near = pts[pts[:, 0].argmin():]
    e = []
    for f, x, y in drum[v]:
        if f == 'roof.left_tip':
            e.append(near[0, 0]-x)
        if f == 'roof.right_tip':
            e.extend(near[-1]-[x, y])
        if f == 'roof.lip':
            e.append(np.interp(x, near[:, 0], near[:, 1])-y)
    return np.array(e)


def round_room(folder, views):
    trials = []
    for vs in ('ABI', 'AB', 'AI', 'BI', 'A', 'B', 'I'):
        def diff(t):
            return np.hstack([rim_errors(t, v, views)/dict(A=2., B=1.5, I=5.)[v] for v in vs])
        fit = least_squares(diff, [-1., 2.5, 5.8])
        assert fit.success
        t = fit.x
        trials.append([vs, *t, *(np.mean(rim_errors(t, v, views)**2)**.5 for v in 'ABI')])
        if vs == 'ABI':
            combined = t
    write(folder, 'curve', 'used centre_x radius height rms_A_px rms_B_px rms_I_px', trials)
    return combined


def polar(t, c, p):
    x, r, _ = t
    a, v = ray(c, *p)
    d, u = a[:2]-[x, r+F], v[:2]
    roots = np.roots([u@u, 2*(u@d), d@d-r*r])
    assert np.isreal(roots).all() and roots.min() > 0
    q = a+roots.min()*v
    angle = np.arctan2(q[1]-r-F, q[0]-x) % (2*np.pi)
    assert np.pi/2 < angle < 1.5*np.pi
    assert max(abs(bench.seen(c, [world(*q)])[0]-p)) < 1e-6
    return (angle-np.pi/2)*r, q[2]


def rim_tests(folder):
    # The first hypothesis treats the dark edge in A as outside. The second
    # takes the outer turns. The third uses the inner line and the coping depth.
    tests = []
    for test in ['dark_as_outer', 'turns', 'inside']:
        A = ([air['rim_L_outer', 'near_turn'], air['rim_R_outer', 'near_turn']] if test == 'turns'
             else [air['roof_near', 'inside_L'], air['roof_near', 'inside_R']])
        for vs in ('ANE', 'AN', 'AE', 'NE'):
            def off(t, v):
                x, end, y, z = t
                p = -.47 if v == 'A' and test == 'inside' else .08
                return project(cameras[v], [(end+p, y+p, z), (x-p, y+p, z)]) - (A if v == 'A' else rear[v, 'R1'])
            fit = least_squares(lambda q: np.ravel([off(q, v) for v in vs]), [10., 21., E1, 5.2])
            assert fit.success
            tests.append([test, vs, *fit.x, *(np.mean(off(fit.x, v)**2)**.5 for v in 'ANE')])
    write(folder, 'rim', 'A_edge used north south east height rms_A_px rms_N_px rms_E_px', tests)


def canopy(folder):
    table = []
    for k, i, target in [('C1', 0, 'top_L'), ('C1', 1, 'top_R'),
                         ('P1', 0, 'support2'), ('P2', 0, 'support3'),
                         ('P1', 2, 'support2'), ('P2', 2, 'support3'),
                         ('L1', 0, 'high_turn'), ('L1', 1, 'merge'), ('S1', 0, 'low_end')]:
        if k.startswith('P'):
            pts = {v: rear[v, k][i:i+2].mean(axis=0) for v in 'NE'}
            corners = ('TL', 'TR') if i == 0 else ('BL', 'BR')
            pts['A'] = np.mean([air[target, p] for p in corners], axis=0)
        else:
            pts = {v: rear[v, k][i] for v in 'NE'}
            pts['A'] = air['canopy_edge' if k == 'C1' else 'stair_dark', target]
        for vs in ('ANE', 'AN', 'AE', 'NE'):
            def off(t, v):
                return bench.seen(cameras[v], [world(*t)])[0]-pts[v]
            fit = least_squares(lambda t: np.ravel([off(t, v) for v in vs]), [5., 13., 4.])
            assert fit.success
            table.append([k, i, vs, *fit.x, *(u for v in 'ANE' for u in off(fit.x, v))])
    write(folder, 'canopy', 'key end used x y height dx_A dy_A dx_N dy_N dx_E dy_E', table)


def front(values, views):
    # Top of solid base under three arches. Whether each is a threshold is unknown.
    for v, pts in [('S', [(182, 301), (228, 299), (256, 296), (298, 294), (363, 289)]),
                   ('I', [(549, 319), (565, 319), (600, 319)]),
                   ('B', [(870, 1297), (935, 1297), (978, 1296)])]:
        ref = np.mean([cut(views[v], p, 1, F)[2] for p in pts])
        values.append(['front base', v, None, ref, None, None, .30])
        if v in 'BI':
            pts = [(871, 1182), (903, 1188.5)] if v == 'B' else [(510, 183), (544, 187)]
            a, b = [cut(views[v], p, 1, F) for p in pts]
            values.append(['bay 1 face', v, (a[0]+b[0])/2, ref, b[0]-a[0], (a[2]+b[2])/2-ref, .30])
    for v, key in [('S', 'street'), ('B', 'trial')]:
        sample = [r for r in rows('jambs') if r['view'] == key]
        for k in ['2', '3']:
            a, b = [np.median([float(r[m+k]) for r in sample]) for m in ('left', 'right')]
            values.append(['bay '+k+' shadow', v, (a+b)/2, None, b-a, None, .20])
    for k, p in [('door 2', (279, 237)), ('door 3', (342, 234))]:
        a = cut(views['S'], p, 1, V)
        values.append([k+' crown', 'S', a[0], a[2], None, None, .30])



def openings(folder, views, t):
    values = []
    for v in 'BI':
        for side in 'LR':
            mark = {k[2:]: polar(t, views[v], (x, y)) for k, x, y in drum[v]
                    if k.startswith(side+'.') and 'inset' not in k}
            a, b = np.array([mark['jamb_'+p][0] for p in ['left', 'right']])
            head, sill = [np.mean([mark[k+'_'+p][1] for p in ['left', 'right']]) for k in ('head', 'sill')]
            values.append(['round '+side, v, (a+b)/2, sill, b-a, head-sill, .25])
    for v in 'ANE':
        for j, k in enumerate('W1 D1 W2 W3 W4 B1 B2 B3 B4 H1'.split()):
            if v == 'A':
                if k == 'H1':
                    continue
                tag = 'U'+str(j+1) if j < 5 else 'D'+str(j-4)
                pts = [air[tag, p] for p in ('TL', 'TR', 'BR', 'BL') if (tag, p) in air]
            else:
                pts = rear[v, k]
            q = np.array([cut(views[v], p, 1, E0 if k == 'H1' else E1)[[0, 2]] for p in pts])
            head = q[:2, 1].mean()
            sill = q[-2:, 1].mean() if len(q) == 4 else None
            label = ('W1 with leaves' if k == 'W1' and v == 'A' else
                     'H1 visible' if k == 'H1' else k)
            values.append([label, v, q[:2, 0].mean(), sill, q[0, 0]-q[1, 0],
                           head-sill if sill is not None else None, .40])
    for v, left, right in [('B', (702, 1134.5), (730.5, 1132.5)), ('I', (296, 119), (328, 117))]:
        a, b = [cut(views[v], p, 0, X2) for p in (left, right)]
        values.append(['north high', v, (a[1]+b[1])/2, None, a[1]-b[1], None, .25])
    for v, left, right in [('B', (1000.5, 1166.5), (1012.5, 1170)), ('I', (655, 146.5), (669.5, 149.5))]:
        a, b = [cut(views[v], p, 1, V) for p in (left, right)]
        values.append(['west tall', v, (a[0]+b[0])/2, None, b[0]-a[0], None, .45])
    front(values, views)
    with (folder/'balilla.csv').open('w') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow('opening print along up wide high margin'.split())
        for row in values:
            out.writerow([*row[:2], *('' if q is None else f'{q:.3f}' for q in row[2:])])


def draw(folder):
    """Draw on the plain pictures before building. These are proposed sizes, not observations."""
    files = names | {'B': str(folder/'side.json'), 'I': str(folder/'postcard.json')}
    sets = {}

    def line(label, xyz, which):
        for v in which:
            sets.setdefault(v, {})[label] = [world(*p) for p in xyz]

    def rect(label, x, y, z, w, h, vv='ANE', dx=1, dy=0):
        line(label, [(x+a*w*dx/2, y+a*w*dy/2, z+b*h)
                     for a, b in [(-1, 0), (1, 0), (1, 1), (-1, 1), (-1, 0)]], vv)

    line('rim', [(20.94, 12.77, 5.21), (10.06, 12.77, 5.21)], 'ANE')
    line('inside', [(20.39, 12.22, 5.21), (10.61, 12.22, 5.21)], 'A')
    line('high', [(X3+.09, E0+.09, 8.90), (X2-.09, E0+.09, 8.90),
                  (X2-.09, V-.09, 8.90), (X3+.09, V-.09, 8.90)], 'ANEBISR')
    rect('H1', 6.71, E0, 4.21, 1.60, 3.69)
    rect('W1', 19.04, E1, 2.01, 1.16, 1.75)
    rect('D', 15.76, E1, 1.26, 1.00, 2.47)
    rect('B1', 19.04, E1, .12, .90, .82)
    for i, x in enumerate([13.79, 12.50, 11.21], 2):
        rect('W'+str(i), x, E1, 2.88, .60, .85)
        rect('B'+str(i), x, E1, .12, .62, .82)
    line('stair', [(18.02, 13.74, .0), (16.4, 13.74, 1.26), (14.36, 13.74, 1.26)], 'ANE')
    line('slab', [(10.14, 13., 4.21), (-.66, 13., 4.21), (-.66, 1.394, 4.21)], 'ANEIR')
    for i, x in enumerate([4.96, -.10], 1):
        rect('post'+str(i), x, 12.95, .22, .50, 3.78, 'ANEIR')
    rect('return', -.35, 7.73, .22, .50, 3.78, 'EIR', 0, 1)
    rect('north', X2, 5.54, 4.21, 1.46, 3.75, 'BI', 0, 1)
    rect('west', 18.32, V, 1.45, 1.46, 6.53, 'BI')
    line('room', arc((-.72, 2.48, 5.73)), 'ABIR')
    for k, s, w in [('L', 4.18, 1.26), ('R', 6.67, 1.40)]:
        side = np.linspace(s-w/2, s+w/2, 25)/2.48+np.pi/2
        line(k, [(-.72+2.48*np.cos(a), F+2.48+2.48*np.sin(a), z)
                 for a, z in zip(np.r_[side, side[::-1], side[0]], [2.40]*25+[4.45]*25+[2.40])], 'BI')
    for k in range(3):
        x = X0+3.25*(k+.5)
        line(str(k+1), [(x-1.08, F, 1.45)] +
             [(x+1.08*np.cos(a), F, 5.69+1.08*np.sin(a)) for a in np.linspace(np.pi, 0, 65)] +
             [(x+1.08, F, 1.45), (x-1.08, F, 1.45)], 'BIS')
    rect('inner', 3.165, F+.15, 1.45, 2.16, 3.73, 'BIS')
    for v, crop in dict(A=(415, 770, 764, 1012), N=(822, 440, 1160, 618), E=(312, 465, 602, 607),
                        B=(648, 1080, 1040, 1346), I=(10, 50, 702, 364), R=(0, 408, 232, 557),
                        S=(150, 114, 506, 329)).items():
        f = folder/f'cuts-{v}.json'
        f.write_text(json.dumps(sets[v]))
        bench.draw(f, files[v], folder/f'cuts-{v}.jpg', 4, crop)
    for k, vv, a, b in [('wing', 'NEA', (21, E1), (10, E1)), ('north', 'BI', (X2, 8), (X2, -1)),
                        ('high', 'NEA', (21, E0), (4, E0)), ('west', 'BIS', (4, V), (21, V)),
                        ('porch', 'SBI', (0, F), (12, F))]:
        bench.strip(','.join(files[v] for v in vv), *canon.on_grid('balilla', [a, b]),
                    zero, zero+9.5, folder/f'{k}.png', scale=40.)



def run(folder, look):
    folder.mkdir(exist_ok=True, parents=True)
    b, _ = stand('ANE')
    (folder/'side.json').write_text(json.dumps(b))
    views = cameras | {'B': b, 'I': postcard(folder, b)}
    rim_tests(folder)
    canopy(folder)
    t = round_room(folder, views)
    openings(folder, views, t)
    if look:
        draw(folder)


if __name__ == '__main__':
    run(Path(sys.argv[1]), '--look' in sys.argv)
