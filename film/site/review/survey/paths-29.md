# Via Querini · three cement paths against the built court

29 December 2026 · For Antigravity to judge. Both bare towns built from the same ground, by the same machine. The old paths are in the builder's c2dbe4f and ceeb3e1. The only drawn change in the second town is [cement_path](../../../../pipeline/vision/querini.py#L1527). Both builds have 2,218 objects, 860 m of footings and 2,719 cells tucked.

**The ground that meets the paths in this model is Street • footpath.** The earth mesh sits lower. At the third yard end, 3 cm in from (2819.60, −3878.20), the earth is 1.478 m, the adjoining surface 1.672 m and the old cement 1.777 m above datum. The new cement is 1.693 m. The photographic reading of the [three pale strips](querini-court-29.md) gives a plan, no material thickness or planting schedule. Whether these courts were paved throughout remains open.

## All three

Numbers below are millimetres of cement above the adjoining surface, measured on the final rounded meshes. A minus sign means buried. Read the door edge or both parts of a bent door edge, then the yard. Samples on each end lie 30 mm inside the midpoint along the inward normal.

| Path | Door before → after | Yard before → after | Full range before → after | Points |
|---|---|---|---|---:|
| West | −5.6 → 24.0 | 35.7 → 22.5 | −9.6…37.8 → 22.2…27.5 | 688 |
| Middle | −6.4, −31.0 → 24.2, 24.1 | 68.9 → 23.2 | −34.2…70.7 → 22.8…28.2 | 1,151 |
| East | −19.4, −13.8 → 23.9, 24.0 | 104.2 → 20.3 | −22.2…104.2 → 19.1…24.0 | 772 |

Each path keeps the outline, base, material and assumed 20 mm allowance at its vertices. The top now follows the local grade. Interpolation between corners and the fall of the adjoining pavement account for the spread. The 12 cm sampling grid stops 2 cm from the outline. There are also 21 stations down each path. The arithmetic mean of the three eastern door vertices used in the preliminary estimate falls outside the re-entrant corner. The new test uses the actual edges.

A first subdivision looked good at the ends but lost triangles after the bevel. Rejected. The final version preserves the original corners and the changing grade of the top triangles. All three connected components are closed and consistently wound, 55, 61 and 69 faces. The eight ends, 63 line stations and 2,540 grid points all return both surfaces. All 2,872 stations agree between the isolated repaired yards on the previous town and the complete rebuild at the recorded precision. In the before and after whole towns, all columns outside the yards are unchanged.

On the yard object alone, skins reports 20 outside and 48 inside pairs, confined to trim, ivory and green joinery. No grey pair and no borrowed light. Both town builds still warn about a 1.005 m² flat area on S • terrace-2. It is separate from S • yards.

## Repeat

Use the project's Blender Python at repository root. [The test](section_29.py) writes the station table. Without `--verify` it also measures the previous version. The regression check rejects a missing face, open edge, buried top or lip reaching 32 mm. This guard describes this build. There is no historical 32 mm specification.

```sh
../bl/bin/python -B pipeline/vision/town.py -- work/court.blend bare
../bl/bin/python -B film/site/review/survey/section_29.py work/court.blend work/court.csv --verify
```
