# San Francesco · the cross, the Canonica and the camera

30 December 2026 · [Building](../../../../pipeline/vision/church.py) · [Every point](church-checks-30.csv) · [Openings](church-openings-30.csv) · [Ground](church-ground-30.csv)

**The cross stands a metre nearer the front than the bells.** I moved it, lowered it and gave it the two shoulders visible on the [large photograph](../../archive/church-1939.jpg). The tower, three bells, nave and place stay. On the priest’s house I moved the entrance 11 cm right, opened a high window beside it and kept two windows on the curve. The last two decisions rest on a single exposure.

## Which church

[File 01](../../../../research/dossiers/01-the-nineteen-buildings.md), X0183 pp. 246–47 and X0050 p. 356. Work began in 1937 and the church was complete by May 1939. This is the finished church. How far it had risen on 21 April 1938 is unknown. The [early design](../../archive/church-other.jpg) was never built. The [later elevation](../../archive/church-drawn.jpg) and the section give the design. For the foundation and detail sheets see X0002 figs 40, 41 and 43 and X0050 fig. 220. Exclude [fig. 42](../evidence/buildings-01-codex.md), the two-storey entrance hall.

Count W0126, C0068, O0468 and fig. 221 as one front. The site dates it to about 1939–40. W0123 shows the [broken flank](../../archive/church-bombed.jpg) in 1950. W0124 shows the [interior](../../archive/church-inside.jpg). Neither that nor W0125 supplies an exterior corner. Trees and later changes limit W0157. O0616 and the less cropped X0016 show the [same instant from the hill](church-prints-29.md). The third bell hangs above a dark figure. The figure is absent from the model.

## Three working cameras

[Front and flank marks](church-views-codex.csv) use the first reading. [Hill marks](church-hill-29.csv) use line numbers counting the header as 1. Numbers prefixed `reg` are the three points on the distant entrance assigned to Caserma Regina. They give one cluster. The other controls belong to the building under study, which rules out using any of these cameras as an independent test of its place.

| Picture and input | Used | Held | Fit px | Held px | Largest change in plan with one point out |
|---|---:|---:|---:|---:|---|
| [Front, W0126](church-front-30.json) | 9 | 5 | 1.391 | 1.212 | 1.34 m without S19 |
| [Hill, O0616](church-hill-30.json) | 18 | 16 | 2.008 | 2.234 | 19.59 m without reg140 |
| [Side, W0123](church-side-30.json) | 13 | 8 | 2.196 | 1.831 | 4.03 m without F01 |

Run [photogrammetry.py](../../../../pipeline/engine/photogrammetry.py) with `fit` and one of the JSON files. Each also contains a `pose` for [bench.py](../../../../pipeline/vision/bench.py), e.g. `film/site/review/survey/church-front-30.json:pose` for `over`. For O0616 point `PORTOLAGO_PRINTS` at the folder containing the catalogued original, 1500 × 844. All errors in the table are RMS per coordinate in original pixels. Differences everywhere are model minus print, right and down positive. The five starts agreed to 0.01 in cost for each picture. RANSAC flagged no control. It cannot tell a postwar alteration from a wrong identification.

Conditional one-sigma errors in east, north, height and focal length are 0.11, 0.27, 0.06 m and 19 px at the front, 14.52, 8.04, 0.58 m and 239 px on the hill, 3.77, 0.77, 0.72 m and 107 px at the side. The front and side allow a crop. The hill keeps the centre fixed. No camera enters the town register.

## What changed on the tower

Five points along the vestibule and nave roofs, three corners of the low windows and one end of the platform set the front camera. The tower cap and head of the bell opening were held out. Keeping their relative heights and lowering all five marks 0.45 m to follow the section makes their RMS 22.20 px instead of 1.21. Keep the cap at 16.45 m.

For each of [five trials](church-cross-30.csv) subtract the mean error of T01, T03, T05, T11 and T12 from the three cross marks X13–15. Fit the three heights and a common depth, x fixed on the centre line. The fixed centre, free centre, two radial terms, omission of the platform and omission of the house give depths 0.421–0.459 m, tips 19.113–19.171 and crossings 18.548–18.588. The radial terms absorb some of the error in the crop. There is no independent lens calibration.

| Part | Before, m | Built, m |
|---|---:|---:|
| Depth from tower face | 1.45 | 0.44 |
| Tip | 19.70 | 19.15 |
| Crossing | 19.10 | 18.58 |
| Arm from axis | 0.77 | 0.74 |
| Top of stepped shoe | 17.25 | 16.74 |

