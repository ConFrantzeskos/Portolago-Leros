"""Cloth that is not worn: a flag on its mast, flying, falling slack, coming down. Every point of it at every frame.

python flag.py shot        reads scenes/<shot>.flag.json, writes OUT/alive/<shot>_00.npz"""

import sys
import json
from place import HERE, OUT, scene  # first: it says where the others are
import numpy as np
from pathlib import Path

FPS = 24
KINGDOM = dict(strips=["41704c", "dcd6c6", "a5473a"], shield=True)


def hang(u, v, T, q, wide, high, wind, pole, lean):
    """A cloth on a short staff that leans out from a wall, at one moment, in the staff's own space: the wall is y = 0 and the staff leans
    towards -y. It hangs from the staff by its own weight, breathes, and now and then a gust lifts the fly."""
    w = wind * (1 + 0.55 * np.sin(T * 0.62 + q[0]) + 0.35 * np.sin(T * 1.13 + q[1]))
    gust = 0.10 + 0.75 * np.clip(w, 0.02, 0.9)
    a = np.radians(lean)
    up = np.array([0, -np.sin(a), np.cos(a)])
    along = wide * u
    run = u * 11 - T * (1.7 + 3.4 * wind)
    fold = (0.050 + 0.035 * v) * np.sin(run + q[2] + 1.2 * v) * u**0.6 + 0.028 * np.sin(1.9 * run + q[3] - 2.2 * v) * u + 0.018 * np.sin(v * 5 + u * 6 + q[4] - T * 1.4) * u
    sway = 0.10 * wide * u**1.5 * np.sin(T * 1.05 + q[5])
    head = up * (pole - 0.05) - up * high * v[..., None]
    fall = [along * gust + fold * 0.9 + sway, fold * 0.8 - 0.04 * along + 0.4 * sway, -along * np.sqrt(np.clip(1 - gust**2, 0.05, 1)) * (0.92 + 0.05 * np.sin(v * 4 + q[1]))]
    return head + np.stack(fall, -1)


