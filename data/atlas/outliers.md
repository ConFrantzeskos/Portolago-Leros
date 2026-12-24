# Field studies away from Lakki

Coordinates use the local metre grid in `pipeline/atlas/grid.py`. Geographic pairs are WGS 84 longitude, latitude. Rotations run counterclockwise from grid east to local +X with local −Y facing the observer. Extra decimal places support repeatable assembly. No doorstep or ground height has been surveyed. All footprint numbers are Microsoft Global ML Building Footprints `source_line` in `data/island/microsoft/footprints.geojson`, Greece quadkey 122100332. Coast, road and point data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). No reference imagery or private camera information is required in the publication.

## F1 · Agia Marina old customs house

**Building identified. Door position estimated.** [Martinoli and Perotti, catalogue 72, printed p. 254](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=280) locates it near the pier, describes the external stair on the east flank and records port-office use. The photograph of the [Agia Marina Coast Guard post](https://www.exploring-greece.gr/el/show/52892/%3Attd/LIMENIKO-FILAKIO-AGIAS-MARINAS) shows the stair, upper arched door, capped posts, tiled arms and blue entrance together. [Hellenic Cosmos](https://www.helleniccosmoscenter.gr/en/event/theatrical-monologue-leros-prophecies-santorre-di-santarosa-hour-his-death) names the theatre at the old customs house. The same building can have both functions. [OSM coast guard node 8993803217](https://www.openstreetmap.org/node/8993803217) falls inside MS32698. The adjacent Glaros Café is [a separate point](https://www.openstreetmap.org/node/5535786760) on MS37703.

MS32698 centroid (2705.402, −1037.954), geographic (26.85307676, 37.15747047). Long northwest edge from (2703.875, −1029.899) to (2695.938, −1043.624) measures 15.855 m. Use 5.0 m from the first endpoint toward the second as the estimated door origin at (2701.372, −1034.227), geographic (26.853031315, 37.157504009). Rotation +239.959° or −120.041° faces grid bearing 300.041°. Allow several metres of uncertainty along the edge. The east stair sits on the observer’s left. The 7.24 m wide entrance study is partial. If retaining a backing volume, allow the front wall’s 0.48 m depth in front of the block or cut a recess to show the reveal. Keep the upper volume and roof explicitly conjectural. The original one-storey building, interwar changes and modern fittings are separate pieces of evidence.

The [public photograph](https://www.exploring-greece.gr/_tp_media/Leros/42165_f.JPG) shows a third post above the stair-side corner, one bay beyond the two posts in F1. As a check, approximate all the details as a single plane and fit a homography from the following model points (x, z) to image pixels (u, v) on the 525 × 394 view.

| Feature | Model points | Image points |
| --- | --- | --- |
| Left window top corners | (−3.39, 2.50), (−2.11, 2.50) | (315, 290), (373, 293) |
| Outside of arch, both springings and crown | (−0.95, 2.20), (0, 3.15), (0.95, 2.20) | (431, 309), (462, 264), (505, 312) |
| Tile frame corners | (−0.35, 4.24), (0.35, 4.24), (−0.35, 3.39), (0.35, 3.39) | (442, 210), (470, 213), (449, 254), (476, 256) |
| Paired posts at foot and cap | (−1.43, 4.50), (1.43, 4.50), (−1.43, 6), (1.43, 6) | (385, 190), (504, 205), (380, 122), (490, 142) |

A linear least-squares fit with the last homography coefficient fixed at 1 gives roughly 3.1 px RMS in the image. Inverting the estimated corner along (228, 176), (226, 258), (223, 389) puts it 4.65–5.18 m to the left of the door axis in the study. The OSM node projects 5.51 m from the start of that roof edge. Treat the 5 m offset as a rounded estimate. The tile projects and the posts stand back from the wall. The source has some perspective and the model scale depends on an assumed transom height.

## F2 · Rossetti seaplane station, Lepida

**Building and split footprint identified.** [Georgia Gratsou, Technical University of Crete, 2013, fig. 16 and fig. 17, printed pp. 21–22](https://www.greekarchitects.gr/site_parts/doc_files/106.14.04.pdf#page=24). The first is a 1945–47 plan attributed to British forces. Item iii is the headquarters between the service blocks and the hangars. The next page shows the matching raised centre and paired arches. Compare [the anniversary booklet, p. 13](https://www.gd15.it/wp-content/uploads/2023/06/80.of_.leros_.battle_opuscolo-ITA.3.pdf#page=13). The unbuilt D5 design belongs off the map.

Use MS45866 and MS22338 together. Area-weighted centre (3162.446, −5356.955), geographic (26.85829672, 37.11854444). The combined oriented bounding rectangle measures 27.43 × 14.75 m with centre (3163.126, −5357.004). Rotation +166.167° puts the stairs toward the quay on grid bearing 13.833°. Retain nominal study dimensions. Anchor the local roof centre (0, 4.62) to the combined centroid by subtracting 4.62 from the model’s y before rotating. The front datum then falls near (3163.55, −5352.47). The detection envelope does not resolve the terrace, stair runs or wall thicknesses.

The five-point comparison uses the complete PDF page 24 rendered at 2200 × 1849 px, origin at top left. Coordinates are visually selected building centres. Fit a plane similarity from (u, −v) to grid centroids by least squares, keeping the headquarters out of the fit.

| MS | u | v | x (m) | y (m) | Residual (m) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 25967 | 935 | 1153 | 3212.575 | −5345.423 | 0.67 |
| 43752 | 856 | 1094 | 3240.672 | −5405.162 | 1.05 |
| 2504 | 824 | 1025 | 3236.223 | −5455.750 | 0.63 |
| 36521 | 872 | 1045 | 3214.032 | −5428.581 | 1.06 |
| 23274 | 889 | 1082 | 3217.045 | −5404.885 | 2.65 |

The fit gives 0.66572 m per pixel, rotation +151.218° and RMS 1.42 m. Item iii at (992, 1101) projects to (3162.76, −5358.15), 1.23 m from the combined centroid. As an additional check, villa i at (534, 1288) lands 5.47 m from MS6798. These discrepancies measure local agreement between a reproduced plan and machine detections. The model should still allow several metres of uncertainty. No cadastral accuracy is implied.

## F3 · Merikia Tunnel War Museum

**Site identified. Exact threshold and azimuth unresolved.** The [municipal museum account](https://leros.gr/ova_por/leros-war-museum/), [Visit Greece](https://www.visitgreece.gr/en/experiences/culture/archaeological-sites-monuments/merikia-tunnel) and [Exploring Greece gate photograph](https://www.exploring-greece.gr/en/show/52873/%3Attd/POLEMIKO-MUSSIO-TUNEL-MERIKIAS) distinguish the roadside gates, open museum grounds and underground exhibition. West of [road 502732022](https://www.openstreetmap.org/way/502732022), the [attraction node 4931138653](https://www.openstreetmap.org/node/4931138653) lies 28.08 m from the road at (1505.802, −4378.098), geographic (26.8396302, 37.1273443). The [underground museum node 6823029585](https://www.openstreetmap.org/node/6823029585) lies a further 46.52 m northwest at (1475.216, −4343.046), geographic (26.8392852, 37.1276598). Neither node identifies the brick threshold or a tunnel course. The [Aegean Trails listing](https://www.aegeantrails.com/activity/war-museum-of-merikia-leros/) points to the road near the sports hall. Two other published pins cluster in the forecourt. [Leros Island](https://lerosisland.gr/en/listings/polemiko-mouseio/) gives (26.839769, 37.127312) and [Aegean Islands](https://www.aegeanislands.gr/el/pois/leros-polemiko-mouseio-el/) gives (26.839845, 37.127222). MS17845 is the separate sports hall, not a museum roof. No MS footprint should be displaced. Prefer a site marker or an explicitly approximate separate cutaway until the portal can be registered. Do not draw a gallery along a line between the two pins.

## F4 · Monte Patella listening wall

Take the little roof polygon on Monte Patella at face value and two thirds of the instrument disappear. Microsoft 31967, about 14 square metres, catches a fragment on one arm. [Markos Spanos’s aerial photograph](https://the-leros-way.com/about_leros/mount-patella-parabolic-acoustic-wall-unveiling-leros-islands-wwii-legacy-2/) shows three concave faces and the passages behind them.

[Luciano Alberghini Maltoni](https://www.dodecaneso.org/content/la-rete-dallarme-antiaereo-dellisola-di-leros/) gives 37°07′33″ N, 26°49′09″ E, elevation 238 m, three sectors of 120° and a diameter of about 18 m. Read as WGS 84, that position falls about 56 m southwest of the visible centre. On the [Esri World Imagery tile](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/101919/150601), zoom 18, column 150601, row 101919, the meeting point lies near pixel (132, 67) from the upper left. The ground scale is about 0.48 m per pixel. The imagery was consulted for comparison and is outside this distribution.

The model uses that approximate centre at 26.81970835 E, 37.12609466 N, or (−264.071, −4513.553) in local metres. The three nominal directions are north, southeast and southwest. The wall meets the model terrain at about 243 m. The trench floor is 1.36 m lower. The [section and profiles](field.md) interpret the photographs. Neither the elevation nor the direction of each face has survey precision.
