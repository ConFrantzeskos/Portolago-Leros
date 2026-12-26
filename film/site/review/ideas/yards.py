"""Aerial, c. 1940. Study, in house sheet metres. +y points to the back.

All dimensions are inferred. Pass usable deck, or rear court after removing
stairs, planting, paths and downpipes. Keep head houses off a roof unless a
stair actually comes through it. No line or laundry. No builder dependencies
until build(). Example with the villas palette:

    works = yard(rear_court, side="right")
    objects = build(works, group, mats)
    option = roof(deck, 7.36, landing=(7.1, 3.4), seam=11.5)

landing is the outside front left of the stair enclosure. The threshold faces
-y. The caller retains the stair flight and slab opening. A seam is an x
coordinate in unobstructed roof, separate from the enclosure and outlets.
"""
from dataclasses import dataclass, field
from math import ceil

from shapely.affinity import translate
from shapely.geometry import Point, box
from shapely.ops import unary_union


@dataclass
class Work:
    name: str
    pieces: list = field(default_factory=list)

    def put(self, plan, z, top, key):
        if not plan.is_valid or plan.is_empty or top <= z:
            raise ValueError(self.name)
        self.pieces.append((plan, z, top, key))

    @property
    def outline(self):
        return unary_union([p for p, *_ in self.pieces])


def house(name, x, y, z, w, d, high, closed):
    b = Work(name)
    def block(x0, y0, x1, y1, lo, hi, key):
        b.put(box(x+x0, y+y0, x+x1, y+y1), z+lo, z+hi, key)

    # Return walls, square reveals, deep shadow at the door.
    wall = box(x, y, x+w, y+d)
    shell = wall.difference(wall.buffer(-.15, join_style=2))
    stop = w-.28 if not closed else 1.21
    door = box(x+.28, y-.01, x+stop, y+.18)
    b.put(shell.difference(door), z, z+2.04, "wall")
    b.put(shell, z+2.04, z+high, "wall")
    if closed:
        block(.28, .09, stop, .135, 0, 2.04, "joinery")
        for u in (.28, stop-.055):
            block(u, .049, u+.055, .09, 0, 2.04, "joinery")
        block(.335, .049, stop-.055, .09, 1.97, 2.04, "joinery")
        block(.335, .06, stop-.055, .09, .01, .13, "zinc")
        block(.96, .042, 1.085, .09, 1, 1.028, "iron")
    else:
        b.put(wall, z-.025, z+.035, "pave")
    lid = wall.buffer(.08, join_style=2)
    b.put(lid, z+high, z+high+.115, "coping")
    b.put(lid.buffer(-.07, join_style=2), z+high+.115, z+high+.136, "roof")
    return b


def roof(deck, level, landing=None, seam=None):
    """A measured landing only. Keep both ends of the low divider open."""
    parts = []
    free = deck.buffer(-.18)
    if landing is not None:
        x, y = landing
        hut = house("Stair", x, y, level, 2.46, 3.62, 2.27, True)
        clear = box(x+.18, y-1.12, x+1.36, y)
        take = hut.outline.union(clear)
        if not free.covers(take):
            raise ValueError("Landing or approach outside usable roof")
        parts.append(hut)
        free = free.difference(take.buffer(.16))
    if seam is not None:
        _, y0, _, y1 = deck.bounds
        strip = box(seam-.065, y0+.38, seam+.065, y1-.38)
        if y1-y0 < 1.2 or not free.covers(strip):
            raise ValueError("Move divider clear of openings or stair")
        divider = Work("Low roof division")
        divider.put(strip, level, level+.165, "coping")
        parts.append(divider)
    return parts


def yard(plan, level=0, side="left", tank=True):
    """Fit one open wash-house along the back. Reserve a dry approach."""
    if side not in ("left", "right"):
        raise ValueError("Which end of the rear wall?")
    x0, y0, x1, y1 = plan.bounds
    width = 3.87 if tank else 2.96
    # Work along the rear boundary before moving forward. Leave 0.15 m clear.
    x = y = None
    for j in range(max(0, ceil((y1-y0-3.14)*5)+1)):
        b = y1-2.26-j*.2
        for i in range(max(0, ceil((x1-x0-width)*5)+1)):
            a = x0+i*.2 if side == "left" else x1-width-i*.2
            if plan.covers(box(a, b-.98, a+width, b+2.26)):
                x, y = a+.23, b
                break
        if x is not None:
            break
    if x is None:
        return []
    shed = house("Wash-house", x, y, level, 2.5, 2.03, 2.19, False)
    basin = Work("Twin trough")
    def add(item, shape, lo, hi, key):
        item.put(translate(shape, x, y), level+lo, level+hi, key)

    for u in (.41, 1.87):
        add(basin, box(u, 1.19, u+.19, 1.82), .035, .52, "plinth")
    rim = box(.31, 1.14, 2.19, 1.84)
    add(basin, rim, .52, .60, "chip")
    for u in (.39, 1.29):
        rim = rim.difference(box(u, 1.22, u+.82, 1.76))
        add(basin, box(u+.38, 1.50, u+.42, 1.88), 1.095, 1.135, "zinc")
        add(basin, Point(u+.40, 1.52).buffer(.018, 6), 1.03, 1.095, "zinc")
        add(basin, Point(u+.40, 1.52).buffer(.027, 8), .60, .604, "iron")
    add(basin, rim, .60, .88, "chip")
    out = [shed, basin]
    if tank:
        store = Work("Covered cistern")
        floor = box(2.5, .85, 3.47, 1.98)
        add(store, floor, 0, .15, "plinth")
        add(store, floor.buffer(-.045, join_style=2), .15, 1.38, "wall")
        add(store, floor, 1.38, 1.46, "coping")
        add(store, box(2.72, 1.14, 3.25, 1.70), 1.46, 1.49, "zinc")
        out.append(store)
    return out


def build(works, group, mats):
    """Use the same house colours. Each item remains independently removable."""
    from kit import Body
    result = []
    for item in works:
        b = Body(item.name, group, .003)
        for shape, z, top, key in item.pieces:
            b.slab(shape, z, top, key)
        result.append(b.make(mats))
    return result
