# Blender scenes

![The reconstructed market from the west square](../docs/belface.jpg)

Open [Market.blend](Market.blend) for the detailed market, with the stair canopy junction in collection 15. To watch or edit the camera move, [download the animated scene](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Mercato_di_Portolago.blend) and open it in Blender 4.5 LTS. Select camera view with Numpad 0, press Space to play and Shift + Left Arrow to return to the first frame. The soundtrack is packed. See [the animation guide](../pipeline/) for camera editing and verification.

## The Lakki study

[Download Lakki_Town.blend](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Lakki_Town.blend) separately, or run `python3 scripts/download.py town` from the repository root. The scene uses Workbench with solid material colours. Its 21 collections contain 14,323 editable meshes and an animated camera. Jump to a frame in the timeline to inspect a stop. The tour runs at 24 fps.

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

This is an earlier, simplified study of the town. It preserves the camera and selected geometry as editable meshes. Materials are flat colours. The export omits textures, dense planting, hidden variants and proposed restorations. Some markers retain the name of a local landmark even where the model has only limited detail. The façades, shutters, road widths, ground adjustments and joins between the coastline and water are partly inferred. Use the [island data](../data/island/) for the fuller geographic layers.

## Locating the scene

The town uses local metres with X east, Y north and Z up. To recover approximate WGS 84 / UTM zone 35N coordinates (EPSG:32635), add **484248.950103 m** to X and **4113389.371344 m** to Y. The source elevations use EGM2008 orthometric metres. The model includes adjusted surfaces and an illustrative sea level. The number of digits preserves the transform for alignment and does not imply survey accuracy.

The standalone market uses a separate local frame. The [film setting transform](../data/market/setting.json) records the earlier town-to-market alignment used for rendering. Check control points before using it to place an updated building. The scene and source layers have different counts because the tour selects, combines and simplifies objects.
