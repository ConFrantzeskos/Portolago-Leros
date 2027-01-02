"""Does the square stand where it is drawn, when nothing on it may help to place the cameras?

    python square_out.py            (numpy and scipy, from anywhere, a few seconds)

Four photographs, read by Antigravity (evidence/*-ties.json); for O0693 Codex's own marks are added (bend-corners-29.csv). Hotel, cinema, town hall and
Mercato are the square. Each camera is settled on customs house, shops, school, Balilla and the houses behind alone. Then the marks on the square say where
the square stands, as one piece: so far east, so far north, so far up. The same is done with each picture left out, and with the square really moved by
0.9 m, which must come back. The last table lets the square help to place the cameras: what it hides then is the reason for the whole test."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "pipeline/vision"))
from bench import KEYS, seen                                              # noqa: E402

SQUARE = ("mercato", "market", "hotel", "cinema", "wing", "town hall")    # "wing" is the sea wing of the town hall
BEND = 0.04                                                              # how far a lens may bend the edge of a picture, as a share
READ = 2.0                                                               # pixels: what one reading is good to
SHOTS = {}
for n in ("e0051", "o0615", "o0626", "o0693"):
    d = json.loads((HERE.parent / "evidence" / f"{n}-ties.json").read_text())
    T = [(t["at"], t["is"], t["what"].lower().startswith(SQUARE)) for t in d["ties"]]
    if n == "o0693":
        T += [([float(r["x"]), float(r["y"])], [float(r[k]) for k in "ENZ"], False) for r in csv.DictReader(open(HERE / "bend-corners-29.csv")) if r["match"] == "firm"]
    SHOTS[n] = dict(at=np.array([t[0] for t in T], float), at3=np.array([t[1] for t in T], float), sq=np.array([t[2] for t in T]), start=d["start"],
                    focal=d.get("focal"), mid=[(v - 1) / 2 for v in d["picture"]])


def view(x, s, P):
    """Where points fall, through a lens that may bend the edges of the picture: the eighth figure, per half width squared."""
    q = seen(dict(zip(KEYS, map(float, x)), centre=s["mid"]), P) - s["mid"]
    return s["mid"] + q * (1 + x[7] * ((q / s["mid"][0]) ** 2).sum(1))[:, None]


def soft(e):
    return np.sign(e) * np.sqrt(2 * (np.sqrt(1 + (e / READ) ** 2) - 1))


def solve(s, at, use):
    """The camera from the marks allowed, and how loosely they hold it."""
    a = s["start"]
    a = [a[k] for k in KEYS] if isinstance(a, dict) else a[:7]
    a = [*a, 0.0]
    f = s["focal"] or [a[6], 0.15 * a[6]]
    off = lambda x: np.r_[soft((view(x, s, s["at3"][use]) - at[use]).ravel()), (x[6] - f[0]) / f[1], x[7] / BEND]
    r = min((least_squares(off, np.array(a, float) + j, x_scale=[1, 1, 0.3, 1, 1, 1, a[6] / 20, 0.02]) for j in ([0] * 8, [4, 0, 0, 3, 0, 0, 0, 0], [-4, 0, 0, -3, 0, 0, 0, 0], [0, 4, 0, 2, 0, 0, 0, 0], [0, -4, 0, -2, 0, 0, 0, 0])), key=lambda r: r.cost)
    e = view(r.x, s, s["at3"][use]) - at[use]
    spare = max(e.size - 8, 1)
    worse = max(1.0, np.sqrt((e ** 2).sum() / spare) / READ)               # a picture that misses its own marks is trusted so much the less
    return r.x, np.linalg.pinv(r.jac.T @ r.jac) * worse ** 2, READ * worse


def where(moved=(0, 0, 0), leave=None, hide=True):
    """The place of the square against its drawn place, by all pictures together, each weighed by how well its own camera is held."""
    A, b = np.zeros((3, 3)), np.zeros(3)
    told = {}
    for n, s in SHOTS.items():
        if n == leave:
            continue
        sq = s["sq"]
        at = s["at"].copy()
        x, *_ = solve(s, at, ~sq)
        at[sq] += view(x, s, s["at3"][sq] + moved) - view(x, s, s["at3"][sq])          # the square really stands elsewhere
        x, C, px = solve(s, at, ~sq if hide else np.ones(len(sq), bool))
        P = s["at3"][sq]
        e = (at[sq] - view(x, s, P)).ravel()
        G = np.column_stack([(view(x, s, P + 0.1 * k) - view(x, s, P)).ravel() / 0.1 for k in np.eye(3)])
        D = np.column_stack([(view(x + h, s, P) - view(x, s, P)).ravel() / 1e-3 for h in 1e-3 * np.eye(8)])
        W = np.linalg.inv(D @ C @ D.T + px ** 2 * np.eye(len(e)))
        A += G.T @ W @ G
        b += G.T @ W @ e
        told[n] = (int((~sq).sum()), int(sq.sum()), np.sqrt((e ** 2).mean()), np.sqrt(np.diag(D @ C @ D.T).mean()), px, x[7])
    V = np.linalg.inv(A)
    return V @ b, np.sqrt(np.diag(V)), told


if __name__ == "__main__":
    say = lambda t, v, m: print(f"{t:44} east {v[0]:+.2f} ± {m[0]:.2f}   north {v[1]:+.2f} ± {m[1]:.2f}   up {v[2]:+.2f} ± {m[2]:.2f} m")
    v0, m0, told = where()
    for n, (a, b, e, c, p, k) in told.items():
        print(f"{n}: camera on {a} marks off the square; the {b} marks on it miss by {e:.1f} px, the camera alone may be {c:.1f} px out there; its own marks miss by {p:.1f}, bend {k:+.3f}")
    say("THE SQUARE, held back", v0, m0)
    for n in SHOTS:
        say(f"  without {n}", *where(leave=n)[:2])
    good = True
    for what, mv in (("0.9 m east", (0.9, 0, 0)), ("0.9 m north", (0, 0.9, 0)), ("0.9 m west", (-0.9, 0, 0)), ("0.9 m south", (0, -0.9, 0))):
        v, m, _ = where(mv)
        h, k, _ = where(mv, hide=False)
        g = np.abs(v - v0 - mv).max() < 0.15
        good &= bool(g)
        say(f"planted {what}, square held back", v - v0, m)
        say("        the same, square helping", h - where(hide=False)[0], k)
    print("the planted error comes back" if good else "THE PLANTED ERROR IS LOST")
    sys.exit(not good)
