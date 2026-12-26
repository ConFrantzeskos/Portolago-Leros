"""Weave the clean slabs of a photographed marble floor into continuous stone without joints.

The floor is "floor_tiles_06" of Poly Haven (CC0): sixteen polished slabs of 0.75 m, eight pale and eight dark. The joints are cut away,
stains, chips and scratches are mended, and pieces of the slabs are joined along the cheapest cut, so that the sheet runs on in every
direction. pale.jpg (2.30 m) and dark.jpg (2.11 m) beside this file were made with

    python3 weave.py floor_tiles_06_diff_4k.jpg pale pale.jpg 3072 3
    python3 weave.py floor_tiles_06_diff_4k.jpg dark dark.jpg 2880 5

materials.marble() uses them. Needs numpy and OpenCV; Blender doesn't need this file."""
import sys, cv2, numpy as np
cv2.setNumThreads(1)
src, which, out, N, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
a = cv2.imread(src).astype(np.float32)
H = a.shape[0]; T = H // 4
rng = np.random.default_rng(seed)
# joints: find the grid's offset by the tiles' own contrast
g = cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (0, 0), 3)
def edge(line):
    d = np.abs(np.diff(line, axis=0)).mean(1); return d
def offset(d):
    return int(np.argmax([sum(d[(o + k * T) % (H - 1)] for k in range(4)) for o in range(T)]))
oy, ox = offset(edge(g)), offset(edge(g.T))
tiles, m = [], int(T * 0.035)
for i in range(4):
    for j in range(4):
        ys, xs = (np.arange(oy + i * T + m, oy + (i + 1) * T - m)) % H, (np.arange(ox + j * T + m, ox + (j + 1) * T - m)) % H
        tiles.append(a[np.ix_(ys, xs)])
lum = np.array([t.mean() for t in tiles]); mid = (np.sort(lum)[7] + np.sort(lum)[8]) / 2
pick = [t for t, l in zip(tiles, lum) if (l > mid) == (which == "pale")]
if len(sys.argv) > 6: pick = [pick[int(k)] for k in sys.argv[6].split(",")]
print("grid", oy, ox, "tiles", len(pick), [int(t.mean()) for t in pick], flush=True)
if N == 0:
    cv2.imwrite(out, cv2.hconcat([cv2.resize(t, (430, 430), interpolation=cv2.INTER_AREA) for t in pick[:4]])) if len(pick) <= 4 else cv2.imwrite(out, cv2.vconcat([cv2.hconcat([cv2.resize(t, (430, 430), interpolation=cv2.INTER_AREA) for t in pick[k:k + 4]]) for k in (0, 4)])); sys.exit()
