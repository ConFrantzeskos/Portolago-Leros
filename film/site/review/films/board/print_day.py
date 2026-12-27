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
    if name in ('summer-nine','summer-enter','summer-from-road','summer-opening','summer-crowns','crossing'):kind='blue'
    if name.startswith('white-'):kind='low'
    if kind in ('room','shade','blue','low'):
        w,h=Image.open(src.with_suffix('.jpg')).size
        # These are Blender's 16-bit RGBA EXRs. Keep the native half floats through
        # the pipe. Going through the pixel format converter can clip light above 1.
        raw=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',str(src),'-frames:v','1',
                                     '-c:v','rawvideo','-threads','1','-pix_fmt','+gbrapf16le','-f','rawvideo','-'])
        rgb=np.frombuffer(raw,'<f2').reshape(4,h,w)[[2,0,1]].transpose(1,2,0).astype('f')
        if kind=='low':
            trim,colour,contrast,warmth={
                'white-shadow':(-.45,.78,1.12,-1.45),
                'white-rungs':(-.30,.75,1.08,-2.0),
            }[name]
            img=develop.develop(rgb,trim=trim,contrast=contrast,colour=colour,warmth=warmth)
        elif name=='crossing':
            img=develop.develop(rgb,develop.meter(rgb)-1.32,contrast=1.20,colour=1.05)
        elif kind=='blue':
            # Let the glass keep its colour. Use the same shoulder on the entire negative.
            trim,contrast,tint,colour={
                'summer-nine':(-1.62,1.31,-.08,1.01),
                'summer-enter':(-1.34,1.37,-.10,1.),
                'summer-from-road':(-1.34,1.37,-.10,1.),
                'summer-opening':(-2.02,1.35,.14,1.07),
                'summer-crowns':(-2.02,1.35,.14,1.07),
            }[name]
            light=rgb*2**(develop.meter(rgb)+trim)
            over=np.maximum(light-.78,0)
            rolled=light-over+over/(1+over/.80)
            img=develop.develop(rolled,0,contrast=contrast,warmth=tint,colour=colour)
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
    folder=root/'work/tower'
    if '--plate' in sys.argv:
        sys.argv.remove('--plate')
        folder=folder/'plates'
        if len(sys.argv)!=2 or sys.argv[1] not in ('spring','summer-nine','summer-noon-nine'):
            raise SystemExit('Use --plate with just one of spring, summer-nine, summer-noon-nine')
        rawname='day-spring' if sys.argv[1]=='spring' else sys.argv[1]
        if not (folder/(rawname+'.exr')).is_file():
            raise SystemExit('No negative for '+rawname)
        if Image.open(folder/(rawname+'.jpg')).size!=(2880,1620):
            raise SystemExit('Unexpected plate dimensions')
    for name in sys.argv[1:]:
        if name.startswith(('summer-','white-')) or name=='crossing':
            proof(folder/(name+'.exr'))
    for src in sorted(folder.glob('day-*.exr')):
        if not sys.argv[1:] or src.stem[4:] in sys.argv[1:]:
            proof(src)
