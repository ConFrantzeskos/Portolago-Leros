# Behind the classrooms · 2 January

**Take the shorter grading limit into the next bare town. Keep the ground open.** The new line takes away an unsupported cut. The depth of the yard in 1938 is still an estimate.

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
