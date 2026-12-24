# The west end of Lakki

A single stretch of waterfront at Gonia (Γωνιά, also Γωνία) contains a port warehouse, a house that became a customs office and another that became a guesthouse. Their histories can be read against the buildings on either side of them.

| Building | Microsoft source line | Longitude, latitude | Confidence |
| --- | --- | --- | --- |
| Caserma Marinai, now Poseidonio | 25003 | 26.849276, 37.130435 | Surveyed corners 5–8 |
| Il Grande Magazino, port warehouse | 30777, part only | 26.848599, 37.130768 | Surveyed corners 1–4 |
| Western customs office | 34099 | 26.848258, 37.130142 | Strong match for the building, probable earlier use as officers’ housing |
| Casa Rossa, guesthouse | 5617 | 26.847654, 37.129815 | Strong photographic match, approximate extent |
| Ice factory, now the Isidoreio home | 32897 | 26.849790, 37.131134 | Strong photographic match for the later building |

Coordinates are WGS 84. The first two positions average four survey corners. The last three average the distinct vertices of the corresponding Microsoft Global ML Building Footprints polygons, Greece tile 122100332, CDLA Permissive 2.0. The extra digits distinguish map points. They say little about the positions of individual walls.

## Why the warehouse extends so far inland

The [Greek Government Gazette, Δ 433, 25 May 2023, pp. 4646–48](https://ia37rg02wpsa01.blob.core.windows.net/fek/04/2023/20230400433.pdf#page=4) prints decision 120170 and a July 2021 survey at 1:500. Read the [aerial](https://ia37rg02wpsa01.blob.core.windows.net/fek/04/2023/20230400433.pdf#page=5) and the [coordinates](https://ia37rg02wpsa01.blob.core.windows.net/fek/04/2023/20230400433.pdf#page=6) together. The solid blue outline stops where the roof covering ends. The dashed line continues over the exposed structure to corners 1 and 2. The automatic footprint captures little beyond the covered portion.

| Point | Greek Grid E | Greek Grid N | Atlas X | Atlas Y |
| --- | ---: | ---: | ---: | ---: |
| 1 | 752886.9202 | 4112924.6757 | 2288.64 | −3963.93 |
| 2 | 752903.2291 | 4112927.9556 | 2305.03 | −3961.17 |
| 3 | 752917.6748 | 4112854.2320 | 2317.13 | −4035.26 |
| 4 | 752902.0835 | 4112851.0965 | 2301.46 | −4037.89 |
| 5 | 752932.3778 | 4112857.3322 | 2331.91 | −4032.62 |
| 6 | 752993.0481 | 4112866.0962 | 2392.78 | −4025.79 |
| 7 | 752995.2192 | 4112851.2036 | 2394.48 | −4040.73 |
| 8 | 752934.5575 | 4112842.3802 | 2333.61 | −4047.63 |

Transform EPSG:2100 to EPSG:32635 with PROJ using GGRS87 to WGS 84 (1), then subtract 484248.950103 east and 4113389.371344 north. The transformation has about one metre stated accuracy. In this grid the warehouse is 75.07 m long, widening from 15.89 m on the quay side to 16.62 m at the back. The barracks have a 61.25 m water front. The four points for each building cannot describe every projection.

The [Ministry of Culture](https://www.culture.gov.gr/el/Information/SitePages/view.aspx?nID=4675) dates the warehouse to 1939. Its Deco pediment, large windows and vehicle entrance distinguish it from the demolished tobacco store opposite the market. [Proto Thema reproduces two useful views](https://www.protothema.gr/culture/article/1400778/uppo-kiruhtikan-mnimeia-o-nautikos-stratonas-i-megali-apothiki-oi-egatastaseis-tou-aerofonou-sti-lero/). The picture after the bombing shows the loading doors reaching the window heads. In the later oblique photograph there is infill above a lower gate. Three high windows punctuate the covered part of the east wall.

The model allows 29.3 m of cover at the seaward end and leaves the rear trusses visible. The 8.73 m ridge, 9.69 m pediment, spacing of the steelwork and window divisions are estimates. The alternative in `warehouse.build(historical=True)` tests a full roof and higher doors. The sources do not establish the precise date when the covering disappeared.

## Two houses west of the warehouse

**The customs office.** Compare [Exploring Greece, 53010](https://www.exploring-greece.gr/el/show/53010/:ttd/TELONIO-LERU) with the [2024 waterfront view](https://www.google.com/maps/@?api=1&map_action=pano&pano=WKye4DfrT0cxZgdCFEPTKQ&heading=319). Three bays, paired brackets under the central balcony and the curved blue railing identify the façade. [AIAL’s architectural history](https://www.aial.gr/ledilizia-militare-a-leros/) places an older house used by officers beside the Deco workshop and records its later use for customs. This fits 34099. The Italian Dogana at atlas 23 stood east of the cinema. The model follows the later colours, estimates 7.34 m to the coping and leaves the concealed wall openings unresolved.

**Casa Rossa.** [Accounts differ on the family name](flats.md). [Αθέατη Λέρος](https://atheatileros.com/ksenonas-axiomatikon-casa-rossa) identifies the Antonellos family summer house opposite the former pier and describes its conversion into officers’ accommodation with a dining room below. Compare its illustrated return arch and terrace with the [early postcard reproduced by AIAL](https://www.aial.gr/wp-content/uploads/2022/11/9_base.navale.gonia_.1912.jpg) and the [landward side](https://www.google.com/maps/@?api=1&map_action=pano&pano=6IBhRiT8PI44iunXmA_zGw&heading=180). The stepped plan and position by the landing favour 5617. The model takes four arched openings from the later seaward photograph. It mirrors one return, assumes a 2.86 m loggia depth and omits rooftop equipment. The house is distinct from Villa Apostolidi, the lost officers’ club by the memorial.

## The ice factory behind Poseidonio

The [diocesan history of the Isidoreio home](https://im-leka.gr/nea-anakoinoseis/isidoreio-ekklisiastiko-girokomeio-lerou-1960-2010-peninta-xronia-prosforas/) explains why the building in the [street view](https://www.google.com/maps/@?api=1&map_action=pano&pano=NeTIWu2qHoAiAVRRwgQzJg&heading=22) has three floors. The Italian ice factory occupied just the ground floor. Builders reconstructed it and added two storeys before the home moved from Platanos in October 1978. [Αθέατη Λέρος](https://atheatileros.com/to-palio-italiko-pagopoieio) records the operation of the plant and the distribution of ice by truck and boat.

Follow the projecting corner through the diocesan photographs of [1975](https://im-leka.gr/wp-content/uploads/2010/12/girokomio1975-2ea.webp), [1977](https://im-leka.gr/wp-content/uploads/2010/12/girokomio1977-546.webp) and [2010](https://im-leka.gr/wp-content/uploads/2010/12/girokomio2010-bda.webp). The paired balconies turn across the south end, then stop beside a recessed wing. The model follows the later coral fascia and grey piers. Its 9.90 m height, window spacing and depth of the recess are estimates. The surviving extent of the original walls is unknown.

## What remains open

[AIAL](https://www.aial.gr/ledilizia-militare-a-leros/) also describes older houses adapted for the command and the commander’s residence near the road to Merikia. [Kogiopoulos, p. 235](https://www.hippocratesfoundationlibrary.gr/files/books/selides_apo_ti_neoteri_istoria_tis_lerou.pdf#page=235) gives their sequence along the road. The [raised house with a dentilled cornice](https://www.google.com/maps/@?api=1&map_action=pano&pano=MelnB4bcF-V73skCTZc9XA&heading=276) at 46820 is a possible match for the latter. Neither account fixes both lots. A dated view showing the two together would help separate their histories.

[Leros Island](https://lerosisland.gr/en/listings/palazzina/) records two further blocks of four flats on Navarchou Ioannidi in 1940. [Αθέατη Λέρος](https://atheatileros.com/palatsina) provides a second view of the paired curved parapets and three horizontal rails studied in D8. The article discusses several housing groups. Its photograph carries no address. In the [street view west of the workers’ houses](https://www.google.com/maps/@?api=1&map_action=pano&pano=Y0gRcHhp6ujaoyKc2fD5Vw&heading=256), 32235 has a short solid balcony and two circular vents. Its neighbour 45855 has a faceted bay and a raised basement. Those observations cannot identify a matching pair of apartment blocks.
