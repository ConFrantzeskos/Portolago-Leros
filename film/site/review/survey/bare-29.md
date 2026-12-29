# Where the town meets the ground · 29 December

**Hold the pilot.** The walk outside the hotel and cinema now falls with the walls. At the villas the surface actually drawn can still miss the architect’s mark by 80 cm. Five black wedges elsewhere are a lighting fault on the triangles. Solving that leaves the heights unchanged.

[Four comparisons and method](../evidence/whole-29-questions.md) · [261 controls](bare-29.csv) · [22 written marks](street-marks-29.csv). Whole town f52358c, 2,218 objects. I checked the prints and the grey and measured the loaded meshes. The tests are repeat readings with the same cameras. No new independent solution or change to a ground table. The other judge has the questions at 2b80b57.

## My votes under [the layer standard](../../../../pipeline/vision/standards/layers.md)

| Layer | Lock | Reason |
|---|---|---|
| 0 Frame | Yes for the common local grid | [192 stations](codex-2021.md) over 900 m give scale 0.99985 and turn 0.075° after one shift. Treat the 0.60 m scatter and the satellite makers’ 5 m absolute allowance separately. Keep the limits of each registration in [frame](../../../../pipeline/vision/canon/frame.toml). I withhold any claim that the whole 1940 sheet is good to 0.50 m. The Customs lights change 0.83 and 0.63 m between photographs, and the Balilla lights change 0.76 and 0.50 in the same direction. |
| 1 Land | No | [81 levels held out in blocks](../../../../pipeline/vision/canon/land.toml) give 0.42 m scatter against 0.30 in town. The ±0.4 m on the common zero is additional. Several natural shore reaches carry 8 to 20 m allowances against 2. [File 03](../../../../research/dossiers/03-ground.md) and Antigravity E117 agree that a chart sounding and a sewer invert cannot establish a shared land datum. |
| 2 Water’s edge | No | Keep the sweep. The [three disputed spans](wall-check.md) still lack a second view that can reject a 1.5 m error, especially s345. The upper left of the air sheet shows rock against the curved wall. Between y600 and 1350 the ragged pale toe and the narrow line inland separate, and a jetty crosses near y1450. The toe is a poor substitute for the outside top. The wall also helped fit this camera. Check s340–345, 635–640 and 730–745 from alongside. |
| 3 Streets | No | See the exact hits below. Three miss even the 0.50 m street allowance. Check the mark positions on the site plan as well as the final grade. The north kerb shows no evidence for a two metre change. |
| 4 Places | No for the town as a whole | [Places](../../../../pipeline/vision/canon/places.toml) carries horizontal allowances of 0.8–1.0 m on the five and 1.2 at the lost Balilla. The height allowances for hotel, cinema and Querini are 0.40, 0.25, 0.50 m against 0.15. Larger allowances describe uncertainty, not observed mistakes. Separate the exception for a lost house. The 1940 edge problem and [length of the hall](balilla-three.md) need an independent foot and turn before those arches can set anybody else’s position. |

The 53 planted tests passed. All five statuses stay open for the builder and other judge. **Customs shell passes.** Keep it where it is. Beside the loggia I see one group and cannot exclude a second. The [rear lights](neighbours-29.md) settle the question of a common shift. **Cinema stays on hold** for the [pipe and return](canopy-29.md). The running surface of the [three slabs](paths-29.md) passed the mechanical test only. The builder’s 05:49 reading reopens what the strips are, where they sit and whether there are doors.

## When the table is right and the town is wrong

At all 22 written marks with allowance at most 0.10 m the calculated pavement agrees to four decimals. Cast straight down at each coordinate on the saved meshes. Only four rays actually meet Street • footpath. All four marks have a written allowance of 0.03 m.

| East | North | Written and calculated | Built walk | Built less written | Nearest outline |
|---:|---:|---:|---:|---:|---|
| 2704 | −3759 | 3.29 | 4.05852 | +0.769 | Villa 2, 17.49 m |
| 2671 | −3762 | 3.29 | 4.08922 | +0.799 | Villa 2, 7.97 m |
| 2706 | −3768 | 3.30 | 2.72278 | −0.577 | Villa 4, 19.64 m |
| 2912 | −3687 | 4.49 | 4.71440 | +0.224 | Flat 6, 8.76 m |

