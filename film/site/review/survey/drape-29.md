# The five black wedges · 29 December

Read [Antigravity's questions](../evidence/streets-29-questions.md) before this. [First test](bare-29.md) · [Street levels](grade-29.md) · [Build and plan subtraction](codex-methods/drape_29.py) · [Both cameras](codex-methods/paving_29.py).

The old winding check preceded the last rounding of the vertices. A triangle could turn over in storage. At the coordinates of the town one unit in the last place can span a quarter millimetre. The old footpath contained 152 inverted and 265 collapsed triangles.

Use the coordinates Blender will store to weld the plan first. Take the signed plan area in double precision. Reverse a negative triangle and remove one only at zero. Use the summed 3D cross products to weight the smooth shading by area. Leave the vertical sides, kerbstones and drainage fittings alone.

## As saved and reopened

The second run of the full bare town, with 329. Every vertex of each top is used. All 474,933 triangles project upwards. No corner points down. Blender still reports some corner normals with a zero vertical component. The area column counts a triangle once if any of its corners has that property.

| Top | Cut plans | Faces | Corners with z = 0 | Affected plan area, m² | Missing before tolerance, m² | Gaps left |
|---|---:|---:|---:|---:|---:|---:|
| Carriageway | 2,677 | 194,485 | 74 | 0.0006953 | 1.110951 | 0 |
| Gutter | 1 | 13,300 | 24 | 0.0001021 | 0.038488 | 0 |
| Footpath | 10,623 | 188,375 | 333 | 0.0026344 | 1.421072 | 0 |
| Mortar | 1 | 78,773 | 255 | 0.0087614 | 0.522365 | 0 |

Subtract the union of the actual triangles in each cut from that cut's unrounded polygon. Deliberate joints are already outside the cuts. The sum before tolerance includes many long, thin edge differences. Shrink each remaining part by 0.20 mm. No part survives. This tests for a hole wide enough to contain a disc of that radius. It cannot exclude hairline seams or test overlaps between different objects.

## The same two grey views

At 1400 × 840 with the original cameras and **without trial**, the northeast grey minimum was 91 and north 84. Pixels below 65 fell from 28 and 5 to zero in each. I examined both full images. The kerb lines and gully covers remain visible. The isolated black wedges have gone. The lowest z components of the three corner normals at the original pixel rays were as follows.

| View | Pixel | New face | Minimum z |
|---|---|---:|---:|
| ne | 400,532 | 51773 | 0.99993 |
| ne | 465,626 | 51707 | 0.99993 |
| ne | 496,771 | 52992 | 0.99998 |
| north | 893,418 | 66644 | 0.99993 |
| north | 1019,684 | 79304 | 0.99988 |

Run drape_29.py in build, read and gaps order on one directory. Then run paving_29.py with new.blend and output paths for ne and north, omitting trial. The build wrapper records the exact cuts passed to the town builder. Read checks the stored mesh and saves its projections. Only the last subtraction runs outside Blender. A second judge should also look across the street close to the ground. These are controls on the geometry and on two images.
