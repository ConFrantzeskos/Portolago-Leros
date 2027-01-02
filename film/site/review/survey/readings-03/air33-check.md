# O0338 tested on five buildings outside the camera fit

**The six points miss by 2.18 m RMS** against the later aerial, with a median of 2.11 m and a worst miss of 3.00 m. Their mean displacement is 0.29 m east and 0.22 m south. The four roofs near the Mercato disagree even on the sign of the eastward error. The observations do not justify moving the camera or claiming a half-metre check.

## The six comparisons

In [the return](air33-check.csv) the first pair is O0338, the second the 1940 aerial. The differences below are earlier minus later, in metres on the ground and in pixels on the complete earlier page. “Across” is the size of the component perpendicular to the direction the **difference** moves if the common roof height changes.

| Line | Feature | Earlier pixel | ΔE | ΔN | Distance | Across | Δx, Δy in px |
|---|---|---|---:|---:|---:|---:|---|
| 2 | F.104 | 1085 / 646.75 | +2.45 | +0.73 | 2.55 | 0.66 | +6.10, −5.02 |
| 3 | F.66 | 1203 / 694.5 | +2.95 | −0.57 | 3.00 | 0.78 | +12.07, −3.30 |
| 4 | F.59 | 1274.75 / 682.25 | −2.12 | −0.18 | 2.12 | 0.01 | −6.38, +3.49 |
| 5 | F.65 south | 1266.5 / 646.75 | +1.56 | +0.19 | 1.57 | 0.09 | +4.49, −2.61 |
| 6 | Balilla high roof NE | 1965 / 711 | −1.90 | −0.88 | 2.09 | 0.34 | −1.75, +4.49 |
| 7 | Balilla high roof SE | 2016 / 746 | −1.18 | −0.58 | 1.31 | 0.21 | −0.93, +2.92 |

The first four pixels give the centres for finding the roofs. For measurement I intersected each corner with the plane, then took the mean of the four ground coordinates on each print separately. Pixel differences come from projecting those two ground points onto O0338 at the same height. All calculations precede rounding. The RMS on the page is 7.43 px.

## What was independent

[O0338](../../../../../research/catalogue/builder.csv#L1034) and [X0119](../../../../../research/catalogue/codex.csv#L120) are one page, leaf 6 of the AIAL presentation, 3000 × 1687 including both margins. The year in the camera key is disputed. The [fit record](../photo-1933.md) suggests 1935 or 1936. None of these five buildings was used in [either aerial fit](used.md). The two cameras share some controls, including the Mercato and shops. No camera or level was adjusted to reduce the misses.

- **Four older houses.** I used the already frozen corners A–D on [O0338](../readings-02/O0338.csv) and [the later aerial](../readings-02/air-1940.csv). These are new tests of the earlier camera at the [later print's own rim heights](../readings-02/measurements.csv), rows marked `air`. The paired solution uses the test image and was excluded. The [first reader](../readings-02/houses.md) used the later image to find the earlier search areas. These are held-out features with guided identifications. They cannot count as four fresh blind identifications. The high block, the two low ranges and the small house by the upright retain their arrangement. F.66 is weak where foliage hides the west end. Its opposite long sides read 8.8 and 11.2 m here, against 11.0 and 11.1 m in the later print. I kept that miss. The fifth candidate, F.45, had no secure rim in the earlier reading.
- **Casa del Balilla.** I marked the two ends of the upper east coping, U and V in [the new pixel record](air33-pixels.csv#L22), before comparing the paired roof marks. I knew the rough site from the search for surviving houses. The opposite view reverses their order. [Marks EN and ES in view A](../balilla-marks-29.csv) are 640.625/861.375 and 438.375/857.375 in camera pixels. [The three-view survey](../balilla-planes-29.md) gives [8.904 m above the house zero](../balilla-planes-29.csv#L3) from A, O0626 and O0638. Adding [1.50 m](../balilla-ground-29.csv) gives 10.404 m for arithmetic. Changes reported in 1939 may matter. The two ends share a height and one roof.
- **A separate check without the later aerial.** Intersecting EN and ES from O0626 and O0638 alone with `triangulate_point` gives 2880.76, −3901.25, 10.40 and 2877.76, −3917.33, 10.58. O0338 at those heights misses by 2.91 and 3.25 m. The rays cross at only 14.3° and 14.9°. These photographs share the camera network and may postdate alterations. The different result stays separate.

## Limits of the search

In the new pixel record, A–L denote a **different** set of inland candidates. I froze their marks before checking the local map. The road pattern and roof shapes gave no secure match to the named villas or workers' houses. Trial intersections at 8–14 m had no unambiguous counterpart on the [Microsoft footprints](../../../../../data/island/microsoft/footprints.geojson) after the frame shift of −0.20 m east and +0.05 m north. The western naval base is beyond the picture. M–T turned out to be the school, which helped set the camera. W, X and Z are at openings or a curved edge without clear corner matches. The lower wing Y versus LS at Z 6.628 gives 0.54 m but the inside and outside of the lip are hard to separate. That trial is outside the six. The new file preserves each batch of marks, including the rejects.

## Uncertainty and checks

I used [the shared rays and projection](../../../../../pipeline/engine/photogrammetry.py) with `oblique_1933.camera` from [the frame](../../../../../pipeline/vision/canon/frame.toml) and `air-1940` from [the camera table](../../../../../pipeline/vision/canon/cameras.json). Apply the six-number cut to raw aerial.jpg marks once. The Balilla marks are already in camera pixels. The only level used for each pair is the one given in the CSV.

The 19-in-20 margins are judgements conditional on the match. I added the following contributions, rounding up to a tenth of a metre.

1. Twice the 0.6 m scatter of the later camera. The earlier camera's own reported 0.8 m scatter is what is being tested.
2. The largest local displacement for each stated pixel allowance, using the two axes of `ray_to_z` and the largest singular value of their centred differences. I averaged the four bounds per roof before adding both prints, allowing errors to move together. The Balilla picks allow 4 px in each image.
3. The change in the **difference** when the common level moves by 1.25 m on the older houses or 0.60 m on the high hall. These allowances include the uncertain pavement and screened feet, or the spread of the three-view trials and site zero. A metre of level changes the difference by 3.12–3.76 m. This explains why a large radial miss can coexist with a much smaller one across the ray.

**Checked by Codex on 2 January 2027.** The later four centres reproduced the original air-only table within 0.02 m. The selected O0338 corners projected back within 0.000001 px. A planted horizontal slip of 20 px moved all six checks by more than 3 m. The source and correspondence limits above keep this a check of the frame, with no claim of a verified position.
