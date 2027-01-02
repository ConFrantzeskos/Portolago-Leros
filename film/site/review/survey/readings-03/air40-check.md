# The 1940 camera from two buildings outside its fit · 7g

**Found, 2 January 2027. The six roof marks cannot establish half-metre accuracy.** At the measured modern heights, the 1940 rays fall west of both town hall corners and east of all four Customs corners. All six fall north of the comparison marks by 0.47 to 1.29 m. A single translation would leave the two buildings at odds. The six horizontal distances have a root mean square of 2.41 m. They share two roofs and one modern photograph.

| Mark | Modern top above sea, m | East miss, m | North miss, m | Distance, m | Print miss, px | Conditional doubt, m |
|---|---:|---:|---:|---:|---:|---:|
| H3 | 10.385 | −1.68 | +0.93 | 1.92 | 6.35 | 5.7 |
| H4 | 10.899 | −0.78 | +0.90 | 1.19 | 5.64 | 5.5 |
| C1 | 10.210 | +3.60 | +0.76 | 3.68 | 27.70 | 6.4 |
| C2 | 10.032 | +2.51 | +1.29 | 2.82 | 24.42 | 6.5 |
| C3 | 9.751 | +1.68 | +1.06 | 1.99 | 16.18 | 6.9 |
| C4 | 9.854 | +2.04 | +0.47 | 2.10 | 14.06 | 7.2 |

[The six pairs](air40-check.csv) put the historical ray first and the modern comparison second. The signed distances subtract the latter from the former. [The pixels](air40-pixels.csv) give the signed image residual in the other direction, projecting the modern point into the print and subtracting the original pixel. Extra digits allow reproduction.

For use with the adjusted town see [the separate Customs correction](frame-check.md#one-local-correction-matters-at-customs). This first test keeps the raw GeoEye-1 reference.

## What was fixed first

I inspected the [uncropped print](../../../archive/aerial.jpg), 1610 × 1064, and froze six candidates and eight alternatives from the [earlier blind Codex raw readings](../aerial40-codex.csv) before opening the comparison measurements. They are fresh against the [fit list](used.md). Copying a pixel from another Codex pass adds no new witness. The two buildings were outside the fit. I used no hotel, cinema, market, sea wall or shop points to test it.

The six first choices were T03, T01, T33, C01, C03 and C05. T03 and T01 are at (300,67) and (286,42) on the seaward wing. The [present views](../town-hall-today-28.md) show open ground and lower structures where the upper frontage stood. The tall block beside the drum stops short of the sea. Its two ends would test a different wall. I took the first two reserve corners, T32 and C09. The remaining reserves C07, T06, T07, T04, C02 and C04 were unused. No choice was made by minimising a historical miss.

H3 and H4 are the two ends of the long high coping at the north of the town hall. H3 is the corner **before** the short stepped return. The forward tip on the hotel side belongs to the next run. For Customs, C1 and C2 mark the two ends of the long foreground coping. C3 is at the far end of the shaded side. C4 is where the seaward run meets the chamfer. The modern tiled centre makes C4 the least certain identification.

## Where the heights come from

The height column gives a modern estimate at each corner. I could not establish the old coping levels independently. The comparison asks how the print would place each mark if the same level held. A changed parapet, a mistaken edge and camera error can all move this answer.

- **Town hall.** I used A128 with L210 and A126 with L209 from the [Codex readings](../town-hall-today-codex.csv) of the public KAAF exposures K02 and K04. I verified the original file hashes against the camera records and inspected the corresponding crops. The six coefficients of each camera's `cut` map native pixels into its working image. With the two fixed 2024 cameras in `pipeline/vision/canon/cameras.json`, `triangulate_point` gives the three coordinates together. The rays cross at 63.1° and 60.0°. The root mean square misses on the two originals are 0.09 and 3.14 px respectively. The two tops differ by 0.51 m. I kept both heights.
- **Customs.** [Only K02 shows this building](../customs-aerials-28.md). I paired its [D04, D05, D01 and D03](../customs-aerials-codex.csv) with outer roof marks on Esri World Imagery, GeoEye-1 of 10 August 2024. The native pixel origin is the northwest corner of z18 tile x150625 y101913. The tile coordinates go through inverse Web Mercator and the project's `utm`. For each trial height I subtracted from the satellite position 0.04 m east and 0.12 m north per metre above the local ground, using the reference lean in `frame.toml`. I chose the height giving the smallest horizontal gap to the K02 ray, then took the point on that ray. The remaining gaps range from 0.14 to 0.93 m. The 1940 picture takes no part in estimating those heights.
- **Ground and date.** The [quay photograph point S25](../levels-28.md) gives 1.00 m at the town hall. Customs has no corresponding spot level. I used 1 m only as the origin for the satellite lean and varied it from 0 to 2 m. The [1933 Customs elevation](../customs-front-28.md) labels an 8.00 m height at D26. Adding the trial 1 m gives a separate design scenario at 9 m. At that level the same four horizontal misses would be 2.03, 1.63, 1.14 and 0.84 m, with the modern horizontal points held fixed. No evidence establishes a uniform 9 m level in 1940.

## Limits of the comparison

I used the fixed `oblique_1940.camera` in `pipeline/vision/canon/frame.toml` on native pixels with `pipeline/engine/photogrammetry.py`’s `ray_to_z` and `project_points`. Using the more precise `air-1940` entry with its own pixel transform moves the answers 0.05–0.23 m. Changing only the trial height by 0.50 m moves the town hall 1.50–1.58 m and Customs 0.66–0.74 m.

**What survives a change of historical height.** With each modern east and north held fixed, measure its perpendicular distance to the horizontal trace of the old ray. The hits at the stated height and half a metre higher define that line. The distances are 0.75 and 0.82 m at H3 and H4, then 0.05, 1.03, 0.95 and 0.14 m at C1 to C4. The largest full miss, C1, is almost entirely along the ray. The uncertainty in the modern position still applies.

The 95% doubts are conditional working estimates. I tested both limits on each pixel axis, two pixels on the wartime print and the listed native allowances on the modern pictures. At Customs I also varied both lean coefficients by 0.04 and the ground level as above. Each trial recomputed the reference height and horizontal position together. To allow for level changes I tried ±0.50 m at the hall and ±1.30 m at Customs, enough to cover the height difference to the design scenario. These ranges are judgements. The 2024 calibration has a common horizontal allowance of 0.35 m in the frame. I used 0.35 m as an additional vertical sensitivity and added 0.875 m horizontally, 2.5 times that common scale, to the largest joint change in the residual vector. The result rounds up to tenths. The camera under test gets no extra allowance.

The [1940 fit](../photo-1940.md) uses shop positions from the same modern aerial work. The KAAF cameras also share control with the hotel and cinema. Consequently this is a check on omitted buildings within a related frame. The two modern photographs and six marks cannot certify an independent absolute position. The historical image is grade A, the modern observations B with survival unconfirmed, and the comparison weak. No camera was adjusted.

**Checks.** Synthetic points returned through both reference methods within 0.001 m. An eight-pixel satellite displacement moved the solution by over 2 m. A ten-pixel vertical error in the historical print moved each synthetic hit by over 1 m. Modern control of the original coping heights would decide more than additional marks on either roof.
