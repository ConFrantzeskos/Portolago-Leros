"""Rebuild or verify the photographic studies using the drawing gallery rig."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drawings as rig
import door
import rossetti
import merikia
import mirror
import scuola
import poseidonio
import terrazzo

rig.series = "Field"
rig.title_text = "Leros • the island in photographs"
rig.notes = "See data/atlas/field.md. Display spacing only. Modern views, interpretative dimensions. F7 and F8 have no confirmed address."
rig.palette.update(
    blue="287fa3",
    peach="ebbb92",
    ink="232421",
    iron="413d38",
    mortar="a79886",
    chip="f2ede0",
    cement="c9c1b5",
)
rig.repeat = {}
rig.models = [
    (
        "F1",
        "Agia Marina • Regia Dogana",
        door.build,
        "Portal fragment • catalogue 72 and modern views • nominal scale",
        11,
        4,
    ),
    (
        "F2",
        "Lepida • Rossetti",
        rossetti.build,
        "Built headquarters, 1929–30 • later render • sides and stair inferred",
        -14,
        5,
    ),
    (
        "F3",
        "Merikia • tunnel museum",
        merikia.build,
        "Brick gallery • cut after first bay • illustrated length only",
        53,
        15,
    ),
    (
        "F4",
        "Patella • acoustic mirror",
        mirror.build,
        "Surviving fabric • approximate 18 m overall • trenches inferred",
        24,
        37,
    ),
    (
        "F5",
        "Lakki • primary school",
        scuola.build,
        "Photographed façade • cut at back • see historical plate 18",
        -12,
        3,
    ),
    (
        "F6",
        "Lakki • Poseidonio",
        poseidonio.build,
        "Postwar roof profile • see historical plate 21 • rear unknown",
        -28,
        8,
    ),
    (
        "F7",
        "Island interior • gallery",
        terrazzo.gallery,
        "Unplaced comparison • windows and twin borders • side cut",
        -31,
        19,
    ),
    (
        "F8",
        "Island interior • terrazzo",
        terrazzo.inlays,
        "Two independent samples • nominal tile size • layout for display only",
        0,
        78,
    ),
]
if __name__ == "__main__":
    rig.main()
