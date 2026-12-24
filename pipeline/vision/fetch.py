"""Download the scanned surfaces and plants used by the scenes. All are CC0 from Poly Haven.

python fetch.py work/vision/assets
Every file is checked against the publisher's MD5, and files already present are kept.
"""

import hashlib
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SURFACES = {
    "white_stucco_02": "4k", "stadium_limestone_gravel_floor": "4k", "sandy_gravel": "4k", "tarred_gravel": "4k",
    "terrazzo_tiles": "4k", "sandstone_blocks_08": "4k", "white_sandstone_blocks_02": "2k", "marble_01": "4k",
    "granite_tile": "2k", "wood_table_001": "2k", "plastered_wall_04": "4k", "clean_pebbles": "4k",
    "coast_sand_rocks_02": "4k", "aerial_grass_rock": "4k", "rocky_gravel": "2k", "precast_stone_paving": "4k",
}
PLANTS = {"island_tree_02": "2k", "tree_small_02": "2k", "searsia_lucida": "1k", "searsia_burchellii": "1k", "grass_medium_01": "1k"}
MAPS = (("Diffuse", "diff"), ("Rough", "rough"), ("Displacement", "disp"))


def get(url):
    ask = urllib.request.Request(url, headers={"User-Agent": "asset-fetch/1.0"})
    return urllib.request.urlopen(ask, timeout=120).read()


def save(target, item, root):
    target = target.resolve()
    if not target.is_relative_to(root):
        raise SystemExit(f"Unsafe path {target}")
    if target.exists() and hashlib.md5(target.read_bytes()).hexdigest() == item["md5"]:
        return
    data = get(item["url"])
    if hashlib.md5(data).hexdigest() != item["md5"]:
        raise SystemExit(f"Wrong checksum for {item['url']}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)


def main():
    root = Path(sys.argv[1]).resolve()
    names = {**SURFACES, **PLANTS}
    with ThreadPoolExecutor(8) as pool:
        lists = dict(zip(names, pool.map(lambda n: json.loads(get(f"https://api.polyhaven.com/files/{n}")), names)))
        jobs = []
        for n, size in SURFACES.items():
            for key, short in MAPS:
                r = lists[n][key].get(size) or lists[n][key]["2k"]
                kind = "jpg" if "jpg" in r else "png"
                jobs.append((root / n / f"{short}.{kind}", r[kind]))
        for n, size in PLANTS.items():
            b = lists[n]["blend"][size]["blend"]
            jobs += [(root / n / f"{n}.blend", b)] + [(root / n / k, v) for k, v in b.get("include", {}).items()]
        list(pool.map(lambda j: save(*j, root), jobs))
    print(f"{len(jobs)} files, {sum(j[1]['size'] for j in jobs) / 2**20:.0f} MB")


main()
