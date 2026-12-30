# Casa del Balilla · what changed in the model

**Correction, 30 December.** The count below describes 361. The postcard shows two windows on the curve. A [third beside the porch](balilla-east-30.md) is now built.

29 December 2026 · [Seven prints and the archive](../evidence/balilla-sources.md) · [High hall](balilla-planes-29.md) · [Windows and stairs](balilla-openings-29.md) · [Model](../../../../pipeline/vision/unbuilt.py)

The postcard shows the school between a post and the wall of the hall. In the first model the wall ran right across that gap. From there, three changes are easy to see. The return under the canopy is open. The curve has two windows separated by a broad piece of wall. Walk round to the avenue and the first arch is filled in, the two others open, each with a door further back in the shade.

## The photographs against the saved building

[122 comparisons](balilla-mesh-29.csv). The same cameras and readings for both models in each row. The first is the shell at b45af80. Each figure is the root mean square **distance** from a measured mark in the original picture, in pixels. In the table of individual marks a positive difference is to the right or down. I looked at the overlays from the bench at four times and at eight plain views, including the back. A close fit to a point used in construction measures how well the model carries the reading. It cannot establish the reading's truth.

| Print | Feature | Marks | Earlier | Built | Largest miss now |
|---|---|---:|---:|---:|---:|
| A · air-1940 | Hall coping | 4 | 15.19 | 1.25 | 1.83 |
| N · O0626, north-east | Hall coping | 3 | 16.83 | 2.79 | 4.02 |
| E · O0638, east | Hall coping | 4 | 11.24 | 2.07 | 2.46 |
| R · O0619, before the raids | Two north tips | 2 | 25.83 | 4.35 | 5.00 |
| S · W0145, street looking east | One north tip | 1 | 33.10 | 4.74 | 4.74 |
| B · X0038 fig. 202, revised camera | Hall coping | 3 | 27.04 | 1.38 | 2.10 |
| I · X0015, AIAL 18 postcard, trial camera | Hall coping | 3 | 29.41 | 6.68 | 11.08 |
| O · same print as B, former camera | Hall coping | 3 | 7.47 | 25.09 | 36.35 |
| S / B / I / O | Three crowns | 3 each | 57.17 / 46.47 / 53.77 / 27.76 | 1.52 / 1.42 / 2.05 / 14.00 | 2.44 / 2.11 / 2.67 / 20.45 |
| A / N / E | Heads at the back | 6 each | 8.27 / 16.95 / 9.97 | 3.62 / 4.14 / 1.52 | 4.08 / 4.58 / 1.80 |
| B / I | Two windows on the curve | 8 each | No middle jambs | 2.95 / 4.94 | 3.67 / 5.55 |

A, N and E set the hall. R and S check a very short part of it independently. S and B gave the arches. The hall helped place B. Both hall and arches helped place I. Its southern roof corner still misses by eleven pixels. The older camera O does worse on the new roof. [It stood behind the trim of the shops](balilla-planes-29.md), which hid Customs at all 36 points tried. The shops have stayed where they were.

[Earlier visibility trials](balilla-through-29.csv). On I at x217–249, four rows crossed the old wall at all 20 points. With the return open all 20 reached the school, 117.32–119.06 m away. On B at x1030–1140, 35 of the 36 reached Customs and one was clear. These trials preceded the final repairs to the vaults and stairs. They record the choice between the two arrangements. The school identification here is specific to I. It does not apply to the [panorama O0616](church-prints-29.md).

## Where the photographer stood

Run [photogrammetry.py](../../../../pipeline/engine/photogrammetry.py) on [all 14 ties](balilla-side-29.json). Eight used, six points on Customs withheld. The five starts agreed. RANSAC flagged none. Here the engine reports **per coordinate** RMS in pixels.

| Fit | Used | Withheld | What changed |
|---|---:|---:|---|
| Pinhole | 1.087 | 1.057 | E2861.061 ±0.210 m, N−3872.568 ±0.825 m, height 3.541 ±0.205 m, focal length 809.80 ±18.38 px |
| Two radial terms | 0.869 | 1.000 | k1 +0.233 ±0.135 and k2 +0.020 ±0.353. Station moved 1.27 m in plan |

These are local one-sigma estimates conditional on the ties. Omit the north-west roof tip WN and the station moves 2.47 m. The improvement of 0.057 px on the withheld points gives little reason to add the two lens terms. I put the pinhole result in [the camera table](../../../../pipeline/vision/canon/cameras.json). For the very shallow ray through (1099, 1296.5) a reading error of 1.5 px alone moves the intersection with level 2.81 by up to 17.013 m. Do not transfer the pavement from that mark.

