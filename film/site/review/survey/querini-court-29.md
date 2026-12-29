# Via Querini · 6b5390e · 29 December

**Pass the visible shop fronts, including the new curve. Hold the courtyard paths for a surface check. Keep the outlet bend as inferred.** No change to the position of the block follows from this reading.

[Main print](../evidence/overlay-querini-1940-print.jpg) and [sheet](../evidence/overlay-querini-1940.jpg) M at 3980 × 2600. [North print](../evidence/overlay-querini-1940-north-print.jpg) and [sheet](../evidence/overlay-querini-1940-north.jpg) N at 2244 × 2324. Pixels from the top left. N is M minus 2644 in x and plus 52 in y where they overlap. Seven patches agree to within one grey level on average. They are one photograph. The first reader began on the plain prints, then checked the replacement sheets by blob, 704c1377 and 5c489f32. Codex compared the vulnerable points with the same print and read the ground levels.

## What the street proves

| Visible edge | Where | Print | Red |
|---|---|---|---|
| M curved balcony underside | x3300, 3350, 3400, 3450, 3500, 3550, 3600 | y1924, 1917, 1910, 1899, 1887, 1867, 1843 | y1925, 1919, 1911, 1901, 1885, 1867, 1843 |
| M curved outer return | y1750, 1780, 1800 | x3695, 3676, 3658 | x3698, 3675, 3657 |
| M straight heads | x2540, 2685, 2815, 3080 | y1778, 1785, 1786, 1792 | y1781, 1785, 1789, 1795 |
| N angular corner heads | x1450, 1700, 1890, 2090 | y1463, 1514, 1496, 1399 | y1465, 1517, 1499, 1399 |
| N canopy lower edge | x1470, 1610, 1700 | y1606, 1636, 1655 | y1609, 1639, 1658 |

The seven points under the balcony are within 2 px (about 6 cm vertically) and the heads within 3 px (9 cm). On M the first dark upper recess on the round at y1800 appears centred about 7 px left of the frame, while its head at x3355 is within 1 px. At y1950 the shop below spans x3285–3435 against x3284–3441. A dark reveal and the frame have different widths. Prefer the street photographs for the openings. I cannot count the rail bars or identify recessed joinery here. Keep the gate in 1938. The later five metres over it belong to another date.

## What the court still needs

**Pipe.** At M x2494 the dark trace fades at y584 ± 3. Red at x2489 now turns out at about y590 and ends at y594, formerly 607. The straight portion comes within 6 px or about 0.17 m. The tip remains about 10 px low, 0.28–0.29 m with roughly 0.10 m uncertainty. The last 9 cm of projection and 7 cm drop are a [modelled bend](../../../../pipeline/vision/querini.py#L587). I cannot see that bend on the print. Pass the straight length and keep the tip as inferred pending a closer picture.

**Paths.** In [yards](../../../../pipeline/vision/querini.py#L1546) the three pale crossings are cement paths with one constant top level each. The [slab](../../../../pipeline/vision/kit.py#L760) goes down to −0.90 m on the local sheet. Its subterranean outline matters here because the overlay draws it.

| M column | Pale strip y | Red y, in order | If the first two are the top |
|---|---|---|---|
| x2660 | 910–979 | 974, 1003, 1043 | red 64 and 24 px down |
| x2690 | 906–976 | 971, 1003, 1041 | 65 and 27 down |
| x2790 | 1153–1228 | 1201, 1229, 1271 | 48 and 1 down |
| x2820 | 1146–1225 | 1199, 1227, 1269 | 53 and 2 down |

Using the last edge as a visible boundary would give a spurious displacement. The 38–42 px to that edge closely match the drop to the bottom of the slab. The middle line agrees at the third crossing. The earlier boundary falls inside the pale strip. At the second crossing even the middle line is about 24–27 px low, around 1.0–1.5 m if the 18–26 px/m foreshortened direction applies. Check which part is cement, which a bare verge, and where the near edge of the **top** falls. No instruction to shift a wall.

**A separate, reproducible ground problem.** I read the three polygons unchanged, took the mean of the vertices as the builder does, and compared each slab top to [canon.pavement](../../../../pipeline/vision/canon.py#L238) at the two ends. The door sample is the mean of all but the last two vertices, the yard sample the mean of the last two. Positive is above the local pavement.

| Path in code order | Top above datum | Door | Yard |
|---|---|---|---|
| First | 1.628 m | −1.0 cm | +3.4 cm |
| Second | 1.699 m | −2.0 cm | +6.6 cm |
| Third | 1.777 m | −2.2 cm | +10.5 cm |

At the third yard end (2819.6, −3878.2) the raised lip is about five times the intended 2 cm. This vertical difference is separate from the test along a wall. Check whether the actual garden surface reaches these slabs or is cut away. This is a numerical test before assembly. No picture of the assembled ground has been assessed.

**Roof.** At M x600, 650, 700 the diagonal transition lies at y1499, 1479, 1461. Red is at y1526, 1508, 1490, about 28 px down. That would represent 0.8 m if vertical, but the transition could be a change of roof finish. A transverse light line M (3030,794) to (3170,776) is missing from the red roof. Keep both as identification questions. N x1586 near y825 disappears behind trees. No reading of the rear end through them.
