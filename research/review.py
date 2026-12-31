"""Portolago reading aid. Never writes to a source, an evidence list or the model."""
import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit

import catalogue

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ARCHIVE = ROOT.parent / "library"
AG = "origin/antigravity/evidence"
EVD = "film/site/review/evidence"
TABLES = ("questions", "receipts", "readings", "assessments")


def tables():
    out = {}
    for name in TABLES:
        with (HERE / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
            data = {}
            for row in csv.DictReader(f):
                key = row["id"]
                if not key or key in data or None in row or None in row.values():
                    raise ValueError(f"{name} malformed or duplicate {key}")
                data[key] = row
            out[name] = data
    records = catalogue.records()
    errors = catalogue.faults(records)
    require(not errors, str(errors[:5]))
    out["catalogue"] = {r["id"]: r for r in records}
    with (HERE / "searches.csv").open(encoding="utf-8-sig", newline="") as f:
        out["searches"] = [r for r in csv.DictReader(f) if r["desk"] == "Codex"]
    return out


def require(test, label):
    if not test:
        raise ValueError(label)


def filename(url, *, local=False):
    """A historic HTTP address may identify a saved copy. Restoration requires HTTPS."""
    u = urlsplit(url)
    allowed = ("http", "https") if local else ("https",)
    require(u.scheme in allowed and u.hostname and u.username is None and u.password is None,
            "Invalid public source URL" if local else "Restoration requires public HTTPS")
    name = unquote(u.path.split("/")[-1]) or "index.html"
    require(name not in (".", "..") and not set(name).intersection("/\\\0"), "Invalid filename")
    # Diavgeia serves /doc/<ADA> as <ADA>.pdf in Content-Disposition.
    # Match only this endpoint and a single decision code, never a supplied path.
    if (u.hostname == "diavgeia.gov.gr" and u.path.startswith("/doc/") and
            u.path.count("/") == 2 and re.fullmatch(r"[Α-ΩA-Z0-9]+-[Α-ΩA-Z0-9]+", name)):
        return name + ".pdf"
    return name


def validate(db):
    q, receipts, obs, rev = (db[k] for k in TABLES)
    obj = db["catalogue"]
    held = {k for k, r in obj.items() if k.startswith("X") and r["copy"] == "held"}
    require(held == receipts.keys(), "Unmatched Codex holdings and receipts " + str(sorted(held ^ receipts.keys())))
    previous = set()
    for k, r in receipts.items():
        require(k in obj and re.fullmatch("X[0-9]{4}", k) and obj[k]["copy"] == "held" and
                re.fullmatch("[0-9a-f]{64}", obj[k]["sha256"]), k)
        filename(obj[k]["file"], local=True)
        require(int(r["bytes"]) > 0 and r["retrieved"], k)
        if r["previous_id"]:
            require(r["previous_id"] not in previous, "Duplicate previous identifier")
            previous.add(r["previous_id"])
    for r in db["searches"]:
        label = r["collection"]
        require(all(r.values()) and None not in r and set(r["question"].split()) <= q.keys()
                and all(i in obj for i in re.findall(r"\bX[0-9]{4}\b", r["kept"])), label)
    for k, r in obs.items():
        require(all(r.values()) and r["item"] in obj and r["question"] in q and
                r["blind"] in ("yes", "no") and r["medium"] in
                ("catalogue", "reproduction", "text", "direct"), k)
    for k, r in rev.items():
        require(r["state"] in ("found", "checked", "read alike", "verified", "locked")
                and r["grade"] in "A B C D1 D2 D3 D4 E ?".split()
                and r["confidence"] in ("firm", "fair", "weak", "can't tell")
                and r["proposition"] and r["next"] and r["affected"] and r["question"] in q, k)
        ids, conflicts = r["support"].split(), r["challenge"].split()
        require(not set(ids).intersection(conflicts), k + " conflicting roles")
        for ident in ids + conflicts:
            require(ident in obs and obs[ident]["question"] == r["question"], k + " invalid reading")
        if r["state"] == "found":
            continue
        require(ids, k + " missing evidence")
        if r["state"] == "checked":
            continue
        # Necessary conditions only. Family labels cannot prove independence.
        items = [obs[i] for i in ids]
        require(not conflicts and r["state"] != "locked", k + " open challenge or lock belongs in canon")
        def suitable(a, b):
            if a["reader"] == b["reader"] or b["blind"] != "yes":
                return False
            if r["state"] == "read alike":
                return a["item"] == b["item"] and a["locator"] == b["locator"]
            first, second = obj[a["item"]], obj[b["item"]]
            return (a["family"] != b["family"] and
                    all(x["family"] != "unknown" and x["medium"] != "catalogue" for x in (a, b))
                    and bool(first["sha256"] and second["sha256"])
                    and first["sha256"] != second["sha256"]
                    and not roots(obj, a["item"]).intersection(roots(obj, b["item"])))
        require(any(suitable(a, b) for a in items for b in items), k + " missing independent check")
    return db


def roots(records, item):
    """Conservatively join all parents, including a reprint of another reprint."""
    seen, pending = set(), [item]
    while pending:
        k = pending.pop()
        if k not in seen:
            pending.extend(records[k]["same_as"].split())
            seen.add(k)
    return seen


def copies(db):
    return {k: dict(db["catalogue"][k], bytes=r["bytes"]) for k, r in db["receipts"].items()}


def fold(s):
    return " ".join(re.findall(r"\w+", "".join(c for c in unicodedata.normalize("NFD", s.casefold())
                                                if not unicodedata.combining(c))))


ALIASES = [
    ["portolago","porto lago","lakki","laki","λακκι","λακκιου","πορτολαγκο"],
    ["leros","lero","λερος","λερο","λερου"],
    ["market","mercato","αγορα","αγορας"],
    ["querini","querini stampalia","κουερινι"],
    ["hospital","infermeria","ospedale","νοσοκομειο","νοσοκομειου"],
    ["shore","quay","banchina","lungomare","παραλια","προκυμαια"],
    ["cinema","cinema teatro","κινηματογραφος"],
    ["town hall","municipio","casa littoria","δημαρχειο"],
    ["harbour","harbor","λιμανι","λιμανιου","porto"],
]


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE).stdout


