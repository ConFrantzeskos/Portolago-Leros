# Customs house | Independent roof reading

What — Three outer top corners of the main parapet coping in the southwest aerial photograph. A shift to the wall below or the inner lip would compare different edges.

Source — KAAF photograph 2, `air-2024-south-west`, as returned by `bench.picture`, 6600 × 2600. Pixel centres from top left, x right and y down. The sheet enlarges the source by about two. Margins include blur and picking the edge, excluding camera and height error.

| Corner | x | y | Margin x, y | Edge read |
|---|---:|---:|---|---|
| NW | 5365 | 1010 | ±4, ±3 px | Far end of the sunlit west face, at the top of the north rim |
| SE | 6242 | 1052 | ±4, ±3 px | Rightmost end of the bright coping over the south face, below the red patch behind it |
| NE | 5848 | 941 | ±8, ±4 px | Far junction of north and east top edges, extended through a bright upright |

Sheets — Verified, layers, shell and engine. Inspected the three corners at sixfold enlargement and checked the two long edges against changes in brightness.

Seen by — Independent reader 02, found. Figures recorded before comparison.

Inferred — The NE junction is less certain. The tip of the bright projection above it is a different mark.

Needs — Test the same edges against a camera fixed without this building. A current roof alone cannot settle the position of the walls in 1938.

## Comparison with the held-out square

**Leave east and west open.** The signs in the two tests refer to different groups. The four-camera test asks to move the square east relative to its surroundings. The southwest photograph asks to move customs east relative to the square. One correction cannot cancel the other.

My NW, SE and NE marks fall 2, 4.5 and 4 px left of the first reader’s, and 2, 0 and 1 px higher. Repeating the calculation in `customs_gap.py` with my marks and the same weights, keeping the coping at 9.36 m, gives **+1.08 ± 0.34 m east, +0.87 ± 0.20 m north** for customs. The remaining error is 3.1 px RMS per coordinate. With separate x and y margins the shifts round to the same values. A planted 0.90 m translation in each cardinal direction came back with the correct sign. Moving customs 1.30 m west alone leaves NW, SE and NE misses of 22, 22 and 24 px respectively, measured in the image plane.

These margins cover point picking with the camera held fixed. Raising the assumed coping 0.15 m reduces the east correction to +0.57 m. Lowering it by as much gives +1.60 m. Leaving out one corner at a time gives +0.80 to +1.41 m. The other test drops from +2.17 m to +0.39 m when O0693 is withheld. The two readings of this roof agree in direction but share a photograph already used for customs. Neither test establishes a bound of 0.8 m. Retain the present position for trials pending independent control across the gap and a check of the coping level.

[Original test](../square-out.md) · [Calculation](../customs_gap.py)

For a repeat, use the three pixels above and 4, 4 and 8 px on both axes respectively. With my own x and y margins and a 0.15 m prior on height, the three-coordinate fit gives +1.196 ±0.540 m east, +0.928 ±0.301 m north and −0.033 ±0.140 m up. Retain that uncertainty when comparing the result to the limit.