def lin(h):
    return [((int(h[i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 if int(h[i : i + 2], 16) > 10 else int(h[i : i + 2], 16) / 255 / 12.92 for i in (0, 2, 4)]


def flag(path, ground, frames, kind="state", wide=2.7, high=1.8, mast=7.5, foot=0.0, bearing=100, wind=0.7, lower=None, seed=1, offset=0, pole=True, lean=0, turn=0.0, skin=0.0, **_):
    """path holds the mast's foot. lower is [[seconds, how far up the mast, 0 to 1], ...]; bearing is where the wind blows to.
    With lean, in degrees from upright, it is a staff on a wall, turned as life.flag is, and only the cloth is made."""
    x0, y0 = path[0]
    g = ground if isinstance(ground, (int, float)) else ground[0][2]
    z0 = g + foot
    nu, nv = 64, 34
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
    t = np.arange(frames) / FPS
    up = np.interp(t, *np.array(lower or [[0, 1], [1, 1]], float).T)
    b = np.radians(bearing)
    d = np.array([np.sin(b), np.cos(b), 0])
    s = np.array([np.cos(b), -np.sin(b), 0])
    rnd = np.random.default_rng(seed)
    q = rnd.uniform(0, 6.28, 6)
    P = []
    c, k = np.cos(turn), np.sin(turn)
    for T in t if lean else ():
        P.append(hang(u, v, T, q, wide, high, wind, mast, lean) @ np.array([[c, k, 0], [-k, c, 0], [0, 0, 1]]) + [x0, y0, z0])
    for i, T in enumerate(() if lean else t):
        w = wind * (0.72 + 0.28 * np.sin(T * 0.7 + q[0]) * np.sin(T * 0.43 + q[1]))
        w *= 0.55 + 0.45 * up[i]  # slacker as it comes down into the lee
        run = u * 7.2 - T * 6.4 * (0.6 + 0.5 * w)
        amp = (0.030 + 0.165 * u**0.8) * (0.55 + 0.7 * w) * wide / 2.7
        side = amp * (np.sin(run + q[2] + 0.9 * v) + 0.42 * np.sin(run * 1.9 + q[3] - 1.7 * v) + 0.16 * np.sin(run * 3.7 + q[4] + 3 * v))
        droop = (1 - w) ** 1.3
        a = np.clip(droop * 1.25, 0, 1.35)
        along = wide * u * np.cos(a * u**0.5) * (1 - 0.06 * w)
        fall = wide * u * np.sin(a * u**0.6) * 0.92 + high * v * (1 - 0.10 * droop * u) + 0.035 * np.sin(run * 0.8 + v * 2 + q[5]) * u
        top = z0 + foot * 0 + high + 0.15 + (mast - 0.12 - high - 0.15) * up[i]
        P.append(np.array([x0, y0, top])[None, None] + d * (along + 0.03 + skin)[..., None] + s * side[..., None] - np.array([0, 0, 1.0]) * fall[..., None])
    P = np.array(P)
    parts, out = [], dict(n=frames, kind="flag", take="flag")
    F = lambda c0, c1: [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(c0, c1)]

    def put(name, pts, faces, look):
        k = len(parts)
        parts.append(dict(name=name, look={**look, "color": lin(look["color"])}))
        f = [list(x) for x in faces]
        out[f"p{k}"] = pts.astype(np.float32)
        out[f"s{k}"] = np.array([len(x) for x in f], np.int32)
        out[f"v{k}"] = np.concatenate([np.array(x) for x in f]).astype(np.int32)

    flat = P.reshape(frames, -1, 3)
    cut = [0, nu // 3, nu * 2 // 3, nu - 1]
    if kind in ("state", "kingdom"):
        for k in range(3):
            put("strip" + str(k), flat, F(cut[k], cut[k + 1]), dict(color=KINGDOM["strips"][k], rough=0.85, sheen=0.2))
        # the plain Savoy shield, on both faces: blue edge, red field, white cross
        gu, gv = np.meshgrid(np.linspace(-1, 1, 29), np.linspace(-1, 1, 33))
        half = np.sqrt(np.clip(1 - (np.clip(gv - 0.1, 0, None) / 0.9) ** 2.2, 0, 1))
        cu, cv = (0.5 + gu * half * 0.105) * (nu - 1), (0.5 + gv * 0.27) * (nv - 1)
        iu, iv = np.minimum(cu.astype(int), nu - 2), np.minimum(cv.astype(int), nv - 2)
        fu, fv = (cu - iu)[None, ..., None], (cv - iv)[None, ..., None]
        C = P[:, iv, iu] * (1 - fu) * (1 - fv) + P[:, iv, iu + 1] * fu * (1 - fv) + P[:, iv + 1, iu] * (1 - fu) * fv + P[:, iv + 1, iu + 1] * fu * fv
        n = np.cross(np.gradient(C, axis=2), np.gradient(C, axis=1))
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
        face = lambda col: [(j * 29 + i, j * 29 + i + 1, (j + 1) * 29 + i + 1, (j + 1) * 29 + i) for j in range(32) for i in range(28) if col(i, j)]
        edge = lambda i, j: j < 2 or i < 3 or i > 24 or j > 28
        cross = lambda i, j: abs(i - 13.5) < 3 or abs(j - 13) < 3.4
        for sgn in (1, -1):
            Q = (C + n * 0.006 * sgn).reshape(frames, -1, 3)
            put(f"blue{sgn}", Q, face(edge), dict(color="35507a", rough=0.85))
            put(f"white{sgn}", Q, face(lambda i, j: not edge(i, j) and cross(i, j)), dict(color="dcd6c6", rough=0.85))
            put(f"red{sgn}", Q, face(lambda i, j: not edge(i, j) and not cross(i, j)), dict(color="a03a30", rough=0.85))
    if kind == "state":
        # over a state building or a barracks the shield carries the royal crown: a gold circlet and arches over a red cap
        gu, gv = np.meshgrid(np.linspace(-1, 1, 45), np.linspace(0, 1, 37))
        cu, cv = (0.5 + gu * 0.092) * (nu - 1), (0.5 - 0.285 - gv * 0.185) * (nv - 1)
        iu, iv = np.minimum(cu.astype(int), nu - 2), np.minimum(cv.astype(int), nv - 2)
        fu, fv = (cu - iu)[None, ..., None], (cv - iv)[None, ..., None]
        C = P[:, iv, iu] * (1 - fu) * (1 - fv) + P[:, iv, iu + 1] * fu * (1 - fv) + P[:, iv + 1, iu] * (1 - fu) * fv + P[:, iv + 1, iu + 1] * fu * fv
        n = np.cross(np.gradient(C, axis=2), np.gradient(C, axis=1))
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9

        def what(i, j):
            x, y = -1 + 2 * (i + 0.5) / 44, (j + 0.5) / 36
            ring = (x / 0.95) ** 2 + ((y - 0.20) / 0.60) ** 2
            if y < 0.20:
                return "gold" if abs(x) < 0.72 else ""
            if x * x / 0.012 + (y - 0.90) ** 2 / 0.005 < 1 or (abs(x) < 0.045 and y > 0.78):
                return "gold"
            if ring > 1:
                return ""
            return "gold" if ring > 0.74 or abs(x) < 0.10 or abs(abs(x) - 0.5 * np.sqrt(max(0, 1 - ((y - 0.2) / 0.6) ** 2))) < 0.075 else "cap"

        pick = lambda w: [(j * 45 + i, j * 45 + i + 1, (j + 1) * 45 + i + 1, (j + 1) * 45 + i) for j in range(36) for i in range(44) if what(i, j) == w]
        for sgn in (1, -1):
            Q = (C + n * 0.006 * sgn).reshape(frames, -1, 3)
            put(f"crown{sgn}", Q, pick("gold"), dict(color="b98f3c", rough=0.8))
            put(f"cap{sgn}", Q, pick("cap"), dict(color="8e2f2a", rough=0.85))
    elif kind == "redcross":
        # white cloth with a square red cross, four tenths of the hoist across
        def red(i, j):
            x, y = abs(((i + 0.5) / (nu - 1) - 0.5) * wide), abs(((j + 0.5) / (nv - 1) - 0.5) * high)
            return (x < high * 0.20 and y < high * 0.20 / 3) or (y < high * 0.20 and x < high * 0.20 / 3)

        al = [(j, i) for j in range(nv - 1) for i in range(nu - 1)]
        q4 = lambda j, i: (j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i)
        put("white", flat, [q4(j, i) for j, i in al if not red(i, j)], dict(color="e2ddd0", rough=0.85))
        put("cross", flat, [q4(j, i) for j, i in al if red(i, j)], dict(color="a03a30", rough=0.85))
    elif kind == "greece":
        # the white cross on blue, as it flew over land, or the nine stripes of the sea flag
        blue = lambda i, j: (
            int(j * 9 / (nv - 1)) % 2 == 0
            if not (i < nu * 0.37 and j < (nv - 1) * 5 / 9)
            else not (abs(i / (nu * 0.37) - 0.5) < 0.10 or abs(j / ((nv - 1) * 5 / 9) - 0.5) < 0.10)
        )
        al = [(j, i) for j in range(nv - 1) for i in range(nu - 1)]
        q4 = lambda j, i: (j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i)
        put("blue", flat, [q4(j, i) for j, i in al if blue(i, j)], dict(color="2f5f9a", rough=0.85))
        put("white", flat, [q4(j, i) for j, i in al if not blue(i, j)], dict(color="e6e2d8", rough=0.85))
    if lean:
        out["parts"] = json.dumps(parts)
        return out
    # the mast, its button, and the halyard slapping against it
    a = np.linspace(0, 2 * np.pi, 13)[:-1]
    hs = np.array([0, mast * 0.5, mast, mast + 0.02, mast + 0.10, mast + 0.12])
    rs = np.array([0.050, 0.042, 0.034, 0.060, 0.060, 0.004])
    ring = np.stack([np.stack([x0 + r * np.cos(a), y0 + r * np.sin(a), np.full(12, z0 + h)], 1) for h, r in zip(hs, rs)]).reshape(-1, 3)
    pole and put(
        "mast",
        np.repeat(ring[None], frames, 0),
        [(j * 12 + i, j * 12 + (i + 1) % 12, (j + 1) * 12 + (i + 1) % 12, (j + 1) * 12 + i) for j in range(5) for i in range(12)],
        dict(color="d8d2c2", rough=0.5),
    )
    z = np.linspace(0, 1, 24)
    L = []
    for T in t:
        sw = 0.05 * np.sin(z * np.pi) * (1 + 0.9 * np.sin(T * 5.1 + 1) + 0.5 * np.sin(T * 8.7))
        c = np.stack([x0 + d[0] * (0.07 + sw), y0 + d[1] * (0.07 + sw), z0 + 0.9 + (mast - 1.0) * z], 1)
        L.append(np.stack([c - s * 0.006, c + s * 0.006], 1).reshape(-1, 3))
    put("line", np.array(L), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(23)], dict(color="b9b09a", rough=0.9))
    out["parts"] = json.dumps(parts)
    return out


if __name__ == "__main__":
    name = sys.argv[1]
    (OUT / "alive").mkdir(parents=True, exist_ok=True)
    own = HERE / "scenes" / f"{name}.flag.json"
    jobs = {f"{name}_00": json.loads(own.read_text())} if own.exists() else {}
    for clip, job in (jobs | scene(name).get("flags", {})).items():
        if not (OUT / "alive" / f"{clip}.npz").exists():
            np.savez(OUT / "alive" / f"{clip}.npz", **flag(**job))
            print(clip, job["frames"], "frames")
