"""Build school.patch in a temporary directory. Test actual surfaces, in metres."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
VISION = ROOT / 'pipeline/vision'
work = ROOT / 'work'
work.mkdir(exist_ok=True)
with TemporaryDirectory(dir=work) as folder:
    subprocess.run(['patch', '-s', '-o', str(Path(folder) / 'school.py'),
                    str(VISION / 'school.py'), str(HERE / 'school.patch')], cwd=folder, check=True)
    sys.path[:0] = [folder, str(VISION)]
    import school
    assert Path(school.__file__).parent == Path(folder)
    if len(sys.argv) > 1:
        school.M.ASSETS = Path(sys.argv[1]).resolve()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    group, mats, parts = school.build()
    bpy.context.view_layer.update()
    walls, trims, stone, wood, glass, iron, floors, inside = parts
    graph = bpy.context.evaluated_depsgraph_get()
    def tree(obj):
        return BVHTree.FromObject(obj, graph)
    floor, inner, wall, metal, pane = map(tree, (floors, inside, walls, iron, glass))
    def check(obj, x, y, z, expect, axis=(0,0,-1)):
        p = obj.ray_cast((x, y, z), axis)[0]
        assert p is not None and abs(p[2 if axis[2] else 0] - expect) < .003, (x, y, z, p, expect)
    for x,y,z in [(39.77,7.6,4.5), (39.77,8.1,4.5), (42.1,4,4.5), (39.77,11.10,5.5),
                  (44,8.5,.75+11*3.75/23), (46.8,12,5.5)]:
        check(floor,x,y,6,z)
    check(floor,42.1,4,6,9.4,(0,0,1))
    for k in range(6):
        check(inner,39.77,9.54+.28*k,6,4.5+(k+1)/7)
    for k in range(11):
        check(inner,43.48-.28*k,8.5,5,.75+(k+12)*3.75/23)
    assert inner.ray_cast((39.77,8.45,5.4),(0,-1,0),1.2)[0] is None
    for y in school.WINDOWS:
        check(wall,50.5,y,1.25,50,(-1,0,0))
    assert wall.ray_cast((50.5,school.ENTRY,1.25),(-1,0,0),1.5)[0] is None
    check(metal,44.5,13.93,12,43.485,(-1,0,0))
    check(metal,43,.2,11.35,42.50,(-1,0,0))
    def lit(y):
        return pane.ray_cast((44.5,y,7.30),(-1,0,0),1.6)[0] is not None
    hits = [lit(25 + k/100) for k in range(640)]
    assert sum(a and not b for a,b in zip(hits,hits[1:])) == 7
    print('School passed',len(parts),'parts',sum(len(o.data.polygons) for o in parts),'faces')
