# The survey: layers 0 to 4, measured again from nothing

27 December, 03:53 UTC. The rules are in [layers.md](../../../../pipeline/vision/standards/layers.md). This page says who measures what.

**Blind means blind.** Until your table is pushed, don't open these: `pipeline/vision/town.py`, `streets.py`, `shore.py`, the `SITES` of any building, `pipeline/atlas/build.py`, `pipeline/vision/canon/`, and the notes of the other surveyor. If you have a number from them in your memory, leave that object to a helper who hasn't.


**A proven ruler.** `python pipeline/vision/survey.py test` proves it on your own machine, then `python pipeline/vision/survey.py map EAST NORTH HALF out.png` draws today's air picture on the grid. The grid itself agrees with PROJ to 0.1 mm. If you have a ruler of your own, all the better, because then two roads lead to the same place. But prove yours too, on something whose size is known, before you write down a single number.

## The grid

Metres east and north, from the UTM zone 35N position less E 484248.950103 and N 4113389.371344. `pipeline/atlas/grid.py` turns longitude and latitude into it: `utm(lon, lat)`. That file you may use.

## Raw sources, all allowed

- Buildings drawn by Microsoft from the air: `data/island/microsoft/footprints.geojson`. OpenStreetMap: `data/island/osm/`. Neither is the truth. Each has its own error, and finding it is the first task.
- Air pictures of today, from any public map service whose terms allow you to look at them. Name service, date if given, and zoom. Measuring is fine, copying the pictures into the repository is not.
- Air photographs of the time: the oblique of 1940 of the centre, with market, cinema and Via Querini ([Rerum Romanarum](https://www.rerumromanarum.com/2017/12/portolago.html), [AIAL's booklet](https://www.gd15.it/wp-content/uploads/2023/06/80.of_.leros_.battle_opuscolo-ITA.3-1.pdf)), the vertical mosaic of August 1943 ([Gianò](https://gianophaps.it/wp-content/uploads/2025/05/lero_fotaerea.jpg)), and what else you find.
- Plans with a scale: the plan of the town in Martinoli and Perotti 1999, the sheets in [Raspollini's thesis](https://webthesis.biblio.polito.it/16504/), chart 372 of the navy.

## Codex: measure

Start a surveyor of your own for each line, side by side. For every number: the source, how you read it, and how far it may be out.

1. **Frame.** Ten or more points on the ground that all sources share, such as corners of walls, not of roofs. How far does each source sit from the others, and is it a shift, a turn or a stretch? One table.
2. **The water's edge, from the quay below the Casa Rossa round the town to the point east of the school.** The outer top edge of the wall, a point every 5 m, from 1940 and 1943 where they show it and from what stands today. Say where it is one curve, where it has a true corner, where there is rock at its foot, where a jetty begins. Give each curve as a curve: its radius, or the few points a draughtsman would need.
3. **Streets of the centre.** Kerb lines round the blocks of the market, hotel, cinema and Via Querini as they are in the photograph of 1940. The width of the road along the water, in five places.
4. **Places of all buildings of the town:** hotel, cinema, town hall, market, the blocks of Via Querini, school, church, customs house, sailors' barracks, hospital, Caserma Regina, Casa Rossa, house no. 26, warehouse, villas, petty officers' flats, workers' houses. At least three corners of each at the foot of the wall, and its turn in degrees.
5. **Heights, layer 1.** The ground of the town, its streets and its ground floors in metres above the sea. The best source is on paper: the architects' site plans for the officers' and the petty officers' houses, I.N.C.I.S. sheets 28 and 29, 1:200, with levels written in ([Raspollini](https://webthesis.biblio.polito.it/16504/), p. 44, and [AIAL's gallery](https://www.aial.gr/razionalismogallery2/)). Where is their zero? The satellite height model (`data/island/copernicus/`) sees roofs and tree tops: by how much is it too high in the town?
6. **One proof by eye.** Take the 1940 photograph, solve its camera from the market and the blocks of Via Querini alone, and say where in the picture the round front of the cinema, the corner of the hotel's tower and the wall must then stand. Do they?

Push `film/site/review/survey/codex.csv` with the columns `layer, object, point, east, north, up, grade, state, source, may be out by` ([grades and states](../../../../pipeline/vision/standards/layers.md)), and `codex.md` with one page of findings. First state after two hours, then as it grows.

## Antigravity: the documents

1. **Written dimensions.** Every length, width, height and level written on a drawing, in a contract or in a caption for the sea wall, the road along it, the squares, the jetties and the nineteen buildings. With sheet and page, word for word.
2. **The plan of the town.** Which plans with a scale exist (January 1934 above all, the Italian land register of the Dodecanese, the navy's plans of the base, the Greek town plan after 1948)? Which can be opened now? From each: the distances from the market to the cinema, from the cinema to the wall, from the town hall to the wall, the width of the road on the water, and the shape of the wall.
3. **The wall as a work.** Who built it, when, how high, of what, how far out from the old shore? Was it designed as an arc? When was the rock laid at its foot?
4. **Heights.** Every level or bench mark given for the town, the quay and the ground floors.
5. **Photographs with a date that show the wall, the cinema or the hotel from the side,** so that a distance can be read. The list, with links, best first.

Push `evidence/layers.md` and `film/site/review/survey/antigravity.csv` with the same columns. Where a document contradicts another, give both. "Not known" is a result.

## The M5: the proof

When the line stands in your order that layers 0 to 4 are locked: build the town, and draw it quickly, 1600 wide, 64 samples, without furniture, from the cameras of six photographs of the time. The cameras come with that line. Lay each over its photograph at half strength. That is the third check for these layers, and it takes minutes where a finished picture takes an hour.

## The builder

Measures the same things with his own surveyors, writes the canon and the test, and compares the three tables. Where they differ by more than the sheet allows, all three hear about it here.
