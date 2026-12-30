"""Replay the differential check in neighbours-29.md against the project camera table.
At repo root run python3.12 -B film/site/review/survey/codex-methods/neighbours_29.py
The Balilla readings use three observed points and three red points per feature.
Project only the red to recover scale. No fit to either photograph or camera is made.
"""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import bench
import canon

VIEWS = [bench.camera(k) for k in ("air-1940", "centre-north-east", "centre-east")]
CUSTOMS = np.array([[0, 758], [365, 431], [0, 421]])
BALILLA = np.array([[380, 755], [785, 390], [285, 395]])
# x of dark opening on plain sheet at the nine stations in neighbours-29.md
CENTRES = [[301.5, 398, 145.5], [592, 691.5, 439.5], [875.5, 992, 725.5]]


def pixels(p, crop):
    return (np.array([bench.seen(c, [p])[0] for c in VIEWS]) - crop) * 4 + 1.5


def locate(lines):
    # Use only red observations to find the local model point for the derivative.
    p = np.array([*canon.settled("balilla")["grid"], 6.])
    for _ in range(7):
        jac = np.column_stack([((pixels(p + d, BALILLA) - pixels(p - d, BALILLA)) / .02).ravel()
                               for d in np.eye(3) * .01])
        p += np.linalg.lstsq(jac, (lines - pixels(p, BALILLA)).ravel(), rcond=None)[0]
    return p, np.max(np.abs(pixels(p, BALILLA) - lines))


def report(name, point, dx):
    d = (pixels(point + [0, .01, 0], BALILLA) - pixels(point - [0, .01, 0], BALILLA))[:, 0] / .02
    metres = dx / d
    print(f"{name:20}  " + " ".join(f"{v:6.2f}" for v in [*dx, *d, *metres, *(metres[0] - metres[1:])]))
    return metres


def main():
    print("Point                   delta x A N E       px / m north A N E   equivalent m A N E    A-N   A-E")
    rear, lights = [], []
    for j, y in enumerate([3, 8.44, 13.89]):
        p = np.array([*canon.on_grid("customs", [(22.25, y)])[0], canon.settled("customs")["level"] + 5.40])
        rear.append(report("Customs " + str(j + 1), p, CENTRES[j] - pixels(p, CUSTOMS)[:, 0]))
    text = (Path(__file__).parent.parent / "balilla-three.md").read_text()
    for row in text.splitlines():
        if not row.startswith("|") or "**" not in row:
            continue
        _, name, *obs, _ = row.split("|")
        values = np.array([[int(v) for v in cell.replace("−", "-").replace("**", "").replace(",", " ").split()] for cell in obs])
        plain, delta = values[:, :2], values[:, 2:]
        p, err = locate(plain - delta)
        if err > 4:
            print("Review the red correspondence", name, "residual", round(err, 1))
        m = report(name.strip()[:20], p, delta[:, 0])
        if name.strip().startswith("High light"):
            lights.append(m)
    assert len(lights) == len(rear) == 3
    for name, pts in (("Customs", rear), ("Balilla lights", lights)):
        m = np.median(pts, axis=0)
        print(name, "median", np.round(m, 3), "A less N, E", np.round(m[0] - m[1:], 3))


if __name__ == "__main__":
    main()
