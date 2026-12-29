# The library: where a find goes, and what is written about it

For everyone who searches: the builder, Codex, Antigravity and any helper. **The builder keeps it:** sets the rules, checks every list before it comes into the main branch, and answers for what is in it. What we search for, and who leads what, is in [the research mission](mission.md). The pictures and papers belong to their makers and holders, not to us. Four kinds of thing, kept in four places and tied together by one identifier.

| What | Where | Rule |
|---|---|---|
| **The record** of a source | `research/catalogue/`, one list per desk: `builder.csv`, `codex.csv`, `antigravity.csv` | One row per thing. Only its own desk writes in a list, so two branches never collide |
| **The original**, the file itself | Never in Git. On the machine that fetched it, in `Portolago/library/<identifier>/`, under the name it came with | Never edited, cropped or renamed. Work on a copy. Its SHA-256 goes into the record |
| **A reading**: a point, a figure, a quotation | `film/site/review/survey/*.csv` for points, `film/site/review/evidence/*.md` for text | The identifier stands beside every reading, with page, frame or sheet |
| **What we conclude** | `pipeline/vision/canon/*.toml` | Its grade, its margin and its sources. [verified.md](../pipeline/vision/standards/verified.md) decides what counts as a second witness |

## Working from a question

For an overview see the [first review of the shore, market and shops](review-01.md), [comparison of the 1996 and 2003 plates](../film/site/review/evidence/mangione-codex.md), [research method](method.md), [unresolved leads](leads.md) and [instructions for the reading tool](guide.md).

**Blind readers stop here.** Ask for only the neutral question and the authorised raw item. Use `python3 -B research/review.py blind Q01` for the question alone. Submit your reading before opening any notes or comparisons.

## Before you search

1. `python3 research/catalogue.py find hospital 1936` looks through every record of every desk.
2. [wanted.md](wanted.md) lists the papers whose shelf mark is known and that nobody here has seen.
3. Then search. Write down where you looked and for what, **also when you found nothing**, in `research/searches.csv`: `date, desk, question, collection, words used, looked through, kept`. An empty search saves the next one.

## The record

| Column | What goes in | Dublin Core |
|---|---|---|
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
| `sure` | high, medium or low: that it shows what it is said to show | |
| `copy` | `held`, `link` or `refused`: do we have the file, only the address, or did the site turn a machine away | |
| `sha256` | Of the original as it came | |
| `same_as` | The identifier of the same picture seen elsewhere | relation |

**One picture on five sites is one witness.** The best copy gets the full record; the others name it in `same_as`. A larger scan replaces nothing: it is a new record that points to the old one.

`python3 research/catalogue.py` checks all the lists, and has to be silent before a push. `python3 research/catalogue.py csl` writes the whole catalogue in CSL JSON, which Zotero and its like can read. The lists are the master and the export is made afresh when somebody wants it.

## Where the originals are

The library holds records and links, not the files. The files themselves stand in the owner's private archive, one folder for each of us, and nobody gets in without the owner. An original is never edited, renamed or cropped there. [receipts.csv](receipts.csv) lists what Codex has recovered. [originals.csv](originals.csv) lists what the builder has found, with link, size and SHA-256, and [fetch.py](fetch.py) fetches it again and proves each file by its fingerprint, for the day when a page is gone or a disk is lost. What I cut out of a page, 101 pieces, stands in [cuts.csv](cuts.csv) with the page that it comes from. The page is the original, so nobody needs the cut.

## What stays out

- **Private photographs, albums and letters.** No row, no hint that a row is missing. They are used for measuring and named nowhere.
- Copies of other people's pictures, scans and books. The link goes in, the file doesn't.
- Paths on anybody's computer.

`builder.csv` was put together from twelve working lists on 28 December 2026. `kind` was sorted by a program there and is sometimes wrong. Mend it when you meet it: write the identifier and the right word under your six lines, and the builder changes it.

This is ordinary library practice cut down to what we need: the order of [ISAD(G)](https://www.ica.org/app/uploads/2024/01/CBPS_2000_Guidelines_ISADG_Second-edition_EN.pdf) for shelf marks, [Dublin Core](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/) for the fields, [PRISMA-S](https://pmc.ncbi.nlm.nih.gov/articles/PMC7839230/) for writing down a search. Codex found all three.
