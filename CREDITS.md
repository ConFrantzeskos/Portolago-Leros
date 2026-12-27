# Credits and provenance

[ConFrantzeskos](https://github.com/ConFrantzeskos) maintains *Portolago · Leros*. Please retain the attribution in [the project licence](LICENSE.md) and the credits for each source you use.

## The municipal market

We reconstructed *Mercato di Portolago* (Δημοτική Αγορά Λακκιού) from historic drawings, published research and photographs. The [bibliography](data/market/sources.csv) includes the ground plan and elevations reproduced in Simona Martinoli and Eliana Perotti, *Architettura coloniale italiana nel Dodecaneso 1912–1943* (1999), pp. 258–259. The [research notes](data/market/) explain how we treated uncertain details. The project excludes private photographs and scans.

The film follows the Blender camera path. The [Metal source and scene data](pipeline/metal/) supplied here produced the final render. The six market film stills in `docs/` come from the film at 1.5, 19.9, 42.7, 66.8, 86.6 and 104.6 seconds.

*Arc of Light* is an original synthesised score for piano, harp, strings and bells. The [synthesis code](pipeline/score.py) is available separately from the recording.

## The building atlas

The [28 plates](https://confrantzeskos.github.io/Portolago-Leros/buildings.html) are new Cycles renders from [Portolago_Atlas.blend](blender/Portolago_Atlas.blend). The [study notes](data/atlas/) give the printed and digital page references for Martinoli and Perotti, with a separate account of the [lost officers’ club](pipeline/atlas/club.py). The [Regina photographic record](https://atheatileros.com/stratonas-caserma-regina) helps locate the main entrance. The models combine historical designs, observations from photographs and inferred geometry. Photographs and scans are excluded from the mesh library.

The plan, site register and atlas scene use the OpenStreetMap and Microsoft sources credited below. The numbers prefixed MS are source lines in the Greek Microsoft release listed in [sites.csv](docs/sites.csv). The coloured associations are our interpretations.

## The landscape and town

The [harbour and street maps](https://confrantzeskos.github.io/Portolago-Leros/maps.html) use OpenStreetMap coastline and road data. The street map uses Microsoft building footprints around the market. We replaced the incomplete market footprint with our reading of the 1934 plan, including the tower and two concentric circles.

The animated scene, film, setting mesh and draft town study interpret the sources below. We distribute the original layers separately under their own terms. The [layer guide](data/island/README.md#sources-and-terms) lists dates, licences, transformations and attribution requirements.

- Coastline, roads and selected buildings © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). OpenStreetMap building references in the town include ways [504797931](https://www.openstreetmap.org/way/504797931) and [790415633](https://www.openstreetmap.org/way/790415633).
- [Microsoft Global ML Building Footprints](https://github.com/microsoft/GlobalMLBuildingFootprints), Greece, [CDLA Permissive 2.0](data/island/microsoft/CDLA-Permissive-2.0.txt).
- [Copernicus DEM GLO-30](data/island/README.md#surface-elevations), cropped and used to model the landscape. The underlying surface model does not establish individual building heights.
- Town furniture includes [Outdoor Table Chair Set 01](https://polyhaven.com/a/outdoor_table_chair_set_01) from [Poly Haven](https://polyhaven.com/license), CC0. The public town scene uses simple material colours.
- The typed sheet at the Caserma Regina and the letters on the typewriter's keys are drawn from [Cutive Mono](https://github.com/googlefonts/cutivemono) by The Cutive Project Authors, SIL Open Font Licence 1.1; the font and its licence are in `pipeline/vision/fonts/typed`.
- The close pictures use photographic scans from Poly Haven, CC0: [croissant](https://polyhaven.com/a/croissant) by Greg Zaal and Dario Barresi, and [lemon](https://polyhaven.com/a/lemon) by Kuutti Siitonen. We corrected the lemon's colour.

> produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved

> The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.

## Photographs, drawing studies and lost sites

The [catalogue](https://confrantzeskos.github.io/Portolago-Leros/sources.html#details), [photo index](docs/photographs.csv), [drawing notes](data/atlas/drawings.md) and [eight field studies](data/atlas/field.md) identify the evidence behind the new models. The photographic map uses OpenStreetMap streets and coast and the Microsoft footprint layer credited above. The directional links open Google Street View. The catalogue also points to Flickr, Wikimedia Commons, local archives, satellite views and published drawings. Each source retains its own terms. No permission to republish a linked photograph is implied.

The D and F plates and lost-site views are new Blender renders. Contributed photographs informed the architectural observations. The original photographs, private location records and third-party panoramas are outside the distribution.

## The browser model

The 3D view on the island page uses [three.js](https://threejs.org) 0.187 and its meshopt decoder, both under the MIT licence. The compressed models were made with [gltfpack](https://github.com/zeux/meshoptimizer) 1.3, also MIT. The licence text stays with the code in [leros-3d.js](docs/leros-3d.js). The model files carry the map and terrain credits given above.
