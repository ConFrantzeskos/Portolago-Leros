# Credits and Provenance

[ConFrantzeskos](https://github.com/ConFrantzeskos) maintains *Portolago · Leros*. Please retain the attribution in [the project licence](LICENSE.md) and the credits for every third-party dataset, font, library, or archive you reuse.

---

## 1. The Municipal Market (v1.0)

We reconstructed *Mercato di Portolago* (Δημοτική Αγορά Λακκιού) from historic drawings, published research, and photographs. The [bibliography](data/market/sources.csv) includes the ground plan and elevations reproduced in Simona Martinoli and Eliana Perotti, *Architettura coloniale italiana nel Dodecaneso 1912–1943* (1999), pp. 258–259. The [research notes](data/market/) explain how we treated uncertain details. The project excludes private photographs and scans.

The film follows the Blender camera path. The [Metal source and scene data](pipeline/metal/) supplied here produced the final render. The six market film stills in `docs/` come from the film at 1.5, 19.9, 42.7, 66.8, 86.6, and 104.6 seconds.

*Arc of Light* is an original synthesised score for piano, harp, strings, and bells. The [synthesis code](pipeline/score.py) is available separately from the recording.

---

## 2. The Building Atlas (v1.1)

The [28 plates](https://confrantzeskos.github.io/Portolago-Leros/buildings.html) are Cycles renders from [Portolago_Atlas.blend](blender/Portolago_Atlas.blend). The [study notes](data/atlas/) give the printed and digital page references for Martinoli and Perotti, with a separate account of the [lost officers’ club](pipeline/atlas/club.py). The [Regina photographic record](https://atheatileros.com/stratonas-caserma-regina) helps locate the main entrance. The models combine historical designs, observations from photographs, and inferred geometry. Photographs and scans are excluded from the mesh library.

The plan, site register, and atlas scene use the OpenStreetMap and Microsoft sources credited below. The numbers prefixed `MS` are source lines in the Greek Microsoft release listed in [sites.csv](docs/sites.csv). The coloured associations are our interpretations.

---

## 3. The Landscape, Town, and 1938 Metric Reconstruction (v2.0)

The [harbour and street maps](https://confrantzeskos.github.io/Portolago-Leros/maps.html) use OpenStreetMap coastline and road data. The street map uses Microsoft building footprints around the market. We replaced the incomplete market footprint with our reading of the 1934 plan, including the tower and two concentric circles.

The animated scene, film, setting mesh, draft town study, and the procedural 1938 town reconstruction (`pipeline/vision/` and `pipeline/vision/canon/`) interpret the sources below. We distribute the original geographic layers separately under their own terms. The [layer guide](data/island/README.md#sources-and-terms) lists dates, licences, transformations, and attribution requirements.

- Coastline, roads, and selected buildings © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). OpenStreetMap building references in the town include ways [504797931](https://www.openstreetmap.org/way/504797931) and [790415633](https://www.openstreetmap.org/way/790415633).
- [Microsoft Global ML Building Footprints](https://github.com/microsoft/GlobalMLBuildingFootprints), Greece, [CDLA Permissive 2.0](data/island/microsoft/CDLA-Permissive-2.0.txt).
- [Copernicus DEM GLO-30](data/island/README.md#surface-elevations), cropped and used to model the landscape. The underlying surface model does not establish individual building heights.
- Town furniture includes [Outdoor Table Chair Set 01](https://polyhaven.com/a/outdoor_table_chair_set_01) from [Poly Haven](https://polyhaven.com/license), CC0. The public town scene uses simple material colours.
- Close-up studies use photographic scans from Poly Haven, CC0: [croissant](https://polyhaven.com/a/croissant) by Greg Zaal and Dario Barresi, and [lemon](https://polyhaven.com/a/lemon) by Kuutti Siitonen (colour-corrected).

> produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved

> The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.

---

## 4. Typography & Fonts

All bundled fonts in `pipeline/vision/fonts/`, `film/site/fonts/`, and `film/short/fonts/` carry their original licence files alongside the font binaries:

- **[Cutive Mono](https://github.com/googlefonts/cutivemono)** by The Cutive Project Authors, SIL Open Font License 1.1 (`pipeline/vision/fonts/typed/`) — used for the typed sheet at the Caserma Regina and the letters on the typewriter’s keys.
- **[Baskervville](https://github.com/anrt-type/ANRT-Baskervville)** by The Baskervville Project Authors (ANRT), SIL Open Font License 1.1 (`pipeline/vision/fonts/book/`) — used for printed book typography in close-up scenes.
- **[Josefin Sans](https://github.com/ThomasJockin/JosefinSansFont-master)** by The Josefin Sans Project Authors, SIL Open Font License 1.1 (`pipeline/vision/fonts/`) — used for architectural and title lettering studies.
- **[GFS Didot](https://greekfontsociety-gfs.gr/)** by the Greek Font Society, SIL Open Font License 1.1 ([site notice](film/site/fonts/OFL-gfs-didot.txt), [film notice](film/short/fonts/OFL-GFS-Didot.txt)) — used for site (`film/site/style.css`) and short-film (`film/short/cut.py`) typography.

---

## 5. Photographs, Archival Catalogues, Drawing Studies, and Lost Sites

- **Public v1.1 study:** The [catalogue](https://confrantzeskos.github.io/Portolago-Leros/sources.html#details), [photo index](docs/photographs.csv), [drawing notes](data/atlas/drawings.md), and [eight field studies](data/atlas/field.md) identify the evidence behind the v1.1 models. The photographic map uses OpenStreetMap streets and coast and the Microsoft footprint layer credited above. Directional links open Google Street View.
- **v2.0 shared research library (`research/`):** The shared catalogue across [`research/catalogue/`](research/catalogue/) (`builder.csv`, `codex.csv`, `antigravity.csv`) and the mission dossiers in [`research/dossiers/`](research/dossiers/) index published scholarship, Italian and Greek state and municipal archives, Wikimedia Commons, Flickr, aerial reconnaissance imagery, and historical postcards.
- **Third-party rights:** Each external source and archive retains its own copyright and terms. No permission to republish a linked photograph, scan, or drawing is implied. The archival reference items listed in [`film/site/archive/list.csv`](film/site/archive/list.csv) belong to the named holders and are cited solely for scholarly study.
- **Exclusions:** The D and F plates, lost-site views, and all 1938 town renders are original Blender renders. Private family photographs, personal location records, and third-party panoramas are strictly excluded from the repository and distribution.

---

## 6. Browser 3D Model & Open-Source Software Stack

- **Web 3D viewer (`docs/leros-3d.js`):** Uses [three.js](https://threejs.org) 0.187 and its meshopt decoder, both under the MIT licence. Compressed models were built with [gltfpack](https://github.com/zeux/meshoptimizer) 1.3 (MIT). The bundle in [leros-3d.js](docs/leros-3d.js) retains the copyright notice and SPDX identifier (`lines 4226–35`); full MIT notices for the viewer and decoder will be linked here once included.
- **3D & rendering:** [Blender](https://www.blender.org/) 4.5 LTS (`bpy`, GPL-3.0-or-later) and Cycles; OpenUSD (`.usd`/`.usda`, Apache-2.0) export via Blender’s USD pipeline.
- **Photogrammetry, geometry, and GIS engine (`pipeline/engine/`):** Built on [NumPy](https://numpy.org/), [SciPy](https://scipy.org/), [OpenCV](https://opencv.org/) (`opencv-python-headless`, Apache-2.0), [Shapely](https://shapely.readthedocs.io/), [pyproj](https://pyproj4.github.io/pyproj/) (MIT), [trimesh](https://trimesh.org/) (MIT), [Pillow](https://python-pillow.org/), [SQLite FTS5](https://www.sqlite.org/fts5.html) (Public Domain), [pytest](https://docs.pytest.org/) (MIT), and [Ruff](https://docs.astral.sh/ruff/) (MIT).
- **Bibliographic & archival standards:** The research library schema draws on ISAD(G) (International Council on Archives), Dublin Core Metadata Terms (DCMI), CSL JSON, and PRISMA-S search-reporting guidelines.
