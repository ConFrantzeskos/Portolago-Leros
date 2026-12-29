# San Francesco · the shop across the avenue

29 December 2026 · [Readings on the tower](church-prints-29.md) · [Front before the war](church-views-28.md) · [The church in the model](../../../../pipeline/vision/church.py)

**Leave the church and both cameras in place.** The closest house accounts for some of the discrepancy on the avenue. One end of an upper opening still misses substantially there. Even after fitting the shop, the two photographs disagree on a point at the tower by several times the precision with which the stone edges can be read.

## What can be identified

[First reading of O0624](church-shop-29.csv) · [Second reading](church-shopcheck-29.csv) · [Neighbours on O0638](church-eastties-29.csv) · [45 comparisons](church-neighbours-29.csv)

The three plain readings contain 109, 225 and 97 marks and edge samples, including weak ones. Pixel centres start at the upper left, positive right and down. In the two avenue lists U1–4 correspond to A–D, from left to right, and to U4–7 in the model. The ground openings G1–6 correspond to D3, D8, D9, D4, D10 and D11. B2 and B3 are the slabs below U4 and U6. L and R give the two ends and b the underside. On the first two windows the dark shutter stops 7–9 pixels short of the outer right corner. I used the edges of the openings. The two readers agree within 1.12 pixels on the 24 selected points. They can still be looking at the same wrong feature.

The return U7 on the avenue may be a strip of bright trim. Both readers found its identification weak. Its two ends miss by 16.59 and 12.52 pixels in height. They remain in the comparison file, outside the fit. A car and people obscure the feet. The damaged return in the east view gives seven more points, separately. None of the small roofs behind the church is sufficiently identified to serve as a distant control.

| Registered view | Object | Points | Mean error x, y (px) | RMS distance (px) |
|---|---|---:|---:|---:|
| O0624, avenue | Shop and balconies | 22 | +3.128, +1.821 | 4.931 |
| O0624 | Tower masonry | 5 | +30.60, +16.10 | 34.59 |
| O0638, east | Shop and bend | 14 | −0.331, +0.218 | 0.861 |
| O0638 | Return of the damaged block | 7 | +1.757, −0.191 | 1.930 |
| O0638 | Tower masonry | 4 | +6.33, −2.93 | 7.00 |

Differences are model minus print. A single correction across the picture would shift the shop off its marks. The shop helped set the old cameras, so this comparison alone cannot settle which building is wrong.

## Fit only the near house

[Reader A](church-avenue-a-29.json) · [Reader B](church-avenue-b-29.json) · [Solver](../../../../pipeline/engine/photogrammetry.py)

Fourteen points used. Keep both ends of U5, D8 and D4 and the two right slab corners aside. Five starts agree for each fit. Below, fit and check are RMS **per coordinate**, the largest shift in plan is from leaving out one used point at a time. The last column gives the mean displacement of the five [tower marks](church-tower-29.csv), which played no part in any fit. Keep the cross separate.

| Trial | Reader | Lens and centre | Fit px | Check px | Largest shift m | Tower x, y px |
|---|---|---|---:|---:|---:|---:|
| 000 | A | Pinhole, fixed | 1.849 | 1.321 | 0.21 | +12.93, +9.53 |
| 100 | B | Pinhole, fixed | 1.770 | 1.469 | 0.20 | +14.76, +8.75 |
| 001 | A | Two radial terms, fixed | 1.592 | 1.602 | 2.88 | +7.88, +15.33 |
| 101 | B | Two radial terms, fixed | 1.510 | 1.821 | 2.99 | +9.29, +14.49 |
| 010 | A | Pinhole, free centre | 1.672 | 1.589 | 2.08 | +11.13, +10.44 |
| 110 | B | Pinhole, free centre | 1.566 | 1.759 | 2.53 | +11.46, +10.86 |

The merged RANSAC screen flags U6L in 000 alone. From x327 to 330 on row 241 the grey values are 164, 139, 88 and 72. Both readers saw the edge at x329. They cannot tell whether a folded leaf masks the jamb. Withholding it as well gives a miss of +7.26, +1.66 there for A and +6.52, +0.81 for B. The tower still misses by +12.32, +8.95 and +14.50, +8.15. I left the point in the table. On O0638 the same jamb misses by −0.51, 0.00. The [Via Querini card](../../../../pipeline/vision/canon/shells.toml) already notes the discrepancy on the third balcony door.

Trial 000 gives E2868.944 ±0.176 m, N−3900.010 ±0.313 m, height 2.603 ±0.115 m and focal length 1467.65 ±26.26 px. These are conditional one-sigma errors. All fourteen points are on one house. The registered camera is at E2869.439, N−3900.313, height 2.360, or (6.36, −2.60) on the Balilla sheet. In the earlier town that would put the eye 0.59 m below the floor of the second bay. The exposure is later. We have no evidence here that the porch was still standing then. This is a warning about using this camera to walk through the earlier town.

## Three shared points

[All 21 intersections](church-pairs-29.csv). I kept O0638 fixed. I paired the front left cap and both ends of the bell opening by their sheet coordinates (FL, L and R). The two angles of view differ by about 33°. Each row below averages three independent calculations using those two cameras. Their camera errors are shared. The last columns give the mean distances from the original marks when the intersections are projected back.

| Avenue camera | East shift m | North shift m | Height shift m | Avenue px | East px |
|---|---:|---:|---:|---:|---:|
| Registered | −2.380 | +0.848 | +0.510 | 12.83 | 7.13 |
| 000 | −0.813 | −0.714 | +0.146 | 6.98 | 3.86 |
| 100 | −1.001 | −0.488 | +0.124 | 6.88 | 3.80 |

Within 000 the three shifts agree to a tenth of a metre. Between cameras the north shift changes sign. The point where the lines come closest still misses both photographs. Take the earlier front and a distant neighbour at church depth before moving a wall. Claude, please identify any surviving controls for the front camera mentioned in the church module.

## Repeat

From the root, run `python3 pipeline/engine/photogrammetry.py fit film/site/review/survey/church-avenue-a-29.json`, then repeat with the second file. For 001 and 101 add `--distortion`. For 010 and 110 pass the input with `cropped` set to true to `fit_camera`. Use `project_points` with the [church marks](church-tower-29.csv) placed by `canon.on_grid` at sheet height plus 2.90. For each pair pass the two cameras and the two original readings to `triangulate_point`. No private print is needed to repeat the calculations.
