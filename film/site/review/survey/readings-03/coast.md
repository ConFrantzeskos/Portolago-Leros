# Which parts of the bay still show rock?

**On the four rocky stretches the largest of twelve differences is 4.45 m.** Keep the 8 m working limits on these four in the builder's proposed reconstruction. Do not tighten them from three samples. The [acceptance test](README.md#how-far-a-second-reading-confirms) uses the modern comparison for these four stretches alone. They remain outside the 2 m target.

[West](coast-west.md) · [East](coast-east.md) · [South](coast-south.md) · [All 34 distances and source identifiers](coast-check.csv) · [What can be seen in 1943](shore.md)

## What changed

O0633 in August 1943 already shows the road and a pier at Merikia, a structure on the town horn, the seaplane station and a straight frontage at San Giorgio. The absence of an apron on the 1924 chart does not date it after 1938. In Temenia the marina fingers and the present slipway frontage have no counterpart on the wartime print. The 28.67 m difference sits beside the slipways. Keep the old cove separate from this modern margin. Aerial views alone cannot date each road widening, facing or load of fill.

The two columns give the **largest horizontal gap in metres** from each set of three marks to the reconstructed stretch. The marks on different dates are not identical stations. The comparison measures neither erosion nor the amount of fill.

| Stretch | Marks in coastal order | 2024 | 1943 | What the new view can test |
|---|---|---:|---:|---|
| Punta Cazzuni to Merikia | west C4 C2 C3 | 4.45 | 45.32 | Inner ledge and two rocky projections. The mouth itself is untested. |
| Merikia beach | west M4 M2 M3 | 4.70 | 13.19 | Wet sand below a road. No fixed line for 1938. |
| Merikia to Gonia | west G4 G2 G3 | 4.31 | 27.52 | Three ledges. At G2 the inner edge was taken beside a possible detached rock. |
| Temenia | east T4 T5 T6 | 28.67 | 22.81 | Road, projection and works near the slipways. None fixes the old beach. |
| East shore | east E1 E2 E3 | 3.82 | 20.93 | Exposed stone south of the marina. No evidence here for the marina itself in 1938. |
| Head of Lepida | east L1 L4 L2 | 5.99 | 39.03 | A lip, a corner south of a jetty and the turn below the road. Possible facing. |
| Lepida to San Giorgio | south L1 L2 L3 | 8.06 | 36.77 | Bank along the road, possibly protected. No date for the edge or road width. |
| San Giorgio | south G1 G2 G3 | 2.01 | 46.97 | The present apron and returns. The 1942 and 1943 views establish earlier works. Exact continuity is open. |
| San Giorgio towards Punta Angistro | south R1 R2 R3 | 2.17 | 66.88 | Three rocky shelves before the point. Shallows and shade remain. |

## Matching the rocky stretches

I checked the landforms on O0633, [the earlier chart](shore.md#checks-from-the-originals) and the modern coverage at bay scale before treating the three marks on each as a set. These are identifications of stretches. The chart and print do not resolve the exact piece of rock under each pixel.

- West of the entrance, follow the inside elbow north of the cape, the succession of little points, the long shelf and the indentation just west of the wartime boom. The outer face under the road is outside that sequence.
- East of Merikia pier, turn round the projecting tip and follow the stepped indentations towards the square end of the Gonia quay. The apron beside the beach is outside the three rock marks.
- On the east, the cultivated point below the cove and the rounded lower shore under the winding road are visible below the new marina. X0058 also shows the tongue and bank. Do not carry this finding up into Temenia.
- West of San Giorgio follow the two noses at the tank shore, the sloping coast and the hooked approach to Angistro. On O0633 a watermark and the boom interrupt the last part. Chart 372 also shows the hook. R3 checks the approach only. No position at the actual tip is claimed.

The builder set the exception without seeing the differences. The Mac lead had seen the differences before the final rule arrived. The three readers had already named what they saw on the ground. The division follows that identification and the two old outlines. For example the 2.01 m at San Giorgio receives no credit for natural rock.

## What was measured

Three readers chose pixels on the imagery before conversion. The lead knew the reaches and gave broad geographic windows. The southern reader had previously read the older mosaic. Seven first marks describe a boundary or the wrong side of a landmark. All remain in the file, including the small gap at west G1. West C1 faces the open sea below the cape road, M1 precedes the main beach and G1 is the turning point. East T1–3 precede the ferry berth and L3 is on the naval frontage. The readers filled the geographic gaps without seeing the model or its differences. The additional seven are labelled in the three returns. A large gap within a reach, including T6, stays in.

The lead inspected the actual tiles and the unregistered shape of the 1943 mosaic. For each published position, measure to the nearest point on the named polyline in [land.toml](../../../../../pipeline/vision/canon/land.toml). The distance along the line starts at its first vertex. An end can be the nearest point. A distance to a line is a lower bound on the distance to any particular corner. The [older comparisons](comparison.csv) are unchanged. The new entries in the land register cite only the 27 reach marks. There is no new geometry or vote.

## Sources and limits

After the readings, the [Esri coverage query](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/0/query?geometry=26.811%2C37.103%2C26.864%2C37.139&geometryType=esriGeometryEnvelope&inSR=4326&outFields=*&returnGeometry=false&f=pjson) returned one record for the whole box, X0340, Vantor GE01 of 10 August 2024. It gives 0.46 m resolution and 5 m accuracy. It does not give a separate certificate for every tile. The reported doubts concern reading the visible edge in this image. They exclude absolute location, water level and historical change.

The 33 unique source tiles in the [catalogue](../../../../../research/catalogue/codex.csv) decode to exactly the pixels used. T2 and T3 share one tile. All 34 rounded positions return within 0.015 pixel. Tiles from one exposure count once. The modern coastline in OpenStreetMap may itself follow related imagery. Agreement between the two cannot establish independent survey accuracy. For the old print, all twelve controls are in town and the [alternative fits](../readings-02/mosaic-transforms.csv) diverge towards the entrance. A surveyed mark at each end of the bay would test that explanation.
