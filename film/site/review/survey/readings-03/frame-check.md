# How well the six sources locate a feature · 2 January 2027

**Keep the frame. Leave accuracy open.** Six checks per source, plus six lower marks on the earlier satellite view. The strongest comparison is between roofs and automated building centres. The weakest correspondence is the stepped outline of villa B. Shifting the map to fix that corner would put villa A further out. See [what the builder used](used.md) and [the measurements](../../../../../pipeline/vision/canon/frame.toml).

| Trial | Pairs | Horizontal RMS, m | Largest, m | Limit on interpretation |
|---|---:|---:|---:|---|
| [South-west aerial, mid-1930s](air33-check.md) | [6](air33-check.csv) | 2.18 | 3.00 | Five roofs outside the fit. The later aerial guided four earlier identifications. |
| [1940 aerial](air40-check.md) | [6](air40-check.csv) | 2.41 | 3.68 | Two buildings outside the fit. The assumed coping heights are modern. See the separate local correction below. |
| [Plan attributed to 1934](plan-check.md) | [6](plan-transfer.csv) | 5.11 | 9.82 | Six houses. Image-only transfer of the first marks. The old controls are unnamed. The intended building can differ from the one built. |
| [OpenStreetMap](grid-check.md#road-crossings) | [6](grid-check.csv#L2) | 1.55 | 2.89 | The fit used nine unidentified marks. The two readers might have used some of the same nodes. |
| [Microsoft](grid-check.md#building-outlines) | [6](grid-check.csv#L8) | 0.72 | 1.40 | Overlap with the original controls is unknown. The unnamed source image could be related. |
| [Wayback 12457, roofs](grid-check.md#the-two-dates) | [6](grid-check.csv#L14) | 4.56 | 6.59 | The sea wall alone set the shift. Height moves the apparent roofs north in the older picture. |
| [Wayback 12457, ground](grid-check.md#the-two-dates) | [6](grid-check.csv#L20) | 0.83 | 1.37 | Three were marked after comparison. Three use the same 2024 marks as the road check. |

**How to read the sheet.** These are the distances between the two horizontal positions, with both readings and their assumptions contributing. Each group uses all its named marks. The numbers are neither the fitted scatter nor a 95% limit. I saved references to the first measurements for the reader check. The plan uses the [transfer of the original six corners](plan-check.md#transferring-the-original-six-marks-without-a-second-choice). The three late Wayback ground marks V10–12 stay available for diagnosis only. I left the existing scatter, allowed errors, source counts, geometry and agreements on exceptions unchanged. A reader credit alone must never promote one of these to an independent control.

## One local correction matters at Customs

The [six original camera comparisons](air40-check.csv) use the common image grid. In the [adjustment](../../../../../pipeline/vision/adjust.py) the project also makes a house-specific correction at Customs. The nearby Via Querini blocks put the 2024 picture 1.300 m west and 0.275 m south there, with 0.417 m left in doubt. This shift had already been measured outside the building. I tested the effect without changing any pixel, camera or picked corner.

For C1–4 subtract the two signed outputs of [`canon.step("customs", "esri-2024")`](../../../../../pipeline/vision/canon.py) from the satellite E,N before matching the K02 ray. Repeat the [height calculation](air40-check.md#where-the-heights-come-from). Leave H3–4, which depend on K02 and K04 alone, untouched. The historical camera was held fixed throughout.

| Mark | Revised height, m | K02 to satellite gap, m | 1940 minus comparison E, N, m | Horizontal miss, m |
|---|---:|---:|---:|---:|
| C1 | 9.881 | 0.776 | +1.967, +0.101 | 1.970 |
| C2 | 9.722 | 0.572 | +0.948, +0.621 | 1.133 |
| C3 | 9.423 | 0.297 | +0.105, +0.342 | 0.358 |
| C4 | 9.510 | 0.193 | +0.378, −0.229 | 0.442 |

**The six-point RMS becomes 1.33 m.** Use this comparison when working with the corrected town. The shift is independent of the Customs marks themselves, but the shops used to estimate it helped orient the historical camera. Do not count the new calculation as a second test. The six positive north components in the uncorrected comparison fall to five. The directions still disagree between Customs and the town hall. We have no reason to translate the 1940 picture on this evidence.

## What belongs on another sheet

[The proposal](used.md) puts the two square and hotel façade pictures with shell detail. All available features helped set those cameras. The obsolete blurred mosaic and the sharp O0633 have different registrations. The [sharp fit](../readings-02/mosaic-transforms.csv#L2) on twelve controls gives 2.82 m RMS on the controls and 3.39 m with each left out. Reusing that test for the blurred mosaic would attribute a different picture's results to it. No fresh reader credit was entered for these three.

## The Regina decision

[The builder's eleven lines](builder.csv) repeat [my two ranges](../older-01.md#the-barracks) on GeoEye-1. The new centres differ by 0.36 m at the low range and 0.11 m at the long one. The perpendicular differences reported for the edges have RMS 0.47 m. Both reductions used the same heights and lean. A height difference of 2.5 m moves a foot by 0.32 m. Changing just the northward lean by 0.04 m/m moves it by a further 0.24 or 0.46 m at the two nominal heights. The [recorded Microsoft centres](../../../../../pipeline/vision/canon/places.toml) are 0.82 and 1.95 m away, and do not resolve what stood here in 1938. **Keep both 2.50 m placement allowances.** The builder agrees.

## Recheck

I recalculated the six plan coordinates and polygon vertices from the two named sources. I also replayed both aerial tables with the [shared camera library](../../../../../pipeline/engine/photogrammetry.py), including the paired modern cameras, the native and cropped aerial coordinates and the four separately intersected corners of each older roof. For each calculation the replay agrees with its own recorded coordinates within 0.02 m after rounding. This checks calculation and transcription. See the individual reports for the limitations of the identifications and the rejected features.
