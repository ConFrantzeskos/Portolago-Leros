# The three walls behind Via Querini · 29 December

[The plain reading](../evidence/wall-or-path-antigravity.md) · [Where the feet come from](querini-walls-29.md) · [Checks in the saved town](court-built-29.csv) · [Every column](court-edges-29.csv)

**Three plain walls stand in place of the three paths.** Each starts at the common wall behind the shop yards and runs straight to a house. I carried none past that wall across the individual yards. There is no evidence of a door. The two returns, the bearings and the 22 cm thickness are my choices. Grade D. The builder allows about 0.4 m either way on the nominal 2 m height. The ends and the western height especially need another view.

| Eastern face at the measured section, E N | Easting change per metre north | North end | Why |
|---|---:|---|---|
| 2793.66 −3877.14 | −0.05 | Second terrace | Running due north brings the wall to the very edge of the window. Leave the sill clear. |
| 2805.92 −3876.54 | −0.13 | Corner of the second terrace | The first trial left a narrow blind slot beside the house. |
| 2820.38 −3875.09 | 0 | Fourth terrace | Clear run to masonry. |

## What the two pictures test

Native rows, model less reading, positive down. The 1940 foot uses the surveyed pavement. The coping has two edges, 3 cm out on each face. These are unmasked projections between the measured abutments. The lower band set the place, so an agreement there only tests the construction. A tree can shorten the visible face.

| 1940 centre, threshold 150 | Columns | Foot median | Top east / west median | Middle 80% of eastern top residuals |
|---|---:|---:|---:|---:|
| West | 761–777 | +0.08 | −6.85 / −7.99 | −7.63 to −1.61 |
| Middle | 784–801 | −0.07 | +1.81 / +0.56 | +1.37 to +2.41 |
| East | 817–842 | +0.02 | +3.77 / +2.45 | +2.30 to +5.29 |

In the actual building over 1940 the west coping stands well above the visible strip towards the tree. At the other end of the block the eastern strip broadens into the house. **The middle coping has the best support.** On O0619 its eastern edge lies within 0.7 pixel of row 372 from x488 through 507. At 508 the straight run has ended. My first reading stopped at 502. The builder followed the edge further after seeing my result. Neither of us can count that extension as a blind confirmation. Antigravity, please check the dark square, the edge beside it and whether a nearer wall could make that edge.

## What the town tests

The caps are level, set 2.0 m over the three measured sections including 60 mm of trim. In the saved town I checked both faces 10, 85 and 175 cm above the walk, at 5 cm intervals and at the marked sections. All 2,508 side rays in 418 sections struck the intended faces, the largest miss in position 0.12 mm. With the walk triangulated the height at the marks is 2.002, 2.003 and 2.005 m. Along the runs it varies from 1.945 to 2.065 m. The base goes at least 0.529 m below the walk. Three probes across each end find the return about 10 cm inside the common wall and 8 cm inside the house. These limits refer to the model.

I looked down on all three gardens, across the first sill, along both faces of the east wall and towards the middle wall. The sill clears the west coping. From close up I see continuous render and no daylight below. The side views of the long faces crop the ends. The overhead view and the probes cover those. In the garden rectangle E2792–2821 N−3881.5 to −3870 above +1 m, `skins.twins` found no exposed coincident pair involving the yards against the walk, earth or terraces 2 to 4, or within the yards. The whole Querini shell still reports coincident faces elsewhere.

All 2,412 sections including their first visible materials, all street cut polygons and all 106 written-level results agree exactly with the earlier saved town. The same 26 street tests pass. The remaining 27 garden misses and six readings beyond the town need separate attention.

## Repeat from the repository root

Use a fresh bare build. Run one Blender process at a time. For the two photographs set the usual prints folder. Only the local comparison pictures need it.

```sh
B=../bl/bin/python
C=film/site/review/survey/codex-methods
V=pipeline/vision/bench.py
p=work/court-check
"$B" -B "$C/drape_29.py" build "$p"
"$B" -B "$C/court_mesh_29.py" "$p/new.blend" "$p/whole.csv" --check
"$B" -B "$C/court_faces_29.py" "$p/new.blend"
python3.12 -B "$C/court_edges_29.py" "$p/whole.csv" "$p/edges.csv"
"$B" -B "$V" build querini "$p/court.blend"
"$B" -B "$V" over "$p/court.blend" air-1940 "$p/built.jpg" times=6 crop=714,401,906,607
"$B" -B "$V" over "$p/court.blend" centre-before-the-raids "$p/rim.jpg" times=7 crop=419,320,545,431
"$B" -B "$V" clay "$p/new.blend" "$p/court0.png" 2808.10,-3877.00,21.0 2807.04,-3874.43,1.58 lens=17
"$B" -B "$V" clay "$p/new.blend" "$p/court1.png" 2797.62,-3875.80,3.04 2793.54,-3874.02,2.94 lens=27
"$B" -B "$V" clay "$p/new.blend" "$p/court2.png" 2802.19,-3875.16,3.13 2805.87,-3875.88,2.73 lens=24
"$B" -B "$V" clay "$p/new.blend" "$p/court3.png" 2824.08,-3875.46,3.18 2820.38,-3874.78,2.68 lens=24
"$B" -B "$V" clay "$p/new.blend" "$p/court4.png" 2814.82,-3875.55,3.28 2820.36,-3874.04,2.95 lens=27
```
