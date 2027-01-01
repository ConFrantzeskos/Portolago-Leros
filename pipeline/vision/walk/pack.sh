# pack.sh <key> <in.glb> [share]: the computer's file and the phone's. The thinning may move nothing by more than 1 cm (computer); the phone file is made from the finished one and may move another centimetre, whatever the building's size.
# PYTHON has numpy, scipy and numba.
cd "$(dirname "$0")/../../.."; G=pipeline/web/node_modules/.bin/gltfpack; PY=${PYTHON:-python3}
A=$(python3 - "$2" <<'P'
import json,struct,sys
f=open(sys.argv[1],'rb'); f.read(12); n=struct.unpack('<I4s',f.read(8))[0]; a=json.loads(f.read(n))['accessors'][0]; print(f"{0.01/max(q-p for p,q in zip(a['min'],a['max'])):.7f}")
P
)
$G -i $2 -o /tmp/walk-$1.glb -cc -kn -kv -vp 16 -vc 8 -vn 8 -si ${3:-0.4} -se $A
$PY pipeline/vision/walk/buried.py /tmp/walk-$1.glb site/walks/walk-$1.glb && $PY pipeline/vision/walk/phone.py site/walks/walk-$1.glb site/walks/walk-$1-phone.glb; rm -f /tmp/walk-$1.glb
