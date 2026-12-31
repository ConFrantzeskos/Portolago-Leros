"""Compare south widths at a fixed hall, rear coping level and station.
From the root, run python3 film/site/review/survey/codex-methods/balilla_width_31.py
Only the aerial is reread here. N and E are transcriptions of earlier measurements.
"""
import csv
import math
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, "pipeline/vision")
import bench
import canon


def corner(view, mark, width, height=5.21):
    # unbuilt.balilla at 93497f1, kit.coping projects 0.05 + 0.03.
    x = {"LS": 20.86 + 0.08, "LN": 10.14 - 0.08}[mark]
    y = -1.13 + width + 0.08
    point = (*canon.on_grid("balilla", [(x, y)])[0], height + canon.place("balilla")["level"])
    return bench.seen(view, [point])[0]


def main():
    names = {"A": "air-1940", "N": "centre-north-east", "E": "centre-east"}
    directory = Path("film/site/review/survey")
    marks = {("A", "LS"): (435, 930), ("A", "LN"): (567, 931)}
    with (directory / "balilla-marks-29.csv").open() as file:
        for row in csv.DictReader(file):
            if row["view"] in ("N", "E") and row["mark"] in ("LS", "LN"):
                marks[row["view"], row["mark"]] = float(row["x"]), float(row["y"])
    with Image.open("film/site/archive/aerial.jpg") as photo:
        assert photo.size == (1610, 1064)
        grey = photo.convert("L")
        for x0, x1 in [(485, 521), (535, 556)]:
            def mid(y):
                return sorted(grey.getpixel((x, y)) for x in range(x0, x1))[(x1 - x0) // 2]
            start = max(range(893, 904), key=lambda y: mid(y-1) - mid(y+1))
            end = max(range(924, 937), key=lambda y: mid(y+1) - mid(y-1))
            print(f"columns {x0}–{x1-1}: back {start}, front {end}, span {end-start}")
    for v, name in names.items():
        view = bench.camera(name)
        for width in (13.82, 17.50):
            for mark in ("LS", "LN"):
                xy = corner(view, mark, width)
                miss = math.dist(xy, marks[v, mark])
                # Test the height most favourable to each point, in 1 cm steps.
                best = min((math.dist(corner(view, mark, width, h/100), marks[v, mark]), h/100)
                           for h in range(300, 891))
                print(f"{v} {width:.2f} {mark}  ({xy[0]:.1f}, {xy[1]:.1f})"
                      f"  miss {miss:.1f} px  best {best[0]:.1f} px at {best[1]:.2f} m")


if __name__ == "__main__":
    main()
