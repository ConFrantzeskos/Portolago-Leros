"""The builder's street tree: a red gum some four years in the ground, grown by the rules of gum.py and still tied to its stake."""

import sys
from pathlib import Path as File

sys.path[:0] = [str(File(__file__).resolve().parents[2])]
import gum


def build(seed=1):
    return gum.young(1, 30 + seed, 5.6)
