# Credits and provenance

*Portolago · Leros* is maintained by [ConFrantzeskos](https://github.com/ConFrantzeskos). Please retain the attribution in [the project licence](LICENSE.md) and the credits for the sources you use.

## The municipal market

*Mercato di Portolago* (Δημοτική Αγορά Λακκιού) is an architectural interpretation based on historic drawings, published research and photographic observations. The [bibliography](data/market/sources.csv) includes the ground plan and elevations reproduced in Simona Martinoli and Eliana Perotti, *Architettura coloniale italiana nel Dodecaneso 1912–1943* (1999), pp. 258–259. See the [research notes](data/market/) for the treatment of uncertain details. Private source photographs and scans are excluded.

The film follows the Blender camera path. Its final rendering uses the [Metal source and scene data](pipeline/metal/) supplied here. The stills in `docs/` come from the film at 1.5, 19.9, 42.7, 66.8, 86.6 and 104.6 seconds. *Arc of Light* is an original synthesised score for piano, harp, strings and bells. The [synthesis code](pipeline/score.py) is available separately from the recording.

## The landscape and town

The [harbour and street maps](https://confrantzeskos.github.io/Portolago-Leros/maps.html) use OpenStreetMap coast and road data. The street map uses Microsoft building footprints around the market. A separately drawn interpretation of the 1934 plan replaces the partial market detection, including the tower and two concentric circles. The animated scene, film, setting mesh and draft town study include interpretations of the sources below. The original data layers are distributed separately under their own terms. See the [layer guide](data/island/README.md#sources-and-terms) for dates, licences, transformations and attribution requirements.

- Coastline, roads and selected buildings © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). OpenStreetMap building references in the town include ways [504797931](https://www.openstreetmap.org/way/504797931) and [790415633](https://www.openstreetmap.org/way/790415633).
- [Microsoft Global ML Building Footprints](https://github.com/microsoft/GlobalMLBuildingFootprints), Greece, [CDLA Permissive 2.0](data/island/microsoft/CDLA-Permissive-2.0.txt).
- [Copernicus DEM GLO-30](data/island/README.md#surface-elevations), cropped and used to model the landscape. The underlying surface model does not establish individual building heights.
- Town furniture includes [Outdoor Table Chair Set 01](https://polyhaven.com/a/outdoor_table_chair_set_01) from [Poly Haven](https://polyhaven.com/license), CC0. The public town scene uses simple material colours.

> produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved

> The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.
