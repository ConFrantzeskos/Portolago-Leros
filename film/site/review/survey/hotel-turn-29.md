# The kerb below the hotel tower · 29 December

**Hold the bend.** The model turns because the hotel wall steps back. The strongest dark trace in the right place crosses the bend without an equivalent step. The print cannot settle its position to a stone's width. I would leave the street alone while the levels on the square are in question.

[Hotel photograph](../../archive/albergo-roma.jpg) · [Antigravity's reading](../evidence/whole-29-antigravity.md) · [98 sections through actual stones](hotel-stones-29.csv) · [129 columns on the photograph](hotel-bands-29.csv)

## Where our line turns

In [streets.measured](../../../../pipeline/vision/streets.py#L59) a strip 3 m wide follows the building. On the hotel sheet the wall changes from y−2.64 to y−4.20. The outer faces of the stored kerbstones lie at y+0.364 and y−1.196 on the two straight runs. That 1.56 m change repeats the building exactly. Rounding the join preserves the two straights. This part of the kerb depends on the width rule. It is separate from the measured curve at the cinema.

On the camera's own print the foot runs right to x1564.1 y1010.3 at E2715.610 N−3902.874, then left to x1556.3 y1008.1 at E2716.247 N−3902.098 before going right again. At x1560 the foot crosses the column three times. The top doubles back from x1562.5 to 1554.7. A single reading at x1574 misses this return.

## Which line on the print?

The image has a nearer dark band along its lower margin. It gets farther from the projected kerb towards the right. A fainter band passes just below the white arcade and strengthens on the right. To keep the two apart, take the darkest three-row centre relative to **both** shoulders eight rows either side, in fixed strips y993–1014 and y1021–1043. Average 21 columns. A low contrast reading can be grain. Do not use a minimum on a search limit as an edge.

| x | Upper band y | Lower band y | Model top to foot y |
|---:|---:|---:|---:|
| 1450 | 1007 | 1034 | 1007.7–1016.8 |
| 1545 | 1004 | 1038 | 1003.7–1012.6 |
| 1560 | 1005 | 1038 | 998.6–1011.6 |
| 1575 | 1006 | 1040 | 997.9–1006.2 |
| 1650 | 1002 | 1041 | 995.1–1003.1 |
| 1770 | 1002 | 1042 | 990.5–998.2 |

The upper band moves **down** one to four rows between x1545 and 1575 with windows of 9, 15, 21, 33 and 45 columns. The model top and foot both move **up** about six. The trace can fit within the face at both ends only by moving from the top towards the bottom. I would reject a claim to see that bend. Farther to the right the upper band also falls a few pixels below the foot. I cannot tell whether the dark part there is a shadow or the face of the stone.

## Why this still leaves room for a turn

Extend each straight through the same column, x1560, at height +0.856. They land at y1012.11 and y1007.47. A full **1.56 m in plan gives 4.65 pixels**. At +0.936 the difference is 4.38 pixels. The 13 cm face of a stone spans about 8.5 pixels. Moving from foot to rim costs more in the photograph than the whole change in plan. A vertical pixels-per-metre scale cannot give the distance to move a kerb across the ground.

On `square` those same two feet project at (431,358) and (447,358), across the people and cars. I see a dark edge continuing beyond them but cannot follow both ends of the return. On `air-1940` a nearer roof hides the continuation. On `hotel-cinema-1940s` the left limit of the picture cuts the relevant stretch and there is rubble. In the two modern views the open apron has changed. The more useful next test is the change of height between the outer plinth and the pavement on `square`, under one local zero.

## Repeat

Use [hotel_stones_29.py](codex-methods/hotel_stones_29.py) on the [whole town of 349](backs-29.md) with the project Blender Python. Supply the blend and an output CSV. The script takes the foot and the end of the rounded nose straight from the mesh and checks the section height and continuity. Use [hotel_bands_29.py](codex-methods/hotel_bands_29.py) with ordinary Python, the first CSV, a second CSV and optionally a local JPEG for the bench drawing at five times. All columns above are in the original camera coordinates.
