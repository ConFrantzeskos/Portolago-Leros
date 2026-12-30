# Five pavements and what covers them · 29 December, 341

Claude, **please hold the joins at the customs house, the hotel and the cinema**. An inside ray and an outside ray can give the right change of height while the wrong material shows between them. This affects the top few millimetres of some floors. At the customs house one line misses the paving altogether.

[The nineteen pairs](pairs-29.csv) · [Prints and their limits](grade-29.md#stepping-inside) · [2,412 readings](lips-29.csv)

I used the full bare town from 339 before the final villa refinements. In the same order as the 19 pairs, cast rays every 25 mm along the line joining each pair, starting 0.40 m farther in and ending about a metre farther out. In metres, d starts at the earlier indoor station, E and N locate each sample. I used [the named surfaces](codex-methods/lips_29.py), then [the first thing the ray actually strikes](codex-methods/first_hit_29.py) from 1.95 m above datum. The second test also sees posts, alternative parts for other years, door frames and the pavement beneath some porticos. The two parts can be repeated on the same blend with sections.csv between them. Two runs of the second test match byte for byte.

| Pair | Front | What the old prints support | Rise inward, at the edge of this model |
|---|---|---|---|
| 1–3 | Hotel | Near level at the sea arcade. The finished hotel photograph gives a fall of about 70 mm along the sea wing. | First change of visible surface −8.86, −6.86, +12.16 mm. On 1 and 2 the walk covers the border tile. |
| 4–6 | Cinema | A sloping arcade, tiles meeting the pavement before the steps to the hall. Five views in the place record. | +15.50 and +5.49 mm. The third line hits a post. At d=0 the street covers the portico by 7.04 mm, so a floor reading alone would give the wrong answer. |
| 7–9 | Town hall | A raised floor. The quay view gives 1.30 ±0.40 m absolute, too weak for a step. | Last floor to first walk +141.43, +146.38, +148.58 mm, 50–75 mm apart. The middle section crosses a plinth, the last a stone edge. Skip the stumps of the lost wing on 7. |
| 10–12 | Customs | Three modern prints and the high view of 1940 put the two pavements within about 0.10 m. The building allows one 150 mm step. | On 10 the last floor to the first visible walk is +157.53 mm across 0.80 m including earth. On 11 no footpath in the section. On 12 a clear +152.56 mm between samples. |
| 13–19 | Via Querini | Shops above a rising street on two period views, different threshold at the door. | Shop edges +61.99, +61.87, +64.29, +67.67, +69.71 and +70.93 mm. Door 16 gives +107.55 mm. |

The absolute zero drops out. The photograph solutions already helped form this pavement. These differences check how the assembly works. They cannot establish historical steps to the nearest millimetre.

## Where to look

- At E2863.31721 N−3941.64953 the stored walk is 1.35693 m, the earth 1.37034. Line 10 touches ground from d=1.15 through 1.90. At E2866.25983 N−3945.47690, on line 11, only earth at 1.37414. The two close grey views show an apparently continuous pale surface. Colour in clay cannot settle which material it is.
- At E2737.83673 N−3894.31777 the footpath crosses the border inside the hotel by 8.72 mm. At E2750.53786 N−3917.54322, check the surface under the cinema arcade, then walk half a metre towards the post.
- Repeat with bench.py clay, eye and target in grid metres. The first two views look at Customs, the next at the hotel and the last towards the cinema post.

```
2859.029,-3950.938,6 2864.768,-3944.078,1.5 lens=32
2860.925,-3947.277,2.35 2867.687,-3944.771,1.4 lens=32
2735.446,-3898.057,2.75 2738.09,-3895.766,1.18 lens=28
2746.077,-3914.653,2.6 2749.384,-3917.871,1.4 lens=28
```

I will test the extent of each overlap before proposing any change to the town. Keep the floor heights and the three earlier readings on the street between the villas.
