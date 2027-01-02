# Before taking the field sheet to Lakki

**Update · 2 January, after K50 and K51.** The [current sheet](../points-in-lakki.csv) has 100 unique identifiers. S03 is retired and has no measurement. Use 48 for the adjustment and reserve 51 as checks, comprising 36 corners and 15 checks across lines. None of the previous 98 identifiers or locations changed when the two kerb sections were added. The maximum round-trip difference for the printed coordinates is still 0.116 m.

At K50 record every change from the customs wall to the carriageway. At K51 start at the foot of the lower step on the Mercato's southeast turn and record both lips of the gutter. Give each observed edge its own numbered reading under that check, in order from the building to the road. Keep one photograph showing the whole section with a staff. A series of readings across one kerb remains a single check. [What the two photographs leave uncertain](kerb-edges.md).

## Review of the first list

**Retire S03 as a historical control. Keep its number.** It is the outer corner of the cinema's lost portico. The other high priority is a few more checks at the northern and south-western limits of town.

This review refers to [the 95 locations issued at 6587e664](https://github.com/ConFrantzeskos/Portolago-Leros/blob/6587e664/film/site/review/survey/points-in-lakki.csv). No field coordinate has been observed. Keep any revised list under its own date so a photograph labelled in the field will always lead back to the correct mark.

## At the cinema

[The original drawing in the build](../../../../../pipeline/vision/cinema.py#L83) puts the outer faces of the side portico 11.61 m towards the hotel from the axis and 7.62 m back from the foremost point of the drum. Using the [measured axes](../../../../../pipeline/vision/survey.py#L44), the corner is (−7.88 + 11.61, 29.62 − 7.62) = (3.73, 22.00). Transforming that corner to the grid gives **2749.628, −3918.841**. It rounds to S03 exactly. The [arcade](../../../../../pipeline/vision/cinema.py#L674) was destroyed. Photograph the site if useful, but keep new work there out of the historical fit.

**Keep K04 for inspection.** Its local point is (−15.5, −11.3), on the street side at the back. [The restoration record](../../../../../research/dossiers/22-what-was-lost-and-what-was-saved.md#L8) puts the 35 cm shift inside the stage. It does not establish displacement of the outside corner. Photograph the joint at the foot and verify the fabric there. **S42** may give a good level for today's entrance. The foyer floor was raised 25 cm. Do not apply a blanket 25 cm correction to the threshold without a section tying the two together.

## Spread

The 46 checks span 724.8 × 533.3 m. Their convex hull covers 32.82 hectares within the 39.48 hectares spanned by the full list. Each of the other 49 marks is within 79 m of a check. That is a useful first visit. The checks are concentrated towards the houses in the north-east.

| Checks divided at E2577.5, N−3905.25 | West | East |
|---|---:|---:|
| North | 4 | 23 |
| South | 13 | 6 |

**Add three checks before observations start.** Put one at a sound northern corner of the hospital, one at Regina's far north end and one on the far naval quay. These cover the gaps near S10, S16 and S32, respectively 65, 68 and 70 m beyond the check boundary. If the day is too short for more stops, reserve those three for testing only and remove them from the fit before measuring. Keep a dated record of the change. S47 and S48 are outside the boundary too, at the same two buildings.

## What to record

- K01–K34 are fixed corners. Only four spare corners remain if thirty are needed. K35–K46 give the distance across a kerb or wall when the observer can choose any point along it. Keep that error separate from the error at an identifiable corner in both directions.
- All 28 corner observations intended for adjustment share a building with a check. To test a whole building, also omit that building's other observations. Report separately how much the held corner misses when the opposite end was used in the calculation.
- If a point has gone, record it as gone. Give a substitute a separate identifier and photograph it. Choose replacement marks before seeing errors. At K01 and S01 identify the actual outer wall from the photograph. The market footprint used to generate the locations is [a simplified outline](../../../../../pipeline/vision/canon/places.toml#L27). Do not take the lowest step or the glass line of an infilled shop for the old corner.
- Record the wall foot, threshold and street as separate heights, with a named benchmark. All ten threshold locations are in the adjustment group. Reserve independent level checks if reporting floor accuracy.
- The 95 identifiers are distinct. The largest distance between the printed grid coordinates and the printed latitude and longitude converted through the project grid is 0.116 m. Use the numbers for finding the place. Keep the original instrument observations at full precision.
