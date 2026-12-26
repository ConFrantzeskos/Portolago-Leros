"""Market, 1936. A trial of lift-out timber shutters in the white bays.

front(width) returns a cut list in metres from the left jamb. Use boards in
place of fronts.boards to add it to an existing kit.Body. 'way' in that call
is in absolute path stations. Material keys are those of fronts.looks().

The straight top and the dark band are visible. The grooves, the stops and
the material itself are guesses. The corner takes narrow, flat leaves.
"""

from math import ceil
from typing import NamedTuple


class Piece(NamedTuple):
    left: float
    right: float
    bottom: float
    top: float
    face: float
    back: float
    finish: str
    flat: bool = False


def front(width, way=None, *, corner=False, height=2.42, head=3.24):
    """Use local metres. Set way=(0, width) to leave the entire shop open."""
    if not (width >= 0.1 and 0.2 < height < head):
        raise ValueError("Check the clear width and heights")
    spans = [(0, width)]
    if way is not None:
        a, b = way
        if not 0 <= a < b <= width:
            raise ValueError("Opening outside the bay")
        spans = [(0, a), (b, width)]

    out = [Piece(0, width, height, head, -.194, -.204, "pane"),
           Piece(0, width, height-.052, height, -.128, -.205, "board")]
    for lo, hi in spans:
        if hi == lo:
            continue
        if hi-lo < .05:
            raise ValueError("A sliver cannot take a shutter")
        n = ceil((hi-lo) / (.46 if corner else .8))
        pitch = (hi-lo) / n
        # The shoe stops at the opening. The head runs across it.
        out.append(Piece(lo, hi, 0, .042, -.126, -.201, "board"))
        for i in range(n):
            x = lo+i*pitch
            out.append(Piece(x+.0015, x+pitch-.0015, .042, height-.052,
                             -.149, -.178, "board", True))
            if i:
                # A pale rebate, so the 3 mm joints do not print as black rules.
                out.append(Piece(x-.014, x+.014, .042, height-.052,
                                 -.178, -.193, "board"))
    return out


def boards(o, f, a, b, way=None):
    """Keep the rails on the original curve. Each shutter is a chord."""
    from kit import Path
    p = f.path
    corner = any(part[0] == "arc" and p.at[i] < b and p.at[i+1] > a
                 for i, (part, _) in enumerate(p.parts))
    opening = None if way is None else (way[0]-a, way[1]-a)
    for leaf in front(b-a, opening, corner=corner):
        x, y, z, top, face, back, key, flat = leaf
        if flat:
            line = Path.poly([tuple(p.map(a+t, 0, face))[:2] for t in (x, y)])
            o.block(line, 0, line.length, z, top, 0, back-face, key)
        else:
            o.block(p, a+x, a+y, z, top, face, back, key)
    return o
