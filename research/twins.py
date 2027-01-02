#!/usr/bin/env python3
"""Which pictures in a folder are the same picture? One photograph on five sites is one witness.

    python3 research/twins.py <folder> [most]     pairs that differ in no more than `most` of 64 points (8)

It sees through another size or another saving, not through a crop. Look at each pair before you count witnesses.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any


def compute_dhash(image_path: str | Path, hash_size: int = 8) -> int:
    """Compute a 64-bit perceptual difference hash (dHash) via Pillow + NumPy."""
    import numpy as np
    from PIL import Image

    with Image.open(image_path) as im:
        gray = im.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
        arr = np.asarray(gray, dtype=np.int16)
    diff = arr[:, 1:] > arr[:, :-1]
    bits = 0
    for b in diff.ravel():
        bits = (bits << 1) | int(bool(b))
    return bits


def hamming_distance(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def find_near_duplicates(folder: str | Path, max_dist: int = 8) -> dict[str, Any]:
    """Scan a local print folder and report visually near-duplicate images by dHash Hamming distance."""
    root = Path(folder)
    exts = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp"}
    files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in exts)
    hashes: list[tuple[str, int]] = []
    for f in files:
        try:
            hashes.append((f.relative_to(root).as_posix(), compute_dhash(f)))
        except Exception:
            continue

    pairs = []
    for i in range(len(hashes)):
        for j in range(i + 1, len(hashes)):
            d = hamming_distance(hashes[i][1], hashes[j][1])
            if d <= max_dist:
                pairs.append(
                    {
                        "a": hashes[i][0],
                        "b": hashes[j][0],
                        "hamming": d,
                        "hash_a": f"{hashes[i][1]:016x}",
                        "hash_b": f"{hashes[j][1]:016x}",
                    }
                )
    pairs.sort(key=lambda x: x["hamming"])
    return {"folder": str(root), "images_hashed": len(hashes), "max_dist": max_dist, "pairs": pairs}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    got = find_near_duplicates(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8)
    for pair in got["pairs"]:
        print(f"{pair['hamming']:>3}  {pair['a']}  {pair['b']}")
    print(f"{got['images_hashed']} pictures, {len(got['pairs'])} pairs")
