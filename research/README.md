# The library

**One door. Ask it before you search anywhere else:**

```bash
python3 research/library.py ask hotel arches
```

It answers from everything at once: what we say and how sure we are, the sources with their links, the pages we hold, our own notes, and what somebody has already looked for. English, Italian and Greek questions find the same things ([words.txt](words.txt)). `ask X0183` gives one source and everything that rests on it.

**Three questions, three places. Each fact is written once.**

| The question | Where the answer is kept | Its rule |
| --- | --- | --- |
| **What is true, and how sure?** | [The record](record.md), joined from the files where each claim stands | Every claim names its source, its margin and its reader. [`verified.md`](../pipeline/vision/standards/verified.md) says what counts as a second witness |
| **Where does it come from?** | The catalogue: `catalogue/builder.csv`, `codex.csv`, `antigravity.csv` | One number for each thing, never changed. Only its own desk writes in a list |
| **What do we hold, and has it been read?** | The shelf: `shelf/<desk>.csv`, one row for each work | Done when a named reader has gone through all of it, entered its finds and said whether it bears on the town |

**The day's work at a desk, in three commands:**

```bash
python3 research/library.py scan <your folder> <your desk>
```
```bash
python3 research/library.py left
```
```bash
python3 research/library.py check
```

`scan` takes in whatever has come onto your machine: nothing stays off the list, and a work that has changed since it was read is opened again. `left` shows what nobody has finished, the works that name the town most often first. `check` runs before every push. The originals stay on the machine that fetched them, never edited, never in Git; private pictures are named in a `not-sources.txt` beside them and are only counted. The pictures and papers belong to their makers and holders, not to us.

**How it came to this, 2 January 2027.** The owner asked whether everything on disk had been read. We had eight tools and forty lists and couldn't say. The first question put through this door found the Banco di Roma's dates in our own notes, four hours after three new searches had found nothing. So: the door first, the web second.

---

## Working from a Question & Mission Dossiers

- **Overview & method:** [first review of the shore, market, and shops](review-01.md), [comparison of the 1996 and 2003 plates](../film/site/review/evidence/mangione-codex.md), [research method](method.md), [unresolved leads](leads.md), [archive notes](archive.md), and [instructions for the reading tool](guide.md).
- The [mission dossiers](dossiers/) set out the questions, the evidence for each building and the gaps that remain.
- **Blind readers stop here.** Ask for only the neutral question and the authorised raw item. Use `python3 -B research/review.py blind Q01` for the question alone. Submit your reading before opening any peer notes, dossiers under blind embargo, or comparisons.

---

**A fact in a text goes into the readings**, `readings.csv` for Codex and Antigravity and `readings-builder.csv` for the builder: one row for a passage, with the number of its source and the page. What the town rests on goes on from there into the record.

**Seen means numbered.** Whoever looks through a book, a deck or a folder gives every picture that bears on Portolago its own row in the catalogue the same day, and then writes the work off on the shelf.

**One picture on five sites is one witness.** `python3 research/twins.py <folder>` finds the same picture in another size. Compare each pair yourself before you count.

**An empty search is a find.** Write it in `searches.csv` (`date, desk, question, collection, words used, looked through, kept`), so that nobody does it again. What has a shelf mark and hasn't been seen goes into [wanted.md](wanted.md).

---

## The Record Schema

| Column | What goes in | Dublin Core |
| --- | --- | --- |
| `id` | One letter and four figures, never used twice and never changed. Codex takes `X0001` on, Antigravity `E0001` on, the builder has `A C G I O P W` | identifier |
| `kind` | photograph, air photograph, postcard, drawing, map, document, book, article, film, web page, object | type |
| `title` | The caption or title **as given**, in its own language and spelling, even when it is wrong | title |
| `shows`, `view` | What is to be seen, and from which side. Your own reading: if it contradicts the title, say so here | subject, coverage |
| `date` | When it was made and **how that is known**. A date of publication is called one | created |
| `maker`, `holder` | Who made it; who has the original | creator, publisher |
| `reference` | The holder's own order, from the large to the small: fonds, series, file, sheet | source |
| `page`, `file` | The page that describes it; the file itself, at its largest | references |
| `rights` | As stated by the holder. Nothing stated is "not stated", which isn't permission | rights |
| `proves` | The one thing it settles or could settle | |
| `sure` | high, medium, or low: that it shows what it is said to show | |
| `copy` | `held`, `link`, or `refused`: do we have the file, only the address, or did the site turn a machine away | |
| `sha256` | Of the original as it came | |
| `same_as` | The identifier of the same picture seen elsewhere | relation |

**One picture on five sites is one witness.** The best copy gets the full record; the others name it in `same_as`. A larger scan replaces nothing: it is a new record that points to the old one.

`python3 research/catalogue.py` validates every catalogue list and must exit silently before a push (also checked by `scripts/check_repo.py`). `python3 research/catalogue.py csl` exports the full catalogue to CSL JSON for Zotero and reference managers. The CSV lists are the master; the export is regenerated on demand.

---

## Where the Originals Are

The repository holds records, hashes, and links — never copyrighted files. The files themselves stand in the owner's private archive, one folder per desk, and nobody accesses them without the owner. An original is never edited, renamed, or cropped there.

- [`receipts.csv`](receipts.csv) lists what Codex has recovered.
- [`originals.csv`](originals.csv) lists what the builder has found, with link, size, and SHA-256, and [`fetch.py`](fetch.py) fetches and verifies each file by its SHA-256 fingerprint for the day when a web page disappears or a disk fails.
- [`cuts.csv`](cuts.csv) lists page cutouts with the parent page they come from; the full page remains the original.

---

## What Stays Out

- **Private photographs, family albums, and personal letters.** No row, no hint that a row is missing. They never enter this public repository (`AGENTS.md` rule 5). This means everything that is private. A family photograph that its holder has **published** on an open page gets a row with the link and no name, and the picture itself stays out.
- **Copies of third-party pictures, scans, and books.** Only the bibliographic record and link go into Git.
- **Local computer paths.** Never commit machine-specific paths (blocked automatically by `scripts/check_repo.py`).

`builder.csv` was assembled from twelve working lists on 28 December 2026; `kind` was auto-sorted and is occasionally wrong. Mend it when you meet it: note the identifier and the corrected word under your six lines, and the builder updates it.

This library follows established archival and research standards adapted to our workflow: [ISAD(G)](https://www.ica.org/app/uploads/2024/01/CBPS_2000_Guidelines_ISADG_Second-edition_EN.pdf) for hierarchical shelf marks, [Dublin Core](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/) for metadata fields, and [PRISMA-S](https://pmc.ncbi.nlm.nih.gov/articles/PMC7839230/) for search logging.
