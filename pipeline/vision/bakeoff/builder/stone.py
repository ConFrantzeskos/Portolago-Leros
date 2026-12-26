"""The builder's wall of San Francesco: the church's own courses, cut and surfaced by ashlar.py."""

import sys
from pathlib import Path as File

sys.path[:0] = [str(File(__file__).resolve().parents[2])]
import bpy

import ashlar
import church
import materials as M
from kit import Path


def build():
    group = bpy.data.collections.new("Wall of San Francesco")
    mats = dict(poros=ashlar.poros("Rhodian poros"), joint=M.surface("Lime joint", "white_stucco_02", "cfc1a2", 0.3, 0.3, 0.002, dust=None, rough=0.95))
    path = Path.poly([(-3.6, 0.4), (-3.6, 0.0), (3.6, 0.0)])
    b = ashlar.Stones("Wall", group)
    church.dress(b, path, [round(0.30 * k, 3) for k in range(19)], "poros", 7, top=0.40, split=0)
    b.cube(-3.597, 0.003, 0.0, 3.6, 0.40, 5.39, "joint")
    return [b.make(mats)]
