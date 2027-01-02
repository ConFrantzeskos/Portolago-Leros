# Which edge did we read?

**Keep all the differences. Do not move the streets.** I examined the original [1940 print](../../../archive/aerial.jpg) at native pixel spacing and the 2024 tiles at the [saved pixels](kerbs-pixels.csv), then compared the ends of the lines. There is no evidence for dropping a 1940 mark as the wrong kerb on any of these three runs. Five marks project outside the length of the piece being tested. A distance to its end includes the distance along the street.

[All 34 checks](kerb-ends.csv) · [First readings](kerbs.csv) · [Original comparison](comparison.csv)

| Run | Point | Distance to end | Past end | Across the tangent |
|---|---|---:|---:|---:|
| Town hall, bay side | 12A | 5.04 | 4.90 | 1.17 |
| Town hall, square side | 13B | 3.64 | 2.23 | 2.89 |
| Planted island | 21A | 3.39 | 3.09 | 1.40 |
| North street west, 1940 | 24B | 4.32 | 4.23 | 0.86 |
| North street west, 2024 | 39B | 5.75 | 5.73 | 0.48 |

Metres. Labels give the physical row in kerbs.csv and its first or second mark. To repeat, project each published point onto the finite line from [canon.line](../../../../../pipeline/vision/canon.py). At an end, use a chord over the last or first 0.02 m to split the vector into components parallel and perpendicular to that end. The full distances remain in the original comparison. The street check uses the component across the tangent for these five alone. For the three runs in order the revised limits are 2.89, 1.77 and 0.86 m. All remain outside half a metre. This does not establish any continuation past the end.

## Three identifications

- **Post office.** From (264,83) I followed the narrow pale band outside the west end of the seaward wing, round the corner under the arcade, then up the side of the square to (430,127). The line at the foot of the openings is a distinct edge. My two marks at the turn are 0.14 and 0.30 m from the model. The last part merges with shadow near the openings. The 2.89 m across the tangent there remains unexplained. The modern marks are on a short strip inland of the road between parked cars and the bend. They do not reach the square side.
- **Island.** At (1550,636) I followed the light outer band beside the diagonal carriageway. It curves round the nose near (1342,744), then along the avenue. The dark planted interior has its own border. The nose differs by 0.34 m, the far avenue mark by 1.77 m. In 2024 I followed the outside of the paved surround on both sides. A comparison to the tip of the planting would test a different edge. The western paving differs by 3.33 and 4.81 m. I cannot date its outline.
- **North street west.** From (1037,145) to (1158,237) I followed the pale diagonal across the road from the Mercato. The garden boundary turns away at the lane. In 2024 I took the asphalt break on that same far side below the tree and building, up to the junction. The endpoints explain most of the apparent disagreement on both dates. The first points are only 0.49 and 0.11 m off. Neither view resolves the original end stone.

## Hold the upper and lower shops

The [camera](../photo-1940.md) was fitted using eleven corners of the Via Querini shops. These eight kerb picks are useful checks on tracing the bands. They share the registration. Neither the repeated picks nor a second print of the same exposure can test a common displacement. The 2024 runs miss by up to 2.76 and 1.70 m and the old face has not been identified there throughout.

I kept the pixels fixed and used [ray_to_z](../../../../../pipeline/engine/photogrammetry.py) at 0.70, 1.20 and 1.70 m. Recompute the nearest point for each height. The largest gap at the upper shops changes from 0.33 m at the assumed plane to 0.64 or 0.76 m. The lower shops change from 0.47 to 0.80 or 0.70 m. These are sensitivity tests. They do not claim any of the three levels as the true level along the whole street.

Both blocks need an independent check before a half-metre pass. Hold out the shops from a camera solution and check the visible kerb with independently surveyed street levels, or locate the same surviving stones in a second measured view. Keep the original margins and traced curves in the meantime. The two open jobs record the reason.
