# Three sunny walls in 2021

**Take the second band for the warehouse gable.** The July survey puts the change from covered to open structure about 29 m behind the front. The two earlier candidates give 24.0 and 28.7 m. **Neither house supplies a reliable ground contact.** Keep these observations out of the placement fit. The warehouse has one useful check across the wall, with no secure corner or centre.

This is a follow-up to [222–223](../answers.md). I knew the [previous marks](roofs21.md) and [two gable interpretations](roofs21-check.md). I recorded the breaks below before opening the [comparison placements at a80d737](https://github.com/ConFrantzeskos/Portolago-Leros/blob/a80d737/pipeline/vision/canon/places.toml). No new roof picks. All three buildings are grade B. The two sets of 2021 readings share one image root.

## Where the light breaks

Esri Wayback 12457, zoom 18. Each link opens the original tile. Pixels start at its NW boundary, right and down. Read at grade, add [the common shift](../../../../pipeline/vision/canon/frame.toml) of 0.36 m east and 1.84 m north once. No lean correction. One pixel here is about 0.48 m. Picking allowances below exclude identity, registration and the [source limits](codex-methods/frame.md).

| Site | Visible marks in pixels | What they can carry |
| --- | --- | --- |
| [Warehouse 25](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12457/18/101915/150622) | Dark centre into pale yard (147.5,77), (151.5,76.5), (153.5,76), ±2 px. Flanks (134.5,77) and (168.5,73), ±3 px. | Fair for where the dark patch ends. Weak for the actual threshold. Infill, recess or shadow can move it. Discard the flanks as corners. |
| Workers 12, [west tile](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12457/18/101914/150623) through [east tile](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12457/18/101914/150624) | Count x from west throughout. East lightening (278.5,60.5) to (285.5,58), ±3 px. West green edge (238.5,70), ±3 px. | Weak. The east break runs 2.1 m beyond the [rear wall](../../../../pipeline/vision/workers.py#L180) and past the stair landing. The west break comes within 0.07 m of the wall line but turns green, with no pavement visible. Half the building has gone. |
| [Petty officers’ flat 09](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12457/18/101912/150627) | Light strip (114.5,28) to (117.5,27), lower fleck (115.5,34), ±2 px. Green begins at (94.5,20.5), ±3 px. | Can't tell. The bright breaks lie 3.16, 4.66 and 2.32 m out beyond even the [most projecting wall plane](../../../../pipeline/vision/palazzine.py#L82). The south end disappears under trees. Alteration unchecked. |

As a check after comparison, the flat’s south end at columns and rows (94,46), (105,41), (107,36) gives RGB (6,38,25), (21,63,41), (27,69,47). A line through those dark greens would come entirely from the drawing.

## Which band

[Gazette Δ 433, 25 May 2023, decision 120170, p. 4646](https://ia37rg02wpsa01.blob.core.windows.net/fek/04/2023/20230400433.pdf#page=4) assigns corners **1–4** to the warehouse. On the [July 2021 GNSS sheet, p. 4648](https://ia37rg02wpsa01.blob.core.windows.net/fek/04/2023/20230400433.pdf#page=6), sides 1–4 and 2–3 average 75.13 m and the seaward front 4–3 spans 15.90 m. Only the corners have coordinates.

On the [published aerial, p. 4647](https://ia37rg02wpsa01.blob.core.windows.net/fek/04/2023/20230400433.pdf#page=5), measure the drawn partition where solid sides become dashed. Carry the three strokes parallel to 4–3 to column 1330. Their median centre rows are 689.42, 1126.06 and 1403.83. The covered fraction is (1403.83 − 1126.06) / (1403.83 − 689.42), giving **29.21 m**. Opposite edges of the ink give 27.94–30.46 m. This tests plotting thickness only. The backdrop date and any change in cover are unknown.

| Existing candidate, tile 150622/101915 | Seaward of the change of cover | Inland of the yard break | Previous trial, miss to [sheet zero](../../../../pipeline/vision/gonia.py#L518) |
| --- | ---: | ---: | ---: |
| First (150.5,59.5) | 23.99 m | 7.98 m | 5.58 m |
| Second (151,69.5) | **28.70 m** | **3.26 m** | **0.88 m** |

The first two distances run perpendicular to 4–3. The first uses the midpoint of the [old cover endpoints](codex-methods/roofs21.csv) at comparable height. Common image shift cancels. Unequal heights leave some lean. The last column repeats the earlier 7.86 m trial with the published rounded lean. The Gazette supplies no height.

The three yard picks together give E2307.78 N−4034.85, **1.28 m inside** the sheet wall at y=0. Compare only normal to that wall. The named end at y=−3.03 is a different line. Against the [converted GNSS front](../../../../pipeline/atlas/warehouse.py) the yard is 1.95 m inside. The second band’s earlier reduction falls 1.41 m inside and 1.93 m west along the front, **2.39 m** from its midpoint E2309.29 N−4036.58. The GNSS conversion alone allows about 1 m and the satellite reference has no absolute ground tie here. The 0.88 m comparison supports the gable identification. It cannot establish sub-metre ground accuracy.

**Replay** with `python3.12 -B film/site/review/survey/codex-methods/feet21.py` and NumPy. The [helper](codex-methods/feet21.py) checks a known grid point and planted 0.9 m normal offsets. For the optional `--sources` check, put the four original tiles at the listed cache paths, save the Gazette as `work/feet21/gaz.pdf`, then run `pdfimages -f 5 -l 6 -j work/feet21/gaz.pdf work/feet21/sheet`. Pillow reads the original RGB samples and checks the ink runs in the embedded CMYK JPEG. No imagery is deposited here.
