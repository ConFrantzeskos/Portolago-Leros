# The market from the air · 1940

**Photographic registration failed.** These are measurements of the earlier drawing and camera (through c98b867). The owner accepted only Local visually. Town, Survey and Kerbs miss the building. The rim-only test misses the tower. The [ten full-size comparisons](blind-codex.toml) also have visible errors.

**Local is a check on proportions.** Four corners and three rim coordinates set a common shift, turn and scale. The apparent 0.54 px accuracy at those corners reuses the answer. On edges excluded from the fit the opening misses by up to 3.60 px and the lower faces by 2.50 px. Keep Local and the photograph available together. Use **Inspect failed alignments** to diagnose the errors.

Before presenting another alignment, compare every visible wall foot, opposing end and roof against the unmarked print at full resolution. Record the largest coherent miss and its direction, including the least convincing edge. Withhold the proposed building from camera calibration, distinguish uncertain landmarks from visible misses and check another exposure. An unresolved mismatch blocks acceptance even if the rest of the drawing agrees.

**Earlier measurements** If the outer ring fills the same width on the print, the middle and upper steps differ by only 0.54% and 0.10%. The dark opening is about 4.6% narrower in proportion than the model’s inside coping. This is the next edge to identify. [One list for the builder](market-shell.md) · [Measurements and replay](codex-methods/market40.py).

## A camera without the market

