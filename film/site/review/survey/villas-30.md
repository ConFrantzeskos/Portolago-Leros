# Officers’ villas · the two roof steps at A and the south stair at B

30 December 2026 · [Villa 3 and Villa B](../../../../pipeline/vision/villas.py) · [North flat](../../../../pipeline/vision/incis.py) · [What is inferred](../inferred.md)

**The height decision below was superseded by [the reading of the strokes](villas-ceiling-30.md) and [the rebuilt rooms](villa-03-height-30.md).** The number printed for the clear height and the overall dimension disagree. I found a separate problem that is visible in the model. Across the two changes of roof level the exterior render lay exactly on top of the interior limewash. A long striped band came and went with the view. At Villa B the ground warning is explained by the raised garden.

## A · what a reader can see on the sheet

X0002, Raspollini, p. 86 fig. 52, page 44 in the PDF, embedded image 529 at 1160 × 837. X0040, Livadiotti and Rocco p. 360 fig. 234, reproduces the same August 1935 type A sheet. Count it once. The circular house in fig. 236 is an unbuilt proposal. Fig. 51 and [sheet 28](../../archive/officers-plan.jpg) give the four plots. None of these is a measured interior of a finished flat.

On the front elevation, starting at the upper left of the embedded image, the tall chain near x590 has roof strokes near rows 671–672, 677 and 683. The lower chain near x657 has strokes at 682, 687 and 691. Both share the floor near row 748 and the street at 758–760. On X0040, x540, the high roof strokes lie near 538, 542 and 546–547. This is an elevation. No cut through the slab is visible there.

| Chain | Floor | Clear | Slab | Parapet | Sum | Overall |
|---|---:|---:|---:|---:|---:|---:|
| High rooms, m | 0.60 | 3.80 | 0.30 | 0.20 | 4.90 | 5.10 |
| Low rooms, m | 0.60 | 3.40 | 0.30 | 0.20 | 4.50 | 4.50 |

