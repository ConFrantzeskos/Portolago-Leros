# Casa del Balilla · south wall

**What** — The south wall scales to **about 17.4 m** on the Dogana site plan. Neither sheet gives a written width. The smaller registry outline has too few pixels to settle the width or the entrance detail.

**Sources** — O0697, *Planimetria della Dogana di Porto Lago · Lero*, 1124 × 977 px. O0746, registry sheet, 861 × 525 px.

**Sheets** — Pixel pairs run right and down from the upper left of each image. South here means the end facing the Dogana. Ranges test plausible changes in the chosen endpoints.

**Seen by** — One independent reader. The marks are *found*. The ratio arithmetic is *checked*.

## O0697 · written and scaled

The hatched outline above the Dogana carries the sideways label `UBICAZIONE CASA BALILLA · LERO`. The sheet says `SCALA 1:200`. The written **23.65 m** runs lengthwise, from the rounded tip to the south line. Its arrowheads lie near (76,156) and (76,438). At the building itself the tip is near (190,155), the foot near (188,439). The other figures are offsets of 4.40 m above, 3.00 m to the left and apparently 7.00 m below.

The unnumbered south line runs from **(187,439) to (396,440)**. Using 209 px across and 283.5 px along gives 209 × 23.65 / 283.5 ≈ 17.4 m. Allowing 207–211 px across and 282–285 px along gives **17.2–17.7 m**. The short horizontal 3.00 m witness from about (125,207) to (161,207) supports this scale.

The west wall follows x ≈ 187–188 from the south corner up to the steps. The hatched projection at x ≈ 167–188, y ≈ 232–296 and the parallel treads below it end by y ≈ 321. **The south line excludes both.** Extending the measurement west to the landing edge would give about 19.1 m, or about 19.6 m to x ≈ 161 at the round end. These are envelope widths. The drawing does not resolve whether the landing was roofed.

## O0746 · outline only

The probable counterpart reads `G.I.L.` at (531,334) in parcel 40B, above `Dogana` and left of the long traffic island. Its south line runs from **(520,351) to (544,355)**, about 24.3 px. The rounded tip near (527,314) lies about 37.6 px perpendicular to that line. A faint continuing line at the west corner makes the join uncertain. No distinct steps or landing can be separated.

**Inferred** — Two conditional transfers from O0697 illustrate the uncertainty. Carrying over the 23.65 m depth gives **15.3 m** (13.3–17.5 m with ±2 px on each span). Matching the outer street edges across the block instead, from (99,330) to (610,330) on O0697 and (518,331) to (579,341) on O0746, gives **16.8 m** (roughly 15–19 m). This assumes the same street boundaries on both sheets. Neither estimate is an independent metric check.

**Needs** — A dimensioned building plan or a surveyed cross-street distance would test the width. The registry alone cannot show whether its simplified outline includes any part of the landing.

## Which part differs?

**Retain 13.82 m in the model. Record the wider design separately.** The earlier [landing hypothesis](../balilla-width-31.md) fails on the actual O0697 endpoints. The two protrusions do not meet the dimension being compared.

The decisive mark on O0697 may be the step in the eastern outline. It lies near x 343 and turns near y 296. With the western wall at x 187–188 and the eastern wall at x 396, the same scale gives **about 12.9 m to the step, then 4.4 m**. If the step separates the same main body and low wing as in the [model](../../../../../pipeline/vision/unbuilt.py), those widths are 8.71 and 5.11 m there. The largest discrepancy would be in the main body. The hatched drawing gives no roof heights to establish that correspondence.

The [power plan](power.md) gives about 17 ±1 m across the widest part. The [first registry measurement](../registry-codex-31.csv) gives 15.8 m and the [builder](../cadastre-1938.md) about 16.6–16.7. Drawings can share a layout. Their agreement is evidence of a proposal. A date of alteration alone cannot date a particular wall.

## Let both walls and both heights move

The previous comparison held one wall and the roof level fixed. Here the two roof points can move separately along the building and in height, and the pair can slide together across it. Only their separation across the site is prescribed. The free trial releases even that constraint.

| South section | Wall separation | RMS distance to six marks | Worst mark |
|---|---:|---:|---:|
| Low return, free | 13.67 m | 2.71 px | 4.48 px |
| Low return, model | 13.82 m | 2.72 px | 4.56 px |
| Low return, registry trial | 16.65 m | 5.74 px | 8.62 px |
| Low return, power plan trial | 17.00 m | 6.26 px | 9.28 px |
| Low return, first site-plan trial | 17.50 m | 7.03 px | 10.23 px |
| High hall alone, free | 8.42 m | 1.92 px | 3.16 px |
| High hall alone, model | 8.71 m | 1.98 px | 3.19 px |
| High hall alone, to the drawn step | 12.90 m | 7.71 px | 11.06 px |

[All 52 trials and misses](balilla-trials.csv). A, N and E are the cameras `air-1940` (X0183 p. 265), `centre-north-east` (O0626) and `centre-east` (O0638). These same photographs helped shape the model. They compare alternatives but cannot certify the year 1938.

- Use WS and LS from [the early readings](../balilla-marks-29.csv). **Turn** substitutes the [outer turn at (434,934)](../balilla-openings-29.md) in A for LS. **Dark** leaves the old mark at (434.625,928.125), close to the dark patch. It yields 12.93 m, 0.74 m less. The three small windows support the outer turn. **Hall** uses ES in place of LS.
- Read each camera in its own pixel coordinates. On the Balilla sheet set the front mark at (front_x, front_wall_y − 0.09), the other at (rear_x, front_wall_y + width + lip). The [coping](../../../../../pipeline/vision/kit.py) lip is 0.08 m at the return, 0.09 at the hall. Carry the points through `canon.on_grid` and add 1.50 m to the two local heights. Minimise equal-weight squared pixel errors with the shared [project_points](../../../../../pipeline/engine/photogrammetry.py) and SciPy least squares. The table reports distance per point. Columns A, N and E include cameras left out of the fit.
- The fit recovered a planted 16.66 m separation to within 0.001 m. With each camera left out in turn the free **turn** fit gives 13.60–13.98 m. Omitting A leaves only a 14–15° angle between rays and misses A by 9.30 px RMS. Moving one coordinate by its picking allowance (WS 2, 3, 3 px and LS 4 px) changes the width by up to 0.48 m. The shared `triangulate_point` gives 13.68 m across all three after the lips are subtracted. This checks the calculation on the same points.
- The 13.82 m fit still has a 4.56 px miss. It has no claim to centimetre accuracy. A view securely dated before the reported 1939 work and showing both southern wall ends would test whether these photographs represent the earlier state. No alteration to the model or approval of the shell follows.