The [earlier yellow comparison](https://github.com/ConFrantzeskos/Portolago-Leros/blob/a80d737/film/site/review/evidence/town-1940.jpg) identifies the surrounding roofs. The [red proof and its checks](red-proof.md) are available in **Kerbs** under **Show Claude’s model in red**. I measured on the [unmarked 1610 × 1064 print](../../archive/aerial.jpg). The [register](../../../../pipeline/vision/canon/photographs.md) calls this the photograph printed in 1940. It shows the pre-damage building. Its shutter date and any work since 1938 need confirmation.

A separate reader fixed the market corners and concentric edges on the unmarked original before the first market projection. I had seen the print and older measurements. Another reader audited [the old camera](codex-methods/camera.py) and repeated its trial leaving out the market. The latter gives 17.44 px RMS on seven market readings. It uses the two blocks of shops at one trial height and a local overhead frame. The twelve controls of the [other published pose](../../../../pipeline/vision/canon/frame.toml) are unnamed. I could not certify that it excluded the market.

I reused the existing perspective solver on the [new measured grid](https://github.com/ConFrantzeskos/Portolago-Leros/blob/dc8c446/pipeline/vision/canon/places.toml) with no market mark in the fit. Sixteen controls cover customs, four groups of shops, the hotel and the town hall at several heights. The script records all correspondences, including a seventeenth rejected west-terrace corner. I had paired two different levels there, giving a 40 px miss in the preliminary fit. Keeping it gives 13.98 px RMS and changes the market prediction by up to 12.25 px. That selection was made before predicting the market.

**Retained fit** · Eye E3046.50 N−3913.06, 133.91 m above the grid zero, 9.04° north of west, 28.88° down, roll −1.12° in the solver, focal length 2529.77 px. Principal point (804.5,531.5) assumed. Fit RMS 9.36 px. Six further shop checks give 4.27 px RMS. The entire market was withheld, including all four tower corners, both sides and the near edge of each of four circles, the far edge of the aperture and three lower edges. No market mark updates the camera or geometry. The historic print has informed some of the surrounding geometry. This is a new holdout test on a shared source.

## What falls where

Pixels start at the top left pixel centre, right and down positive. Differences are projection minus reading. Metres measure the equivalent displacement parallel to the image at that depth. The photo cannot determine the same distance along the sightline.

| Tower coping | Read | Predicted | Difference px | Difference m |
| --- | --- | --- | --- | --- |
| SW | 814.5,57.5 | 807.62,63.57 | −6.88,+6.07 | −0.95,+0.84 |
| NW | 876,47.5 | 867.90,52.99 | −8.10,+5.49 | −1.13,+0.76 |
| NE | 895,59.5 | 887.32,64.34 | −7.68,+4.84 | −1.05,+0.66 |
| SE | 833,70.5 | 826.47,75.17 | −6.53,+4.67 | −0.89,+0.63 |

The reader checked both overlay switches at native size and confirmed that the near-left trace reaches the underside. The cap’s 9.04 px RMS falls to 0.83 px after subtracting its mean vector. This is a **shape diagnostic only**. Moving from 19.85 down to 19.50 would drop the trace 2.45 px. Raising it to 20.30 lifts it 3.16 px. Omitting just the customs house changes the sign of the mean vertical error, from +5.27 to −3.69 px. Omitting the hall gives +12.07 px. The camera cannot settle 35 cm. Keep **19.85 to the coping and 20.30 to the rods** on section and mesh evidence.

| Edge, radius / height m | Observed left, right, near | Miss px, same order | Miss m, same order |
| --- | --- | --- | --- |
| Outer drip 15.170 / 5.522 | 834.5,1063.7,240 | −4.06,−8.68,+0.49 | −0.55,−1.17,+0.06 |
| Middle 9.704 / 6.682 | 875,1021,214.5 | −4.25,−6.42,+1.92 | −0.57,−0.87,+0.25 |
| Upper 7.800 / 7.512 | 890,1008,203.3 | −5.18,−7.45,+1.87 | −0.70,−1.00,+0.25 |
| Opening 6.348 / 8.259 | 902,994,193 | −6.43,−4.14,+2.83 | −0.87,−0.56,+0.38 |

The rear edge of the apparent opening at y163 misses by −1.18 px (−0.16 m). Across the near middle the feet of drum, middle and upper faces read y254, 225.5, 207.5. At radius/height 15.121/3.43, 9.649/5.29 and 7.745/6.68 the misses are respectively +1.26, +0.63 and +3.40 px (+0.16, +0.08 and +0.45 m). The model gives a 14.77 px outer face where the reader sees 14 px.

**Every large horizontal miss in the table shares one sign.** A common camera or placement error can account for it. Removing the three turret controls moves a projected coordinate as much as 36.65 px and changes the projected outer diameter by 16.02 px. A change to the shell cannot be justified on that fit. The ratios of the steps to the outside, however, vary by less than 0.1 percentage point across those omissions. The model widths are 224.58, 143.83, 115.73 and 94.28 px against 229.2, 146, 118 and 92 px. These widths are independent of any centring shift.

Allow about 1–2 px on the tower, 1–1.5 on central heights, and up to 3 on the obscured outer left and upper step. The dark roof ends at y235.5, above the secondary lip at y240. The low opening behind the rail at y174–178 has a dark span of only about 75 px. Edge selection alone can overwhelm the apparent discrepancy at the clear opening. Check the inner masonry profiles and rail against a closer view.

## Why the first overlay was visibly off

The owner spotted the displacement. I presented a prediction from other buildings without making its failure clear in the viewer. The town camera puts the tower an average **7.30 px left and 5.27 px low**. At three viewport widths the browser put both layers at exactly the same origin and size. The error is in the prediction. The data cannot separate a pose error from a position error here. No building or photographic reading has been moved.

Run `python3.12 -B film/site/review/survey/codex-methods/market40.py --overlay` with the inputs from 569bf1a to make the [viewer's](codex-methods/market40.html.in) local comparison in work/market-edges/market40.html. The print and outlines share one coordinate system. Hold the picture for the unmarked source. Lower edges and schematic back arcs have separate switches. The five modes below show the original tests.

| View | What sets the fit | Tower corner RMS px | Two steps, largest miss px | Opening, largest miss px |
| --- | --- | ---: | ---: | ---: |
| Town camera | 16 points away from the Mercato, original prediction above | 9.04 | 7.45 | 6.43 |
| Square Survey | [Joint survey](square-joint.md). All six aerial Mercato marks withheld, no 2D adjustment | 5.13 | 4.37 | 8.56 |
| Kerbs | Published camera from a80d737, sea wall and kerbs, unadjusted | 6.23 | 10.91 | 12.07 |
| Rim only | Outer left, right and near extremes. Scale 1.02058 and shift, no turn | 3.18 | 1.43 | 3.29 |
| Local fit | Same three coordinates plus four tower corners. One scale 1.01831, rotation 1.009° clockwise and shift for the entire drawing | 0.54 fitted | 1.57 | 3.60 |

The local fit puts equal weight on eleven coordinates. It remeasures the silhouette extrema after turning. At the print centre the drawing shifts 1.94 px left and 2.42 down. All five comparisons leave the two intermediate lips, opening and three lower edges out of the aerial fit. The two step widths in the local fit differ by +0.44 px and −0.17 px. The opening projects **3.99 px wider** than the dark oval. The coping and the white band across the interior are different edges. Use the local fits for proportions alone. They establish neither absolute size nor placement. A full bare model comparison with a secure pose remains due.

**Square Survey** projects the [revised square solution with the market omitted on this print](codex-methods/square-trials.md#aerial-prediction-with-all-market-readings-on-that-print-excluded) through its own camera. Photographs of the market from other angles still contribute. The tower is 3.76 px left and 3.47 px high after [withdrawing the obscured hotel corner](square-hotel.md). The first square run gave 5.31 px RMS. The middle and upper lips are also high. The tower test improves while the far edge of the opening gets worse. The sign reversal makes the case for withholding a move even clearer. The four original tower picks and measured edges stay the same in every column. A saved link to a rejected comparison now opens Local until the reader chooses to inspect the failed alignments.

A second reader reproduced the fitted measurements separately on the same print. The script recovers planted similarities with displaced check points, tests the original camera and a metre of northing, and checks the source digest. The controls and common scale were checked offline in Chromium and WebKit from 320 to 1470 px.

## The sea wall and kerbs

**The new camera misses in a different direction.** With the [a80d737 registration](photo-1940.md), the tower projects 3.05 px right and 5.32 px high on average. Its RMS error is 6.23 px, compared with 9.04 on the original town camera and 5.13 on the square survey. The ring is farther right. I would keep the current origin. This evidence cannot justify a rigid move or a new tower height.

The **Kerbs** button uses the exact centre, stretch, lens and pose in [the camera entry](../../../../pipeline/vision/canon/frame.toml). No Mercato mark on this print adjusted the projection. The builder did use the kerb beside the market. The surrounding ground therefore forms part of the calibration. I used the measured shell in the current frame E2732.00 N−3843.20, Z2.20, turn 10.54°. The projection agrees with [proof.seen](../../../../pipeline/vision/proof.py) within 0.00000001 px across 10,091 vertices.

| Feature | Horizontal miss on print, px | Vertical miss, px |
| --- | --- | --- |
| Cap, SW / NW / NE / SE | +1.94 / +3.37 / +4.18 / +2.69 | −4.18 / −5.70 / −6.09 / −5.32 |
| Outer rim, left / right | +6.66 / +10.23 | −6.32 near |
| Middle step | +7.85 / +10.91 | −5.43 near |
| Upper step | +7.33 / +9.26 | −5.76 near |
| Aperture | +6.38 / +12.07 | −5.03 near, −9.98 far |

Changing cap height by +1 m moves its image (−0.21, −7.20) px. Lowering the tower alone would leave the error on the rest of the roof. Antigravity’s [independent E63 readings](https://github.com/ConFrantzeskos/Portolago-Leros/blob/4c6caa2/film/site/review/survey/square-points-antigravity.csv) put the NW corner at (862,49), against (876,47.5) here. Identify where the coping ends before using either point as a ruler.

**Version check.** The available saved mesh still carries the former origin (2733.4265, −3842.8369, 2.1163). [The shell reader](codex-methods/market-shell.py) now distinguishes it from a rebuilt file by all four clock centres, measured in the local axes. An ambiguous or unrecognised frame stops the measurement. Both frame choices were tested, including a displaced north clock. The new camera test uses the surveyed origin explicitly. No model was moved.

## Tower detail

Use **Tower detail** in the same viewer. The circle is the first reading (876,47.5), the diamond E63 (862,49). The dashed guides come from the scan. They intersect at **(873.39,47.44)**. The two picks lie 2.61 and 11.49 pixels from that intersection. The larger x is better supported. I would carry **x874 ± 3, y47.5 ± 1** for a new check. These are working allowances. The viewer retains the original observations for every residual and the original local fit.

I sampled the long edge downwards over columns 820–855 and the short edge from right to left on rows 50–59. The crossings at grey levels 130 and 180 on an 8-bit scale were interpolated between adjacent pixel centres. Two Theil–Sen lines give the intersection, with residuals 0.17 px in y and 0.72 px in x respectively. I chose the windows after seeing the disputed readings. No camera or building dimension enters. Varying thresholds and trimming the windows in 72 trials gives x871.55–875.86, y46.89–48.07. The background runs into the long edge near x862. That coordinate fits the long edge but misses the line of the short edge by about 14 px horizontally.

[Replay the measurements](codex-methods/roof-corner.py) with Python 3.12, Pillow, NumPy and SciPy. [The paired readings and tenth photograph](square-followup.md) test a separate question about the camera. The subpixel number for **Local fit** describes agreement with the selected marks. It is finer than our ability to identify the corner on the photograph.
