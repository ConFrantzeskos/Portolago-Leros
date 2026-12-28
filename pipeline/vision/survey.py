"""Corrections from the survey of the town centre, and what they rest on.

Each building was first modelled on its own sheet, scaled from a printed plan. Hotel and cinema have since been solved from
all their photographs, plans and surveys at once, with every camera and every print's own stretch among the unknowns. The
tables below take each wall, storey and opening from the old sheet to where that solution puts it. What each building's
solution rests on, and what still misses, stands on its card in canon/shells.toml.

  Cinema   41.0 m long over the drum, 15.2 m wide, 10.8 m to its coping (1938; raised since). Its back wall runs aslant and
           its side wall bends along the hotel, as the restorers surveyed in 1994.
  Hotel    The tower is 8.05 m square and 13.3 m high. 33.6 m from the tower to the cinema. The west wing swings out by 3.7
           degrees towards the back street, and the wings are 9.6 m high.
  Town     Not solved yet. Plan as modelled, heights brought down by 5.5 % after three photographs: 9.0 m to the copings, 12.4 m
  hall     to the drum, against 9.6 and 13.0 on the sheets. Its lost wing was longer to the bay than the sheet; see townhall.py.

Functions take a point on the old sheet and return the measured one, still on the same sheet axes. The sheets' own origins
do not change, so cameras and plots go through the same function as the walls.
"""


def along(v, points):
    """Piecewise-linear map through (from, to) points, continued beyond both ends."""
    for (a, p), (b, q) in zip(points, points[1:]):
        if v <= b:
            break
    return p + (v - a) * (q - p) / (b - a)


# The hotel, solved on 28 December 2026 from nine pictures at once: albergo-roma.jpg, AIAL's exhibition panels 23 and 24, the square, the air photograph of 1940,
# the satellite picture of 2024, the restorers' two air pictures of the same year (KAAF), whose cameras were settled first without it, and a private photograph of
# today from the water. The one from the water has the sea front square on. Cameras, place and about ninety edges of the building were unknown together, held by the Mercato as mended. Each picture was left
# out in turn: the tower stays 8.05 by 8.05 m, edges and heights within 0.1 m of one another, the whole building's place within 0.3 m and its turn within 0.15 degrees. Bernabiti's ground plan
# (Martinoli & Perotti 1999), scaled on that tower, agrees to 0.1 m at the arcade's back wall and the north step, which weren't given to the solution.
ALONG = [(0.93, 1.50), (10.15, 10.81), (15.25, 15.49), (20.50, 20.21), (25.50, 24.93), (30.55, 29.66), (35.92, 35.09), (44.42, 43.15)]          # x: the end by the cinema, the piers to the sea, 4.71 m apart, then the tower
RUN = [(-24.08, -31.07), (-21.60, -28.84), (-19.70, -27.02), (-15.14, -22.68), (-13.93, -21.75), (-9.39, -17.39), (-8.20, -16.50), (-3.66, -12.24), (-2.10, -10.69), (6.40, -2.64)]                                                                                              # y: north end, the three bays to the west, the tower
UP = [(0.00, 0.00), (2.20, 2.04), (3.60, 3.00), (4.71, 3.85), (5.10, 4.32), (7.20, 6.49), (7.55, 6.76), (8.93, 7.90), (9.10, 8.30), (10.30, 9.33), (10.56, 9.64), (11.12, 10.43), (12.20, 11.40), (13.10, 12.39), (13.93, 13.02), (14.23, 13.29)]                                                                               # z: arches' heads, string, first floor, window heads, band, coping, tower
SLANT, GABLE = 0.065, 0.045                                                # the west front runs outwards going north, by 3.7 degrees from the tower; the north end by 2.6

# The cinema, solved the same day: its place from the restorers' two air pictures together with the hotel, its heights from the square's print and the air photograph of
# 1940, whose cameras now hang on the hotel, the cinema and the Mercato together, and its lengths from photographs of today, with the restorers'
# survey of 1994 (Pitsinos 2015) for the back and the street side. y runs in four stretches: the stage, the hall, the foyer and the drum.
ACROSS = [(-15.98, -15.48), (0.10, -0.28), (4.44, 3.73)]
DEPTH = [(-4.89, -11.35), (11.00, 1.62), (29.45, 19.37), (32.00, 22.02), (40.04, 29.62)]
RISE = [(0.00, 0.00), (0.65, 0.64), (4.34, 4.28), (4.55, 4.47), (9.02, 8.22), (10.26, 9.50), (10.60, 9.71), (11.46, 10.44), (11.80, 10.80)]
FRONT, AXIS = 29.62, -7.88                                                # the drum's foremost point and the building's axis, after the correction


