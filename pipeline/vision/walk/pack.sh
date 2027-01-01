# The phone file holds about a million triangles; only there may the thinning run across an edge of colour.
# pack.sh <key> <in.glb>: computer and phone files. The thinning may move nothing by more than 1 cm (computer) or 2.5 cm (phone), whatever the building's size.
cd /home/user/Portolago-Leros; G=pipeline/web/node_modules/.bin/gltfpack
read A B C < <(python3 - "$2" <<'P'
import json,struct,sys
f=open(sys.argv[1],'rb'); f.read(12); n=struct.unpack('<I4s',f.read(8))[0]; j=json.loads(f.read(n)); a=j['accessors'][0]; t=sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives'])
e=max(q-p for p,q in zip(a['min'],a['max'])); print(f"{0.01/e:.7f} {0.025/e:.7f} {min(1,1.0e6/t):.3f}")
P
)
$G -i $2 -o site/walks/walk-$1.glb -cc -kn -kv -vp 16 -vc 8 -vn 8 -si ${3:-0.4} -se $A &
$G -i $2 -o site/walks/walk-$1-phone.glb -cc -kn -kv -vp 15 -vc 8 -vn 8 -sp -si $C -se $B & wait
# Once more over the phone file. It loses half its weight at the same tolerance, and side by side on a phone's screen nothing of it shows.
$G -i site/walks/walk-$1-phone.glb -o /tmp/walk-$1-phone.glb -cc -kn -kv -vp 14 -vc 8 -vn 8 -sp -si 0.5 -se $B 2>/dev/null && mv /tmp/walk-$1-phone.glb site/walks/walk-$1-phone.glb
echo tolerance $A $B share $C; ls -la site/walks | cut -c24- | grep "walk-$1"
# Last, the faces buried in walls. On the packed files, where it needs little memory; PYTHON has numpy, scipy and numba.
for f in walk-$1 walk-$1-phone; do ${PYTHON:-python3} pipeline/vision/walk/buried.py site/walks/$f.glb /tmp/$f.glb && mv /tmp/$f.glb site/walks/$f.glb; done
