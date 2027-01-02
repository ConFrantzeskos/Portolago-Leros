# Where the walls meet the ground · 2 January 2027

**No complete diagonal pair in the 29 buildings.** Five visible contacts remain on four buildings. Only Via Querini supplies two on one wall. Seven other buildings give uncertain candidates alone. Eighteen have no usable contact, including two I misidentified. I recommend no move on this evidence alone.

[51 marks and gaps](places.csv) · [Decision by building](places-review.csv) · [Original image coordinates](places-pixels.csv) · [Earlier readings checked by Cloud](prior-cloud.csv) · [The 2021 ground and roof test](grid-check.md)

## Five points for the builder to identify

| Row | Building | Physical feature | Limit of the reading |
|---:|---|---|---|
| 5 | Mercato | Eastern support of the short three-bay arcade on the sea side, in the photograph attributed to 1940 | Palm beside the base. A support under an arcade is inset from the outer roof. |
| 14–15 | Via Querini | Two ends of the short south-facing return of the **inland** range nearest the cinema, 1940 | The lower wall continues past the second corner. Do not extend this short stretch around the curve. |
| 17 | Casa del Balilla | South end of the low solid wing facing the camera, 1940 | Distinguish the solid wing from the open portico. The hall has gone. |
| 32 | Barracks | Western angle of the quay front at the base of the dark flank, 2021 | The line of windows stops above the reading. There is little separation between the lowest masonry and the yard. |

**Direct** means the reader could follow a visible face down to a change of surface at a corner. I inspected the original six at four times the source pixels. One belonged to another building. A change of tone cannot prove continuity from 1938. Row 32 in particular could be a later pavement or plinth. The builder must check each identity and the survival of that part before using it. The two readers of one print still have one print.

The two Mercato ends in 2021 are tentative. After conversion they lie 1.19 and 1.35 m from the old picks. The old endpoints and the newer ones use different views of the arcade. This agreement is too weak to establish which face the maker measured.

## Corrections after the comparison

The [builder flagged two mismatches](https://github.com/ConFrantzeskos/Portolago-Leros/issues/1#issuecomment-8300885154). I projected the outlines back onto the 2021 image and confirmed both. The [pixel sheet](places-pixels.csv) keeps my initial labels. Rows here count the header as line 1 in [places.csv](places.csv).

- **Regina, 45–46.** I followed the long range by the road, 1.49 and 3.46 m from the outline of regina-long. The main range runs beside the sports court. Neither point counts for Regina. No transfer of credit to the long range.
- **Gonia 26, 35–36.** Both marks fall on the pale frontage southwest of the officers’ quarters, towards Casa Rossa. They miss the intended outline by 7.98 and 26.99 m. The strip may be an apron. Row 37 is a separate Casa Rossa locator.
- **Iceworks east, 39, and hospital north, 42.** The edges were uncertain before comparison. The apron at one and the merge of road and paving at the other prevent a secure identification. Keep both excluded regardless of the offsets of 4.63 and 3.88 m.

The [review](places-review.csv) records five direct contacts, 20 candidates, 22 locators and four rejections. A gap means this search found no direct contact. It says nothing about the strength of a separate roof solution.

## What the other marks mean

- **Candidate** rows preserve tentative contacts for comparison only. These include the hospital ends, the sides of the cinema arcade, a projecting strip on the short end of Customs, the altered iceworks and two possible villas at the edge of the old print. They do not establish agreement or contribute automatic weight to a fit.
- **Hidden** rows have a locator in the image and deliberately empty ground coordinates. The hospital shelter runs into the hillside. The trees and overhanging roofs in the naval yard conceal most of the junctions with the ground. At the warehouse I reused the earlier [failed gable mark](../feet21.md). The church locator is tentative even as an identification. No credit attaches to these marks.
- The worker block order follows X0002, PDF p. 42, fig. 46. The five types on the bend distinguish the two on the straight road, two on the curve and the last by the sea. Worker 12 was excluded. The officers' houses follow sheet 28. The numbering on sheet 29 uses the three upper plots, the angled eastern plot and the lower right one. Palazzina 09 was excluded.
- The 1940 frame looks west across the commercial centre. It cannot recover the naval yard behind the far edge. [O0633](../readings-02/mosaic.md) shows the hospital court and yard as bright masses, the houses as small streaks. At 3.06 m per pixel it provides no secure wall feet in the missing areas. A dark line beside a light roof could be shadow. No roof centre or eave is substituted.

## How the points were reduced

Coordinates use the top left pixel edge, right and down, centres at halves. Doubt is in metres, rounded outwards. It is a working reading allowance conditional on a correct identification. Unknown construction changes and absolute satellite location are outside it.

1. The 47 zoom-18 Wayback 12457 tiles are [X0341–X0357 and X0362–X0391](../../../../../research/catalogue/codex.csv). X0358 covers the area, WorldView-3 on 2 July 2021. Every tile matched the public release in bytes. Convert the tile and the local pixels by the [grid method](grid-check.md#how-to-repeat), adding the recorded shift (+0.36, +1.84) m just once. Use 1.38 m plus 0.48 m per pixel of radial reading doubt. No roof lean correction.
2. For the [1940 print](../../../archive/aerial.jpg), 1610 × 1064, use [the fixed camera](../../../../../pipeline/vision/canon/frame.toml) and [ray_to_z](../../../../../pipeline/engine/photogrammetry.py). Start at 1.20 m. Substitute [natural ground](../../../../../pipeline/vision/canon.py) at the hit eight times, adding 0.64 m for a street face and nothing for a villa garden. Round to the recorded trial height then read the ray. This trial uses neither the building's floor nor a model wall.
3. Vary the height by ±1.50 m, and each pixel axis by ±doubt_px. Take the largest horizontal displacement over the eight combinations, plus 3.69 m for the camera check. These deliberately broad screens cover a plausible change of surface. They give no new ground measurements. The raw image marks remain available for reduction on an independently established pavement.

I returned the printed millimetre coordinates to their images. The largest discrepancy was 0.0012 pixel for the 15 satellite positions and 0.0061 pixel for the 14 aerial positions, rounded upwards. Moving each point 3 m east failed the same check every time. This tests conversion and copying alone.

## Prior knowledge and order

The northern reader had seen 1934 plan corners and parts of the frame checks. The central reader had worked on the kerbs and Customs and seen a discarded cinema example. I had used the west yard plans, the earlier worker and Mattantou searches, the hospital and commander's eaves, warehouse trials, and project ground and street sections. I also knew the earlier position of the market court. See [what the previous rows can support](prior-cloud.csv). Treat these as fresh image picks by readers familiar with the town. Where an earlier number could identify the same corner, withhold blind credit.

I used topography and the building type key to identify groups. I froze all three sets before consulting the current building placements. The following SHA-256 values identify the unconverted returns. Drop the first two columns of [the pixel sheet](places-pixels.csv), preserve its header and use LF line endings within each set.

| Set | First and last rows | SHA-256 |
|---|---|---|
| centre | 2–18 | `e7b40af051631af71b91af68812942606a100e8fe8390c8c99e2a2c5a71559d9` |
| north | 19–31 | `7ad2dd1541f4801664ab78a452701147ecf2c69f994e1cee2bd508bc507376cb` |
| west | 32–52 | `f2c9861223fdc2dbb4aa496de562e7a037b068dce2cb0f9d446567775649f90a` |
