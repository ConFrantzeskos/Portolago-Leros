# Blender scenes

![The reconstructed market from the west square](../docs/belface.jpg)

For architectural detail, open [Market.blend](Market.blend). The stair canopy junction is in collection 15.

To watch or edit the camera move, [download the animated scene](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Mercato_di_Portolago.blend) and open it in Blender 4.5 LTS. Press Numpad 0 for the camera view, Space to play and Shift + Left Arrow to return to the first frame. The scene includes the packed soundtrack. The [animation guide](../pipeline/) explains how to edit and check the camera path.

## The building atlas

Open [Portolago_Atlas.blend](Portolago_Atlas.blend) in Blender 4.5 LTS. Press Space to advance through the 28 views. The camera cuts every 72 frames, or three seconds at 24 fps. Numbers 01–24 match the [map](https://confrantzeskos.github.io/Portolago-Leros/buildings.html#atlas). The four X studies stand on a separate strip. The [plate illustrations](https://confrantzeskos.github.io/Portolago-Leros/buildings.html#officers) isolate individual buildings and add sunlight in Cycles. In the editable scene the streets and neighbouring studies remain visible.

| First frame | Group | Plates |
| ---: | --- | --- |
| 1 | Officers’ villas | 01–04 |
| 289 | Flats for non-commissioned officers | 05–10 |
| 721 | Workers’ houses | 11–15 |
| 1081 | Civic and military buildings | 16–24 |
| 1729 | Unplaced projects and the lost club | X1–X4 |

Choose the corresponding collection in the Outliner to inspect the drawing references and evidence. The origin is the same as the town model described below. The atlas uses a level surface and contains no terrain heights. [Model decisions](../data/atlas/) · [Build and test](../pipeline/atlas/)

## The Lakki study

[Download Lakki_Town.blend](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Lakki_Town.blend) or run `python3 scripts/download.py town` from the repository root. The scene has 21 collections, 14,323 editable meshes and an animated camera. It uses Workbench with solid material colours. The tour runs at 24 fps. Enter a frame number in the timeline to go straight to a view.

| Frame | View | Frame | View |
| ---: | --- | ---: | --- |
| 1 | Lakki harbour | 6,601 | Residential streets |
| 1,081 | Waterfront approach | 7,681 | Saint Nicholas |
| 2,161 | Promenade | 8,521 | Saint Nicholas and its setting |
| 3,001 | Civic corner | 9,481 | School and waterfront |
| 3,721 | Market and clock tower | 10,321 | School arcades |
| 4,561 | Market courtyard | 11,401 | Cinema and Hotel Roma |
| 5,401 | Town behind the market | 12,001 | Harbour frontage |
| | | 12,961 | Lakki in its landscape |

This earlier study keeps the camera and selected geometry. It omits textures, dense planting, hidden variants and proposed restorations. Some landmarks appear in little more than outline, even where a marker names them. The façades, shutters, road widths, ground adjustments and joins between land and water rely partly on inference. For fuller coverage, see the [island data](../data/island/).

## Locating the scene

The town uses local metres, with X east, Y north and Z up. To recover approximate WGS 84 / UTM zone 35N coordinates (EPSG:32635), add **484248.950103 m** to X and **4113389.371344 m** to Y. Keep all the digits to reproduce the alignment. The coordinates are still approximate.

Source elevations are orthometric metres above EGM2008. The model adjusts some surfaces and uses an illustrative sea level.

The standalone market has its own local coordinates. The [film setting transform](../data/market/setting.json) maps town coordinates into the market scene as rendered. Check control points before using it to place an updated building. Object counts differ from the source layers because the tour selects, combines and simplifies objects.
