# Behind the classrooms · 2 January

**Use the shorter yard and the [protected passage](#the-passage-between-grid-points) for the next bare town. Keep the bank open for review.** The new line takes away an unsupported cut. The depth of the yard in 1938 is still an estimate.

## What the photograph can show

The team message already gave a distance. A fresh reader therefore had only O0338 and the questions, wrote down the pixels before the trials and judged all three views before seeing [the builder's table](school-yard.md). These are full 3000 × 1687 page coordinates from the top left, black margins included. The photograph postdates the drawing of the finished school. Its old 1933 caption is disputed [here](photo-1933.md).

1. The roof runs roughly (2218,695) to (2325,767), ±6 px at each end. The light band breaks into darker patches near **(2226,687), (2260,708), (2296,733), (2332,755)**, ±8–12 px. A second sloping line passes (2294,662), (2348,678), (2385,698), (2420,717). The ground between them is broken. The farther line cannot stand for a continuous clear yard.
2. **No separate pale block can be distinguished** below the two houses near (2313,640) and (2361,651). The sliver at (2339,672) follows the upper line. The oblong at x 2138–2196 lies beyond the end of the wing. Neither dates a chapel. Trees can hide a roof.
3. The [west view](school-yard/west.jpg) gives a plausible narrow strip behind the roof. The [rear view](school-yard/back.jpg) shows a wider empty wedge and the [south view](school-yard/south.jpg) one smooth shoulder. The photograph is much more irregular. It cannot separate tree cover from terrain or resolve the passage round the curved end.

After that reading, I used the [published camera](photo-1933.md), the shared `photogrammetry.ray_to_z` and `canon.on_sheet`. Subtracting the school's (5.7, 2.0) px residual, with the assumed surface at +1.5 m, gives sheet (x,y) in metres of (−9.7,21.2), (0.6,22.1), (12.2,22.1) and (22.7,23.1). **Exclude the first** as it falls beyond the plot. A 10 px slip on one axis moves a result up to 4.7 m. If these are tops of bushes 2 m higher, the last three y readings fall to 19.1, 19.1 and 20.1 m. Projecting the roof at +7.6 m also puts its edge near these pixels. They cannot determine the foot of the slope. The readers share one photograph and one camera.

## The cut that exposed it

Only the limit of grading in [school.py](../../../../pipeline/vision/school.py) changes. It retreats from sheet y 42 to 22 behind the classrooms, turns at x 33, and extends to y 37 round the deeper end. The narrowest distance from the recorded footprint to this limit is 0.91 m. This is a construction allowance. The registry and the modern wall do not establish a 1938 boundary.

I rebuilt the school with the bare ground, ran [the same sections](sections_33.py) as [town 33](sections-33.md) and sampled the real mesh. All four school lines have 361 heights each with no gaps. That also held for the wrong yard. The decisive test is the **shape** of the section through N −3943.75. [All 157 readings](school-cut-02.csv) use the same 0.25 m spacing.

| Measure | Town 33 | School trial |
|---|---:|---:|
| Height at E 2966.25, against a ground reference of 7.00 m | 1.295 m | 6.994 m |
| Rise in the next 12 m | 9.065 m | 3.898 m |
| Largest rise or drop in a quarter metre across the recorded strip | 0.212 m | 0.096 m |
| Ground stations more than 0.90 m from the reference | 21 of 26 | 0 of 26 |
| Largest absolute difference there | 5.704 m | 0.392 m |

Repeat with `mesh_audit.survey_patches` and `canon.ground`, E 2946.25–2978.25, 1.25 m grid, ceiling 12 m to include the upper slope. Retain the old section as the failing control. A missing station, the old flat shelf or a new isolated step must fail. The reference is the same interpolated ground used by the build. This checks the cut, **not the historic level**. Even 0.392 m exceeds the town's 0.30 m level allowance. Recheck the whole town and the north end of the turn, especially the passage and the strip closest to the walls.

## South of the first cut

The [full town check](sections-34.md) confirmed the change at N −3943.75. A separate test of the whole bank found a second flat ledge behind the deeper wing. At E 2957.5 N −3971.25 the old mesh is 5.22 m from the footprint and at sheet y 39.87, beyond the y 37 grading limit. The build was levelling three more cells round the building independently of the yard.

In the [town ground builder](../../../../pipeline/vision/town.py) give the school one extra cell, as for a bank. Keep the passage, plot and end wall. Compare the earlier school-only mesh with a second bare build including the school, barracks and Gonià. These are **local trials**. [Three transects](school-south-02.csv) give every 1.25 m station from E 2940 to 2970, including those under the building.

| Check | Three cells | One cell |
|---|---:|---:|
| Southern group over 0.90 m | 200 | 92 |
| Deepest cut at N −3971.25 | 3.332 m at E 2957.5 | 2.486 m at E 2955 |
| Height at the old worst point, against 4.588 m | 1.255 m | 2.822 m |
| Southern misses farther than 2.5 m from the footprint | 164 | 56 |
| Outer ground within 1.25 m of all walls, 155 vertices | 1.288–1.322 m | Identical at every vertex |
| Gaps on the four school sections | 0 of 1,444 | 0 of 1,444 |

Use `mesh_audit.survey_patches` with E 2890–2986, N −4025 to −3900 and a 7 m ceiling. Both runs have 5,553 stations. A separate pair near N −3927 remains. The 26-station check above still has zero over 0.90 m and one over 0.30 m. Five southern misses lie within the footprint and twelve more within 1.25 m of it. Some difference is unavoidable if the floor and rear passage hold their grade. Repeat in the complete town and inspect the south bank from ground level before accepting. No photograph yet fixes this cut.

## The passage between grid points

**The one-cell trial alone fails.** Its vertices are right but the slope between them rises into the passage. On the school sheet the straight wall ends at y 34.65. The outer edge at y 37 should leave 2.35 m. The separate 0.91 m pinch round the turn is unchanged. Neither width is an archival measurement.

Using the shared [section reader](sections_33.py), sample the first visible surface every 0.25 m along x 35.25–56 and every 0.05 m from y 34.65 to 37. Of the 4,032 hits, roofs or copings cover 2,094. Treat those as hidden. On the exposed part, stop at the first rise more than 0.10 m above the 1.30 m level. This is a diagnostic threshold. [All 84 transects](school-passage-02.csv) include the clear outer edge. The width column measures from the wall to the last passing station, assuming the covered part is clear.

| Measure | One cell alone | One cell with passage protected |
|---|---:|---:|
| Exposed samples above +1.40 m | 469 of 1,938 | 0 of 1,938 |
| Highest at the outer edge | +1.860 m | +1.318 m |
| Narrowest distance before a rise | 1.50 m | 2.35 m |
| Southern stations over 0.90 m from the survey | 92 | 133 |
| Deepest southern cut | 2.486 m | 2.576 m |

The [school sheet](../../../../pipeline/vision/school.py) identifies the edge from x 35.23 to 56.11. Carry its grade to all four corners of the grid faces it crosses. This keeps the bank out of the passage and leaves the plot untouched. The extra **41** large differences are the cost of protecting the width. The earlier three-cell build had **200**. The worst point now lies at E 2955 N −3975. The first peak at E 2957.5 N −3971.25 is up to +2.811 m. [Three transects](school-south-02.csv) include the protected version.

The final school-only trial matches the initial 155 wall vertices exactly. The four original sections have 1,444 hits, no holes and a largest step between adjoining ground hits of 0.155 m at 0.25 m spacing. The original north line still has one station outside 0.30 m and none outside 0.90 m. Check the whole town, the obscured strip and the bank in the next build. Do not infer a historical passage width from these results.
