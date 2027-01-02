# The town plan · six corners · 7g · Codex · 2 January 2027

**Use the [transfer from the first six marked corners](plan-transfer.csv) for the frame. It gives 5.11 m RMS and a maximum of 9.82 m at villa B.** See [the transfer test](#transferring-the-original-six-marks-without-a-second-choice).

For comparison, [the hand transfer](plan-check.csv) against the same Microsoft outlines gives a median separation of 3.44 m, radial RMS 4.90 m and a maximum of 9.90 m, also at villa B. The [original 23 fit points](used.md) are unnamed. Any of these six might be among the 16 retained or the seven rejected. They cannot be certified as holdouts. The plan shows intent, and the modern outlines can include roofs, stairs, shadow and later work. The six differences cannot isolate registration error or establish 2 m accuracy.

## Can the 23 controls be named?

**Unknown.** I inspected the whole O0337 slide, including the margins. It has the drawn plan and labels but no key giving 23 paired points or an indication of the seven rejected. The [frame entry](../../../../../pipeline/vision/canon/frame.toml) and its first version at c7764ac2 give the scale, turn, origin and counts. The earlier atlas alignment concerns a different image. The fitted transformation alone cannot identify its inputs. The six comparisons above remain the only named checks here. A list of pixel and ground pairs from the original fit could change that.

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

## Transferring the original six marks without a second choice

For the reader entry use the [original marks](plan-pixels.csv) and [their image-only transfer](plan-transfer.csv). They give **5.11 m RMS**, median 3.69 m, maximum 9.82 m at B. The table above records the hand transfer, made with the comparison list in sight. I added the mechanical transfer after reviewing that limitation. The six X0183 marks were already fixed, with SHA-256 `c1892c992b7536a7efb1af203c5c3867705a09d8bcd670c3443291242868b49c`. The manual slide pixels and the modern positions play no part in transferring the strokes. This is a check on copying between reproductions, with one set of historical marks and the same ambiguous modern corners.

1. Use 8-bit greyscale for X0183 and 255 minus the grey value for O0337. I used OpenCV 4.12, SIFT defaults, one thread, seed 7. Leave out X0183 keypoints closer than 75 px plus six keypoint sizes to any picked corner. Keep descriptor matches which pass the 0.70 nearest to next-nearest ratio in both directions. Of 60 pairs, a projective fit with a 3 px RANSAC threshold kept 29 at 1.14 px RMS. They all lie left of x568. Projecting to the far end of the print with those alone gave a shift of nearly 90 px against the strokes. Reject that extrapolation.
2. Use a similarity only to centre a search. OpenCV's `estimateAffinePartial2D` on the same pairs at 4 px keeps 31. For exact replay the search centres are (1.05449308u + 0.0206818661v + 406.289151, −0.0206818661u + 1.05449308v + 47.4009268). A 65 px square, bilinearly centred on each original mark, is resized to 67 px. Find its maximum normalised correlation (`TM_CCOEFF_NORMED`) in a 167 px square bilinearly centred on that prediction. Add the integer peak offset from (50,50). The next peak in the file excludes an 11 px square around the best one.
3. Only then apply the plan transform above and subtract the very same shifted comparison vertex. With 35 and 51 px windows instead, again enlarged by two, no match changed by more than 1.42 px. In a trial with a known enlargement of 1.03 and translation (78,41) px, biasing the search centres by (+20,−16) px recovered all six within 0.01 px. That test checks the local displacement arithmetic. It cannot establish common survey control.
4. P6 differed most from the hand transfer, by 3.17 px, within the 5 px allowance. Its top correlation of 0.51 compares with 0.43 for the next peak. Keep its identification weak. No change to the 11 and 16 m conditional doubts. The two transfers support the same caution at villa B.

## Return

- **What** · Six corners on six houses. No point excluded.
- **Sources** · X0183 for first marks, O0337 for frame coordinates, Microsoft for comparison and Esri imagery for checks.
- **Sheets** · Verified, layers and land. Tested the origin and a synthetic −90° turn. With origin (100,40), scale 2 and pixel (5,6), the answer is (88,30). Reversing the east-axis north increment moved it 20 m. Omitting the actual turn would move the six points 3.51–4.70 m. Inverse calculation recovered each slide mark to better than 0.001 px before rounding. PROJ UTM 35N agreed with the grid conversion within 0.001 m.
- **Seen by** · Codex alone, checked. First marks frozen before comparison. Neither control independence nor wall-foot identity is established.
- **Inferred** · C, fair for the printed marks. B, weak for matching modern outlines, especially B and palazzina 09. D4 for trial heights and working doubts.
- **Needs** · The original control list and a matching surveyed wall corner at villa B to distinguish different construction from a registration error. No change to the frame.
