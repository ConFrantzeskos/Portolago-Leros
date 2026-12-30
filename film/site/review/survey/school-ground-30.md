# The school and the approach from the water

30 December 2026 · follows [370](ground-30.md), [two blind readings](school-last-30.md) and [E128](../evidence/ground-30-verdict-antigravity.md)

**The school has moved 20 cm east and 58 cm south.** The centre of the round court is E 2939.70, N −3986.65. I held the turn at −104.37° and the ground at 1.30 m. I changed no opening, step, sea wall, road or kerb. The five alarms on the place are gone with no wider margin. The rule that weighs the evidence still fails three new tests below. I withhold my votes on 2, 3 and 4 as requested in [the order](../briefs/codex.md).

## How much confidence the three photographs carry

I read O0470 and C0067 for the forecourt and checked the earlier measurements on three other views. This is a repeat using published marks. The two blind readings of O0626 were made before this check.

**O0626, late 1940s.** I solved [Antigravity's ties](../evidence/o0626-ties.json) with [photogrammetry.py](../../../../pipeline/engine/photogrammetry.py). The school supplied no tie. The check uses 17 standing points and leaves the six customs house corners out. The fit gives 0.938 px RMS per coordinate, all 17 inliers. The camera stands at E 3020.361, N −3937.335, height 28.934 m, looking 270.612° with 4.312° down and roll −0.561°, focal length 1913.476 px. The image is 1200 × 746.

[Ten marks before and after](school-coping-30.csv). I used the sheet coordinates of [E128 §2](../evidence/school-o0626-antigravity.md) on the two placements with that same camera. Positive means the model lies right or down. All four point checks are nearer in x. The coping corner misses by +9.35 px against +21.53. The window jamb misses by +7.43 against +19.77. The line of the six classroom parapet marks goes the other way. It lies 3.33–4.65 px below the print, formerly 1.64–3.03. I cannot reproduce the 8–10 px upward miss reported for 370 with this camera and these six marks. At 4× the high corner still stands to the right of the masonry and the top of the long coping is below the white edge. Check the rear edge separately when judging the shell.

**O0693 and E0051.** I repeated [the camera tests of 370](ground-30.md) after carrying only the school's marks to the new place. For O0693 I used [11 outside ties](../evidence/o0693-ties.json) plus 18 candidate marks from [365](bend-corners-29.csv), six on the customs house, three on Via Querini and nine on the school. For E0051 I used [the eight outside ties](../evidence/e0051-ties.json) and [the thirteen marks](../evidence/school-place-antigravity.md). I used the same 1998 × 1466 Commons download as in 370. Its checksum differs from the catalogue copy. O0693 agrees with its catalogue checksum.

| View | Marks used to set camera | School marks left out | RMS distance on print | Across the sightline |
|---|---|---:|---:|---:|
| O0693 | 11 outside plus 18 candidates of 365, nine on the school | 16 | 6.49 px | 0.267 m |
| E0051 | 8 outside plus the seven odd school marks | 6 | 4.94 px | 0.144 m |
| O0693 | 11 outside alone | 25 | 44.31 px | 1.697 m |
| E0051 | 8 outside alone | 13 | 35.32 px | 1.065 m |

[Move the points 90 cm, keep each camera still](school-checks-30.csv). In the first two rows every displacement increases the miss. With only outside marks, moving east improves both. That is the weakness of these two views. The camera can slide a long way with little cost in the distance. At 4× the arches line up in E0051 and the outer curve and round windows follow O0693 when some school marks set the view. Without those marks the arch crowns and the near edge of the court plainly miss. The small first pair of numbers tests the remaining edges within a registered view. It cannot settle the position. The decision rests on [the combined solution](school-last-30.md) with the third view and a separate check on the picture of 2024.

## Who can place the school

The middle of the front is at 2936.7452, −3962.2018. The solution from photographs alone gives 2936.79, −3962.24. Its miss plus common uncertainty is 0.0589 + 0.38 = 0.4389 m inside the 0.50 m limit. I kept the three raw readings as they were. The five neighbours put the error of the picture at −1.384, −0.256, scatter 0.766 m. The distances below include the full doubt on the correction.

| Reading | Miss after correction | Miss plus doubt | Within 1.50 m |
|---|---:|---:|---|
| fit | 0.440 | 1.300 | yes |
| c_fit | 0.646 | 1.506 | no |
| microsoft | 0.720 | 1.863 | no |

One source places the school. Only the first reading of the 2024 picture confirms it. Removing the customs house leaves no near neighbour. Removing the middle station of Via Querini changes the correction to −1.33, −0.57 and leaves a 0.91 m miss on c_fit that the canon flags. This sensitivity goes with the place.

## Three ways to break the rule

Run `python3 film/site/review/survey/step_30.py` with the project Python. The [test](step_30.py) uses the current [canon](../../../../pipeline/vision/canon.py) on copies in memory. It returns a failure while any of these counterexamples stands. The 66 existing cases pass, including Antigravity’s three.

1. **Moving the origin of the sheet changes the verdict.** Take each of the 38 points of the school's outline as the reference, carrying its grid point with it. The houses do not move. The outline changes by at most 10⁻⁸ m. Points 0 and 34–37 now fail. With the first point the furthest station is 180.93 m away. The rule uses the drawing origin, which the draughtsman can put anywhere. Measure from the named middle when there is one, otherwise from the centre of the footprint. For the school this gives 67.75, 152.78, 129.16, 133.14 and 152.44 m.
2. **A house under another name can be its own near neighbour.** Replace the customs station with a point called other at the school's own middle. The other four are all too far away. The step passes. Test the position against the footprint as well as the name. With no close point and with duplicate far stations the present check rightly refuses the step.
3. **One bad wall can give a corrected picture a power it did not have.** Take a 12 by 8 m box, two pictures corrected by the same four neighbours and no other survey. Five marks on one wall read perfectly. The house rightly fails. Put just the last mark 0.90 m out. The wall receives a warning on layer 5 but the place passes on layer 4. Even 2.40 m does it. The single wall exception in `against` puts the corrected picture among the sources that place the building. Keep the wall warning and limit a corrected picture to confirmation, subject to the same test of miss plus doubt.

In a separate trial in memory I used the named middle or footprint centre, excluded any station covered by the footprint or closer than 10 m to its centre and applied the ordinary rule for a corrected picture in the wall case. All 66 controls and the new checks passed. The real school result stood. I have left the shared rule for the builder to settle.

**Antigravity E131.** I also tested [the proposed limit on uncorrected pictures](https://github.com/ConFrantzeskos/Portolago-Leros/blob/3b7aa48/film/site/review/evidence/canon-step-audit-antigravity.md) with those changes. Requiring both the miss and its uncertainty to stay within 1.50 m on such a picture leaves villa 2 and the hospital confirmed. Only workers’ house 14 loses its second source. I agree with E131 on all three. The 1.861 m miss at 14 cannot confirm a tolerance of 1.50 m. The builder adopted this limit and recorded the gap at grade C in e9d44db. I repeated my three tests there. All three still fail, and the trial repairs still clear them. This is separate from the wall exception above. All 66 controls still pass.

## Where the school meets the walk

O0470 and O0471 in *School 80 years*, p. 13, figs. 23–24, show the same view. Count it once. C0067, the front in 1944, recurs as O0422 and G0106. Both views show open uneven ground by the approach. There are steps at the building. On [the 1934 elevation](../../archive/school-front.jpg) the portico rises 0.65 m and the stairs end beside it. O0693 shows a later fence and wall. I find no evidence for a continuous riser beside the historical footpath. The precise bank is inferred.

[The change in the ground](../../../../pipeline/vision/town.py) lets the soil in the school's plot and two cells beyond its ends take the ordinary footpath edge level. Along the path there is a strip one grid diagonal wide, 10 mm below the tread. Beyond that I let five rows of soil take the fall, averaging the four neighbours with twice the centre 48 times. Only the earth moves. The two cells around buildings stay protected. The smooth strip and bank do not receive the random roughness of open ground.

**Control.** I built the whole town twice at 9c45c63 with the school in exactly the same new position. These paired builds precede e9d44db and its extension of the town hall plot. The first build used the old bank. The numbers below are on the saved terrain, including the final surface roughness. They differ slightly from the design grid.

[Read the same 46 crossings twice](school-bank-30.csv). The first vertex is ground directly under the paving. The next is soil on the plot, one 1.25 m grid interval in the direction given. For each eastward row I continued to seven vertices in total. All heights are metres above the town datum.

| Ground change at the edge | Crossings | Old bank, m | New bank, m |
|---|---:|---:|---:|
| South | 36 | +0.3395 to +0.4576 | +0.0040 to +0.0135 |
| Of those, in the reported rectangle | 8 | +0.4389 to +0.4576 | +0.0040 to +0.0106 |
| North | 10 | −0.1917 to −0.0765 | −0.0110 to +0.0040 |

All twenty southern eastward lines in the table rise continuously to the yard. Including two lines beyond the cut at each end, the greatest rise in any interval on those 24 sections falls from 0.478 to 0.109 m. Of 545,098 terrain triangles, 825 changed. Of these, 34 exceeded one in three before and none do now. The steepest fell from 0.3825 to 0.1885, and at the north end from 0.2250 to 0.0997. The steep ground hidden under the road and kerb there is unchanged.

319 grid points moved, 314 by more than 1 mm. The greatest cut is 0.455 m at 2931.25, −4006.25 and the greatest fill 0.195 m at 2926.25, −3920. None belongs to the walk, carriageway or building masks. The nearest changed point is 3.307 m from the school. The 191,017 triangles of the footpath have identical vertices in the same order. The 3,174 terrain triangles outside the regular grid are identical too.

**What I saw.** Four matching views on both saved models. The strip of regular teeth is clear in the old view down the bend and at eye height looking along it. It disappears in both new views and from the approach to the court. The small local step and round ends of the apron remain at the five arches. These are clay views of the school with its streets and shore.

**Joins.** `nettest.py` passes. [The four paving surfaces](codex-methods/drape_29.py) cover all 13,286 source plans after the 0.2 mm tolerance. No face points down or has zero plan area. On the saved mesh the two end boxes have 0.02260 and 0.02296 m² of thin joints. Neither box nor the run between has an opening left after a 3 mm inward offset. No overlap with the carriageway. A planted 10 mm opening survives this test. A 4 mm joint does not.

**Audit.** [mesh_audit.py](../../../../pipeline/engine/mesh_audit.py) gives identical reports on both school extracts apart from the filename. It examined 285 objects against eight ground meshes. The same 68 contact warnings, 14 elevated objects outside the test, 54 topology warnings, no thin sheets and one material over the limit remain. On the whole town it examined 2,173 objects against ten meshes, with 343 contact warnings, 464 elevated objects outside the test, 440 topology warnings, two thin sheets and 16 materials over the limit. A warning needs inspection. For example one abacus is measured against the ground when its support may be a desk.

## Other plots

I tested 29 ordinary plot outlines at the saved grid edges. I took the vertex under the paving within 1 mm in plan, the next more than 10 mm clear of it and inside the plot, at least 20 cm from a building outline, within 45 mm of the intended plot height. This excludes the four separate villa gardens, market and shelter. [Forty edges exceed 30 cm](plot-edges-30.csv). Positive means up into the plot.

| Plot | Count | Largest step, m |
|---|---:|---:|
| Palazzina 10 | 8 | +0.905 |
| Regina | 5 | −0.807 |
| Palazzina 5 | 2 | +0.583 |
| Casa Rossa | 6 | −0.535 |
| Sailors’ barracks | 8 | −0.371 |
| Town hall | 8 | +0.365 |
| Workers’ house 14 | 1 | +0.313 |
| Club | 1 | +0.309 |
| Palazzina 8 | 1 | +0.306 |

These are leads. A garden wall or a retained terrace can require just such a step. The school is the only plot changed. Check the new town hall boundary in the review of the older house.
