"""Lay several lists of works together as one, each work once.

    python3 research/bibliography/merge.py out.csv one.csv two.csv ...
    python3 research/bibliography/merge.py compare builder.csv codex.csv

Two rows are one work when their titles agree, whatever the accents, points and capitals, and their years don't
quarrel, nor the numbers of the two issues they were printed in. A short title needs its author
and year to agree as well. A shared web page needs two substantial matching title words and
agreement on the date and issue where given. Check translations and shortened titles by hand.
The fuller row wins; the best state of reading is kept. A list given twice counts as it does once.
`compare` says how many works each of two lists has, and how many both have. Pairs that only a reader can
judge, such as translations, count as two.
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


def title_key(text):
    # 1930's, 1930’s and 1930s are used for the same decade.
    return plain(re.sub(r"\b(\d{3}0)['’][sS]\b", r"\1s", text))


def compatible(a, b):
    one, two = issue(a["published_in"]), issue(b["published_in"])
    if one and two and not one & two:
        return False
    left, right = year(a["year"]), year(b["year"])
    return not left or not right or abs(int(left) - int(right)) <= 1


def akin(a, b):
    """An anthology, catalogue or press index can list unrelated works."""
    if not compatible(a, b):
        return False
    ignore = {"leros", "lero", "λερος", "λερου", "lakki", "portolago"}
    x, y = ({w for w in title_key(r["title"]).split() if len(w) > 3} - ignore for r in (a, b))
    # Identical short titles already went through the stronger test below.
    if title_key(a["title"]) == title_key(b["title"]):
        return False
    return len(x & y) >= 2 and 2 * len(x & y) >= len(x | y)


def merge(lists):
    works, by_title, by_address = [], {}, {}
    for r in lists:
        title, web, when = title_key(r["title"]), address(r["where_to_read"]), year(r["year"])
        hit = None
        for n in by_title.get(title, []):
            other = year(works[n]["year"])
            if len(title) <= 11 and (when != other or plain(r["author"]) != plain(works[n]["author"])):
                continue
            if compatible(r, works[n]):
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
