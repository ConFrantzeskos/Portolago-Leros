#!/usr/bin/env python3
"""The library's one door. Ask it anything about the town; it also says what we hold and haven't read.

    python3 research/library.py ask hotel arches        what we say and how sure, the sources, the pages, earlier searches
    python3 research/library.py ask X0183               a number: what it is, and everything that rests on it
    python3 research/library.py left                    what is on the shelf and not yet read, the most promising first
    python3 research/library.py scan <folder> <desk>    take in what has come onto this machine; nothing is ever left out quietly
    python3 research/library.py check                   the shelf lists are sound

Questions may be in English, Italian or Greek: words.txt holds the words that mean the same. --all shows every answer.

Three things are kept, each in one place. What is true: the record (record.py). Where it comes from: the catalogue
(catalogue/). What we hold: the shelf (shelf/<desk>.csv), one row for each work, a work being a PDF or a folder.
A work is done when somebody named has read all of it and said whether it bears on the town. Its finds go into the catalogue first; the work itself needs a number only when something cites it.
When a file is added to a folder or changed, the folder's print no longer fits and the work is open again.

The index is work/library.db, made here from those lists and from the texts on this machine. It is never pushed.
A file <folder>/not-sources.txt, also never pushed, names what isn't a source: our own crops, tools, private pictures.
"""
import csv
import hashlib
import html
import os
import re
import sqlite3
import subprocess
import sys
import unicodedata
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DB = ROOT / "work" / "library.db"
SHELF = HERE / "shelf"
COLUMNS = ["work", "kind", "files", "print", "id", "read", "bears", "by", "on", "note"]
PICTURES = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".gif", ".djvu"}
WEB, TEXT = {".html", ".htm"}, {".txt", ".md"}
TOWN = re.compile(r"Porto[ -]?[Ll]a[gk][oi]|PORTO ?LAGO|\bLakk[ií]|\bLAKKI|\bL[eé]ros\b|\bLEROS\b|\bLero\b|\bLERO\b|Λ[έε]ρο|ΛΕΡΟ|Λακκ[ίι]|ΛΑΚΚΙ|Πόρτο ?Λάγκο|Πορτολάγκο|Πόρτο ?Λάγο|Lepida\b|Λέπιδα")
SMALL = set("the of in and at on to for with what where when who how was were is are did a an di da del della dei il la le lo e nel nella".split())
SECTIONS = [("claim", "WHAT WE SAY"), ("source", "SOURCES"), ("page", "ON THE PAGES WE HOLD"), ("note", "IN OUR NOTES"), ("search", "LOOKED FOR BEFORE")]


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fold(text):
    """Without capitals, accents or the Greek final s, so that one spelling finds them all."""
    flat = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in flat if not unicodedata.combining(c)).replace("ς", "σ")


# ---- what we hold

def not_sources(root):
    f = root / "not-sources.txt"
    lines = f.read_text(encoding="utf-8").splitlines() if f.exists() else []
    lines = [x.strip() for x in lines if x.strip() and not x.startswith("#")]
    return re.compile("|".join(f"(?:{x})" for x in lines)) if lines else re.compile(r"(?!)")


def files_of(root):
    out, skip = [], not_sources(root)
    left_out = 0
    for folder, inner, names in os.walk(root):
        here = Path(folder).relative_to(root).as_posix()
        inner[:] = sorted(d for d in inner if d not in {"site-packages", "node_modules", "__pycache__", ".git"})
        for n in sorted(names):
            p = n if here == "." else f"{here}/{n}"
            if Path(p).suffix.lower() not in PICTURES | WEB | TEXT | {".pdf"}: continue
            if skip.search(p): left_out += 1
            else: out.append(p)
    return out, left_out


