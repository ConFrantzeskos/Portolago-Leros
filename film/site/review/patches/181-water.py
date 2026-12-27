"""Apply 181-water.patch to a scratch tree before running. Pass renderer output directory as argument."""
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
sys.path.insert(0, "pipeline/vision")
from lightcheck import water_break


def raw(directory):
    with np.load(root / directory / "lago-04@6.0.npz") as data:
        return data["rgb"]


held, draft = raw("held/final"), raw("stills")
for tag, data in (("held", held), ("alternate pixels", held[::2, ::2]), ("three times the light", held.astype("f") * 3)):
    cut = water_break(data)
    assert cut and abs(cut[0]/len(data) - .807) < .002, tag
    print(tag, cut)
assert water_break(draft) is None and water_break(draft[::2, ::2]) is None
n = len(draft)
for fraction in (.76, .80, .84):
    row = int(n*fraction)
    damaged = draft.copy()
    damaged[row:] *= .3
    assert abs(water_break(damaged)[0] - row) <= 2
partial = draft.copy()
partial[int(n*.8):, :draft.shape[1]//4] *= .3
assert water_break(partial) is None
print("The draft and local change pass. All three simulated breaks are caught.")