def clean(t):
    """Chewing gum, scratches and chips out: anything far darker or brighter than the stone round it."""
    g = cv2.cvtColor(t, cv2.COLOR_BGR2GRAY); near = cv2.medianBlur(np.clip(g, 0, 255).astype(np.uint8), 151).astype(np.float32); low = cv2.GaussianBlur(g, (0, 0), 2.2)
    bad = ((near - low) > (24 if which == "pale" else 27)) | ((low - near) > (40 if which == "pale" else 78))
    if which == "dark":
        n, lab, st, _ = cv2.connectedComponentsWithStats(((near - low) > 13).astype(np.uint8)); small = st[:, cv2.CC_STAT_AREA] < 5200; small[0] = False
        dense = st[:, cv2.CC_STAT_AREA] > 0.45 * st[:, cv2.CC_STAT_WIDTH] * st[:, cv2.CC_STAT_HEIGHT]; bad |= (small & dense & (st[:, cv2.CC_STAT_AREA] > 60))[lab]
        E = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
        bad |= cv2.dilate((low < 66).astype(np.uint8), E(31)) > 0
        bad |= cv2.dilate(cv2.morphologyEx((low > 118).astype(np.uint8), cv2.MORPH_OPEN, E(13)), E(31)) > 0
    bad = cv2.dilate(bad.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
    return cv2.inpaint(np.clip(t, 0, 255).astype(np.uint8), bad, 9, cv2.INPAINT_TELEA).astype(np.float32), bad
got = [clean(t) for t in pick]; pick = [q[0] for q in got]; spoilt = [q[1] for q in got]; print("mended", [round(float(b.mean()), 3) for b in spoilt])
mean = np.mean([t.mean((0, 1)) for t in pick], 0)
pool = []
for t in pick:
    slow = cv2.GaussianBlur(t, (0, 0), T * 0.22)
    t = t - (0.75 if which == 'pale' else 0.45) * (slow - mean)
    for r in range(4):
        q = np.rot90(t, r).copy(); pool += [q, q[:, ::-1].copy()]
B, O = (320, 96) if which == 'pale' else (680, 200); used = np.zeros(len(pool)); S = B - O
n = round(N / S); N = n * S
out_im, full = np.zeros((N, N, 3), np.float32), np.zeros((N, N), np.uint8)
def seam(e, width):
    """Cheapest cut through a strip e (rows, O): returns the column of the cut in every row."""
    c = e.copy()
    for i in range(1, len(c)):
        up = np.minimum(np.minimum(np.roll(c[i - 1], 1), np.roll(c[i - 1], -1)), c[i - 1]); up[0] = min(c[i - 1][0], c[i - 1][1]); up[-1] = min(c[i - 1][-1], c[i - 1][-2]); c[i] += up
    k = [int(np.argmin(c[-1]))]
    for i in range(len(c) - 2, -1, -1):
        lo = max(0, k[-1] - 1); k.append(lo + int(np.argmin(c[i][lo:k[-1] + 2])))
    return np.array(k[::-1])
for i in range(n):
    for j in range(n):
        ys, xs = np.arange(i * S, i * S + B) % N, np.arange(j * S, j * S + B) % N
        old, have = out_im[np.ix_(ys, xs)], full[np.ix_(ys, xs)]
        best = None
        if not have.any():
            p = pool[rng.integers(len(pool))]; y, x = rng.integers(p.shape[0] - B), rng.integers(p.shape[1] - B); new = p[y:y + B, x:x + B]
        else:
            tries = []
            h3 = cv2.merge([have.astype(np.float32)] * 3)
            for k in sorted(rng.permutation(len(pool)), key=lambda k: used[k // 8 * 8:k // 8 * 8 + 8].sum() * 3 + used[k] * 50)[:14]:
                r = cv2.matchTemplate(pool[k], old, cv2.TM_SQDIFF, mask=h3); y, x = np.unravel_index(np.argmin(r), r.shape); tries.append((float(r[y, x]), int(k), int(y), int(x)))
            tries.sort(); v, k, y, x = tries[rng.integers(3)]; new = pool[k][y:y + B, x:x + B]; used[k] += 1
        e = ((new - old) ** 2).sum(2) + 1.0
        mask = np.ones((B, B), np.float32); r = np.arange(B)
        side = lambda s: s.mean() > 0.9
        if side(have[:, :O]):
            c = seam(e[:, :O], O); mask *= (r[None] >= c[:, None])
        if side(have[:, -O:]):
            c = seam(e[:, -O:], O); mask *= (r[None] < B - O + c[:, None])
        if side(have[:O]):
            c = seam(e[:O].T, O); mask *= (r[:, None] >= c[None])
        if side(have[-O:]):
            c = seam(e[-O:].T, O); mask *= (r[:, None] < B - O + c[None])
        soft = cv2.GaussianBlur(mask, (0, 0), 3.0); soft = np.where(have > 0, soft, 1.0)[..., None]
        out_im[np.ix_(ys, xs)] = new * soft + old * (1 - soft); full[np.ix_(ys, xs)] = 1
    print(i, end=" ", flush=True)
cv2.imwrite(out, np.clip(out_im, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90]); print("\n", N, "px =", round(N / T * 0.75, 3), "m")
