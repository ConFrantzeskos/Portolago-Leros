"""CPU timing on one building. Standalone Blender Python, in memory only."""
import sys
from pathlib import Path
from time import perf_counter

if __name__ != "__main__" or "bpy" in sys.modules:
    raise SystemExit("Use a fresh standalone Python with bpy installed.")

import bpy

if not bpy.app.background or bpy.data.filepath:
    raise SystemExit("Run in a fresh background process.")
sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "pipeline" / "vision"))
import skins
import unbuilt
import materials

if len(sys.argv) == 2:
    materials.ASSETS = Path(sys.argv[1]).resolve()

bpy.ops.wm.read_factory_settings(use_empty=True)
start = perf_counter()
unbuilt.build("balilla")
bpy.context.view_layer.update()
ready = perf_counter()
print("Balilla", bpy.app.version_string, "objects",len(bpy.data.objects),
      "build seconds", round(ready-start,3), flush=True)
start = perf_counter()
found = skins.twins()
middle = perf_counter()
lent = skins.borrowed()
end = perf_counter()
print("Twin pairs, borrowed corners",sum(map(len,found.values())),len(lent))
print("Seconds twins, borrowed, both",round(middle-start,3),round(end-middle,3),round(end-start,3))
for key, group in sorted(found.items(),key=lambda item:-sum(a for a,_ in item[1].values()))[:5]:
    print(key,len(group),sum(a for a,_ in group.values()),max(group.values()))
