# Ground, streets and floors near the two I.N.C.I.S. housing groups

**Found · layer 1 stays open.** No absolute heights enter the survey table. Neither visible plan identifies a bench mark, a tide level or a connection to mean sea level. Even a common zero for the two sheets remains unproved. The drawings describe design levels. Actual 1938 ground and floors remain unknown.

**One offset fails even without knowing zero.** The officers’ plan marks +3.60 and +2.60 on the lot outside type B, at pixels (435,390) and (481,373). The marks are roughly 8 m apart. Both select Copernicus row 313, column 370, at 7.09 m, counting from zero. That holds at all nine test positions. A single shift of that nearest sample leaves at least 0.50 m error at one mark, over the 0.30 m ground tolerance. The test cannot tell how the site changed.

## What the paper gives

- **Officers, grade C, found.** I.N.C.I.S., *Gruppo Case Ufficiali — Recinzione e Fognatura*, in [Eleni Raspollini, 2020](https://webthesis.biblio.polito.it/16504/), PDF page 44, printed 86, fig. 51, 1:200. The reproduction crops the right margin. Sheet 28 is the brief’s identification. The street margins beside A.1/B and opposite by A read +4.10 and +4.14. The side street by B and B.1 shows +3.29 and +3.30, the frontage at B.1 +2.69, and the far cross street about +2.48. The dashed pipe junction near (541,448) reads about +1.28 at the sewer bottom. Exclude this from ground levels. The standards’ land sheet disclosed two street end values and four officers’ floor labels. I excluded those six labels from the blind readings and calculations.
- **Petty officers, grade C, found.** [AIAL gallery](https://www.aial.gr/razionalismogallery2/), [image 25](https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-25.jpg), I.N.C.I.S. *Gruppo Case Sottoufficiali*, sheet 29, 1:200. Four street marks below the upper row, from left to right, read +5.xx, +4.xx, +4.xx, +4.xx. The decimal figures and floor marks run into neighbouring ink at 815 × 600 pixels. I retained only whole-metre intervals at clear exterior marks. Raspollini’s printed p. 89 locates the six houses.
- The script lists each spot by pixel centre from top left. The officers’ source is the 952 × 748 embedded image, PDF object 527. Printed hundredths describe the transcription. Allow a provisional ±0.10 m for small digit errors there, subject to re-reading. The original survey error, construction changes and vertical tie remain unbounded.

## Comparison with the modern surface

The entries are **nearest DSM minus paper**, in metres, before any datum adjustment. If a sheet zero lies at +Z m in EGM2008, subtract Z from that sheet’s differences. Vegetation, buildings, engineering changes, alignment and date remain mixed. The ranges include the sheet 29 whole-metre brackets. They exclude the separate digit allowance above.

| Marks | Count / distinct nodes | At fitted position | With position trials |
|---|---:|---:|---:|
| Officers’ street margins | 6 / 5 | +0.90 to +5.35 | +0.71 to +5.35 |
| Officers’ exterior lots | 17 / 11 | +1.38 to +6.27 | +0.81 to +6.27 |
| Petty officers’ street margins | 4 / 4 | −0.38 to +2.19 | −1.22 to +2.23 |
| Petty officers’ exterior lots | 7 / 7 | −0.26 to +3.19 | −0.26 to +3.19 |

Each plan was separately turned, scaled and shifted onto candidate Microsoft building centroids. With one house omitted in turn, the largest prediction differences were 4.57 and 11.55 m. OSM road intersections held out from fitting differed by 0.83 and 1.56 m for officers and 2.62 m for petty officers. The script rejects disagreement over 12 m, roughly half the finer DSM spacing. Positions serve only to select DSM samples. The trials shift each axis by zero or ±5 m and ±12 m respectively. The +3.29 and +3.30 marks can each select either 8.64 or 4.20 m. These trials do not bound all errors.

From this directory run `python3.12 -B heights.py` with NumPy, Pillow and Shapely. Controls test the equator and meridian, a known Float32 point GeoTIFF, a known planar transform and nearest-node selection before reading the island. The [Copernicus surface model](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) uses [EGM2008](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM.html). The local GLO-30 crop has point spacing 24.67 × 30.82 m. Sources also include [Microsoft Global ML Building Footprints](https://github.com/microsoft/GlobalMLBuildingFootprints) and [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The [Copernicus licence](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf) and source notices in `data/island/README.md` apply.

> produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved

> The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.
