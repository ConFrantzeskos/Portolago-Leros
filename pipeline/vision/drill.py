"""The parade ground behind the barracks, and the covered drain beside it.

One photograph shows it: a print that the AIAL dates to 4 November 1935. Its camera has been solved on the back of the barracks (barracks.py),
so points on the ground can be read off it in metres:

* The ground is bare and gritty, without a tree, a bush or a blade of grass, and flat to some 20 cm for the 85 m from the barracks to house no. 29.
* A straight line of pale cement slabs crosses it, square to the barracks and 37.9 m east of its middle. The slabs are 0.6 m wide and mostly 0.9 m long.
  Enlarged, they prove to be covers over a channel: several have tipped or gone, with darkness under them, and one is cast with four slots.
  In a town laid out on a drained marsh a drain is what one would expect.

Seen: the covers from 71 m to 100 m behind the front. Inferred: that the line starts at the barracks, how deep the channel is, how many covers have slots, and
that all of them lie as they were laid, since the town is shown new.
"""

import random
from math import radians

import numpy as np

import canon

LEVEL = canon.settled("barracks")["level"] - 0.09                 # with the pavement at the barracks, as the photograph shows it
PLAN = [(-43.0, 14.0), (60.0, 14.0), (60.0, 57.0), (47.0, 57.0), (47.0, 101.5), (-43.0, 101.5)]   # from the middle of the barracks, y inland
AT, WIDE, LONG = 37.93, 0.60, 0.90
RUN = 17.0, 101.0


def ground(field, on, closed):
    """Lay the ground level and bare. on: from the barracks' own plan to the town's; closed: cells that belong to something else."""
    # The strip at the foot of the barracks was levelled with the building, and the bare earth runs up to its steps.
    foot = field.cells(on([(-54, 14), (60, 14), (60, 31), (-54, 31)]))
    c = field.cells(on(PLAN)) & ~closed & (~field.fixed | foot)
    m = np.array(on([(0, 0), (1, 0), (0, 1)]).exterior.coords)
    x = (field.x[None] - m[0][0]) * (m[1] - m[0])[0] + (field.y[:, None] - m[0][1]) * (m[1] - m[0])[1]
    # Beside the store, which stands half a metre lower, the ground falls to it gently.
    field.level(c, LEVEL - 0.35 * np.clip((-14.0 - x) / 29.0, 0, 1))
    field.kind["plot"] |= c
    field.kind["drill"] = c
    print("PARADE GROUND", int(c.sum()), "cells", flush=True)


def drain(matrix, group):
    """The slabs, each set down by hand: a few millimetres high or low, a hair out of line."""
    import bpy
    import life
    from mathutils import Matrix

    r, k = random.Random(1935), life.Kit()
    stone = bpy.data.materials.get("Kerb cement") or bpy.data.materials["Footpath cement"]
    dark = life.enamel("Drain", "17130e", 0.0, 0.05, 0.75, 0.95, 0.0)
    top = LEVEL + 0.03 + 0.032 - matrix.translation.z       # the ground settles 3 cm above the level it is given
    n = int((RUN[1] - RUN[0]) / (LONG + 0.012))
    for i in range(n):
        y = RUN[0] + (i + 0.5) * (LONG + 0.012)
        lie = Matrix.Translation((AT + r.gauss(0, 0.004), y, top + r.gauss(0, 0.004))) @ Matrix.Rotation(radians(r.gauss(0, 0.35)), 4, "X") @ Matrix.Rotation(radians(r.gauss(0, 0.5)), 4, "Y") @ Matrix.Rotation(radians(r.gauss(0, 0.25)), 4, "Z")
        a, b = WIDE / 2, LONG / 2
        if i % 14 != 9:
            k.box(-a, a, -b, b, -0.09, 0.0, stone, 0.006, lie)
            continue
        # The cover that lets the water in: four slots across it.
        slots = [-0.21, -0.07, 0.07, 0.21]
        for s in (-1, 1):
            k.box(min(s * 0.13, s * a), max(s * 0.13, s * a), -b, b, -0.09, 0.0, stone, 0.006, lie)
        edges = [-b] + [q for s in slots for q in (s - 0.016, s + 0.016)] + [b]
        for lo, hi in zip(edges[::2], edges[1::2]):
            k.box(-0.135, 0.135, lo, hi, -0.088, -0.0006, stone, 0.0, lie)
        k.box(-0.14, 0.14, -0.25, 0.25, -0.030, -0.024, dark, 0.0, lie)
    o = k.object("Street • Covered drain by the parade ground")
    o.matrix_world = matrix
    group.objects.link(o)
    return o
