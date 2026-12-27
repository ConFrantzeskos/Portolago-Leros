"""Print the interior camera tests as rooms from scene linear, then measure each.
For the reelenv interpreter. No Blender instance or GPU required.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(root/'pipeline/vision'))
import develop,lightcheck

def proof(src):
    name=src.stem.removeprefix('day-')
    kind={'spring':'shade','away':'high','circle':'high','weight':'shade','balance':'shade','tipping':'shade','leaf':'shade','roof':'shade'}.get(name,'room')
    if name.startswith('summer-noon-'):kind='shade'
    if name in ('summer-nine','crossing'):kind='blue'
    if kind in ('room','shade','blue'):
        w,h=Image.open(src.with_suffix('.jpg')).size
        raw=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',str(src),'-frames:v','1',
                                     '-filter_threads','1','-pix_fmt','gbrpf32le','-f','rawvideo','-'])
        rgb=np.frombuffer(raw,'<f4').reshape(3,h,w)[[2,0,1]].transpose(1,2,0).copy()
        if kind=='blue':
            # Retain the measured exposure of the low lamp, give the tile a deeper black.
            trim,contrast=(-1.32,1.20) if name=='crossing' else (-1.51,1.24)
            img=develop.develop(rgb,develop.meter(rgb)+trim,contrast=contrast,colour=1.05)
        else:
            meter=develop.reading(rgb,middle=.125) if kind=='shade' else None
            img=develop.develop(develop.room(rgb,read=meter),0.)
        dest=src.with_name('room-'+name+'.jpg')
        Image.fromarray(img).save(dest,quality=96,subsampling=0)
    else:
        dest=src.with_suffix('.jpg')
    bad,n,outside=lightcheck.judge(lightcheck.load(dest),kind)
    print(dest.name,kind,'back' if bad else 'ok',len(outside),n,[(q[0],round(q[1],2)) for q in outside], flush=True)

if __name__=='__main__':
    for name in sys.argv[1:]:
        if name.startswith('summer-noon-') or name in ('summer-nine','crossing'):
            proof(root/'work/tower'/(name+'.exr'))
    for src in sorted((root/'work/tower').glob('day-*.exr')):
        if not sys.argv[1:] or src.stem[4:] in sys.argv[1:]:
            proof(src)
