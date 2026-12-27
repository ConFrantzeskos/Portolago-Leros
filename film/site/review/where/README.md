# From the Black Sea to a narrow way in

[Play or scrub the chart](index.html) · [See it in the cut](../films/board/main/index.html#3) · [Open the page study](../ideas/page/index.html#where) · [What needs an introduction](stranger.md)

Keep the sound of wind in the reeds. A line from the Black Sea comes through the Dardanelles. Below Leros the sea opens towards Alexandria, the Suez Canal and Haifa. Pass the islands along the coast of Turkey. Almost at the last moment the two headlands part. There is room beyond them for a fleet.

**Study for cue 03.** The move takes 26 seconds from 00:18 to 00:44. Go straight to [the islands](index.html?t=.38462) or [Leros](index.html?t=.73846). The [Bay button](index.html?t=1) goes straight to the two headlands. Press Space to play or pause, arrows to change views, Home or End for the limits. On the time line use left and right for a second at a time, with Shift for a tenth. The reader starts still. Antigravity’s [E53 captions for the film and page](https://github.com/ConFrantzeskos/Portolago-Leros/blob/e95c546788986d895c8df5825bd93a745292c6b0/film/site/review/copy/where.md) are available in English, Italian and Greek for review. Their 420 m width and town figures remain on hold pending independent checks.

On the film board the chart takes the full player width. The page keeps the panel. Each glide eases into a steady change of scale and eases out to a pause. The crossing to Turkey appears at 8.8 seconds into the move. At 21 seconds the red span joins the two headlands. The distance to the quay comes last, at 23.7 seconds.

## Reading the distances

- **34 km** from the bay to the nearest coast of Turkey on the Bodrum peninsula. This is a direct distance. The eight red links across the wider sea suggest connections. They record no particular voyage and cannot be used for navigation.
- **2.9 km** from the entrance to the quay, from [the chart brief](../briefs/where.md). The direct distance from the midpoint of the new span to the existing approximate locator rounds to the same figure. The old guide line crossed a modern pier and has been removed.
- **The outline of Leros is modern.** The chart carries no date. The caption dates the reference to Haifa in Palestine under British mandate. The historic shoreline awaits layer 2.

## Bay entrance

**Open discrepancy.** The brief gives about 420 m. On the supplied modern OpenStreetMap ring the shortest crossing from the spit to the southern head measures 457.89 m, about 38 m wider. The page rounds the modern measurement to 460 m. The film shows the span alone. The historic width needs an independent source.

[Pack the chart](#how-the-sheet-was-made) to repeat the measurement. Before simplification, [pack.py](pack.py) takes the facing stretches of the ring and scales longitude by the cosine of 37.113° N. The closest pair runs from a point on the edge between vertices 688 and 689 to vertex 1062, numbering from zero. The endpoints in longitude and latitude are (26.82751472, 37.11399752) and (26.83128090, 37.11118030). The script checks that the interior of the span is water, that its ends remain on the drawn outline and that neither is a clipping point. It uses the same great-circle distance as [make.py](make.py). The decimals document the calculation. They tell us nothing about the accuracy of the underlying map.

**Fourth view held at layer 4.** The proposed comparison uses the Eiffel Tower laid beside the centre. The [tower’s own figures](https://www.toureiffel.paris/themes/custom/tour_eiffel/assets/Fiches/EN/en_10_la_tour_en_chiffres.pdf#page=1) give 312 m at inauguration. Draw it at the same scale only when the length of the centre can be checked on the locked base. This version contains no town plan, model coordinates or aerial substitute.

## How the sheet was made

[Sea](sea.geojson) by [make.py](make.py) from [Natural Earth](https://www.naturalearthdata.com/), 1:10 million, public domain. The outer margins come from the same land data in [World Atlas 2.0.2](https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/land-10m.json) so the coastline continues across a wide screen. There are 150 supplied polygons before the clipped edges are replaced. The detail of the island is from [the supplied outline](../../../../data/island/osm/leros.geojson), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The simplified island outline is available in [the offline data](chart-data.js) under the same licence.

Use Python 3.12 and Shapely 2 from this directory. Run `python3.12 -B pack.py /path/to/land-10m.json` with that World Atlas file. [lanes.py](lanes.py) checks island labels, distance rounding and the crossings. [pack.py](pack.py) checks the links against the extended coast too. The browser uses a local rectangular projection centred on the bay. All three readers share [one drawing](chart.js) and load their data locally.

**State.** B for measurements on a modern outline, D for indicative links and E for the move. Checked against the supplied distances and the land mask. The projection and the precision of the sources limit what we can read. No layer of the town is verified by this chart.
