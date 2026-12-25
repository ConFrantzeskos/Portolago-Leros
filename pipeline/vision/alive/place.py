"""Where the moving parts of the film find the rest of the pipeline and the pictures. Set PORTOLAGO_OUT to the folder farm.py writes to."""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("PORTOLAGO_OUT", "out")).resolve()
sys.path[:0] = [str(HERE), str(HERE.parent)]
