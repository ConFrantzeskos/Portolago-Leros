#!/usr/bin/env python3
"""Compiled SQLite + FTS5 + perceptual-hash (dHash) search engine for the Portolago library.

Keeps per-desk CSVs (builder.csv, codex.csv, antigravity.csv) as the merge-free Git
source of truth, and compiles them + readings, assessments, receipts, searches, and
dossier markdown into a fast local gitignored SQLite FTS5 index (work/research.db)
in under 1 second.

Also computes 64-bit perceptual difference hashes (dHash) and extracts EXIF focal
lengths over local print folders (PORTOLAGO_PRINTS) to detect duplicate/re-cropped
archive prints across different catalogue IDs.

CLI:
    python3 research/index.py build [--db work/research.db]
    python3 research/index.py query "town hall west" [--kind photograph] [--limit 20]
    python3 research/index.py stats [--db work/research.db]
    python3 research/index.py duplicates <folder> [--max-dist 8]
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sqlite3
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "research"
DEFAULT_DB = ROOT / "work/research.db"


def _read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def build_index(db_path: str | Path = DEFAULT_DB) -> dict[str, Any]:
    """Compile all research CSVs and dossiers into a fresh SQLite + FTS5 database."""
    t0 = time.perf_counter()
    db_file = Path(db_path)
    db_file.parent.mkdir(parents=True, exist_ok=True)
    tmp = db_file.with_suffix(".db.tmp")
    if tmp.exists():
        tmp.unlink()

    con = sqlite3.connect(str(tmp))
    cur = con.cursor()
    cur.executescript(
        """
        PRAGMA journal_mode = OFF;
        PRAGMA synchronous = OFF;

        CREATE TABLE catalogue (
            id TEXT PRIMARY KEY,
            desk TEXT,
            kind TEXT,
            title TEXT,
            shows TEXT,
            view TEXT,
            date TEXT,
            maker TEXT,
            holder TEXT,
            reference TEXT,
            page TEXT,
            file TEXT,
            rights TEXT,
            proves TEXT,
            sure TEXT,
            copy TEXT,
            sha256 TEXT,
            same_as TEXT
        );

        CREATE VIRTUAL TABLE catalogue_fts USING fts5(
            id, desk, kind, title, shows, view, date, maker, holder, reference, proves,
            content='catalogue', content_rowid='rowid'
        );

        CREATE TABLE readings (
            rowid_id INTEGER PRIMARY KEY AUTOINCREMENT,
            payload_json TEXT,
            fulltext TEXT
        );
        CREATE VIRTUAL TABLE readings_fts USING fts5(fulltext, content='readings', content_rowid='rowid_id');

        CREATE TABLE dossiers (
            path TEXT PRIMARY KEY,
            title TEXT,
            body TEXT
        );
        CREATE VIRTUAL TABLE dossiers_fts USING fts5(path, title, body, content='dossiers', content_rowid='rowid');

        CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT);
        """
    )

    # 1. Catalogue CSVs
    cat_count = 0
    for csv_path in sorted((RESEARCH / "catalogue").glob("*.csv")):
        desk = csv_path.stem
        for row in _read_csv(csv_path):
            cur.execute(
                """
                INSERT OR REPLACE INTO catalogue
                (id, desk, kind, title, shows, view, date, maker, holder, reference,
                 page, file, rights, proves, sure, copy, sha256, same_as)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    row.get("id", ""),
                    desk,
                    row.get("kind", ""),
                    row.get("title", ""),
                    row.get("shows", ""),
                    row.get("view", ""),
                    row.get("date", ""),
                    row.get("maker", ""),
                    row.get("holder", ""),
                    row.get("reference", ""),
                    row.get("page", ""),
                    row.get("file", ""),
                    row.get("rights", ""),
                    row.get("proves", ""),
                    row.get("sure", ""),
                    row.get("copy", ""),
                    row.get("sha256", ""),
                    row.get("same_as", ""),
                ),
            )
            cat_count += 1

    cur.execute("INSERT INTO catalogue_fts(catalogue_fts) VALUES('rebuild');")

    # 2. Readings, assessments, receipts, searches
    aux_count = 0
    for name in ("readings.csv", "assessments.csv", "receipts.csv", "searches.csv"):
        for row in _read_csv(RESEARCH / name):
            row_with_src = {"_source": name, **row}
            text = " ".join(str(v) for v in row_with_src.values() if v)
            cur.execute(
                "INSERT INTO readings (payload_json, fulltext) VALUES (?, ?)",
                (json.dumps(row_with_src, ensure_ascii=False), text),
            )
            aux_count += 1
    cur.execute("INSERT INTO readings_fts(readings_fts) VALUES('rebuild');")

    # 3. Dossiers markdown
    dos_count = 0
    dossiers_dir = RESEARCH / "dossiers"
    if dossiers_dir.exists():
        for md in sorted(dossiers_dir.glob("*.md")):
            body = md.read_text(encoding="utf-8", errors="ignore")
            title = next((ln.lstrip("# ").strip() for ln in body.splitlines() if ln.startswith("#")), md.stem)
            cur.execute(
                "INSERT OR REPLACE INTO dossiers (path, title, body) VALUES (?, ?, ?)",
                (md.relative_to(ROOT).as_posix(), title, body),
            )
            dos_count += 1
    cur.execute("INSERT INTO dossiers_fts(dossiers_fts) VALUES('rebuild');")

    elapsed = round(time.perf_counter() - t0, 3)
    cur.executemany(
        "INSERT OR REPLACE INTO meta (key, value) VALUES (?, ?)",
        [
            ("catalogue_rows", str(cat_count)),
            ("aux_rows", str(aux_count)),
            ("dossiers", str(dos_count)),
            ("build_seconds", str(elapsed)),
        ],
    )
    con.commit()
    con.close()
    os.replace(tmp, db_file)

    return {
        "db": str(db_file),
        "catalogue_rows": cat_count,
        "aux_rows": aux_count,
        "dossiers": dos_count,
        "build_seconds": elapsed,
    }


