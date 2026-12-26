"""Numerical vetoes on a proposed still. A clean result always awaits review by eye.

check.py controls                 reproduce both known failures and the control on macOS
check.py layer plate composite alpha permitted [--protect mask] --sha256 ...
  alpha is the actual RGBA layer. permitted is a separately drawn L image, white
  only where the layer may appear. protect is a foreground holdout in L.
  Every visible change must also lie within the supplied alpha, down to one level.
"""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "pipeline/vision"))
import overlay

PLATE = "a823f05b5ab2a852b5332501dffc3a8c193e1cea5bf8fa35c81d06bccf7c4fc6"


# Image 1 is the untouched lighting reference selected by the owner.
IMAGE_ONE = "d967196b03919a05f6f7382d2b5914245447e50e9fd544b54ae729f51ef65337"


def require(cond, message):
    if not cond:
        raise ValueError(message)


def verify(plate, signature):
    require(hashlib.sha256(plate.read_bytes()).hexdigest() == signature, "The reference file has changed")


def controls():
    plate = HERE / "plate.jpg"
    verify(plate, PLATE)
    verify(HERE / "words.png", IMAGE_ONE)
    print("Image 1 and the reference render are unchanged.")
    print("Reference against itself")
    require(overlay.check(plate, plate), "The control failed")
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("guided", "words"):
            file = HERE / (name + ".png")
            target = Path(tmp) / file.name
            # Diagnostic copies only. A resampled picture cannot be used as a layer.
            subprocess.run(["sips", "-Z", "640", str(file), "--out", str(target)], check=True, stdout=subprocess.DEVNULL)
            print(name, "• expect a rejection")
            require(not overlay.check(plate, target), "A known rejection unexpectedly passed")
    print("Control and both expected rejections reproduced.")


def layer(plate, composite, alpha, permitted, sha256, protect=None):
    verify(plate, sha256)
    with Image.open(plate) as ref:
        size = ref.size
        source = np.asarray(ref.convert("RGB"))
    def pixels(path, modes):
        with Image.open(path) as im:
            require(im.size == size, f"{path} differs in size from the plate")
            require(im.mode in modes, f"{path} must be in {modes}")
            return np.asarray(im)
    allowed = pixels(permitted, ("L",)) > 0
    require(allowed.any() and not allowed.all(), "Require an independent, local mask")
    if protect:
        allowed &= pixels(protect, ("L",)) == 0
    ink = pixels(alpha, ("RGBA",))[..., 3] > 0
    delta = (pixels(composite, ("RGB",)) != source).any(axis=2)
    require(ink.any() and not ink.all(), "Require a non-empty transparent layer")
    require(delta.any(), "No change to assess. This is a bypass control")
    spill = int((delta & ~(allowed & ink)).sum())
    print(f"{delta.sum()} changed pixels, {spill} outside permitted visible alpha")
    require(spill == 0, "Change outside the authorised region or on a protected foreground")
    # The mask and actual alpha must agree, even where a composite hides the error.
    require(not (ink & ~allowed).any(), "Crop the layer with the real holdouts first")
    require(overlay.check(plate, composite, alpha), "The visible surroundings have shifted")
    print("Pixel checks clear. Hold for the visual and evidence checks.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("controls")
    p = sub.add_parser("layer")
    for name in ("plate", "composite", "alpha", "permitted"):
        p.add_argument(name, type=Path)
    p.add_argument("--protect", type=Path)
    p.add_argument("--sha256", required=True)
    args = vars(parser.parse_args())
    try:
        if args.pop("mode") == "controls":
            controls()
        else:
            layer(**args)
    except (ValueError, OSError) as exc:
        sys.exit("REJECT • " + str(exc))
