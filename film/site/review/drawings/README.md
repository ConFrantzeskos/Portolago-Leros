# Portolago · Four drawings

The ink in these sheets follows the fitted town, circa 1938. Heavy lines mark a cut through the fabric. Red marks the viewing direction and the dimensions. Each original is an SVG with its own drawn lettering. The PNG beside it is 2880 × 1800.

| Sheet | Original | Picture | What to look for |
| --- | --- | --- | --- |
| I · Mercato | [SVG](mercato.svg) | [PNG](mercato.png) | The court roof climbs in rings. The stair winds behind the face of the clock. |
| II · Infermeria | [SVG](infermeria.svg) | [PNG](infermeria.png) | Winter light slips under the porch and crosses the hall floor. |
| III · Cinema Teatro e Albergo Roma | [SVG](cinema.svg) | [PNG](cinema.png) | Follow the projector beam over the two tiers of seats. The hotel rooms appear beyond the stage. |
| IV · Portolago | [SVG](portolago.svg) | [PNG](portolago.png) | Seen from the north-east, the curve of the quay brings the base and town together. |

## Evidence and interpretation

**I · The clock tower.** A–A cuts the tower and the court on one plane. The drawing projects directly onto that plane so the cut through the paving is level. The eye sits to one side to show both the dial and the stair. The height of 19.80 m runs from court level to the top of the projecting structural roof plate. It excludes coping and rods. The dial and hands are the model's. The ground plan follows the fitted building. The earlier [plan](../../archive/market-plan.jpg) gives 18 m across the columns and 12 m across the inner circle in the [transcription](../../../../data/market/dimensions.csv). Those are design figures. See also the [side elevation](../../archive/market-side.jpg) and [photograph of 1936](../../archive/market-1936.jpg).

**II · The stair hall at Gonià.** In the [east bay](../../../../pipeline/vision/hospital.py) the hall floor is at +0.49 m, the landing at +4.20 m. The section shows the difference of 3.71 m. The model infers 21 risers. Its reference for the hall is the series *lakki-70* to *lakki-79*. The study uses the same 7 January 1939 and 08:18 local solar time as its winter view. The [solar calculation](../../../../pipeline/vision/light.py) gives an elevation of 10.8°. The gold shapes on the floor are the projection of the glass openings after subtracting the shade of the porch, frames, structure and fittings in the bay. This is a local study of direct sun. Weather and obstructions beyond the bay are unknown.

**III · Two planes through one block.** B–B runs from the curved street front through a projector aperture to the back of the stage. There it steps sideways into the wing of the hotel. The inset shows the change of plane. The overall 43.16 m is the distance between the cinema walls on that line in the fitted model. The two buildings retain their different ground levels. The beam joins the aperture to the screen, both inferred as described in [the cinema study](../../../../pipeline/vision/cinema.py). Compare the [entrance drawing](../../archive/cinema-door.jpg), the [hotel photograph](../../archive/albergo-roma.jpg) and the [hotel study](../../../../pipeline/vision/hotel.py).

**IV · The town.** All 34 built site groups keep the model's world coordinates. This includes all the Via Querini rows, the Casa del Balilla and the officers' club. The club's location is tentative. The two unrealised schemes with no site here, the ginnasio and the airmen's buildings, stay out. See [the historical distinctions](../../../../pipeline/vision/unbuilt.py) and the [aerial photograph](../../archive/aerial.jpg). The projection looks south-west from 27.5° above the horizon. North falls towards the lower right. Both scales apply along the horizontal of the sheet. The lower bar divides the [760 m between the school and naval hospital](../briefs/where.md) into ten approximate minutes on foot. It represents the straight distance between the buildings. The time to follow a particular street route is unknown. Roads and quays are simplified from the [street network](../../../../pipeline/vision/streets.py) and [town construction](../../../../pipeline/vision/town.py). The light contours follow smoothed heights of the model ground. The lines in the water echo the quay and give no depth information.

All section dimensions are model readings in metres. The number of decimal places expresses the drawing convention. The actual construction tolerances are unknown. The section planes, ink colours, flat tones and lettering are contemporary choices.

## How the drawings are made

[The extractor](take.py) reads selected mesh coordinates, world transforms and material names without saving a scene. [The drawing script](plates.py) intersects the triangles with the section planes. It uses [a two-dimensional visibility mask](visible.cpp) to merge visible areas into closed vector outlines. The [lettering](letters.py) uses strokes and circular arcs. The SVGs have no embedded pictures, raster filters or external font dependencies.

On the drawing machine, start at the repository root. The first command reads the locally held town model parcel by parcel. Add `--again` after changing the model to refresh cached parcels. The second command uses Python 3.12 with NumPy, Shapely, OpenCV, PyMuPDF and a C++17 compiler. Add `--proof` for half-size previews in the working area.

```sh
../bl/bin/python film/site/review/drawings/take.py market hospital cinema hotel others ground
python3.12 -B film/site/review/drawings/plates.py market hospital cinema town
```

## Map credits

Road data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The model's ground derives in part from the [island elevation data and source notices](../../../../data/island/README.md#surface-elevations).

> produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved
>
> The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.
