# The town plan · six corners · 7g · Codex · 2 January 2027

[Six pairs in project metres](plan-check.csv) compare the plan with Microsoft building outlines. **The median separation is 3.44 m, the radial RMS 4.90 m and the largest 9.90 m at villa B.** The [original 23 fit points](used.md) are unnamed. Any of these six might be among the 16 retained or the seven rejected. They cannot be certified as holdouts. The plan shows intent, and the modern outlines can include roofs, stairs, shadow and later work. The six differences cannot isolate registration error or establish 2 m accuracy.

## Order of reading

I first marked six separate houses on **X0183**, Martinoli and Perotti, 1999, printed p. 264, PDF p. 290, embedded plate 10918, 2071 × 1559 px. Its credit gives the Rhodes archive and brackets the date [1934]. Pages 234 and 236 identify the villa and palazzina groups. The [archive copy](../../../archive/plan-1934.jpg) starts 10 px right and 14 px down from the plate origin. Seven 180 px windows matched at that same offset. The first marks below use the full plate.

I fixed these six corners before opening the frame numbers or comparison readings. The frame names **a different reproduction**, O0337, AIAL's June 2023 lecture, p. 5. I then located that original, checked its digest against [originals.csv](../../../../../research/originals.csv) and read the same six corners there. The comparison outline list was visible by this second step. Only the first plate marks were blind. Both reproductions share the town design, with differences elsewhere on the sheets.

I used the entire 3000 × 1687 px O0337 image, including the black margins. Pixels start at the upper left centre, right and down. Around each selected corner I compared reversed slide brightness with the book print, matching 35 × 35 px windows enlarged to 37 × 37 and checking the junction of the two strokes. Windows of 51 and 65 px, each enlarged by two pixels, moved the correlation peaks by at most two pixels in either axis. The largest gap between the chosen corner and a peak is three pixels in one axis at P6. No ground point was fitted to these six. A building corner here means the intersection of the drawn wall strokes.

| Mark and drawn feature | X0183 pixel | O0337 pixel | Pick px | Microsoft ring / vertex | ΔE m | ΔN m | Radial m | Slide px |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P1 · Villa A, north end of west wall | 1080.5,800.5 | 1551,876 | 5 | 31265 / 9 | +1.40 | −1.04 | 1.74 | 4.17 |
| P2 · Villa B, north end of east return | 1189,768 | 1666,842 | 4 | 38569 / 6 | −7.39 | −6.59 | 9.90 | 23.71 |
| P3 · Palazzina 09, oblique north end at west side | 1650,561 | 2153,623 | 4 | 28174 / 3 | +0.30 | +2.91 | 2.93 | 7.01 |
| P4 · Palazzina 10, south end of west wing | 1643,738.5 | 2144,811 | 4 | 14974 / 3 | −0.67 | +3.90 | 3.96 | 9.48 |
| P5 · Palazzina 05, north end of east wall | 1771.5,575 | 2282,636 | 4 | 14498 / 5 | −0.55 | +1.31 | 1.42 | 3.41 |
| P6 · Palazzina 07, south end of east wall | 1738,733 | 2248,804 | 5 | 4933 / 0 | −4.04 | +0.36 | 4.06 | 9.72 |

## Coordinates and error

The first pair uses [the registered frame](../../../../../pipeline/vision/canon/frame.toml). With slide pixel (u,v), s = 0.4178 m/px and t = −0.27°,

```
E =  1985.13 + s (u cos t + v sin t)
N = −3369.72 + s (u sin t − v cos t)
```

The second pair uses the [original Microsoft polygons](../../../../../data/island/microsoft/footprints.geojson), release 2026-08-13, property `source_line`, exterior vertex counted from zero. I converted longitude and latitude with [grid.utm](../../../../../pipeline/atlas/grid.py) and added the frame shift (−0.20,+0.05) m once. [Codex's earlier identifications](../codex-methods/places.md) give the buildings. P3–P6 reproduce unshifted [survey rows](../codex.csv) 609, 628, 615 and 621 before that shift. P1 and P2 use additional vertices of the same identified rings. The signs above are plan minus shifted outline. Differences were calculated before rounding. Neither the scale nor the angle was refitted.

The working doubts in the CSV are cautious 19-in-20 judgements for this comparison. I rounded up the sum of the pixel allowance times s, twice the reported 1.6 m plan scatter and 5.28 m, the largest earlier omitted roof-centre error. That last term is a proxy for outline uncertainty. P2 adds 5.71 m for the size of the disputed step. This gives 11 m generally and 16 m at P2. Neither the scattered centres nor the unidentified plan controls give measured 95% coverage for these corners. The comparison cannot bound a change of design, a post-war addition or an incorrect match.

## Checking the largest miss

P2 lies over a stepped outline. I used the outer north-east corner of the northern part of villa B. Taking the next inset corner, vertex 4, instead of 6 would reduce the miss to 5.16 m. There is no basis to select the smaller residual. On the GeoEye-1 picture of 10 August 2024, Esri z18 tile x 150625, y 101912, the bright top corner is near (177,172) ±3 px, with a broad roof below. This is about (2686.56,−3718.46) m. Taking off the frame's roof lean for a trial height of 7–10 m leaves a gap of 8.4–8.7 m. Villa A's north-west roof at (59,214) ±3 px gives a much smaller 1.4–1.7 m gap under that same trial. The heights are sensitivity tests. I cannot identify the wall feet. The large discrepancy is local to B in this pair. The printed return may have changed, or the chosen extremities could represent different parts.

At P3, the [earlier WorldView-3 reading](../codex-methods/roofs21.csv#L29) gives (2883.62,−3638.88) m after its lean and shift corrections, 4.64 m from the drawn corner. The oblique north side in the photograph is poorly represented by the squared Microsoft outline. The modern checks share the reference grid and were inspected after comparison.

## Return

- **What** · Six corners on six houses. No point excluded.
- **Sources** · X0183 for first marks, O0337 for frame coordinates, Microsoft for comparison and Esri imagery for checks.
- **Sheets** · Verified, layers and land. Tested the origin and a synthetic −90° turn. With origin (100,40), scale 2 and pixel (5,6), the answer is (88,30). Reversing the east-axis north increment moved it 20 m. Omitting the actual turn would move the six points 3.51–4.70 m. Inverse calculation recovered each slide mark to better than 0.001 px before rounding. PROJ UTM 35N agreed with the grid conversion within 0.001 m.
- **Seen by** · Codex alone, checked. First marks frozen before comparison. Neither control independence nor wall-foot identity is established.
- **Inferred** · C, fair for the printed marks. B, weak for matching modern outlines, especially B and palazzina 09. D4 for trial heights and working doubts.
- **Needs** · The original control list and a matching surveyed wall corner at villa B to distinguish different construction from a registration error. No change to the frame.
