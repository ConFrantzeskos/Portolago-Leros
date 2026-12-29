"""Compare untreated strips normal to the old road axes. From the repository root, pass
Use z18 x150625 y101912 and 101913 Wayback 12457, GeoEye x150625 y101912 and y101913 and the 1940 print.
and an output directory as arguments. The 2021 shift is from canon/frame.toml.
No added lines. The origin for each section is at the old mapped centre.
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
sys.path.insert(0,"pipeline/vision")
import ruler,canon,bench

def read(img,x,y):
    from scipy.ndimage import map_coordinates
    a=np.asarray(img.convert("RGB"), float)
    return np.stack([map_coordinates(a[...,k],[y,x],order=1,cval=0) for k in range(3)],axis=-1)

def local(e,n):
    from scipy.interpolate import RegularGridInterpolator
    a,b=np.linspace(e.min()-.1,e.max()+.1,9),np.linspace(n.min()-.1,n.max()+.1,9)
    g=np.array([[ruler.pixel_of(*ruler.degrees_of(u,v)) for v in b] for u in a])
    return RegularGridInterpolator((a,b),g)((e,n))-np.array([150625*256+.5,101913*256+.5])

def positions():
    # Simultaneous east and west sections normal to the old avenue axis.
    for name,p,q,start,end in [('north',(2640.862,-3673.400),(2665.883,-3770.087),34,88),('south',(2665.883,-3770.087),(2680.613,-3830.914),9,53),('side',(2665.883,-3770.087),(2727.711,-3759.056),10,39)]:
        v=np.subtract(q,p);v/=np.linalg.norm(v)
        across=np.array([-v[1],v[0]])
        run,offset=np.meshgrid(np.arange(start,end,.05),np.arange(-12,12,.05),indexing='ij')
        e,n=np.array(p)[:,None,None]+v[:,None,None]*run+across[:,None,None]*offset
        yield name,e,n,start

def main(north,south,new_north,new_south,folder):
    joined=Image.fromarray(np.vstack([np.asarray(Image.open(t).convert('RGB')) for t in (north,south)]))
    modern=Image.fromarray(np.vstack([np.asarray(Image.open(t).convert('RGB')) for t in (new_north,new_south)]))
    cam=bench.camera("air-1940")
    for name,e,n,start in positions():
        px=local(e,n)
        x,y=px[...,0],px[...,1]
        x21,y21=np.moveaxis(local(e-.36,n-1.84),-1,0)
        a=read(joined,x21,y21+256)
        b=read(modern,x,y+256)
        # Interpolate height only. All the transforms of the 1940 camera
        # are those of bench.py, applied to the original print.
        from scipy.interpolate import RegularGridInterpolator
        i,j=(np.r_[np.arange(0,L-1,5),L-1] for L in e.shape)
        levels=canon.pavement(e[np.ix_(i,j)],n[np.ix_(i,j)])
        z=RegularGridInterpolator((i,j),levels)(tuple(np.indices(e.shape)))
        assert np.all(np.isfinite(z))
        raw=bench.seen(cam,np.stack([e,n,z],axis=-1).reshape(-1,3)).reshape(e.shape+(2,))
        assert np.all(np.isfinite(raw))
        c=read(bench.picture(cam),raw[...,0],raw[...,1])
        assert all(np.isfinite(t).all() for t in (a,b,c))
        print(name, start, e[0,240],n[0,240],(raw[0,240],raw[-1,240]))
        Image.fromarray(np.hstack([a,b,c]).astype('uint8')).save(Path(folder)/(name+'.png'))
if __name__=='__main__':
    main(*sys.argv[1:])
