# O0633 · What stood west of the town hall?

**The older two-storey house can explain the southern tip of the long shadow. It cannot explain its whole length.** The narrower inland stretch fits a lower range at F.110. Between the two, the shadow broadens earlier than the known house would suggest. Leave the join, height and continuity open.

## Reading the dark marks

Measurements use the 1500 × 1229 print of G 6106/D1, origin at the upper left and the [second fifteen-roof fit](mosaic.md). Each pixel spans 3.08 m. The town hall is a check on this fit. Translating the image to put its roof exactly in place would add 1.49 east and subtract 2.49 north. I kept the unshifted grid. Allow one to two pixels for an end and more for a concealed foot.

The [threshold table](august-blobs.csv) follows all pixels connected to each seed, including diagonal contacts, between columns 1036–1064 and rows 234–255. These are **visible lengths and widths of dark areas**. They may include trees, shaded walls or dark roofs. They do not measure the full distance from a wall to the tip of its shadow.

| Patch, grey ≤175 | North end E, N | South end E, N | Length along principal axis | East to west on one image row |
|---|---|---|---:|---|
| North arm | 2649, −3877 | 2649, −3886 | 12 m | Row 236, 2654 to 2645, 9 m |
| Court and turn | 2665, −3886 | 2650, −3901 | 26 m | Row 240, 2669 to 2654, 15 m. Row 243, 2654 to 2644, 9 m |
| Beside the seaward wing | 2658, −3911 | 2654, −3917 | 10 m | Row 247, 2659 to 2656, 3 m |
| Long strip | 2628, −3882 | 2636, −3929 | 51 m | Row 241, 2632 to 2626, 6 m. Row 247, 2638 to 2625, 12 m. Row 251, 2641 to 2628, 12 m |
| Farther west | 2603, −3888 | 2612, −3913 | 29 m | Row 244, 2617 to 2601, 15 m before rounding |

The end columns are means of the northernmost and southernmost rows. Principal lengths include the width of an end pixel. Rows here run slightly south of east. The first three patches coincide with shade expected beside the back arm, along the court and beside the wing of the town hall. The weak streak at the wing disappears at 165. No secure caster for the farther west patch.

## The long strip at F.110

Measure from the [earlier seaward end](../older-houses-1938.md) at E 2652 N −3928, towards E 2633 N −3879. Station is distance inland projected onto this direction. Cross distance is positive on the eastern side. On each row take the darkest pixel in columns 1046–1051 and follow it both ways to the edge of the connected run at 175. [All sixteen cuts](august-strip.csv) use the edges of pixels for widths.

| Rows | Station of first and last midpoints | Median width | Median cross distance |
|---|---|---:|---:|
| 238–244 | 51.5 to 32.1 m | 6.2 m | −8.2 m |
| 245–249 | 29.9 to 17.9 m | 12.3 m | −12.5 m |
| 250–253 | 14.5 to 5.4 m | 10.8 m | −14.3 m |

The whole strip lies at 101° anticlockwise from east. The tentative building runs at 111°. It is the narrow part in rows 239–244 that follows 111°. The two seeds lead to one connected area at 165–185. At 150 the inland part spans 13 m and the southern part 28 m, with a break at rows 243–244. Using the first roof fit changes stations by up to 1.2 m. Registering on the town hall alone changes them by 2.9 m.

**Test of the caster.** At [31° sun height, azimuth 94.5°](shadows.md), sweep each plan edge west and a little north by the height divided by tan 31°. Remove the roof footprint. This simple level-ground test allows no trees, relief, roof displacement or other intervening objects.

