# An exposed overlap that the wall check misses

**Hold clearance by a zero count.** [The detector](../../../../pipeline/vision/skins.py#L58) finds an exact duplicate, yet misses a strip 20 cm wide and 3 m high on a pair of plain exposed walls. Keeping their shape and position fixed and changing only the number of faces brings the fault back into the report. This is a test of the tool, with no claim about the presence of that particular strip in a building.

Run [the case](codex-methods/check_skins.py) from the repository root with a fresh standalone Blender Python process. It clears its in-memory factory scene between cases. No saved scenes or renderer are involved.

```sh
python -B film/site/review/survey/codex-methods/check_skins.py
```

Checked twice with Blender 4.5.18 LTS and the file from commit `2a1485f` (blob `b12f83d`). Exit 1 at case 7 is intentional while the miss persists. The assertions test detection and affected corners. The area column is a diagnostic.

## Two rectangles

Both surfaces face the same way in the plane y = 0, exposed to empty space. Each spans z = 0 to 3 m. One spans x = 0 to 2 m and the other x = d to d + 2 m. The common area for 0 ≤ d ≤ 2 is 3 × (2 − d) square metres, independent of triangulation.

| Offset d in m | Pieces across each wall | Common m² | Hit triangles | Sum printed as m² |
| --- | --- | --- | --- | --- |
| 0.00 | 1 | 6.00 | 4 | 12.00 |
| 1.60 | 1 | 1.20 | 2 | 6.00 |
| **1.80** | **1** | **0.60** | **0** | **0.00** |
| 1.80 | 2 | 0.60 | 2 | 3.00 |
| 1.80 | 10 | 0.60 | 4 | 1.20 |
| 2.00 | 1 | 0 | 0 | 0 |
| 2.01 | 1 | 0 | 0 | 0 |

The two other controls also gave zero. One reverses the second face. The other separates parallel faces by 0.8 mm, the offset used in the kit.

The [four sample positions](../../../../pipeline/vision/skins.py#L59) stay at least 15% of the width from the outside vertical edges of these two triangles. That is 30 cm on a 2 m wall. The shared strip occupies the last 20 cm of one and the first 20 cm of the other. No sample falls in it. Splitting each wall in half puts a sample 15 cm from the end.

The [area sum](../../../../pipeline/vision/skins.py#L97) adds the complete triangles that received a hit. That can count both surfaces and extend well beyond their shared region. Do not read it as square metres to repair.

**For the builder.** Use bounding boxes to shortlist pairs, check plane distance and direction, then intersect each pair of projected triangles on their common plane. Reject contact of zero area. Test exposure inside each positive intersection. Count unordered pairs once and label the reported quantity. Retain these subdivisions as controls. More samples alone leave the same failure on thinner strips.

## Borrowed light

A 6 m² wall and a 1 mm strip share two vertices. The strip is marked as a rounded face and comes last. The test uses the corner normal and sharp edge attributes used by [the kit](../../../../pipeline/vision/kit.py#L604).

- Matching directions gave zero warnings.
- Giving the strip a perpendicular direction on the unsplit join flagged both wall corners at (2, 0, 0) and (2, 0, 3).
- Marking the shared edge sharp gave zero again.

These three controls check the corner comparison in memory. They do not establish what a particular picture looks like, or cover the saved-file path, which skips this check. A second reader should run the case independently before relying on a change.