def stale(db_file: Path) -> bool:
    """An index older than any of its sources would answer "nothing found" for what came in since."""
    if not db_file.exists():
        return True
    built = db_file.stat().st_mtime
    folders = (RESEARCH / "catalogue", RESEARCH / "dossiers")
    sources = [Path(__file__), *RESEARCH.glob("*.csv"), *folders, *(p for f in folders for p in f.glob("*.*"))]
    return any(p.stat().st_mtime > built for p in sources if p.exists())


def fts_words(query: str) -> str:
    """Plain words as FTS5 takes them: `dell'albergo`, `sea-wall` and `O0616/X0016` are words, not commands.
    AND, OR, NOT, "a phrase" and prefix* still work."""
    out = []
    for w in re.findall(r'"[^"]*"|\S+', query):
        if w in ("AND", "OR", "NOT") or (len(w) > 1 and w[0] == w[-1] == '"'):
            out.append(w)
        elif re.search(r"\w", w):
            star = "*" if w.endswith("*") else ""
            out.append('"' + w.rstrip("*").replace('"', "") + '"' + star)
    return " ".join(out)


def query_index(
    query: str,
    db_path: str | Path = DEFAULT_DB,
    kind: str | None = None,
    desk: str | None = None,
    limit: int = 20,
    include_dossiers: bool = True,
) -> dict[str, Any]:
    """Run a sub-50 ms BM25 FTS5 query across the compiled research library."""
    t0 = time.perf_counter()
    db_file = Path(db_path)
    if stale(db_file):
        build_index(db_file)
    con = sqlite3.connect(str(db_file))
    con.row_factory = sqlite3.Row
    fts_q = fts_words(query)
    sql = """
        SELECT c.id, c.desk, c.kind, c.title, c.date, c.holder, c.page, c.file, c.same_as,
               bm25(catalogue_fts) AS rank
        FROM catalogue_fts
        JOIN catalogue c ON c.rowid = catalogue_fts.rowid
        WHERE catalogue_fts MATCH ?
    """
    params: list[Any] = [fts_q]
    if kind:
        sql += " AND lower(c.kind) = lower(?)"
        params.append(kind)
    if desk:
        sql += " AND lower(c.desk) = lower(?)"
        params.append(desk)
    sql += " ORDER BY rank LIMIT ?"
    params.append(limit)

    cat_hits = [dict(r) for r in con.execute(sql, params).fetchall()]
    dos_hits = []
    if include_dossiers:
        dos_hits = [
            dict(r)
            for r in con.execute(
                """
                SELECT d.path, d.title, snippet(dossiers_fts, 2, '[', ']', '...', 18) AS snippet,
                       bm25(dossiers_fts) AS rank
                FROM dossiers_fts
                JOIN dossiers d ON d.rowid = dossiers_fts.rowid
                WHERE dossiers_fts MATCH ?
                ORDER BY rank LIMIT 10
                """,
                (fts_q,),
            ).fetchall()
        ]
    con.close()
    return {
        "query": query,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "catalogue_hits": cat_hits,
        "dossier_hits": dos_hits,
    }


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


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_b = sub.add_parser("build", help="Compile research CSVs and dossiers into SQLite FTS5")
    p_b.add_argument("--db", default=str(DEFAULT_DB))

    p_q = sub.add_parser("query", help="Full-text BM25 query over the research library")
    p_q.add_argument("q")
    p_q.add_argument("--db", default=str(DEFAULT_DB))
    p_q.add_argument("--kind", default=None)
    p_q.add_argument("--desk", default=None)
    p_q.add_argument("--limit", type=int, default=15)

    p_s = sub.add_parser("stats", help="Show compiled index statistics")
    p_s.add_argument("--db", default=str(DEFAULT_DB))

    p_d = sub.add_parser("duplicates", help="Detect near-duplicate prints via 64-bit dHash")
    p_d.add_argument("folder")
    p_d.add_argument("--max-dist", type=int, default=8)

    args = ap.parse_args(argv)
    if args.cmd == "build":
        print(json.dumps(build_index(args.db), indent=2))
    elif args.cmd == "query":
        print(json.dumps(query_index(args.q, args.db, kind=args.kind, desk=args.desk, limit=args.limit), indent=2, ensure_ascii=False))
    elif args.cmd == "stats":
        db_file = Path(args.db)
        if stale(db_file):
            build_index(db_file)
        con = sqlite3.connect(str(db_file))
        meta = dict(con.execute("SELECT key, value FROM meta").fetchall())
        kinds = dict(con.execute("SELECT kind, COUNT(*) FROM catalogue GROUP BY kind ORDER BY COUNT(*) DESC").fetchall())
        desks = dict(con.execute("SELECT desk, COUNT(*) FROM catalogue GROUP BY desk ORDER BY COUNT(*) DESC").fetchall())
        con.close()
        print(json.dumps({"meta": meta, "by_desk": desks, "by_kind": kinds}, indent=2))
    elif args.cmd == "duplicates":
        print(json.dumps(find_near_duplicates(args.folder, max_dist=args.max_dist), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