## Metres on the house

- The plot, axes and ground datum 1.50 stay fixed. The high hall runs from x4.79 to 20.86, y−1.13 to 7.58, height 8.90. The north end joins the first arch reveal, 73 mm from the free solution. This makes the hall 16.07 by 8.71. The archived drawing gives the intention. No written survey of the completed house has turned up.
- The porch face is at y−3.566. The arch centres are 3.25 apart against 3.247 measured. Radius 1.08, crown 6.77. The recessed frame has a solid head. Four short rails cross each of the other openings. The base is 1.45 above datum. S suggests 1.38, I 1.46 and B 1.69. The apparent foot in B still reads about half a metre above the pavement. The side arch leads up seven treads to the porch.
- The curve has radius 2.48, height 5.73. The cuts are 1.26 and 1.40 wide with a short head band and sill. G0113 shows two lights one above the other on the south wall. The mast stands off its narrow strip on three brackets. The blank tablet carries no guessed lettering.
- At y12.69 the low wing rises 5.21. The shuttered cut is 1.16 wide. Beside it are a door reached by six treads and a landing, three small high windows and four low recesses. The last recess has a pale filling. The three readings of the last high light span 0.65 m. The deck at 4.21 has two free posts and a third on the return. Their feet are in shade. I kept them vertical. The five pipes, furniture, joinery and colours are interpretations. A dark mark on the roof remains unidentified.
- In [places.toml](../../../../pipeline/vision/canon/places.toml) the two feet are at (20.36, 13.00) and (9.12, 13.30). The built corners at (20.86, 12.69) and (10.14, 12.69) lie 0.774 and 0.951 m from the 1940 marks. The old reference points miss by 0.192 and 0.311 m. The new pair remains inside the 1.2 m allowance for this lost house. Claude to decide whether the reference points should follow them.

## Checks in Blender

The round wall now extends 0.30 m below datum, the front and flights 0.32 m. The earlier round foot had stood 5 cm clear in places. I checked the elevations of the thirteen individual treads and both landings in the saved model. The **counts** remain estimates. The [openings table](balilla.csv) gives the evidence for the windows.

[Mesh audit](balilla-audit-29.csv) with the merged engine at 1406396. Two earlier bare builds had 269 edges with more than two faces in the vaults and 12 in the flights. The face, barrels, back and infill are now separate solids. Each flight has a continuous stepped profile. The audit checks a sample of up to 64 low vertices per eligible object, skips some names including roofs, and tests brightness across all materials in the file. The thin sheet test can miss an open face in a larger object.

I checked the final shell on its own, linked with the town surfaces, then in a fresh bare town with 2,223 objects. The full file gave ten ground meshes and twelve Balilla objects. No edges with more than two faces, zero-area faces or thin sheets flagged. The first bay head and two barrels are listed aloft. Four gaps remain in both town checks, at the glazing, joinery, ironwork and rooms. Their lowest samples are in the basement openings, 0.10–0.21 m above the ground. Glass, bars, frames and the pale infill stand on the sill. These flags are retained.

The shell alone and the linked test give zero colour warnings. The full file gives sixteen across the town, all light or opal glass materials with a maximum channel of 0.905 or 0.965. The object filter leaves this test global. Check their use as luminous or translucent surfaces before changing them. The result does not clear the rest of the town.

The separate check for coincident faces reports none outside and no borrowed light. Eight small indoor pairs remain on the gymnasium's oak rack, 0.003 m² in all. The shell awaits a second builder's inspection.

```sh
P=python3
E=pipeline/engine
T=film/site/review/survey/balilla-side-29.json
"$P" "$E/photogrammetry.py" fit "$T"
"$P" "$E/photogrammetry.py" fit "$T" --distortion
"$P" "$E/photogrammetry.py" ray balilla-side 1099 1296.5 2.81
B=../bl/bin/python
"$P" "$E/gpu_queue.py" run --owner blender --job balilla -- "$B" "$E/scene_graph.py" build balilla --out work/balilla-check --no-usd
"$P" "$E/gpu_queue.py" run --owner blender --job audit -- "$B" "$E/mesh_audit.py" blend work/balilla-check/assets/balilla.blend --prefix Balilla
"$P" "$E/gpu_queue.py" run --owner blender --job town -- "$B" pipeline/vision/town.py -- work/balilla-check/town.blend bare
"$P" "$E/gpu_queue.py" run --owner blender --job audit -- "$B" "$E/mesh_audit.py" blend work/balilla-check/town.blend --prefix Balilla
```
