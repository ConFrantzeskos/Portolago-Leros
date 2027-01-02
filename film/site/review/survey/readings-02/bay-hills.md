# O0640 • Search and checks

The best-supported view looks **west-northwest, about 290° clockwise from grid north**, from near E 2,990, N −4,030 m (37.1305° N, 26.8563° E). The hills place the camera to tens of metres at best. Neither the exact spot nor the height of the lens is secure.

A working camera for the 1,500 × 1,037 scan has E 2,986, N −4,028, Z 17.3 m, azimuth 290.33°, down 3.88°, roll −0.19°, focal length 2,490 px and centre (749.5, 518). This assumes a lens 2 m above the modern surface, square pixels and no radial correction. The numbers in [camera.json](bay-camera.json) retain extra digits for repeat projection.

## Independent reading

I marked 53 points on the skyline of O0640 and searched the island without selecting a bay. I used 11,860 trial sites about 74 × 62 m apart on positive Copernicus surface cells within 65 m of the island polygon or inside it. The first search tested azimuths at 0.25° intervals and 42 focal lengths from 720 to 5,500 px. The score compared ridge shape at 49 columns after allowing for tilt and roll, with a small roll penalty. No buildings, shoreline or sea works entered the fit.

| First O0640 trials | E, N, Z m | Azimuth | Focal px | Search score |
| --- | --- | ---: | ---: | ---: |
| Near | 3020, −3839, 27 | 284.75° | 2488 | 3.73 |
| Far | 3982, −3841, 40 | 279.50° | 3699 | 3.76 |
| Different direction | −156, −74, 73 | 156.00° | 2488 | 4.42 |

I then used the wider print O0621, the same exposure. Its 15 extra marks at left and 12 at right test the first solutions. The supplied registration maps O0640 to O0621 by u′ = 0.653109u − 0.010324v + 283.068 and v′ = 0.009516u + 0.655754v + 63.845. All errors below are vertical RMS in O0640 pixels. At the first two fixed stations, after refining the direction, roll and focal length on the central print, the left and right extensions missed by 24.9 and 16.8 px at the nearer station and 32.4 and 25.6 px at the farther one.

## Wider skyline

Repeating the island search with the wider skyline moved the leading group south. For close comparison I used the upper outline of adjacent rows and columns of the Copernicus grid projected by the shared photogrammetry engine. A trial at E 3058, N −4033, Z 13.6 m scored 4.18 px on the distant hills but nearby ground blocked the view. The working camera clears that check and gives **4.21 px over all 80 marks**, with 2.98 px at left, 4.21 px centrally and 5.37 px at right. A rival around E 3263, N −4253 facing 293° gave 6.13 px. One facing 176° from E 531, N −2633 gave 6.58 px.

Two crest cells at (1170, −3405, 140) and (1392, −3344, 133) project to (687, 189) and (876, 180). I read the broad first high point at (677, 189) and the sharper second one at (877, 178). Omitting each crest region in turn gives 3.1 and 3.5 px RMS there. The low shoulder near x 1183 misses by 9 px. Holding out either entire extension gives 7.0 px at left or 10.3 px at right. Fitting O0640 alone again **after** locating this area gives E 2975, N −3997, Z 14.1 m, 289.57° and 2,533 px focal length. Its 2.74 px central error grows to 8.2 and 12.8 px on the two extensions.

Fixed positions on neighbouring cells gave 4.3–4.8 px for E 2970–3020, N −4055 to −3993 and Z 12–21 m in the tested set. Shifting the assumed scan centre by 60 px horizontally moves the bearing to 289.2–291.3°. A vertical shift of 60 px allows 2.5–5.3° down. A higher lens and a more westerly site can trade off with little change in error. These are sensitivity tests. The prints share one exposure and the sampled hills are correlated.

[marks.csv](bay-marks.csv) and [extensions.csv](bay-extensions.csv) preserve the readings. [peaks.csv](bay-peaks.csv) and [profile.csv](bay-profile.csv) give interpolated positions on the model skyline at fixed image columns. [candidates.csv](bay-candidates.csv) lists separated first-pass stations. [sensitivity.csv](bay-sensitivity.csv) and [local-fixed.csv](bay-local-fixed.csv) give the checks. The initial [near.json](bay-near.json) and [far.json](bay-far.json) are retained for comparison.
