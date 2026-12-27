# The quay in 2021 · layer 2 · checked

**The 2021 edge falls seaward of the 2024 line at 172 of 192 stations.** The median signed difference is +1.43 m, the RMS difference 1.60 m. The largest is +2.80 m at s215 beside moored boats. Only 27 raw differences fall within 0.50 m. **All 192 are undecided once measurement uncertainty is included.** Neither date establishes a shift of the wall or its position in 1938.

[192 sections](codex-2021.csv) · [Pixel readings and replay](codex-methods/quay21.py) · [Earlier stations](codex.csv) · [Frame](codex-methods/frame.md)

| Reach of the 2021 trace | Sections | Median signed difference | Range in metres |
| --- | ---: | ---: | ---: |
| West elbow and first quay | 15 | +1.06 | +0.64 to +1.52 |
| Long quay | 38 | +2.32 | +1.46 to +2.80 |
| Lookout | 5 | +1.78 | −0.32 to +2.63 |
| Main sweep | 108 | +1.43 | −0.78 to +2.68 |
| West face of point | 11 | −0.25 | −0.63 to +0.47 |
| End, rough tip, east face and shoulder | 15 | +0.74 | −0.37 to +1.35 |

**Large discrepancies.** At 88 stations the raw gap exceeds three times the 0.5 m tolerance. These runs are s70–90, 110–275, 335–350, 400–465, 480–505, 560–565, 630–655, 685–730 and 745–775. The long quay includes clear paving as well as boats. Its offset persists away from moorings. The earlier line here joins two endpoints. The 2021 trace follows local changes in the visible margin. Farther east, pale rock and the wall face can merge. Image registration, the choice of edge and actual alterations remain unresolved. No correction applied.

**Root.** [Esri Wayback 12457, z18](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12457/18/101914/150625) covers the quay. [Metadata](https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2023_r10/MapServer/10/query?geometry=26.846%2C37.127%2C26.860%2C37.136&geometryType=esriGeometryEnvelope&inSR=4326&outFields=*&returnGeometry=false&f=pjson) gives Maxar Vivid WV03, 2 July 2021, object 1033259, source resolution 0.31 m and stated accuracy 5 m. A24 uses GE01 on 10 August 2024. Distinct exposures share the Vivid and Esri processing chain. Common errors may survive. The station grid itself comes from A24.

**Reading.** I read the earlier Codex survey and its station definitions. I saw no other surveyor’s numbers or model positions. I marked the 2021 margin on imagery alone, checked it enlarged and inspected five-pixel strips of red intensity across the edge. I fixed 117 distinct control points before computing any differences. Pixel coordinates start at the outer northwest corner of tile x150621 y101914. They increase east and south across tiles at about 0.476 m per displayed pixel. Natural cubic splines through the points use cumulative pixel chord length and stop at each reach boundary.

I cut the new trace perpendicular to the line through the two neighbouring A24 stations, using a one-sided direction at each end. Every section gave one intersection within 12 m each way, in order. Positive means right looking along increasing station numbers, generally seaward. The CSV records those intersections, including interpolated gaps. These share nearby controls. The section spacing alone gives no independent check of features between controls.

**Uncertainty.** B, modern fabric, changes since 1938 unknown. The margin is fair at 81 stations and weak at 111. To the 5 m source allowance I added 1 m for clear paving, 2 m for bends, moorings and ambiguous rock or face, 3 m for pier gaps and the rough tip. These are working judgements. Adding both dates’ allowances conservatively gives no decisive yes or no at 0.5 m. Heights are unknown.

**Checks.** Run `python3.12 -B film/site/review/survey/codex-methods/quay21.py` with NumPy and SciPy from the checkout. Three PROJ positions must agree to 1 mm. Planted cases cover both signs of a 0.9 m error, zero, an oblique intersection, two hits, no nearby hit and all three tolerance outcomes. Withholding the 105 interior controls individually gave a median distance to the remaining curve of 0.20 m and worst 1.01 m. That tests interpolation alone. Replay compares the regenerated CSV byte for byte.

**Seen by** the Codex water reader only. Checked against the survey brief and the verified, layers and land sheets. **Needs** surveyed ground ties and a separate reader of the coping, especially along the long quay. Keep layer 2 open.
