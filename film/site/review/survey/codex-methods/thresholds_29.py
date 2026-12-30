"""Read the saved sections from gates_29 and terrace_29. Only standard Python.
    python3 thresholds_29.py path/to/directory
Use gates.csv, sills.csv and flights.csv from the same run. No interpolation
over a missed ray. Report changes in millimetres and positions in metres.
"""
import csv
from itertools import groupby
from pathlib import Path
import sys


def top(r):
    return max(float(r[k]) for k in ("walk", "road", "kerb", "yard", "soil", "step",
                                    "earth", "footing", "tread_or_floor") if r.get(k))


def groups(home, name, *keys):
    with (home / (name + ".csv")).open(newline="") as f:
        for label, rows in groupby(csv.DictReader(f), lambda r: tuple(r[k] for k in keys)):
            yield label, list(rows)


def drops(points):
    return [(float(b["d"]), round((top(a) - top(b))*1000, 2)) for a, b in zip(points, points[1:])]


def run(home):
    gates = list(groups(home, "gates", "site", "gate"))
    assert len(gates) in (7, 8)
    for label, rows in gates:
        street = next(r["walk"] for r in rows if float(r["into"]) == -0.3)
        yard = next(r["yard"] for r in rows if float(r["into"]) == 0.3)
        assert street and yard, label
        diff = round(1000 * (float(yard) - float(street)), 2)
        print(*label, "walk and private paving", street, yard, "difference", diff)
        assert diff >= 0, (label, "lower path")

    reports = list(groups(home, "sills", "site", "gate", "offset"))
    assert len(reports) == 3 * len(gates)
    count, bare = 0, 0
    for label, rows in reports:
        count += len(rows)
        misses = [float(r["d"]) for r in rows
                  if not any(r[k] for k in ("walk", "road", "yard", "tread_or_floor"))]
        bare += len(misses)
        central = [r for r in rows if abs(float(r["d"])) <= 0.3]
        assert len(central) == 13
        change = [v for d, v in drops(central)]
        print(*label, "largest change in 50 mm", max(map(abs, change)), "down", max(0, max(change)),
              "paving misses", misses)
        assert max(map(abs, change)) < 25, (label, "inspect lip at gate")
    print(count, "stations,", bare, "paving misses over the full tracks")
    if len(gates) == 8:
        assert not bare, "Unpaved approach"

    # End each line on its bottom landing, before it runs into the planted bed.
    for (site, line), rows in groups(home, "flights", "site", "line"):
        if line.startswith("wall"):
            print(site, line, "at -0.30 and +0.20", *(top(r) for r in rows if float(r["d"]) in (-0.3, 0.2)))
            continue
        if line.startswith("garden-"):
            assert len(gates) == 8
            # Stop on the lower landing, before any further change into the bed.
            changes = [v for d, v in drops(rows) if -0.1 <= d <= 2.8]
            steps = [v for v in changes if v > 100]
            print(site, line, len(steps), "risers", steps)
            assert steps and min(steps) >= 130 and max(steps) <= 171, (site, line, steps)
            continue
        end = 2.1 if site in ("villa-03", "villa-04") else 3.9
        steps = [v for d, v in drops(rows) if d <= end and v > 100]
        print(site, line, len(steps), "risers", min(steps), "to", max(steps))
        assert steps and max(steps) <= 171 and min(steps) >= 130, (site, line, steps)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