Antigravity’s [reading of the heights, §2.1](https://github.com/ConFrantzeskos/Portolago-Leros/blob/7f211dc/film/site/review/evidence/heights-flats-villas.md) adds a second 0.20 m at the high parapet. I can distinguish two intervals there. I cannot find the fourth stroke that would give three. The 65 px between the high ceiling mark and floor on fig. 52 amount to 3.75–3.83 m if scaled by 5.10 m overall. This favours the written 3.80. A shift of two pixels at either end is about 12 cm. The same copy cannot resolve which figure was intended.

The model takes 5.10 less a 0.50 m roof zone to give a soffit at 4.60 and then deducts 0.60 for the floor. **4.60 is an inference.** The round window in the south flat reaches 4.55 in the model. Dropping the soffit alone to 4.40 would cut 15 cm into that opening. Its modelled height is another assumption. A measured ceiling and window head or a section of this type would decide it.

[Seven stations on the saved mesh](villas-a-sections-30.csv). I read the horizontal tile, soffit and roof faces under the same plan coordinates before and after the repair. All seven retained their levels. Above the tiles there is 3.996 m clear in the sitting and dining rooms and 3.396–3.397 in the kitchen, entrance, bath and first bedroom. The deck tops are 4.86 and 4.26. A 70 mm coping takes the outermost tops to 5.17 and 4.57. Do not treat those as the sheet’s totals. This report leaves that convention open.

## B · why the first check gave 69 cm

I looked from the south approach, straight at the scroll beside the lowest tread and across the paving from low down. There is no daylight at its foot. The [earlier check](../evidence/villas-earth-antigravity.md) tested the stair, but the whole object’s lowest vertex alone cannot prove that the scroll is supported.

The current [shared audit](../../../../pipeline/engine/mesh_audit.py) reproduced the warning. Object suffixes change when neighbours are added. The points identify the same scroll as Claude’s four. At the [five samples on this build](villas-b-foot-30.csv) the foot lies at 3.30. The town surface underneath is about 2.61. On sheet 28, the **raised garden** at B is 4.00 at the north and 3.60 at the south. Between sheet x9.95 and 24.05 the builder interpolates between those marks. The computed soil here is 3.603–3.606. The scroll is buried by about 30 cm. The four decimals in the table allow the transformation to be checked. The input grid points are rounded to centimetres.

I built villa-02 with the ten ground meshes of 370. For a second run I copied the existing upward faces of the yard by material into two local meshes without moving any vertices. Select normals with z above 0.90. `Plot soil` has the 1,354 faces of Garden soil. `Plot walks` has the 738 faces of Cement walk and Garden path. Include the first by passing `--ground '^Plot soil'` to `mesh_audit.py blend`, or both with `--ground '^Plot '`. Keep the 20 mm tolerance. For the planted fault translate only the Walls object by +0.50 m vertically on a copy. These counts are for Walls alone.

| Support indexed | As built, loose of 64 | Raised wall, loose of 64 | Raised foot over support |
|---|---:|---:|---:|
| Town alone | 5 | — | — |
| Town and soil | 0 | 52 | 0.194–0.210 m |
| Town, soil and walks | 0 | 52 | 0.149–0.210 m |

Indexing the entire garden object includes fences and their caps. That also changes the warnings on joinery and geraniums. Keep the default report. The separate check above establishes what supports this wall. I left B, the ground and the audit threshold alone.

## A · what changed

At the two roof steps, 14 pairs of triangles put white limewash and outside render on exactly the same plane. They covered 4.234 m² in all. At the north hall, white and cream paint shared another 1.320 m². In raking light the first showed as broad stripes across both wings. Dropping the high ceiling would still leave a strip where the two surfaces fought for the same pixel.

I set the render 3 mm proud of the partition. The old 90 mm wall stopped 60 mm short of the roof slab. Its back now reaches 160 mm into the house, 10 mm past the slab edge. The slab keeps its original outline. The cross wall in the hall ends halfway into the thick return. Its opening is still 1.936 m wide. The front jamb bears against the outside return for 30 mm. The plaster hood in the kitchen and its lining bed into the terrazzo shelf. Both kept catching the bevel on its rim.

The five flights at the house and two in the garden of A had a separate rectangular block below each tread, with matching faces down to the bottom of the foundation. I gave each flight one stepped core. Both short flights retain three treads of 350 mm and each long flight nine of 290 mm. I checked the top face at the centre of [all 45 treads](villas-a-steps-30.csv) in both saved meshes. The levels agree at every one. The separate nosings, railings and landings keep their positions. Only type A uses this change.

The northern flat had the same problem underfoot. Each change of tile colour carried two walls down through the bed. The colours now meet on the surface of one bed per room. The tile grid stays at 200 mm. I compared the horizontal top faces within the sitting room, dining room, hall, kitchen and first bedroom. Before, the bevels left narrow lines without a horizontal face between colours. All five rectangles are now covered. That test measures flatness. A slope along a bevel need not mean a hole.

To see the stripes come and go, use [bench.py](../../../../pipeline/vision/bench.py) to build `villa-03` on each side of this change and use `clay` at 24 mm. Convert x and y with `canon.on_grid` and add 3.69 m to z. Both views look across the low roof.

| Roof | Eye on sheet, m | Look at, m |
|---|---|---|
| North | 22.80, 8.20, 5.45 | 20.92, 5.80, 4.67 |
| South | 5.18, 8.80, 5.20 | 5.40, 5.80, 4.69 |

## What the photographs can settle

[Projection table](villas-angles-30.csv) from the shared camera library. For a framing check I projected each outline at a uniform 5.10 m above its own datum. For sensitivity I moved one point at the centre from 4.60 to 4.40. The table gives motion on the **original** print. I also looked at the actual models with `bench.over` at four times size.

- On the 1940 aerial, A's projected roof lies 30–60 px above the frame. The projection of B is cut by the top and right edges. The two stair runs are visible but the outline extends beyond the light mass on the left. This gives no independent check of the exact position. I cannot check A on that print.
- Trees mask the openings of A in O0638. In O0619 before the raids the light roofs are a narrow blur. O0616 and X0016 are one exposure. The [working hill camera](church-hill-30.json) moves 19.59 m if one tie is left out.
- The 20 cm question at A amounts to 0.74–1.34 px on the three obliques. Even a clean parapet outline would leave the underside of the slab hidden. I have moved no building or opening on these comparisons.

## What is still open

For each house I ran `mesh_audit.py blend` with the same ten meshes from the ground at 370. Counts in the last two columns refer to edges with more than two incident faces and faces smaller than 10⁻⁸ m². The checks on the ground exclude high objects. No thin sheets were reported.

| Build | Objects | High | Contact flags | Objects with topology faults | Edges | Tiny faces |
|---|---:|---:|---:|---:|---:|---:|
| A before | 58 | 35 | 0 | 23 | 2,712 | 133 |
| A after | 58 | 35 | 0 | 21 | 1,935 | 133 |
| B with town only | 12 | 6 | 1 | 7 | 1,510 | 9 |

In A, Walls and Rooms are clear on this test. Floors, steps and roofs went from 789 edges to 29 with no tiny faces. Of the 133 tiny faces elsewhere, 119 belong to the coffee service. The opal table lamp flags at 0.965 in the colour test. B has no colour flag. These are leads for further work before export.

On A [skins.py](../../../../pipeline/vision/skins.py) went from 282 pairs outside and 1,399 inside to 20 and 1,387, with no borrowed light. The largest remaining outside group is 0.012 m² of garden soil. The band across both roofs and the doubled hall finish have gone. I looked at the porch, avenue, rear and whole plot with the ground, both roof steps and the five north flat views from `villas.VIEWS`. For the five room checks I hid the glazing under the grey material override to admit daylight. Those views test form and sight lines only.

The photographs do not settle the height. I would like a second reading of the high roof chain and the sill and head of the round window, preferably from a different sheet. The other two villa types and the remaining fittings still need their own inspection. No shell verdict here.
