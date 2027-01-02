# What the street photographs show · Codex · 2 January 2027

**Keep 1.78 m at the Mercato and 1.25 m at customs. Use 1.29 m at the post office.** The new labels in [the comparison](comparison.csv) preserve all the pixels and all the numerical differences. Only one mark changes which points count. The two fresh readings of the [1940 photograph](../../../archive/aerial.jpg) were made without showing the readers the projections or the suggested answers. They check identification in one image. For the other views I knew the model.

## The arcade and the kerb

The reader traced the outside stripe continuously round the street corner. In coordinates starting at the first pixel centre, the stripe curves through (291,143), (300,150), (310,151) and (345,146), then passes below the piers. The outer line turns at (430,134) and runs through (435,138) and (440,143) towards the palm. The brighter inner line aligns with the feet of the piers and ends at the west pier. Near x 430 it lies at row 124.5 ±4. My old mark **13B at (430,127)** followed this apron. Its original 2.84 m transverse difference stays in the table under *arcade apron*.

| Outside stripe | Reading allowance px | Across kerb m | Past end m |
|---|---:|---:|---:|
| 380,141 | 3 | +0.03 | 0 |
| 400,138 | 2 | +0.05 | 0 |
| 415,135 | 2 | +0.38 | 0 |
| 430,134 | 2 | −0.15 | 1.47 |

The stripe bends away just beyond the end. The measurements above repeat the [height solution](kerb-replay.md), with no change of alignment. They test which stripe continues. Leave the endpoint open to a surveyed stone. Of the three original kerb marks, 12A sets the 1.29 m transverse limit.

## The strip between customs and the Balilla

The fresh reading gives the upper and lower lips at x 361, 387, 413, 434 as rows 858.0/863.1, 857.3/862.3, 857.3/862.8, 857.5/862.1. Allow 2 pixels in height. Both ends disappear against buildings or shadow. The mean of nine columns round x 380 peaks at 177 on an 8-bit grey scale. It is 182 at the opposite kerb near (395,782) and 191 at the bend near (785,859). The two adjoining roof copings reach 231 and 245. Brightness alone cannot identify a garden wall.

I tested two heights for the same 1940 picks. Where the first ray meets the pavement, and where it meets a cap 0.8 m higher, I projected the point into [O0638](https://lerosisland.gr/wp-content/uploads/2017/05/880_10203188395416865_40825014_n.jpg). The later photo shows the street between the buildings. These are native rows on its 1200 × 761 image, using [centre-east](../../../../../pipeline/vision/canon/cameras.json) and interpolating between the two projected endpoints.

| Column | Visible stripe ±2 px | Pavement | Raised cap | Model kerb |
|---:|---:|---:|---:|---:|
| 235 | 579.5 | 579.0 | 572.9 | 576.8 |
| 245 | 578 | 578.0 | 571.8 | 575.8 |
| 255 | 577.5 | 576.9 | 570.8 | 574.8 |
| 265 | 576 | 575.9 | 569.8 | 573.8 |

The ground interpretation fits better if this is the same stripe. Even the facing kerb by the shops projects 1–2 pixels low. O0638 is postwar. The earlier O0338 cannot separate two lips in the patch between (1971,802) and (1997,820). In X0038 fig. 202 the Balilla corner hides part of the gap. Two pixels of disagreement here cannot settle which ground edge survived or the line of the 1938 stone. Keep the original differences as a warning under *customs strip uncertain*. The print of 1940 supports the strip alone.

## The gutter outside the market

The [KAAF photograph](https://www.kaaf.gr/storage/files/photo-kostis-aghghelopoylos-4-n-68610189d4303.jpg) shows two pale steps, a drain near (2605,1152), a grey band and a darker road. I read five sections at the southeast turn short of the parked cars. On each native row, x increases towards the road. A is the upper bright crest, B the second, D the dark seam beyond it, R the transition to the road. The last two columns show how much the width depends on where we place the foot.

| Row | A | B | D | R | B to R m | D to R m |
|---:|---:|---:|---:|---:|---:|---:|
| 1140 | 2600.5 | 2610 | 2614 | 2627 | 0.92 | 0.70 |
| 1130 | 2609.5 | 2618 | 2622 | 2635 | 0.92 | 0.71 |
| 1120 | 2619 | 2627 | 2631.5 | 2643 | 0.87 | 0.63 |
| 1110 | 2627 | 2635.5 | 2640 | 2650 | 0.79 | 0.55 |
| 1100 | 2636 | 2644 | 2650 | 2658 | 0.77 | 0.44 |

Use the full 4564 × 3000 photograph registered as air-2024-south-east. Apply its six cut coefficients to the native pixel, then [ray_to_z](../../../../../pipeline/engine/photogrammetry.py) at a common local 1.60 m. Measure across the best straight line through A, along the normal (0.9615,0.2749) in grid metres. Each column contributes about 0.054 m across. Allow 2 px at the inner edge and 3 px at the road, together about 0.27 m before any step height or change since 1940. This local width check uses no absolute street position.

A width of 0.90 m is plausible here today. The [period street view](../../../archive/market-1936.jpg) foreshortens the strip at the far side of the road. The riders and pedestrians cross it. Neither view supplies a constant width for both curved ends in 1940. Mark 9A and 9B as *outer band*, keep the full discrepancies and leave the surveyed lower step where it is.
