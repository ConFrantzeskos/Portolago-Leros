# O0410 · two ruins beyond the sailors’ barracks

**What** — The pale ruin’s two horizontal lines fall about **8.9 and 5.1 m above the barracks yard** if the rubble at (426,239) is at yard level and at the wall. The darker ruin’s foot is hidden. Its two strongest candidate levels differ by **1.40 m per 100 m of horizontal range**.

**Sources** — O0410, colour view captioned 1944, 1496 × 1123 px. Only the front of the sailors’ barracks supplied the camera marks. Its model gives the window centres, including the 1.10 m setback, the 6.66° turn and yard elevation 1.10 m. The ruins, shore and distant skyline supplied no controls.

**Sheets** — Pixels start at the upper left. [ties.json](colour-ties.json) gives the 45 front marks, [camera.json](colour-camera.json) the solution and [fit.json](colour-fit.json) the residuals. [rays.csv](colour-rays.csv) lists the ruin marks. [tests.csv](colour-tests.csv) keeps the results of each change to the fit together.

**Seen by** — One independent reader. The marks are *found*. Withheld features on this slide check the projection only.

## Camera

I took the middle of each dark opening between sill and arch, with the corresponding midpoint on the outside face. I fitted 28 window centres to a pinhole camera with square pixels, no distortion and the centre at (747.5,470.5), above the caption. The lens is at E 2224.73, N −4172.94, elevation 9.03 m, or **7.93 m above the yard**. Its azimuth is 61.31°, depression 7.94°, roll −1.91° and focal length 2234 px.

The root mean square residual per coordinate is 1.08 px on the fit, 1.02 px on 11 withheld windows and 2.12 px on all 17 withheld marks. The largest miss is the blurred western crown at (15,59), predicted 9.2 px to the right and 2.7 px lower. Omitting either western wing window moves the lens 4.6–4.8 m in plan.

## Rays to the ruins

Bearings run clockwise from grid north. For horizontal range D in metres, add the last column times D/100 to **7.93 m** for height above the yard.

| Mark | Pixel | Bearing | Rise per 100 m |
|---|---|---:|---:|
| Pale upper line | 426, 160.5 | 53.46° | +0.389 m |
| Pale horizontal break | 426, 194.5 | 53.42° | −1.091 m |
| Dark high fragment at left | 724, 128 | 61.00° | +1.381 m |
| Dark upper edge | 764, 136 | 62.01° | +0.973 m |
| Dark horizontal break, faint | 764, 168 | 61.98° | −0.430 m |
| High light at right, unassigned | 817, 104 | 63.37° | +2.292 m |

The pale front spans 52.5°–54.4°, with a broken return to 55.7°. The dark mass spans about 60.6°–63.2°. The lower break is clearest where the light face meets the dark one around (805,168). On the darker face another change at y ≈ 176 would lower the estimate by 0.35 m per 100 m. The light patches step up through (758,124), (792,114) and (817,104). The last meets the strip near y 135 above the light face, but no continuous edge ties those patches to the dark ruin.

**Inferred** — A foot at (426,239) implies 261 m range. Moving it 5 px up or down gives 244–282 m and heights of 8.88–9.02 and 4.86–5.27 m. For illustration only, the dark lines at 300 m would be 10.85 and 6.64 m. Moving either reading by 2 px at 300 m changes its height by about 0.26 m.

**Needs** — Independent ranges and ground levels. In 13 refits I removed each row in turn or the end pairs, shifted the image centre, moved the upper and lower readings oppositely by 1 px or changed the setback by 0.20 m. Upper bearings ranged over 52.24°–54.73° and 60.83°–63.38°. At fixed example ranges of 260 and 300 m the two levels ranged over 8.72–9.15 and 4.84–5.34 m for the pale ruin, 10.47–11.15 and 6.51–6.92 m for the dark ruin. These are sensitivity tests. Each lens position must travel with its own rays.

## What lies along the two bearings

