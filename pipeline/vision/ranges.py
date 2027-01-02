"""The two smaller ranges south of the Caserma Regina, as plain volumes (regina-low and regina-long in canon/places.toml).

Drawn in July 1934, standing on the hill photograph O0616 and on the vertical photograph of 1943 (O0365). The year between is not known. Outline and height are
the roofs of today, which Codex measured (survey/older-01.md): 2.5 m of doubt in place and in height. So nothing is drawn on the walls: O0616 shows one row of
windows on the low range and two on the long one, and until somebody has laid out those rows a bare wall says more than a guess. Parapet and colour (inferred).
"""
from shapely.geometry import Polygon

import canon
from hospital import Works, common
from kit import Path

KEYS = ("regina-low", "regina-long")
SITES = {k: dict(site=k, **canon.place(k)) for k in KEYS}
VIEWS = {}                                    # no portrait of a bare volume


def build(key="regina-low"):
    d = canon.settled(key)
    foot = Polygon(d["foot"])
    ring = list(foot.exterior.coords)[:-1]
    if not foot.exterior.is_ccw:
        ring.reverse()
    o = Works(f"Volume of {key}", common())
    o.walls.wall(Path.poly(ring, closed=True), 0.45, -1.0, d["high"], [], back="inside")
    o.floors.slab(foot.buffer(-0.4, join_style=2), d["high"] - 0.55, d["high"] - 0.3, "roof")
    return o.group, o.mats, o.make()