def public_files():
    # Read only explicit, tracked public series. Never recurse into a private library.
    paths = ["docs/bibliography.csv","docs/photographs.csv","film/short/facts.csv",
             "film/site/archive/list.csv","data/market/sources.csv","data/market/dimensions.csv",
             "pipeline/vision/canon","film/site/review/survey","research"]
    for rel in git("ls-files", "--", *paths).decode().splitlines():
        if rel.endswith((".md", ".toml")) or (rel.endswith(".csv") and "/survey/" not in rel):
            yield rel, (ROOT / rel).read_text(encoding="utf-8-sig")
    try:
        tip = git("rev-parse","--verify",AG).decode().strip()
        paths = git("ls-tree","-r","--name-only",tip,"--",EVD).decode().splitlines()
    except subprocess.CalledProcessError:
        print("Coverage gap. Fetch origin antigravity/evidence for evidence desk records.",file=sys.stderr)
        return
    names = [p for p in paths if p.endswith((".md",".csv")) and "/letters/" not in p]
    print(f"Antigravity snapshot {tip[:10]} / {len(names)} documents",file=sys.stderr)
    req = "".join(tip+":"+p+"\n" for p in names).encode()
    blocks = subprocess.run(["git","cat-file","--batch"], cwd=ROOT, input=req,
                            stdout=subprocess.PIPE, check=True).stdout
    pos = 0
    for p in names:
        stop = blocks.index(b"\n",pos)
        size = int(blocks[pos:stop].split()[-1])
        pos = stop + 1
        yield tip[:10]+":"+p, blocks[pos:pos+size].decode("utf-8-sig")
        pos += size + 1


def find(db, query, fulltext=False):
    key = fold(query)
    require(key, "Supply a word, identifier or phrase")
    terms = next((a for a in ALIASES if key in a), [key])
    pattern = re.compile(r"(?<!\w)(?:"+"|".join(map(re.escape,terms))+r")(?!\w)")
    def scan(name, text, page=None):
        for num, line in enumerate(text.splitlines(),1):
            if pattern.search(fold(line)):
                yield {"source": name, "page":page, "line":num, "text":line.strip()}
    for name, text in public_files():
        yield from scan(name,text)
    if fulltext:
        for row in copies(db).values():
            if row["id"] == "X0022":
                continue
            f = ARCHIVE / row["id"] / filename(row["file"], local=True)
            if f.suffix.lower() != ".pdf" and row["kind"] not in ("document", "book", "article"):
                continue
            if not f.is_file():
                print("Missing "+row["id"],file=sys.stderr)
                continue
            require(not f.is_symlink() and not f.parent.is_symlink() and digest(f)==row["sha256"], "Changed "+row["id"])
            # Some repositories serve the paper under a number, "document" or "content".
            with f.open("rb") as stream:
                if stream.read(5) != b"%PDF-":
                    continue
            text = subprocess.check_output(["pdftotext","-layout",str(f),"-"]).decode(errors="replace")
            for n, part in enumerate(text.split("\f"),1):
                yield from scan(row["id"],part,n)


def digest(f):
    h = hashlib.sha256()
    with f.open("rb") as stream:
        for b in iter(lambda:stream.read(1024**2),b""):
            h.update(b)
    return h.hexdigest()


