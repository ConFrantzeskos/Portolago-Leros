"""Check for coincident surfaces on the yards and their abutments.
Run with the project Blender Python on a saved bare town from the root.
"""
import os
from pathlib import Path
import sys
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import section_29 as s
import skins

bpy.ops.wm.read_factory_settings(use_empty=True)
s.read(sys.argv[1], [s.yard, s.walk, s.soil, *["S • terrace-" + str(i) for i in (2, 3, 4)]])
hits = []
for (sky, a, b), group in skins.twins().items():
    if s.yard not in (a[0], b[0]):
        continue
    for size, (e, n, z) in group.values():
        if 2792 < e < 2821 and -3881.5 < n < -3870 and z > 1:
            hits.append((sky, a, b, size, e, n, z))
print("Yard pairs in the three gardens", len(hits))
for row in sorted(hits, reverse=True)[:8]:
    print(row)
os._exit(0)
