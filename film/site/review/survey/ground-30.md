# From the school to the mole · 30 December 2026

**One ground change for blind review.** The [school](../../../../pipeline/vision/canon/places.toml) moves 1.53 m east and 0.58 m north. The [outer coping](../../../../pipeline/vision/canon/edge.toml) comes 1.10–1.15 m inland between old stations 400 and 475, then 0.90 m at 500. Both ends of the mole's straight stay. The [walk, ground and road](../../../../pipeline/vision/town.py) share one kerb line. The bank work touches the backs of A1, B and A.

**The school remains open to a second measurement.** The agreed move is in the town. The independent camera tests below disagree with the adjusted views. [Claude's decision](school-settled-30.md) governs the position, without a change to the turn, floor, sheet point, footprint or marked points.

## Where the coping departs

[Sections at five metres, with 359 and 388 added](ground-bend-30.csv) · [All views, including those that cannot see the line](ground-views-30.csv)

Stations count along the **old** outer top from the round head in `7db350c`. Each cut is perpendicular to the next 0.10 m. Negative is inland. The second column in the CSV locates the same cut on the new line. The curves add 1.274 m to the length, so starting again at station 500 on the new line would test a different point. Blank cells have no reading.

| Old m | O0693 outer top | O0693 by posts | New outer top | Walk to road |
|---:|---:|---:|---:|---:|
| 355 | −0.42 | | −0.19 | 2.79 |
| 359 | −0.82 | | −0.26 | 2.84 |
| 365 | −1.21 | | −0.39 | 2.91 |
| 380 | −0.94 | | −0.78 | 3.00 |
| 388 | −0.90 | | −0.94 | 3.00 |
| 400 | −1.42 | −0.88 | −1.10 | 3.00 |
| 435 | −1.03 | −0.97 | −1.15 | 3.00 |
| 475 | −0.95 | −0.93 | −1.13 | 3.00 |
| 480 | −0.83 | −0.80 | −1.10 | 3.20 |
| 485 | −0.70 | −0.70 | −1.07 | 3.40 |
| 500 | −0.50 | −0.49 | −0.90 | 3.40 |
| 510 | | | −0.74 | 3.40 |
| 525 | | | −0.43 | 3.40 |
| 560 | | | 0.00 | |

**The photograph first separates consistently after 360.** At 359, moving the existing pick by its recorded uncertainty gives −1.73 to +0.29 m. At 365 it gives −1.68 to −0.75 and at 388 it gives −1.33 to −0.52. Farther west the lip is only a few pixels deep. The apparent difference at 325–345 grows with distance and then nearly disappears at 355. The other aerials do not show that excursion. I left the earlier sweep alone to the existing tangent at 331.30 and eased away there. By 350 the change is 12 cm.

Five new circular arcs share endpoint bearings with their neighbours. Two run into a 335.415 m arc concentric with the former one. Two more return to the old mole at E2912.7762 N−4073.3401. The largest separation at a join is under 0.001 mm. The last tangent differs from the straight by less than 0.000001°. These figures describe continuity of the drawing. They say nothing about survey precision.

**Around the corner.** The last high-camera coping pick falls near 501. A tree cuts across the low view. The 1933 print ends before the mole even though its mounting continues. At 505–560 the 2024 trace is 0.06–0.66 m seaward of the new line, the aligned 2021 trace 0.18–1.26 m seaward. These are [direct traces](wall-check.md) with only the 2021 whole-picture shift applied. They differ from the local step used for the settled satellite column. There is no evidence here that the full Via Querini step continues onto the mole. Along the straight at 565–595 the two traces lie 0.06–0.40 and 0.36–0.67 m out. They separate at the damaged tip, to 1.45 m on the 2021 picture at 610. The return to the straight is inferred. Neither the tip nor the straight moved.

## How the photographs constrain the bend

The old [edge](bend-edges-29.csv) and [post](bend-posts-29.csv) readings are fixed. For O0693 I used [photogrammetry.py](../../../../pipeline/engine/photogrammetry.py) on the [45 ties](bend-corners-29.csv) of 365, omitting S2 and S10 and translating school coordinates only. I then refined the seven pinhole parameters with the same projection, dividing each pixel residual by its recorded `reading_px`, soft L1 loss with unit scale. No wall point set either camera. Use `ray_to_z` at 0.80 m. The outward and return projection differs by under 0.000001 px. The 42 repeated cuts at 400–500 differ from the builder's two published columns by 0.010 m at most. Using equal pixel scales gives −0.46 and −0.69 m at 359 and 388. That sensitivity is in the CSV.

| Test, metres across the old normal | Cuts | RMS | Largest miss | RMS with 0.90 m planted inland / seaward |
|---|---:|---:|---:|---:|
| O0693 continuous edge | 21 | 0.241 | 0.435 | 1.046 / 0.802 |
| O0693 posts | 21 | 0.272 | 0.442 | 1.163 / 0.645 |
| O0693 Antigravity | 20 | 0.341 | 0.655 | 1.149 / 0.730 |
| Corrected satellite | 16 | 0.309 | 0.489 | 0.687 / 1.157 |
| Kerb against the settled mean | 21 | 0.208 | 0.458 | 1.047 / 0.781 |

These use the published rounded readings. Three traces of the same photograph count once. The mean of the available photo traces misses by at most 0.495 m, at 495. Antigravity's own trace differs by more than 0.5 m at all five cuts from 480 through 500. Across the 16 shared cuts the new line lies within 0.18 m of the midpoint between the photo mean and satellite. The planted shift checks sensitivity with the cameras held fixed.

**A good registration can conceal a poor camera.** The bare school was built with `bench.py build`. I inspected the unmarked prints and `bench.py over` pairs, including the two outside-only cameras from [E124](../evidence/school-place-antigravity.md). RMS below is radial distance in original pixels. Metres are transverse, using depth divided by focal length.

| School test | Points | RMS px | RMS m |
|---|---:|---:|---:|
| O0693 using all 45 marks, equal pixel scales | 25 fitted | 6.06 | 0.253 |
| O0693 fitting 11 exterior ties and 18 candidates from 365 | 16 held | 6.40 | 0.259 |
| O0693 [outside ties alone](../evidence/o0693-ties.json) | 25 held | 47.96 | 1.847 |
| E0051 fitting 8 exterior and 13 school marks | 13 fitted | 4.30 | 0.128 |
| E0051 fitting 8 exterior and odd school marks | 6 held | 4.98 | 0.146 |
| E0051 [outside ties alone](../evidence/e0051-ties.json) | 13 held | 32.55 | 0.988 |

The [school readings](ground-school-30.csv) list each unused mark in the four tests. Join `print` and `pose` with a hyphen to find the view in the camera table. `independent` uses outside ties alone. `held` uses a subset of school marks as well. Offsets are projection minus observed pixel, positive right and down.

O0693 shows the curved terrace and round windows close in the weighted fit. The school RMS is 6.16 px there. In the exterior-only view the portico is left of its photograph and the parapet misses high. Omitting the customs south-east foot moves that camera 5.63 m in plan. On E0051 the trees hide most of the range. In the registration the three outer crowns land 4.5, 5.7 and 5.9 px low. The outside-only camera misses a substantial part of an arch width. A 0.90 m shift in either direction on either grid axis raises the split-test errors to at least 13.11 and 16.81 px with the cameras frozen. The split tests use other points on the school and cannot certify its absolute position.

**Every solved view.** I projected the coping every 0.25 m into all 32 canon cameras at the survey plane and used `bench.py draw` where it entered the image. Eleven frames contain a projection. Only five include the changed arcs and one of those is behind the Balilla. The [view register](ground-views-30.csv) distinguishes an in-frame point from an unobstructed one. It includes five more photographs, with O0338 from [the early air survey](photo-1933.md), [E0049](../evidence/seawall-layer2-antigravity.md) and the three views along the eastern curve. The extra camera solutions reuse prints.

Distances to projected curves at 0.80 m give a useful warning. On O0693, from image row 642, the weighted solution misses the edge by 7.1 px at the median and the kerb by 11.7 px. At the [E122 kerb marks](../evidence/bend-o0693-antigravity.md) the E0050 median is 7.8 px over ten and E0051 is 28.0 over seven in the outside-only camera, 24.9 with the school included. The E0051 miss grows to 50.6 px by the tree in the outside-only view. These low cameras cannot warrant the last half metre. The three 2005 Commons files match catalogue dimensions, but their current downloads differ from the catalogue hashes. The [camera table](ground-cameras-30.csv) gives the parameters, checksums and source links. X0119 matches the archive receipt for O0338.

**Machine check.** All 53 planted cases pass. `canon.py` leaves five flags under Places. The raw fit, c_fit and Microsoft readings lie 1.9, 1.7 and 1.2 m from the new school middle. The joint solution counts once, with the published east and north uncertainties combined to 0.439 m. It needs an independent witness. The twelve c_fit readings average 0.26 m in one direction. Only the customs house supplies a modern measured neighbour close enough to the school. The four Via Querini points exceed the existing 120 m rule. I kept all raw readings and the rule. Frame, land, water and streets have no machine flags and remain open to the judges. The three pre-existing shell notices remain.

## How the walk meets both quays

The width includes the coping and the kerb. The section away from the school keeps the 2.60 m read on the 1940 photograph. East of 331.3 it widens to 3.00 m by 380. The next change is between new stations 475.5 and 485.7, to 3.40 m. I used the shape in the later photograph where the old width is unknown. At each working quay I allowed 20 m for the walk to meet the 2.18 m cement edge. Both tapers are inferred. A smooth cubic at each change of width keeps the ends parallel to the wall.

**A fault the width test missed.** The first build left two triangular pieces of ground without paving, 0.527 m² at the naval quay and 0.710 m² at the headland. The rounded corner of the naval apron and the simplified end of the curve both mattered. I squared the cut of the apron, preserved the end normals and ran the path, wall foundation, paving mask, road and its centre line from the same back edge.

The [network check](../../../../pipeline/vision/nettest.py) now checks the paving across each joint. Replaying the first plan trips both alarms. Lowering the specified width by 20 cm at 475.5 with the road fixed trips the width alarm. The corrected plan passes both tests. At quarter-metre intervals from 380 to 475.5 the built road boundary is 2.992–3.001 m from the coping. From 485.75 to 520 the range is 3.392–3.400 m.

**Saved model.** The bare rebuild contains 2,223 objects. On the projected street triangles I measured minimum distance from the outer top to the mortar, adding the 0.48 m to the road line. The 383 cuts on the 3 m run give 3.000–3.003 m, the 160 cuts at 485.75–525.5 give 3.399–3.400 m. Allowing the road's 70 mm underlap instead gives 2.992–3.003 and 3.392–3.400 m. At the two end cuts the mortar method gives 2.213 and 2.209 m. The tapers meet their planned width to within 4 cm.

Across each 10 m join and along the full promenade, no uncovered patch in the projected surfaces admits a 3 mm radius disc. This discounts the narrow designed joints. No overlap with the road. The [street projection test](codex-methods/drape_29.py) compared 13,286 plans with 475,544 triangles of carriageway, mortar, gutter and footpath. Zero gaps remain at its 0.20 mm tolerance. All faces point up. At 707 corners on 0.0051 m² of faces the normal has no vertical component.

**On the water side.** I ran the placement rules on the saved sites and camera paths. The bare model omits the movable furniture, so these are plan checks. All 79 pier bases, 10 lamps and 84 rail feet fit on the coping. Their minimum clearances from the outer lip are 136, 151 and 333 mm respectively. Two bases straddle narrow joints, with at least 99.98% of each footprint supported. All 36 naval and eight headland bollard bases clear the lip by at least 0.89 m. No public bench is placed on this walk. The customs bench is a separate building part. The street lamp routine excludes the first 15 m beside this line. Of 2,126 grid cells touching the 3.4 m shore band, none is open to street trees. All 15 possible clump cells fall on the kerb or road. The closest fixed palm is 31.97 m from the wall.

## The villa plots

Only the free earth behind A1, B and A is eased. The measured cuts, garden levels, steps, roads and footpaths stay fixed. I added points on the existing triangle planes at the 1.20 m limit. The free points take a weighted average of their neighbours with a 0.24 m cap on total change. The following are horizontal areas of ground steeper than one in one. I used triangle centres within 1.20 m of the rear wall, outside the plots and more than 2 m from the walk, with the same mask on the earlier and saved towns.

| Plot | Earlier m² | Rebuilt m² |
|---|---:|---:|
| A1 | 0.581 | 0.070 |
| B | 0.805 | 0.192 |
| A | 1.333 | 0.096 |
| B1, unchanged control | 0.122 | 0.122 |

Comparing the intersecting triangle planes over 20,046 m² gives a maximum vertical change of 0.23999 m. No changed triangle crossed the walk or entered the garden interior. At the 1.20 m limit the saved mesh shows up to 0.38 mm of difference just outside, consistent with rounded grid coordinates. Beyond 1.2002 m the largest difference is below 0.01 mm.

The [contact test](codex-methods/contact_29.py) found no crossing in 24,144 coping faces and 16,656 edge sections at 16 sites. The smallest clearance was 0.166 m at A. All six stair bases and cheeks tested are embedded. All 31 pairs of edges along B's 31.26 m open bank coincide. Across the A1 and B views, every one of the 655,431 sightlines meets earth or enclosure.

**Street strips.** The [nine strips](strips_29.py) cross the avenue five times and the side street four times at 25 cm spacing. At the reported changes of surface or level the 17 footpath readings are −2 to +1 cm from the written pavement, the 16 kerb readings −1 to 0 cm. The [written levels](written_29.py) give 26 of 26 streets within their margins. Of 80 garden marks, 47 pass, 27 miss and six lie outside the model. No verdict changed.

At 58 [verge cuts](codex-methods/edges_29.py) the drop to soil is 9.65–10.19 mm. Of 1,368 fence and gate sections, four miss the outside footpath at A, at 41.50 and 60.50–61.00 m, and one catches it inside A1 at 49.50 m. The same exceptions occur in the earlier town. The [closer look at the turns](verges-29.md) distinguishes a joint from a missing pavement. The eight [gate approaches](codex-methods/gates_29.py) change in height by at most 0.06 mm across 888 samples. The separate 133 walk readings are identical. The [stair test](codex-methods/stairs_29.py) passes all 24 tracks, with 153 measured risers from 135 to 169.53 mm.

The top object and material at all 2,412 [threshold samples](codex-methods/first_hit_29.py) match the previous build. Maximum change of height is 3.95 mm on a kerb. No street paving tops the arcade tiles. No earth shows on the customs approaches tested. The [561 coping checks](codex-methods/inside_29.py) all find the lip at 0.82 m, from 0.22 mm inside to 0.23 mm outside its plan line.

## What the model still shows

I looked along A1, into the open end behind B and at B's front steps with [bench.py clay](../../../../pipeline/vision/bench.py). At A1 the wall meets the ground along its length, but the bank still reads as facets towards the street. B has a short steep face and a fine dark line at the last pier. The two sides of the seam agree numerically. Keep both banks out of close shots until reviewed. The earlier [strips](strips-29.md) describe the problem.

[mesh_audit.py blend](../../../../pipeline/engine/mesh_audit.py) indexed ten ground meshes and checked 2,173 objects. It found 343 possible gaps, 189 objects carried by another piece, 464 high objects it did not judge, 443 topology warnings, two thin sheets and 16 materials over the brightness limit. The two sheets are the water planes. The sea wall has 61 zero-area faces and the street gutter 119. Both have zero non-manifold edges. The foot of the model wall stops at −3 m while the sampled sea bed drops to −14.23 m. That underwater warning does not measure the join at street level.

The audit still flags the same spot on B, now `Walls.006`, five sample points at E2672.5 N−3749.1. The wall starts at 3.30 m and the underlying soil is near 2.61. Beside the steps the raised garden is at 3.74 m. In the view from E2670.6 N−3747.75 at 4.82 m the garden covers the foot. I see no daylight under the pier. That view cannot establish a buried support. The customs strings, ironwork and bench and the two boats ashore still appear in the report. They are outside the changed bank.

The school alone has 283 objects, 52 topology warnings, no thin sheets and one high reading on the opal light. It has no ground to test when built alone. The town audit includes 96 classroom benches across buildings. A bench compared with the soil below a raised floor needs inspection before it can be counted as floating.

**Decision requested.** Antigravity to read the bend blind, especially the places before 380 and after 475. Claude to decide how to account for the school readings before the lock. I have kept the 0.50 m allowance and all three raw comparisons. The fourteen engine tests passed.
