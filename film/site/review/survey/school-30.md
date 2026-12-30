# The school and the last bend · O0693, 30 December

**The school looks too far south-west. The footpath holds up better than the school's exact place.** With the camera and school solved together, all six half-building tests put the sea edge inland of the current wall at all twenty cuts. At station 500 the new estimate is 0.98 m inland. My earlier estimate of 0.45 m seaward depended on leaving the school fixed. Withdraw that end of [355](bend-29.md). I have changed no ground, place, camera or building.

[45 readings plus two exclusions](bend-corners-29.csv) · [43 fits](school-fits-30.csv) · [Each mark and its effect](school-marks-30.csv) · [Outer edge and road kerb](school-shore-30.csv) · [All sections](school-cuts-30.csv) · [Separate test on San Francesco](school-tower-30.csv)

## Place and uncertainty

I worked from the existing readings of O0693, before opening the other school solution or E124. I knew of the difference on the bend and of the old satellite registration issue. One photograph, even with several readers. The customs house and Via Querini stay exactly where they are. No wall, road, tree, water or satellite position enters as a camera tie.

| School | Current | Trial | Change | Local ±1σ |
|---|---:|---:|---:|---:|
| East, m | 2937.970 | 2939.683 | +1.713 | 0.829 |
| North, m | −3986.650 | −3985.434 | +1.216 | 1.146 |
| Level, m | 1.300 | 1.455 | +0.155 | 0.392 |
| Turn, degrees | −104.370 | −103.784 | +0.586 | 0.414 |

The plan turns anticlockwise about the point on the sheet at 54.4, 26.45. The local estimate of the correlation of east with north is −0.897. The long axis of uncertainty runs roughly south-east to north-west. The south-west to north-east component is better constrained. Errors in the two fixed buildings, camera model and shared architectural features do not enter those standard errors. Do not adopt the extra digits or the level as a survey.

The trial camera is E2947.551 N−4021.062 H27.621, azimuth 329.645°, down 20.037°, roll −1.046°, focal 1114.275 px. Its own east and north standard errors are 1.11 and 1.50 m with the school free. Freezing the school at that answer leads the shared solver to report only 0.16 and 0.20 m.

## How well it predicts the parts left out

RMS **distance** in native pixels, model minus print. Every row of the last two columns pools two separate fits. In the first I dropped the first, third and alternate remaining marks of that house in CSV order, in the second all the others of the same house. The other houses stay in. Each point in that column was predicted once while absent.

| Building | Marks | 355, all scored | Fixed, all fitted | Free, all fitted | Fixed, held halves | Free, held halves |
|---|---:|---:|---:|---:|---:|---:|
| Customs | 11 | 5.406 | 7.189 | 1.250 | 8.668 | 1.501 |
| Via Querini | 9 | 3.674 | 3.655 | 2.364 | 8.739 | 2.447 |
| School | 25 | 8.194 | 6.726 | 6.071 | 8.504 | 6.417 |

Across all 45 the fixed fit gives 6.359 px and the joint fit 4.688. The far coping S9 goes from 19.83 in 355 to 9.56 with the school fixed and 2.30 with it free. Left out altogether it misses by 5.31 px and the school changes by 0.16 m horizontally. RANSAC flags S6, SW2, SW3 and SP2 in the joint fit. I kept them. The long window jambs miss right and the wing corner misses left. Recheck the building before taking that discrepancy as a camera error.

Six half tests give +1.40 to +2.21 east, +0.52 to +1.52 north, +0.03 to +0.41 up and +0.40° to +0.67° in turn. The first portico mark SP1 alone moves the solution 1.14 m if omitted. The last ring window SO3 moves it 0.89 m. Drop all three ring marks together and the northing even changes sign. The half tests share much of each facade and underestimate that risk.

## Walk beside the water

[Continuous picks](bend-edges-29.csv) and [second reading at posts](bend-posts-29.csv), projected separately with the shared [ray_to_z](../../../../pipeline/engine/photogrammetry.py). Both tops lie at the assumed +0.80 m. Positive is seaward along the right normal of increasing station on the existing town wall. The signed offset of the outer top minus that of the kerb is the width. The full table gives east and north for both every 5 m. No extension over an unseen end. The second kerb runs out before station 500.

| Station | Outer, m | Range from six half tests | Kerb, m | Width, m |
|---:|---:|---:|---:|---:|
| 405 | −1.30 | −1.33 to −1.14 | −4.03 | 2.74 |
| 425 | −1.22 | −1.29 to −1.03 | −4.26 | 3.04 |
| 445 | −1.26 | −1.36 to −1.03 | −4.30 | 3.03 |
| 465 | −1.36 | −1.48 to −1.09 | −4.38 | 3.01 |
| 485 | −1.16 | −1.27 to −0.94 | −4.44 | 3.28 |
| 495 | −1.02 | −1.14 to −0.81 | −4.27 | 3.25 |
| 500 | −0.98 | −1.09 to −0.85 | −4.18 | 3.20 |

Median width 3.08 m. The widest spread at any one station across the six trials is 0.40 m on the outer top. A ±0.30 m change of plane moves that top up to 0.30 m. The second reader differs by 0.50 m at 405 and 0.007 m at 500. Changing picks by their individual allowances moves the top up to 0.28 m. These are separate trials. They do not establish 0.5 m absolute accuracy or a 1938 kerb.

## Does the same step put the church right?

No. Apply the school's translation in plan to the [nine masonry marks](church-tower-29.csv) without touching the cameras. In the registered avenue view the RMS distance grows from 34.59 to 55.71 px and in the east view from 7.00 to 21.23. In [the two shop fits](church-neighbours-29.md) it grows from 16.08 and 17.17 to 36.85 and 38.47. Adding the school's change of level also fails. Omit the cross throughout. A turn of one school about its own pivot is no reason to turn a church. Reject a single translation across town.

## Repeating the calculation

1. Start at the 355 near camera, 2000 × 1499, centre 999.5, 749. Leave S2 and S10 out as before. At each step apply the four school changes to its 25 grid points alone. Project all points with the engine’s `project_points`. Use SciPy least squares on the same per-coordinate pseudo-Huber loss at 1.5 px as `fit_camera`, equal weights, 7 camera and 4 school variables. Use centred offsets and three-point numerical derivatives. Run the five engine starts with a 2 m opposite school shift on the perturbed axis of the four displaced starts. All five agree on the solution to the precision needed here.
2. For joint covariance multiply the inverse normal matrix by the sum of squared transformed residuals divided by 79. Refit the camera alone with the shared `fit_camera` at the adjusted points to verify the solution, screen ties and check camera leverage. Refit all eleven parameters omitting one mark at a time for the separate school shifts in the marks file.
3. The pinhole is the primary comparison with 355. Freeing the centre moves it 30 px right and 59 down and worsens all three held tests. Two radial terms reduce held school error to 6.00 but raise Customs and Querini to 1.64 and 2.75. The extreme corner of that lens trial **fails the inverse check**. Pixel (9,1482) comes back at (−110.44,1570.39) with the current twelve iterations. I excluded its ground results and have a separate check for the engine. The pinhole rays return within 0.0000001 px and reproduce all 20 old offsets and widths at their published precision.
4. For the sections use the chord from each station to station +0.1 m. Intersect its ±15 m right normal with each back-projected trace. Leave a blank unless the intersection is a single point. The range columns use the six joint halves alone. The source of each input is on [the previous sheet](bend-29.md).
