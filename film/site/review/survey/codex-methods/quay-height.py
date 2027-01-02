"""Read the two photographed vertical spans. Run with Python 3 and no arguments."""

import csv
import itertools
import math
from pathlib import Path


def span_ratio(edge, water, head, foot):
    """Rows increase down from zero in the original embedded image."""
    if not all(map(math.isfinite, (edge, water, head, foot))):
        raise ValueError("missing pick")
    if water <= edge or foot <= head:
        raise ValueError("zero or reversed span")
    return (water - edge) / (foot - head)


def envelope(*picks):
    """Each pick is (centre, half width). Edges may move independently."""
    if len(picks) != 4 or any(r < 0 for _, r in picks):
        raise ValueError("expected four picks with nonnegative radii")
    limits = [(p - r, p + r) for p, r in picks]
    values = [span_ratio(*end) for end in itertools.product(*limits)]
    return span_ratio(*(p for p, _ in picks)), min(values), max(values)


def tests():
    # 1.80 m rod, 1.35 m drop. 20 px/m, with one pixel of doubt per endpoint.
    fixture = ((90, 1), (117, 1), (20, 1), (56, 1))
    answer = envelope(*fixture)
    if answer != (0.75, 25 / 38, 29 / 34) or not math.isclose(answer[0] * 1.8, 1.35):
        raise RuntimeError("planted scale or bounds")
    if envelope(*((x * 3 + 7, d * 3) for x, d in fixture)) != answer:
        raise RuntimeError("change after crop or enlargement")
    # A reflection picked 6 rows too low must fall beyond the original interval.
    if span_ratio(90, 123, 20, 56) <= answer[2]:
        raise RuntimeError("missed reflected edge")
    for index, bad in [
        (1, (87, 0)),
        (1, (92, 1)),
        (3, (16, 0)),
        (3, (22, 1)),
        (2, (50, -1)),
        (1, (math.nan, 0)),
    ]:
        trial = list(fixture)
        trial[index] = bad
        try:
            envelope(*trial)
        except ValueError:
            continue
        raise RuntimeError("accepted bad span or radius")
    print("Planted scale, bounds, resampling and bad picks checked.")


if __name__ == "__main__":
    tests()
    table = Path(__file__).with_suffix(".csv")
    with table.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            picks = [
                (float(row[k]), float(row[k + "_err"]))
                for k in ("top", "bottom", "head", "foot")
            ]
            ratio = envelope(*picks)
            print(row["view"], row["span"], "ratio", *[round(v, 3) for v in ratio])
            print(
                "  metre scenario only",
                *[round(v * h, 3) for v, h in zip(ratio, [1.70, 1.50, 1.90])],
            )
