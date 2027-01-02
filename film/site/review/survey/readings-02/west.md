# The ground west of the naval base · 2 January 2027

**Section correction, 2 January.** The first cuts omitted the streets. The [corrected replay](../readings-03/club-beds.md#what-the-street-check-missed) confirms both western rises and finds two steps at the northern boundary.

**Job 6. Four changes in this trial, four places to keep and two for the builder’s terrace.** Of the 4,088 points flagged in these ten groups, 1,214 remain more than 0.90 m from the model of natural ground. No new point west of E 2250 crosses that threshold. The two largest remaining differences belong to the commander's terrace.

[All ten, including the new worst point in each](west.csv) · [Original groups](../ground-departures-30.csv) · [The survey and its limits](../../../../../pipeline/vision/canon/land.toml) · [Closing list](../../../../../pipeline/vision/canon/closing.md)

The 0.90 m screen compares two surfaces. A level yard, a cut for a quay and the natural hill cannot all have the same height. The test tells us where to look. It does not establish a 1938 height or a 95% error bound. This is a check of building work by its maker, with the builder still to check the whole town.

| Group | Old count → left | Worst difference before → after, m | Decision |
|---|---:|---:|---|
| 4 | 2,140 → 0 | +4.41 → +0.43 | **Mend.** The island brought the high satellite surface back into the town. |
| 6 | 707 → 707 | +2.54 | **Keep.** Hill above Gonià, 99 m from the nearest outline at the peak. Inside the roughly 3 m uncertainty of the west hill. |
| 8 | 661 → 35 | +3.32 → +1.56 | **Mend.** Same join as 4, fading before the old cut to the south. |
| 9 | 230 → 230 | +4.88 | **Mend in job 4.** The terrace raises this point by 6.79 m compared with the trial without the naval buildings. |
| 12 | 89 → 42 | −1.81 → −1.58 | **Mend.** Let the bank return behind the wing of Casa Rossa. The 42 points left are inside or within 3.46 m of the footprint. |
| 13 | 74 → 74 | −1.50 | **Keep.** The section at N −4262.5 passes from earth at +0.495 to the quay footing at +0.210 in the next 0.25 m. Raising it to the natural +2.00 would bury the edge. |
| 14 | 67 → 67 | +1.32 | **Keep.** This is on the east rim, E 3018.75, 92 m from the nearest house. No local height warrants moving the island here. |
| 15 | 64 → 3 | −1.96 → −1.03 | **Mend.** Release the corner beyond the garden wall. One point remains by the outer pier and two on the approach. |
| 16 | 39 → 39 | +1.01 | **Keep.** The rocky shore meets earth here. The natural shore lies uppermost to E 2206 on the line through the peak, earth from E 2206.25. No spot height survives. |
| 18 | 17 → 17 | +3.25 | **Mend in job 4.** Without the naval buildings this point is only +0.13 m high. One terrace change covers both groups. |

## Two causes

**The island join.** The town starts at E 2170. Its ground survey reaches E 2160. At N −4020 the old island vertices at E 2160 and 2180 stood at 10.73 and 9.89 m. The survey gives 7.59 and 5.18. A 45 m blend inside the town alone kept the high surface on its edge. [The build](../../../../../pipeline/vision/town.py) now fits the overlapping dry vertices on both sides before the fine ground is sampled. It eases over one island cell at the ends, clear of the old cut at N −4160. The source island and survey are untouched.

**The flat corners.** [Casa Rossa](../../../../../pipeline/vision/gonia.py) had a rectangle levelled right out to x −16, y −19 on the house sheet. The peak in group 15 lay 12.89 m from the house. The garden wall ends near x −8.58 at y −12.12. The new level area follows the wing, clears the end pier and keeps the approach. A single cell supports the wall outside its footprint. The grading limit is inferred. The property boundary is unknown. The floor, garden wall, street and house position have not moved.

## Checks on the trial

- Use the bare build with school, barracks and Gonià. Compare used dry vertices with [mesh_audit.audit_survey](../../../../../pipeline/engine/mesh_audit.py), 1.25 m spacing, survey at most 7 m. Keep the original connected groups fixed when counting what remains. Before the change all ten groups matched the counts and peak differences of town 30. A separate school-only build identifies which peaks depend on the naval group. The changed school passage is common to that control and the new trial. Count it [separately](../school-ground-02.md).
- At the former peak in group 4 the difference falls to +0.0065 m. The maximum elsewhere in the group is +0.4316. At the former peaks in 12 and 15 the differences fall to −0.295 and −0.008 m.
- On the house sheet take x −8.845 to 10.495, y −12.385 to −11.845, with a grid diagonal around it. All 57 ground vertices by the wall are unchanged. The 40 points on the central approach and 24 by the open edge change by less than 1 mm. The shared contact check found no floating foot on the Casa Rossa wall mesh. The material check separately flags six opal lamps and one shop globe in the scene. Those wait for their layer.
- [36 sections](../sections_33.py), 12,996 hits, no holes. The six western sections that changed gained no steps above 0.45 m. At N −4021.25, crossing from E 2169.75 to 2170, the rise fell from 0.226 to 0.022 m. **Watch the join on the walk** at N −4105. The same crossing there rises 0.330 m in 0.25 m, formerly 0.328 m. The threshold leaves this visible lip below the count. No other area changed outside the west and the separate school work.
