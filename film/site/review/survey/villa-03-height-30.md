# Villa 3 · five high rooms, two round windows

30 December 2026 · [Later decision on B and B1](#the-two-roofs-in-figures-55-and-56) · [Type A](../../../../pipeline/vision/villas.py) · [the north flat](../../../../pipeline/vision/incis.py) · [drawing read by the builder](villas-ceiling-30.md) · [previous model](villas-30.md)

**The high rooms measure 3.80 m above the floor datum in both flats.** I had put 20 cm into the rooms to reconcile the two sums. On the 1935 drawing the stroke for the ceiling is about 2½ pixels below where that would put it. The head of the large round window agrees with the lower ceiling. I accept the builder's reading. This is a design check on X0002, Raspollini fig. 52, repeated on X0040 fig. 234. We still lack a measured room.

## A section through the saved house

[Eleven points](villa-03-ceilings-30.csv), in sheet coordinates. I measured horizontal faces in the saved Blender model. Empty old columns mean the previous seven stations omitted that point.

| Flat and room | Floor datum | Ceiling | Top of slab | Top of coping |
|---|---:|---:|---:|---:|
| North sitting and dining rooms | 0.60 | 4.40 | 4.70 | 5.10 |
| South front, middle and rear high bedrooms | 0.60 | 4.40 | 4.70 | 5.10 |
| Low rooms | 0.60 | 4.00 | 4.30 | 4.50 |

The tile face stands 4 mm proud of the datum, so the actual clear distance over the tile is 3.796 m in the high rooms. Over the turn into the kitchen the low ceiling continues under a high roof. The two undersides there are 3.9992 and 4.40. The earlier model added the 70 mm coping above each overall dimension. Both new heights include that coping. The slab is 300 mm on each side of the step. A 15 mm setback on the inner lip separates two bevels that met on one edge in the first trial. This small profile is inferred.

## Light, doors and fittings

- The large south light runs from 2.90 to 4.40, centre 3.65. Its diameter is the written 1.50. Only the moulding rises above the opening, on the outside.
- **The second light over the porch was cut in two places.** The old frame reached 4.19 in a 4.00 room. The bottom at 3.39 was behind a canopy ending at 3.47. Both cuts show plainly on close views. On fig. 52, 1160 × 837, the centre is about (255, 695.5). The rim spans roughly rows 689–701 and the canopy begins at 702–703. At 16.95 px/m the rim is about 0.71 m across. I used 0.70 including two 50 mm borders. The opening now runs 3.40–4.00, the rim starts at 3.35, the canopy runs 3.12–3.34. These are inferences from the elevation. This window serves a low room.
- The north globe plate reaches 4.3992. The lamp of glass discs above the table runs 2.27–4.40. Both moved down 0.20. The three south shades reach up to 4.40, their lowest point 3.535. The living room cove and partition tops use the same ceiling. I found no wire or shade left at 4.60.
- The doors hang in the walls. The high-room doors are 2.60 m high from the floor, heads at 3.20. At the porch the 2.50 m doors reach 3.10, leaving 20 mm below the canopy. The living room dividing curtain hangs on a rod at 3.32 between the two short walls. The brass rings and cloth still meet. The two window rails there follow the 2.90 heads at 3.125. I kept the heads and rails in place.
- The range belongs to the low part of the kitchen. The hood neck rises from 3.149 to 4.01, 10 mm into the 4.00 ceiling. Its plan is 22.20–22.72 by 7.94–8.30, inside the chimney footprint at 22.20–22.74 by 7.91–8.33. The south stove pipe turns into the wall. Neither flue hangs from the high slab.

## Check the sums on the other three designs

I read the embedded images in X0002 pp. 87–88, against [the previous readings, §§2.2–2.4](https://github.com/ConFrantzeskos/Portolago-Leros/blob/3b7aa48/film/site/review/evidence/heights-flats-villas.md). I changed only type A.

**A1, figs. 53–54.** Both elevations have one roof line. I cannot find a written chain for the ceiling. A1 has no independent sum that lets us settle a discrepancy as we could on A. The 4.40 underside and 5.05 plus 0.12 coping in the model remain inferences.

**B, fig. 55.** The service wing has 0.60 + 3.00 + 0.20 + 0.40 = 4.20 m. The model has 4.05 + 0.17 = 4.22. The high room is marked 4.00 clear. On the small section I can distinguish the 0.20 slab but cannot settle the final digit of the parapet height. The published evidence reading of 0.50 would give 5.30. The current 4.86 + 0.215 gives 5.075. On the 806 px print the ceiling to floor is roughly rows 308–363, the full height 301–370. Scaling by the room gives about 5.0 m. The drawing is too small to overrule a written figure. Check the original before changing that roof.

**B1, fig. 56. The 4.90 is measured from the floor up to the high roof.** I disagree with the reading of 4.90 as the lower wing's total. On the 805 × 583 print at x540–614 the high roof, low roof, floor and grade meet the chains at rows 477, 497, 554 and 565. The 4.90 dimension starts at the same top tick as 5.50 and stops at the floor. Add the written 0.60 and the chain closes. The lower roof has its own shorter line. From the drawn ratio its total is 5.50 × (565 − 497) / (565 − 477) = 4.25 m, uncertain by roughly 0.10 m. A roof at 4.90 would land around row 487, ten pixels high. The 3.80 and 3.20 clear heights in section agree with the model. The model reaches 5.60 and 4.27 including its caps. Please check the high coping and read the shorter line independently.

## What remained at 376

I looked at both roof steps, four outside views with the street, and fourteen views inside or at the openings. With the camera in the sitting room the glass discs hang over the centre of the table and both sides of the dividing curtain have a visible support. Across the porch the smaller window clears the slab and from the room the reveal is continuous. The large round opening is clear up to the ceiling. I see no return of the two striped bands.

[The shared mesh audit](../../../../pipeline/engine/mesh_audit.py) with the ten terrain meshes from 375 examined 58 objects. No contact or thin sheet warnings. It left 35 elevated objects outside the ground test, 21 objects with topology warnings and one opal material at 0.965. Across the house the number of edges with more than two faces fell from 1,935 to 1,721. The number of faces under 10⁻⁸ m² stayed at 133. On the trim itself the two tiny faces of the porch trial are gone and the edge count fell from 244 at 374 to 31.

[skins.py](../../../../pipeline/vision/skins.py) reports 31 pairs of overlapping faces outside and 1,408 inside, against 20 and 1,387 at 374. The eleven extra exterior pairs are render against render, largest near (26.70, 4.09, 3.80). Their combined area prints as 0.000 m². The largest exterior group is still the 0.012 m² garden soil. No borrowed light. Keep the export warnings open.

## The two roofs in figures 55 and 56

I compared independent readings made without the model with the [two sums read by Antigravity](../evidence/villas-blind-sums-antigravity.md). Treat these as heights on the design sheets. We have no levelling of the parapets on the built houses.

| Type | Ground to floor | Rise above floor | Old top above grade | Revised top including coping |
|---|---:|---|---:|---:|
| B, villa 2 | 0.60 | 4.00 clear + 0.20 slab + 0.45 parapet | 5.075 | **5.25 ± 0.05 m** |
| B1, villa 4 | 0.60 | 4.90 to the top of the parapet | 5.60 | **5.50 m** |

**B.** In X0002 fig. 55 (806 × 578), along x693–775, ground is near y370–371, the floor at y362–363, soffit y308–309, roof surface near y306 and lip y301. The last figure is blurred. It can read **0.40 or 0.50 m**. At this scale the difference is about 1.3 pixels. The larger reproduction gives 5.23–5.31 m overall. I took the midpoint of the two written possibilities as Claude proposed. A 0.45 m parapet is a modelling choice.

The old ceiling and roof left a 140 mm void between thin slabs, with no support in the section. I made a single high slab from 4.60 to 4.80. The projection over the curve steps up on the drawing near x775–799. I set that band from 5.05 to 5.25. The width of the upstand, 0.24 m, is inferred. The low roof remains at 4.22 m.

**B1.** In fig. 56 (805 × 583) at x599 the chain from about y565 to y477 takes in the rise to the floor. The short division at x564 near y554 accounts for the 0.60. Adding the 100 mm coping to 5.50 counted the top twice. The wall now ends at 5.40 and the coping completes the 5.50. The lower outline near y497 is less clear. I left the wings at 4.27.

**Blind check on return.** On B find the point where the slab rises over the terrace and see whether it turns the entire curve at that height. On B1 identify the foot of the 4.90 and the low roof line independently. In each case compare the step against a photograph before using it as a control for a new camera.

### What was built

I counted the actual vertices in the saved copings. B has 165 within 1 mm of 5.25 m, B1 has 24 within 1 mm of 5.50 m. Their highest points agree with the targets. On the main slab B has 94 at 4.60 and 93 at 4.80. B1 retains its ceiling and slab, 16 at 4.40 and 16 at 4.62. I checked both from the front, behind, above, at the end, at the curve and looking up from below the curve.

| Check against ten town surfaces | B | B1 |
|---|---:|---:|
| Objects checked | 12 | 75 |
| Objects left aloft | 6 | 53 |
| Contact flags | 1 | 0 |
| Objects with topology flags | 7 | 20 |
| Thin sheets | 0 | 0 |
| Bright materials | 0 | 1 |
| Exterior pairs | 323 | 73 |
| Interior pairs | 213 | 2,300 |

The one contact lead on B is again the wall beside the south door, four of 64 samples, at most 696 mm above the town terrain. The [raised garden check](villas-30.md) accounts for it. B1's bright material is the opal table lamp. The count of pairs includes the entire building, grounds and fittings. At B, 243 of the exterior pairs are graniglia against graniglia. These are decisions on two heights only. Neither villa has a shell pass.
