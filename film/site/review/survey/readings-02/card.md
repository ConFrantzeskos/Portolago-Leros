# I0008 · Houses above the landing

The full 1242 × 800 postcard is the measuring sheet. All pixel pairs start at its upper left. Heights below are above the indicated foot of the building. The photograph gives a good direction but a weak distance.

## What the houses show

**White house, three floors.** The middle of the white face at (1029,375) bears about **64.8°** east of grid north. The ray meets town ground around **E 2458, N −4037**, on the approach to the officers’ club site. The edge of the plaster is a better mark than the ground beneath it. A foot three pixels lower gives about E 2449, N −4041. Freeing the optical centre puts the first mark near E 2478, N −4025. The vicinity of Villa Apostolidi fits within this spread. The picture alone cannot establish the footprint or name.

The bands at y 352 and 333 and the high edge at y 318 rise about **4.4, 8.0 and 10.9 m** above the plaster foot. Allow roughly a metre at each level. The white face, x 995–1063, spans **12.5 m** across the line of sight, about 13–14 m for a modestly oblique front. The narrow return at left is additional. A hidden plinth would add to the heights.

**Three arches.** They are under the front at x 421–475, the right of the two tall inland houses. The turret at (448,284) bears about **44.5°**. With a foot at y 362, the main roof rises **9–10 m**, the intermediate step about **11–12 m** and the turret **13–14 m**. Allow at least 1–2 m. The bearing crosses the Mattantou house behind the ice works. Its mapped ground, however, projects at y 345–349, above even the heads of the arches at y 354. The apparent foot meets the terrain nearer the camera, around E 2361, N −3979 in one fit and E 2381, N −3958 in another. The identity remains open.

**Dark window and shutters.** The large opening at (448,428) lies on nearly the same bearing as the turret. The nearest trees hide the foot. At the depth of the headquarters corner, a foot near y 456 gives **5.1 m** to the front coping at y 399 and **6.2 m** to the high bright edge at y 387. A foot at y 448 gives **4.6 and 5.7 m**. A more distant building would be lower still. The single dark opening at (399,478) belongs to a different, nearer wall. Its top at y 441 would stand 4.2–6.4 m above a foot between y 500 and 550. Neither foot can be fixed from this card.

## Camera and checks

The working camera in [camera.json](card-camera.json) has E **2170.79**, N **−4172.22**, Z **16.94 m** above sea level, azimuth **50.594°**, down **4.167°**, roll **1.406°**, focal length **1617.7 px** and centre **(620.5,399.5)**. The fit assumes square pixels and no lens correction. The decimals allow the projection to be repeated.

- [pixels.md](card-pixels.md) records the first reading. [ties.json](card-ties.json) places the Casa Rossa coping, shutters and porch against the Copernicus ridge. Two crests constrain both axes. The other ridge controls use height alone. The target houses supplied no ties.
- [fit.json](card-fit.json) gives residuals from the shared photogrammetry engine. The fitted coordinates have 5.3 px RMS error. One left corner misses by 21 px horizontally and the only withheld point, an ambiguous far coping, misses by 33.6 px horizontally and 15.4 px vertically (26.1 px RMS per coordinate). Restoring that tie shifts the station about 4 m. The 29 ridge samples in [ridge.csv](card-ridge.csv) have 2.8 px RMS vertical error against the highest projected terrain within 9 px on either side. This checks the shape of the same ridge used for fitting.
- [variants.json](card-variants.json) keeps the full fit, free optical centre, two trial vertical stretches and a one-metre rise. The calculated station is only about 0.9 m above the interpolated town ground. Neither ground nor camera height is secure. Raising the camera 1 m moves the white house about 20 m along its ray. Distance errors of several tens of metres remain plausible.

## Water against the 1924 chart

A separate reader marked [the dark line and the water below it](card-shore-reading.md) before seeing the projection. I took the 38 S marks to sea level with the shared height-plane projection, then measured to the nearest point on the [X0017 shoreline](chart.md). The signed distance is positive seaward, to the right of the traced line. The [comparison table](card-edge.csv) gives each grid point and its nearest chart point in metres.

| Water mark | East | North | Seaward of chart, m |
|---|---:|---:|---:|
| S01 · just clear of wall | 2290 | −4069 | −10.0 |
| S16 | 2335 | −4069 | +11.8 |
| S21 | 2350 | −4068 | +11.5 |
| S38 · last clear part | 2441 | −4072 | +11.5 |

The median offset falls from +9.0 to +5.4 m if the centre of the dark band is read as the contact. The largest absolute S offset is 12.99 m. One withheld chart point already missed by 13.10 m. The marks share the same camera and chart registration. **The two sources cannot establish a shift of the coast here.**

The projecting wall runs from −4.4 m at M01 to −9.2 m at M08. The lower feature passes from −3.5 m at H03 to +13.4 m at H04. Its status as a fixed landing remains uncertain. These marks do not extend the S series.

The pick columns vary each endpoint through its stated horizontal and vertical margins. Camera columns compare the working fit with the five variants. Level columns move the assumed water ±0.25 m. These are separate sensitivity checks. I tested the sign on both sides of the line and projected each intersection back to the mark within 0.002 px. The chart error is additional.

**What** — Postcard camera, three buildings and the waterline.
**Sources** — I0008 and G0036 reproduce one postcard. X0017 is an independent chart. The ridge and Casa Rossa supply camera controls.
**Sheets** — Verified, camera, land and layers. Original full postcard with border.
**Seen by** — Separate readers for the camera and the water marks. Codex compared them with the earlier chart reading.
**Inferred** — Feet, heights, building identities and water contact. The date of construction is unresolved.
**Needs** — A fixed water mark, a side view of the arched front and an independent distance to the white house.

## After opening the other reading

The [first survey](../card-1920s.md) put the camera at E 2170.7, N −4170.9, Z 17.0. The two eyes differ by 1.3 m horizontally and 0.06 m vertically. Both use the ridge and Casa Rossa. Some of the Casa Rossa dimensions came from this card, so that agreement is partly circular.

- **White house.** If I hold the [seaward point on the navy plan](triangle.md) at E 2477.1, N −4036.1, the range becomes 335 m. The three heights from the visible foot at y 375 become 4.62, 8.44 and 11.44 m. Across the line of sight the face alone spans 13.25 m at that distance. Including the return and the outermost upper mark, x 981–1066, gives 16.59 m, close to the first reading of 17.5. The two widths measure different extents. The angle across a return cannot fix a front wall length.
- **Arches.** At the Mattantou centre the range is 340 m. Relative to row 362 the three levels become 11.29, 13.79 and 16.29 m. The first of these agrees with the earlier 11.5 m. The centre projects to x 452, very close to the turret, yet the entire base projects to rows 345–349. Even raising the eye a metre only gets to 350–354. The apparent foot is at 362 ± 3. The match in width and bearing needs an explanation for the vertical difference.
- **Shutters.** At E 2272.34, N −4069.91 the centre of the later quarters projects to (455,456). From row 456 to the two upper marks the heights are 5.09 and 6.16 m. This agrees with the shorter building seen on the card. Do not use this picture to support 9.70 m in 1935. Whether the earlier house was altered or replaced is open.

These conditional spans use the difference of the two horizontal unit directions times the common range. The level differences use the change in vertical rise per horizontal metre at that range. A ground level cannot be obtained by multiplying the apparent width.
