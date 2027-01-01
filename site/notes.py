"""The research files as pages of the site: the little Markdown that research/dossiers uses, with every library number leading to its source.

A file written for the reader stands in site/files/ under the same name and takes the place of the working file."""

import csv
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESK = ROOT / "research" / "dossiers"
EDITED = ROOT / "site" / "files"
REPO = "https://github.com/ConFrantzeskos/Portolago-Leros/blob/main/"
NUMBER = r"[XEO]\d{4}"


def library():
    """What each library number stands for: (title, its page)."""
    got = {}
    for f in sorted((ROOT / "research" / "catalogue").glob("*.csv")):
        with open(f, encoding="utf-8", newline="") as h:
            got.update({r["id"]: (r["title"] or r["shows"], r["page"] if r["page"].startswith("http") else "") for r in csv.DictReader(h)})
    return got


def files():
    """All research files in order, each in its reader's edition where there is one."""
    return [EDITED / f.name if (EDITED / f.name).exists() else f for f in sorted(DESK.glob("[0-9][0-9]-*.md"))]


def title(path):
    name = path.read_text(encoding="utf-8").split("\n", 1)[0].lstrip("# ").split("·", 1)[-1].strip()
    return re.sub(r"^File \d+ [—–-] ", "", name)


class Page:
    def __init__(self, path, books):
        self.path, self.books, self.kept = path, books, []

    def keep(self, text):
        self.kept.append(text)
        return f"\0{len(self.kept) - 1}\0"

    def number(self, n):
        what, page = self.books.get(n, ("", ""))
        tip = f' title="{html.escape(what, True)}"' if what else ""
        return f'<a class="no" href="{html.escape(page, True)}"{tip} target="_blank" rel="noopener">{n}</a>' if page else f'<span class="no"{tip}>{n}</span>'

    def link(self, label, to):
        if to.startswith("#"):
            return label
        if not to.startswith("http"):
            bare, _, mark = to.partition("#")
            there = (self.path.parent / bare).resolve()
            if there.parent in (DESK, EDITED) and there.suffix == ".md":
                return f'<a href="{there.stem}.html">{label}</a>'
            to = REPO + there.relative_to(ROOT).as_posix() + (f"#{mark}" if mark else "")
        return f'<a href="{html.escape(to, True)}" target="_blank" rel="noopener">{label}</a>'

    def line(self, t):
        """One run of text. Code, links and numbers are set aside first, so that nothing is read twice."""
        t = re.sub(r"`([^`]+)`", lambda m: self.keep(self.number(m[1]) if re.fullmatch(NUMBER, m[1]) else f"<code>{html.escape(m[1])}</code>"), t)
        t = re.sub(r"(?<!!)\[((?:[^\[\]]|\[[^\]]*\])+)\]\(((?:[^()\s]|\([^()\s]*\))+)\)", lambda m: self.keep(self.link(self.marks(html.escape(m[1], False)), m[2])), t)
        t = re.sub(r"<?(https?://[^\s<>\0]+[^\s<>\0.,;:)])>?", lambda m: self.keep(self.link(html.escape(re.sub(r"^https?://(www\.)?", "", m[1])[:60]), m[1])), t)
        t = re.sub(rf"\b{NUMBER}\b", lambda m: self.keep(self.number(m[0])), t)
        t = self.marks(html.escape(t, False))
        while "\0" in t:
            t = re.sub("\0(\\d+)\0", lambda m: self.kept[int(m[1])], t)
        return t

    @staticmethod
    def marks(t):
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        return re.sub(r"(?<![\w*])\*(?!\s)([^*]+?)(?<!\s)\*(?![\w*])|(?<!\w)_(?!\s)([^_]+?)(?<!\s)_(?!\w)", lambda m: f"<em>{m[1] or m[2]}</em>", t)

    def body(self):
        rows, out, i = self.path.read_text(encoding="utf-8").split("\n")[1:], [], 0
        item = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)")
        while i < len(rows):
            r = rows[i]
            if not r.strip() or re.fullmatch(r"\s*(-{3,}|\*{3,})\s*", r):
                i += 1
            elif m := re.match(r"(#{1,6})\s+(.*)", r):
                n = min(max(len(m[1]), 2), 4)
                out.append(f"<h{n}>{self.line(m[2].strip('# '))}</h{n}>"); i += 1
            elif r.lstrip().startswith("|"):
                table = []
                while i < len(rows) and rows[i].lstrip().startswith("|"):
                    table.append([c.strip() for c in re.split(r"(?<!\\)\|", rows[i].strip().strip("|"))]); i += 1
                top = len(table) > 1 and all(re.fullmatch(r":?-+:?", c) for c in table[1])
                head = "<thead><tr>" + "".join(f'<th scope="col">{self.line(c)}</th>' for c in table[0]) + "</tr></thead>" if top else ""
                rest = "".join("<tr>" + "".join(f"<td>{self.line(c)}</td>" for c in x) + "</tr>" for x in (table[2:] if top else table))
                out.append(f'<div class="rows" tabindex="0"><table>{head}<tbody>{rest}</tbody></table></div>')
            elif r.startswith(">"):
                said = []
                while i < len(rows) and rows[i].startswith(">"):
                    said.append(rows[i].lstrip("> ")); i += 1
                out.append(f"<blockquote><p>{self.line(' '.join(said))}</p></blockquote>")
            elif item.match(r):
                deep = []
                while i < len(rows) and (m := item.match(rows[i])):
                    kind, text = "ol" if m[2][0].isdigit() else "ul", m[3]; i += 1
                    while i < len(rows) and rows[i].strip() and not item.match(rows[i]) and not re.match(r"[#|>]", rows[i]):
                        text += " " + rows[i].strip(); i += 1
                    while deep and len(m[1]) < deep[-1][0]:
                        out.append(f"</li></{deep.pop()[1]}>")
                    if deep and len(m[1]) == deep[-1][0]:
                        out.append("</li>")
                    else:
                        out.append(f"<{kind}>"); deep.append((len(m[1]), kind))
                    out.append(f"<li>{self.line(text)}")
                    if i < len(rows) and not rows[i].strip() and i + 1 < len(rows) and item.match(rows[i + 1]):
                        i += 1
                while deep:
                    out.append(f"</li></{deep.pop()[1]}>")
            else:
                text = []
                while i < len(rows) and rows[i].strip() and not re.match(r"#{1,6}\s|\s*\||>", rows[i]) and not (text and item.match(rows[i])):
                    text.append(rows[i].strip()); i += 1
                out.append(f"<p>{self.line(' '.join(text))}</p>")
        return "\n".join(out)
