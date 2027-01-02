# How far out could the buildings be?

**Codex review, 2 January 2027.** I sign six of the [builder’s offers](houses-builder.csv) as written and widen 31. In [the 37 decisions](houses-codex.csv), 29 need more room in metres, seven in degrees and five in both. I recommend keeping the four revised directions. These figures propose no further movement.

**21 positions have evidence for a concession. The other 16 are assumptions.** Fifteen lack a dependable second reading. For them I allow 2.93 m, the worst observed result on the ten roofs below. A different building could be further out. The shelter entrance adds the 3.00 m that its plan leaves open, giving 5.93 m and an estimated 5° turn. These are working allowances. The evidence cannot tell us that 95% of such positions fall within them.

## Four turns

| Petty officers’ flats | Previous | Keep | Allow either way |
|---|---:|---:|---:|
| 06 | −101.59° | −103.41° | 1.82° |
| 07 | −101.59° | −103.13° | 1.54° |
| 08 | −73.42° | −75.21° | 1.79° |
| 09 | 114.10° | 111.92° | 2.18° |

I [recorded the western eaves](long-edges.md) before comparing the new wall directions. The best of those readings is uncertain by 3.7°. The visible run on 09 spans just nine pixel rows between ends. The image of the walls in 2024 is the reason to keep those turns. The roof evidence cannot decide between the two settings. Each allowance covers both.

## What a roof can tell us

I reproduced [the comparison](lean.md) using the 22 [accepted corners](lean.csv). I kept the weak marks. The four hospital marks have ambiguous counterparts and two on workers’ block 14 belong to another roof. I used the builder’s model corners as supplied. This tests the numbers, without independently selecting the corresponding corners on the model.

1. For each building omit all its corners. For each axis take the median of the offsets on the other buildings and subtract it from each of the omitted offsets. The worst remaining distance is 2.882833 m on 07. Rounded outwards it needs 2.89 m.
2. Repeat after averaging the offsets within each of the other nine buildings. Now each building has one vote, even when four corners are visible on one and only one on another. The worst distance becomes **2.929377 m on 08**.
3. Repeat both calculations from the [three original pixel readings](../eaves21-codex.csv) per corner. Average x and y, take the upper left of tile 150621, 101914 at zoom 18 as origin, invert the tile coordinates and use the [town grid](../../../../../pipeline/vision/ruler.py) with no extra shift. The published coordinates agree to 0.005 m per axis. In [the sensitivity table](roof-sensitivity.csv) these repeats have the suffix `native_m`. Keep the largest result of all four, rounded up to a centimetre.

The simple correction holds up. With a whole building out each time, the radial RMS over the 22 published corners is 1.469 m for the median, 1.486 m for the mean and 1.618 m for a least squares fit with an intercept and height above floor. Its design matrix has condition number 97.43. I could not reproduce exactly 1.70 and 1.48 m in the [first account](https://github.com/ConFrantzeskos/Portolago-Leros/blob/d84dfe6a/film/site/review/survey/readings-03/lean.md). The ranking is the same. Leaving one building out of the shift does not remove its observations from the town adjustment. In particular, earlier 2021 readings of 09 and workers’ block 12 already contributed. Count each picture once.

## Other limits that matter

Compare each allowance with [the adjustment](../../../../../pipeline/vision/adjust.py) before rounding. Take the largest corner margin for position and the absolute angular offset plus 1.96 times its standard deviation for turn. Keep larger known discrepancies and previous allowances.

- **Mercato.** The [point at the arcade](places.md) is inset. It tests 0.876 m across the wall. A nearest outer vertex 9.3 m along the frontage would compare different features. Keep 1.53 m and 1.94°.
- **Barracks.** The western angle misses by 2.297 m along the front and 0.075 m across. Keep the whole distance at 2.30 m. **Via Querini** needs 2.33 m for a 2.32261 m miss. At the **Balilla** the adjustment already gives the wider allowance.
- **Warehouse 25.** The [July 2021 survey, printed p. 4648](https://ia37rg02wpsa01.blob.core.windows.net/fek/04/2023/20230400433.pdf#page=6) supplies corners 1–4, identified on [p. 4646](../feet21.md#L21). All four pairs in [the transcription](warehouse-gnss.csv) match [the Greek grid values](../../../../../pipeline/atlas/warehouse.py). Local coordinates are before the common shift of −0.86 m east and −0.59 m north. After that shift the largest discrepancy against the stored survey points is 0.0062 m or less, consistent with rounding. The transfer itself is uncertain by about 1 m. One survey, credited to the state surveyors. Allow 1.14 m and the 0.26° difference between 9.56° and 9.30°.
- **09 and the Regina wings.** Keep the existing 2.00 m and both 2.50 m limits. The long range has one source, grade C and conditional presence. Its turn must cover 19.50° and 20.75°. The [rejected marks](places.md#corrections-after-the-comparison) give neither range credit.
- **Club.** The computed angular allowance exceeds 3.92° by less than a trillionth of a degree. Sign 3.93° to cover the full value. The last hundredth has no observational significance.

## The commander’s terrace

**Keep 7.10 m on the grid with a working allowance of ±2.65 m.** I sign this as a [trial terrace](commander-level.csv#L2) only. The photograph shows what the lens could see. The surface under the photographer and its relation to the door remain unknown.

| Step | Lower | Upper |
|---|---:|---:|
| Lens in [14 fits of O0410](../readings-02/colour-tests.csv), including moving the optical centre | 7.85122 m | 10.40128 m |
| Possible standing surface, subtracting an eye height of 1.45–1.75 m | 6.10122 m | 8.95128 m |
| Same surface above the assumed 1.10 m yard | 5.00122 m | 7.85128 m |
| On the grid, allowing the [yard’s ±0.79 m](floor-comparison-cloud.csv#L3) once | 5.31122 m | 9.74128 m |

The last interval rounds outwards to 5.31–9.75 m. A symmetric allowance centred at 7.10 m must cover the upper end. The shared [sea reference](datum.md) adds 0.40 m once if converting to height above the sea. The [combined camera](../readings-02/colour-combined.json) would imply 7.08–7.39 m on the grid at the nominal yard level, a useful check on the centre alone. The [1935 view](../slide-1944.md#L43) fits camera heights from 6 to 12 m because the ties lie in one wall. Neither view measures a floor, step or threshold.

## Entry and review

Use the [rules for signed searches and levels](searches-and-levels.md). For each assumed position the evidence column gives the gap row. Carry both estimates and both signed limits. For the long Regina range record the single source separately. Keep O0410 as context and remove the earlier reader credit on the commander’s level. The builder enters the decisions. The owner sees all concessions and assumptions before any seal.
