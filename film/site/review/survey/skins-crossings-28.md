# Checking exposed overlaps · 28 December

[Patch](../../../../pipeline/vision/skins.py) · [Cases](codex-methods/check_skins.py) · [One building](codex-methods/time_skins_28.py) · [Original failure on the earlier detector](skins-28.md).

**The 0.20 × 3.00 m strip reports 0.600 m² with one, two or ten divisions.** On a fresh standalone Blender 4.5.18 Python all twelve original cases pass. The nine pairs now check the sum as well as detection. The three corner normal checks give 0, 2 and 0 as before.

| Two walls 2 × 3 m | Divisions | Triangle pairs | Pair area m² |
|---|---:|---:|---:|
| Coincident | 1 | 2 | 6.000 |
| 0.01 gap, edge contact, reversed second face, 0.0008 between planes | 1 each | 0 each | 0 |
| 0.40 overlap | 1 | 3 | 1.200 |
| 0.20 overlap | 1 | 3 | 0.600 |
| 0.20 overlap | 2 | 3 | 0.600 |
| 0.20 overlap | 10 | 2 | 0.600 |

Further controls passed for an empty scene, translated edge contact (0.7 + 1.3 in single precision), three rotations, partial and complete cover, and two 1 × 0.05 m strips divided twenty ways. That last pair had disappeared under the two former triangle area limits. It now reports 0.010 m². A separate reader also checked the intersection calculation against 250 rotated pairs before the final small-face and contact changes.

## What changed

The spatial index shortlists bounding boxes. The larger face owns each pair, with index breaking ties. A dominant axis chooses the index, allowing near-parallel mates on either side of an axis tie. Both triangles must face the same way (dot at least 0.9999), with all corners within 0.000030 m of the opposite plane, allowing a numerical margin of 0.00000000001 m. The actual intersection is in orthonormal coordinates on the larger triangle, with a separating-edge test ahead of polygon clipping.

Count a triangle pair once. Reject areas up to 0.000000001 m² and slivers where twice the area divided by perimeter is at most 0.000001 m. Test visibility from the intersection centroid and halfway to its vertices, giving priority to a clear sky ray. The old four points on the parent face are gone. The borrowed-normal check is unchanged.

**Limits.** Exposure is still sampled. A thin uncovered edge could escape. The area is the whole intersection for each pair with an open probe, even if partly covered. Three coincident sheets give three pairs. Pair totals are neither a union nor the exact area to repair. Counts depend on triangulation. Do not compare them with the old count of hit triangles.

## Timing

From the repository root, in separate fresh processes with Blender's Python, NumPy and Shapely 2. Run `python -B film/site/review/survey/codex-methods/check_skins.py` and `python -B film/site/review/survey/codex-methods/time_skins_28.py`. The timing command also accepts a read-only asset directory as its last argument.

Balilla in memory, 26 objects. Construction 3.128 s, then **3.876 s for intersections and exposure**, 0.037 s for borrowed normals, 3.913 s total inspection. One run, no render. 66 pairs flagged and zero borrowed corners. The largest pair is 0.03584 m² near (−0.49, −3.08, 4.13). Check the cream and white surfaces there. This times one building only. Whole-town memory and time remain untested.
