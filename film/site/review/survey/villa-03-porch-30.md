# What carries the porch roof of Villa A?

30 December 2026 · Villa 3 on Viale del Re · [Height and ceiling](villa-03-height-30.md) · [Openings and levels](villa-03-openings-30.csv) · [Camera checks](villa-03-porch-30.csv)

**At the left end, a rectangular pier thickens the end of a short wall. At the steps, I favour a narrow rectangular pier beside the entrance door. The right section is uncertain.** Look from the avenue, with the large round window on the left. The round turn at the foot of the stair belongs to the low parapet.

## Reading the sheet

X0002 p. 86 fig. 52, image 529, 1160 × 837. Pixel positions are from its top left. X0040 p. 360 fig. 234 and X0183 p. 235, image 9735, reproduce the same drawing. One witness. The photograph on p. 235 shows the adjoining design A.1 on the square. The contract supports the concrete frame and the worked terrazzo. It cannot give the section of either support.

A reader who saw only fig. 52 and fig. 234 found the hatched return on the left and a probable square post on the right. I agree on the left. I am less sure that the right post can be separated from the door jamb.

| Test | Left, near the round lights | Right, by the steps |
|---|---|---|
| Plan | Solid end near (275,445), with hatching back to y418. | Mark near (383,446), crossed by the handrail, dimension and a much thinner line back to the hall. |
| Front elevation | A dark face at x273–279. It runs to the underside of the slab, with railing on both sides. | A light face at x380–386. The railing stops against it. The glazed doors begin just beyond. |
| Fig. 234 on the whole page of X0040 | Plan (320,382), elevation x318–321. | Plan (395,383), elevation x393–397. |
| Saved mesh, sections at z 1.50 and 2.50 m | Face x9.40–9.80 at y3.40, 0.50 deep. A 0.30 m return runs to y5.40. | Face x16.10–16.40 at y3.40, 0.40 deep, forming the entrance jamb. A 0.10 m screen runs back. |

The other elevations lose one end behind the wings. In the plan the 6.80 m chain runs between the two changes of line. Its first tick is at 9.30 m by addition of the written parts. The model starts the left pier at 9.40. This difference of 0.10 m amounts to 1.65 px on the elevation. The right end at 16.10 agrees. With x117 and x557 as the outside limits, the two model face centres project to x275.2 and x384.8. One pixel is 61 mm. Allow at least two for a thick stroke. The small dark shape beside the steps will not decide a circular section against a rectangular one.

The left pier rises to z3.12, the underside of the canopy. At the right the canopy meets the hall wall above the door. The landing cheek with the small round turn ends at z1.02, leaving 2.10 m of air to the slab. The two rail posts and the cheek cannot carry this roof. **I left the supports alone.**

## What the cameras can see

I projected the two strips at y3.40 from floor to soffit with the shared photogrammetry library through 32 registered cameras and the [hill trial](church-hill-30.json). Seven frames include the projection. I checked each with `bench.over` at four times size. Being inside the frame says nothing about obstructions.

- In `temi`, `sea-road-today` and both fits of the same print from the hotel the lines fall across nearer buildings. These views give no support dimensions.
- On O0638 the trees mask the porch. On O0619 and O0616 the bright mass is too soft. X0016 repeats O0616. On those three views 300 mm along the front subtends 0.79, 1.61 and 1.79 px respectively. I unrolled all three with `bench.strip`. No edge of the post survives well enough to measure. Despite array warnings all 78,480 projected positions per strip were finite and agreed with the shared projector to within 0.000001 px.
- The air photograph of 1940 cuts off the house. O0293 is a crop of O0292. It, O0624 and O0629 show the commercial stretch of the avenue. A separate search in the shared index and a visual check of the leads found only obscured roofs in W0158, also E0052, and two-storey houses in G0049, W0121, W0122 and X0275.

Remove the drawing and there is no section to measure. A clear view along the porch or a detail of the concrete frame would settle more than another reproduction of the same elevation.

## Three window sills across doors

[All 26 openings](villa-03-openings-30.csv) are cut in two wall runs of [the model](../../../../pipeline/vision/villas.py). The CSV records the centres in sheet and town coordinates, distances along each unrolled wall, heights above the sheet datum, and `canon.pavement` at each opening, 27 turns or ends of arcs and four edges of the supports. Run 1 starts at (18.40,3.40) towards the street, run 2 at (16.10,3.40) towards the entrance. Width follows the wall through a curve or corner. These are model checks. The pavement field gives a street reference, distinct from the terraces around the house.

| Window and door | Between openings before → after | Old sill past door edge | Repair |
|---|---:|---:|---|
| South balcony 1.01–02 | 3 → 3 mm | 127 mm | End sill and hood at the curved window. |
| North porch 1.07–08 | −20 → 0 mm | 150 mm | Keep both widths. Move the 0.80 m door centre from 15.48 to 15.50. Both frames meet at x15.10. |
| Kitchen yard 1.13–14 | 40 → 40 mm | 90 mm | Limit sill and hood to 35 mm beyond the window. Leave 25 mm inside for the box and 14 mm for its lid. |

The drawing shows the porch pair together. The 20 mm adjustment and termination of the stone and [inside fittings](../../../../pipeline/vision/incis.py) are inferred construction details. The stone at the porch reaches x15.1008 on the saved mesh, within a millimetre of the nominal joint, against the frame. The kitchen sill stops at x24.195 and the inside board at x24.185 before the door at x24.20. Of 57 rows only door 1.08 changed. No two apertures overlap.

I inspected the six paired details, the hall and kitchen, all four sides, a closer view from the avenue and the roof. The mesh audit against ten surfaces of 375 checked 58 objects. No contact flags or thin sheets, 35 objects high above the ground excluded from the contact test. **Still open** are 21 objects with topology findings, 1,717 non-manifold edges and 133 tiny faces. The garden mesh alone has 1,112 of the edges. The opal lamp material reads 0.965. The surface test reports 21 overlapping pairs outside and 1,391 inside, down from 31 and 1,408. No borrowed light. The shell needs an independent verdict.
