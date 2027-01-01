"""Lay several lists of works together as one, each work once.

    python3 research/bibliography/merge.py out.csv one.csv two.csv ...
    python3 research/bibliography/merge.py compare builder.csv codex.csv

Two rows are one work when their titles agree, whatever the accents, points and capitals, and their years don't
quarrel, nor the numbers of the two issues they were printed in; a title of a word or two needs its author and year to agree as well. Two rows with the same web address are one
work too, unless their titles and their authors have no word in common: then one page speaks of two works.
The fuller row wins; the best state of reading is kept. A list given twice counts as it does once.
`compare` says how many works each of two lists has, how many both have, and from that how many both may be missing
(a times b, divided by c). That holds only for lists made without sight of each other, and it counts what can be found
by searching the way we both search. What nobody has catalogued stays outside it.
"""
import csv
import re
import sys
import unicodedata

COLUMNS = ["author", "year", "title", "published_in", "kind", "language", "about", "pages", "where_to_read", "state",
           "found_through"]
STATES = ["read", "opened in part", "snippet only", "found, not readable here", "refused by the site",
          "book, not online", "held", "not said"]


def plain(text):
    text = unicodedata.normalize("NFD", (text or "").lower())
    return re.sub(r"[^0-9a-zα-ωа-я]+", " ", "".join(c for c in text if not unicodedata.combining(c))).strip()


def state(text):
    t = (text or "").lower()
    for word, name in (("not opened", 3), ("snippet", 2), ("held", 6), ("read (", 0), ("opened", 1), ("refused", 4),
                       ("not online", 5), ("not readable", 3), ("dead", 3)):
        if word in t:
            return STATES[name]
    return STATES[0] if t.startswith("read") else STATES[7]


def address(text):
    found = re.search(r"https?://\S+", text or "")
    if not found:
        return ""
    a = re.sub(r"^https?://(www\.)?", "", found.group(0)).rstrip("/.,;)|")
    return a if "/" in a and len(a) > 18 else ""


def year(text):
    found = re.search(r"\b(1[5-9]\d\d|20\d\d)\b", text or "")
    return found.group(0) if found else ""


def rows(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            r = {c: re.sub(r"\s+", " ", (r.get(c) or "").strip()) for c in COLUMNS}
            if r["title"]:
                r["kind"] = (re.search(r"primary|secondary|tertiary", r["kind"]) or [r["kind"]])[0]
                r["state"] = state(r["state"])
                yield r


def issue(text):
    """The numbers of a volume or an issue, without years."""
    return set(re.findall(r"(?<!\d)\d{1,3}(?!\d)", text or ""))


def akin(a, b):
    """Whether two rows on one web page may be the same work: a word of four letters or more in common, or nothing to tell them apart by."""
    for c in ("title", "author"):
        one, two = ({w for w in plain(x[c]).split() if len(w) > 3} for x in (a, b))
        if one & two or c == "title" and not (one and two):
            return True
    return False


def merge(lists):
    works, by_title, by_address = [], {}, {}
    for r in lists:
        title, web, when = plain(r["title"])[:70], address(r["where_to_read"]), year(r["year"])
        hit = None
        for n in by_title.get(title, []):
            other = year(works[n]["year"])
            if len(title) <= 11 and (when != other or plain(r["author"]) != plain(works[n]["author"])):
                continue
            one, two = issue(r["published_in"]), issue(works[n]["published_in"])
            if one and two and not one & two:
                continue
            if not when or not other or abs(int(when) - int(other)) <= 1:
                hit = n
                break
        if hit is None and web:
            hit = next((n for n in by_address.get(web, []) if akin(r, works[n])), None)
        if hit is None:
            hit = len(works)
            works.append(dict(r))
        else:
            w = works[hit]
            best = min(w["state"], r["state"], key=STATES.index)
            for c in COLUMNS:
                if len(r[c]) > len(w[c]) and c not in ("title", "state", "kind", "year"):
                    w[c] = r[c]
                elif not w[c]:
                    w[c] = r[c]
            w["state"] = best
        by_title.setdefault(title, []).append(hit)
        if web:
            by_address.setdefault(web, []).append(hit)
    return works


def main(argv):
    if argv[0] == "compare":
        a, b = (list(merge(rows(p))) for p in argv[1:3])
        both = len(a) + len(b) - len(merge(a + b))
        print(f"{len(a)} and {len(b)} works, {both} in both, {len(a) + len(b) - both} together")
        if both:
            print(f"as many as {len(a) * len(b) // both} may be there to be found by searching")
        return
    works = merge(r for p in argv[1:] for r in rows(p))
    works.sort(key=lambda w: (plain(w["author"]) or "~", w["year"], plain(w["title"])))
    with open(argv[0], "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, COLUMNS, lineterminator="\n")
        out.writeheader()
        out.writerows(works)
    print(len(works), "works")
    for s in STATES:
        print(f"  {sum(w['state'] == s for w in works):5d} {s}")


if __name__ == "__main__":
    main(sys.argv[1:])
