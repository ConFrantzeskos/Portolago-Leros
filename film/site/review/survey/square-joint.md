# Portolago · six buildings and a quay in one survey

**Leave all six placements open.** The hall’s sheet origin moves only 16 cm from the working town, yet its turn changes by 3.57°. That swings a point 35 m away by 2.18 m. On the same aerial marks that exposed the Mercato offset, the unadjusted prediction improves from 9.04 to **5.13 pixels RMS**. The predicted tower now falls left **and high**. An attractive local fit can still put the whole building in the wrong place.

[All 394 readings](square-points.csv) · [Trials and cameras](codex-methods/square-trials.md) · [Replay](codex-methods/square-joint.py) · [Earlier overlay test](market40.md) · [Brief](../briefs/square.md)

## Correction after the first push · 27 December

At (530,164) on the [square print](../../archive/square.jpg) I took the place where the hotel coping meets the nearer cinema for a roof corner. We cannot see an end there. I have withdrawn that correspondence and repeated all trials. The first survey and its **5.31 px** tower error remain in [ffd016a](https://github.com/ConFrantzeskos/Portolago-Leros/blob/ffd016a/film/site/review/survey/square-joint.md). The figures below supersede it. [Hotel width and spacing test](square-hotel.md).

I made the first run alone before opening the other square returns. I already knew the town, the earlier readers’ aerial and satellite checks, the tolerances and the old camera. Some of my marks are readings from those earlier jobs. This is independent of the other **new solutions**, with shared source material and inherited geometry. No town, mesh, photograph, camera in production or placement file was changed.

**Missing inputs.** I have no identified 1933 aerial yet. The 1933 street plan cannot replace it. The [Casa print](../../archive/casa-littoria.jpg) shows the loggia, pillar, pavement and palm. I cannot see a railing across the foreground. I used the 23 clear post heads in the parade picture. Please send the file reference for the other view.

The grid is [the town’s local UTM frame](../../../../pipeline/vision/canon/frame.toml), in metres. Turn is counterclockwise from east, in the axes of the named sheet. These are the same sheet origins as [the open placements at 47a6160](https://github.com/ConFrantzeskos/Portolago-Leros/blob/47a6160/pipeline/vision/canon/places.toml). A margin below takes the larger of the largest single-source omission and the local horizontal scale √(σE² + σN²), or σ for turn. These are sensitivity measures. Shared tracing errors and the map’s absolute error are outside them.

| House | E | N | Turn | Margin in metres | Margin in degrees |
| --- | ---: | ---: | ---: | ---: | ---: |
| T · Town hall | 2674.67 | −3892.04 | 11.77° | 0.82 | 0.83 |
| H · Albergo Roma | 2747.32 | −3897.36 | 189.86° | 0.99 | 0.52 |
| C · Cinema | 2746.39 | −3897.03 | 196.73° | 0.84 | 0.93 |
| M · Mercato | 2731.79 | −3842.57 | 9.61° | 1.05 | 0.91 |
| Q · Via Querini shops as one block | 2814.25 | −3896.04 | −0.19° | 0.96 | 0.41 |
| D · Customs | 2872.08 | −3937.58 | −13.67° | 0.70 | 1.11 |

**Two strongest pulls on absolute placement** by RMS displacement of the six origins when omitted are GeoEye 2024 (0.89 m) and the 1940 print (0.39 m). The former carries the reference grid. To see what changes within the square, compare six physical points after removing a common translation and rotation only. The parade (0.32 m) and the 1940 print (0.22 m) then lead. See [every omission](codex-methods/square-trials.md#omit-one-source-or-group), including pairs of similar photographs. With both satellites removed together the origins move 1.23 m RMS, the Mercato by 1.64 m. The six physical points change 0.34 m RMS after that rigid fit. Weak inherited priors still set the map frame in that run.

## What to check on the ground

- **Hall** · Drum axis E2680.97 N−3896.68. Fitted radius 4.15 m, top 11.97 m above grade, shift in the sheet +0.12, −0.10 m. Omit the square photograph and the hall turn drops by 0.83°. The western roof return disagrees in both satellite views. Check the long surviving facade before rotating the lost wing.
- **Hotel and cinema** · The tower comes out about 8.24 × 8.19 m. The hotel frontage between tower and party line contracts by 1.18 m. The cinema span comes out 15.06 m. The cinema’s west canopy corner in the parade misses by 20 px beside the pole. The canopy also misses in the square. Verify its visible ends and the junction before cutting either wing. The hotel and cinema have a soft junction at one point. Their distinct turns leave the rest of the seam unresolved.
- **Mercato** · The south dial is visible from the jetty. Reading the roof as the east side put one corner about 38 px out. The cap now runs WS to ES and the dial is the centre of the south batons. The earlier close view of the hotel shows the east side of the market. The fitted coping height is 19.80 m above local grade, compatible with the [19.85 m check](market-shell.md). These share a height prior.
- **Quay** · At E2740 the wall is N−3940.66. Nominal post pitch along the reference arcs is 4.60 m, local scale 0.15 m, conditional on a continuous run of 23 posts. First post E2712.83 has 2.22 m local uncertainty. One exposure constrains the run. Neither the number of intervals nor the height above sea is independently established. The fitted square eye is near the water’s edge at E2798.71 N−3949.14. The Casa eye falls seaward. Its marks are almost coplanar, so its viewpoint gives little independent leverage.
- **Plan and shops** · The rear east corner assigned to the cinema is 16.4 m farther north on the January plan than the fitted point. The eastern shop return has nearly 10 m north–south disagreement too. Keep both as doubtful design correspondences. Fitting all the shops as one body cannot settle the small islands individually.

## The test that matters for the aerial

Remove all six market observations from that exposure and solve the entire system again. My rounded tower readings miss by 5.40 px RMS versus 0.78 px when included. Remove both shaky satellite sets of tower corners as well and the miss becomes 5.91 px. Two initialisations of the withheld solve agree within 0.12 px. [Against the separate reader’s marks](codex-methods/square-trials.md#aerial-prediction-with-all-market-readings-on-that-print-excluded) used for the earlier overlay, mean displacement is −3.76, −3.47 px. The near outer rim is 5.14 px high. No adjustment in image space enters these figures. Geometry and camera both differ from the earlier test. The older and newer readings share history with the model.

**Planted displacement.** I shifted the town hall 0.90 m east in the observations by adding the perspective, plan and satellite changes to the actual marks, preserving their noise. The priors and starting coordinates stayed put. The fit identified the hall and recovered 0.90 m to two decimals. The other buildings moved at most about a centimetre. With the error confined to just the 2021 hall marks it accepted only 0.30 m east, with at most 0.05 m movement elsewhere. These artificial tests check the solver’s response. Neither establishes survey accuracy.

## Evidence and conventions

The raw table uses x right and y down. Photographs and published sheets are in native pixels from the upper left. Error is my estimated picking scale in pixels. The identifiers T, H, C, M, Q and D follow the table above. W identifies the wall, jetties and posts. The replay lists each named stone, its sheet coordinates and which dimensions move it. No private photographs or new imagery are included.

| Table name | Input and use |
| --- | --- |
| square, casa, hotel, air40 | [Square](../../archive/square.jpg), [Casa Littoria](../../archive/casa-littoria.jpg), [Albergo Roma](../../archive/albergo-roma.jpg), [1940 print](../../archive/aerial.jpg). The date identifies the publication used here. |
| car, near | [Greek News Agenda](https://www.greeknewsagenda.gr/porto-lago-lakki-a-1930s-model-town-in-the-aegean/) 1200 × 783, measurement only. [Raspollini, PDF p. 35](https://webthesis.biblio.polito.it/16504/1/tesi.pdf#page=35), embedded object 430, 817 × 388. Two cameras very near one another. |
| hotel23, jetty | [AIAL 23](https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-23.jpg) and [AIAL 24](https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-24.jpg). The second shows bomb damage. Only the surviving cinema canopy enters. |
| parade | General State Archives, Leros, [Hughes and Issaias, p. 1249](https://researchonline.rca.ac.uk/5784/1/Rationalising%20violence%20%20Leros.pdf#page=12), upper photograph 1217 × 768, separate from the Casa postcard. [Earlier height caveat](codex-methods/quay-height.md). |
| plan34 | [January 1934](../../archive/plan-1934.jpg), 2052 × 1532. One fitted similarity for proposed locations, 1.9–5 m design allowance by house. |
| aial22, pencil28, hall37, hallWidth | [AIAL 22](https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-22.jpg) supplies ratios between tower and cinema. [Raspollini pp. 28, 36–37](https://webthesis.biblio.polito.it/16504/1/tesi.pdf#page=28), pencil object 355 and section 447 supply tower aspect, a provisional drum span and the 9.60 m label. The 15.00 m hall width is inherited from [the reading of Bernabiti, Martinoli and Perotti p. 251](../../../../pipeline/vision/cinema.py), without another pixel pick. Drawings can share a root, so an additional trial removes all four constraints together. |
| ge24, geCap, wv21, wvCap | [GeoEye 2024](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/101913/150625) and [WV03 2021](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12457/18/101913/150625), zoom 18 pixels from NW tile edge 150621/101914. Negative y lies north. Cap subsets are soft checks on the same exposures. I saw approximate projections before finalising these. |
| geWall, wv21 W | [2024 export](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=26.8472,37.1294,26.8568,37.1326&bboxSR=4326&imageSR=4326&size=1920,640&format=jpg&f=image) in its own 1920 × 640 pixels. [2021 wall](codex-methods/quay21.py) uses the same tile coordinates as its roofs. Omitted with their parent exposure. |

## Replay and limits

Run `python3.12 -B film/site/review/survey/codex-methods/square-joint.py` with NumPy and SciPy in this revision. It prints the [tables](codex-methods/square-trials.md). Add `--diagnose` for the largest residuals or `--first` to reproduce the original run with the obscured corner. The input photographs are unnecessary for numerical replay.

Nine centred pinholes have free positions, headings, elevation, roll and focal length. Crops and lens distortion are unresolved. Drum and cinema tangencies vary with camera. The code checks them against dense projected circles and verifies the camera convention against the earlier solver. Sheet geometry passes once through [the existing survey](../../../../pipeline/vision/survey.py). The wall uses two arcs from [the shore register](../../../../pipeline/vision/canon/edge.toml), a fitted quadratic northing correction, free jetty stations, post phase, pitch and heights. Camera, shape and weak placement priors regularise the fit. Each street mark carries picking error and a projected allowance for the stone. A smooth robust loss limits outliers. Local scales come from the weighted Jacobian including priors. They understate shared tracing or identification errors.

GeoEye fixes the horizontal reference. Both lean vectors and the 2021 translation are free with broad priors. Add E0.585 N1.593 m to 2021, then subtract (0.167, 0.472) per metre of roof above ground. For 2024 subtract (0.058, 0.084). [Local scales](codex-methods/square-trials.md#satellite-solution) show why translation and lean should be carried together. Source omissions remove direct marks, retaining the old construction priors and wall shape. The every-third-pick trial shares calibration weights and stone definitions with the main fit. Dropping one square pick also changes which later marks are held out. The held RMS for this print rises to 19.93 px, a warning about camera and canopy sensitivity.

**Five excluded identities remain in the table.** Square H.tNE is obscured as explained above. Casa T.south and T.joint at (922,327) and (1126,452) appear to be other returns beyond the loggia. Jetty Q.W and Q.W2 at (771,226) and (867,229) look like the shops but the exact pair of corners is uncertain. In the hotel print the first assignment of the two visible portholes to 0 and 1 failed the window sequence. The table uses 2 and 3. The errors for these early hypotheses prompted reinspection. Treat this as a first fit awaiting two readers, with no historic position locked.
