# From the pavement to the door

Here “floor” means the finished **ground floor**. [55 observations for 36 buildings](floors.csv) separate doors, drawings and photographs. Each line points back to the [register](prior-cloud.csv) by physical line number. References there are relative to `survey/`. A commit prefix points to the same directory on Antigravity's branch. Spaces separate references and a slash between readers separates their proposed credits. The side of a step, the paving at a gate and the level of a room are three different readings.

A blank means unknown. All levels are metres above the line named in `datum`. `rise` is floor less pavement where both are known. A span marked px is on the image only. `step_year` is blank throughout. Neither the date of a proposal nor the first surviving photograph dates an individual step. Brackets preserve uncertain digits. A stop on one of these grounds is a limit on the evidence held, without a new measurement request.

## What the second source can establish

| Floors | Independent support for the difference to the local walk | Decision |
|---|---|---|
| Market, town hall | **One source each.** The two written differences at the market are on the same plan. The town hall section actually names the pavement. | Use the signs on lines 2–3 and the shop dimension on 36 for the design. No photograph here measures the difference as built. |
| Church, Regina, cinema | A period view shows a flight at each. Only the church also has a legible exterior zero to floor dimension. | Preserve visible edges as an independent check on form. No second metric rise. |
| Customs, school | **One source per stated endpoint.** The ground lines are on drawings. | Check the west front and nursery separately. The loading platform and the hall are different places. |
| Villas 01–04 | **One site sheet.** For 02, 03 and 04 a second design sheet gives the local plinth. | The section cannot supply a missing spot on the street. Keep the two entrances of 02 apart. |
| Flats 05–10 | **One site sheet.** A rear elevation survives for type 3. | No signed rise to a front door. Keep 08 rear and 09 floor deferred. |
| Workers 11–15 | **One drawing per type.** One section serves both 13 and 14, another both 12 and 15. | Retain the lower 15 cm separately at 12 and 15. The type assignment comes from the project. Neither gate has a spot here. |
| Club, hotel, Via Querini, Balilla, hospital | No complete measured pavement and sill pair. | At the club the first two rises are legible in pixels. At the hotel the shadow starts before the lobby. Neither one shop nor a hospital side door can stand for the whole front. |
| Barracks, warehouse 25, Gonià 26, Casa Rossa 27, iceworks 28, Mattantou 29, shelter, two Regina ranges | No reliable rise recovered. | Leave blank. A terrain cell, a roof, a neighbouring yard or an unbuilt design supplies no threshold. |

This is a count of evidence for each **difference**. It says nothing about the number of sources for the position of a house. Older tests against the same model are excluded for the [reason given in the original report](../grade-29.md#L34).

## Where an average fails

**Villa B.** The written floor is 4.70. The [two circles below the steps](../codex-methods/ink.csv#L24-L25) give 4.00 and 3.60. The two differences are 0.70 and 1.10. Even the best common difference, 0.90, misses each by 0.20 m. That exceeds the 0.15 m allowance before any reading error. This tests the use of one approach height. The positions are outside the steps. Neither fixes the public pavement. The blind [0.60 in the section](../../evidence/villas-blind-sums-antigravity.md#L32) starts at another line.

**Flat 06.** On the [same reproduction](../flats-29-codex.md#L9-L19) take the street at 4.89 at x556 and 4.49 at x854, with the inner paths at x649 and x760. A straight fall puts the pavement at 4.77 and 4.62. Against 5.19, the rises are about 0.42 and 0.57 m. Keep at least the original 5 cm interpolation allowance plus any error in the floor reading. Gate positions are approximate. The model of a straight slope is untested. Neither rise gives the number of steps.

**Three differences on sheet 28.** I matched the 23 spots in [the agreed ground work](incis-spots.csv#L2-L24) to the nearest [earlier marks](../codex-methods/ink.csv) on the same 952 × 748 reproduction. Each has one match within two pixels on each axis. Three differ in transcription. The two files were recorded together in 1f30b6f. They share the drawing and count as one desk.

| Pixel | Spots line and value | Ink line and value | Action |
|---|---|---|---|
| 246,412 | 2 · 4.10 | 17 · 4.40 | Drain crosses the figure. Use neither for the B stair. |
| 908,214 | 7 · 2.48 | 31 · 2.1[5] or 2.18 | Preserve up to 0.33 m disagreement at this strip. |
| 326–327,278 | 9 · 2.64 | 19 · 2.44 | Rear of B. Keep the 0.20 m difference away from its front approach. |

All three spreads fit within the existing 0.79 m concession for ground in town. Nothing here moves the surface or reduces that limit. A discrepancy at a street or garden point cannot be carried into a 0.15 m floor check as though the point were exact.

## Counting what reaches the door

Coordinates are native from the top left. For each column I took the median grey value across five neighbouring pixels in each row. I then read successive dark minima at the cinema and light maxima at Regina. A mark has to continue along the tread. An isolated change of tone is inadequate.

| Photograph | x | Rows from top to bottom | What survives the change of column |
|---|---:|---|---|
| [Cinema](../../../archive/square.jpg) | 628 | 365, 369, 374, 379 | Four dark bands |
| Same print | 670 | 363, 367, 371, 376, 380 | One extra band at the top, between the piers |
| Same print | 690 | 363, 368, 372, 376, 381 | Same extra band |
| [Regina](../../../archive/regina-card.jpg) | 605 | 433, 437, 441, 446 | Four light edges. The paving brightens again below. |
| Same print | 625 | 432, 436, 441, 445 | The lower edge fades as the street climbs. |
| [Church](../../../archive/church-1939.jpg) | 678–716 | about 1724, 1738, 1751, 1765 | Four pale returns traced by eye along the right side. There is a separate lip near y1713. |

At the cinema [the earlier four-step reading](../../evidence/whole-29-antigravity.md#L67) can coexist with a fifth edge inside the piers. At the church 0.90 m divided by five gives 18 cm. If a 15 cm platform precedes the five, the answer becomes 15 cm. Neither division establishes the platform. A sloping sightline includes tread depth in the apparent rise, so a scale taken at one pier cannot convert these intervals into heights.

**Credit.** Use [Codex's original lines 2–5](../codex-methods/ink.csv#L2-L5) and [63–68](../codex-methods/ink.csv#L63-L68) in addition to E54. Only the two clear interior readings at 01 and 02 are recommended as unqualified transcriptions. The others retain their uncertainty. The last mark at 10 has no usable digits. I knew earlier model tests and the builder's examples. The profile comparisons and calculations here are checks, with no new blind reader claimed.
