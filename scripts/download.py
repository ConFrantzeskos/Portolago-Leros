"""Fetch verified release assets without overwriting a working copy."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import sys
import tempfile
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/{version}/"
ASSETS = {
    "island": ("Leros.blend", "blender/Leros.blend"),
    "animation": ("Mercato_di_Portolago.blend", "blender/Mercato_di_Portolago.blend"),
    "town": ("Lakki_Town.blend", "blender/Lakki_Town.blend"),
    "film": ("Mercato_di_Portolago.mp4", "film/Mercato_di_Portolago.mp4"),
    "score": ("Arc_of_Light.wav", "blender/music/score.wav"),
}


def digest(path):
    with path.open("rb") as stream:
        h = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
        return h.hexdigest()


def install(name, expected, local=None):
    asset, dest = ASSETS[name]
    target = ROOT / dest
    if target.exists():
        if digest(target) != expected[asset]:
            raise FileExistsError(f"Preserving existing file with different contents: {dest}")
        print("Verified", dest)
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    print("Getting", asset, flush=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as directory:
        tmp = Path(directory) / asset
        base = BASE.format(version="v1.1.0" if name == "island" else "v1.0.0")
        source = (local / asset).open("rb") if local else urlopen(base + asset, timeout=120)
        with source, tmp.open("xb") as output:
            shutil.copyfileobj(source, output, length=1024 * 1024)
        if digest(tmp) != expected[asset]:
            raise ValueError(f"SHA-256 mismatch for {asset}")
        # Both paths are on the same volume. Fail if a copy appeared while downloading.
        os.link(tmp, target)
    print("Verified", dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assets", nargs="+", choices=[*ASSETS, "all"])
    parser.add_argument("--from-dir", type=Path, help="Use release files already on disk")
    args = parser.parse_args()
    lines = (ROOT / "SHA256SUMS").read_text().splitlines()
    expected = {filename: sha for sha, filename in (line.split() for line in lines)}
    for name in ASSETS if "all" in args.assets else dict.fromkeys(args.assets):
        install(name, expected, args.from_dir)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(str(error))
