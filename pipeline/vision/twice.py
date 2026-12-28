"""One name, one thing: lists every name that a file gives twice at its top level. Run it in this folder: python3 twice.py [files]. Silence is good.

`SOUTH` once stood for two different measures in asbuilt.py. Nothing broke, and part of the Mercato's upper floor was built more than a metre out.
"""

import ast
import sys
from pathlib import Path


def twice(path):
    seen = {}
    for n in ast.parse(path.read_text()).body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            names = [n.name]
        else:
            names = [m.id for a in getattr(n, "targets", []) for m in ast.walk(a) if isinstance(m, ast.Name) and isinstance(m.ctx, ast.Store)]
        for k in names:
            own = any(isinstance(m, ast.Name) and m.id == k for m in ast.walk(n.value)) if hasattr(n, "value") else False       # worked on, not given anew
            if k in seen and not own and not k.startswith("_"):
                yield f"{path.name}: {k} in lines {seen[k]} and {n.lineno}"
            seen[k] = n.lineno


if __name__ == "__main__":
    found = [line for p in (map(Path, sys.argv[1:]) if sys.argv[1:] else sorted(Path(__file__).parent.glob("*.py"))) for line in twice(p)]
    print("\n".join(found))
    sys.exit(bool(found))
