# The western shore of Lakki Bay

Codex read [nine original marks and three additions](coast-west.csv) on 2 January 2027. I followed the visible contact between continuous land and water on Esri World Imagery. The project calls this coverage 2024. The tiles served by [the ruler](../../../../../pipeline/vision/ruler.py) carry no independent exposure date. This is one modern witness. It cannot establish where the shoreline stood in 1938.

| Reach | What I could distinguish |
|---|---|
| Punta Cazzuni to Merikia, C1–C3 | At the point I followed the pale ledge below the small roof. A fainter ridge continues under water. C2 is on the low spur south of a narrow beach. C3 stops at the projecting shelf above a detached rock. |
| Merikia beach, M1–M3 | The road skirts the western bend. I read the water below it, then the pale sand edge between trees and the eastern strip before the straight apron. Sand, shallow water and possible road fill weaken all three. I cannot establish a fixed beach position from this picture. |
| Merikia towards Gonia, G1–G3 | I passed over the pier and took the bright southeast corner of the next headland. At G2 a dark gap may separate a pale rock from the mainland. I kept the inner edge. G3 is on the shelf below the turn in the road, short of the built frontage. |

**Coverage.** M4, G4 and C4 occupy lines 11–13. The original rows are unchanged.

- C1 faces the open sea below the cape road. Follow that road west to the elbow and turn north inside the bay. The three bay-side marks are C4, C2 and C3. C4 lies on the east-facing ledge just south of the pointed rocks. A green fringe obscures the waterline.
- M1 marks the road approach. Along the main sand arc from west to east use M4, M2 and M3. M4 is below the gap in the trees, where wet sand fades into green water.
- G1 marks the change of direction on the headland. After rounding it, follow G4, G2 and G3 towards Gonia. G4 lies at the foot of the pale east-facing ledge.

I froze each batch of marks before converting it. Each zoom 18 tile starts at its upper left edge with u and v zero, increasing right and down. I inverted the ruler's `pixel_of` at (256x + u, 256y + v), then used its `utm`. The ruler's planted test missed by at most 0.007 m. All twelve unrounded positions returned within 0.001 pixel.

The 19-in-20 doubts are for reading this edge within the image grid. They allow 5–10 pixels for blur, shadow, wet rock and ambiguous water colour at 0.477 m per pixel, plus 0.01 m for conversion, rounded up to 0.1 m. They exclude absolute satellite registration, changes in water level and later alterations. No earlier shoreline or model position entered the readings.
