"""CPU proofs from the same isolated flat, shift, aspect and exposure as the export."""
import argparse
import json
from pathlib import Path
import sys
import time

import bpy
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "pipeline/vision"))
import farm

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('folder', type=Path)
parser.add_argument('--width', type=int, default=1920)
parser.add_argument('--samples', type=int, default=128)
parser.add_argument('--threads', type=int, default=4)
parser.add_argument('--views', nargs='+', default=['an-living', 'an-porch'])
args = parser.parse_args()
root = args.folder.resolve()
out = root / f'cycles-{args.width}-{args.samples}'
out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'house.blend'))
scene = bpy.context.scene
scene.render.threads_mode, scene.render.threads = "FIXED", args.threads
scene.cycles.device = 'CPU'
scene.render.compositor_device = 'CPU'
sites = json.loads(scene['sites'])
# Extra angle for inspecting the corner where two hems meet.
views = sites['villa-03']['views']
views['cloth'] = dict(views['an-living'], at=(22.57, 1.27, 1.57),
                      to=(23.51, 2.10, 1.21), lens=36, trim=.65, level=False)
for name in args.views:
    start = time.monotonic()
    path = out / name
    spec = farm.view(sites, 'villa-03', name)
    rgb = farm.one(scene, spec, 0, args.width, args.samples, path)
    farm.develop_to(rgb, spec, path.with_suffix('.png'))
    with Image.open(path.with_suffix('.png')) as im:
        im.save(path.with_suffix('.jpg'), quality=92, subsampling=0)
    print(name, 'CPU', round(time.monotonic()-start, 1), 's', flush=True)
