"""Two loose exterior studies for the pre-1934 perspective, Martinoli & Perotti p. 230.

Use build(2) or build(3) with the builder's kit on sys.path. Metres. Origin
at the middle of the front for 2, at the plan centre for 3 as in gonia-26.
Use 3 instead of gonia-26 at the same grid point. Never place both.
No registry or placement. The E15 parapet trial uses build(3, parapet=9.9).
That value is a hypothesis for the 1935 print, not a surveyed height.

Visible on 2: a single low roof, two gridded wings, deep central shade.
On 3: three axes each way, two floors, a central projection, a low hip.
The dimensions, hidden faces, materials and construction are hypotheses.
These are exterior sets. No claim about the stair or internal plan.
"""

from shapely.geometry import box


def _light(o, path, holes, s, z, width, height, leaves=2, rows=3):
    from kit import casement, rect, ledge

    holes.append(rect(s, z, width, height))
    casement(o.wood, o.panes, path, s, z, width, height, leaves, rows,
             mat="door", d=-0.16, muntin=0.036 if leaves > 2 else 0.024)
    ledge(o.trims, path, s - width / 2 - 0.09, s + width / 2 + 0.09,
          z - 0.10, 0.15, 0.10, "stone", into=0.15)


def _door(o, path, holes, station, floor, width, height, glazed=True):
    from kit import rect

    holes.append(rect(station, floor, width, height))
    o.door(path, station, floor, width, height, d=-0.21, glazed=glazed)


def _balcony(o, span, level):
    from kit import Path

    r = span / 2
    o.trims.slab(box(-r, -1.12, r, 0.12), level - 0.19, level - 0.025, "stone")
    for sign in (-1, 1):
        x = sign * (r - 0.48)
        o.trims.cube(x - 0.11, -0.91, level - 0.32, x + 0.11, 0.04, level - 0.18, "trim")
        o.trims.cube(x - 0.095, -0.51, level - 0.56, x + 0.095, 0.04, level - 0.31, "trim")
    a = r - 0.075
    line = Path.poly([(-a, 0.01), (-a, -1.045), (a, -1.045), (a, 0.01)])
    for z, size in ((0.07, 0.012), (0.90, 0.019)):
        o.iron.block(line, 0, line.length, level + z, level + z + 2 * size,
                     size, -size, "iron")
    for p, q in zip(line.at, line.at[1:]):
        count = round((q - p) / 0.125)
        for i in range(count):
            x, y, _ = line.map(p + (q - p) * i / count, 0)
            t = 0.019 if i == 0 else 0.009
            o.iron.cube(x - t, y - t, level - 0.035, x + t, y + t, level + 0.92, "iron")


def form(o, number, *, parapet=None):
    """Append one study to empty gonia Works. All other scenery stays outside."""
    from kit import Path, rect, steps
    from gonia import hip

    if parapet is not None and (number != 3 or not 8.1 <= parapet <= 11.0):
        raise ValueError("Parapet study is for 3 only, between 8.1 and 11 m")
    if number == 2:
        # A 7.2 m recess separates the two glazed rooms.
        a, depth, top, floor, throat = 12.0, 10.8, 5.35, 0.36, 3.60
    elif number == 3:
        a, depth, top, floor, throat = 6.147, 12.804, parapet or 7.10, 0.36, 0.90
    else:
        raise ValueError("Use 2 for the mess or 3 for the quarters")
    path = Path.poly([(-a, 0), (a, 0), (a, depth), (-a, depth)], closed=True)
    holes = []
    footprint = box(-a + 0.12, 0.12, a - 0.12, depth - 0.12)
    o.floors.slab(footprint, floor - 0.19, floor, "hall")
    steps(o.plinth, -throat, 0, throat, 0, "y0", floor / 2, 0.34, 2, "stone")
    for p, q in ((0, a - throat), (a + throat, path.length)):
        o.plinth.block(path, p, q, -0.12, 0.66, 0.045, -0.02, "base")
    if number == 2:
        holes.append(rect(a, floor, 2 * throat, 4.03))
        for sign in (-1, 1):
            _light(o, path, holes, a + sign * 7.74, 1.02, 6.86, 3.37, 6, 4)
            x = sign * 1.20
            o.trims.cube(x - 0.12, 0.045, floor, x + 0.12, 0.32, 4.41, "trim")
            o.plinth.cube(x - 0.17, -0.01, floor, x + 0.17, 0.37, 0.69, "stone")
            o.inner.cube(sign * (throat + 0.09) - 0.09, 0.36, floor,
                         sign * (throat + 0.09) + 0.09, 2.84, top, "inside")
        o.inner.cube(-throat, 0.36, 4.39, throat, 2.69, 4.52, "inside")
        back = Path.poly([(-throat, 2.65), (throat, 2.65)])
        openings = []
        _door(o, back, openings, throat, floor, 1.86, 3.27)
        for s in (1.2, 6.0):
            _light(o, back, openings, s, 1.15, 1.34, 2.48)
        o.inner.wall(back, 0.19, floor, top, openings, "inside")
        o.floors.slab(box(-a - 0.48, -0.72, a + 0.48, depth + 0.48),
                      top - 0.21, top, "roof", "trim", "inside")
        o.trims.block(path, 0, path.length, top - 0.36, top - 0.20, 0.22, -0.045, "trim")
        rows, rear = [floor], (-9, -5, -1.5, 1.5, 5, 9)
    else:
        upper = 3.86 if parapet is None else 0.5 * parapet + 0.18
        rows, rear = [floor, upper], (-3.78, 0, 3.78)
        for z in rows:
            _door(o, path, holes, a, z, 1.72, 2.64, glazed=z == upper)
            for s in (-3.78, 3.78):
                _light(o, path, holes, a + s, z + 0.78, 1.18, 1.86)
        _balcony(o, 3.44, upper)
        o.floors.slab(footprint, upper - 0.24, upper, "planks", under="inside")
        for x in (-2.26, 2.26):
            o.inner.cube(x - 0.08, 0.36, floor, x + 0.08, depth - 0.36, top, "inside")
        o.trims.block(path, 0, path.length, top - 0.27, top, 0.19, -0.02, "trim")
        if parapet is None:
            o.floors.slab(footprint, top - 0.23, top - 0.03, "inside")
            hip(o, -a, 0, a, depth, top - 0.15, rise=0.34, over=0.55, seed=3)
        else:
            o.floors.slab(footprint, top - 0.81, top - 0.55, "roof", under="inside")
            o.trims.block(path, 0, path.length, top - 0.05, top + 0.025, 0.21, -0.42, "stone")
    for z in rows:
        for start in (path.at[1], path.at[3]):
            for offset in (2.35, depth / 2, depth - 2.35):
                _light(o, path, holes, start + offset, z + 0.76, 1.18, 1.72)
        for u in rear:
            _light(o, path, holes, path.at[2] + a + u, z + 0.85, 1.27, 1.79)
    o.walls.wall(path, 0.38, -0.24, top - (0.13 if number == 2 else 0),
                 holes, "wall", "inside", "trim")

    if number == 3:
        for body in (o.walls, o.trims, o.plinth, o.wood, o.panes, o.iron,
                     o.floors, o.inner, o.tiles):
            body.v[:] = [(x, y - depth / 2, z) for x, y, z in body.v]


def build(number, *, parapet=None):
    import gonia

    name = {2: "Mess and club", 3: "Single officers’ quarters"}[number]
    o = gonia.begin("Gonià study • " + name)
    form(o, number, parapet=parapet)
    return gonia.end(o)
