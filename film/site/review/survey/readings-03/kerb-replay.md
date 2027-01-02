# The street heights checked against the print · Codex · 2 January 2027

**Update after a fresh reading.** [The edge check](kerb-edges.md) identifies 13B with the arcade apron. Keep its original value below for audit and exclude it from the kerb maximum alongside the four separate hotel marks.

**First replay.** Use the local heights for all 48 marks. The [original plane comparison](comparison.csv) remains available beside the [street comparison](kerb-levels.csv). No one shifted a mark, fitted a height to a kerb or moved the street. The apparent passes at the island and the north side street still need independent control.

## Repeating the measurement

I took each [1940 pixel](kerbs-pixels.csv) through [ray_to_z](../../../../../pipeline/engine/photogrammetry.py) and solved for the intersection with [the pavement](../../../../../pipeline/vision/canon.py). I bracketed the root of height minus pavement height from 0 to 5 m and used Brent's method. The builder iterated the height from 1.20 m. We used the same camera and the same height surface. This checks the calculation. One exposure still supplies one witness.

At 1.20 m the rays return the recorded points to within 0.0065 m in plan. At each local level the points project back to the pixels within 0.000001 px. The two calculations agree within 0.005 m for height and for signed distances at both levels after one correction. At **market 8B**, a 40 m extension through the starting point of a closed ring had become the nearest line. The finite ring gives −0.28 m at 1.20 and −0.30 m locally, in place of −0.01 and −0.02. Neither maximum changes.

Project onto the finite line first. Only where an open line ends, resolve the vector across and along its last centimetre. A positive cross distance is left of the line in its recorded direction. The [earlier end test](kerb-ends.md) remains the record at 1.20 m. As the ground rises, 16B also moves past the end. No terminal stone is confirmed by any of these five.

| Mark | Local height m | Beyond end m | Signed across m | Full distance m |
|---|---:|---:|---:|---:|
| 12A | 0.97 | 5.58 | +1.29 | 5.73 |
| 13B | 1.22 | 2.22 | +2.84 | 3.60 |
| 16B | 1.78 | 0.99 | +0.54 | 1.13 |
| 21A | 2.59 | 1.20 | −0.07 | 1.20 |
| 24B | 1.93 | 5.83 | +0.03 | 5.83 |

## Four places in the [original photograph](../../../archive/aerial.jpg)

**Mercato.** At 9A, (890,306), the last light band fades into road between rows 306 and 309. The lower step projects near (891,301). At 9B, (1116,250), two changes of tone near columns 1111 and 1118 bracket the read. The line projects near (1110,250). The [survey](../../../../../pipeline/vision/canon/streets.toml) sets the lower step 1.87 m from two fronts and 2.45 m from the north. A pale gutter up to 1.2 m wide can separate that step from the road. It cannot by itself explain all of 9A. Keep both misses, −1.78 and −0.76 m, and retain the measured step.

**Post office.** 13B at (430,127) may follow the foot of the openings. A fainter strip extends under it. At column 430 the end tangent projects to row 133.7, near the second strip at 133–135. The finite end projects at (420,135). I would keep the 2.84 m transverse miss. Identifying the second strip from the projection alone would select the answer we wanted.

**Customs house.** 14A and B at (360,858) and (431,857) follow the upper lip of one pale stripe between shadow and the next roof. The brightest part lies at rows 859–861. The model projects near rows 849.6 and 849.3. Both differences have the same sign, −1.25 and −1.17 m. A parallel gutter, height error or displaced line needs checking against the other view. Keep both readings.

**Hotel and cinema.** The band on rows 10 and 40 lies between a palm and the cinema roof. It could be the inner walk. The roof hides the join. All four marks remain excluded from the outside kerb comparison, even 10A which now misses by only 0.15 m. At the cinema, 11A and B still count at +1.16 and +1.08 m. A step is possible. Retain the 1.50 m limit.

## Sensitivity and the two shop blocks

Repeat the ray at each local height minus and plus 0.50 m, with the nearest point recomputed. The results below are maximum absolute cross distances in metres on each run. This is a sensitivity test. It supplies no measured distribution of height error.

| Run | Lower | Local | Higher |
|---|---:|---:|---:|
| Upper shops | 0.498 | 0.521 | 1.009 |
| Lower shops | 0.725 | 0.489 | 0.925 |
| North side street | 0.933 | 0.432 | 0.665 |
| Planted island | 0.463 | 0.273 | 1.000 |

The earlier 0.80 m proposal rested on the flat plane. For the two shop blocks I would carry at least **1.01 and 0.93 m** until the heights and the shared camera fit can be checked independently. The island's western edge has changed. On the side street the gutter is distinct from the kerb and part is hidden. The [sheet](../../../../../pipeline/vision/canon/acceptance.csv) carries these four holds. For the other runs the local comparison and the maker's own margin both apply, whichever is larger. All figures are working limits. The individual [reading doubts](kerbs.csv) remain in force.
