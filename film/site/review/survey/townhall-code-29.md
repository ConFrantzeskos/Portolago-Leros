# Town hall · construction check on 8eb8259

**Hold the three open joints.** The doors and floor below are separate interior decisions. No move of a photographed façade follows from this check.

Run [hall_29.py](codex-methods/hall_29.py) in fresh standalone Blender Python with the texture directory as its argument. It builds once in memory, before modifiers or placement. For each named ray it prints the coordinates where it meets each separate mesh. Empty braces mean no crossing. All numbers here are local metres. No camera, render or saved scene. Tests cover the intact building, excluding the hidden scar and the terrain.

## Air through the walls

| Joint | Test | Cause and retest |
|---|---|---|
| [Store to the west wall](../../../../pipeline/vision/townhall.py#L1108) | Along y from 29.2 to 30.15 at z 2, x 11.78 hits 29.6 and 30.0. At 11.82 nothing. At 11.86 the building closes at 29.75. | The store stops at x 11.81, the permanent wall starts at 11.83. Carry the end into the return within their shared depth and repeat at 11.82. |
| Store to the [lost wing](../../../../pipeline/vision/townhall.py#L75) | Along y from 19.2 to 20.6 at z 2, x 9.99 passes clear. At 10.2 the wing ends at 19.66 and at 11 the room lining closes it. | The other 0.02 end deduction leaves x 9.98 to 10.00 clear. The wing itself stops 0.02 south of S. Close the step in both directions, checking which part stays after the loss. |
| [Raised hall](../../../../pipeline/vision/townhall.py#L1292) | Along x from 14.6 to 15.4 at z 9, y 19.33 meets both wall faces. At 19.355 nothing. At 19.38 the return is present. | The long side ends at S − 0.33. The end wall starts at S − 0.02 − 0.30. The 0.01 gap is open between roof levels. The underside at 9.35 also crosses the last 0.07 of the nominal strip opening ending at 9.42. Check its top frame before calling that whole height clear glass. |

## What a person could reach

- [Landing](../../../../pipeline/vision/townhall.py#L1044). All three 0.90 m doors drawn from sheet A have joinery and solid wall behind. At z 5.70, y 25.90, west x 15.80–16.20 and east x 20.30–20.60. At x 18.25 the spine blocks y 24.60–24.95. [Inside_door](../../../../pipeline/vision/townhall.py#L300) explicitly decorates the face. This works as closed scenery. Any passage from the stair needs a cut through the cubes at 967, 1029 and 1035.
- [Council](../../../../pipeline/vision/townhall.py#L979). At z 1.60 the east door centre on y 43 meets solid x 20.10–20.55. The north door at x 18.20 meets only joinery, as intended. This is the useful control.
- [First floor](../../../../pipeline/vision/townhall.py#L1027). The avenue rooms have tables and lamps. The corridor wall x 35.05–35.40 is continuous from y 31.30 to 44.40, confirmed at 32.65, 36.40 and 40.20. The 0.18 at the first cross-wall cannot admit a person. The next two rooms are enclosed. There are no doors in the northern grid at 1039–41 either.
- The [wing](../../../../pipeline/vision/townhall.py#L1346) has one hall per storey. The ground passage is open at x 18.55, z 1.6. At z 5.7 the lining runs y 19.46–19.555 and the permanent wall 19.68–20.18. The upper wall across the wing is uncut, and the wing floor has no stair opening. The balcony is reachable only from that isolated storey. Any route through here is conjectural.

## What can show through glass

- [Ground partitions](../../../../pipeline/vision/townhall.py#L975) meet two openings. At z 1.65 the door at y 33.60 spans 32.90–34.30. The partition at 33.00–33.12 ends at x 35.0 directly behind the glazed leaf. Its centre ray at 33.06 meets glass at 35.34 and plaster at 35.00. The door centre is clear of wall. Across the room the next partition at y 34.40–34.50 ends at x 28.75 behind the court light at 34.05–35.15. The ray at 34.45 meets glass at 28.47. Reconcile sheets A and B at the reveals.
- At (12.75, 13) the [structural slab](../../../../pipeline/vision/townhall.py#L1327) ends at −0.01. The [room finish](../../../../pipeline/vision/townhall.py#L486) starts at +0.12 and ends at +0.154. This leaves 0.13 without support under the room. The low portico uses WFL and its paving meets its slab. Fill only beneath the raised room if this edge is exposed.

## Controls and provenance

I found no second survey transform of the building. [Survey](../../../../pipeline/vision/survey.py#L12) excludes it. The opening along the angled wing is converted from y to distance with the segment length ratio, and the shop wall and ground return meet at y 20.28. Their end caps touch inside a wall. I did not establish two visible finishes occupying the same plane.

The [description](../../../../pipeline/vision/townhall.py#L3) totals ten photographic inputs, as does survey. Line 46 says nine. The [card](../../../../pipeline/vision/canon/shells.toml#L58) lists groups of images. Name the individual sources for the three-way intersections of COWL and POST (722) and the view behind the claim at 103. The store is attributed to sheet A at 1096 and to the air photograph on the card. Distinguish the footprint from the inferred dimensions. No historical evidence here decides where a new internal door belongs.
