"""The second reader's kerb marks on the 1940 picture, laid on each street at its own height. Run from pipeline/vision. See readings-03/kerb-levels.md."""
import csv,sys,tomllib,numpy as np
sys.path[:0]=['.','../engine']
import canon
from photogrammetry import ray_to_z as _r
def ray_to_z(c,x,y,z):
    p=_r(c,x,y,z); q=p.get('point',p) if isinstance(p,dict) else p
    return (q['east'],q['north'],z) if isinstance(q,dict) else q
from shapely.geometry import LineString,Point
D='../../film/site/review/survey/readings-03/'
cam=tomllib.load(open('canon/frame.toml','rb'))['sources']['oblique_1940']['camera']
L={k:np.array([q[:2] for q in canon.line(v)]) for k,v in canon.layer('streets')['lines'].items()}
W={(r['item'],r['line'],r['end']):r['note'] for r in csv.DictReader(open(D+'comparison.csv')) if r['file']=='kerbs.csv'}
def ground(x,y):
    p=ray_to_z(cam,x,y,1.2)
    for _ in range(12):
        z=float(np.ravel(canon.pavement(np.array([p[0]]),np.array([p[1]])))[0]); p=ray_to_z(cam,x,y,z+0.0)
    return p[0],p[1],z
def miss(line,e,n):
    """Signed distance to the finite kerb. Only a real end warrants an extended tangent."""
    edge = LineString(line)
    p = Point(e, n)
    at = edge.project(p)
    foot = edge.interpolate(at)
    start = edge.interpolate(max(0, at - 0.01))
    finish = edge.interpolate(min(edge.length, at + 0.01))
    dx, dy = finish.x - start.x, finish.y - start.y
    x, y = e - foot.x, n - foot.y
    cross = dx * y - dy * x
    if not edge.is_closed and (at == 0 or at == edge.length):
        return cross / np.hypot(dx, dy), abs(x * dx + y * dy) > 1e-9
    return np.copysign(p.distance(foot), cross), False
if __name__=="__main__":
    out={}; rows=[]
    for r in csv.DictReader(open(D+'kerbs-pixels.csv')):
        if '1940' not in r['source']: continue
        k=r['item'].replace('lines.',''); note=W.get((k,r['kerbs_csv_line'],{'A':'1','B':'2'}[r['point']]),'?')
        p0=ray_to_z(cam,float(r['x']),float(r['y']),1.2); e,n,z=ground(float(r['x']),float(r['y']))
        m0,_=miss(L[k],p0[0],p0[1]); m1,past=miss(L[k],e,n); rows.append((k,r['kerbs_csv_line'],r['point'],z,m0,m1,past,note,abs(p0[0]-float(r['east']))+abs(p0[1]-float(r['north'])))); out.setdefault(k,[]).append((m0,m1,z,note))
    print("replay error max",max(q[-1] for q in rows))
    for k,v in out.items():
        g=[q for q in v if q[3] not in ("hotel boundary uncertain", "arcade apron")]; print(f"{k:20s} n{len(g):2d} level {min(q[2] for q in g):.2f}-{max(q[2] for q in g):.2f}  at 1.20: worst {max(abs(q[0]) for q in g):.2f} mean {np.mean([q[0] for q in g]):+.2f}   at the street's level: worst {max(abs(q[1]) for q in g):.2f} mean {np.mean([q[1] for q in g]):+.2f}  ",[round(q[1],2) for q in g])
    w=csv.writer(open(D+'kerb-levels.csv','w'),lineterminator='\n'); w.writerow(['item','kerbs_csv_line','point','street_level_m','across_at_1.20_m','across_at_the_street_m','past_the_end','note'])
    for k,l,p,z,a,b,past,note,_ in rows: w.writerow([k,l,p,f'{z:.2f}',f'{a:+.2f}',f'{b:+.2f}','yes' if past else '',note])
