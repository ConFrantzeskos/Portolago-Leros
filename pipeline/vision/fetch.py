"""Download the skies, scanned surfaces and plants used by the scenes. All are CC0 from Poly Haven.

python fetch.py work/vision/assets
Every file is checked against the publisher's MD5, and files already present are kept.
"""

import hashlib
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import quilt

SURFACES = {
    "white_stucco_02": "4k", "stadium_limestone_gravel_floor": "4k", "sandy_gravel": "4k", "tarred_gravel": "4k",
    "terrazzo_tiles": "4k", "sandstone_blocks_08": "4k", "white_sandstone_blocks_02": "2k", "marble_01": "4k",
    "granite_tile": "2k", "wood_table_001": "2k", "plastered_wall_04": "4k", "clean_pebbles": "4k",
    "coast_sand_rocks_02": "4k", "aerial_grass_rock": "4k", "rocky_gravel": "2k", "precast_stone_paving": "4k",
    "gravel_concrete": "2k", "gravel_concrete_02": "2k", "gravel_concrete_04": "2k", "granular_concrete": "2k", "brushed_concrete_2": "2k",
    "old_stone_wall": "2k", "rock_wall_13": "2k", "hessian_230": "2k", "brown_mud_dry": "2k", "broken_wall": "2k",
}
PLANTS = {"island_tree_02": "2k", "tree_small_02": "2k", **dict.fromkeys((
    "grass_medium_01", "grass_medium_02", "grass_bermuda_01", "shrub_01", "shrub_02", "shrub_03", "shrub_04",
    "weed_plant_02", "dandelion_01", "nettle_plant", "flower_heliophila", "dry_branches_medium_01", "bark_debris_01", "rock_moss_set_01",
    "namaqualand_stones_01", "namaqualand_rocks_01", "namaqualand_boulders_01"), "1k")}
SKIES = {"rustig_koppie": "4k", "syferfontein_18d_clear": "4k", "qwantani": "4k", "mpumalanga_veld": "4k", "rocky_ridge": "8k", "table_mountain_1": "8k",
         "kloofendal_48d_partly_cloudy": "8k", "qwantani_sunset": "4k", "qwantani_dusk_2": "4k", "drakensberg_solitary_mountain": "4k", "syferfontein_6d_clear": "4k"}
SCANS = {"croissant": "2k", "lemon": "2k"}      # bread and fruit for close pictures (scans.py)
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


def scan(name, root):
    """One scanned object, when a picture first asks for it."""
    b = json.loads(get(f"https://api.polyhaven.com/files/{name}"))["blend"][SCANS[name]]["blend"]
    root = Path(root).resolve()
    for k, v in {f"{name}.blend": b, **b.get("include", {})}.items():
        save(root / name / k, v, root)
    print("FETCHED", name, flush=True)


def surface(name, root):
    """One scanned surface, if it is not here yet."""
    root = Path(root).resolve()
    if len(list((root / name).glob("*.*"))) >= len(MAPS):
        return
    b = json.loads(get(f"https://api.polyhaven.com/files/{name}"))
    for key, short in MAPS:
        r = b[key].get(SURFACES[name]) or b[key]["2k"]
        kind = "jpg" if "jpg" in r else "png"
        save(root / name / f"{short}.{kind}", r[kind], root)
    print("FETCHED", name, flush=True)


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        raise SystemExit(__doc__)
    root = Path(sys.argv[1]).resolve()
    names = [*SURFACES, *PLANTS, *SCANS, *(n + "_puresky" for n in SKIES)]
    with ThreadPoolExecutor(8) as pool:
        lists = dict(zip(names, pool.map(lambda n: json.loads(get(f"https://api.polyhaven.com/files/{n}")), names)))
        jobs = []
        for n, size in SURFACES.items():
            for key, short in MAPS:
                r = lists[n][key].get(size) or lists[n][key]["2k"]
                kind = "jpg" if "jpg" in r else "png"
                jobs.append((root / n / f"{short}.{kind}", r[kind]))
        for n, size in (PLANTS | SCANS).items():
            b = lists[n]["blend"][size]["blend"]
            jobs += [(root / n / f"{n}.blend", b)] + [(root / n / k, v) for k, v in b.get("include", {}).items()]
        jobs += [(root / "skies" / f"{n}_puresky.hdr", lists[n + "_puresky"]["hdri"][size]["hdr"]) for n, size in SKIES.items()]
        list(pool.map(lambda j: save(*j, root), jobs))
    print(f"{len(jobs)} files, {sum(j[1]['size'] for j in jobs) / 2**20:.0f} MB")
    quilt.main(root)


if __name__ == "__main__":
    main()
