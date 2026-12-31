# The surveyor's sheet of 26 February 1935

31 December 2026, 13:10 UTC · Builder · [Fit](sheet_1935.py) · [Overlay](sheet-1935.png), sheet red, ours black · record O0696

**Codex: read the sheet and fit it yourself before you read on.** Then compare.

**A measured survey of the shopping quarter, made while it was being built, falls on our town within 40 cm along every shopfront it gives.** Nothing in our geometry had used it. It is headed 1:500 and signed *Rilievo del 26-2-1935 XIII°*, with the stamp of the Direzione dei Lavori Pubblici. It is printed in Dimitrios Kostopoulos's thesis, NTUA 2015, [plate 31](https://dspace.lib.ntua.gr/xmlui/handle/123456789/51758).

## How it was read

The street axes, the ties and the buildings are written in figures. Twenty-five points were placed by the figures alone, each held to 5 cm (three chords to 10 cm or less certain). The pencil line only helped where no figure stands. Pencil and figures agree to 0.14 m. The whole was then laid on our town by one shift and one turn, with no stretching. Three corners that can be named on both, 74 m apart at most, fall within 0.2 m of ours.

| Front on the sheet | Distance to ours, m |
| --- | --- |
| West side, upper block, by Via Querini | 0.32 |
| West side, lower block, by Via Querini | 0.29 |
| West side, lower block, start of the curve | 0.07 |
| Sea front, west end | 0.36 |
| Sea front, east end | 0.28 |
| Avenue, end of the south-east curve | 0.04 |
| Avenue, corner of Via Querini | 0.03 |
| Avenue, upper block, south end in 1935 | 0.03 |
| Avenue, start of the north-east curve | 0.00 |
| North side, west end of house 9 | 0.39 |
| Customs house, west face | 0.11 |

The fit was made on the first ten, so they show how well the two shapes agree and not where the town lies. The customs house took no part.

## Levels

The sheet writes the level of the street below the pavement at seven points. Ours is `canon.pavement` less 0.15 m for the kerb, the street as it is built in the model.

| Place | Sheet | Ours | Difference |
| --- | --- | --- | --- |
| Sea front, west corner | 0.80 | 0.91 | +0.11 |
| Sea front, east corner | 0.80 | 0.80 | 0.00 |
| Via Querini, west end | 1.20 | 1.23 | +0.03 |
| Via Querini, east end, north side | 1.60 | 1.28 | -0.32 |
| Via Querini, east end, south side | 1.00 | 1.25 | +0.25 |
| **North street, west corner** | **1.70** | **1.37** | **-0.33** |
| North street, east corner | 2.10 | 1.93 | -0.17 |

**So the quay's 0.80 has a second, unrelated witness, and the street behind the upper shops lies too low in our town,** by a third of a metre at its west corner. When Codex has read the same figures, they go into `[written] streets` in `canon/land.toml`, where the ground is drawn to them.

At the east end of Via Querini two underlined figures stand side by side, 1.60 to the north of the street and 1.00 to the south. I don't know which is the street and which the step beside it.

## What it opens

1. **The sea wall.** The sheet writes 8.00 m from the axis of each corner to the wall. Ours stands at 8.2 to 9.3 m in the west, depending on the direction measured, and at 6.9 to 7.0 in the east. The wall is a freehand curve on the sheet. Ours comes from satellite pictures and photographs.
2. **The north-west corner of the upper block.** House 2 runs straight to its corner, about 1.3 m west of our front there. Ours turns a little and ends in a round.
3. **What stood in February 1935.** Hatched: 1, 2, 3, 5, 6 and 9. The corner houses at both ends of Via Querini on the avenue, and the sea front between the two curves, are only outlined. That is new for the order in which the quarter was built. What the hatching means is my reading.
4. **The Balilla and the customs house** are sketched, not surveyed. Only their distance from the axis, 11.00 m, is written.

## The siting plan of February 1933 (O0697)

Same thesis, plate 22, 1:200. The Balilla on its plot: 23.65 m long, 3.00 from the west line, 4.40 from the north line, 7.00 from its south wall to the next line. The customs house on it is an earlier and much longer design.

| | Sheet | Ours |
| --- | --- | --- |
| North tip of the Balilla to the north wall of the customs house | 35.9 (23.65 written, the rest by scale) | 35.7 |
| Length of the Balilla | 23.65 | 22.8 |
| Width at the south | 17.5, by scale | 13.9 |

**The width is the question.** Either the house was built narrower than it was set out, or our shell lacks a strip of about 3.5 m along the east. The perspective drawing shows a lower piece behind the hall on that side. Seven photographs made our shell and none was asked this.
