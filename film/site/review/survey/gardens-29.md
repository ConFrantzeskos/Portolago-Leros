# Seven approaches to the officers’ houses · 29 December

For a second reading, [begin at the drawing](../evidence/gardens-29-questions.md). This is a check of the built model in the intermediate state after 335. [The exposed strips](strips-29.md) are the next job. Hold both layers.

## Which level belongs to which piece of ground

I.N.C.I.S. sheet 28, *Gruppo Case Ufficiali*, X0183 p. 234, X0002 p. 86 fig. 51, X0041 p. 361 fig. 237 and O0076 p. 128 all show the **same design**. Its enclosure walls, planted areas, door positions and flights at the house have different weight. A drawn flight fixes its direction much better than this small print fixes a count. The schedule below keeps the count already modelled where it suits the levels. All adjusted counts are inferences. No steps at a gate are clear enough to count here.

I took the level of each terrace from the [written heights](../../../../pipeline/vision/canon/land.toml) and the retaining lines from the plan. The lower ground between marks follows inverse squared distance within each garden. This interpolation is a choice. All four houses retain their earlier plan, position, turn and finished floor. Foundations, rails, landings and ground outside have changed.

[All 30 marks](gardens-29.csv) give the original grid position and that position on the local plan. Earth below a slab is included. The upper surface may be a path, a wall or a room. A ray inside a house cannot confirm the garden level.

- **A1**. The front terrace is at 4.78, the two returns at local x and y 14.50. Across the north and south retaining walls the two cuts give 4.78 on the high sides. E2676 N−3684, labelled high, is actually 3.41 m beyond the north return. E2664 N−3709 falls under the house. The two rear corners and several A marks lie outside the plot. I did not move a wall to hit a rounded grid point.
- **B**. Across the two short walls x 4.20 and 29.80 the high sides are 4.00 and 3.60. The middle bed falls between x 9.95 and 24.05. No dividing wall seen there. The original southerly ray hits the higher entrance paving.
- **A**. The front path reaches 3.70. The previous flat upper garden still misses the 3.30 at the south corner and the uncertain figure at the side. The point labelled 3.70 at E2648 N−3732 lands in the street. The exact spot and the site's label need separate checks.
- **B1**. The front falls from 2.69 to 2.22, behind it the lower marks set the slope. The rear 1.47 mark lies just under a room. The nearer front cuts hit beds standing 35 mm above their soil.

## Walk to the door

[Gates](gate-after-29.csv) every 100 mm. For the two left columns take the public walk 0.30 m outside the wall and the private surface 0.30 m inside. The 0.60 m difference includes any sloping approach. [Three tracks per gate](sills-29.csv) every 50 mm at centre and 0.30 m either side test the actual change underfoot over the threshold. [House flights and returns](flights-29.csv) are separate lines down the stairs, including B1's turns.

| Gate | Walk m | Path m | Treatment from the opening towards the house |
|---|---:|---:|---|
| A1 corner | 4.783 | 4.796 | Cement crosses the open apron diagonally. Retained both curved flights of four at the house. The wider corner on the drawing may have **two** openings. See below. |
| B north | 4.050 | 4.063 | Level path. Flight in its drawn place. Four rises of 159 mm. |
| B south | 3.686 | 3.742 | Graded cement approach over 0.88 m to clear the uphill jamb, then level. Six inferred rises of 160 mm at the house. |
| A front | 3.896 | 3.912 | The walk is higher than the terrace. Beyond the gate the path falls 212 mm in 4.12 m to 3.70. Four retained nominal 150 mm rises by the porch. The first from the path measures about 136 mm with the finish. |
| A side | 3.398 | 3.416 | Two inferred 150 mm rises beyond the opening, then about 26 mm of fall to the four retained at the house. |
| B1 north | 2.973 | 2.987 | Level to the turn. Two inferred 152 mm rises to the landing. |
| B1 south | 2.418 | 2.429 | Two inferred 150 mm rises, 80 mm along the path, then three inferred 160 mm rises at the turn. |

[House sections](flights-29.csv) also include the two back flights at A1, the four at B and the kitchen at B1. The drawn landing and direction are retained. Inferred counts down to paving are 9 and 12, 12 and 13 twice, then 4 and 7. Both A1 front flights have a finished bottom rise of 134 mm. The earlier garden stair at A falls outside this count. Counts use the fewest nominal 150–170 mm rises compatible with the retained landings and path slopes. Finishes and bevels change the first and last readings.

## What still needs looking at

On a fresh reading of X0183 p. 234, image 9712, there are two short interruptions in the A1 arc near (106,530) and (126,551). They can also be seen in X0002 p. 86 image 527 near (56,369) and (68,382). Origin upper left. Each appears aimed at one door. The seven sections test the seven current openings only. Please decide the point on the drawing independently before cutting an eighth.

Of 1,476 samples on the longer tracks, one finds soil alone at B1 south, offset −0.30 m and 0.50 m outside. At E2683.74765 N−3812.08138 two cut polygons have a 0.400 mm joint. The stored triangles are 0.4745 mm apart. Rounding the ray to mesh precision puts it 0.005 mm inside that joint. Moving it 1 mm across either way gives 2.423 m. The largest absolute change per 50 mm at any of the 21 thresholds was 15.94 mm at A side. At B south the old gap in the approach has closed. The largest local change there was 6.18 mm.

The built town has 2,218 objects. [All 22 marks](marks-after-29.csv) include four direct pavement hits still within 8 mm. The two staggered readings at E2706 and E2704 differ by +7.95 mm, against +10 written. [133 walk stations](walk-after-29.csv) still hit paving. The 19 door pairs are unchanged. All 2,611 court tests still hold, with the three solids closed. No downward corner normal on the four street tops, no gap left after the 0.20 mm erosion test.

I examined the seven gates and three rear flights in grey, then repeated B south and A1 south after the final changes. The bank which had covered the A1 bottom landing has gone. There are still visible triangles **beside** that landing. The grey view from (2678.12367, −3715.95548, 6.75) towards (2672.41337, −3714.76578, 4.4) at 28 mm gives a near-horizontal face at pixel (220,490) but its vertex normals point up only 0.55–0.57. The ground skirt at the open edges of the split faces needs a separate repair. B south can be repeated from (2663.75346, −3751.29572, 6.12634) towards (2670.83928, −3750.81482, 4.42634) at 30 mm.

Run [the gate probe](codex-methods/gates_29.py) and [the terrace probe](codex-methods/terrace_29.py) with the same bare town in Blender’s Python. Keep the names in their headers, then run [the threshold report](codex-methods/thresholds_29.py) on that directory. The 25 mm threshold in the script catches a single abrupt change across one 50 mm station. This is a model regression check. It establishes no historical tolerance. Read the raw misses and the stairs as well. No second verdict yet.
