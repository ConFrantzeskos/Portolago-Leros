"""Where the moving parts of the film find the rest of the pipeline and the pictures. Set PORTOLAGO_OUT to the folder farm.py writes to."""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("PORTOLAGO_OUT", "out")).resolve()
sys.path[:0] = [str(HERE), str(HERE.parent)]


def scene(name):
    """What moves in a shot: the things written down for it in scenes/, and the flags that flags.py found in its frame."""
    import json

    own, found = [json.loads(f.read_text()) if f.exists() else {} for f in (HERE / "scenes" / f"{name}.json", OUT / "alive" / "scenes" / f"{name}.json")]
    return own | dict(cast=own.get("cast", []) + found.get("cast", []), flags=found.get("flags", {}), probe=own.get("probe", name))
