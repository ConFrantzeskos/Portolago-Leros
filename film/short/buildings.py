"""The films of single buildings, one for each building or group.

python buildings.py CLIPS OUT [key ...]

Each is cut from that building's walks and from its shots in the film, with the sounds of the place from walks.py. It writes
OUT/walks/KEY.mp4 and KEY.jpg, the names that the page in film/site looks for. A film is cut again only when one of its clips is newer.
A clip that is not there yet is left out and reported, so run it again when the last clips are in.
"""

import subprocess
import sys
from pathlib import Path

import cut

HERE = Path(__file__).resolve().parent

FILMS = dict(
    market=("market-1-tower lago-12 market-2-loggia lago-13 market-3-ring lago-14 lago-25", "Municipal market", "Rodolfo Petracco, by attribution, 1934–36"),
    cinema=("lago-06 cinema-1-approach cinema-2-steps cinema-4-foyer cinema-5-hall cinema-3-portico lago-24", "Cinema and theatre", "Armando Bernabiti, 1938"),
    hotel=("hotel-1-square lago-08 hotel-2-porch hotel-6-lobby hotel-5-restaurant hotel-4-salone hotel-3-portico lago-40", "Albergo Roma", "Armando Bernabiti, opened 21 April 1938"),
    school=("school-1-street school-3-fan school-2-portico school-6-hall lago-15 school-4-ring school-5-row lago-41", "School and nursery", "Rodolfo Petracco, 1934"),
    townhall=("lago-09 townhall-1-piazza townhall-2-portico lago-16 townhall-4-stair townhall-3-wing townhall-5-court", "Town hall, with its lost wing", "Armando Bernabiti, 1935–38"),
    church=("church-1-approach church-2-bells church-4-door church-5-nave church-3-house", "San Francesco", "Armando Bernabiti, finished 1939"),
    customs=("customs-1-approach customs-4-arms customs-3-entrance customs-5-hall customs-2-sea-front", "Customs house", "Rodolfo Petracco, 1933"),
    barracks=("barracks-1-quay lago-20 barracks-2-door barracks-4-corridor barracks-5-dormitory barracks-3-wing lago-21", "Sailors’ barracks", "Engineers of the navy, 1929"),
    hospital=("hospital-1-approach hospital-2-doors hospital-3-stair hospital-4-court hospital-5-west", "Naval hospital", None),
    regina=("regina-1-approach regina-2-portal regina-5-passage regina-4-corner regina-3-ribbon", "Caserma Regina", "Rodolfo Petracco, 1934–36"),
    gonia=("store-1-gate store-2-inside iceworks-1 casarossa-1-front casarossa-2-porch gonia-1-customs mattantou-1", "The naval waterfront, Gonia", None),
    villas=("villa-03-street villa-03-gate lago-17 villa-03-living villa-03-oculus villa-01-corner villa-01-door villa-02-street villa-02-gate villa-04-street villa-04-gate", "Officers’ villas", "Drawings of 1935"),
    palazzine=("palazzina-05-walk palazzina-07-walk palazzina-06-gate palazzina-06-bay palazzina-08-walk palazzina-10-ribbon palazzina-09-curve", "Flats for non-commissioned officers", "Drawings of 1935–36"),
    workers=("workers-15-sea workers-15-door lago-19 workers-12-porch workers-11-walk workers-13-walk workers-13-steps workers-13-kitchen", "Workers’ houses", "Designed 1938–39"),
    querini=("querini-1-street lago-10 querini-4-round-corner querini-3-sea-front querini-2-under-the-canopy lago-11", "Via Querini Stampalia", "The shop streets"),
    balilla=("balilla-1-arches balilla-3-words balilla-2-porch balilla-4-rear", "Casa del Balilla", "Armando Bernabiti, 1933, altered 1939. Demolished"),
    club=("club-1-landing club-3-corner club-4-stair club-2-doors", "Naval officers’ club", "Destroyed in 1943"),
    ginnasio=("ginnasio-1-prow ginnasio-2-long-side lago-39b", "Ginnasio, never built", "Designed 1938"),
    airmen=("airmen-3-square airmen-1-front airmen-2-officers", "Airmen’s buildings, never built", "Florestano Di Fausto, by attribution, 1923"),
)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    clips, out, want = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
    sounds = out / "sound"
    sounds.mkdir(parents=True, exist_ok=True)
    short, failed = [], []
    for key in want or FILMS:
        shots, title, sub = FILMS[key]
        files = [clips / f"{name}.mp4" for name in shots.split()]
        missing = [f.stem for f in files if not f.exists()]
        files, target = [f for f in files if f.exists()], out / "walks" / f"{key}.mp4"
        if missing:
            short.append(f"{key}: {' '.join(missing)}")
        if not files or target.exists() and target.stat().st_mtime > max(f.stat().st_mtime for f in files):
            continue
        frames = sum(cut.probe(f)[0] for f in files) - 18 * (len(files) - 1)
        sound = sounds / f"{key}-{frames}.wav"
        if not sound.exists():
            subprocess.run([sys.executable, str(HERE / "walks.py"), str(sound), f"{frames / 24:.3f}", key], check=True)
        wide = max(cut.probe(f)[1] for f in files)
        done = subprocess.run([sys.executable, str(HERE / "cut.py"), "walk", key, str(clips), str(out), "--shots", ",".join(f.stem for f in files), "--title", title,
                               *(["--subtitle", sub] if sub else []), "--sound", str(sound), "--lufs", "-19", "--preset", "medium",
                               "--size", str(3840 if wide >= 3840 else 1920)])
        print("BUILDING", key, round(frames / 24), "s", "ok" if done.returncode == 0 else "FAILED", flush=True)
        failed += [key] if done.returncode else []
    print("NOT ALL CLIPS WERE THERE\n  " + "\n  ".join(short) if short else "ALL CLIPS WERE THERE", flush=True)
    sys.exit(f"FAILED: {' '.join(failed)}" if failed else 0)


if __name__ == "__main__":
    main()
