"""The catalogue of sources: one record for every photograph, plan, paper, film and page that the project knows of and that anybody may look up.

    python3 research/catalogue.py                 checks every list in research/catalogue/ and says what is wrong
    python3 research/catalogue.py find <words>    the records that hold all of these words, in any field
    python3 research/catalogue.py csl             writes research/catalogue.json, to be read by Zotero and the like

Each desk writes only in its own list, so that two branches never touch one file: builder.csv, codex.csv, antigravity.csv. README.md says what goes into a field.
"""
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = ["id", "kind", "title", "shows", "view", "date", "maker", "holder", "reference", "page", "file", "rights", "proves", "sure", "copy", "sha256", "same_as"]
KINDS = ["photograph", "air photograph", "postcard", "drawing", "map", "document", "book", "article", "film", "web page", "object"]
CODES = {"builder": "ACGIOPW", "codex": "X", "antigravity": "E"}                        # the letter an identifier begins with says who gave it
CSL = {"book": "book", "article": "article-journal", "map": "map", "film": "motion_picture", "web page": "webpage", "document": "document"}
PRIVATE = re.compile(r"/Users/|/home/|file://|scratchpad|[\w.]+@[\w.]+\.\w+|\bown-|the owner's", re.I)


def records():
    out = []
    for path in sorted((HERE / "catalogue").glob("*.csv")):
        with open(path, encoding="utf-8", newline="") as f:
            read = csv.DictReader(f)
            assert read.fieldnames == FIELDS, f"{path.name}: its columns aren't {FIELDS}"
            out += [{**r, "list": path.stem} for r in read]
    return out


def faults(all_):
    seen, files, out = {}, {}, []
    for r in all_:
        k = f"{r['list']} {r['id']}"
        if None in r or None in r.values():
            out.append(f"{k}: a comma too many or too few")
            continue
        if not re.fullmatch(r"[A-Z]\d{4}", r["id"]) or r["id"][0] not in CODES.get(r["list"], ""):
            out.append(f"{k}: an identifier is one letter and four figures, and this list uses {CODES.get(r['list'])}")
        if r["id"] in seen:
            out.append(f"{k}: the identifier is taken")
        if r["kind"] not in KINDS:
            out.append(f"{k}: '{r['kind']}' isn't one of the kinds")
        if not r["title"]:
            out.append(f"{k}: no title")
        if not r["page"].startswith("http") and not r["file"].startswith("http") and not (r["holder"] and r["reference"]):
            out.append(f"{k}: neither a link nor a holder with a shelf mark, so nobody else can find it")
        if r["sha256"] and not re.fullmatch(r"[0-9a-f]{64}", r["sha256"]):
            out.append(f"{k}: that isn't a SHA-256")
        if PRIVATE.search(" ".join(v for n, v in r.items() if n not in ("page", "file"))):
            out.append(f"{k}: something private, or a path on somebody's computer")
        if r["file"] in files and r["file"] != r["page"] and ".pdf" not in r["file"].lower() and not (r["same_as"] or files[r["file"]]["same_as"]):
            out.append(f"{k}: the same file as {files[r['file']]['id']}; say so in same_as")
        seen[r["id"]] = r
        if r["file"]:
            files.setdefault(r["file"], r)
    return out + [f"{r['list']} {r['id']}: same_as names {q}, which doesn't exist" for r in all_ for q in (r.get("same_as") or "").split() if q not in seen]


def csl(all_):
    out = []
    for r in all_:
        if not r["same_as"]:
            q = {"id": r["id"], "type": CSL.get(r["kind"], "graphic"), "title": r["title"], "archive": r["holder"], "archive_location": r["reference"], "URL": r["page"] or r["file"], "note": f"{r['kind']}; dated: {r['date'] or 'not known'}; rights: {r['rights'] or 'not stated'}"}
            out.append({k: v for k, v in q.items() if v} | ({"author": [{"literal": r["maker"]}]} if r["maker"] else {}))
    return out


if __name__ == "__main__":
    R = records()
    if sys.argv[1:2] == ["find"]:
        for r in R:
            text = " ".join(r.values()).lower()
            if all(w.lower() in text for w in sys.argv[2:]):
                print(r["id"], r["kind"], "|", r["title"][:90], "|", r["date"][:40], "|", r["page"] or r["file"])
    elif sys.argv[1:2] == ["csl"]:
        (HERE / "catalogue.json").write_text(json.dumps(csl(R), ensure_ascii=False, indent=1), encoding="utf-8")
    else:
        bad = faults(R)
        print("\n".join(bad[:40]) or f"{len(R)} records, {sum(1 for r in R if not r['same_as'])} of them different things. Nothing wrong.")
        sys.exit(bool(bad))
