"""Write the film's captions for the page, in English, Italian and Greek, and bring the page's own copy and running time up to date.

python vtt.py

The words come from titles.json and the times from cut.py. The English captions repeat what the picture already says, so they
serve readers who enlarge or search the text. The Italian and Greek ones are translations."""

import json
import re
import textwrap
from pathlib import Path

import cut

HERE = Path(__file__).resolve().parent
SITE = HERE.parent / "site"
NAMES = {"en": "English", "it": "Italian", "el": "Greek"}
MOST = 46  # letters on a line


def clock(frame):
    s = frame / cut.FPS
    return f"{int(s // 3600):02d}:{int(s // 60) % 60:02d}:{s % 60:06.3f}"


def lines(text):
    """No line longer than 46 letters, as few lines as that allows, and those of about one length."""
    rows = []
    for part in text.split("\n"):
        n = len(textwrap.wrap(part, MOST))
        width = next(w for w in range(max(12, len(part) // n), MOST + 1) if len(textwrap.wrap(part, w)) <= n)
        rows += textwrap.wrap(part, width)
    assert max(map(len, rows)) <= MOST, rows
    return "\n".join(rows)


def readable(t, tongue, a, b):
    """No more than 18 letters a second, which can be read in comfort."""
    rate = len(t[tongue]) * cut.FPS / (b - a)
    assert rate <= 18, (tongue, round(rate, 1), t[tongue])


def captions(book, tongue):
    """The film's titles as one WebVTT text."""
    start = {c.name: c.start for c in cut.CUTS}
    out = [f"WEBVTT\n\nNOTE\nPortolago, {length()}. {NAMES[tongue]} captions, from film/short/titles.json."]
    last = [t for t in book["titles"] if t["shot"] == "credits"]
    for i, t in enumerate((t for t in book["titles"] if t["shot"] != "credits"), 1):
        a, b = (start[t["shot"]] + round(t[k] * cut.FPS) for k in ("start", "end"))
        readable(t, tongue, a, b)
        out.append(f"T{i:02d}\n{clock(a)} --> {clock(b)} line:8%\n{lines(t[tongue])}")
    for k, (t, (a, b)) in enumerate(zip(last, cut.ENDS, strict=True), 1):
        readable(t, tongue, a, b)
        out.append(f"C{k}\n{clock(a)} --> {clock(b)} line:8%\n{lines(t[tongue])}")
    return "\n\n".join(out) + "\n"


def length():
    s = round(cut.TOTAL / cut.FPS)
    return f"{s // 60}:{s % 60:02d}"


def main():
    book = json.loads((HERE / "titles.json").read_text())
    for tongue in NAMES:
        (SITE / "captions" / f"portolago-film.{tongue}.vtt").write_text(captions(book, tongue))
    page = (SITE / "index.html").read_text()
    s = round(cut.TOTAL / cut.FPS)
    page = re.sub(r'(<script type="text/vtt" id="captions-copy">\n).*?(</script>)', lambda m: m[1] + captions(book, "en") + m[2], page, flags=re.S)
    page = re.sub(r'<b>[^<]*</b><time datetime="PT\d+M\d+S">[^<]*</time>', f'<b>Portolago</b><time datetime="PT{s // 60}M{s % 60}S">{s // 60} min {s % 60} s</time>', page)
    places = SITE / "places.json"
    for where in (page, places.read_text()):
        text = re.sub(r'("film": \{\s*"title": )"[^"]*"(,\s*"length": )"[^"]*"', rf'\1"Portolago"\2"{length()}"', where)
        if where is page:
            page = text
        else:
            places.write_text(text)
    (SITE / "index.html").write_text(page)
    print(length(), len(book["titles"]), "captions")


if __name__ == "__main__":
    main()