def hotel(x, y, z):
    e, n = along(x, ALONG), along(y, RUN)
    if y < -2.10:
        e += SLANT * (-10.69 - n) * min(max((x - 30.92) / 5.99, 0.0), 1.0)
    if y < -21.60:
        n -= GABLE * max(e - 25.64, 0.0) * min((-21.60 - y) / 2.48, 1.0)
    return e, n, along(z, UP)


def back(v, points):
    """along() the other way: from the measured place to the old sheet."""
    return along(v, [(q, p) for p, q in points])


def hotel_sheet(e, n):
    """The point of the hotel's old sheet that hotel() takes to this measured one."""
    y = n
    for _ in range(8):
        y = back(n + (GABLE * max(e - 25.64, 0.0) * min((-21.60 - y) / 2.48, 1.0) if y < -21.60 else 0.0), RUN)
    k, x = along(y, RUN), e
    for _ in range(8):
        x = back(e - (SLANT * (-10.69 - k) * min(max((x - 30.92) / 5.99, 0.0), 1.0) if y < -2.10 else 0.0), ALONG)
    return x, y


def cinema(x, y, z):
    e, n = along(x, ACROSS), along(y, DEPTH)
    if n < -7.68:                                                         # the last 3.7 m: the back wall runs aslant, 1.35 m deeper at the hotel, and the side wall follows the hotel's end
        k = min((-7.68 - n) / 3.67, 1.0) * min(max((e + 15.48) / 15.20, 0.0), 1.0)
        e, n = e - 0.65 * k, n - 1.35 * k
    return e, n, along(z, RISE)


def townhall(x, y, z):
    return x, y, z * 0.945


FIT = dict(hotel=hotel, cinema=cinema, townhall=townhall)


def true(site, p):
    """A point on a building's sheet, corrected where the survey has corrected the building."""
    return tuple(FIT[site](*p)) if site in FIT else tuple(p)


def eye(site, p):
    """The same for a camera, which keeps its own height above the ground."""
    q = true(site, p)
    return (q[0], q[1], p[2] if p[2] < 2.6 else q[2])


# Where the tables above bend, by axis. A long face is cut there before it is moved. Otherwise it stays straight where its neighbour follows, and a crack opens between them.
BENDS = dict(cinema=([0.10], [-4.4, -3.9, -3.4, -2.9, -2.4, -1.9, -1.4, -0.4, 11.00, 29.45, 32.00], [p[0] for p in RISE[1:-1]]),
             hotel=([p[0] for p in ALONG[1:-1]] + [30.92, 36.91], [p[0] for p in RUN[1:-1]], [p[0] for p in UP[1:-1]]))


def cut(me, bends):
    """Split the faces of a mesh along the planes where the correction bends, so that it can bend with them."""
    import bmesh
    import numpy as np
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    low, high = v.reshape(-1, 3).min(0), v.reshape(-1, 3).max(0)
    planes = [(i, q) for i in range(3) for q in bends[i] if low[i] + 1e-3 < q < high[i] - 1e-3]
    if not planes:
        return
    b = bmesh.new()
    b.from_mesh(me)
    for i, q in planes:
        faces = [f for f in b.faces if min(p.vert.co[i] for p in f.loops) < q - 1e-3 and max(p.vert.co[i] for p in f.loops) > q + 1e-3]
        if faces:
            geom = {*faces, *(e for f in faces for e in f.edges), *(p for f in faces for p in f.verts)}
            bmesh.ops.bisect_plane(b, geom=list(geom), dist=1e-4, plane_co=[q if k == i else 0.0 for k in range(3)], plane_no=[float(k == i) for k in range(3)])
    b.to_mesh(me)
    b.free()


def refit(site, objects):
    """Move every vertex of a finished building to its measured place. Loose pieces keep their size and only move. What was
    set out in measured metres from the start carries the mark "surveyed" and stays."""
    import numpy as np
    from kit import light, unfold
    from mathutils import Matrix, Vector
    f, seen = FIT[site], set()
    for o in objects:
        if o.parent or o.get("surveyed"):
            continue
        m = o.matrix_basis
        still = all(abs(m[i][j] - (i == j)) < 1e-6 for i in range(3) for j in range(4))
        if o.type == "MESH" and still:
            me = o.data
            if me.name in seen:
                continue
            seen.add(me.name)
            if site in BENDS:
                cut(me, BENDS[site])
            v = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", v)
            v = np.array([f(*p) for p in v.reshape(-1, 3).tolist()], np.float32)
            me.vertices.foreach_set("co", v.ravel())
            me.update()
            unfold(me)
            light(me)
        else:
            p = Vector(f(*m.translation))
            o.matrix_world = Matrix.Translation(p - m.translation) @ m      # the world matrix, which town.py reads next
