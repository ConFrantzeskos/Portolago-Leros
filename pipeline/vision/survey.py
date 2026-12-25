"""Corrections from the survey of the town centre, and what they rest on.

Each building was first modelled on its own sheet, scaled from a printed plan. The survey then measured the same walls
from four independent sources: an aerial print of the late 1930s, two drone photographs published by KAAF Architects,
and present-day building outlines (Microsoft). One camera was solved for each photograph on the market tower, whose
levels KAAF drew, and on corners seen in both. The points below agree to about 0.3 m.

  Cinema   Bernabiti's plan carries the figure 15.00 m across the hall. The model had it 16.08 m wide, traced from a map.
           Measured: 14.9 to 15.0 m wide, 41.4 m long over the drum, 10.6 to 11.0 m to the coping. All three are 0.93
           of the model, so the building is scaled evenly by that much.
  Hotel    The tower is 8.5 m square, as on Bernabiti's sheet and as modelled. The wings were drawn too long: 35.0 m from
           the tower to the cinema instead of 35.8, and 17.8 m from the tower to the north-west corner instead of 19.5.
           The west wing stands 1.2 m behind the tower, as on the pencil sheet and in the photograph of the late 1930s.
           Today's outline gives 0.8 m. The printed plan, as traced, gives 2.0 m. Heights come down by 5.5 %.
  Town     Plan as modelled, within 0.3 m of the present outline. In all three photographs its copings stand lower:
  hall     9.0 m over the pavement and 12.4 m to the drum, against 9.6 and 13.0 on the sheets. Heights come down by 5.5 %,
           the same proportion as the hotel's. Its lost wing was longer to the bay than the sheet; see townhall.py.
  Hotel and cinema had stood about 9 m and 7 m too near the bay, a slip in placing the first outline.

Functions take a point on the old sheet and return the measured one, still on the same sheet axes. The sheets' own origins
do not change, so cameras and plots go through the same function as the walls.
"""


def along(v, points):
    """Piecewise-linear map through (from, to) points, continued beyond both ends."""
    for (a, p), (b, q) in zip(points, points[1:]):
        if v <= b:
            break
    return p + (v - a) * (q - p) / (b - a)


TOWER = [(0.12, -0.38), (35.92, 34.52), (44.42, 43.02)]                  # x: party wall, east and west faces of the tower
WING = [(0.12, -0.38), (35.92, 34.52), (37.04, 35.64), (43.20, 41.82)]    # x: the same, for the wing north of the tower
DEPTH = [(-24.08, -31.40), (-15.50, -25.00), (-7.52, -16.00), (-2.10, -11.12), (6.40, -2.62)]
PORCH = [(4.94, -4.08), (32.30, 22.30), (33.30, 23.23)]                   # y: the cinema's portico, from the hotel's face


def hotel(x, y, z):
    return along(x, WING if y < -2.09 and x < 43.4 else TOWER), along(y, DEPTH), z * 0.945


def cinema(x, y, z):
    out = along(y, PORCH) if x > 0.35 and y > 4.0 else -12.29 + (y + 4.89) * 0.93
    return -0.40 + (x - 0.10) * 0.93, out, z * 0.93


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


def refit(site, objects):
    """Move every vertex of a finished building to its measured place. Loose pieces keep their size and only move."""
    import numpy as np
    from mathutils import Matrix, Vector
    f, seen = FIT[site], set()
    for o in objects:
        if o.parent:
            continue
        m = o.matrix_basis
        still = all(abs(m[i][j] - (i == j)) < 1e-6 for i in range(3) for j in range(4))
        if o.type == "MESH" and still:
            me = o.data
            if me.name in seen:
                continue
            seen.add(me.name)
            v = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", v)
            v = np.array([f(*p) for p in v.reshape(-1, 3).tolist()], np.float32)
            me.vertices.foreach_set("co", v.ravel())
            me.update()
        else:
            p = Vector(f(*m.translation))
            o.matrix_world = Matrix.Translation(p - m.translation) @ m      # the world matrix, which town.py reads next