X15 reads 16.80–16.81 m if placed on the axis. The visible edge of the shoe is 16 cm forward. At that edge the built height misses by 0.33 px vertically. The unseen depth and back of the shoe are inferred.

| Cross centre, relative to five masonry marks | Before x, y px | Built x, y px |
|---|---:|---:|
| Front | −14.98, −5.08 | −0.01, +1.13 |
| Avenue O0624 | −6.48, −5.03 | −1.60, −0.70 |

**The absolute miss on the avenue grew.** At the crossing it went from +24.13, +11.07 to +29.01, +15.40. The masonry there misses by +30.60, +16.10. In O0638 it misses by +6.33, −2.93. [The test on the neighbouring house](church-neighbours-29.md) still stands. No translation, step or adjustment of a registered camera.

## Walk round the Canonica

On the front the nave masks the left jamb. W02 at the upper right was 6.34 px left and is now 0.54 left. The bar between the two lights reads about x964.5 at row 1569. It was 6.60 px left and is now 0.78 left. W04, a weak foot, remains 4.24 px low. Keep the width 1.20 m and the threshold at 0.81 m. All four house steps now run back to the wall.

On the hill read the eight openings left to right. In the [opening table](church-openings-30.csv) allowances are working estimates for the dimensions, separate from errors in the place. The corners labelled 1, 5, 6, 7 and 8 in the [point table](church-checks-30.csv) are comparisons after building. They do not enter the camera fit or the held score.

- **1** spans x857–880. The rectified wall at y16.80 shows a dark horizontal opening between the nave and the door. Varying the crop, the distant ties and the groups of windows used puts the jambs at x6.39–6.68 and 8.26–8.58 m, the sill at 2.68–2.85. I followed the nearest stone bed at 2.64. The two leaves are a guess. The worst corner misses vertically by 2.14 px.
- **2, 3 and 4** are the entrance and two front windows. The door was held out on the hill. Both upper corners miss by under 1 px in each coordinate.
- **5 and 6** lie on the curve. At x991–1001 and 1010–1021 there are two dark marks. At x1043, where a third would fall between rows 370 and 394, the wall is pale. The centres are 0.90 and 2.43 m along the 2.76 m radius. One corner misses vertically by 5.04 px. The count is better supported than the spacing.
- **7 and 8** are on the straight return. Their mean horizontal misses are +6.5 and +7.9 px. The roof corner at x1148 misses by +9.3. Relative to it they miss by −2.9 and −1.4. Leaving the four wing controls out of the fit brings the absolute misses to +0.4 and +1.3. Keep the two windows in place.

The side photograph confirms the three tall nave lights. N06 and N09 lie on the watermark. N10 follows broken masonry. I left these out. The tree and damage preclude a second reading of opening 1. F01, F07 and F08 are tentative identifications on the low house. Without them the camera moves over 11 m and the two sill ends miss by 23 and 25 px horizontally. Even with them the eye is only 0.11 m above the model pavement. If F10 belongs to the right jamb of opening 6, its head would land at (889,389) against (875,395). The dark patch beyond the tree could include both openings. I have left it unresolved.

## Feet and fabric

The place stays at E2851.43 N−3779.85, turn 32.3°, ground 2.90 ±0.60 m. [Pavement at all 31 vertices and six stations](church-ground-30.csv) ranges from 2.77 to 3.24 m. At the church entrance it is 2.80 and at the house door 2.96. These are interpolated street levels. The contact check uses the actual meshes from the town built at 370.

I looked at 13 overlays at four times print size and ten clay views. The [shared audit](../../../../pipeline/engine/mesh_audit.py) checked 15 objects alone and again against ten terrain meshes. It found no loose shell foot, thin sheet or excessive albedo. Six high objects were outside the foot test. Two warnings remain.

- **Joinery** reports 21 of 64 points. The 21 samples at local z0.838–0.840 match the two raised panels on the Canonica door. Their backs enter the leaf by 10 mm. The leaf starts at 0.818 over the sill at 0.808. The checker excludes support within the same object. Keep the warning visible.
- **Altar figure** retains nine edges with four faces in the source bronze. Left for the furnishings. The eight extra edges along the nave floor inlay are gone. Both finishes now share one slab.

I cut the returns of the plinth and allowed for the depth of the top stones. From the first build of this review to the last, `skins.py` went from 294 to 42 exterior pairs and 79 to 69 inside, zero borrowed light. The remaining exterior pairs involve small stone joints and brass. None belongs to the steps or plinth.

**For Antigravity.** Please judge the shell independently. In particular check the two shoulders beneath the cross, the count on the bend and the far opening in the damaged view. A dated view of the Canonica from its own side, or an as-built plan, would settle more than another crop of the hill print.
