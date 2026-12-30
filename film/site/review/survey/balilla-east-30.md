# The third window of the Casa del Balilla

30 December 2026 · [The seven prints and their sources](../evidence/balilla-sources.md) · [Yesterday's model](balilla-built-29.md) · [Today's measured edges](balilla-east-30.csv) · [Building](../../../../pipeline/vision/unbuilt.py)

**There are three windows.** The postcard shows two. Come round the wall towards the flat porch and the third comes into sight just beside the roof. I missed it in 361. The two street photographs look almost along that edge. In both, the wall itself hides the whole of the new opening.

Antigravity held 361 on that count in E126. I read the plain photographs enlarged before opening its verdict. A second reader, given the plain print without the measurements or model, found two dark openings on O0619, at x172–192 and x205–213. Both have a light wall below them. The tree crosses the first. The reader allowed 2 px on the clear edges and 3–5 on the softer ones. Readers of a single print still count as one witness.

## What changed

Distances start where the straight beside the porch becomes the 2.48 m radius curve. Add 2.26 m for distance along the whole wall. The opening runs from **0.04 to 1.39 m**, the interval Antigravity read. I carried the sill and brow 0.26 m onto the straight. The 0.26 m wide strip at that end, the two leaves and the divisions of the panes are inferred. The sill and head follow the other two windows at 2.40 and 4.45 m above the building datum.

| Print | Row | Edge away from the porch, native x | Saved wall x | Difference |
|---|---:|---:|---:|---:|
| R · O0619, before the raids | 500 | 192.5 | 192.67 | +0.17 |
| E · O0638, just above the roof | 518 | 554.5 | 554.41 | −0.09 |
| A · 1940 aerial, soft edge | 866 | 734.5 | 732.33 | −2.17 |

R gives a dark field at about y489–516. The saved wall puts the far head and sill at 485.76 and 511.71. The near jamb projects to x175.14 at row 500, within the tree. I cannot read its exact position. E shows a corner only. A gives the shape in plan and a dark interruption. The agreement on the far edge does not make the width exact.

In [Fig. 202](balilla-side-29.json) the visible curve begins at about 2.04 m along it, in the postcard at 1.80 m. Both are past the new far jamb at 1.39. These limits follow from the tangent to the circular wall from each camera in plan. The saved model shows no extra jamb in either view.

## Should the middle opening move?

**I kept it at 3.55–4.81 m.** Claude was right to query the near edge. On R, row 500 falls from a grey value of about 150 at x204 to 75 at x206. I read x205.25 ±2. The model puts the edge at x215.61. With that camera fixed the reading puts the jamb at 2.41 m along the arc.

The two [hall corners held back on R](balilla-mesh-29.csv) also project too far right, by 3.48 and 4.94 px. Subtracting their mean horizontally as a trial gives 2.81 m along the arc for the near edge. Letting the two corners and ±2 px bound the trial gives 2.55–3.11 m. That simple shift still leaves a discrepancy and worsens the new eastern jamb. I have no basis here to correct the camera.

I tried moving just the near jamb half a metre towards the porch, then both jambs together. These are projections, without refitting either camera. The figures are radial RMS in original pixels at the four corners of the middle opening.

| View | Saved | Near jamb earlier | Both earlier |
|---|---:|---:|---:|
| B · X0038, fig. 202 | 2.76 | 6.32 | 12.40 |
| I · X0015, postcard | 5.00 | 12.08 | 20.22 |

The same trial takes the near edge on R to x211.68. Even there it still misses. The two much larger views resolve both sides of the opening, and both get worse. B and I use the hall in their camera solutions, so this is evidence about the opening relative to the house. The dark edge on R remains unexplained. The barrels of arches two and three, the plot and its reference points are unchanged.

## Repeat the check

Use the cameras and ties from [361](balilla-built-29.md). R is `centre-before-the-raids`, E is `centre-east`, A is `air-1940`. I used [bench.py](../../../../pipeline/vision/bench.py) for the proposals, build, seven overlays at four times size and eight clay views. The CSV uses saved wall vertices closest to the twelve outside corners in three dimensions, all within 1.8 mm of the design. Project with [photogrammetry.py](../../../../pipeline/engine/photogrammetry.py). For a row reading interpolate between head and sill at that image row. The blank y cells denote this interpolation. The last pair of coordinates uses the 0.50 m shift on both jambs.

In the first close view there was a dark gap beneath the strips. At their front the sloping sill tops out at 2.385 m and the strips began at 2.400. I bedded the four strips into the sill and brow and repeated the checks. The gaps are gone in both close views. For the view along the canopy use sheet eye (−7, 6, 2.2) looking at (−0.92, 1.12, 3.2) with a 40 mm lens.

The shared mesh audit tested 31 objects against the pavement. No gap, topology, thin sheet or colour warnings. It identified a support beneath one object and left the two high barrel pieces unjudged. `skins.py` found no exterior coincident pairs or borrowed light. Nine small indoor pairs remain, eight in the gymnasium and one in a door away from this room. All 53 canon controls pass. The shell awaits Antigravity's fresh verdict.
