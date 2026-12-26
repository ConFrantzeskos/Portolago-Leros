"""Compare alpha coverage as data. Never register, warp, crop or write a picture."""
import hashlib
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
CASES = [
    ("palms", "fronds", "green", "trunks", "d0666aa398af62e5e21a4a60e32fdd722e3e782c1f80c1f8a7efb1560ed69d1a"),
    ("dinner", "glass", "table", "columns", "b44cff8e779528987e03d764e9855f9addc94898a2f24f6b54507261f31e89c9"),
]


def read(name):
    return Image.open(HERE / (name + ".png"))


def evaluate(original, test, matte, front, signature):
    plate = read(original)
    if hashlib.sha256(Path(plate.filename).read_bytes()).hexdigest() != signature:
        raise ValueError("Changed reference")
    layer = read(test)
    alpha = np.asarray(layer.getchannel("A"), dtype=np.float64) / 255
    m, f = read(matte), read(front)
    if plate.size != m.size or f.size != m.size or m.mode != "L" or f.mode != "L":
        raise ValueError("Changed mask")
    # Measure rather than force a match. The target is 640 x 360. For every
    # generated pixel centre, locate the reference pixel it falls inside.
    x = np.floor((np.arange(layer.width) + .5) * plate.width / layer.width).astype(int)
    y = np.floor((np.arange(layer.height) + .5) * plate.height / layer.height).astype(int)
    region = np.asarray(m)[np.ix_(y, x)]
    protected = np.asarray(f)[np.ix_(y, x)] > 0
    clear = (region > 0) & ~protected
    opaque = region == 255
    if not alpha.any() or not opaque.any():
        raise ValueError("No overlap to assess")
    spill = float(alpha[~clear].sum()/alpha.sum())
    missing = float(1.0-alpha[opaque].mean())
    status = "REJECT" if layer.size != plate.size or spill > 0 else "HOLD for full comparison"
    print(f"{test} • {layer.size} on {plate.size} • {status}")
    print(f"Outside the allowed area or over a holdout {spill:.2%} of alpha")
    print(f"Mean alpha missing over a solid white mask {missing:.2%}")
    print("Fully outside the target", f"{alpha[region==0].sum()/alpha.sum():.2%}")
    return status


if __name__ == "__main__":
    for case in CASES:
        evaluate(*case)
