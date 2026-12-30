"""Make everything that moves by itself, once the town's light has been taken: the marsh, the two still-lifes, the flying boat, the cars and the flags.

BL make.py out reel=PATH_TO_REEL_PYTHON [samples=64] [step=1] [w=1920] [clip=1] [name ...]

clip=0 stops once the moving things have been drawn, and leaves the clip to farm.py.

Then lay each into its shot and write the clip to out/keys/clips. A shot that needs key pictures waits until farm.py has made them; run this
again for those. Finished pictures are kept, so it can be stopped at any moment.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCENES = {"lago-02": "marsh", "lago-29": "basil", "lago-35": "loaf", "lago-43": "cement"}
LAYERS = ("lago-05", "lago-06", "lago-09", "lago-18", "lago-33")


def main():
    words = [a for a in sys.argv[1:] if "=" not in a]
    opts = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
    out, names = Path(words[0]).resolve(), words[1:] or [*SCENES, *LAYERS]
    samples, step, width = opts.get("samples", "64"), opts.get("step", "1"), opts.get("w", "1920")
    env = dict(os.environ, PORTOLAGO_OUT=str(out), PATH=f"{out / 'tools'}:{os.environ['PATH']}")
    shots = json.loads((out / "shots.json").read_text())

    def run(python, script, *args):
        with open(out / "alive.log", "a") as log:
            return subprocess.run([python, str(HERE / script), *map(str, args)], stdout=log, stderr=log, env=env).returncode == 0

    bl, reel, failed = sys.executable, opts["reel"], 0
    for name in names:
        clip, frames = out / "keys/clips" / f"{name}.mp4", round(shots[name]["seconds"] * 24)
        if clip.exists():
            continue
        if name == "lago-02":
            ok = run(bl, "marsh.py", 0, 4, f"w={width}", "wide=1.12", f"samples={samples}")
        elif name in SCENES:
            ok = run(bl, "close.py", SCENES[name], 0, frames + (frames - 1) % int(step) + 1, f"step={step}", f"w={width}", f"samples={samples}")
        else:
            if not (out / "keys" / name / "keys.json").exists():
                print("ALIVE", name, "waits for its key pictures", flush=True)
                continue
            ok = run(reel, "flag.py", name) and run(bl, "layer.py", name, 0, frames, f"samples={samples}", "tex=1024", f"scale={int(width) / 1920}")
        if opts.get("clip") == "0":
            failed += not ok
            continue
        ok = ok and run(reel, "live.py", name, f"size={width}")
        failed += not ok
        print("ALIVE", name, "built" if ok else "FAILED, see alive.log", flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