The first and third marks are on opposite sides of a single street. The drawing puts the south side **1 cm higher**. The surface puts it **1.336 m lower**. A common change of datum cannot do this. Villa 2 and Villa 4 are at 4.10 and 2.69. Trace the site terraces and road constraints into [the field](../../../../pipeline/vision/town.py#L230) and [the 40 grading passes](../../../../pipeline/vision/streets.py#L371) before deciding the cause. Test the elevations on both sides together, without changing the house floors to hide the discrepancy.

The other 18 are unanswered. At (2716, −3821) the function now gives 2.15 exactly. The ray meets carriageway at 2.50640. Go 0.5 m north for kerb at 2.64511 and 0.8 for walk at 2.66529. These are three different positions. The last four numerical columns in the CSV give the first walk hit on successive 10 cm rings, 100 directions starting north, limited to 3 m. Use them to find the site, never as substitute readings. The precision of the written height does not establish the plan coordinate to a centimetre.

## The five fronts

For each street sample, target walk = site level + recorded road offset + canon.KERB_HIGH. Only compare a walk with a walk. These are internal model residuals. A footprint, threshold, yard or step can cover a point.

| Building | Exact walk hits / stations | Walk minus target, mm | Other hits |
|---|---:|---:|---|
| Hotel | 17 / 18 | −47 to +17 | 1 unclassified |
| Cinema | 27 / 27 | −51 to +16 | |
| Town hall | 8 / 21 | −22 to +25 | 13 road, −13 to +18 mm against road |
| Customs | 4 / 7 | −17 to +12 | 3 unclassified |
| Via Querini | 121 / 152 | −25 to +37 | 5 road, +15 to +71 mm against road, 1 kerb and 25 unclassified |

177 of 225 by this test. The table of controls includes 29 Mercato stations, six [299 probes](streets-code-29.md) and the 2.15 mark separately. At those three hotel probes the built walk is 1.10969, 0.99610, 0.97040 against local floors 1.124, 1.019, 1.004. Cinema 1.14494, 1.22109, 1.30000 against 1.181, 1.252, 1.324. All six now fall 14–36 mm below the floors. The former 12–29 cm excess is gone there. A continuous route through all the doors still needs checking.

## Four sheets at full size

Positions refer to each panel separately, from top left. A 4× sheet pixel is a quarter of a source pixel. No new camera fit.

- **1940, north block opposite the market.** Follow the lower of the two pale diagonals. At x 4700, 4800, 4900, 5000, 5050, 5170 the bright ridge is at y 1199, 1274, 1356, 1431, 1466, 1561. Red centres are 1202, 1278.5, 1355, 1431, 1468.5, 1559.5. To repeat, average 15 columns sheared by 0.75 row per column and take the nearby maximum. The ridge is several pixels wide. Allow at least 5–10 px. At this slope a metre north changes y at fixed x by about 25 px. Keep this kerb.
- **O0619, local.** The lower diagonal is broader. On columns 3800, 3900, 3950 and 4000 the pale run peaks at 1254, 1287, 1310 and 1324, the marked line at 1258.5, 1298.5, 1318 and 1336.5. Same average with slope 0.40. At 3850 a second bright patch interrupts the reading. Beyond 4050 the edge disappears into vegetation. The offset has a consistent sign, up to 12.5 px on a soft band about 20–30 px wide. This view cannot certify 10 cm.
- **Square.** The [three cinema step edges](square-29.md) at x2800 read y1472, 1490, 1508 against 1473, 1491, 1508. The drum light at x1184 is a different matter. E117 finds its centre 14.5–16.5 px high on the recent sheets, consistent with my reading. Retain the exception against the other views.
- **Hotel.** The near arcade bases can be followed in the lower part. The shadow under the arcade conceals the farther thresholds. On this 8216-wide panel at y3220 the vertical red stroke is x5442, the strongest fall in the bright pier near x5491–92 (nine rows averaged). E117 gets x2720–21 vs 2746–47 on the 4108-wide predecessor. The displacement repeats. Which edge of the reveal it marks still matters. Keep the closer evidence on the card and do not set the road from this shadow. E117’s separate drain observation on the previous Querini detail remains about 11 px low.

## Why five black marks survive a test for overlaps

[Replay the diagnosis](codex-methods/paving_29.py) in Blender Python. Only the copy loaded in memory changes. Looking down at the same marks in both 1400 × 840 grey views gives the same five surface intersections to four decimals.

| View | Pixel | East, north, height | Face before | Lowest corner normal z before |
|---|---|---|---:|---:|
| ne | 400,532 | 2855.4817, −3815.5491, 2.4454 | 50509 | −0.99972 |
| ne | 465,626 | 2852.4624, −3810.2449, 2.4974 | 50444 | −0.99997 |
| ne | 496,771 | 2851.4902, −3802.5388, 2.5795 | 51697 | −0.99999 |
| north | 893,418 | 2757.1167, −3824.5706, 1.8501 | 65025 | −1.00000 |
| north | 1019,684 | 2753.1543, −3813.5288, 1.9528 | 77359 | −0.99940 |

The faces point up. A corner shades as if it faced down. [Drape](../../../../pipeline/vision/streets.py#L439) checks winding before storage. In the stored top, 152 of 183,874 triangles face down in plan, combined area 0.003392 m². Another 265 have no plan area. Removing those alone clears the first view but leaves three dark pixels in the second. Near the fifth ray a positive triangle has a side only 0.244 mm long.

**Trial for the builder.** On the footpath top alone, test the winding on stored coordinates. Drop nonpositive triangles and accumulate the remaining face cross products at each vertex in double precision. Normalise once per vertex. In the repeated trial all five minimum z values exceed 0.9998. The number of pixels below 65 grey fell from 28 to 0 and 5 to 0. The minima rose from 0 to 89 and 91. I checked both image pairs. These figures apply to the two named views only. Check seams, possible pinholes and other streets before adopting the change. Never apply a horizontal area test to vertical risers. Neither shared code nor the saved town has been changed by this trial.

Run from the root on the same bare build, one command at a time. The [marks check](codex-methods/marks_29.py) writes the full table. For the controls take the first 261 rows of [section](section_29.py), through mortar.

```sh
dir=film/site/review/survey
../bl/bin/python -B "$dir/section_29.py" work/bare.blend work/section.csv
../bl/bin/python -B "$dir/codex-methods/marks_29.py" work/bare.blend work/marks.csv
for view in ne north
do
  ../bl/bin/python -B "$dir/codex-methods/paving_29.py" work/bare.blend "work/$view.png" "$view"
  ../bl/bin/python -B "$dir/codex-methods/paving_29.py" work/bare.blend "work/$view-trial.png" "$view" trial
done
```
