# The buildings of Portolago

A pair of entrances is a useful warning. Four detached villas on the town plan account for eight homes. A dot on the [building map](https://confrantzeskos.github.io/Portolago-Leros/buildings.html#atlas) stands for a site, and a line on the map may divide a house which the architect drew in one piece.

## How to read the models

[Open the atlas in Blender](../../blender/Portolago_Atlas.blend). Numbers 01–24 correspond to the site register. X1–X3 have no secure address. X4 is a lost building. These four studies appear on a separate display strip outside the mapped district. Site positions are approximate, in local grid metres east and north of 484248.950103 E, 4113389.371344 N in WGS 84 / UTM 35N (EPSG:32635). The level ground is a drawing convention. No height above sea level is implied.

Read the [site register](../../docs/sites.csv) alongside the [camera frames and bounds](views.json). The study distinguishes evidence for the *site* from evidence for the *design*. Present-day detection numbers refer to `source_line` in the [Microsoft layer](../island/). They identify comparison polygons. No inference about ownership, access or the age of surviving walls should be made from them.

The [companion studies](drawings.md) add nine views of seven subjects. The [lost sites](lost-sites.geojson) put X4 and the seaward wing of 22 back into the discussion alongside the Casa del Balilla and the tobacco warehouse. The [comparison with a 1997 plan](alignment.json) covers all fifteen residential plates.

## Reading the drawings before building

The following decisions refer to PDF pages in [Martinoli and Perotti, 1999](https://www.byterfly.eu/islandora/object/librib%3A405510). Subtract 26 for printed page numbers. All models are studies. See [the site readings](registration.json) for the three independent street alignments.

* **01–04.** The older street model cannot express the three distinct kinds of rounded return on sheet 28 (PDF 260). Use the concave turn towards the square for A.1, the deep paired returns for B and the slender double-ended plan for B.1. Place the more detailed asymmetrical Type A opposite B. Its architectural drawing on 261 is rotated by half a turn relative to the site drawing. The photograph beside it shows A.1. The Type A depth differs by about 0.67 m from a reading of 20.40 m. Check the northern roof joint and porch returns. The three other villas are envelope studies, with inferred openings.
* **05–10.** Sheet 29 (PDF 262) turns the two end blocks away from the main alignment. Preserve those turns and the four-to-two street distribution. Compare the grouped lights, rounded balconies and external stairs on 262 and 263. The plans represent different floors on either side of an axis. Do not extrude both halves as one storey. The two designs inform the group, with unresolved variants represented by their closest family. At 09 the two orientations disagree. The independent junction used to check the street alignment falls 9.35 m from its predicted position. This check concerns the whole sheet and is distinct from the displacement of any one block.
* **11–15.** The plan on 259 shows two rows breaking round a bend. The photograph and description support heavier parapets, an exposed stair, round side windows and reddish plaster. The three variations in the model explore differences of width, depth and projection. No matching set of individual plans has been identified.
* **16–19.** Retain the market drawing and the church and school studies. In the combined hotel and cinema, replace the two rectangular entrance piers with circular shafts at the same centres and width. The original plan on 277 and the street photographs agree on their section. Check the canopy and tread contacts in the saved file. The cinema canopy projection, hotel depth, church annex and school levels need further measurement.
* **20–24.** Preserve the open court missing from the hospital detection (288) and the projected entrance of the Regina barracks (268, 270). Keep the original sailors’ upper storey (269) distinct from its later reduction. Its depth and scale are uncertain, and rear openings remain incomplete. At the civic corner (287, 291) retain the surviving round tower and omit the lost seaward wing. Compare the continuous sill courses and short entrance loggia of the customs house with the developed elevation on 279. Bend the two public fronts about the corner, allowing the tiled roof to project. The warehouse depth is approximate.
* **X1–X3.** The separate officer’s villa project at the foot of 263 shows a circular room meeting two wings. It occupies no fifth plot on sheet 28. The Lulludi and Pampafinco designs on 299 are shop houses. Compare the three wide bays and porthole of one with the long, level upper band of the other. Use shallow elevation studies where the back is missing. The corner shop photograph on the same page has no established link to either design.
* **X4.** [Villa Apostolidi](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=278), converted into the naval officers’ club, was destroyed in the war. The side elevation distinguishes a three-storey villa from a proposed post-1933 hall. A [local account](https://atheatileros.com/italike-leskhe-axiomatikon) reports a hall with five arched doors. How closely it followed the project remains uncertain. The [model](../../pipeline/atlas/club.py) interprets this particular drawing, including the three different loggias and five fanlit openings. The scale of the reproduction, building depth and roof returns are inferred.

The mesh archive in this folder contains coordinates, faces and material labels from the project's earlier Type A, cinema and hotel, church, school, civic and sailors’ barracks studies. It contains no photographs or scans. The source measurements have different levels of precision. Window panes on the simpler studies are shallow reliefs and the interiors are incomplete.

[Original code and creative licences](../../LICENSE.md) · [Geographic credits and licences](../island/README.md#sources-and-terms) · [Microsoft CDLA Permissive 2.0](../island/microsoft/CDLA-Permissive-2.0.txt) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)

## The photographic record

[Eight later views](field.md) include a second look at the school and sailors’ barracks. The [photo index](../../docs/photographs.csv) records 57 observations of 24 subjects. Use [the map](https://confrantzeskos.github.io/Portolago-Leros/drawings.html#survey) to compare camera directions and disputed sites.

## Beyond the market

A [survey of the warehouse and barracks](harbour.md) changes two dimensions on the waterfront. The [Platanos and Agia Marina register](platanos.md) follows the library and town hall up to the square and distinguishes the old school from its successor.

* [Five buildings at Gonia](townnames.md) include a former ice factory, an officers’ guesthouse and a customs office.
* [Two corners at the market](shops.md) follow the line of shops from Piperis to the bank.
* [Four field checks](outliers.md) locate the customs house at Agia Marina, test the position of the seaplane headquarters at Lepida, explain the two pins at Merikia and find the centre of the listening wall on Monte Patella.
* [Two places in the field photographs](colonnade.md) put the Malachieio kindergarten on its street in Agia Marina and trace a roofless court to Merikia.
* [The cemetery at Temenia](temenia.md) has a known enclosure and a largely hidden chapel.
