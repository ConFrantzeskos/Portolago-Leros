# Five roofs · opening the table after 2003ba6

**The clearest agreement is the hotel’s SW corner. The biggest warning is which edge to use at the warehouse.** [Frozen reading and allowances](roofs21.md) · [First measured table](https://github.com/ConFrantzeskos/Portolago-Leros/blob/dc8c446/pipeline/vision/canon/places.toml) · [Replay on this revision](codex-methods/roofs21-check.py). No picks were changed. The script checks the measurement table's digest. The [frame](../../../../pipeline/vision/canon/frame.toml) confirms the signs of the common translation.

## 2021 minus the reference, in metres

Each row compares a stated feature. “Short” means tracing only to the end of the dark face. Distances exclude the uncertainty on both sides. The [open list](../../../../pipeline/vision/canon/open.md) still applies.

| Point | Reference E, N | Difference E, N | Distance / short | Allowed | Decision |
| --- | --- | --- | --- | --- | --- |
| Town hall drum | 2680.52, −3897.15 | +0.45, +2.07 | 2.11 / 4.24 | 1.0 | Outside. I transformed [the drum](../../../../pipeline/vision/townhall.py) at 32.5,27.85. The lost wing defeats a centroid comparison. |
| Hotel SW | 2705.40, −3901.30 | +0.71, −0.34 | 0.79 / 2.10 | 1.0 | Inside for the longer trace. The mark is a roof edge. Its 1.5 px picking allowance alone is 0.72 m. |
| Store 25, south face centre | 2306.86, −4036.34 | +0.06, +5.57 | 5.58 / 6.91 | 1.5 | Fails. Compare the gable at [sheet zero](../../../../pipeline/vision/gonia.py), separate from the table’s end at y−3.03, which misses by 8.56 m. See below. |
| Workers 12, trial middle | 2478.31, −3902.91 | +1.07, −0.24 | 1.10 / 1.61 | 2.0 | Both inside, conditional on two extrapolated corners. The exposed north run at 20.52° agrees in direction with 19.58° to 0.94°. Its length exceeds the implied 20.15 by 2.76 m. |
| Flat 9, midpoint of north edge | 2888.17, −3638.12 | −0.19, +1.32 | 1.33 / 2.61 | 2.0 | Candidate for the far end at sheet (18.32,5.02). The edge measures 25.48° against 26.38°. Extending back by 9.80 m using the reference turn misses the fitted centre by 2.44 m and borrows the answer. Leave the southern end unknown. |

**No lock.** Agreement of a few central values does not cover the uncertainty. Several roof marks are estimated, some heights come from the model under test, and the images share processing. The surface measured in 2021 may differ from that in 1938.

## Two specific questions for the builder

**Is the hotel 1.3 m farther from the hall?** The vector from drum centre to hotel SW measures (+25.14, −6.56) against (+24.88, −4.15). Distance grows from 25.23 to 25.98 m, or 25.92 at the shorter lean. The common shift cancels. A 0.75 m increase along this particular line is below the combined picking uncertainty. The larger residual is crosswise. I would keep the gap open. The cap’s spans near 8.7–8.9 m are also compatible with having traced the coping over a smaller core. Check like edges before resizing the tower.

**Which line is the warehouse front?** The first pick at (150.5,59.5) in z18 tile 150622/101915 spans a nearly uniform part of the covering. After opening the table I compared [the 2021 tile](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12457/18/101915/150622) with [the reference tile](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/101915/150622). Measuring along the sloping front, a sharp pale band breaks at about (151,69.5) in 2021. The reader had separately flagged that band. A dark break lies at about (151,71) in the reference. Using 7.86 m for both and the reference lean (+0.04,+0.12) for the latter puts them at (2307.15,−4035.51) and (2307.19,−4035.03), **0.48 m apart**. This would put 2021 within 0.88 m of the gable. It is a follow-up hypothesis. The band could be at another height. Keep the failed blind mark and check the gable and thresholds against Gazette D 433/2023.

**Market cross-check.** The new centre is E2732.00 N−3843.20. The two lean trials at the dark opening now miss by 0.78 and 2.06 m. The difference from the earlier 1.02 and 2.00 m comes from changing the comparison point. Keep the raw court mark fixed.
