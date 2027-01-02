#!/usr/bin/env python3
"""Fetch the builder's originals again from where they were found, and prove each one by its fingerprint.

    python3 research/fetch.py <archive folder>/Builder [--also <archive folder>/Codex] [--only word] [--most 50]

The list is research/originals.csv: where a file goes, its size, its SHA-256 and its link. A file is kept only if its
fingerprint is the one in the list. What has changed at its source goes to "changed since", under the same name, and
isn't counted. What the archive already holds under another name (--also) isn't fetched twice. It can be stopped and
started again at any time. The result stands in receipts.csv in the folder itself. Needs nothing but Python 3.9.
"""
import argparse
import csv
import hashlib
import sys
import threading
import time
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, urlsplit, urlunsplit

LIST = Path(__file__).with_name("originals.csv")
PAUSE, HOSTS, LARGEST = 1.0, 6, 700_000_000          # seconds between two requests to one host; hosts at a time; bytes
AGENT = "Mozilla/5.0 (compatible; research archive)"


def fingerprint(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while part := f.read(1 << 20):
            h.update(part)
    return h.hexdigest()


def tidy(link):
    """A link with its spaces and Greek letters written the way a server expects them."""
    s = urlsplit(link)
    return urlunsplit((s.scheme, s.netloc.encode("idna").decode(), quote(s.path, safe="/%:@!$&'()*+,;=~"), quote(s.query, safe="=&%:/?+,;@!$'()*~"), ""))


def inside(folder, name):
    """The place of a file in the folder. A name that would lead out of it is refused."""
    path = (folder / name).resolve()
    if folder.resolve() not in path.parents:
        raise ValueError(f"leads out of the folder: {name}")
    return path


def fetch(row, folder):
    """Returns "held", "fetched", "changed since" or the reason why not."""
    to = inside(folder, row["to"])
    if to.exists() and to.stat().st_size == int(row["bytes"]) and fingerprint(to) == row["sha256"]:
        return "held"
    to.parent.mkdir(parents=True, exist_ok=True)
    part = to.with_name(to.name + ".part")
    try:
        ask = urllib.request.Request(tidy(row["link"]), headers={"User-Agent": AGENT, "Accept": "*/*"})
        with urllib.request.urlopen(ask, timeout=60) as r, open(part, "wb") as f:
            size = 0
            while block := r.read(1 << 18):
                size += len(block)
                if size > LARGEST:
                    raise ValueError("larger than allowed")
                f.write(block)
        if fingerprint(part) == row["sha256"]:
            part.replace(to)
            return "fetched"
        other = inside(folder, "changed since/" + row["to"])
        other.parent.mkdir(parents=True, exist_ok=True)
        part.replace(other)
        return "changed since"
    except Exception as e:                            # one dead link must not stop the rest
        part.unlink(missing_ok=True)
        return f"failed: {type(e).__name__} {str(e)[:80]}"


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("folder", type=Path); a.add_argument("--also", type=Path); a.add_argument("--only", default=""); a.add_argument("--most", type=int)
    a = a.parse_args()
    if not a.folder.is_dir():
        sys.exit(f"There is no folder {a.folder}. Make it first, so that nothing lands in the wrong place.")
    rows = [r for r in csv.DictReader(open(LIST, encoding="utf-8")) if a.only in r["to"] + r["link"]][: a.most]
    sizes, elsewhere = defaultdict(list), {}
    if a.also:
        for p in a.also.rglob("*"):
            if p.is_file():
                sizes[p.stat().st_size].append(p)
        for r in rows:
            for p in sizes.get(int(r["bytes"]), ()):
                if fingerprint(p) == r["sha256"]:
                    elsewhere[r["to"]] = p.relative_to(a.also.parent).as_posix()
    hosts, state, lock = defaultdict(list), {}, threading.Lock()
    for r in rows:
        if r["to"] in elsewhere:
            state[r["to"]] = "held as " + elsewhere[r["to"]]
        else:
            hosts[urlsplit(r["link"]).netloc].append(r)

    def one(host):
        for r in hosts[host]:
            s = fetch(r, a.folder)
            with lock:
                state[r["to"]] = s
                if len(state) % 50 == 0:
                    print(len(state), "of", len(rows), flush=True)
            if s != "held":
                time.sleep(PAUSE)

    with ThreadPoolExecutor(HOSTS) as pool:
        list(pool.map(one, sorted(hosts, key=lambda h: -len(hosts[h]))))

    receipts, old = a.folder / "receipts.csv", {}
    if receipts.exists():
        old = {r["to"]: r for r in csv.DictReader(open(receipts, encoding="utf-8"))}
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    for r in rows:
        s = state[r["to"]]
        if s == "held" and r["to"] in old:
            continue
        old[r["to"]] = dict(to=r["to"], bytes=r["bytes"], sha256=r["sha256"], link=r["link"], state=s, seen=now)
    with open(receipts, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ["to", "bytes", "sha256", "link", "state", "seen"]); w.writeheader(); w.writerows(old[k] for k in sorted(old))
    count = defaultdict(int)
    for s in state.values():
        count["held elsewhere" if s.startswith("held as") else "failed" if s.startswith("failed") else s] += 1
    print(dict(count))


if __name__ == "__main__":
    main()