- At row 241 the high town hall reaches no farther west than column 1057.8. The observed narrow run is at 1046.5–1048.5. A 4.3 m wall at [H on the earlier photograph](shore.md) gives 1049.1–1051.4. A lower range near F.110 can account for the direction and width. The precise edge of H would still need a shift.
- At row 251 the wing reaches 1051.5. The [older house](../../../../../pipeline/vision/townhall.py) at 8.64 m gives 1048.4–1053.1, against 1047.5–1051.5 observed. Its predicted shadow is 14.4 m. The earlier house is a good candidate here.
- At row 247 the old house does not reach the cut. The wing reaches 1052.9 and H reaches 1052.5. The observed mark reaches 1046.5. A change of height, another structure or trees could contribute. **Do not extend the high house inland based on the broad shade alone.**

## Eleven sites on the same print

[Observed marks and tests](august-houses.csv) give the location, predicted size, white patch if identifiable, and the difference in mean grey between a trial roof and its exposed shadow. The listed map positions are search inputs. Columns beginning with “read” are visual picks. The best contrast point comes from a separate small search. A road edge can score highly. The counts measure how often nearby sites do as well, with the same search at each site.

| Site | Reading for the August sheet | Evidence | Nearby matches or better, of 72 |
|---|---|---|---:|
| F.104 | Likely standing | White core at 1083,200, with a dark western end four pixels away. | 7 |
| F.66 | Likely standing | White near 1087,207, dark at 1083–84. The long edges merge. | 6 |
| F.47 | Standing | Clear bright rectangle near 1120,181 enclosed by darker garden, strong west shadow. | 0 |
| F.36 | Standing | Bright roof at 1176,245, garden and strong west shadow. | 0 |
| F.45 | Possible, unresolved | Small bright patch by the street at 1130,221 with dark pixels to the west. A street edge alone could give this. | 7 |
| F.118 | Leans gone, unresolved | Columns 1053–58, rows 228–33 range only from 205 to 227. The expected shadow spans just 1.3 px. | 46 |
| F.108 | Unresolved | Pale diagonal across dark ground, no closed rim. A dark roof or enclosure could give the same result. | 11 |
| F.113 | Likely standing on the plot | Pale strip behind a strong dark southwest end. Cannot assign the entire 35 m to one building. | 0 |
| West a | Unresolved | The distinct patch at 1026.5,221 is 12 m away. Near the expected site the contrast comes from a long boundary. | 5 |
| West c | Possible, unresolved | Bright run near 1036.5,220 merges with a bend and continues east. | 4 |
| West d | Unresolved | Dark across both expected roof and shade. The width is only 1.5 pixels. | 61 |

**How to repeat the test.** Use each rectangle in [the earlier table](../older-houses-1938.csv), with angle anticlockwise from east. F.113 has only a frontage there. Test the 19 × 10 m [registry](../cadastre-1938.md) block at 2598, −3941, turned 27°, trial height 4.5 m. Weight each pixel by the part covered, using a 16 × 16 subdivision at the nearest whole pixel centre. The fixed score is bilinearly sampled at the predicted centre. Take the highest roof minus shade score within one pixel in each axis of the rounded centre. Repeat that search on a grid at multiples of three pixels from −12 to +12 on both axes, excluding the middle three by three sites. The 72 nearby trials overlap and share local conditions. They are controls for accidental matches, not a probability of survival.

Varying the sun height from 26.5° to 35.4° leaves F.47, F.36 and F.113 ahead of all controls. For F.113 repeat with lengths 19, 24 and 35.4 m and heights 3, 5 and 7 m. Eight trials beat all controls and the shortest, lowest case has two rivals. This makes the site more plausible while leaving the dimensions unresolved. The mosaic date need not be the exposure date of every strip. Nothing here alone settles what stood in April 1938.

**What** — Dark patches at the town hall and survival checks on eleven earlier sites.
**Sources** — O0633, earlier grid readings from O0338 and the eastern air view, registry and town hall geometry.
**Sheets** — Verified, camera, layers and buildings.
**Seen by** — Codex with the search positions and without the builder’s answers.
**Inferred** — Casters, the likely standing roofs and possible loss of F.118.
**Needs** — A sharper vertical frame and a low view of the west wall and yard.
