"""Make 1600-wide proofs. Only newly encoded pixels leave the working directory."""
import argparse
from pathlib import Path
import sys

import numpy as np
import OpenEXR
from PIL import Image

here = Path(__file__).resolve()
sys.path.insert(0, str(here.parents[5] / "pipeline/vision"))
import develop

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('folder', type=Path)
parser.add_argument('room', choices=['living','porch'])
parser.add_argument('--mode', choices=['traced','lumen'], default='traced')
parser.add_argument('--to', type=Path, default=here.parents[2] / 'pictures/a-north/unreal')
args = parser.parse_args()
tag = 'an-' + args.room
base = args.folder / 'cycles-1920-48' / (tag + '.png')
source, = (args.folder / 'engine').glob('an_' + args.room + '-' + args.mode + '.*.exr')
with OpenEXR.File(str(source)) as exr:
    channels = exr.channels()
    rgb = channels['RGB' if 'RGB' in channels else 'RGBA'].pixels[:,:,:3].astype(np.float32)
if rgb.shape != (1080,1920,3) or not np.isfinite(rgb).all() or rgb.std() < 1.e-6:
    raise ValueError('Invalid frame')
print(source.name, np.percentile(rgb, [0,5,50,95,99.9,100]), 'meter', develop.meter(rgb))
photo = develop.develop(rgb, None, 0, trim=1.7 if args.room=='living' else 0., colour=.95)
args.to.mkdir(parents=True,exist_ok=True)
for name,im in [('cycles',Image.open(base)),(args.mode,Image.fromarray(photo))]:
    assert im.size == (1920,1080)
    im.resize((1600,900), Image.Resampling.LANCZOS).save(args.to / (tag+'-'+name+'.jpg'),quality=92,subsampling=0)
