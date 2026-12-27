# The hotel’s missing corner

**I withdraw the third hotel coping corner in the [square print](../../archive/square.jpg).** At (530,164) the roof meets the silhouette of the cinema. It may continue behind it. In [my first run](https://github.com/ConFrantzeskos/Portolago-Leros/blob/ffd016a/film/site/review/survey/square-joint.md) I gave that point a vote as H.tNE. It pulled the tower narrower. I have retained the pixel in [the record](square-points.csv), removed that identification, and [rerun all the trials](codex-methods/square-trials.md). The new prediction for that corner is about 13 px behind the cinema. Its actual position is unknown.

## Does a 76 px front mean 7.30 m?

**I would keep the tower open and would not cut it to 7.30 m.** The printed span is x374 to x450, with about two pixels of picking uncertainty at each end. A wide range of widths, poses and lenses can give a good impression of this building. The useful comparison is to remove all the square’s hotel tower marks, keep the town hall and cinema, then predict the hotel. In the [replay](codex-methods/square-hotel.py) the aspect is fixed square, the old 8.50 m width prior has zero weight and every trial refits all the cameras, placements, dimensions and leans. The nominal structural width is inside the coping, which projects about 5 cm each side.

| Width trial | Predicted frontage | Error on span | RMS miss of both visible corners | Predicted far end relative to cinema edge |
| --- | ---: | ---: | ---: | ---: |
| 7.30 m | 66.80 px | −9.20 px | 5.55 px | 1.99 px short |
| Free, 8.28 m | 77.12 px | +1.12 px | 7.85 px | 12.84 px beyond |
| 8.50 m | 79.44 px | +3.44 px | 9.64 px | 16.02 px beyond |

The narrow tower wins on the **positions** of the two visible tips in that one withheld picture. It loses on the **separation** of the tips. A common camera or placement error can move both tips together. The 1.99 px shortfall at the cinema is too small to rule it out on that alone.

## What tips the balance

| Evidence used | Free width | Added cost at 7.30 m | Added cost at 8.50 m |
| --- | ---: | ---: | ---: |
| All retained marks | 8.21 | 34.95 | 3.63 |
| Drop tower detail, keep coping corners in the photographs | 8.32 | 26.31 | 0.94 |
| Drop both satellite dates | 8.19 | 30.33 | 3.78 |
| Drop square, both palm views and parade | 8.30 | 26.10 | 1.13 |
| Drop both close hotel views | 8.02 | 10.47 | 4.61 |
| Drop close hotel and palm pairs | 8.15 | 7.71 | 1.31 |
| Drop the west canopy picks | 8.21 | 35.33 | 3.50 |
| Drop AIAL 22 and hotel pencil proportions | 8.22 | 35.22 | 3.23 |
| Withhold hotel tower on the square print | 8.28 | 33.11 | 1.69 |

In each row the increase is in the same robust least-squares objective above the free fit. Compare the alternatives **within** a row. Shared drawings and assumed errors preclude treating these as significance levels. The two close hotel prints do much of the work. Their width depends on the heights, treatment of the relief and proportions inherited from the building model. The test with two free spans in [the revised survey](square-joint.md) gives 8.24 × 8.19 m, also provisional.

I read mean opposite coping spans of 8.58 × 8.58 m in GeoEye 2024 and 8.39 × 10.51 m in WV03 2021, with roughly 1.2 m sensitivity per span at the adopted pick errors. Opposite corners share a height so subtracting one lean cancels in these spans. The second rectangle is a warning about picking the same coping on every edge. I would ask a second reader to distinguish wall, coping and stair return on the unmarked tile.

## Would an extra 1.30 m between buildings help?

I tested a specific distance so it can be compared across sheets. It is the horizontal distance from the **town hall drum axis to the centre of the hotel tower coping**. The earlier [reply on spacing](../answers.md) did not specify endpoints. This test cannot decide a differently defined wall clearance.

- The prior placements give 28.43 m. With the same model heights and fitted lean, my raw satellite picks give 28.11 m (2024) and 27.34 m (2021). Disturbing the picks with the adopted errors gives spreads of 1.38 and 1.23 m. This holds lean and heights fixed.
- The free square-tower fit gives **26.98 m**, or 27.57 m without the square, the two palm views and the parade. Forcing 28.43 m raises cost by 6.15. Forcing 29.73 m raises it by 20.72. At both distances the square frontage still fits to about 2 px. That frontage alone cannot settle separation.
- I would compare the same two centres across the other surveys before any move. The old placement and lengthened alternative fare worse in this model. The exact distance depends on several common priors and remains open.

Run `python3.12 -B film/site/review/survey/codex-methods/square-hotel.py`. The previously pushed solution is reproducible with `square-joint.py --first`. The correction changes the [withheld Mercato prediction](market40.md#why-the-first-overlay-was-visibly-off) from 5.31 to 5.13 px RMS. The local shape check is unchanged.
