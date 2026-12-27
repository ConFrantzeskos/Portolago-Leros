# From the Black Sea to a narrow way in

[Play or scrub the chart](index.html) · [See it in the cut](../films/board/main/index.html#3) · [Open the page study](../ideas/page/index.html#where) · [What needs an introduction](stranger.md)

Keep the sound of wind in the reeds. A line from the Black Sea comes through the Dardanelles. Below Leros the sea opens towards Alexandria, the Suez Canal and Haifa. Pass the islands along the coast of Turkey. Almost at the last moment the two headlands part. There is room beyond them for a fleet.

**Study for cue 03.** The move takes 26 seconds from 00:18 to 00:44. Go straight to [the islands](index.html?t=.47) or [Leros](index.html?t=.71). Let the move finish [inside the bay](index.html?t=1). Press Space to play or pause, arrows to change views, Home or End for the limits. On the time line use left and right for a second at a time, with Shift for a tenth. The reader starts still. Captions await Antigravity’s review, then Italian and Greek.

## Reading the distances

- **34 km** from the bay to the nearest coast of Turkey on the Bodrum peninsula. This is a direct distance. The eight red links across the wider sea suggest connections. They record no particular voyage and cannot be used for navigation.
- **About 420 m** across the entrance and **2.9 km** from there to the quay, from [the chart brief](../briefs/where.md). The red points are locators. The line into the bay marks the direction of travel. Its length on screen is indicative. No position for a wall, street or building comes from it.
- **1938** applies to the place labels. The outline of Leros is modern. The words distinguish Haifa in Palestine under British mandate in 1938 from Haifa in Israel today. The period interpretation is under review.

**Fourth view held at layer 4.** The proposed comparison uses the Eiffel Tower laid beside the centre. The [tower’s own figures](https://www.toureiffel.paris/themes/custom/tour_eiffel/assets/Fiches/EN/en_10_la_tour_en_chiffres.pdf#page=1) give 312 m at inauguration. Draw it at the same scale only when the length of the centre can be checked on the locked base. This version contains no town plan, model coordinates or aerial substitute.

## How the sheet was made

[Sea](sea.geojson) by [make.py](make.py) from [Natural Earth](https://www.naturalearthdata.com/), 1:10 million, public domain. The outer margins come from the same land data in [World Atlas 2.0.2](https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/land-10m.json) so the coastline continues across a wide screen. There are 150 supplied polygons before the clipped edges are replaced. The detail of the island is from [the supplied outline](../../../../data/island/osm/leros.geojson), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The simplified island outline is available in [the offline data](chart-data.js) under the same licence.

Use Python 3.12 and Shapely 2 from this directory. Run `python3.12 -B pack.py /path/to/land-10m.json` with that World Atlas file. [lanes.py](lanes.py) checks island labels, distance rounding and the crossings. [pack.py](pack.py) checks the links against the extended coast too. The browser uses a local rectangular projection centred on the bay. All three readers share [one drawing](chart.js) and load their data locally.

**State.** B for measurements on a modern outline, D for indicative links and E for the move. Checked against the supplied distances and the land mask. The projection and the precision of the sources limit what we can read. No layer of the town is verified by this chart.
