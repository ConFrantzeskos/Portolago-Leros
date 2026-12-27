"""Nobody passes a picture of their own. This keeps the count.

python looks.py out      the pictures on the page that still want a second look, as lines to fill in; ends with an error while there are any

review/look holds one small table for each pair of eyes: codex.csv, antigravity.csv, builder.csv, renderer.csv, and one for each cold look. Columns:

picture   the name on the page
drawn     when that drawing was made, in UTC: a new drawing wants a new look
verdict   pass or back
beside    the real photograph it was held against
what      what is wrong and where, or what was looked at

made.csv says who made a picture, where it was not the renderer. A picture goes live when CODEX has passed it as a photograph and ANTIGRAVITY has
passed what it shows: the date, the objects, the lettering, the use of things. Where one of them made it, the builder takes that place.
A picture that anybody has sent back is not put on the page at all until it is drawn again.
"""

import csv
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE / "review/look"
NEAR = 120.0      # seconds between the time that somebody noted and the time of the file


def table(name):
    path = FOLDER / f"{name}.csv"
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf8") as f:
        return [dict(r, time=datetime.fromisoformat(r["drawn"]).timestamp()) for r in csv.DictReader(f)]


def everybody():
    return {p.stem: table(p.stem) for p in sorted(FOLDER.glob("*.csv")) if p.stem != "made"}


def sent_back(name, drawn, eyes=None):
    """Who sent this drawing back, or one made after it."""
    return [who for who, rows in (eyes or everybody()).items() for r in rows if r["picture"] == name and r["verdict"] == "back" and drawn < r["time"] + NEAR]


def missing(name, drawn, eyes=None, made=None):
    """Whose look this drawing still wants."""
    eyes, made = eyes or everybody(), table("made") if made is None else made
    maker = next((r["maker"] for r in reversed(made) if r["picture"] == name and abs(r["time"] - drawn) < NEAR), "renderer")
    need = [who if who != maker else "builder" for who in ("codex", "antigravity")]
    return [who for who in need if not any(r["picture"] == name and r["verdict"] == "pass" and abs(r["time"] - drawn) < NEAR for r in eyes.get(who, []))]


def main():
    out = Path(sys.argv[1])
    made, eyes, makers, n = json.loads(out.with_name(out.name + ".pack.json").read_text()), everybody(), table("made"), 0
    print("picture,drawn,verdict,beside,what")
    for name, row in made.get("made", made).items():
        want = missing(name, row["drawn"], eyes, makers)
        if want:
            n += 1
            print(f"{name},{datetime.fromtimestamp(row['drawn'], UTC):%Y-%m-%dT%H:%M+00:00},,,", "#", " and ".join(want))
    if n:
        sys.exit(f"{n} pictures still want a second look")


if __name__ == "__main__":
    main()
