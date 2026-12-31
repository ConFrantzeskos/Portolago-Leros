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

## Is there a third support at the foot of a separate cover?

**I find no positive evidence for a separate slab over the approach or for a third post at the outer corner of the landing.** Keep the present two supports. The plan gives stronger grounds for leaving out that post than for judging how far the roof projects.

A new reader looked at the drawings without the model. I checked the entrance on both plans, the elevations and the earlier camera tests.

- **X0002 p. 86, fig. 52.** On the 1160 × 837 image the heavy marks near (383,446) and (420,446) flank the hall opening. Follow the approach between x382 and 419 down to the treads at y491–509. The thin cheek at x381–384 turns round at y504–508. There is no square like the one on the porch line at (383,491) or (383,506).
- In elevation the line near y703 continues towards x419. It could cover the door. That view gives no depth. The dark patch at x389–396 stays down at the stair. The projecting slab at x760–823 in the lower right view belongs to the other entrance, matching y249–313 in plan.
- **Sheet 28**, upside down on the 952 × 748 reproduction, gives two dark points near (366,545) and (409,545). There is no corresponding point at x366, y522–527. X0041 p. 38 and O0077 repeat the same record. No section through the stair found.
- None of the [seven projected views](villa-03-porch-30.csv) resolves the outer corner. Even the better avenue views have fewer than two pixels across 300 mm, or intervening trees. The shared index search under *pensilina*, *villini*, *INCIS* and *Viale* yielded no independent view that could settle this.

For a blind check, locate the end of the curved cheek in plan first. Then see whether any mark at that station can be followed up to a soffit in either elevation.

## The garden walls, gates and paths

The flat slabs used to end against one another at the two changes of gradient. A buried side wall from each slab occupied the same place. The beds added another set of walls through the soil. I made each surface of the walk follow the grade in one solid. Each bed has one underside with a short inner face from the raised edge down to the soil. Both approaches and the lower returns are drawn in section. The number of risers and position of the gates have stayed fixed.

The 2 mm relief where castings met, the 3 mm rounding on this garden in place of 6 mm and the simplification of the bed edge within 2 mm are construction choices. I looked at the two gates, both returns, the rear flight, the steps to the porch, the yard from above and the house on all sides. The door clearances from 380 stand.

| Saved garden mesh | At 380 | At 383 |
|---|---:|---:|
| Edges shared by more than two faces | 1,112 | 0 |
| Faces below the audit area threshold | 4 | 0 |
| Edges with only one face | 2,683 | 370 |

The last row is a separate count on the evaluated Blender mesh. The shared audit does not flag these open edges. Of the 370, there are 298 on the coping, 36 on the precast fence, 16 on the walk, 14 on the plinth and six in the beds. These still need inspection. Six single edges were already present just before the rounding repair, at a join near x18.41 y0.02. The remaining increase follows the recut of folded faces.

**Whole villa.** Against ten meshes from the new town, 58 objects, 35 aloft, no ground alerts or thin sheets, one bright lamp. Objects with topology flags fell from 21 to 20. The other meshes still have 605 multiply shared edges and 129 tiny faces. Overlapping pairs fell from 21 to 12 outside and 1,391 to 1,382 indoors. Check the coping against the beds first on return.
