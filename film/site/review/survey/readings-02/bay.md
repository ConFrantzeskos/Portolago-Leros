# The old waterfront seen from the east

**O0640 is a sharper, narrower print of the Lakki photograph on page 42 of X0003.** The two small boats share the same position, even though a different part of the sea is visible. The hills in the wider print separate two camera positions nearly a kilometre apart. The shore then provides a check on the camera.

## One exposure

The [tight print](https://lerosisland.gr/wp-content/uploads/2017/05/964688_672776876072974_1106325774_o.jpg) measures 1500 × 1037. [O0621](https://lerosisland.gr/wp-content/uploads/2017/05/10344193_463010797178649_4823486745565507733_o.jpg) measures 1500 × 844. Whole-image difference hashes differ by 25 bits. A simple duplicate search missed the match. Matching local details instead gave 683 accepted pairs above row 535 with a radial RMS error of 0.95 px. The [wider book reproduction](https://www.hippocratesfoundationlibrary.gr/files/books/selides_apo_ti_neoteri_istoria_tis_lerou.pdf#page=42), G0120, gives 515 accepted matches at 0.62 px on a 980 × 759 page.

In each case I used SIFT features at contrast threshold 0.02, the closest descriptor less than 0.76 times the distance to the second, then a robust affine fit at 3 px. O0640 to O0621, measured right and down from the upper left pixel centre of each original, gives

```
u′ = 0.653109 u − 0.010324 v + 283.068
v′ = 0.009516 u + 0.655754 v +  63.845
```

Repeating with only features above row 400 leaves 385 pairs on O0621 and keeps both boats and the jetty out of the fit. The boats at (92,525) and (181,506) then project to (337.5,408.8) and (395.8,397.2), against readings near (337,410) and (394,397). The jetty end at (624,546) falls at (684,428), within two pixels. The crossing braces and the foreground wall recur too. [Earlier comparison of the wider copies](../../evidence/photographers-05-antigravity.md).

## Hills alone

The [search across the island](bay-hills.md) started with 53 marks and 11,860 stations. A further 27 marks on the wider print ruled out the first two fits. The [working camera](bay-camera.json) stands at **E 2986, N −4028, Z 17.3 m**, bearing **290.33°** clockwise from north, down 3.88°, roll −0.19°, focal length 2490 px, centre (749.5,518). The vertical RMS over 80 skyline picks is 4.21 pixels. The lens height assumes 2 m above the Copernicus surface. The town ground uses a different surface at this point. The nearest competing sites and lens heights are in the [trial table](bay-sensitivity.csv).

[The 122 image marks](bay-features.csv) were made by a separate reader. Neither buildings nor the water entered the skyline search. At sea level, the [25 shoreline checks](bay-shore.csv) have a median absolute difference of 6.49 m from the [1924 chart trace](chart.md). The first five lie a median 25 m inland. At the far left the miss reaches 34 m. Excluded from the summary are the possible boat S09–10, the projecting corner S16, the arcade and the jetty. Positive means seaward.

## Houses and landing

| Feature | Project metres E, N | What was measured |
|---|---|---|
| Arcaded house | 2586, −3952 to 2607, −3941 | Water below the outer supports, A15 and A16. Midpoint 2597, −3946. |
| Left lantern | 2412, −3927 | Roof cap near (295,355), crossed with I0008 (448,284). Z 15.9 m. |
| Right lantern | 2382, −3909 | Roof cap near (344,357), crossed with the weaker step on I0008 near (285,289). Z 14.7 m. |
| Villa under the tiled roof | About 2782, −3929 | V12 at (986,506) where the wall disappears, assuming a height of 3 m above water there. |
| Jetty tip | 2790, −3966 | Pile foot at (624,559). The deck at row 546 stands about 1.08 m above it. |
| Inner end of braced jetty | 2801, −3948 | J06 at (882,549), assuming the same deck level. Length 21.5 m. |
| White platform beyond | 2810, −3943 | J09 at (994,556) under the same assumption. A separate edge. |

Use the shared height-plane projection for the water and deck and the shared two-view triangulation for the lanterns. Extra digits in the [position trials](bay-trials.csv) allow comparison of the fits. Cases follow the first twenty rows in the [skyline table](bay-sensitivity.csv). Cases centre-15 to centre-19 count those rows from zero.

**Arcade.** Five narrow openings and a broader one reflect in the water. The two selected ends span about 24 m, near [chart house 33](../chart-1924.csv) and the site of [F.113](../older-houses-1938.csv). The row and column allowances move the individual ends by 12–15 m. The midpoint is a better search position than either end is a wall line.

**Lanterns.** [Both possible pairings](bay-lanterns.csv) use the [opposite view](card.md). The proposed pairing gives 1.65 and 4.35 px reprojection RMS. Swapping gives 5.36 and 0.66 px, E 2374 N −3920 and E 2421 N −3917. Reprojection alone leaves the choice open. The proposed left cap lands near the mapped Mattantou house, while its other assignment puts it about 37 m west. After sending the numbers I checked the [builder’s comparison](../old-front.md). The right cap lies near the house by the round basin. This strengthens the pairing. Both feet are concealed. The disagreement between the apparent foot on I0008 and the ground at Mattantou still matters for height.

**Villa.** Allowing the visible wall to disappear at +1 to +4 m gives E 2753 to 2796, N −3916 to −3936 along a single line. The two ends of these ranges move together. Chart house 28 is a candidate. The line is too loose to choose a wall. The white foreground shelter and the villa have separate roof lines.

**Limits.** Omitting either crest or every third skyline mark in turn moves the estimated positions up to 12 m. Raising the lens allowance to 5 m above the surface shifts the arcade about 20 m. The extreme 15 m trial shifts it 75 m. Moving the optical centre by 60 px can move the jetty by 14 m. Pick, control and model errors are separate. Agreement of two readers on one print is a check on method.

## When

Open arches meet the water, a trestle landing projects beside a shelter, and the rough beach runs against low buildings and a curved white wall. There is no continuous coastal road. X0183 p. 263 describes that condition in 1932. Page 267 puts the first road and quay works in 1934. O0338 shows the later continuous strip. The print probably predates work on this frontage, around 1934 or earlier. The 1924 chart already has narrow projections along the shore. A jetty alone gives no secure year. The wider copies carry a 1912 attribution. No detail here independently establishes 1912 or 1913.

**What** — Identify the exposure, place the view by its hills and check the buildings and shore.
**Sources** — O0640, O0621, G0120 in X0003, I0008, X0017 fig. 3, O0338, X0183 pp. 263 and 267.
**Sheets** — Verified, camera, land and layers.
**Seen by** — Independent readers of skyline, pixels and date. Codex checked the common exposure, projected the shore and triangulated the lanterns before seeing the builder’s figures.
**Inferred** — Pairing of towers, hidden feet, level landing and approximate period.
**Needs** — An independently dated print and a view of the villa and lantern houses at ground level.
