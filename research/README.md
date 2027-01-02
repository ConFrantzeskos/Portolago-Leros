# The Library: Where a Find Goes, and What Is Written About It (`research/`)

For everyone who searches: the builder, Codex, Antigravity, human researchers, and any helper. **The builder keeps it:** sets the rules, checks every list before it comes into the main branch, and answers for what is in it. What we search for, and who leads what, is in [the research mission](mission.md). The pictures and papers belong to their makers and holders, not to us.

Four kinds of thing are kept in four places and tied together by one permanent identifier:

| What | Where | Rule |
| --- | --- | --- |
| **The record** of a source | `research/catalogue/`, one list per desk: `builder.csv`, `codex.csv`, `antigravity.csv` | One row per thing. Only its own desk writes in a list, so two branches never collide |
| **The original**, the file itself | Never in Git. On the machine that fetched it, in `Portolago/library/<identifier>/`, under the name it came with | Never edited, cropped, or renamed. Work on a copy. Its SHA-256 goes into the record |
| **A reading**: a point, a figure, a quotation | `film/site/review/survey/*.csv` for points, `film/site/review/evidence/*.md` for text, `research/dossiers/` for mission dossiers | The identifier stands beside every reading, with page, frame, or sheet |
| **What we conclude** | `pipeline/vision/canon/*.toml` | Its grade, its margin, and its sources. [`verified.md`](../pipeline/vision/standards/verified.md) decides what counts as a second witness |

---

**To ask what something rests on, start with [the record](record.md):** `python3 research/record.py about market`, or `on X0183` for everything that one source carries.

## Working from a Question & Mission Dossiers

- **Overview & method:** [first review of the shore, market, and shops](review-01.md), [comparison of the 1996 and 2003 plates](../film/site/review/evidence/mangione-codex.md), [research method](method.md), [unresolved leads](leads.md), [archive notes](archive.md), and [instructions for the reading tool](guide.md).
- The [mission dossiers](dossiers/) set out the questions, the evidence for each building and the gaps that remain.
- **Blind readers stop here.** Ask for only the neutral question and the authorised raw item. Use `python3 -B research/review.py blind Q01` for the question alone. Submit your reading before opening any peer notes, dossiers under blind embargo, or comparisons.

---

**Seen means numbered.** Whoever looks through a book, a deck or a folder gives every picture that bears on Portolago its own row in the catalogue the same day. A note in a file of readings isn't enough: 111 pictures lay unfound for two days because they were described there and had no number.

## Searching & Indexing (`catalogue.py` and `index.py`)

Before starting any new external search:

1. **Search the three catalogues and the dossiers.**
   A query refreshes the SQLite index in `work/research.db` if a source has changed. Use `stats` to check the counts or `build` to rebuild it explicitly.
   ```bash
   python3 research/index.py build
   python3 research/index.py stats
   python3 research/index.py query "hospital 1936 balustrade" --limit 15
   # Or via Makefile:
   make index
   ```
   The index also stores readings, assessments, receipts and searches. The query above returns catalogue and dossier matches. Use the [reading guide](guide.md) to trace a result through earlier work. Check [originals](originals.csv) and [cuts](cuts.csv) separately for the parent of a reproduction.

   Scan a local image folder for possible duplicates and compare each suggested pair before counting witnesses.
   ```bash
   python3 research/index.py duplicates film/site/archive --max-dist 8
   ```
2. **Classic CSV lookup (`catalogue.py`):**
   ```bash
   python3 research/catalogue.py find hospital 1936
   ```
3. **Check known unexamined archival shelf marks:** [wanted.md](wanted.md) lists papers whose shelf marks are known but that nobody here has seen yet.
4. **Log every search (including zero-hit searches):** Write where you looked and for what in `research/searches.csv` (`date, desk, question, collection, words used, looked through, kept`). Recording an empty search saves the next desk from repeating it.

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