def audit(entries, folder=ARCHIVE):
    errors = []
    for r in entries:
        require(re.fullmatch(r"X[0-9]{4}", r["id"]), "Invalid receipt key")
        f = folder / r["id"] / filename(r["file"], local=True)
        require(not folder.is_symlink() and not f.parent.is_symlink(), "Unexpected library symlink")
        if not f.is_file():
            errors.append(r["id"]+" missing")
        elif f.is_symlink() or f.stat().st_size != int(r["bytes"]) or digest(f) != r["sha256"]:
            errors.append(r["id"]+" changed")
    return errors


def restore(row, folder=ARCHIVE):
    """Explicit, public source originals only. Refuse a changed response or overwrite."""
    import tempfile
    import os
    require(re.fullmatch(r"X[0-9]{4}", row["id"]), "Invalid receipt key")
    target = folder / row["id"] / filename(row["file"])
    require(not folder.is_symlink() and not target.parent.is_symlink(), "Unexpected library symlink")
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() or target.is_symlink():
        require(not audit([row],folder), "Existing copy differs. Keep it for comparison.")
        return
    with tempfile.NamedTemporaryFile(dir=target.parent) as tmp:
        subprocess.run(["curl","-q","--fail","--silent","--show-error","--location",
                        "--proto","=https","--proto-redir","=https","--max-time","240",
                        "--max-filesize",row["bytes"],"--output",tmp.name,"--",row["file"]],check=True)
        require(digest(Path(tmp.name)) == row["sha256"],"Source bytes changed. No file installed.")
        os.link(tmp.name,target)


def packet(db, qid):
    # A fresh human assigns the material. No notes, grades, hypotheses or inferred dates.
    return {"id":qid,"question":db["questions"][qid]["question"],
            "record":"Identify your exact source, locator, observation, uncertainty and what could disprove it. Commit before comparison."}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="mode",required=True)
    sub.add_parser("check")
    sub.add_parser("audit")
    sub.add_parser("restore").add_argument("ids",nargs="+")
    sub.add_parser("blind").add_argument("qid")
    sub.add_parser("review").add_argument("qid")
    search = sub.add_parser("find")
    search.add_argument("term")
    search.add_argument("--pages",action="store_true",help="also search local PDF text with pdftotext")
    search.add_argument("--json",action="store_true",help="full matches as JSON Lines")
    search.add_argument("--limit",type=int,default=12,help="0 returns all")
    args = cli.parse_args()
    db = validate(tables())
    if args.mode == "check":
        print({k:len(v) for k,v in db.items()})
        print("Catalogue", len(db["catalogue"]), "Codex searches and follow-ups", len(db["searches"]))
        ranked = [r for r in db["searches"] if r["looked through"].isdigit()]
        print("Ranked searches", len(ranked), "hits with repeats",
              sum(int(r["looked through"]) for r in ranked))
        print("Assessments",dict(Counter(v["state"] for v in db["assessments"].values())))
    elif args.mode == "blind":
        print(json.dumps(packet(db,args.qid),ensure_ascii=False,indent=2))
    elif args.mode == "review":
        print(json.dumps(db["questions"][args.qid],ensure_ascii=False))
        for section in ("assessments","readings","searches"):
            for row in (db[section] if section == "searches" else db[section].values()):
                if args.qid in row["question"].split():
                    print(json.dumps(row,ensure_ascii=False))
    elif args.mode == "audit":
        errors = audit(copies(db).values())
        require(not errors, "\n".join(errors))
        print("All local copies match",len(copies(db)), "records")
    elif args.mode == "restore":
        cli_failed = False
        for sid in args.ids:
            try:
                restore(copies(db)[sid])
                print(sid, "matched")
            except (ValueError, OSError, subprocess.CalledProcessError, KeyError) as err:
                print(sid, str(err),file=sys.stderr)
                cli_failed = True
        if cli_failed:
            return 1
    elif args.mode == "find":
        require(args.limit >= 0,"Negative limit")
        hits = list(find(db,args.term,args.pages))
        # Return at least one example from each series before more matches from long files.
        seen = Counter()
        def order(hit):
            name = hit["source"]
            key = "evidence" if ":" in name else "survey" if "/survey/" in name else name
            seen[key] += 1
            return seen[key]
        for hit in sorted(hits,key=order)[:args.limit or None]:
            if args.json:
                print(json.dumps(hit,ensure_ascii=False))
            else:
                page = " PDF "+str(hit["page"]) if hit["page"] else ""
                print(f"{hit['source']}{page}:{hit['line']}  {hit['text'][:250]}")
        print(f"{len(hits)} matching lines, not a count of witnesses",file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f"Review failed: {error}")
