# Leros and the bay of Lakki

Open the four layers together in QGIS to find Portolago on the north shore of Lakki Bay. They show the island today. To reconstruct the 1930s waterfront, check quays and buildings against period plans.

| File | Contents | Use |
| --- | --- | --- |
| [Leros](osm/leros.geojson) | One closed polygon, 2,234 positions | Shoreline of the main island |
| [Roads and paths](osm/roads.geojson) | 1,013 ways with their OpenStreetMap IDs and highway classes | Find a street or footpath |
| [Building footprints](microsoft/footprints.geojson) | 7,142 machine-detected polygons | Locate a candidate building before checking its outline |
| [Surface elevations](copernicus/leros-dsm.tif) | 540 × 540 floating-point samples | Shape the surrounding hills at landscape scale |

## Working in metres

The GeoJSON files and GeoTIFF use WGS 84 longitude and latitude in degrees (EPSG:4326). To work in metres, reproject all layers to WGS 84 / UTM zone 35N (EPSG:32635). For a local scene, subtract the same easting and northing from every layer. Record the origin and any rotation. The projected grid gives approximate ground distances. Check each Blender model’s origin and orientation before combining scenes.

Elevations are orthometric metres above EGM2008 (EPSG:3855). At Leros, one arc-second spans about 25 m east–west and 31 m north–south. Buildings and vegetation can affect a reading. For a doorstep, quay edge or street gradient, use surveyed levels.

## Sources and terms

Each layer has its own terms. Keep the source notices when sharing data or publishing work based on it.

### Coast and streets

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Both GeoJSON files in `osm/` are available under the [Open Database Licence 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Credit the contributors and retain the licence link. The share-alike terms cover derivative databases.

The coastline and roads come from an [Overpass](https://overpass-api.de/api/interpreter) extract dated 14 September 2026 at 07:58:36 UTC. We joined the coastline ways in UTM zone 35N to form the main island polygon, then converted it back to longitude and latitude.

The roads layer includes every way tagged `highway`, from service roads to tracks and steps. Road width and access remain undetermined.

### Building footprints

[Microsoft Global ML Building Footprints](https://github.com/microsoft/GlobalMLBuildingFootprints), Greece, quadkey 122100332, [13 August 2026 release](https://bfppub.z5.web.core.windows.net/2026-08-13/global-buildings.geojsonl/RegionName=Greece/quadkey=122100332/part-00152-110f5303-ff85-4c71-a2bf-c6070024fec8.c000.csv.gz). The [CDLA Permissive 2.0 licence text](microsoft/CDLA-Permissive-2.0.txt) accompanies this layer. Include it with any redistribution.

We selected detections within the OpenStreetMap island outline plus a 30 m margin and converted the UTM polygons to WGS 84. Use `source_line` to match references within this tile. For instance, 3222 identifies a detection at the market.

The outlines are approximate. The source supplies no usable heights for these buildings. The `confidence` field gives the model score to six decimal places. A score of −1 means unavailable. Construction and survey dates remain unknown.

### Surface elevations

[Copernicus DEM GLO-30](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM), [N37 E026 source tile](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N37_00_E026_00_DEM/Copernicus_DSM_COG_10_N37_00_E026_00_DEM.tif), [licence](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf). The crop keeps the original cell grid and values. To reproduce it with GDAL, run this command on the source tile.

```sh
gdal_translate -srcwin 2700 2808 540 540 -co COMPRESS=DEFLATE -co PREDICTOR=3 -co TILED=YES Copernicus_DSM_COG_10_N37_00_E026_00_DEM.tif leros-dsm.tif
```

> produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved

> The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.
