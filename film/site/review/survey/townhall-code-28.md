# Town Hall · what survives when the wing goes

**Hold the join and the two height decisions.** The shot switches the intended objects. The retained main wall already contains the passage. The scar adds a thin finish there and closes the store farther west. The stumps narrow three openings, a fourth opening is lost, and the room on the roof is open across the back.

Checked against `3fe8ca7` with [the construction and visibility check](codex-methods/hall_28.py) in a fresh standalone Blender Python process. Run it from the checkout with the texture directory as an optional argument. It builds only the Town Hall in memory, records geometry before finishing, calls the farm switch, applies the town survey and casts rays against the separate meshes before render modifiers. No camera or drawing used. Metres throughout. Local x increases east, y increases inland, z starts at pavement level. The survey leaves x and y alone. A missing solid here need not be visible through terrain, loose stone or another object in the full town.

## What each shot owns

[Construction](../../../../pipeline/vision/townhall.py#L1301) 1301–25 keeps the main walls, floors, parapet and store. It builds the seaward wing, its wood and its glass as three separate bodies. [Ruin](../../../../pipeline/vision/ruin.py#L113) 113–25 builds the finish and store infill, wall stumps and floor, and fallen masonry in a hidden child collection. The scar is absent from the list returned as `made`, but [town](../../../../pipeline/vision/town.py#L2036) 2036–46 transforms **all** new objects. Both versions include the same 0.12 lift.

[Film](../../../../pipeline/vision/lago.py#L212) 212–14, 248 and [farm](../../../../pipeline/vision/farm.py#L56) 56–95, 325 work together. The switch 36 → 36b → 36 returned wing counts **3 → 0 → 3** and scar visibility **off → on → off**. [Shoot](../../../../pipeline/vision/shoot.py#L210) 210–22 alone only switches the collection. Keep the farm wrapper when testing the transition.

## What meets

| Contact | Construction and measured result |
|---|---|
| Main wall at y 20 | Townhall 681–84, 717–18, 740, 839. From x 12.20 the ground wall is 0.60 deep, upper wall 0.50. The 3.60 opening runs x 16.10–19.70. Ruin 121–37 covers x 12.22–20.98 with a skin, cut x 16.08–19.72 up to 3.32. Clearance 0.02 each side and above. Rays pass through both at x 17.90, z 2. Keep this opening. |
| Inner return | Townhall 912–14, 1239–43. Both walls run x 15.35–15.80. The lost return ends at y 20.60 after the 0.02 end trim. The permanent one starts there. They meet, but the wing duplicates 0.60 of the permanent wall depth between y 20 and 20.60. The scar’s cross mark spans nominally x 15.30–15.84. |
| East end | Townhall 1117, 1133 stops at y 19.997. Ruin 169–86 stops the stump at 19.94, a change of 0.057. Depth 0.60 becomes 0.58. Ruin 150–60 adds separate broken stones at the join. These differences alone do not hold it. |
| West end | Townhall 1058–66, 1117, 1227–30, 1284–85. Store front ends at x 6.48. Wing west face x 6.50 ends at y 19.98. An end wall above the store spans x 7.10–12.196 from z 4.0. The two room linings end at y 19.978 and 19.875. The latter stands 0.125 off the main face where they overlap in x. Keep the two shells distinct. |

## Holds and checks, by location

- **Rooftop room.** Townhall 1232–36 makes three sides and a lid. The back at y 19.70 has no fourth side. Above the 9.60 parapet and below the 10.35 soffit the clear height is at least 0.75 on the sheet, **0.709** in town, across about **6.70**. A horizontal ray from (12.55, 20.55, 10) reaches y 5.90 before hitting wing masonry. An upward ray hits the roof. Decide if the opening is intended before closing it.
- **Arcade.** Townhall 1119–33 versus ruin 169–86. The same centres y 5.12, 10.72, 16.32 on x 21 use widths 3.95 and 3.40. Each jamb advances **0.275** into the old void. At sheet z 0.25 the intact mesh is clear at centre +1.75 and +1.90 in all three bays. Each corresponding stump is solid. The **2.25** short return opening at x 19 on y 1.77 gets no cut at all. A ray through its centre hits the stump. The three openings facing the sea do have low walls in the intact version (1174–77). Treat those differently. Derive broken masonry from the intact openings unless there is evidence of later infill.
- **Walking surface.** Townhall 846–48, 857–62, 1257–62. At x 17.90 the wing tile ends at y 19.996. The permanent base begins at 20.30, tile at 20.60. This leaves **0.304** without either body’s floor through the passage. The base from 20.30 to 20.60 sits 0.008 below the tile on the sheet. Compare the surrounding ground before filling. Ruin 191–94 stops the floor at y 19.44, leaving **0.86** to the base. Broken flooring may be intentional.
- **Store after loss.** Ruin 163–67 builds x 3.05–12.21 at y 20.32–20.67, through the old store front for **3.43** in x and **0.08** in depth. The new window at x 8.25–9.15 has a solid inset panel. The west stump stops at y 19.60, **0.72** short of this closure and 0.38 back from its former end. The scar floor stops 0.76 before the store floor at y 20.20. Check the intended amount of loss. A later wall could follow a different line.

## Check the heights separately

[Antigravity E90, §§2a–e](https://github.com/ConFrantzeskos/Portolago-Leros/blob/5ce9427/film/site/review/evidence/heights-townhall.md) transcribes Sheet C, X0002 PDF 37 fig. 35. Its 0.15 + 4.00 + 0.20 + 4.00 + 0.30 gives 8.65 to the slab. The overall figure is 9.60. The 0.95 difference is arithmetic. The drum’s 13.00 is prose on printed p. 70. Keep fig. 42 out of this building.

[Townhall](../../../../pipeline/vision/townhall.py#L52) 52–58 agrees locally. [Survey](../../../../pipeline/vision/survey.py#L64) 64–65 applies 0.945 to every height in town. Subtract the transformed pavement, 0.1134 above the local origin, before comparing. Both 4.00 clear storeys become **3.780** (−0.220 each), the first floor **4.111** (−0.239), roof **8.174** (−0.476), coping **9.072** (−0.528), drum **12.285** (−0.715 against the text). The photo adjustment is intentional and provisional. A design dimension alone cannot decide the built height.

**Pharmacy.** Sheet B, X0002 PDF 36 fig. 34 per E90. The 3.00 × 3.20 shopfront at x 32.09 is cut 3.00 × 2.55 at 875–80, or **2.410** high after refit (−0.790). Verify whether the tag includes the stall below the glass. From finished floor to head the model gives 3.15, or 2.977 in town (−0.223). Two 1.00 × 2.60 clinic lights become 1.00 × 2.410 (−0.190). The court pair at 783 is 2.00 and 1.90 wide by 1.040 in town (−0.10 on one width, −0.060 high). Keep the converted laboratory door separate until its two tags are resolved.
