# The kerbs in the middle of town · 7a

**Found, 2 January 2027.** Codex read the street-facing edge in the [1940 print](../../../archive/aerial.jpg) and examined the 10 August 2024 GeoEye-1 tiles before seeing any proposed kerb positions. [The readings](kerbs.csv) give pairs of samples. [The pixels](kerbs-pixels.csv) identify each point and its source. A pair on a bend gives two observations, with no claim about the line between them.

The 1940 print yields 46 marks across the 13 items, four on each bend and two at the visible limits of each straight. The 30 modern marks cover nine items. The modern photograph shows a paving boundary. Continuity of the 1938 stone is unknown in every case. Treat dates separately.

## Where to look

Line numbers include the header of kerbs.csv. A dash means the modern view cannot distinguish the particular kerb. A name identifies a run by its surroundings.

| Run | 1940 | 2024 | What the photographs show |
|---|---|---|---|
| North block | 2–3 | 25–26 | The old band turns from the market side towards the island. Cars interrupt the modern south frontage. |
| Upper shops | 4–5 | 27–28 | Inside of Via Querini and the turn into the avenue. The modern return is hidden among parked vehicles. |
| Lower shops | 6–7 | 29–30 | The pale strip turns from the waterfront to the avenue. |
| Market | 8–9 | 31–32 | Outer corners and east side. Cars and the light pavement make the present south edge uncertain. |
| Hotel and cinema | 10–11 | 33–34 | Two separate pieces. The second line outside the cinema columns might be a step. The modern seaward turn is clearer. |
| Post office | 12–13 | 35 | The seaward wing of the town hall. Just a short strip of the modern frontage is clear of cars and trees. The open ground has changed. |
| Customs north | 14 | — | The short straight visible between the shadow of Customs and the Balilla roof. The modern view puts a building and shadow across this gap. |
| Side street south | 15–16 | — | The return beside Balilla and the street edge running to the bottom of the print. The modern corner is in shade. |
| Side street north | 17–18 | — | Opposite lip of the same lane, then the garden corner towards the palm. A modern rounded building, shadow and pale paving merge at this turn. |
| Customs sea | 19–20 | — | A faint turn at the left margin, below the pole and outside the roof. Its short visible arc makes identification weak. The present junction has an island and parked vehicles. |
| Planted island | 21–22 | 36–37 | The diagonal and the avenue side meet at a round nose. The modern planted strip and paved surround have changed shape. |
| North street | 23 | 38 | Far side beyond the lane, towards the northeast junction. Trees leave two short windows in the modern view. |
| North street west | 24 | 39 | Far side above the market up to the lane. A pale garden edge runs close to the kerb. |

## How to recover a reading

- **Earlier Codex work.** The origin column cites physical lines of [codex.csv](../codex.csv) for 24 period and eight modern marks. Their pixels stand as read. I discarded the old trial ground registration of the print. For new picks I looked at the enlarged raw image with pixel ticks along its margins. Some existing marks sit on the pale band whose road edge is being sought. Kerb and gutter can merge at this scale.
- **1940, grade A.** Pixels run right and down from the upper left of the 1610 × 1064 print. I used the camera at `sources.oblique_1940.camera` in `pipeline/vision/canon/frame.toml` with `pipeline/engine/photogrammetry.py`’s `ray_to_z`. The common 1.20 m plane is an assumption. No height was read, so the height field is blank. Raising the plane by 0.50 m moves these points 0.59–1.50 m horizontally. The camera calibration is shared. A second reading on this print gives one photographic witness.
- **2024, grade B.** Esri World Imagery, Vantor GE01, zoom 18, tiles x 150625–150627 and y 101913–101914. Divide x and y by view_scale to get native pixels from the northwest corner of tile 150625,101913. The earlier [Codex method](../codex-methods/survey_streets.py) used a threefold enlargement. Convert global tile pixels by inverse Web Mercator and `pipeline/atlas/grid.py`’s `utm`. Positions are local to this very image. Its quoted 5 m absolute accuracy on Earth is separate.

## How much the points can say

The doubt is my conditional nineteen-in-twenty allowance in metres for the visible feature on the local grid. It is an estimate. Whether that feature is the original stone is a separate question. A weak identification cannot settle a position.

1. I allowed a box on both pixel axes. In the print I used three pixels on a clear band and four at difficult edges. On GeoEye I used two native pixels for the clearer curves, three at broken edges and four where trees or cars leave little room.
2. For the print I took the largest horizontal shift across all eight combinations of box corners and low or high plane. I allowed half a metre each way near the square and waterfront, one metre by the market and the garden, and up to 1.5 m farther inland. These are sensitivity ranges chosen without surveyed street heights. The modern box has four corners on the image grid.
3. I added 1.50 m on the print for the shared camera, using the frame’s 0.60 m scatter as a per-axis scale and rounding the two-dimensional 95% factor up to 2.5. I added 0.55 m on both dates for ambiguity across the pale band, which can include the gutter described in [the streets sheet](../../../../../pipeline/vision/standards/streets.md). Each point rounds up to the next tenth of a metre. Each pair carries its larger allowance.

The allowances presume the stated height range and camera scatter. Without measured ground heights the print cannot establish a half-metre position. Points in the same image share errors. More points along one band cannot remove them.

**Checks.** A known 45° centre ray met the expected ground point. An introduced one-pixel error moved it by more than a metre in that test. Every period hit returned to its own source pixel. The grid ruler's planted marks missed by at most 0.007 m. Each reused modern coordinate was reproduced within 0.01 m. These are tests of conversion only. Independent comparison and a check of local levels remain with the survey team.

## Additional hotel pair · 2 January 2027

Line 40 of kerbs.csv and lines 78–79 of kerbs-pixels.csv add two 1940 marks, giving 48 period marks in all. After the first pass the reviewer asked for the seaward lip. I had no proposed coordinates or overlay. In the raw print the narrow bright strip runs from below the palm to where the cinema roof hides it. I took the first clear rise from the square onto the pale strip, moving right from the sea at rows 207 and 231. The darker walk separates it from the hotel wall. The cinema roof and foreground shops hide the continuation around the seaward end. These two samples share the strip on line 10 and its camera. They leave the possible step on line 11 unresolved. The same plane and allowances apply.
