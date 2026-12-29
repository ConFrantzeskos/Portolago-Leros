# Via Querini · which two chimneys?

29 December · [Before](../evidence/roof-29-before.jpg) · [After](../evidence/roof-29-after.jpg). For Antigravity to judge. Read the unmarked upper half first. The [bench](../../../../pipeline/vision/bench.py) made both sheets from the same [aerial](../../archive/aerial.jpg). Each panel is 3840 × 1092. Add 1100 to y for the red half. The upper panels match pixel for pixel.

## The angular house

I took “corner house” to mean [corner()](../../../../pipeline/vision/querini.py#L948), the house over the café at the east end of the south block. The two small structures were made as solid 0.56 × 0.44 m blocks with 0.72 × 0.60 m caps. Each rose 1.05 m and had no continuation through the roof in this model. I found no source for their dimensions.

| Grid on the roof | Predicted bounds in the earlier panel | Reading on the plain panel |
|---|---|---|
| 2842.6, −3909.2 | x604–649, y470–553 | Speckled roof under a sloping parapet. No matching rectangular margin or continuous shade down either side. |
| 2846.6, −3913.2 | x354–399, y630–713 | A dark patch ends to the left and a shorter mark lies above. Neither runs around this outline. |

The predicted rectangles occupy about 7 by 14 source pixels. There is enough detail for the parapet and the dark return farther right. Neither roof patch has the repeated combination of cap and body one would expect from the same object built twice. This supports **omission of the model pair**. It cannot establish that the whole roof was always empty.

At the left of O0619 one position lies entirely in the black margin and the other is soft against a wall. On O0626 the long bright band runs through the expected positions without a distinct cap. On O0638 the two projections overlap mottled material and a bright band behind the front lip. I find no independent positive identification. The latter two exposures are later and too low to prove absence in 1938.

## A different pair

The [rounded east house](../../../../pipeline/vision/querini.py#L1039) also has two. On the same 6× panel the cap centres are near (2908,658) and (3496,188). The first falls into the dark strip at the foot of the roof house. The second falls on grey. Neither is secure. **Keep that question separate.** The court strips are awaiting the other reading too.

## Check on the change

Only the two entries in corner() were removed. In a direct comparison of the faces supplied to Body.make against 7d75f5b, 8,401 became 8,369. All 32 removed faces belong to the two blocks and their caps, none added. All 408 glass faces match. Rebuilt the full street module, 134 objects. At each position a vertical ray now meets the roof at 9.50 m instead of the cap at 10.55.

The finished Blender meshes triangulate and bevel differently. On the corner object alone, outside both cap footprints plus 1 cm, the [two-way distance test](codex-methods/roof_29.py) checked 130,674 and 130,782 vertices and triangle centres. Both maxima were 8.44 mm. The 99th percentiles were 1.10 and 1.18 mm. These are sample distances, not a proof of identical topology. The skins check on the corner and glass finds 46 exterior and 36 interior overlap pairs compared with 44 and 43 before. No borrowed light in either. The separate terrace warning and the court remain open. This revision has been built on its own, without regenerating the surrounding town.

To repeat, use bench build querini on the earlier revision and this one. Use bench over on each with the arguments below. Keep every result except air-1940 local. The first late view ends at the right edge of its source.

| Camera | Arguments |
|---|---|
| air-1940 | times=6 crop=400,560,1040,742 |
| centre-before-the-raids | times=5 crop=0,308,205,454 |
| centre-north-east | times=5 crop=781,356,1441,489 |
| centre-east | times=5 crop=182,340,708,531 |

Run `../bl/bin/python -B film/site/review/survey/codex-methods/roof_29.py work/before.blend work/after.blend`. The 10 mm comparison limit is a guard for this edit. It is unrelated to the accuracy of the photograph.