After the first camera reading I compared the [three plan envelopes](triangle.md) on X0183 with the [bearings from O0410](ruin-plan.csv). The plan uses [the earlier registration](base.md). The shared camera library supplies the rays. Heights in the table use the horizontal distance to the centre of each candidate and a yard at +1.10 m. The first intersection with its outline is given separately.

**The pale front** crosses both the nearer house (51.06°–56.88°) and the long rectangle further back (47.84°–56.29°). At the first, the ray crosses the front at 257 m. Taking its centre at 265 m gives heights of 8.96 and 5.04 m. Taking the other centre at 286 m gives 9.04 and 4.81 m. I retained the longer range as a sensitivity test. The [interior lines on the plan](naval-date.md) identify that rectangle as the tennis court. The nearer house is the plausible ruin. The photograph alone does not separate the two in depth.

**The dark ruin** points to the seaward site of the officers’ club (59.56°–63.66°). At 287 m, (764,136) and (764,168) correspond to **10.72 and 6.69 m above the yard**. The strip at (817,135) gives 10.62 m. If the high light at (817,104) belonged to this same wall, it would be at 14.51 m. The staggered lights do not establish a continuous upper edge there. Keep this alternative distinct.

## Did the photographer stand on the commander’s terrace?

The camera falls at (−6.75, +1.07) on the local sheet of the commander’s house, almost on the edge of its plan. Small changes to the camera can put it to either side of that edge. Subtracting a trial standing eye height of 1.45–1.75 m from the measured lens height above the yard gives **6.18–6.48 m** for a possible standing surface. Changing the optical centre gives lens elevations of 7.85–10.40 m above grid zero, widening the possible surface to roughly **5.0–7.85 m above the yard**. This test uses only O0410 for the view. The observer could be on a different level. The existing terrace level of 8.90 m above the yard needs a further check. Leave it open.

## Distant checks after opening the other reading

The [builder’s full solution](../slide-1944.md) used the town as well as the barracks. I first projected the [ten distant marks](../slide-1944-ties.csv) through the original barracks-only solution above. The RMS errors are **10.94 px across and 1.66 px down**. The market alone misses by 19.9 px across. Closely fitted windows on one frontage cannot carry this view across town.

I then added just the last ten town rows to the original 28 windows. Add 1.10 m to each town mark’s listed height. Keep the previous camera as the start, the same fixed optical centre and zero distortion. The [combined camera](colour-combined.json) gives an eye at E 2220.11, N −4171.65, **7.74 m above the yard**. The nearer windows stayed in all seven trials. When testing each distant building I left out every mark on that building. The [ten residuals](colour-town.csv) now give **2.32 px across and 1.15 px down** RMS. Signs are projection less observation. This checks consistency with the other reader’s controls and uses the same slide.

| Dark ruin, yard datum | Barracks only | With distant controls |
|---|---:|---:|
| (764,136) probable cornice | 10.72 m | 10.48 m |
| (764,168) lower break | 6.69 m | 6.57 m |
| (817,104) high fragment, if on this wall | 14.51 m | 14.15 m |

The two high estimates are close to the other reader’s 10.9 and 14.7 m. On [the elevation](dates-scale.md), using 581 px for the cornice and 774 for the eaves gives 54.2 and 53.3 px/m from the first camera, 55.4 and 54.7 from the second. That favours a larger building if the same levels are being measured and the grade is comparable. A building one metre above the yard changes the first scale to 59.8 px/m. The scale remains conditional.

**A test of the highest point.** I paired (817,104) with the high projection at (839,179) in [the cart view](cart.md), using the shared two-camera triangulation. With the combined camera this put the point at (2505.7, −4032.0), 29 m from the plan centre, with 6.8 px RMS error. The original camera gives (2505.6, −4032.0) and 5.3 px. At the closest horizontal approach to the plan centre the cart ray would appear near (761,101) in the combined camera. The heights can agree for **different** surviving fragments. Do not identify them as one corner. The 1.3 enlargement is worth testing. The photographs alone cannot fix that factor exactly.

The combined camera gives a standing surface 5.99–6.29 m above the yard under the same eye-height assumption. This is consistent with the builder’s 5.8 ± 1 m. Neither reading establishes which step or surface supported the photographer.
