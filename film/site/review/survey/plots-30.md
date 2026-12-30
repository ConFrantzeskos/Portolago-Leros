# Where the footpath meets nine plots

30 December 2026 · [First screen](school-ground-30.md#other-plots) · [40 original lines](plot-edges-30.csv) · [Same lines after the work](plot-edges-review-30.csv)

The largest number at Palazzina 10 was a difference between two buried vertices 1.25 m apart. Calling it a 905 mm step would put a flight of stairs on the wrong part of the street. The visible fault was a succession of peaks of earth across the footpath. At Palazzina 5 the pavement fell away from the foot of the wall.

## Decisions

Three readers worked from the plain archive sheets before the first repairs. One read the housing, one the municipality and one the southern sites and Regina. I checked their readings against the sheets, the placed buildings, the paving and the ground. I repeated the inspections with the separate town footings included. At 10 those carry the projecting corner. The view without them had made the gap look much larger.

| Plot | Lines | Largest absolute grid difference before → after, m | Evidence and decision |
|---|---:|---:|---|
| Palazzina 10 | 8 | 0.905 → 0.164 | **Fault at a real wall.** INCIS sheet 29 and X0183 p. 236, photograph of Tipo 1³. Slotted front, solid return. The soil ran through the pavement at the bend. Separate the garden and the street under the wall. |
| Palazzina 5 | 2 | 0.583 → 0.680 | **Fault at a real wall.** Sheet 29 shows a boundary and four interruptions with steps. The old footing projected onto the walk and left a gap near the gate. Continue its wall, piers and gate sills into the ground. There is no case for steps 583 mm high. |
| Town hall | 8 | 0.365 → 0.343 | **Fault at the gate.** West of the post office, at the paved service yard. All eight inner endpoints lie inside the line of the yard wall, beneath its slab. The road cut continued beneath the gate. Bring the narrow walk and its edge together. Wall extent and gate remain inferred. |
| Regina | 5 | 0.807 → 0.024 | **Fault.** G0103 shows an open frontage with a kerb and steps at the entrance. The road had risen away from the high end of the building. Keep its measured longitudinal fall across the walk. |
| Casa Rossa, 27 | 6 | 0.535 → 0.058 | **Fault.** The wall with ball finials stands by the porch. The six lines lie further out at sheet y −18.55 to −18.94. Ease the exposed earth to the walk. I0008 and O0352 give no evidence for a second retained step there. |
| Sailors’ barracks | 8 | 0.371 → 0.092 | **Fault.** X0055 shows the opposite yard. The piered enclosure at its west end cannot justify a bank here. X0127 pp. 5–6 fixes the building. G0131 shows the open waterfront corner today. Ease the soil before the eastern end. |
| Workers’ house 14 | 1 | 0.313 → 0.138 | **Fault in the model.** A low front wall crosses the line near the right turn. X0183 p. 233 shows the group and a side and rear, without a secure reading of this boundary or a spot height. Separate its front from the slope of the walk. Keep the enclosure as an inference. |
| Club | 1 | 0.309 → 0.040 | **Fault.** The exposed underside is beside the tennis court. I0007 shows a stair to the veranda, no justification for a step here. Bring the soil up to the walk and keep the court level. |
| Palazzina 8 | 1 | 0.306 → 0.771 | **Fault behind a wall.** The line crosses the straight return at x −4.5, y about 10. Sheet 29 shows an enclosure here and paired steps on the curved front. The level bed behind the return contradicts the spots on the sheet. Grade it. |

A residual across an enclosure or underneath a slab does not describe a slope to walk on. The figures in the table are absolute differences at the same two grid positions, even when cutting a face has removed the direct edge. The CSV keeps signs, positive up from walk to plot. An increased absolute difference between the pavement and a lower enclosed bed can be correct. Look at the two surfaces and the wall between them.

## Six falling gardens

[Antigravity E132](../evidence/ground-and-votes-e132-antigravity.md) was right about the flat gardens. My first repair at 5 and 10 closed the underside and kept the bank off the pavement but left the beds as high as the front paths. A screen against the survey then picked up 334 grid nodes at 5, 236 at 6 and 235 at 7, more than 0.9 m too high. This reaches beyond the original 40 lines. I rebuilt all six.

Two fresh readings of INCIS sheet 29. [G0048](../../../../research/catalogue/builder.csv), O0078 p. 129 and X0183 p. 236 reproduce one drawing. Pixels below from top left of X0183, PDF page 262, object 9769, 1681 × 1121. Up and down here refer to the paper. For a house facing up, the sheet's right side is the left when facing its door. Positions in [the land record](../../../../pipeline/vision/canon/land.toml) are approximate metres on each house plan. Marks beyond the assumed back fence retain their distance. The sheet gives no independent survey of those modelled fence lines.

| House, direction towards street | Pavement outside | Spots inside the garden | Reading cautions |
|---|---|---|---|
| 5 ↓ | 5.29 (286,491) to 4.89 (555,492) | 4.48 (291,379), 4.16 (530,396), about 4.36 (417,444), 4.20 (323,284), 4.03 (223,89), 3.81 (532,106) | The third could be 4.38. The 5.29 is outside the fence. |
| 6 ↓ | 4.89 to 4.49 (853,486) | 4.12 (697,445), probably 4.18 (589,395), rear 3.81 and 3.65 (832,130) | Right mark obscured. |
| 7 ↓ | 4.49 to 4.07 (1183,473) | About 3.83 (873,379), 3.40 (1098,369), 3.39 (1068,270), 3.65 behind | Omit the tenths digit we cannot settle at (976,441) and the indistinct far right corner. |
| 8 ↘ | 3.84 (1303,471) | 3.20 (1546,245), 3.12 (1206,186), about 3.15 (1426,86) | Both plain readers favour a last 5. E132 reads 3.28 here. Allow at least 0.15 m. |
| 9 ↖ | 4.84 (432,628), 4.65 (601,972) | About 4.84 (429,660), 4.78 (470,755), 4.47 (570,974), 5.04 (303,1093) | Floor possibly 5.31 rather than the adopted 5.51. Leave that question for the shell. |
| 10 ↑ | About 4.43 (905,600), 3.89 (1250,613), 3.76 (1333,795) | 4.37 (931,640), 3.84 (1228,636), 3.85 (1287,789), 4.07 (1048,905) | Do not use +2.68 on the dashed drain or +1.90 at its pit for soil. |

Between marks I used inverse squared distance within each garden. The interpolation stays between the measured extremes. The house floors, entrances and existing external stairs keep their datums. The paths rise from the gates to a supported apron. The front fence follows the street, the returns and beds follow the soil. The shape and depth of the fill, the precise back fence and the fall between the written spots are inferred. No new stair flight is assumed for a garden mark.

## The other frontages

- **Regina.** In the 968 × 542 crop of E0004 p. 13, the plinth follows the façade from x56 to 551. The steps meet the walk directly at x574–727. The pale points beyond x894 under the trees do not establish a detached wall. I0003 shows a base to the wings and I0002 a site boundary. I disagree with extending a wall along the walk. Keep the plinth on the building and the longitudinal grade under its steps.
- **Club.** I0007, also O0353, shows three courses of masonry below the raised veranda at x235–764, y674–723 and steps down to its left. Five hall doors reach the lower level. That is not evidence of a continuous terrace beside the tennis court. I have eased the earth and carried the rim and the clay down beneath their existing surfaces. The construction depths −0.75 and −0.73 m are inferred.
- **Town hall.** On X0002 p. 36 fig. 33 north is down. The wall stops near x727, then a gap and possible pier at x766–784 in the 1200 × 780 image. The eight points lie at x −0.55 to 9.51 on the building sheet, under the service court. The model has a wall at y48.26. The print does not fix its entire length. Keep the gate clear even if this inferred enclosure comes out.
- **Barracks.** A fixed grade of 2.42 m on the rectangle x −54 to +54, y −7.5 to +30 survived on both sides of the smaller 1.10 m yard. The grade only took effect where ground was still free. Settling added 30 mm. The old file has 2.45 m before surface detail and peaks of 2.488 m at both ends. In the scan over 0.9 m these were patches of 118 and 54 nodes. Tie the apron to the building datum. Of the active building modules only Regina also sets such a grade, there on the measured climb. The rear parade ground is separate, set by [drill.py](../../../../pipeline/vision/drill.py).
- **Open ground.** The barracks and Casa Rossa datums are unmeasured. The photographs do not establish a reason to move the whole buildings up to the pavement. Let their approaches meet it. A strip one grid diagonal wide follows the back edge of the paving with 10 mm clearance, a little more under the slab. Ease the remaining bank into fixed ground, excluding the house and its beds.
- **Cuts.** Adjacent grid cells can give two different heights to the same point on a fence when each interpolates from its own corners. This left a triangular slit on the long return at 10. Share the height at that point separately for each side of the enclosure. The two sides need not meet through the wall.

At Regina following the old walk left a 416 mm rise on the worst line in a trial. The survey fades into the island at the northern limit of the mesh. The building already follows a 1.45% rise, consistent with the 4.70 and 5.90 m marks reported in [regina.py](../../../../pipeline/vision/regina.py). I carried it across both pavements and the road at the high end, in full within 6 m of the last 17 m of frontage and easing out to 20 m. This reach is inferred. A first trial carried it only along the building and left a jagged gap along the opposite pavement.


## The rock off the square

Claude found this on the town at 375. My earlier ground checks missed it. The [record of the jetties](../../../../pipeline/vision/canon/edge.toml) already distinguished the modern pier at E 2707 from the main landing at E 2749 to 2743.5 and the thin jetty at E 2684.5. The natural shore still followed the modern coastline.

I traced the sides of the pier to their roots in the OpenStreetMap ring and closed the cut offshore. The 16 m margin around the town and the sea strip did not reach its end. This removes 219.57 m² of plan from the modern island. The cut stays over 19 m clear of the period jetties. The same exclusion now applies to the hills and the natural beach. No change to the charted landings.

**Search round the bay.** I checked the chart, air photographs and map with independent readings of the harbour and bights. Opening the modern coastline with a 6 m radius and looking for narrow remainders over 100 m² is a way to find projecting piers. It misses broad fill, so I checked the two big modern developments separately.

- The **Gonia** ferry arm is far broader than the pier in X0063, X0208 and O0255. The cut follows points 3–5 of the historical west quay. It excludes 7,097.68 m² from the modern island, most already screened in the town. The **marina** already had its own exclusion. Those three cuts now share one mask.
- Besides E 2707, the narrow projection at **Merikia**, E 1626 N −4747, warrants a look. About 204 m², 7.23 m across the end. The August 1943 mosaic X0063 (also O0091 and I0006) shows the projection. I0015 shows the depot tracks. Its date between the earlier survey and that photograph is uncertain. Keep it pending a closer date.
- No further demonstrably late pier found. The beach at **Temenia** near E 3319 N −4131 differs by some 48 m from the bight in the land record. Check the registration and the dates before moving the beach. O0255 carries a magnetic date of 1955. X0208 is Admiralty 1669 corrected to 1960. Neither establishes a 1938 edge on its own.

**Repeat the test.** Run [shore.py](../../../../pipeline/vision/shore.py) with the saved town as its only argument under Blender Python in the shared queue. Each dry corner used by a triangle needs a path along dry edges to the main body of the island, taken 12 m inland. A quay can interrupt the beach. Each strip needs its own connection. A submerged neck, a loose vertex or an edge touching sea level does not count. Even one exposed corner can fail.

The old saved town failed with **64 detached parts** on Blender's triangles. The largest reached 1.85 m, E 2706–2716, N −3976 to −3959. Before triangulation there were 99 disconnected pieces on the grid, including a smaller hump off Temenia. Generation uses the stricter grid test so a change of diagonal on export cannot sever a connection. It lowers leftover procedural tips to 50 mm below sea level and excludes those points from boulder placement. Scattered rocks can consequently change elsewhere. This rule is for the continuous natural shore mesh alone.

## Checks

On the saved town all 454,732 dry corners of the natural shore connected back to the island. No exposed part remained in the rectangle E 2695–2725, N −3984 to −3956. I looked from the water towards the square and across the quay at Gonia. The long straight shank seen to the side of the square belongs to the charted pier.

## Ground against the survey

[Every group over 0.90 m](ground-departures-30.csv), with bounds, peak coordinates, built and reference heights and my reading at the peak. Positive means too high against the survey. The nearest building is a locator. A group can straddle several plots.

Run `pipeline/engine/mesh_audit.py survey town.blend --json patches.json` under Blender Python in the shared queue. I used the dry vertices of the saved Town ground at 1.25 m grid positions. The test takes the highest used vertex at a repeated position. It omits cuts between grid points, submerged surfaces, missing survey values and surveyed heights above 7 m. This last is a proxy for the flat town. In [town.bare](../../../../pipeline/vision/town.py) the weakening of street control starts at 7 m on the smoothed relief. The control over the land itself also fades in the outer 45 m of the grid. I kept those margins in the test. Adjacent and diagonal points of the same sign form a group. There is no minimum area.

Before repairing the six gardens and the ends of the barracks, 19,077 of 212,311 points in the trial stood outside the tolerance, in 34 groups. The two banks at the barracks and the large excesses inside Nos. 5, 6 and 7 gave us good reason to revisit the model.

**After the repairs, 18,037 of 212,311 points in 28 groups.** That leaves 1,040 fewer points beyond the threshold. I kept two groups against a known retaining terrace. I would have the builder review the other 26 before closing the ground. The following is the key to the CSV.

| Groups | Where | Decision |
|---|---|---|
| 2, 5 | Store, ice works and parade | The largest cut here is 2.67 m at E 2290 N −3966.25. [The print of 4 November 1935](../../../../pipeline/vision/drill.py) gives about 85 m of flat parade. Check the extent of the cut against the western buildings. |
| 7 | Eastern end of the school | **5.70 m below** at E 2966.25 N −3943.75, 27 m from the building. Verify the end of the yard and its bank first. The work at 375 concerned the south walk. |
| 9, 18 | Commander's house | **Retained.** The [terrace wall](../../../../pipeline/vision/gonia.py) has a doorway into the cellar. The bank is real. How far it returns is still uncertain. |
| 12, 15 | Casa Rossa | Cuts of 1.81 and 1.96 m at the western hill. Check the extent of the plot as well as the level of the house. |
| 1, 3, 4, 6, 8, 10, 11, 14, 19 | Survey margin | The blend into the island surface is large, up to +4.41 m at E 2178.75 N −4021.25. Check the margin against the contours. At Regina check especially the run beyond the high end of the street. |
| 13, 16, 21–23, 27 | Gonia | Sea cut and land above the quay. Keep even the one-point cuts in the list until we know where the surveyed soil stops. |
| 17, 20, 24–26, 28 | Eastern quay and Temenia | Check against the shore before judging the land. The last row is a single dry point among the wet cuts. |

**Behind the gardens.** My first full test with the sloping beds left six high patches outside the enclosures. At No. 5 the peak was 1.27 m above the survey at local x16.15 y17.58, just behind our y17 wall. The house footprint included the fence. The three-cell margin used for a level foundation had consequently put soil at the floor datum even outside the returns. The gardens now fix their own levels without that margin. All six separate groups disappeared. The large group on the north rim still needs review.

**Barracks.** The west rectangle contains 208 distinct vertices, the east 169. West, 108 stood above 2 m and the maximum is now 1.168 m. East, 126 stood above 2 m and the maximum is now 1.329 m. Neither bank survives in the screen.

**Paving.** Against the town at 375 the largest change at a shared footpath position is at E 2587.64 N −3562 by Regina. The walk fell from 7.933 to 5.869 m there. The survey gives 5.925. The model needs a final look where it rejoins the hillside. The other changes over 4 mm at matched positions are also in this northern reach. The count of footpath triangles went from 191,017 to 191,173. Added or lost XY stations lie at the town hall, where the house has since been added.

At the town hall two of the eight grid differences still exceed 0.30 m below the service court. The other six are below 8 mm. At Nos. 5 and 8 the inner bed is now lower, so the differences across the wall have grown. At No. 10 the largest has fallen to 164 mm. The colour checks at the north-east corner show the earth stopping at the edge of the paving. I also checked all six gardens from the rear. At the west end of the barracks the back edge of the walk is still angular. Check its course before using it in a close view.

All 13,286 paving plans are covered within 0.20 mm. I found no reversed or zero-area triangles or downward corner normals in the carriageway, gutter, footpath and mortar. Some corner normals are horizontal on the very narrow triangles. The 76 planted tests and 18 automated tests passed.

**Scope of the audit.** The shared mesh audit examined 2,176 objects against ten ground meshes. It flagged 319 possible contact problems elsewhere and left 490 elevated objects unjudged. None of its reported loose samples fell within 2 m of either endpoint of the 40 lines. The sample is sparse, so I also looked at the built walls, kerbs, paving and approaches from both sides. Whole town totals are 440 objects with topology issues, two thin sheets and sixteen materials over the brightness limit. The network check passed. I would keep the ground open pending the builder's reading of the cuts above.
