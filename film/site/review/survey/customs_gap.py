"""The customs house on the restorers' air picture of 2024, its camera held by hotel, cinema and Mercato: does it stand where it is drawn? python customs_gap.py (no picture needed, the three corners are written in)."""
import sys,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[4]/'pipeline/vision'))
import canon; from bench import camera,seen
from scipy.optimize import least_squares
c=camera('air-2024-south-west'); xy=np.array(canon.outlines('customs')['customs'].buffer(0.08,join_style=2).exterior.coords)[:-1]
Z=9.36; u=seen(c,np.column_stack([xy,np.full(len(xy),Z)]))
pick=[((5367,1012),4),((6246.5,1052),4),((5852,942),8)]
i=[int(np.hypot(*(u-np.array(p)).T).argmin()) for p,_ in pick]; P=np.column_stack([xy[i],np.full(3,Z)]); Q=np.array([p for p,_ in pick]); w=np.array([1/s for _,s in pick])[:,None]
print('corners',P.round(1).tolist()); print('misses as placed px',(seen(c,P)-Q).round(1).tolist())
for name,free in(('east north up',3),('east north, height held',2)):
    f=lambda d:np.r_[((seen(c,P+np.r_[d,[0]*(3-free)])-Q)*w).ravel(),d[2:]/.15]
    r=least_squares(f,np.zeros(free)); C=np.linalg.inv(r.jac.T@r.jac); print(name,r.x.round(2),'±',np.sqrt(np.diag(C)).round(2),'rms px',np.sqrt(((seen(c,P+np.r_[r.x,[0]*(3-free)])-Q)**2).mean()).round(1))
for d in(-1.3,-2.17): print('moved',d,'east: misses px',(seen(c,P+[d,0,0])-Q).round(1).tolist())
