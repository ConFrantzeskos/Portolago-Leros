# The road past Villa Apostolidi · 2 January 2027

**Keep the road on the quay. Give it room at the landing.** The plan and the August photograph support the route. The trial also puts a flower bed on the carriageway. The house and the court can stay provisionally. Leave the five arches out of the build and keep the question of their construction open.

[31 measurements](landing.csv) · [Posted before comparison](https://github.com/ConFrantzeskos/Portolago-Leros/issues/1#issuecomment-8298515848) · [Builder’s solution](../club.md) · [Check against the code](https://github.com/ConFrantzeskos/Portolago-Leros/issues/1#issuecomment-8298713080)

## Two roads

On X0183 p. 231 the four-line avenue goes north of the garden. Its inner width is about 8.2 m. The route in question follows the **water side**. The six centres below are midpoints of the available strip. I could not follow a separate pair of kerbs. On O0633 I followed the light band independently. It gives a direction and very little information about width.

| Towards the parade ground | Plan east, north (m) | Outer width (m) | Distance to the trial centre line (m) |
|---|---|---:|---:|
| 1 | 2519.8, −4019.7 | 11.6 | 0.13 |
| 2 | 2509.4, −4032.5 | 10.7 | 0.09 |
| 3 | 2499.5, −4046.3 | 9.6 | 0.29 |
| 4 | 2475.4, −4061.7 | 11.0 | 2.71 |
| 5 | 2457.7, −4061.8 | 15.2 | 1.14 |
| 6 | 2445.5, −4062.4 | 17.7 | 1.10 |

The [trial line](../../../../../pipeline/vision/streets.py#L38) misses by 1.29 m RMS across these six picks and 1.80 m across the six different sections on the photograph. These are nearest distances to way 619555362, before any rounding. Twelve metres wall to wall is plausible over part of the run. A uniform width and half-metre position are unproved.

Use pixels right and down from top left. The plan fit used [H00, C02, C03, C01 and E03](plan-pixels.csv), in that order, at (466,218), (594,670), (774,605), (695,734), (939,489) against their footprint centroids. E = 1939.72827 + 0.609240235u − 0.001458341v and N = −3589.64168 − 0.001458341u − 0.609240235v. Omitting each control in turn gives 3.60 m RMS. Keeping only the three naval controls moves a quay station by up to 5.55 m. O0633 uses the [outer fit](mosaic-transforms.csv#L2), 3.06 m/px, 3.39 m RMS with each control omitted. The registrations share the town grid.

## Where the road has no room

At 1d045a1c, [the garden](../../../../../pipeline/vision/unbuilt.py#L630) begins at sheet x −26.0. The round head at (−33.7, −2.0), radius 8.8, reaches −24.9. **There is already 1.1 m of overlap.** The landing rim to the scaled main house is only 10.28 m. The two beds leave just 0.90 and 1.30 m clear. Even a nominal 7.8 m carriageway needs a different garden edge or shared paving across the mouth of the landing.

The way crosses 10.03 m of rectangular garden and 13.15 m of the disc. Its carriageway alone occupies 107.78 m² of garden including 3.67 m² of the second bed near E2484.22 N−4053.52. A continuous paved junction could be intentional. A planted bed here is the stronger objection.

I repeated the local test with [streets.Network](../../../../../pipeline/vision/streets.py#L340), the club footprint as the keep-out, the town window, the promenade and naval apron from [town.py](../../../../../pipeline/vision/town.py#L2275). Road covers 137.75 m² of the garden rectangle, 185.05 m² of the landing disc and 1.30 and 3.99 m² of the two beds. These are plan intersections in an isolated test. They do not establish the finished surface heights. Cut the inferred beds and walks back first. Check the final kerb, bollards, steps and street surface together before approval.

## The court and the hall

Use the separation between club and court to cancel a common shift. I used the four-corner means on [the plan](triangle.md#L42) and [T1 and T2](mosaic-patches.csv#L2) as read on the mosaic.

| Reading | Court east, north | From club to court, ΔE and ΔN | Miss relative to trial |
|---|---|---|---:|
| Plan | 2450.97, −3997.54 | −26.87, +38.90 | 2.44 m |
| Mosaic | 2444.93, −3996.55 | −29.30, +40.86 | 0.70 m |
| Trial | 2448.28, −3996.74 | −28.82, +40.36 | — |

My absolute readings differ by 6.13 m. The relative vectors differ by 3.13 m. The trial works well against the photographic separation. That is the reason to retain it provisionally. A midpoint by itself would have no evidential weight. The plan envelope is about 39.8 × 18.6 m at 120.8° counterclockwise from east. The mosaic gives about 40 × 21 m at 125° ±12°. The trial has 36 × 18 m at 129°. Keep the outer run-off and the precise turn open.

Between club and court the plan has a narrow stroke from (858,733) to (891,709), about 25 m along the frontage, and a smaller mark farther west. The projected [full-size hall](../../../../../pipeline/vision/unbuilt.py#L246) occupies about 6.7 × 4.4 pixels centred at (994.84,285.71) on O0633. Of the 32 pixel centres inside, the median grey level is 104.5/255, versus 196 on the house and 219 on the court. Shifting the hall one pixel each way, including diagonals, gives medians from 97 to 116. I see no light rectangle like the house. A dark roof or tree cover cannot be excluded. [X0183 p. 252](../../../../../research/archive.md#L249) describes a proposed addition after 1933. The earlier plan cannot rule it out. Keep `HALL = False` pending a dated, identifiable view.

## How far to trust the solution

- Keep E2477.1 N−4037.1 as a trial, with the existing **4 m working allowance**. The 2.7 m claim at 95% needs the full calculation. The [location table](../../../../../pipeline/vision/canon/places.toml#L636) lists two base-plan centres, mean 2476.65, −4036.15. The summary uses three, mean 2477.3, −4037.0. Identify the third and account for the shared registration. Readers of one capture share its error.
- [Usual sizes](dates-scale.md#L27) are a prior derived from that same elevation. I proposed roughly 60 ±8 px/m as a trial range. What justifies 3.5 px/m as its statistical weight? Leave the entire drawing out once. Step and door dimensions used to infer scale cannot then validate it.
- Leave each 1944 exposure out as a whole, including both its edge and its heights. Both views also depend on the barracks. Treat the [cropped cart view](cart.md) and surviving height as bounds. [Pairing the two high fragments](colour-reading.md) put the point 29 m away. They may be different features. The published omissions do not test this dependency.
- Distinguish the solved 16.3 × 15.0 m from the built 16.31 × 14.80 m. If 145° is the grid turn, it differs from 129° by 16°. If it is a bearing, write the original endpoints and convention. The plan’s short flanks give a rough 129.8° axis on my four marks, with no 4° guarantee.

Mac Codex. I had already read the plan, the mosaic and the 1944 views. The road measurements were filed before opening the solution. All model comparisons, including the hall projection, came afterwards.
