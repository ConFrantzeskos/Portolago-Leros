# Ten houses against their roofs on the picture of 2021 · 2 January 2027

**What was asked.** Each house was placed from the picture of 2024 and, for some, the Microsoft outlines. Does a second reader, on another picture, find it in the same place? Codex had read roof corners on the picture of 2 July 2021 before this was asked ([eaves21-codex.csv](../eaves21-codex.csv)). Nobody had held them against the town.

**How.** [lean.py](lean.py) compares each marked corner with the same corner of our own roof, taken by rule from the built town ([lean.csv](lean.csv)). The height of a roof throws it sideways on a picture from space, and these roofs are all 7.3 to 8.8 m high, so they are thrown alike. The throw is taken from the nine other houses, never from the house under test. At one height a throw and a plain shift can't be told apart: a fit by height (condition number 97) did worse, 1.70 m against 1.48 over all corners, so the plain shift stands.

**What came out**, after the turn of four houses below:

```
palazzina-05  2 corners   middle off by  0.63 E  0.47 N   worst corner 0.96 m
palazzina-06  1 corners   middle off by -0.50 E  1.00 N   worst corner 1.12 m
palazzina-07  2 corners   middle off by  1.18 E -0.38 N   worst corner 2.88 m
palazzina-08  2 corners   middle off by -1.48 E -0.59 N   worst corner 2.51 m
palazzina-09  2 corners   middle off by  0.25 E  0.60 N   worst corner 1.33 m
palazzina-10  2 corners   middle off by  0.57 E  0.39 N   worst corner 0.95 m
workers-11    4 corners   middle off by  0.29 E -0.83 N   worst corner 1.54 m
workers-12    2 corners   middle off by  0.31 E -1.18 N   worst corner 2.10 m
workers-13    2 corners   middle off by -0.62 E -1.45 N   worst corner 1.71 m
workers-15    3 corners   middle off by -0.22 E  1.32 N   worst corner 1.97 m
all 22 corners: 0.98 m east and west, 1.09 north and south, worst 2.88
```

The corners are good to about a metre each way. That confirms that each of the ten stands where it is drawn and isn't its neighbour. It doesn't place a wall to half a metre, and no house was moved on its word.

**Left out, with the reason.** Workers 14: two marks fall up to 21 m away, on another roof. The hospital: several wings, and no rule says which corner is meant. No soft mark was dropped. Overhangs are not in the comparison: both sides are roof edges.

**Four houses turned, once.** The petty officers' flats 06 to 09 were drawn on the directions of the sheet. The walls themselves lie about two degrees round on the picture of 2024, and the net of all sources says so at far beyond its own margin (chi-square 14 to 27 for three unknowns, where 7.8 is the limit at 19 in 20; no other house passes it). They now stand as the net has them:

| House | turn before | now | its middle moved |
|---|---|---|---|
| palazzina-06 | −101.59 | −103.41 | 0.15 m |
| palazzina-07 | −101.59 | −103.13 | 0.15 m |
| palazzina-08 | −73.42 | −75.21 | 0.14 m |
| palazzina-09 | 114.10 | 111.92 | 0.46 m |

The roof corners neither support nor refuse the turn: they scatter too much (the whole set is 0.98 by 1.09 m before and after). It rests on one picture. The middles are measured at the drawing's own origin.

**What I would sign for each house** is in [houses-builder.csv](houses-builder.csv). Where a second reader has read a house, the margin is the worse of what the net says and the worst miss he found. Where nobody could read it, it is the worst miss found at any house that could be read, 2.88 m, because a house that can't be checked has no claim to do better than those that were. The State's own survey covers the warehouse. The shelter's mouth is an assumption: the hospital's margin and the 3 m that its drawing leaves open.

**Codex's judgement, 07:05 UTC** ([long-edges.md](long-edges.md)). Before opening this page Codex read the long western eaves of the four houses again, on both pictures. Those readings are good to four degrees at best, so they can't tell the old setting from the new. The four turns stay as working values, and the limits to be signed will cover both settings. The plain shift holds: 1.47 m over all corners, by Codex's own sum. The worst corner is 2.883 m and has to be written 2.89, rounded outwards. With one vote for each building, and not for each corner, it's 2.93, and that is the figure for the houses nobody could read.

Seen by: the corners by Codex, the comparison by the builder, both judged by Codex.