def fingerprint(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def works_on(root):
    """Folder by folder, what is there: {work: (kind, number of files, one print for all of them, their own prints)}."""
    groups, out = {}, {}
    names, left_out = files_of(root)
    for p in names:
        end = Path(p).suffix.lower()
        if end in TEXT: continue                                  # taken from a source; the source is on the shelf
        kind = "pdf" if end == ".pdf" else "web pages" if end in WEB else "pictures"
        folder = p.rpartition("/")[0] or "."
        groups.setdefault((p if kind == "pdf" else folder + "/*.html" if kind == "web pages" else folder, kind), []).append(p)
    for (work, kind), ps in groups.items():
        prints = sorted({fingerprint(root / p) for p in ps})
        out[work] = (kind, len(ps), hashlib.sha256("".join(prints).encode()).hexdigest()[:16], prints)
    whole = []                                                     # what lies here twice is one work
    for work in sorted(out, key=lambda w: (-len(out[w][3]), w)):
        mine = set(out[work][3])
        if any(mine <= other for other in whole): del out[work]
        else: whole.append(mine)
    return out, left_out


def scan(folder, desk):
    root, path = Path(folder).resolve(), SHELF / f"{desk}.csv"
    have = {r["work"]: r for r in rows(path)} if path.exists() else {}
    by_print = {r["print"]: r for r in have.values()}
    numbered = {r["sha256"].lower(): r["id"] for p in (HERE / "catalogue").glob("*.csv") for r in rows(p) if r["sha256"]}
    found, left_out = works_on(root)
    fresh = changed = 0
    for work, (kind, n, mark, prints) in sorted(found.items()):
        ids = {numbered[x] for x in prints if x in numbered}
        r = have.get(work) or by_print.get(mark)
        if r is None:
            fresh += 1
            r = have[work] = dict.fromkeys(COLUMNS, "") | {"work": work, "read": "no"}
        elif r["print"] != mark and r["read"] == "all":
            changed += 1
            r["read"] = "part"
        r.update(kind=kind, files=str(n), print=mark, id=" ".join(sorted(ids | set(r["id"].split()))))
    path.parent.mkdir(exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(r for _, r in sorted(have.items()))
    print(f"{len(found)} works on this machine: {fresh} new, {changed} changed since they were read. {left_out} files named in not-sources.txt left out.")
    build(root)


def shelf():
    return [r | {"desk": p.stem} for p in sorted(SHELF.glob("*.csv")) for r in rows(p)]


def done(r):
    return r["read"] == "all" and r["bears"] in {"yes", "no"}


def same_print(numbers):
    """One file under two numbers has one address, or one of the two says that it is the other."""
    first, wrong = {}, []
    for r in numbers:
        if not (mark := r.get("sha256")): continue
        was = first.setdefault(mark, r)
        if was is not r and (was["file"] or was["page"]) != (r["file"] or r["page"]) and not (r["same_as"] or was["same_as"]):
            wrong.append(f"{was['id']} and {r['id']} have one fingerprint and two addresses")
    return wrong


def check():
    numbers = [r for p in (HERE / "catalogue").glob("*.csv") for r in rows(p)]
    ids, wrong, seen = {r["id"] for r in numbers}, same_print(numbers), set()
    for r in shelf():
        def say(what): wrong.append(f"shelf/{r['desk']}.csv: {what}: {r['work'][:80]}")
        if set(r) != {*COLUMNS, "desk"}: say("wrong columns")
        if (r["desk"], r["work"]) in seen: say("listed twice")
        seen.add((r["desk"], r["work"]))
        if r["kind"] not in {"pdf", "pictures", "web pages"}: say("no such kind")
        if r["read"] not in {"all", "part", "no"} or r["bears"] not in {"yes", "no", ""}: say("no such state")
        if r["read"] == "all" and not (r["by"] and r["bears"] and re.fullmatch(r"\d{4}-\d\d-\d\d", r["on"])): say("read, but not by whom, when, and whether it bears on the town")
        for i in r["id"].split():
            if i not in ids: say(f"no such number as {i}")
    return wrong


# ---- the index

def greek(text):
    """Some PDFs give their Greek as accented Latin letters, one for one. Nothing else has so many of those."""
    odd, letters = len(re.findall(r"[\xc0-\xff]", text)), len(re.findall(r"[^\W\d_]", text))
    if odd < 200 or odd < letters * 0.3: return text
    return re.sub(r"[\xa1-\xff]", lambda m: m[0].encode("latin-1").decode("cp1253", "replace"), text)


def text_of(path):
    end = path.suffix.lower()
    if end == ".pdf":
        try:
            text = subprocess.run(["pdftotext", "-q", str(path), "-"], capture_output=True, timeout=120).stdout.decode("utf-8", "replace")
            return greek(text)
        except (OSError, subprocess.TimeoutExpired):
            return ""
    text = path.read_bytes().decode("utf-8", "replace")
    if end in WEB:
        text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", text)))
    return text


def passages(job):
    """Every stretch of a file that names the town or the island, with its page."""
    root, name = job
    try:
        text = text_of(Path(root) / name)
    except OSError:
        return name, []
    cuts = []
    for m in TOWN.finditer(text):
        a, b = max(0, m.start() - 350), min(len(text), m.end() + 450)
        if cuts and a <= cuts[-1][1] and b - cuts[-1][0] < 1600: cuts[-1][1] = b
        else: cuts.append([a, b])
    return name, [(text.count("\f", 0, a) + 1 if "\f" in text else 0, " ".join(text[a:b].split())) for a, b in cuts]


def build(shelf_root=None):
    """The lists are read anew each time; of the texts, only those that are new or have changed."""
    import record
    DB.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB)
    con.executescript("""
        CREATE TABLE IF NOT EXISTS seen(name TEXT PRIMARY KEY, stamp TEXT);
        CREATE TABLE IF NOT EXISTS item(n INTEGER PRIMARY KEY, kind TEXT, ref TEXT, title TEXT, body TEXT, extra TEXT, mark TEXT);
        CREATE INDEX IF NOT EXISTS item_ref ON item(kind, ref);
        CREATE INDEX IF NOT EXISTS item_mark ON item(mark);
        CREATE VIRTUAL TABLE IF NOT EXISTS words USING fts5(title, body, content='', contentless_delete=1);
        CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT);""")

    def drop(where, *args):
        con.execute(f"DELETE FROM words WHERE rowid IN (SELECT n FROM item WHERE {where})", args)
        con.execute(f"DELETE FROM item WHERE {where}", args)

    def add(kind, ref, title, body, extra="", mark=""):
        n = con.execute("INSERT INTO item(kind, ref, title, body, extra, mark) VALUES(?,?,?,?,?,?)", (kind, ref, title, body, extra, mark)).lastrowid
        con.execute("INSERT INTO words(rowid, title, body) VALUES(?,?,?)", (n, fold(title), fold(body)))

    drop("kind != 'page'")
    for c in record.gather().claims:
        said = str(c["says"]) + (f" {c['unit']}" if c["unit"] else "")
        sure = ", ".join(filter(None, [c["basis"], c["grade"] and f"grade {c['grade']}", c["out_by"] not in (None, "", "?") and f"out by {str(c['out_by'])[:60]}"]))
        seen_in = "; ".join(c["words"]) if isinstance(c["words"], list) else c["words"] or ""
        add("claim", c["id"], c["about"].replace("-", " ") + " " + c["asks"], f"{said} ({seen_in})" if seen_in else said, sure + " | " + " ".join(c["sources"]))
    for p in sorted((HERE / "catalogue").glob("*.csv")):
        for r in rows(p):
            add("source", r["id"], r["title"], " ".join([r["shows"], r["view"], r["proves"], r["maker"], r["holder"], r["reference"]]), " · ".join(filter(None, [r["kind"], r["date"][:70], r["file"] or r["page"]])))
    for r in rows(HERE / "searches.csv"):
        add("search", f"{r['date']} {r['desk']}", r["question"], " ".join([r["collection"], r["words used"], r["looked through"], r["kept"]]))
    notes = [*(HERE / "dossiers").glob("*.md"), *HERE.glob("bibliography/round-one/*.md"), *HERE.glob("2038/*.md"), *(ROOT / "film/site/review/survey").rglob("*.md"), *(ROOT / "film/site/review/evidence").rglob("*.md")]
    for p in sorted(notes):
        for part in re.split(r"(?m)^(?=#{1,4} )", p.read_text(encoding="utf-8")):
            if part.strip(): add("note", p.relative_to(ROOT).as_posix(), part.splitlines()[0].strip("# "), part)
    for p in sorted(HERE.glob("*.csv")):                           # the readings and the checks, whatever their columns
        if p.stem not in {"searches", "originals", "cuts", "receipts", "canon-sources"}:
            for r in rows(p):
                v = [x for x in r.values() if isinstance(x, str) and x]
                if v and "sha256" not in r: add("note", p.name, v[0], " · ".join(v[1:]))
    for p in HERE.glob("bibliography/*.csv"):
        for r in rows(p):
            add("note", f"reading list: {r['state'][:40]}", f"{r['author']}, {r['title']}, {r['year']}", " ".join([r["published_in"], r["about"]]), r["where_to_read"])

    was = con.execute("SELECT value FROM meta WHERE key='shelf'").fetchone()
    root = shelf_root or (Path(was[0]) if was and Path(was[0]).is_dir() else None)
    if root:
        con.execute("INSERT OR REPLACE INTO meta VALUES('shelf', ?)", (str(root),))
        known, jobs, names = dict(con.execute("SELECT name, stamp FROM seen")), [], set()
        for name in files_of(root)[0]:
            if Path(name).suffix.lower() in PICTURES: continue
            s = (root / name).stat()
            names.add(name)
            if known.get(name) != (stamp := f"{s.st_size} {s.st_mtime_ns}"): jobs.append((name, stamp))
        for name in set(known) - names | {n for n, _ in jobs if n in known}:
            drop("kind='page' AND ref=?", name)
            con.execute("DELETE FROM seen WHERE name=?", (name,))
        stamps = dict(jobs)
        with ProcessPoolExecutor(3) as pool:
            for name, got in pool.map(passages, [(str(root), n) for n in stamps], chunksize=8):
                for page, body in got:
                    mark = hashlib.sha256(re.sub(r"\W+", "", fold(body)).encode()).hexdigest()[:24]
                    if not con.execute("SELECT 1 FROM item WHERE mark=?", (mark,)).fetchone():
                        add("page", name, "", body, str(page or ""), mark)
                con.execute("INSERT OR REPLACE INTO seen VALUES(?,?)", (name, stamps[name]))
    con.execute("INSERT OR REPLACE INTO meta VALUES('built', ?)", (str(stamp_of_lists()),))
    con.commit()
    return con


def stamp_of_lists():
    return max(p.stat().st_mtime_ns for d in (HERE, ROOT / "pipeline/vision/canon", ROOT / "film/site/review/survey", ROOT / "film/site/review/evidence", ROOT / "film/short") for p in d.rglob("*") if p.suffix in {".csv", ".md", ".toml", ".txt", ".py"})


def index():
    if DB.exists():
        con = sqlite3.connect(DB)
        built = con.execute("SELECT value FROM meta WHERE key='built'").fetchone()
        if built and int(built[0]) >= stamp_of_lists(): return con
        con.close()
    return build()


# ---- asking

def meanings(question):
    """Each word of the question, with every word that means the same, ready for the index."""
    same = [[fold(w.strip()) for w in line.split(",")] for line in (HERE / "words.txt").read_text(encoding="utf-8").splitlines() if line and line[0] != "#"]
    fits = lambda said, w: said.startswith(w[:-1]) if w.endswith("*") else said == w
    q, out = re.sub(r"['’]s\b", "", fold(question)), []
    for line in same:                                              # two words that are one idea: "town hall"
        for w in line:
            if " " in w and w.rstrip("*") in q:
                q = q.replace(w.rstrip("*"), " ")
                out.append(line)
    for said in re.findall(r"\w+", q):
        if len(said) < 2 or said in SMALL: continue
        out.append(next((line for line in same if any(fits(said, w) for w in line)), [said + "*" if len(said) > 4 else said]))
    return out


def ask(question):
    con = index()
    number = question.strip().upper()
    if re.fullmatch(r"[A-Z]\d{4}", number):
        got = {"source": con.execute("SELECT ref, title, body, extra FROM item WHERE kind='source' AND ref=?", (number,)).fetchall(),
               "claim": con.execute("SELECT ref, title, body, extra FROM item WHERE kind='claim' AND ' '||extra||' ' LIKE ?", (f"% {number} %",)).fetchall(),
               "note": con.execute("SELECT ref, title, body, extra FROM item WHERE kind='note' AND body LIKE ?", (f"%{number}%",)).fetchall()}
        return got, [], set()
    ideas = meanings(question)
    each = ["(" + " OR ".join('"' + w.rstrip("*") + '"' + "*" * w.endswith("*") for w in i) + ")" for i in ideas]
    got, near = {}, set()
    for kind, _ in SECTIONS:
        for link in (" AND ", " OR "):                             # all the words; failing that, some of them
            if got.get(kind) or not each: break
            if link == " OR ": near.add(kind)
            got[kind] = con.execute("""SELECT ref, item.title, item.body, extra FROM words JOIN item ON item.n = words.rowid
                WHERE words MATCH ? AND kind = ? ORDER BY bm25(words, 4.0, 1.0) LIMIT ?""", (link.join(each), kind, 10 ** 6)).fetchall()
    return got, [w.rstrip("*") for i in ideas for w in i], near


def snippet(body, words, width=230):
    flat = fold(body)
    at = min((i for w in words if (i := flat.find(w)) >= 0), default=0)
    a = max(0, at - 60)
    return ("…" if a else "") + " ".join(body[a:a + width].split()) + ("…" if a + width < len(body) else "")


def show(got, words, near, most):
    for kind, head in SECTIONS:
        found = got.get(kind) or []
        if not found: continue
        print(f"\n{head} " + ("(nothing has all the words; the closest)" if kind in near else f"({len(found)})"))
        for ref, title, body, extra in found[:min(most, 2) if kind in near else most]:
            if kind == "claim": print(f"  {ref}  [{extra}]\n      {snippet(body, words)}")
            elif kind == "source": print(f"  {ref}  {title[:110]}\n      {extra}")
            elif kind == "page": print(f"  {ref}{', p. ' + extra if extra else ''}\n      {snippet(body, words, 320)}")
            else: print(f"  {ref}  {title[:110]}\n      {snippet(body, words)}")
    if not any(got.values()): print("Nothing. Not in the record, the catalogue, our notes or the pages we hold.")


def left(word=""):
    con = index()
    count = {}
    for ref, n in con.execute("SELECT ref, count(*) FROM item WHERE kind='page' GROUP BY ref"):
        count[ref] = n
    web, own = Counter(), Counter()
    for ref, n in count.items():                                   # the text read from pictures may lie in a folder of the same name
        folder, _, name = ref.rpartition("/")
        if Path(name).suffix in WEB: web[folder] += n
        elif Path(name).suffix in TEXT: own[folder] += n; own[folder.rpartition("/")[2]] += n
    def names(r):
        if r["kind"] == "pdf": return count.get(r["work"], 0)
        if r["kind"] == "web pages": return web[r["work"].removesuffix("/*.html")]
        last = r["work"].rpartition("/")[2]
        return own[last if len(last) > 11 else r["work"]]
    works = shelf()
    still = sorted(((names(r), r) for r in works if not done(r)), key=lambda x: -x[0])
    for n, r in still:
        if fold(word) in fold(r["work"] + r["note"]): print(f"{n:>5} passages  {r['files']:>4} {r['kind']:<9}  {r['read']:<4}  {r['work']}")
    files = lambda some: sum(int(r["files"]) for r in some)
    print(f"{len(works)} works, {files(works)} files. Read and settled: {len(works) - len(still)} works. Still open: {len(still)} works, {files(r for _, r in still)} files.")


def main(args):
    most = 10 ** 6 if "--all" in args else 6
    args = [a for a in args if a != "--all"]
    match args:
        case ["ask", *question] if question:
            show(*ask(" ".join(question)), most)
        case ["left", *word]: left(" ".join(word))
        case ["scan", folder, desk]: scan(folder, desk)
        case ["check"]:
            wrong = check()
            works = shelf()
            print("\n".join(wrong) or f"{len(works)} works on the shelf, {sum(map(done, works))} read and settled")
            return bool(wrong)
        case _: print(__doc__)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except BrokenPipeError:
        sys.stderr.close()
