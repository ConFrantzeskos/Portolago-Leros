"""Restore the credit line that gltfpack leaves out of the compressed models."""

import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[2]


def header(path):
    data = path.read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20:20 + size]), data[20 + size:]


for name in ("leros-ground.glb", "leros-sites.glb"):
    source, _ = header(ROOT / "work/web" / name)
    target = ROOT / "docs" / name
    scene, rest = header(target)
    scene["asset"]["copyright"] = source["asset"]["copyright"]
    text = json.dumps(scene, ensure_ascii=False, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    target.write_bytes(struct.pack("<4sII4s", b"glTF", 2, 20 + len(text) + len(rest), b"")[:12] +
                       struct.pack("<I4s", len(text), b"JSON") + text + rest)
