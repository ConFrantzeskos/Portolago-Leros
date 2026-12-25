"""Lay an old photograph over our picture taken from the same spot, so that the page can wipe from one to the other.

python match.py <folder of our pictures> <folder to write> [place ...]

For each place it writes <place>.jpg and <place>-then.jpg, cut to the same 8:5. The first fit is made on points read off both by eye
(corners, lamps, windows). It is then settled on the edges in the two pictures. The photograph is moved and stretched as a whole and
never bent, so whatever still does not meet is a fault of ours or of the print. Needs OpenCV.
"""
import sys
from pathlib import Path

import cv2
import numpy as np

ARCHIVE = Path(__file__).resolve().parents[3] / "film/site/archive"

# The photograph; points as x, y in it and x, y in ours, both on copies 1600 across; the cut as left, top and right in ours at 1600;
# whether the print needs perspective ("plane") or only a flat stretch; and a blur in its own pixels, for a coarse printer's screen.
PAIRS = {
    "carabinieri": ("carabinieri.jpg", [(1198, 491, 1200, 504), (1343, 571, 1339, 586), (1491, 511, 1504, 520), (731, 648, 731, 667), (921, 320, 918, 353),
                                        (1194, 339, 1194, 371), (891, 254, 893, 274), (665, 286, 674, 303), (1143, 503, 1135, 529), (1360, 651, 1371, 672)], (20, 86, 1580), "flat", 1.1),
    "lepida": ("lepida-command.jpg", [(164, 434, 236, 505), (668, 729, 672, 734), (1200, 732, 1090, 735), (289, 80, 319, 180), (609, 31, 588, 130), (960, 33, 885, 139),
                                      (1259, 92, 1141, 201), (258, 240, 310, 325), (549, 246, 553, 330), (1009, 250, 932, 336), (1287, 251, 1158, 337)], (158, 124, 1402), "plane", 0),
    "sangiorgio": ("san-giorgio.jpg", [(0, 0, 0, 0), (1600, 0, 1600, 0), (1600, 1040, 1600, 1040), (0, 1040, 0, 1040)], (22, 30, 1578), "flat", 0),
}


def edges(picture, blur):
    """Where a picture changes, evenly weighted, so that a photograph and a rendering of one thing look alike."""
    grey = cv2.GaussianBlur(cv2.cvtColor(picture, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255, (0, 0), 1.2)
    m = np.hypot(cv2.Sobel(grey, 5, 1, 0), cv2.Sobel(grey, 5, 0, 1))
    m = cv2.GaussianBlur(np.minimum(m, np.percentile(m, 97)), (0, 0), blur)
    return (m - m.mean()) / m.std()


def match(old, ours, points, cut, kind, soft):
    k = ours.shape[1] / 1600
    small = cv2.resize(ours, (1600, round(ours.shape[0] / k)), interpolation=cv2.INTER_AREA)
    if soft:
        old = cv2.GaussianBlur(old, (0, 0), soft)
    s = 1600 / old.shape[1]
    old = cv2.resize(old, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)
    p = np.array(points, np.float32)
    old_at, our_at = p[:, :2].copy(), p[:, 2:].copy()
    if kind == "plane":
        way, mode = cv2.findHomography(our_at, old_at, 0)[0], cv2.MOTION_HOMOGRAPHY
    else:
        way, mode = np.vstack([cv2.estimateAffine2D(our_at, old_at, method=cv2.LMEDS)[0], [0, 0, 1]]), cv2.MOTION_AFFINE
    way = way.astype(np.float32)
    for blur in (8, 4, 2):
        good, m = cv2.findTransformECC(edges(small, blur), edges(old, blur), way if kind == "plane" else way[:2], mode, (3, 200, 1e-7), None, 5)
        way = m if kind == "plane" else np.vstack([m, [0, 0, 1]]).astype(np.float32)
    then = cv2.warpPerspective(old, (way @ np.diag([1 / k, 1 / k, 1])).astype(float), (ours.shape[1], ours.shape[0]), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
    left, top, right = (v * k for v in cut)
    window = np.s_[round(top):round(top + (right - left) / 1.6), round(left):round(right)]
    return ours[window], cv2.cvtColor(then, cv2.COLOR_BGR2GRAY)[window], good


if __name__ == "__main__":
    here, out, *names = sys.argv[1:]
    Path(out).mkdir(parents=True, exist_ok=True)
    for name in names or PAIRS:
        photo, *rest = PAIRS[name]
        now, then, good = match(cv2.imread(str(ARCHIVE / photo)), cv2.imread(f"{here}/{name}.jpg"), *rest)
        cv2.imwrite(f"{out}/{name}.jpg", now, [1, 95])
        cv2.imwrite(f"{out}/{name}-then.jpg", then, [1, 95])
        print(f"{name}: {now.shape[1]} x {now.shape[0]}, edges agree {good:.2f}")
