# Leros and the bay of Lakki

Load these layers together in QGIS to see how Portolago sits on the north shore of the bay. The geographic layers represent the modern island. For a 1930s reconstruction, check the line of the quays and the location of individual buildings against period plans.

| File | Contents | Use |
| --- | --- | --- |
| [Leros](osm/leros.geojson) | One closed polygon, 2,234 positions | Shoreline of the main island |
| [Roads and paths](osm/roads.geojson) | 1,013 ways with their OpenStreetMap IDs and highway classes | Find a street or footpath |
| [Building footprints](microsoft/footprints.geojson) | 7,142 machine-detected polygons | Locate a candidate building before checking its outline |
| [Surface elevations](copernicus/leros-dsm.tif) | 540 × 540 floating-point samples | Shape the surrounding hills at landscape scale |

## Working in metres

The GeoJSON uses WGS 84 longitude and latitude in degrees. The GeoTIFF uses the same horizontal reference (EPSG:4326). For a local scene, reproject all layers to WGS 84 / UTM zone 35N (EPSG:32635), then subtract the same easting and northing from every layer. Record the origin and any rotation in the scene notes. The projected grid gives approximate ground distances. Individual Blender models can have their own origins and orientations.

The surface model uses orthometric metres above EGM2008 (EPSG:3855). One arc-second here spans roughly 25 m east–west and 31 m north–south. Buildings and vegetation can affect the elevations. Use a surveyed level for a doorstep, quay edge or street gradient.

## Sources and terms

The following terms apply separately to their respective layers. Preserve the source notices when sharing the data or publishing work based on it.

### Coast and streets

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Both GeoJSON files in `osm/` are available under the [Open Database Licence 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Credit the contributors and retain the licence link. The share-alike terms cover derivative databases.

An [Overpass](https://overpass-api.de/api/interpreter) extract dated 14 September 2026 at 07:58:36 UTC supplied the coastline and roads. The project joined coastline ways in UTM zone 35N to form a polygon for the main island. This export converts it back to longitude and latitude. The road layer retains every way with a `highway` tag from the extract. It includes tracks, steps and service roads. Road width and access are undetermined.

### Building footprints

[Microsoft Global ML Building Footprints](https://github.com/microsoft/GlobalMLBuildingFootprints), Greece, quadkey 122100332, [13 August 2026 release](https://bfppub.z5.web.core.windows.net/2026-08-13/global-buildings.geojsonl/RegionName=Greece/quadkey=122100332/part-00152-110f5303-ff85-4c71-a2bf-c6070024fec8.c000.csv.gz). The [CDLA Permissive 2.0 licence text](microsoft/CDLA-Permissive-2.0.txt) accompanies this layer. Include it with any redistribution.

The project selected detections using the OpenStreetMap island outline above with a 30 m margin. This export converts the resulting UTM polygons to WGS 84 coordinates. Use `source_line` to match the project's building references in this tile. For example, 3222 identifies a detection at the market. The original outline is approximate. The source provides no usable heights for any of these detections. The `confidence` field gives the model score rounded to six decimal places. A score of −1 means unavailable. The release date gives no construction or survey date.

### Surface elevations

[Copernicus DEM GLO-30](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM), [N37 E026 source tile](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N37_00_E026_00_DEM/Copernicus_DSM_COG_10_N37_00_E026_00_DEM.tif), [licence](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf). The crop preserves the source cell grid and values. To reproduce the crop from this tile with GDAL, run

```sh
gdal_translate -srcwin 2700 2808 540 540 -co COMPRESS=DEFLATE -co PREDICTOR=3 -co TILED=YES Copernicus_DSM_COG_10_N37_00_E026_00_DEM.tif leros-dsm.tif
```

> produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved

> The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.
